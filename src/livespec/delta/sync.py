"""Apply an approved delta to ``.livespec/specs/<slug>/spec.md``.

The sync engine reads ``.livespec/changes/<slug>/delta-spec.md`` and mutates
the target spec's ``spec.md`` accordingly:

- ``ADD``    — appends a new REQ section under `## Requirements`.
- ``MODIFY`` — replaces the body of the matching REQ section, preserving its ID.
- ``REMOVE`` — deletes the matching REQ section entirely.

Sync is idempotent-safe: it will fail loudly (rather than double-apply) if the
delta has already been merged (e.g. ``ADD`` for an existing REQ).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from livespec import paths as p
from livespec.delta.parser import DeltaAction, DeltaBlock, parse_delta_spec


class SyncError(RuntimeError):
    """Raised when ``livespec sync`` cannot proceed."""


@dataclass
class SyncResult:
    target_spec: str
    actions: list[str] = field(default_factory=list)


_REQ_SECTION_RE_TEMPLATE = (
    r"(?ms)"
    r"(?:^<!--\s*{req}\s*-->\n)?"
    r"^#{{1,6}}\s+{req}\s*(?::[^\n]*)?\n"
    r"(?:.*?)"
    r"(?=^#{{1,6}}\s+REQ-\d+|^#{{1,6}}\s+\S|\Z)"
)


def sync_change(
    project_root: str | Path,
    change_slug: str,
    target_spec: str | None = None,
    dry_run: bool = False,
) -> SyncResult:
    root = Path(project_root).resolve()
    change_dir = p.change_dir(root, change_slug)
    delta_path = change_dir / p.DELTA_SPEC_FILE
    if not delta_path.is_file():
        raise SyncError(f"delta not found: {delta_path}")

    blocks = parse_delta_spec(delta_path)
    if not blocks:
        raise SyncError(f"delta {delta_path} contains no ADD / MODIFY / REMOVE blocks")

    target_slug = target_spec or _infer_target_spec(root, blocks)
    if target_slug is None:
        raise SyncError(
            "cannot infer target spec: pass --target <spec-slug>. "
            f"Existing specs: {[s.name for s in p.specs_dir(root).iterdir() if s.is_dir()]}"
        )

    spec_path = p.spec_path(root, target_slug)
    if not spec_path.is_file():
        raise SyncError(f"target spec not found: {spec_path}")

    original = spec_path.read_text(encoding="utf-8")
    new_text, actions = _apply_blocks(original, blocks)

    result = SyncResult(target_spec=target_slug, actions=actions)
    if not dry_run:
        spec_path.write_text(new_text, encoding="utf-8")
    return result


def _apply_blocks(spec_text: str, blocks: list[DeltaBlock]) -> tuple[str, list[str]]:
    text = spec_text
    actions: list[str] = []
    for block in blocks:
        if block.action is DeltaAction.ADD:
            text = _apply_add(text, block)
        elif block.action is DeltaAction.MODIFY:
            text = _apply_modify(text, block)
        elif block.action is DeltaAction.REMOVE:
            text = _apply_remove(text, block)
        actions.append(f"{block.action.value} {block.req_id}")
    return text, actions


def _apply_add(text: str, block: DeltaBlock) -> str:
    if _find_req_section(text, block.req_id) is not None:
        raise SyncError(
            f"ADD {block.req_id} refused: section already exists in target spec"
        )
    new_section = "\n" + block.to_spec_section().rstrip() + "\n"
    if text.endswith("\n"):
        return text + new_section
    return text + "\n" + new_section


def _apply_modify(text: str, block: DeltaBlock) -> str:
    match = _find_req_section(text, block.req_id)
    if match is None:
        raise SyncError(
            f"MODIFY {block.req_id} refused: section not found in target spec"
        )
    replacement = block.to_spec_section().rstrip() + "\n"
    start, end = match.span()
    return text[:start] + replacement + text[end:]


def _apply_remove(text: str, block: DeltaBlock) -> str:
    match = _find_req_section(text, block.req_id)
    if match is None:
        raise SyncError(
            f"REMOVE {block.req_id} refused: section not found in target spec"
        )
    start, end = match.span()
    cleaned = text[:start] + text[end:]
    return re.sub(r"\n{3,}", "\n\n", cleaned)


def _find_req_section(text: str, req_id: str) -> re.Match[str] | None:
    pattern = _REQ_SECTION_RE_TEMPLATE.format(req=re.escape(req_id))
    return re.search(pattern, text)


def _infer_target_spec(root: Path, blocks: list[DeltaBlock]) -> str | None:
    """Infer the target spec by scanning existing specs for the modified/removed REQ ids."""
    referenced: list[str] = [
        b.req_id for b in blocks if b.action in (DeltaAction.MODIFY, DeltaAction.REMOVE)
    ]
    if not referenced:
        # Pure ADD delta: fall back to the only existing spec, if unambiguous.
        candidates = [d for d in p.specs_dir(root).iterdir() if d.is_dir()]
        return candidates[0].name if len(candidates) == 1 else None

    for spec_dir in p.specs_dir(root).iterdir():
        if not spec_dir.is_dir():
            continue
        spec_md = spec_dir / p.SPEC_FILE
        if not spec_md.is_file():
            continue
        text = spec_md.read_text(encoding="utf-8", errors="replace")
        if all(_find_req_section(text, r) is not None for r in referenced):
            return spec_dir.name
    return None
