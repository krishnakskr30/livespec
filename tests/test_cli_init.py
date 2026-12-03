"""``livespec init`` scaffolds the expected directory tree and slash commands."""

from __future__ import annotations

from pathlib import Path

import pytest

from livespec import init as _init
from livespec import paths as p


def test_init_creates_directory_tree(tmp_path: Path) -> None:
    created = _init.run(agent="cursor", path=tmp_path)
    assert p.livespec_dir(tmp_path).is_dir()
    assert p.memory_dir(tmp_path).is_dir()
    assert p.specs_dir(tmp_path).is_dir()
    assert p.changes_dir(tmp_path).is_dir()
    assert p.constitution_path(tmp_path).is_file()
    assert (tmp_path / ".cursor" / "commands").is_dir()
    assert len(created) >= 5


def test_init_installs_cursor_slash_commands(tmp_path: Path) -> None:
    _init.run(agent="cursor", path=tmp_path)
    cursor_commands = tmp_path / ".cursor" / "commands"
    installed = sorted(f.name for f in cursor_commands.glob("*.md"))
    expected = {
        "livespec.constitution.md",
        "livespec.specify.md",
        "livespec.plan.md",
        "livespec.tasks.md",
        "livespec.implement.md",
        "livespec.change.md",
        "livespec.drift.md",
        "livespec.role.planner.md",
        "livespec.role.coder.md",
        "livespec.role.reviewer.md",
        "livespec.role.tester.md",
    }
    assert expected.issubset(set(installed))


def test_init_rejects_unknown_agent(tmp_path: Path) -> None:
    with pytest.raises(_init.InitError):
        _init.run(agent="bogus", path=tmp_path)


def test_init_is_idempotent_without_force(tmp_path: Path) -> None:
    _init.run(agent="cursor", path=tmp_path)
    constitution = p.constitution_path(tmp_path)
    constitution.write_text("# custom\n", encoding="utf-8")
    _init.run(agent="cursor", path=tmp_path)
    assert constitution.read_text(encoding="utf-8") == "# custom\n"


def test_init_force_overwrites(tmp_path: Path) -> None:
    _init.run(agent="cursor", path=tmp_path)
    constitution = p.constitution_path(tmp_path)
    constitution.write_text("# custom\n", encoding="utf-8")
    _init.run(agent="cursor", path=tmp_path, force=True)
    assert constitution.read_text(encoding="utf-8") != "# custom\n"


def test_init_claude_code_stub(tmp_path: Path) -> None:
    _init.run(agent="claude_code", path=tmp_path)
    assert (tmp_path / ".claude" / "commands" / "README.md").is_file()


def test_init_copilot_stub(tmp_path: Path) -> None:
    _init.run(agent="copilot", path=tmp_path)
    assert (tmp_path / ".github" / "prompts" / "README.md").is_file()
