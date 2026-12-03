"""Filesystem conventions for a LiveSpec-managed project.

A "project root" is any directory that contains (or will contain) a ``.livespec/``
subdirectory. The layout inside ``.livespec/`` is:

::

    .livespec/
    ├── memory/
    │   └── constitution.md
    ├── specs/
    │   └── <NNN-slug>/
    │       ├── spec.md
    │       ├── plan.md
    │       ├── tasks.md
    │       └── drift-report.md
    └── changes/
        └── <slug>/
            ├── proposal.md
            ├── delta-spec.md
            └── migration-notes.md
"""

from __future__ import annotations

from pathlib import Path

LIVESPEC_DIR = ".livespec"
MEMORY_DIR = "memory"
SPECS_DIR = "specs"
CHANGES_DIR = "changes"

CONSTITUTION_FILE = "constitution.md"
SPEC_FILE = "spec.md"
PLAN_FILE = "plan.md"
TASKS_FILE = "tasks.md"
DRIFT_REPORT_FILE = "drift-report.md"

PROPOSAL_FILE = "proposal.md"
DELTA_SPEC_FILE = "delta-spec.md"
MIGRATION_NOTES_FILE = "migration-notes.md"


def livespec_dir(project_root: str | Path) -> Path:
    return Path(project_root) / LIVESPEC_DIR


def memory_dir(project_root: str | Path) -> Path:
    return livespec_dir(project_root) / MEMORY_DIR


def specs_dir(project_root: str | Path) -> Path:
    return livespec_dir(project_root) / SPECS_DIR


def changes_dir(project_root: str | Path) -> Path:
    return livespec_dir(project_root) / CHANGES_DIR


def constitution_path(project_root: str | Path) -> Path:
    return memory_dir(project_root) / CONSTITUTION_FILE


def spec_path(project_root: str | Path, spec_slug: str) -> Path:
    return specs_dir(project_root) / spec_slug / SPEC_FILE


def change_dir(project_root: str | Path, change_slug: str) -> Path:
    return changes_dir(project_root) / change_slug


def is_livespec_project(project_root: str | Path) -> bool:
    """Return True if ``project_root`` looks like a LiveSpec-managed project."""
    return livespec_dir(project_root).is_dir()
