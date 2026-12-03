# /livespec.drift

Run semantic drift detection for one or more specs.

This is the BYOA (bring-your-own-agent) mode of drift-check. The deterministic
mode is available via the terminal as `livespec drift-check --scope specs`.

## What to do

1. Run `livespec drift-check --scope specs --format json --no-fail-on-drift`
   from the terminal and read the JSON output. This gives you every REQ, its
   marker locations in code (if any), and any deterministic verdicts (orphans).
2. For each REQ with verdict `ok` in the deterministic report, verify semantically:
   - Read the REQ's Statement and Acceptance from the spec.
   - Read the code at each marker location.
   - Decide whether the code satisfies the acceptance criterion. If the
     Acceptance is a runnable command (pytest node, curl, etc.), you MAY run it
     in a terminal to check.
   - Emit one of: `ok`, `drifted`, `uncertain`. Attach a one-sentence evidence
     line.
3. For REQs already flagged `orphan_spec` (spec but no code) or `orphan_code`
   (code marker but no matching REQ), do not override; just include them.
4. Write the final report to `.livespec/specs/<slug>/drift-report.md` matching
   the `drift-report.md` template shape.
5. If any REQ is `drifted`, stop and print a summary of what to fix.

## Do not

- Do not modify code in this phase.
- Do not modify `spec.md`.
- Do not silently mark uncertain REQs as `ok`.

## Output

- Path to the drift report.
- A short summary of counts by verdict.
