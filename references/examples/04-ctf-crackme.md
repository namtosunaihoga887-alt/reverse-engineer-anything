# Example 4: beginner CTF crackme (portable mode)

> Synthetic example. It shows format and discipline. Names, digests, counts and tool output are invented for illustration; they are not results from a real target or tool run.

## Request

"Crackme from a beginner CTF (reversing category). It asks for a key and prints Correct or Wrong. Help me find the check."

## Preflight

Scope gate: CTF challenge, solving is in scope. Mode: standard. A real product's license check would not pass this gate.

## Plan card

1. Where is the decision between the success and failure messages?
2. What class of check is it?
3. What input is accepted, and was it verified?

## Steps (summary)

1. `python3 scripts/binary_summary.py crackme`: 64-bit ELF, imports include `strcmp`-like and `puts` (L1).
2. `python3 scripts/strings_scan.py crackme --grep 'Correct|Wrong'`: both messages found (L2).
3. The user pasted the disassembly of the routine that references both messages (user-supplied, unverified). The loop XORs each input byte with a rolling key and compares to a constant table (L3).
4. Modeled the check as a short script; solved by inverting the transform (no solver needed).
5. The user ran the candidate key in their own sandbox and reported Correct (user-supplied).

## Scope

CTF practice binary supplied by the user; static analysis plus the user's own sandbox run. The target was not executed by the assistant.

## Questions

| # | Question | Status | Findings |
| --- | --- | --- | --- |
| 1 | Where is the success or failure decision? | answered | F1 |
| 2 | What class of check is it? | answered | F2 |
| 3 | What key is accepted, and was it verified? | answered | F3 |

## Findings

### F1: The decision routine references both messages
- **Claim**: One routine references both the success and the failure string.
- **Evidence type**: observed
- **Evidence**: L2 (strings_scan.py offsets) and L3 (user-supplied disassembly of the routine)
- **Boundary**: The two message strings only; other routines were not read.
- **Confidence**: medium
- **Unknowns**: Other code paths that print the same messages.

### F2: Per-byte transform compared to a constant table
- **Claim**: The routine XORs each input byte with a rolling key and compares the result to a 12-byte table.
- **Evidence type**: derived
- **Evidence**: L3 (user-supplied disassembly, read line by line)
- **Boundary**: The decision routine only.
- **Confidence**: medium
- **Unknowns**: Whether the user's disassembly was complete.

### F3: Recovered key accepted in the user's sandbox
- **Claim**: Inverting the transform produced a 12-character key that the user reports the binary accepted.
- **Evidence type**: observed
- **Evidence**: L4 (script output with the recovered key and the user's report of the run, user-supplied)
- **Boundary**: One run in the user's environment.
- **Confidence**: medium
- **Unknowns**: The assistant did not execute the binary; the result is user-supplied.

## Limitations

The assistant did not run the binary. Disassembly came from the user and was not independently verified. Other accepted keys may exist.
