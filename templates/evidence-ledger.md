# Evidence ledger

Keep one running ledger per investigation. Append a row for every observation
you rely on. In REA mode use the Evidence ID the tool returned; in portable mode
use `L1`, `L2`, ... and record the command and input digest.

| ID | Step | Tool or script and arguments | Input (name, SHA-256) | Result relied on (short excerpt) | Type |
| --- | --- | --- | --- | --- | --- |
| L1 | 1 | `inventory.py sample.apk` | sample.apk, <sha256> | member `assets/bin/Data/Managed/Metadata/global-metadata.dat` | observed |

Types: observed, derived, inferred, unknown. A claim without a ledger row is not
observed.

## Checkpoint (every 10 steps)

- Steps used: <n> of <budget>
- New facts since last checkpoint: <list or "none">
- Questions: <number> answered, <number> partial, <number> unresolved
- Decision: continue | report | ask the user to extend the budget

## Resume block (write this when work remains)

```
RESUME
Target and digests: <...>
Scope basis: <...>
Mode and budget used: <...>
Answered: <question numbers and finding IDs>
Open: <question numbers>
Next 5 steps: <tool or script, input, expected evidence>
Known dead ends: <what was tried and found nothing, with the bounds>
Files produced: <names>
```

Paste the resume block at the start of a new chat together with the report so
far. Do not paste secrets or captures.
