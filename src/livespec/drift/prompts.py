"""Prompt fragments used by ``/livespec.drift`` slash command.

The framework itself does not call an LLM. These helpers exist so the
``/livespec.drift`` command can be authored as a data-driven prompt: it can
read the deterministic report, embed it into a template, and hand the
template to whichever agent is hosting the user.
"""

from __future__ import annotations

from livespec.drift.report import DriftReport, RequirementDrift


SEMANTIC_DRIFT_TEMPLATE = """\
You are the LiveSpec drift auditor. Your job: verify that source code satisfies
each requirement in the deterministic drift report.

For each requirement below whose verdict is `ok`:
  1. Read the requirement's Statement and Acceptance in `spec.md`.
  2. Read the code in the referenced file(s).
  3. Decide one of:
     - `ok`         — code satisfies the requirement.
     - `drifted`    — code visibly violates the acceptance criterion.
     - `uncertain`  — you cannot tell from the code alone.
  4. Attach a one-sentence evidence line.

Do NOT downgrade `orphan_spec` or `orphan_code` verdicts.
Do NOT modify code.
Do NOT modify `spec.md`.

Deterministic report:
{report_json}

Output: an updated JSON report with the same shape as the input, one item per
requirement, plus a final markdown summary.
"""


def build_semantic_drift_prompt(report: DriftReport) -> str:
    return SEMANTIC_DRIFT_TEMPLATE.format(report_json=report.to_json())


def summarize_for_user(item: RequirementDrift) -> str:
    """One-line human summary of a drift item, for chat output."""
    location = ", ".join(item.files) if item.files else "(no marker)"
    return f"{item.req_id} [{item.verdict}] {location} — {item.evidence}"
