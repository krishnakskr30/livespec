"""Deterministic drift indexer.

Scans:

- ``.livespec/specs/<slug>/spec.md`` for HTML-comment REQ anchors ``<!-- REQ-xxx -->``
  or heading-line REQ IDs ``### REQ-xxx: title``.
- ``.livespec/changes/<slug>/delta-spec.md`` for ``ADD REQ-xxx`` / ``MODIFY REQ-xxx``
  headings (so that in-flight deltas are visible too).
- All source files (excluding ``.livespec/``, VCS metadata, common vendored dirs)
  for ``livespec: REQ-xxx`` markers.

Emits a mapping REQ id → set of file paths for markers, plus lists of orphan
REQs (in spec but no marker) and orphan markers (marker but no REQ).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from livespec import paths as p

# REQ id grammar: REQ-<digits>. Zero-padding is a convention (REQ-001), but the
# regex accepts any digit count so users can grow past 999 without breakage.
REQ_ID_RE = re.compile(r"REQ-\d+")

# In-spec anchor forms accepted by the indexer:
#   <!-- REQ-001 -->
#   ### REQ-001: title
#   ## ADD REQ-042: title      (inside delta-spec.md)
#   ## MODIFY REQ-017: ...     (inside delta-spec.md)
_SPEC_ANCHOR_RES = (
    re.compile(r"<!--\s*(REQ-\d+)\s*-->"),
    re.compile(r"^#{1,6}\s+(REQ-\d+)\s*:", re.MULTILINE),
    re.compile(r"^##\s+(?:ADD|MODIFY)\s+(REQ-\d+)\s*:", re.MULTILINE),
)

# In-code marker form:
#   # livespec: REQ-001
#   # livespec: REQ-001, REQ-002
_CODE_MARKER_RE = re.compile(
    r"livespec\s*:\s*(REQ-\d+(?:\s*,\s*REQ-\d+)*)",
    re.IGNORECASE,
)

# Directories the indexer never descends into when scanning source.
_SKIP_DIRS: frozenset[str] = frozenset(
    {
        ".git",
        ".hg",
        ".svn",
        ".livespec",
        ".venv",
        "venv",
        "env",
        "node_modules",
        "__pycache__",
        ".mypy_cache",
        ".ruff_cache",
        ".pytest_cache",
        "dist",
        "build",
        ".cursor",
        ".claude",
        ".github",
    }
)

# File extensions considered source. Extend as needed.
_SOURCE_EXTS: frozenset[str] = frozenset(
    {
        ".py",
        ".ts",
        ".tsx",
        ".js",
        ".jsx",
        ".go",
        ".rs",
        ".java",
        ".kt",
        ".rb",
        ".c",
        ".h",
        ".cc",
        ".cpp",
        ".hpp",
        ".cs",
        ".swift",
        ".m",
        ".mm",
        ".php",
        ".sh",
        ".bash",
        ".sql",
    }
)


@dataclass
class SpecReq:
    """One REQ id discovered inside a spec or delta document."""

    req_id: str
    source_path: Path
    spec_slug: str
    origin: str  # "spec" or "delta"


@dataclass
class CodeMarker:
    """One ``livespec: REQ-xxx`` marker discovered in source."""

    req_id: str
    file_path: Path
    line_number: int


@dataclass
class Index:
    """Full deterministic index of a project's LiveSpec surface."""

    project_root: Path
    scope: str  # "specs" | "changes" | "all"
    spec_reqs: list[SpecReq] = field(default_factory=list)
    code_markers: list[CodeMarker] = field(default_factory=list)

    def req_ids_in_specs(self) -> set[str]:
        return {r.req_id for r in self.spec_reqs}

    def req_ids_in_code(self) -> set[str]:
        return {m.req_id for m in self.code_markers}

    def files_for_req(self, req_id: str) -> list[str]:
        return sorted(
            {
                str(m.file_path.relative_to(self.project_root)) + f":{m.line_number}"
                for m in self.code_markers
                if m.req_id == req_id
            }
        )

    def spec_slug_for_req(self, req_id: str) -> str | None:
        for r in self.spec_reqs:
            if r.req_id == req_id:
                return r.spec_slug
        return None

    def orphan_spec_reqs(self) -> list[str]:
        return sorted(self.req_ids_in_specs() - self.req_ids_in_code())

    def orphan_code_markers(self) -> list[str]:
        return sorted(self.req_ids_in_code() - self.req_ids_in_specs())


