"""Simplified clustering pipeline for the clustering_case_study example.

This is a self-contained retro-specification of a generic rule-constrained
clustering stage: pairwise hard rules, connected components, and singleton
merging.

Note: the ``_merge_compatible_singletons`` function DELIBERATELY does NOT carry
the drift marker required by requirement 005. This is the seeded drift
documented in the example README. Running ``livespec drift-check --scope specs``
should flag the missing marker as ``orphan_spec``.
"""

from __future__ import annotations

from typing import Dict, List, Set, Tuple

from models import Cluster, GroupingPolicy, GraphEdge, Member
from rule_engine import validate_group


def cluster_graph(
    members: List[Member],
    edges: List[GraphEdge],
    policy: GroupingPolicy,
) -> List[Cluster]:
    """Cluster members according to the LiveSpec REQs in 001-clustering/spec.md.

    livespec: REQ-001
    """
    member_map = {s.id: s for s in members}
    neighbors: Dict[str, Set[str]] = {s.id: set() for s in members}
    edge_map: Dict[Tuple[str, str], GraphEdge] = {}

    for edge in edges:
        neighbors.setdefault(edge.member_a_id, set()).add(edge.member_b_id)
        neighbors.setdefault(edge.member_b_id, set()).add(edge.member_a_id)
        edge_map[_edge_key(edge.member_a_id, edge.member_b_id)] = edge

    components = _connected_components(list(member_map.keys()), neighbors)

    clusters: List[Cluster] = []
    for component in components:
        clusters.extend(_split_infeasible(component, member_map, edge_map, policy))

    clusters = _merge_compatible_singletons(clusters, member_map, edge_map, policy)

    clusters.sort(key=lambda c: (c.confidence, len(c.member_ids)), reverse=True)
    return clusters


def _connected_components(
    nodes: List[str],
    neighbors: Dict[str, Set[str]],
) -> List[List[str]]:
    """Compute connected components using iterative DFS.

    livespec: REQ-002
    """
    seen: Set[str] = set()
    result: List[List[str]] = []
    for node in nodes:
        if node in seen:
            continue
        stack = [node]
        component: List[str] = []
        seen.add(node)
        while stack:
            current = stack.pop()
            component.append(current)
            for nxt in neighbors.get(current, set()):
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        result.append(sorted(component))
    return result


def _split_infeasible(
    component_ids: List[str],
    member_map: Dict[str, Member],
    edge_map: Dict[Tuple[str, str], GraphEdge],
    policy: GroupingPolicy,
) -> List[Cluster]:
    """Split infeasible components by removing weakest-connected members.

    livespec: REQ-003, REQ-004
    """
    pending: List[List[str]] = [list(component_ids)]
    final: List[Cluster] = []

    while pending:
        ids = pending.pop(0)
        members = [member_map[sid] for sid in ids]
        evaluation = validate_group(members, policy)
        if evaluation.is_valid:
            if len(ids) == 1 and member_map[ids[0]].requires_solo:
                final.append(
                    Cluster(
                        member_ids=sorted(ids),
                        confidence=1.0,
                        reason_codes=sorted(
                            {
                                *evaluation.reason_codes,
                                "CLUSTER_SINGLETON",
                                "SOLO_REQUIRED",
                            }
                        ),
                    )
                )
                continue
            score = _mean_edge_score(ids, edge_map)
            final.append(
                Cluster(
                    member_ids=sorted(ids),
                    confidence=score,
                    reason_codes=sorted({*evaluation.reason_codes, "CLUSTER_FINALIZED"}),
                )
            )
            continue

        if len(ids) <= 1:
            member = member_map[ids[0]]
            reason_codes = {*evaluation.reason_codes, "CLUSTER_SINGLETON"}
            if member.requires_solo:
                confidence = 1.0
                reason_codes.add("SOLO_REQUIRED")
            else:
                confidence = 0.5
                reason_codes.add("NO_COMPATIBLE_MATCH")
            final.append(
                Cluster(
                    member_ids=ids,
                    confidence=confidence,
                    reason_codes=sorted(reason_codes),
                )
            )
            continue

        weakest = _weakest_member(ids, edge_map)
        remaining = [sid for sid in ids if sid != weakest]
        pending.insert(0, remaining)
        pending.insert(0, [weakest])

    return final


def _merge_compatible_singletons(
    clusters: List[Cluster],
    member_map: Dict[str, Member],
    edge_map: Dict[Tuple[str, str], GraphEdge],
    policy: GroupingPolicy,
) -> List[Cluster]:
    """Merge singleton clusters that share an edge and pass validate_group.

    Note: the corresponding drift marker for requirement 005 is intentionally
    omitted here to demonstrate the deterministic orphan_spec drift detection.
    See ``examples/clustering_case_study/README.md``.
    """
    singletons = [c for c in clusters if len(c.member_ids) == 1]
    non_singletons = [c for c in clusters if len(c.member_ids) > 1]
    if len(singletons) <= 1:
        return clusters

    merged: List[Cluster] = list(non_singletons)
    used: Set[int] = set()

    for i, si in enumerate(singletons):
        if i in used or member_map[si.member_ids[0]].requires_solo:
            continue
        best_j = None
        best_score = 0.0
        for j in range(i + 1, len(singletons)):
            if j in used:
                continue
            sj = singletons[j]
            if member_map[sj.member_ids[0]].requires_solo:
                continue
            edge = edge_map.get(_edge_key(si.member_ids[0], sj.member_ids[0]))
            if edge is None:
                continue
            combined = [member_map[si.member_ids[0]], member_map[sj.member_ids[0]]]
            if not validate_group(combined, policy).is_valid:
                continue
            if edge.score > best_score:
                best_j = j
                best_score = edge.score
        if best_j is None:
            merged.append(si)
            used.add(i)
        else:
            sj = singletons[best_j]
            combined_ids = sorted([si.member_ids[0], sj.member_ids[0]])
            merged_reasons = set(si.reason_codes) | set(sj.reason_codes)
            merged_reasons.discard("CLUSTER_SINGLETON")
            merged_reasons.add("SINGLETON_MERGED")
            merged.append(
                Cluster(
                    member_ids=combined_ids,
                    confidence=best_score,
                    reason_codes=sorted(merged_reasons),
                )
            )
            used.add(i)
            used.add(best_j)

    for i, si in enumerate(singletons):
        if i not in used:
            merged.append(si)
            used.add(i)

    return merged


def _mean_edge_score(ids: List[str], edge_map: Dict[Tuple[str, str], GraphEdge]) -> float:
    scores: List[float] = []
    for i, a in enumerate(ids):
        for b in ids[i + 1 :]:
            edge = edge_map.get(_edge_key(a, b))
            if edge is not None:
                scores.append(edge.score)
    if not scores:
        return 0.5
    return round(sum(scores) / len(scores), 3)


def _weakest_member(ids: List[str], edge_map: Dict[Tuple[str, str], GraphEdge]) -> str:
    best_id = ids[0]
    best_score = float("inf")
    for sid in ids:
        scores: List[float] = []
        for other in ids:
            if sid == other:
                continue
            edge = edge_map.get(_edge_key(sid, other))
            if edge is not None:
                scores.append(edge.score)
        mean = sum(scores) / len(scores) if scores else 0.0
        if mean < best_score:
            best_score = mean
            best_id = sid
    return best_id


def _edge_key(a: str, b: str) -> Tuple[str, str]:
    return (a, b) if a <= b else (b, a)
