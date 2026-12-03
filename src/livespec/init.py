"""Handler for ``livespec init``.

Scaffolds a ``.livespec/`` directory in the target project and installs slash
commands into the appropriate agent directory:

- ``cursor``:      ``.cursor/commands/``
- ``claude_code``: ``.claude/commands/``
- ``copilot``:     ``.github/prompts/``
"""

from __future__ import annotations

import shutil
from importlib import resources
from pathlib import Path
from typing import TYPE_CHECKING, Iterator

from livespec import paths as p

if TYPE_CHECKING:
    # ``Traversable`` moved between modules across Python versions.
    # We only need it for type annotations, and ``from __future__ import
    # annotations`` keeps this out of runtime evaluation.
    try:
        from importlib.resources.abc import Traversable  # Python >=3.11
    except ImportError:  # pragma: no cover
        from importlib.abc import Traversable  # Python 3.9 / 3.10

SUPPORTED_AGENTS = ("cursor", "claude_code", "copilot")

AGENT_COMMAND_DIRS: dict[str, tuple[str, ...]] = {
    "cursor": (".cursor", "commands"),
    "claude_code": (".claude", "commands"),
    "copilot": (".github", "prompts"),
}


class InitError(RuntimeError):
    """Raised when ``livespec init`` cannot complete."""


def run(agent: str, path: str | Path, force: bool = False) -> list[Path]:
    """Bootstrap a LiveSpec project.

    Returns the list of files created (absolute paths).
    """
    if agent not in SUPPORTED_AGENTS:
        raise InitError(
            f"Unknown agent {agent!r}. Supported agents: {', '.join(SUPPORTED_AGENTS)}"
        )

    project_root = Path(path).resolve()
    project_root.mkdir(parents=True, exist_ok=True)

    created: list[Path] = []

    # 1. Scaffold .livespec/ skeleton.
    for d in (
        p.memory_dir(project_root),
        p.specs_dir(project_root),
        p.changes_dir(project_root),
    ):
        d.mkdir(parents=True, exist_ok=True)

    # 2. Copy the greenfield constitution template to .livespec/memory/constitution.md.
    constitution_target = p.constitution_path(project_root)
    if constitution_target.exists() and not force:
        # Skip: don't clobber user's existing constitution.
        pass
    else:
        constitution_src = _template_root("greenfield") / p.CONSTITUTION_FILE
        _copy_traversable(constitution_src, constitution_target)
        created.append(constitution_target)

    # 3. Install slash commands for the chosen agent.
    command_subdir = AGENT_COMMAND_DIRS[agent]
    command_target_dir = project_root.joinpath(*command_subdir)
    command_target_dir.mkdir(parents=True, exist_ok=True)

    command_src_dir = _command_root(agent)
    for src_file in _iter_files(command_src_dir):
        dst = command_target_dir / src_file.name
        if dst.exists() and not force:
            continue
        _copy_traversable(src_file, dst)
        created.append(dst)

    return created


def _template_root(kind: str) -> Traversable:
    """Return the package resource root for the named template kind."""
    if kind not in {"greenfield", "delta"}:
        raise InitError(f"Unknown template kind: {kind!r}")
    return resources.files("livespec.templates").joinpath(kind)


def _command_root(agent: str) -> Traversable:
    return resources.files("livespec.commands").joinpath(agent)


def _iter_files(root: Traversable) -> Iterator[Traversable]:
    for entry in root.iterdir():
        if entry.is_file() and entry.name.endswith(".md"):
            yield entry


def _copy_traversable(src: Traversable, dst: Path) -> None:
    """Copy a Traversable resource to a filesystem path."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    with resources.as_file(src) as src_path:
        shutil.copyfile(src_path, dst)
