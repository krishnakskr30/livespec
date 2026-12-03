# LiveSpec

**An integrated spec-driven development (SDD) framework: agent-agnostic CLI, role-based agent personas, living specs with automated drift detection, and a brownfield delta workflow.**

LiveSpec is a Python CLI plus a set of markdown templates and slash-command bundles. It runs alongside whichever AI coding agent you already use (Cursor first-class in v0.1; Claude Code / Copilot as stubs).

---

## Why LiveSpec exists

Every open-source SDD framework in 2026 makes one bet. LiveSpec integrates **five** angles that no single existing framework combines:

| Angle | Existing framework closest to it | What LiveSpec adds |
|---|---|---|
| A. Agent-agnostic Python CLI | GitHub Spec Kit | Same base + everything below |
| B. Role-based agent personas (planner / coder / reviewer / tester) | BMAD-METHOD (21+ roles) | Minimal 4-role subset shipped as slash-command personas — no runtime, no lock-in |
| C. Living specs with automated drift detection | Augment Cosmos (commercial) | Open-source, deterministic marker-based drift + BYOA semantic drift |
| D. Brownfield delta workflow (ADD / MODIFY / REMOVE) | OpenSpec (Node) | Python-native, and drift-check works on both greenfield and delta paths |
| E. Worked case study (rule-constrained clustering) | (none) | Ships in `examples/clustering_case_study/` |

**Core thesis:** the biggest real-world SDD failure mode is spec drift. Every other pain (waterfall-in-markdown, token tax, verification gap) is downstream of drift. Fix drift, and SDD stops being ceremony.

---

## Install

```bash
pip install -e '.[dev]'   # from a clone
# or, once published:
# pip install livespec
```

Requires Python 3.9+.

## Quickstart

Bootstrap a LiveSpec project in your repo, targeting Cursor:

```bash
livespec init --agent cursor --path .
```

This creates:

```
.livespec/
├── memory/
│   └── constitution.md        # architectural guardrails
├── specs/                     # one folder per feature
└── changes/                   # one folder per brownfield delta
.cursor/commands/
├── livespec.constitution.md
├── livespec.specify.md
├── livespec.plan.md
├── livespec.tasks.md
├── livespec.implement.md
├── livespec.change.md
├── livespec.drift.md
├── livespec.role.planner.md
├── livespec.role.coder.md
├── livespec.role.reviewer.md
└── livespec.role.tester.md
```

Then run these slash commands inside Cursor in order:

1. `/livespec.constitution` — set architectural rules
2. `/livespec.specify <feature>` — capture requirements with `REQ-xxx` IDs
3. `/livespec.plan` — technical blueprint
4. `/livespec.tasks` — decomposed task list
5. `/livespec.implement` — the coder persona works through tasks
6. `/livespec.drift` — semantic drift audit (uses your agent)

And from the terminal:

```bash
livespec drift-check --scope specs --project-root .
# exits non-zero if any REQ is drifted or orphaned
```

## Brownfield workflow

For an existing codebase, start with a delta instead of a full spec:

```bash
livespec change new add-requires-solo
# scaffolds .livespec/changes/add-requires-solo/{proposal,delta-spec,migration-notes}.md
```

Inside Cursor:

```
/livespec.change add-requires-solo
/livespec.plan add-requires-solo
/livespec.implement add-requires-solo
```

Then merge the delta into the spec tree:

```bash
livespec sync add-requires-solo
livespec drift-check --scope all --project-root .
```

## CLI reference

```
livespec init          --agent {cursor,claude_code,copilot} --path <dir>
livespec change new    <slug> [--path <dir>] [--force]
livespec drift-check   [--scope {specs,changes,all}] [--project-root <dir>] [--format {markdown,json}]
                       [--fail-on-drift/--no-fail-on-drift] [--write-report]
livespec sync          <change-slug> [--project-root <dir>] [--target <spec-slug>] [--dry-run]
livespec status        [--project-root <dir>]
```

## The `REQ-xxx` contract

- Every requirement has a stable, opaque, monotonic ID (e.g. `REQ-001`).
- REQ IDs are declared inside `spec.md` as HTML comments and/or headings:
  ```markdown
  <!-- REQ-001 -->
  ### REQ-001: Add a todo item
  ```
- Code that implements a REQ MUST reference it via a `livespec: REQ-xxx` marker:
  ```python
  def add_todo(item: str) -> Todo:
      """Add a new todo item.

      livespec: REQ-001
      """
      ...
  ```
- The drift indexer scans both sides and emits verdicts:
  - `ok`          — spec has REQ, code has marker.
  - `orphan_spec` — spec has REQ, code has no marker.
  - `orphan_code` — code marker exists, no matching REQ in any spec or in-flight delta.
  - `drifted`     — semantic check via `/livespec.drift` says code violates acceptance criteria.
  - `uncertain`   — semantic check inconclusive.

## Examples

- [`examples/toy_todo/`](examples/toy_todo/) — a 5-minute end-to-end walkthrough of the greenfield flow.
- [`examples/clustering_case_study/`](examples/clustering_case_study/) — a worked case study applying LiveSpec to a rule-constrained clustering pipeline, with a brownfield delta and a seeded drift.

## What LiveSpec is NOT (v0.1 non-goals)

- Not an autonomous multi-agent runtime. Roles are slash-command personas; your agent (Cursor / Claude Code / Copilot) still drives every phase.
- Not an EARS / SMT-solver formal-methods system. If you need Kiro's rigor, use Kiro.
- Not a full IDE. LiveSpec runs on top of whatever you already have.
- Not an auto-fixer. Drift check and reviewer emit reports; they do not modify your code.

## Comparison in one sentence per framework

- **GitHub Spec Kit** — LiveSpec keeps the constitutional CLI and adds drift, roles, and deltas.
- **OpenSpec** — LiveSpec keeps the delta workflow and adds drift and a Python-native CLI.
- **Amazon Kiro** — LiveSpec is agent-agnostic and repo-native, trading formal SMT rigor for portability.
- **Augment Cosmos** — LiveSpec is the open-source living-spec analog.
- **BMAD-METHOD** — LiveSpec ships 4 roles as slash-command personas rather than 21+ agents.

## License

MIT. See [LICENSE](LICENSE).
