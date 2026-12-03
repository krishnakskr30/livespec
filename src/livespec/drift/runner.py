"""Deterministic drift-check runner.

Combines the indexer and the report schema. The runner does NOT perform
semantic drift analysis — that is delegated to the user's agent via the
``/livespec.drift`` slash command. What this runner produces:

- ``ok``          — a REQ that is present in the spec AND has at least one
                    matching ``livespec: REQ-xxx`` marker in source.
- ``orphan_spec`` — a REQ in the spec that has no matching code marker.
- ``orphan_code`` — a ``livespec: REQ-xxx`` marker in code with no matching
                    REQ in any spec or in-flight delta.

The CLI's ``--fail-on-drift`` flag treats ``orphan_spec`` and ``orphan_code``
as failures, matching :meth:`DriftReport.has_drift`.
"""

from __future__ import annotations

from pathlib import Path

from livespec.drift.indexer import build_index
from livespec.drift.report import DriftReport, RequirementDrift


def run_drift_check(project_root: str | Path, scope: str = "specs") -> DriftReport:
    """Build an index and produce a deterministic :class:`DriftReport`."""
    idx = build_index(project_root=project_root, scope=scope)
    report = DriftReport(project_root=str(idx.project_root), scope=scope)  # type: ignore[arg-type]

    for req_id in sorted(idx.req_ids_in_specs()):
        files = idx.files_for_req(req_id)
        slug = idx.spec_slug_for_req(req_id)
        if files:
            report.items.append(
                RequirementDrift(
                    req_id=req_id,
                    verdict="ok",
                    files=files,
                    spec_slug=slug,
                    evidence="Marker(s) present in source; semantic check pending.",
                )
            )
        else:
            report.items.append(
                RequirementDrift(
                    req_id=req_id,
                    verdict="orphan_spec",
                    files=[],
                    spec_slug=slug,
                    evidence="Requirement has no `livespec: REQ-xxx` marker in source.",
                )
            )

    for req_id in sorted(idx.orphan_code_markers()):
        report.items.append(
            RequirementDrift(
                req_id=req_id,
                verdict="orphan_code",
                files=idx.files_for_req(req_id),
                spec_slug=None,
                evidence="Marker found in source but no matching REQ in any spec.",
            )
        )

    return report
