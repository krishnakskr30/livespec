"""Delta parser + sync engine behavior."""

from __future__ import annotations

from pathlib import Path

import pytest

from livespec import init as _init
from livespec import paths as p
from livespec.delta.new import DeltaScaffoldError, scaffold_change
from livespec.delta.parser import DeltaAction, DeltaParseError, parse_delta_text
from livespec.delta.sync import SyncError, sync_change


def test_parser_recognizes_all_three_actions() -> None:
    text = (
        "# Delta\n\n"
        "## ADD REQ-042: new thing\n"
        "Statement.\n\n"
        "## MODIFY REQ-017: revised title\n"
        "**Before.** old\n**After.** new\n\n"
        "## REMOVE REQ-099\n"
        "**Reason.** superseded.\n"
    )
    blocks = parse_delta_text(text)
    actions = [(b.action, b.req_id, b.title) for b in blocks]
    assert actions == [
        (DeltaAction.ADD, "REQ-042", "new thing"),
        (DeltaAction.MODIFY, "REQ-017", "revised title"),
        (DeltaAction.REMOVE, "REQ-099", None),
    ]


def test_parser_rejects_duplicate_action_for_same_req() -> None:
    text = (
        "# Delta\n\n"
        "## ADD REQ-042: first\n"
        "Statement.\n\n"
        "## ADD REQ-042: second\n"
        "Statement.\n"
    )
    with pytest.raises(DeltaParseError):
        parse_delta_text(text)


def test_parser_returns_empty_list_when_no_headings() -> None:
    assert parse_delta_text("# Delta with no blocks\n") == []


def test_scaffold_change_rejects_bad_slug(tmp_path: Path) -> None:
    _init.run(agent="cursor", path=tmp_path)
    with pytest.raises(DeltaScaffoldError):
        scaffold_change(project_root=tmp_path, slug="Bad Slug")


def test_scaffold_change_creates_three_files(tmp_path: Path) -> None:
    _init.run(agent="cursor", path=tmp_path)
    created = scaffold_change(project_root=tmp_path, slug="add-things")
    names = sorted(f.name for f in created)
    assert names == ["delta-spec.md", "migration-notes.md", "proposal.md"]


def _seed_project_with_spec(tmp_path: Path) -> Path:
    _init.run(agent="cursor", path=tmp_path)
    spec_dir = p.specs_dir(tmp_path) / "001-x"
    spec_dir.mkdir(parents=True)
    (spec_dir / p.SPEC_FILE).write_text(
        "# Spec: x\n\n"
        "## Requirements\n\n"
        "<!-- REQ-010 -->\n"
        "### REQ-010: existing\n"
        "**Statement.** old statement.\n"
        "**Acceptance.** old acceptance.\n\n"
        "<!-- REQ-020 -->\n"
        "### REQ-020: to be removed\n"
        "**Statement.** something\n",
        encoding="utf-8",
    )
    return tmp_path


def _write_delta(tmp_path: Path, slug: str, body: str) -> None:
    change_dir = p.change_dir(tmp_path, slug)
    change_dir.mkdir(parents=True)
    (change_dir / p.DELTA_SPEC_FILE).write_text(body, encoding="utf-8")


def test_sync_add_appends_new_req(tmp_path: Path) -> None:
    _seed_project_with_spec(tmp_path)
    _write_delta(
        tmp_path,
        "add-req-030",
        "# Delta\n\n## ADD REQ-030: new one\n**Statement.** new.\n",
    )
    result = sync_change(project_root=tmp_path, change_slug="add-req-030")
    assert result.actions == ["ADD REQ-030"]
    spec_text = (p.specs_dir(tmp_path) / "001-x" / p.SPEC_FILE).read_text(encoding="utf-8")
    assert "REQ-030" in spec_text
    assert "old statement" in spec_text  # existing REQ untouched


def test_sync_modify_replaces_body(tmp_path: Path) -> None:
    _seed_project_with_spec(tmp_path)
    _write_delta(
        tmp_path,
        "mod-req-010",
        "# Delta\n\n## MODIFY REQ-010: revised\n**Statement.** revised statement.\n",
    )
    sync_change(project_root=tmp_path, change_slug="mod-req-010")
    spec_text = (p.specs_dir(tmp_path) / "001-x" / p.SPEC_FILE).read_text(encoding="utf-8")
    assert "revised statement" in spec_text
    assert "old statement" not in spec_text


def test_sync_remove_deletes_section(tmp_path: Path) -> None:
    _seed_project_with_spec(tmp_path)
    _write_delta(
        tmp_path,
        "rm-req-020",
        "# Delta\n\n## REMOVE REQ-020\n**Reason.** obsolete.\n",
    )
    sync_change(project_root=tmp_path, change_slug="rm-req-020")
    spec_text = (p.specs_dir(tmp_path) / "001-x" / p.SPEC_FILE).read_text(encoding="utf-8")
    assert "REQ-020" not in spec_text
    assert "REQ-010" in spec_text


def test_sync_add_refuses_duplicate(tmp_path: Path) -> None:
    _seed_project_with_spec(tmp_path)
    _write_delta(
        tmp_path,
        "dup",
        "# Delta\n\n## ADD REQ-010: duplicate\n**Statement.** dup.\n",
    )
    with pytest.raises(SyncError):
        sync_change(project_root=tmp_path, change_slug="dup")


def test_sync_dry_run_does_not_mutate(tmp_path: Path) -> None:
    _seed_project_with_spec(tmp_path)
    _write_delta(
        tmp_path,
        "dryrun",
        "# Delta\n\n## ADD REQ-050: new\n**Statement.** dry.\n",
    )
    spec_path = p.specs_dir(tmp_path) / "001-x" / p.SPEC_FILE
    before = spec_path.read_text(encoding="utf-8")
    sync_change(project_root=tmp_path, change_slug="dryrun", dry_run=True)
    assert spec_path.read_text(encoding="utf-8") == before
