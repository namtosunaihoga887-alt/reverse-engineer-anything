# <Target>: <question> (evidence report)

Date: <date>  Mode: <REA | portable | guide>  Budget used: <n of N steps>

## Scope

<Authorization basis in one or two sentences: own software, authorized scope,
offline study, CTF or defensive triage. Name the artifacts and their SHA-256.>

## Questions

| # | Question | Status | Findings |
| --- | --- | --- | --- |
| 1 | <question> | answered | F1 |
| 2 | <question> | partial | F2 |

Status values: answered, partial, unresolved.

## Findings

### F1: <short title>
- **Claim**: <one sentence>
- **Evidence type**: observed
- **Evidence**: <Evidence ID or local ID, file and location, or command plus input digest>
- **Boundary**: <what was searched or covered>
- **Confidence**: high
- **Unknowns**: <what would change the conclusion, or "none">

### F2: <short title>
- **Claim**: <one sentence>
- **Evidence type**: inferred
- **Evidence**: <the observations the inference rests on>
- **Boundary**: <...>
- **Confidence**: medium
- **Unknowns**: <...>

## Limitations

<Packed or encrypted parts, unsupported formats, partial coverage, runtime-only
behavior, external tool output used (tool, version, command, input digest).>

## Recommendations

<Developer-facing or next-step actions, each tied to a finding ID.>

## Resume

<Resume block from the ledger if work remains; otherwise "none".>

Field rules (checked by `scripts/report_check.py`): Evidence type is one of
observed, derived, inferred, unknown. Confidence is high, medium or low. Observed
and derived findings need evidence references. Inferred findings cannot be high
confidence. Unknowns may be omitted only for observed findings with high
confidence. Do not include tokens, keys or credentials.
