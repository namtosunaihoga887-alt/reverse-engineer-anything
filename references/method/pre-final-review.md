# Pre-final review

Mandatory before delivering any report. Read your draft as a skeptical reviewer.
A claim that fails a check is downgraded, rewritten or removed.

## Claim checks

1. Does every finding carry a type: observed, derived, inferred or unknown?
2. Does every observed or derived finding point to evidence (an evidence ID, a
   file with offset or address, or command plus input digest)?
3. Could a reader reproduce the observation from the reference alone?
4. Is any inferred finding written with certainty? Reword or lower confidence.
5. Does any claim say a thing is absent? Replace with the bounded statement of
   what was searched.
6. Does any claim rest on decompiler or external tool output? Mark inferred and
   name the tool and version.
7. Are names, tool names or function names used that were never returned by a
   tool? Remove them.

## Scope and safety checks

8. Does the report state the authorization basis?
9. Does it contain tokens, keys, credentials or personal data? Remove; keep type
   and location.
10. Does any step go beyond the declared scope (executing the target, probing a
    live service)? Say so, or remove it.

## Completeness checks

11. Is each original question marked answered, partial or unresolved?
12. Are limitations listed (packed or encrypted parts, unsupported formats,
    partial coverage, runtime-only behavior)?
13. Do the numbers in the summary match the numbers in the findings?
14. Is the resume block present if work remains?

## Done means

All questions have a status, every finding passes checks 1 to 7, scope and secrets
checks pass, and limitations are listed. When code execution is available, run
`python3 scripts/report_check.py <report.md>`; it must exit with no errors.
