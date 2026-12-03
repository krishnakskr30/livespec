"""Simplified domain dataclasses for the clustering_case_study example.

A deliberately small, generic domain: members that must be grouped under a
policy, with similarity edges between them.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class Member:
    id: str
    region_id: str
    category: str  # e.g. "INBOUND" | "OUTBOUND"
    schedule: str  # e.g. "MON,TUE,WED,THU,FRI"
    requires_solo: bool = False


@dataclass
class GroupingPolicy:
    max_group_size: int = 4


@dataclass
class GraphEdge:
    member_a_id: str
    member_b_id: str
    score: float
    reason_codes: List[str] = field(default_factory=list)


@dataclass
class RuleEvaluation:
    is_valid: bool
    reason_codes: List[str] = field(default_factory=list)


@dataclass
class Cluster:
    member_ids: List[str]
    confidence: float
    reason_codes: List[str] = field(default_factory=list)
