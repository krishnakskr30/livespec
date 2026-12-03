"""End-to-end walking-skeleton tests.

Both example projects are exercised as they would be by a real user:

- ``toy_todo`` — a clean greenfield project. All REQs must resolve to ``ok``,
  drift-check exits 0.
- ``clustering_case_study`` — a project with a seeded ``orphan_spec``
  drift. drift-check exits non-zero. After applying the pending delta via
  ``livespec sync``, the newly-added REQ-006 becomes an ``orphan_spec`` too
  (its code marker is intentionally not yet added).
"""

from __future__ import annotations

from pathlib import Path

from livespec import paths as p
from livespec.delta.sync import sync_change
from livespec.drift.runner import run_drift_check


def test_toy_todo_is_clean(clone_example) -> None:
    project = clone_example("toy_todo")
    report = run_drift_check(project, scope="specs")
    counts = report.counts_by_verdict()
    assert counts["ok"] == 3
    assert counts["orphan_spec"] == 0
    assert counts["orphan_code"] == 0
    assert counts["drifted"] == 0
    assert report.has_drift() is False


def test_clustering_case_study_has_seeded_orphan(clone_example) -> None:
    project = clone_example("clustering_case_study")
    report = run_drift_check(project, scope="specs")
    counts = report.counts_by_verdict()
    assert counts["ok"] == 4
    assert counts["orphan_spec"] == 1
    orphans = [i.req_id for i in report.items if i.verdict == "orphan_spec"]
    assert orphans == ["REQ-005"]
    assert report.has_drift() is True


def test_clustering_case_study_sync_appends_req_006(clone_example) -> None:
    project = clone_example("clustering_case_study")
    spec_path = p.specs_dir(project) / "001-clustering" / p.SPEC_FILE
    before = spec_path.read_text(encoding="utf-8")
    assert "REQ-006" not in before

    result = sync_change(
        project_root=project,
        change_slug="strengthen-requires-solo",
    )
    assert result.target_spec == "001-clustering"
    assert result.actions == ["ADD REQ-006"]

    after = spec_path.read_text(encoding="utf-8")
    assert "REQ-006" in after
    assert "REQUIRES_SOLO" in after


def test_clustering_case_study_drift_after_sync_flags_req_006(clone_example) -> None:
    project = clone_example("clustering_case_study")
    sync_change(project_root=project, change_slug="strengthen-requires-solo")

    report = run_drift_check(project, scope="specs")
    orphans = sorted(i.req_id for i in report.items if i.verdict == "orphan_spec")
    assert "REQ-005" in orphans  # seeded
    assert "REQ-006" in orphans  # newly added, no marker yet


def test_per_spec_report_written_on_request(clone_example) -> None:
    project = clone_example("toy_todo")
    report = run_drift_check(project, scope="specs")
    written = report.write_per_spec_reports(project)
    assert len(written) == 1
    assert written[0].name == p.DRIFT_REPORT_FILE
    assert "REQ-001" in written[0].read_text(encoding="utf-8")
