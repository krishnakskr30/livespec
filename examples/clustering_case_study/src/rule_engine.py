"""Hard-rule evaluation for the clustering_case_study example.
"""

from __future__ import annotations

from typing import List

from models import GroupingPolicy, RuleEvaluation, Member


def evaluate_pair_rules(
    a: Member,
    b: Member,
    policy: GroupingPolicy,
) -> RuleEvaluation:
    """Return whether the pair (a, b) is allowed to share a group.

    Note: this example DOES NOT short-circuit on requires_solo (see REQ-006
    in the pending delta ``strengthen-requires-solo``).
    """
    if a.region_id != b.region_id:
        return RuleEvaluation(False, ["REGION_MISMATCH"])
    if a.category != b.category:
        return RuleEvaluation(False, ["CATEGORY_MISMATCH"])
    if a.schedule != b.schedule:
        return RuleEvaluation(False, ["SCHEDULE_MISMATCH"])
    if a.requires_solo or b.requires_solo:
        return RuleEvaluation(False, ["REQUIRES_SOLO"])
    return RuleEvaluation(True, ["PASSED_HARD_RULES"])


def validate_group(
    members: List[Member],
    policy: GroupingPolicy,
) -> RuleEvaluation:
    """Return whether a group of members can share a single group."""
    if len(members) > policy.max_group_size:
        return RuleEvaluation(False, ["MAX_GROUP_SIZE_EXCEEDED"])
    if any(s.requires_solo for s in members) and len(members) > 1:
        return RuleEvaluation(False, ["REQUIRES_SOLO"])
    ref = members[0]
    for s in members[1:]:
        if s.region_id != ref.region_id:
            return RuleEvaluation(False, ["REGION_MISMATCH"])
        if s.category != ref.category:
            return RuleEvaluation(False, ["CATEGORY_MISMATCH"])
        if s.schedule != ref.schedule:
            return RuleEvaluation(False, ["SCHEDULE_MISMATCH"])
    return RuleEvaluation(True, ["GROUP_FEASIBLE"])
