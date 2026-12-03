# Change Proposal: strengthen-requires-solo

## Motivation
`evaluate_pair_rules` currently checks `requires_solo` after several other
rules (region, category, schedule). This means the reason code
`REQUIRES_SOLO` is only reported when no earlier rule fired — a pair that
violates both `requires_solo` and `region_id` reports `REGION_MISMATCH` instead
of `REQUIRES_SOLO`. Downstream audit and review tooling need
`REQUIRES_SOLO` to be reported whenever it applies, unconditionally, because
that flag has legal/policy weight the other rules do not.

## Summary of change
Make `requires_solo` a short-circuit check that fires before any other rule.

## Impact
- Users: no behavior change for well-formed inputs; reason codes become more
  reliable for edge cases (a pair rejected for multiple reasons will now
  surface `REQUIRES_SOLO` first).
- Callers of existing APIs: no signature change.
- Data / storage: none.
- Observability / metrics: `REQUIRES_SOLO` reason code will appear more often
  in traces where the pair also violates another rule.

## Alternatives considered
- Do nothing. Rejected — audit tooling needs `REQUIRES_SOLO` unconditionally.
- Rename `REQUIRES_SOLO` to `REQUIRES_SOLO_PRIMARY` and add it alongside
  other reasons. Rejected — reason codes are single-string in this codebase;
  splitting them would leak into every downstream consumer.

## Out of scope
- Downstream optimization changes.
- Scoring pipeline changes.
- Splitting reason codes into a list per rejection.

## Linked artifacts
- Prior spec: `.livespec/specs/001-clustering/spec.md`
- Delta detail: `delta-spec.md`
- Migration steps: `migration-notes.md`
