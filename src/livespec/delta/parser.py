"""Parser for ``delta-spec.md``.

Grammar (headings must appear at document top level, ``##``):

    ## ADD REQ-<NNN>: <title>
    <body: any markdown, until the next `##` heading>

    ## MODIFY REQ-<EXISTING>: <optional new title>
    <body: any markdown; expected to contain **Before.** and **After.** lines>

    ## REMOVE REQ-<EXISTING>
    <body: any markdown; expected to contain a **Reason.** line>

The parser is deliberately lax about body shape (a full DSL would be brittle),
but strict about the heading grammar so the sync engine can rely on it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum
from pathlib import Path


class DeltaAction(str, Enum):
    ADD = "ADD"
    MODIFY = "MODIFY"
    REMOVE = "REMOVE"


@dataclass
class DeltaBlock:
    action: DeltaAction
    req_id: str
    title: str | None
    body: str

    def to_spec_section(self) -> str:
        """Render this block as it would appear inside ``spec.md``.

        Only meaningful for ``ADD`` and ``MODIFY``. For ``REMOVE``, sync
        deletes the section outright, so this method is unused.
        """
        title_part = f": {self.title}" if self.title else ""
        header = f"### {self.req_id}{title_part}"
        anchor = f"<!-- {self.req_id} -->"
        return f"{anchor}\n{header}\n{self.body.strip()}\n"


# `## ADD REQ-042: title`
# `## MODIFY REQ-017: optional new title`
# `## REMOVE REQ-099`
_HEADING_RE = re.compile(
    r"^##\s+(ADD|MODIFY|REMOVE)\s+(REQ-\d+)(?:\s*:\s*(.+))?\s*$",
    re.MULTILINE,
)


class DeltaParseError(ValueError):
    """Raised when ``delta-spec.md`` cannot be parsed."""


def parse_delta_spec(path: str | Path) -> list[DeltaBlock]:
    """Parse ``path`` (a ``delta-spec.md``) into a list of :class:`DeltaBlock`."""
    text = Path(path).read_text(encoding="utf-8")
    return parse_delta_text(text, source_hint=str(path))


def parse_delta_text(text: str, source_hint: str = "<string>") -> list[DeltaBlock]:
    matches = list(_HEADING_RE.finditer(text))
    if not matches:
        return []

    blocks: list[DeltaBlock] = []
    seen: set[tuple[str, str]] = set()
    for i, m in enumerate(matches):
        action_str, req_id, title = m.group(1), m.group(2), m.group(3)
        try:
            action = DeltaAction(action_str)
        except ValueError as exc:
            raise DeltaParseError(
                f"{source_hint}: unknown action {action_str!r}"
            ) from exc

        key = (action_str, req_id)
        if key in seen:
            raise DeltaParseError(
                f"{source_hint}: duplicate {action_str} {req_id}"
            )
        seen.add(key)

        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[start:end].strip("\n")

        if action is DeltaAction.REMOVE and title is not None:
            body = f": {title}\n{body}".strip()
            title = None

        blocks.append(
            DeltaBlock(
                action=action,
                req_id=req_id,
                title=(title.strip() if title else None),
                body=body,
            )
        )
    return blocks
