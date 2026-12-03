# clustering_case_study — retro-spec of a rule-constrained clustering pipeline

This example is the flagship LiveSpec walkthrough. It demonstrates every angle
of the framework on a self-contained, domain-neutral pipeline that groups
members under hard rules (pairwise rule evaluation + connected-component
clustering + singleton merging).

## What this example proves

- **A. Agent-agnostic CLI base** — the whole example is driven by `livespec init`,
  `livespec change new`, `livespec drift-check`, `livespec sync`.
- **B. Role-based agent personas** — the slash commands under `.cursor/commands/`
  (installed by `livespec init`) let you replay each phase inside Cursor.
- **C. Living specs with drift detection** — this example ships with a
  **seeded orphan drift** (see below). Run drift-check and it will fail; fix the
  code marker and it will pass.
- **D. Brownfield delta workflow** — includes an approved delta
  (`.livespec/changes/strengthen-requires-solo/`) that MODIFY-s REQ-004 and
  ADD-s REQ-006. Merge it into the spec tree with `livespec sync`.
- **E. Realistic conventions** — the code and constitution follow common
  production conventions: dataclasses, reason codes as strings, hard-rule
  enforcement in a separate module.

## Layout

```
clustering_case_study/
├── .livespec/
│   ├── memory/constitution.md
│   ├── specs/001-clustering/{spec,plan,tasks}.md
│   └── changes/strengthen-requires-solo/{proposal,delta-spec,migration-notes}.md
├── src/
│   ├── models.py
│   ├── rule_engine.py
│   └── clustering.py
└── tests/test_clustering.py
```

## Walkthrough

### 1. Deterministic drift-check (initial state)

```bash
livespec drift-check --scope specs --project-root examples/clustering_case_study
```

Expected: exit non-zero. Requirement 005 is present in `spec.md` but its
corresponding code marker is missing from `src/clustering.py`. This is the
**seeded orphan drift** and it demonstrates that the deterministic indexer
catches missing markers without any LLM involvement.

To fix, add the appropriate `livespec:` marker to
`_merge_compatible_singletons` in `src/clustering.py` and rerun.

### 2. Brownfield delta review

`.livespec/changes/strengthen-requires-solo/delta-spec.md` proposes:

- ADD **REQ-006** — `evaluate_pair_rules` MUST reject a pair with
  `REQUIRES_SOLO` as its first check, before any other rule (region, category,
  etc.) can fire. This makes the reason code trustworthy for downstream audit.

### 3. Apply the delta

```bash
livespec sync strengthen-requires-solo --project-root examples/clustering_case_study
```

This mutates `spec.md`: REQ-004's body is replaced, and a new REQ-006 section is
appended.

### 4. Rerun drift-check on the merged spec

```bash
livespec drift-check --scope all --project-root examples/clustering_case_study
```

Expected: REQ-006 now appears as `orphan_spec` because the delta added a new
requirement whose code marker doesn't exist yet. This is exactly the state a PR
would be in mid-implementation: **the drift-check is a ratchet that prevents
merging until every REQ has a matching marker**.

## Applying LiveSpec to your own project

This example is intentionally self-contained so the LiveSpec repo stays
standalone and runnable. To apply the same workflow to an existing codebase,
point `--project-root` at that repo, retro-spec the modules you care about into
`.livespec/specs/`, and add `livespec: REQ-xxx` markers to the functions that
implement each requirement.
