# Worked examples

Short, synthetic walk-throughs of well-run investigations. Use them to copy the
shape, not the content. Every report-bearing example passes
`python3 scripts/report_check.py`, and `scripts/selftest.py` checks that.

| File | Mode | Shows |
| --- | --- | --- |
| [01-unity-il2cpp-feature-trace](01-unity-il2cpp-feature-trace.md) | REA | Feature trace in the user's own IL2CPP game, with honest unknowns |
| [02-har-protocol-catalog](02-har-protocol-catalog.md) | Portable | Protocol catalog from the user's own HAR, WebSocket included |
| [03-sdk-privacy-audit](03-sdk-privacy-audit.md) | Portable | SDK and data-flow review with consent comparison |
| [04-ctf-crackme](04-ctf-crackme.md) | Portable | Crackme fast path with a solver |
| [05-portable-apk-triage-no-rea](05-portable-apk-triage-no-rea.md) | Portable | React Native APK triage with no REA tools |
| [decline-example](decline-example.md) | Any | Declining an out-of-scope request without a lecture |

Common shape: Request, Preflight, Plan card, Steps, then the report sections the
validator checks (Scope, Questions, Findings, Limitations).
