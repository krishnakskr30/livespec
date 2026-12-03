"""Scaffold a new brownfield delta under ``.livespec/changes/<slug>/``.

Copies the three delta templates (proposal, delta-spec, migration-notes)
into a fresh directory. If the directory already exists and ``force`` is
False, existing files are left alone.
"""

from __future__ import annotations

import re
import shutil
from importlib import resources
from pathlib import Path

from livespec import paths as p

_SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

_DELTA_FILES = (p.PROPOSAL_FILE, p.DELTA_SPEC_FILE, p.MIGRATION_NOTES_FILE)


class DeltaScaffoldError(RuntimeError):
    """Raised when ``livespec change new`` cannot complete."""


def scaffold_change(
    project_root: str | Path,
    slug: str,
    force: bool = False,
) -> list[Path]:
    """Create ``.livespec/changes/<slug>/`` and copy delta templates into it."""
    if not _SLUG_RE.match(slug):
        raise DeltaScaffoldError(
            f"invalid slug {slug!r}: must be lowercase kebab-case (e.g., 'add-requires-solo')"
        )

    root = Path(project_root).resolve()
    target_dir = p.change_dir(root, slug)
    target_dir.mkdir(parents=True, exist_ok=True)

    template_root = resources.files("livespec.templates").joinpath("delta")
    created: list[Path] = []
    for filename in _DELTA_FILES:
        dst = target_dir / filename
        if dst.exists() and not force:
            continue
        src = template_root.joinpath(filename)
        with resources.as_file(src) as src_path:
            shutil.copyfile(src_path, dst)
        created.append(dst)
    return created
