"""Tests for the clustering_case_study clustering slice.

Each test asserts the Acceptance criterion of one REQ from
``.livespec/specs/001-clustering/spec.md``.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent / "src"))

from clustering import cluster_graph  # noqa: E402
from models import GroupingPolicy, GraphEdge, Member  # noqa: E402


def _member(sid: str, requires_solo: bool = False, category: str = "INBOUND") -> Member:
    return Member(
        id=sid,
        region_id="R1",
        category=category,
        schedule="MON,TUE,WED,THU,FRI",
        requires_solo=requires_solo,
    )


def _edge(a: str, b: str, score: float) -> GraphEdge:
    return GraphEdge(member_a_id=a, member_b_id=b, score=score)


def test_clusters_sorted() -> None:
    """livespec: REQ-001"""
    policy = GroupingPolicy(max_group_size=4)
    members = [_member(x) for x in ("A", "B", "C", "D")]
    edges = [_edge("A", "B", 0.9), _edge("C", "D", 0.3)]
    clusters = cluster_graph(members, edges, policy)
    assert len(clusters) == 2
    confidences = [c.confidence for c in clusters]
    assert confidences == sorted(confidences, reverse=True)


def test_connected_components() -> None:
    """livespec: REQ-002"""
    policy = GroupingPolicy(max_group_size=4)
    members = [_member(x) for x in ("A", "B", "C", "D")]
    edges = [_edge("A", "B", 0.7), _edge("B", "C", 0.6)]
    clusters = cluster_graph(members, edges, policy)
    grouped = next(c for c in clusters if len(c.member_ids) > 1)
    assert set(grouped.member_ids) == {"A", "B", "C"}
    solo = next(c for c in clusters if c.member_ids == ["D"])
    assert solo is not None


def test_split_infeasible() -> None:
    """livespec: REQ-003"""
    policy = GroupingPolicy(max_group_size=2)
    members = [_member(x) for x in ("A", "B", "C")]
    edges = [_edge("A", "B", 0.9), _edge("B", "C", 0.4)]
    clusters = cluster_graph(members, edges, policy)
    sizes = sorted(len(c.member_ids) for c in clusters)
    assert sizes == [1, 2]
    grouped = next(c for c in clusters if len(c.member_ids) == 2)
    assert set(grouped.member_ids) == {"A", "B"}


def test_requires_solo_singleton() -> None:
    """livespec: REQ-004"""
    policy = GroupingPolicy(max_group_size=4)
    members = [_member("A"), _member("B", requires_solo=True)]
    edges = [_edge("A", "B", 0.9)]
    clusters = cluster_graph(members, edges, policy)
    solo = next(c for c in clusters if c.member_ids == ["B"])
    assert solo.confidence == pytest.approx(1.0)
    assert "SOLO_REQUIRED" in solo.reason_codes


def test_singleton_merge() -> None:
    """Force a split that produces two singletons via a cross-linked component
    of size 4 with max_group_size=2. The merge step should re-pair the
    two singletons that share a direct edge.

    Note: the drift marker for requirement 005 is DELIBERATELY absent from
    both this test and the implementation, seeding the ``orphan_spec`` drift
    documented in the example README.
    """
    policy = GroupingPolicy(max_group_size=2)
    a, b, c, d = [_member(x) for x in ("A", "B", "C", "D")]
    edges = [
        _edge("A", "B", 0.9),
        _edge("A", "C", 0.9),
        _edge("C", "D", 0.9),
    ]
    clusters = cluster_graph([a, b, c, d], edges, policy)
    ab = next((cl for cl in clusters if set(cl.member_ids) == {"A", "B"}), None)
    cd = next((cl for cl in clusters if set(cl.member_ids) == {"C", "D"}), None)
    assert ab is not None, f"expected {{A,B}} pair, got {[c.member_ids for c in clusters]}"
    assert cd is not None, f"expected {{C,D}} pair, got {[c.member_ids for c in clusters]}"
    merged_pair = ab if "SINGLETON_MERGED" in ab.reason_codes else cd
    assert "SINGLETON_MERGED" in merged_pair.reason_codes
    assert "CLUSTER_SINGLETON" not in merged_pair.reason_codes
