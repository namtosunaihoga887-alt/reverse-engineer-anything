# Example 5: React Native APK triage with no REA tools (portable mode)

> Synthetic example. It shows format and discipline. Names, digests, counts and tool output are invented for illustration; they are not results from a real target or tool run.

## Request

"This is my own React Native Android app (release build). The assets/index.android.bundle doesn't look like JavaScript. What is it and how can I inspect it?"

## Preflight

Scope: own app. Capability: no REA tools in the tool list; code execution available, so portable mode. Mode: quick (5 steps).

## Plan card

1. What format is the bundle?
2. Which hosts and framework markers does the package declare?
3. How can the user inspect it further?

## Steps (summary)

1. `python3 scripts/capabilities.py`: Python 3, no decompilers on PATH (L1).
2. `python3 scripts/inventory.py app-release.apk`: React Native bundle hint, 2 ABIs, 3 DEX files (L2).
3. Extract the bundle in memory with the user's tooling and run `python3 scripts/identify_bundle.py index.android.bundle`: Hermes bytecode, version 84 (L3).
4. `python3 scripts/strings_scan.py index.android.bundle`: 6 API hosts, no secret-like markers matched (L4).

## Scope

The user's own release APK, static inspection only; digests recorded in the ledger.

## Questions

| # | Question | Status | Findings |
| --- | --- | --- | --- |
| 1 | What format is the bundle? | answered | F1 |
| 2 | Which hosts does it declare? | partial | F2 |
| 3 | How can the user inspect it further? | answered | F3 |

## Findings

### F1: The bundle is Hermes bytecode
- **Claim**: The bundle starts with the Hermes bytecode magic and declares bytecode version 84.
- **Evidence type**: observed
- **Evidence**: L3 (identify_bundle.py output: magic at offset 0, version field)
- **Boundary**: The first 12 bytes of the bundle.
- **Confidence**: high
- **Unknowns**: none

### F2: Six API hosts appear as strings
- **Claim**: Six hostnames are present as plain strings in the bundle; the strings scan matched no secret-like markers.
- **Evidence type**: observed
- **Evidence**: L4 (strings_scan.py host table and secret-marker section)
- **Boundary**: ASCII and UTF-16 strings of 6 or more characters; compressed or computed strings are not covered.
- **Confidence**: medium
- **Unknowns**: Hosts built at runtime; whether the six are all used.

### F3: Inspecting the bytecode needs an external disassembler
- **Claim**: Decoding Hermes bytecode needs an external disassembler matched to bytecode version 84; this toolkit does not decode it.
- **Evidence type**: derived
- **Evidence**: L1 (no decompiler on PATH) and L3 (version 84)
- **Boundary**: Tools present in this environment.
- **Confidence**: medium
- **Unknowns**: Which disassembler versions currently support version 84; check before relying on one.

## Limitations

The bundle's behavior is unknown: only strings and the header were read. Any disassembler output the user returns will be treated as external and inferred.