def build_index(project_root: str | Path, scope: str = "specs") -> Index:
    """Walk ``project_root`` and build a fresh :class:`Index`."""
    if scope not in {"specs", "changes", "all"}:
        raise ValueError(f"invalid scope {scope!r}")
    root = Path(project_root).resolve()
    idx = Index(project_root=root, scope=scope)

    if scope in {"specs", "all"}:
        idx.spec_reqs.extend(_scan_specs(root))
    if scope in {"changes", "all"}:
        idx.spec_reqs.extend(_scan_changes(root))

    idx.code_markers.extend(_scan_source(root))
    return idx


def _scan_specs(root: Path) -> list[SpecReq]:
    out: list[SpecReq] = []
    specs_root = p.specs_dir(root)
    if not specs_root.is_dir():
        return out
    for spec_md in sorted(specs_root.glob("*/spec.md")):
        slug = spec_md.parent.name
        text = _safe_read_text(spec_md)
        for req_id in _extract_req_ids_from_spec(text):
            out.append(
                SpecReq(req_id=req_id, source_path=spec_md, spec_slug=slug, origin="spec")
            )
    return out


def _scan_changes(root: Path) -> list[SpecReq]:
    out: list[SpecReq] = []
    changes_root = p.changes_dir(root)
    if not changes_root.is_dir():
        return out
    for delta_md in sorted(changes_root.glob("*/delta-spec.md")):
        slug = delta_md.parent.name
        text = _safe_read_text(delta_md)
        for req_id in _extract_req_ids_from_spec(text):
            out.append(
                SpecReq(req_id=req_id, source_path=delta_md, spec_slug=slug, origin="delta")
            )
    return out


def _scan_source(root: Path) -> list[CodeMarker]:
    """Walk the project tree looking for ``livespec: REQ-xxx`` markers."""
    out: list[CodeMarker] = []
    for path in _iter_source_files(root):
        text = _safe_read_text(path)
        if "livespec" not in text.lower():
            continue
        for lineno, line in enumerate(text.splitlines(), start=1):
            for match in _CODE_MARKER_RE.finditer(line):
                for req_id in REQ_ID_RE.findall(match.group(1)):
                    out.append(
                        CodeMarker(req_id=req_id, file_path=path, line_number=lineno)
                    )
    return out


def _iter_source_files(root: Path):
    stack = [root]
    while stack:
        current = stack.pop()
        try:
            children = list(current.iterdir())
        except (PermissionError, FileNotFoundError):
            continue
        for child in children:
            if child.is_dir():
                if child.name in _SKIP_DIRS:
                    continue
                stack.append(child)
            elif child.is_file():
                if child.suffix.lower() not in _SOURCE_EXTS:
                    continue
                yield child


def _extract_req_ids_from_spec(text: str) -> list[str]:
    """Return REQ IDs mentioned in a spec or delta document, order-preserving.

    Uses all accepted anchor forms; deduplicates within the same document.
    """
    seen: set[str] = set()
    result: list[str] = []
    for pattern in _SPEC_ANCHOR_RES:
        for match in pattern.finditer(text):
            req_id = match.group(1)
            if req_id in seen:
                continue
            seen.add(req_id)
            result.append(req_id)
    return result


def _safe_read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, PermissionError, FileNotFoundError, IsADirectoryError):
        return ""
