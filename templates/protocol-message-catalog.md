# Protocol message catalog: <game or app, version>

Transport: <HTTPS / WebSocket / QUIC / custom>  Framing: <length prefix, ids>
Serialization: <JSON / MessagePack / protobuf / custom>
Capture sources: <own account / lab server / authorized test>, digests: <...>
Coverage: <features exercised: login, store, matchmaking, ...>

| Message id/name | Direction | Field | Number or key | Type (candidate) | Seen K/N | Meaning (if attached) | Evidence type | Confidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | C→S / S→C | | | | | | observed / inferred | |

Notes:

- Meaning is attached only where a varied-sample test or client declaration
  supports it.
- This catalog describes one session and version; server rules are unknown.
