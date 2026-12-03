# Delta Spec: <slug>

<!--
The delta is a machine-parseable diff over existing requirements. It uses
three block types: ADD, MODIFY, REMOVE.

Grammar (case-sensitive):

    ## ADD REQ-<NEW-ID>: <title>
    Statement...
    **Acceptance.** ...
    **Notes.** ... (optional)

    ## MODIFY REQ-<EXISTING-ID>: <optional new title>
    **Before.** <describe or quote the old statement>
    **After.**  <the new statement>
    **Acceptance.** <optional; overrides the old acceptance criteria>

    ## REMOVE REQ-<EXISTING-ID>
    **Reason.** <why it's being retired; link to any superseding REQ>

`livespec sync <slug>` parses this file and applies it to the target spec's
`spec.md`. If the target spec cannot be inferred, pass `--target <spec-slug>`.
-->

## ADD REQ-<NNN>: <short imperative title>
**Statement.** The system MUST ...

**Acceptance.** `pytest tests/... -q` passes.

**Notes.** Optional. Rationale and edge cases.

## MODIFY REQ-<EXISTING-ID>: <optional revised title>
**Before.** Old statement quoted verbatim, or a paraphrase.

**After.** New statement.

**Acceptance.** Optional; overrides the old acceptance criteria.

## REMOVE REQ-<EXISTING-ID>
**Reason.** Superseded by REQ-<NEW-ID>, or no longer applicable because ...
