"""Drift report schema.

Two dataclasses:

- :class:`RequirementDrift` — one row per REQ id.
- :class:`DriftReport` — the whole report; produces markdown and JSON.

The :data:`Verdict` literal is the single source of truth for verdict values.
Any new verdict must be added here and reflected in
:meth:`DriftReport.has_drift`.
"""

from __future__ import annotations

import datetime as dt
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Literal

from livespec import paths as p

Verdict = Literal["ok", "drifted", "uncertain", "orphan_spec", "orphan_code"]

_FAILING_VERDICTS: frozenset[str] = frozenset({"drifted", "orphan_spec", "orphan_code"})


@dataclass
class RequirementDrift:
    req_id: str
    verdict: Verdict
    evidence: str = ""
    files: list[str] = field(default_factory=list)
    spec_slug: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class DriftReport:
    project_root: str
    scope: Literal["specs", "changes", "all"]
    generated_at: str = field(
        default_factory=lambda: dt.datetime.now(dt.timezone.utc).isoformat()
    )
    items: list[RequirementDrift] = field(default_factory=list)

    def has_drift(self) -> bool:
        return any(i.verdict in _FAILING_VERDICTS for i in self.items)

    def counts_by_verdict(self) -> dict[str, int]:
        counts: dict[str, int] = {
            "ok": 0,
            "drifted": 0,
            "uncertain": 0,
            "orphan_spec": 0,
            "orphan_code": 0,
        }
        for i in self.items:
            counts[i.verdict] = counts.get(i.verdict, 0) + 1
        return counts

    def items_for_spec(self, spec_slug: str) -> list[RequirementDrift]:
        return [i for i in self.items if i.spec_slug == spec_slug]

    def to_dict(self) -> dict:
        return {
            "project_root": self.project_root,
            "scope": self.scope,
            "generated_at": self.generated_at,
            "counts": self.counts_by_verdict(),
            "items": [i.to_dict() for i in self.items],
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, sort_keys=False)

    def to_markdown(self) -> str:
        counts = self.counts_by_verdict()
        lines: list[str] = []
        lines.append("# Drift Report")
        lines.append("")
        lines.append(f"**Project:** `{self.project_root}`")
        lines.append(f"**Scope:** `{self.scope}`")
        lines.append(f"**Generated:** `{self.generated_at}`")
        lines.append("")
        lines.append("## Summary")
        lines.append("")
        lines.append("| Verdict | Count |")
        lines.append("|---|---|")
        for verdict in ("ok", "drifted", "uncertain", "orphan_spec", "orphan_code"):
            lines.append(f"| {verdict} | {counts[verdict]} |")
        lines.append("")
        lines.append("## Requirements")
        lines.append("")
        if not self.items:
            lines.append("_No requirements found._")
        for item in self.items:
            files_note = ", ".join(f"`{f}`" for f in item.files) if item.files else "_(none)_"
            slug_note = f" _(in {item.spec_slug})_" if item.spec_slug else ""
            lines.append(f"### {item.req_id} — {item.verdict}{slug_note}")
            lines.append(f"Files: {files_note}")
            lines.append("")
            if item.evidence:
                lines.append(f"Evidence: {item.evidence}")
                lines.append("")
        return "\n".join(lines).rstrip() + "\n"

    def write_per_spec_reports(self, project_root: str | Path) -> list[Path]:
        """Write a per-spec `drift-report.md` for every spec slug seen in ``items``.

        Reports contain only the items belonging to that spec, plus orphan_code
        items (which are not tied to a spec).
        """
        root = Path(project_root)
        slugs = {i.spec_slug for i in self.items if i.spec_slug}
        written: list[Path] = []
        for slug in slugs:
            per_spec_report = DriftReport(
                project_root=self.project_root,
                scope=self.scope,
                generated_at=self.generated_at,
                items=[
                    i for i in self.items
                    if i.spec_slug == slug or i.verdict == "orphan_code"
                ],
            )
            target = p.specs_dir(root) / slug / p.DRIFT_REPORT_FILE
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(per_spec_report.to_markdown(), encoding="utf-8")
            written.append(target)
        return written


def parse_report_json(text: str) -> DriftReport:
    """Round-trip a JSON payload back into a :class:`DriftReport`."""
    payload = json.loads(text)
    return DriftReport(
        project_root=payload["project_root"],
        scope=payload["scope"],
        generated_at=payload.get(
            "generated_at",
            dt.datetime.now(dt.timezone.utc).isoformat(),
        ),
        items=[
            RequirementDrift(
                req_id=i["req_id"],
                verdict=i["verdict"],
                evidence=i.get("evidence", ""),
                files=list(i.get("files", [])),
                spec_slug=i.get("spec_slug"),
            )
            for i in payload.get("items", [])
        ],
    )
