# /livespec.constitution

Author or revise the project constitution at `.livespec/memory/constitution.md`.

## What to do

1. Read the current `.livespec/memory/constitution.md`. If it is still the LiveSpec
   default template (contains the "define your architectural rules here" placeholder),
   ask the user 3–5 concise questions to elicit the real rules. Otherwise, only revise
   if the user asked for it.
2. Preserve the section headers (`1. Coding standards`, `2. Testing`, `3. Spec-driven
   change management`, `4. Architecture principles`, `5. Security & privacy`,
   `6. Explainability`). Add new sections only if needed.
3. Each rule must be *checkable* by a reviewer or by CI. Reject vague rules
   ("write clean code"). Prefer: "public functions are fully type-annotated
   (`mypy --strict` passes)".
4. Do not write code. Do not touch any file outside `.livespec/memory/`.

## Output

- Updated `.livespec/memory/constitution.md`.
- A one-paragraph summary of what changed, printed as chat output.
