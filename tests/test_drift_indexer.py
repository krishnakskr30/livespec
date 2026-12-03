"""Deterministic indexer + drift runner behavior."""

from __future__ import annotations

from pathlib import Path

from livespec import init as _init
from livespec.drift.indexer import build_index
from livespec.drift.runner import run_drift_check


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _bootstrap(tmp_path: Path) -> Path:
    _init.run(agent="cursor", path=tmp_path)
    return tmp_path


def test_indexer_finds_spec_and_marker(tmp_path: Path) -> None:
    project = _bootstrap(tmp_path)
    _write(
        project / ".livespec" / "specs" / "001-x" / "spec.md",
        "# Spec\n\n<!-- REQ-001 -->\n### REQ-001: title\nStatement.\n",
    )
    _write(project / "src" / "x.py", "def f():\n    'livespec: REQ-001'\n")

    idx = build_index(project, scope="specs")
    assert "REQ-001" in idx.req_ids_in_specs()
    assert "REQ-001" in idx.req_ids_in_code()
    assert not idx.orphan_spec_reqs()
    assert not idx.orphan_code_markers()


def test_indexer_flags_orphan_spec(tmp_path: Path) -> None:
    project = _bootstrap(tmp_path)
    _write(
        project / ".livespec" / "specs" / "001-x" / "spec.md",
        "# Spec\n\n<!-- REQ-002 -->\n### REQ-002: alone\nStatement.\n",
    )
    report = run_drift_check(project, scope="specs")
    kinds = {i.verdict for i in report.items}
    assert kinds == {"orphan_spec"}
    assert report.has_drift() is True


def test_indexer_flags_orphan_code(tmp_path: Path) -> None:
    project = _bootstrap(tmp_path)
    _write(project / "src" / "y.py", "def g():\n    'livespec: REQ-999'\n")
    report = run_drift_check(project, scope="specs")
    kinds = {(i.req_id, i.verdict) for i in report.items}
    assert ("REQ-999", "orphan_code") in kinds
    assert report.has_drift() is True


def test_indexer_scans_deltas_when_scope_all(tmp_path: Path) -> None:
    project = _bootstrap(tmp_path)
    _write(
        project / ".livespec" / "changes" / "add-x" / "delta-spec.md",
        "# Delta\n\n## ADD REQ-042: new\nStatement.\n",
    )
    _write(project / "src" / "z.py", "def h():\n    'livespec: REQ-042'\n")
    report = run_drift_check(project, scope="all")
    kinds = {(i.req_id, i.verdict) for i in report.items}
    assert ("REQ-042", "ok") in kinds


def test_indexer_skips_dotdirs_and_vendored(tmp_path: Path) -> None:
    project = _bootstrap(tmp_path)
    _write(project / "node_modules" / "vendored.py", "# livespec: REQ-777")
    _write(project / ".venv" / "site" / "vendor.py", "# livespec: REQ-888")
    report = run_drift_check(project, scope="specs")
    seen = {i.req_id for i in report.items}
    assert "REQ-777" not in seen
    assert "REQ-888" not in seen


def test_drift_report_json_roundtrip(tmp_path: Path) -> None:
    from livespec.drift.report import parse_report_json

    project = _bootstrap(tmp_path)
    _write(
        project / ".livespec" / "specs" / "001-x" / "spec.md",
        "# Spec\n\n<!-- REQ-100 -->\n### REQ-100: t\nStatement.\n",
    )
    _write(project / "src" / "a.py", "# livespec: REQ-100")
    report = run_drift_check(project, scope="specs")
    restored = parse_report_json(report.to_json())
    assert restored.scope == report.scope
    assert [i.req_id for i in restored.items] == [i.req_id for i in report.items]
