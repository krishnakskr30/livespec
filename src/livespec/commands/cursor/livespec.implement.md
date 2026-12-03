# /livespec.implement

Execute the task list for a spec end to end.

## Preconditions

- `tasks.md` for the target slug exists.

## What to do

1. Adopt the **coder** persona (see `/livespec.role.coder`).
2. For each unchecked task in `tasks.md`, in order:
   1. Read the referenced REQs from `spec.md`.
   2. Read the plan for context.
   3. Implement the smallest change that satisfies the task.
   4. Add a `livespec: REQ-xxx` marker to the docstring or a top-of-function
      comment for every REQ this code implements.
   5. Add or update tests. Every REQ must have at least one test asserting its
      Acceptance criterion.
   6. Run the tests referenced in the Acceptance lines. If they fail, fix and
      retry (max 3 attempts per task). If still failing, stop and report.
   7. Check the task's box in `tasks.md`.
3. After all tasks are done, invoke `/livespec.role.reviewer` before drift-check.

## Do not

- Do not silently change acceptance criteria.
- Do not add REQ markers to code that does not implement the REQ.
- Do not proceed if the constitution is being violated — flag it and stop.

## Output

- A short summary of what was implemented and any deviations from the plan.
- A prompt to run `/livespec.drift <slug>` next.
