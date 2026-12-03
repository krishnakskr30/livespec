# /livespec.specify

Create or update a feature spec under `.livespec/specs/<NNN-slug>/spec.md`.

## Preconditions

- `.livespec/memory/constitution.md` exists and is not the default template.
- You have received a feature description from the user (in chat, or in the
  command argument).

## What to do

1. Adopt the **planner** persona (see `/livespec.role.planner` if in doubt).
2. Determine the next `NNN` by inspecting `.livespec/specs/` (start at 001).
3. Choose a short kebab-case slug based on the feature name.
4. Copy the greenfield `spec.md` template if the directory does not yet exist.
5. Fill in Summary, Non-goals, and Requirements. Every REQ:
   - Uses a monotonically increasing `REQ-xxx` ID that has NEVER been used before
     in this project (check every existing `spec.md` and every archived change).
   - Has a `**Statement.**` that is a single testable imperative sentence.
   - Has an `**Acceptance.**` that is a concrete command producing a checkable
     result (a pytest node, an HTTP request, an exit code — not a vibe).
6. If any requirement is unclear, add it to "## Open questions" instead of
   guessing.

## Do not

- Do not write any code.
- Do not write `plan.md` or `tasks.md` — those are separate phases.
- Do not reuse or reorder REQ IDs.
- Do not modify `.livespec/memory/constitution.md`.

## Output

- The spec file path.
- A one-paragraph summary of the requirements you drafted.
- A prompt to run `/livespec.plan <slug>` when the user is ready.
