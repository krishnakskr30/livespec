# /livespec.plan

Produce or update the technical plan at `.livespec/specs/<slug>/plan.md`.

## Preconditions

- `spec.md` for the target slug exists and has at least one REQ.

## What to do

1. Adopt the **planner** persona.
2. Read the constitution and the spec.
3. Copy the `plan.md` template if it does not exist.
4. Fill in Approach, Modules & data flow, Data model changes, Interfaces
   (mapping each interface row to specific REQ IDs), Dependencies, Rollout,
   and Risks & mitigations.
5. The Interfaces table MUST reference every REQ in `spec.md`. If a REQ is
   not mapped, either add an interface row for it, or explain why in Risks.
6. Prefer standard library and existing project dependencies. Justify every
   new third-party dependency.

## Do not

- Do not write task decompositions — those go in `tasks.md`.
- Do not write code.

## Output

- The plan file path.
- A brief summary and a prompt to run `/livespec.tasks <slug>` next.
