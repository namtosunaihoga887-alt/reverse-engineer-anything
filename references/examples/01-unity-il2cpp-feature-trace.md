# Example 1: daily-reward feature in the user's own IL2CPP game (REA mode)

> Synthetic example. It shows format and discipline. Names, digests, counts and tool output are invented for illustration; they are not results from a real target or tool run.

## Request

"I'm the developer of a Unity IL2CPP puzzle game. Here are the APK, global-metadata.dat and libil2cpp.so from the same release build. Trace how the daily-reward claim works on the client and tell me what you couldn't confirm."

## Preflight

Scope: own game. Capability: REA tools are listed. Mode: standard (15 steps).

## Plan card

1. Which types and methods implement the daily-reward claim?
2. Does the client compute the reward amount, or only display a server value?
3. What request does the claim send, as declared by the client?

## Steps (summary)

1. `open_binary` on the APK, then `inspect_artifact` summary: confirmed metadata and native library members (E1).
2. `inspect_il2cpp_metadata` summary, then types matching reward namespaces (E2).
3. `inspect_il2cpp_metadata` with `binary_path` set to the matching `libil2cpp.so` to link addresses (E3).
4. `analyze_function` and `build_call_path` from the claim method to the network layer (E4, E5).
5. Checkpoint at step 5: questions 1 and 3 answered, question 2 partial. Continue.

## Scope

The user's own game, supplied as APK, metadata and native library from one release build (digests recorded in the ledger). Static analysis only; nothing was executed.

## Questions

| # | Question | Status | Findings |
| --- | --- | --- | --- |
| 1 | Which types and methods implement the claim? | answered | F1, F2 |
| 2 | Is the reward amount computed on the client? | partial | F3 |
| 3 | What request does the claim send? | answered | F4 |

## Findings

### F1: Claim logic lives in two first-party types
- **Claim**: The metadata declares `DailyRewardService` and `RewardClaimRequest` in the game's own namespace, with 14 methods between them.
- **Evidence type**: observed
- **Evidence**: E2 (inspect_il2cpp_metadata, type listing for the reward namespaces)
- **Boundary**: Namespaces containing "Reward" or "Daily"; other namespaces were not listed.
- **Confidence**: high
- **Unknowns**: Reward code in differently named namespaces.

### F2: Address linking succeeded for 12 of 14 methods
- **Claim**: 12 of the 14 reward methods were linked to native addresses; 2 stayed unlinked.
- **Evidence type**: derived
- **Evidence**: E3 (link result counts for the reward types)
- **Boundary**: Reward types only; metadata and binary came from the same build per the digests.
- **Confidence**: high
- **Unknowns**: The 2 unlinked methods may be abstract or generic instantiations.

### F3: Reward amount appears to come from a server field
- **Claim**: The claim handler reads an `amount` field from a response object and passes it to the wallet; no tier table was seen in the traced methods.
- **Evidence type**: inferred
- **Evidence**: E4, E5 (decompiled handler and call path; decompiler output is a hypothesis)
- **Boundary**: Call paths from the claim method to depth 4.
- **Confidence**: medium
- **Unknowns**: A tier table loaded from remote config; server-side validation.

### F4: Claim request is a POST declared by the client
- **Claim**: The client builds a POST to a relative path ending in `/rewards/claim` with a body type `RewardClaimRequest`.
- **Evidence type**: observed
- **Evidence**: E2 (string literal), E5 (call path to the HTTP helper)
- **Boundary**: Strings in the reward namespaces only.
- **Confidence**: medium
- **Unknowns**: Headers and the base URL, which are set elsewhere.

## Limitations

Static analysis of one build. Decompiled pseudo-code is a hypothesis. Server rules and remote configuration were not visible. 2 methods remain unlinked.

## Closing note to the user

Answered 2 of 3 questions fully and 1 partly. Next 3 steps if you want more: trace where the base URL is set, list remote-config keys that mention rewards, compare with the previous release using `compare_functions`.
