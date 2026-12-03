# AGENTS.md — Rules for agents working inside the LiveSpec repo

## What LiveSpec is
LiveSpec is a spec-driven development (SDD) framework itself. Agents editing this repo are
building the *tool* that other agents will use. Two rules follow from that:

1. **Dogfood the framework.** Any behavioral change to LiveSpec must be captured in
   `.livespec/` under this repo (once bootstrapped) before implementation.
2. **Keep the surface small.** LiveSpec ships four things: a CLI, a set of markdown
   templates, a set of slash commands, and a drift indexer. Do not add new subsystems
   without an accompanying design note and an updated `README.md` positioning table.

## Architecture (read in this order)
1. `src/livespec/cli.py` — Typer entrypoint. All user-visible behavior enters here.
2. `src/livespec/templates/` — greenfield and delta markdown templates. These are the
   *contract* between LiveSpec and the user's agent.
3. `src/livespec/commands/` — slash-command bundles per host agent (Cursor, Claude Code,
   Copilot). Cursor is the working target; the others are stubs.
4. `src/livespec/drift/` — deterministic indexer + report schema. Semantic drift stays
   in the slash-command layer (BYOA).
5. `src/livespec/delta/` — parser and sync for the brownfield delta workflow.
6. `examples/` — walking-skeleton demonstrations. Both examples are exercised by
   `tests/test_walking_skeleton.py`.

## Data contracts
- **REQ IDs** are stable, opaque, monotonic (`REQ-001`, `REQ-002`, ...). They live in
  HTML comments in `spec.md` and are referenced from source via `livespec: REQ-xxx`
  markers (docstring or comment).
- **Verdicts** are one of `ok | drifted | uncertain | orphan_spec | orphan_code`
  (see `src/livespec/drift/report.py`).
- **Delta actions** are one of `ADD | MODIFY | REMOVE` (see
  `src/livespec/delta/parser.py`).
- Report dataclasses expose `to_markdown()` and `to_dict()` — never inline JSON
  serialization elsewhere.

## Developer workflows

Install:
```bash
pip install -e '.[dev]'
```

Run CLI locally:
```bash
livespec --help
livespec init --agent cursor --path /tmp/demo
livespec drift-check --scope specs --project-root examples/toy_todo
```

Run tests:
```bash
pytest -q
```

## Practical guidance for agents

- Prefer editing templates and slash commands over writing new Python. LiveSpec's whole
  point is that most of the framework lives in markdown.
- When you add a new slash command, add it to `src/livespec/commands/cursor/` first,
  then update `src/livespec/init.py` so `livespec init` copies it.
- When you add a new CLI command, wire it in `cli.py` *and* add an assertion in
  `tests/test_cli_init.py` or `tests/test_walking_skeleton.py`.
- Never write a new drift verdict without extending `Verdict` in `drift/report.py` and
  `DriftReport.has_drift()`.
- Never break the `REQ-xxx` marker grammar. It's a public contract with users' code.
