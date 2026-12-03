# /livespec.tasks

Decompose the plan into an ordered task list at `.livespec/specs/<slug>/tasks.md`.

## Preconditions

- `plan.md` for the target slug exists.

## What to do

1. Adopt the **planner** persona.
2. Copy the `tasks.md` template if it does not exist.
3. Break the plan into small, verifiable tasks. Each task must:
   - Fit in a single `/livespec.role.coder` invocation.
   - Reference one or more REQ IDs from `spec.md`.
   - Have a clear artifact (a file created, a function added, a test passing).
4. Order tasks so that later tasks can only depend on earlier ones.
5. End with the standard Definition of Done block from the template.

## Do not

- Do not write code.
- Do not skip the drift-check task at the end.

## Output

- The tasks file path.
- A brief summary and a prompt to run `/livespec.implement <slug>` next.
