# Example 2: protocol catalog from the user's own HAR (portable mode)

> Synthetic example. It shows format and discipline. Names, digests, counts and tool output are invented for illustration; they are not results from a real target or tool run.

## Request

"I exported a HAR from my own account on my own phone while logging in and opening the shop of a mobile game. Document the protocol for my fan wiki."

## Preflight

Scope: own account and device, documentation use. Capability: no REA tools; code execution available. Mode: standard.

## Plan card

1. Which hosts and endpoints does the client use?
2. What message formats are seen?
3. What does the capture not cover?

## Steps (summary)

1. `python3 scripts/har_summary.py game.har`: 3 hosts, 11 endpoint groups, one WebSocket host (L1).
2. Export two WebSocket frames per message type as hex files, then `python3 scripts/schema_infer.py pb --skip 0 frames/*.bin` (L2).
3. Compare candidate fields across 6 samples; vary one in-game action and re-capture (L3).

## Scope

The user's own account and device; documentation for personal use. HAR digest recorded in the ledger. No requests were sent.

## Questions

| # | Question | Status | Findings |
| --- | --- | --- | --- |
| 1 | Which hosts and endpoints are used? | answered | F1 |
| 2 | What message format do the realtime messages use? | partial | F2, F3 |
| 3 | What does the capture not cover? | answered | F4 |

## Findings

### F1: Three hosts, one for API, one CDN, one realtime
- **Claim**: The capture shows an HTTPS API host, a static-asset host and a WebSocket host; the API host serves 9 of the 11 endpoint groups.
- **Evidence type**: observed
- **Evidence**: L1 (har_summary.py game.har, host and endpoint tables)
- **Boundary**: One login and one visit to the shop in one session.
- **Confidence**: high
- **Unknowns**: Endpoints used by features not exercised.

### F2: Realtime frames are protobuf-like binary
- **Claim**: 6 of 6 sampled frames parse as protobuf wire format; candidate field 1 is a varint that differs per message type.
- **Evidence type**: inferred
- **Evidence**: L2 (schema_infer.py output for 6 frame files)
- **Boundary**: 6 frames from one session; compression and framing were handled before parsing.
- **Confidence**: medium
- **Unknowns**: Field names, signedness, and whether field 1 is a message id.

### F3: Field 3 changes with the item chosen in the shop
- **Claim**: In two captures that differed only by the shop item, only field 3 changed, which suggests it carries an item identifier.
- **Evidence type**: derived
- **Evidence**: L3 (diff of candidate fields across two captures)
- **Boundary**: Two captures; one varied action.
- **Confidence**: low
- **Unknowns**: Whether the value is an id or an index; encoding of larger ids.

### F4: Matchmaking and chat were not exercised
- **Claim**: The capture contains no matchmaking or chat traffic because those features were not used.
- **Evidence type**: observed
- **Evidence**: L1 (endpoint table shows no matchmaking or chat paths)
- **Boundary**: This capture only; the statement says nothing about the game.
- **Confidence**: high
- **Unknowns**: Protocol details for those features.

## Limitations

One session, one account. Payload bodies were not retained. Field meanings are inferred and unverified. Server behavior and rules cannot be derived from this capture. Tokens and session identifiers were excluded.
