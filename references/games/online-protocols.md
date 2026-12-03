# Online games: protocol documentation

Work only from captures the user is entitled to make: their own account and
device, a lab server, or an authorized test environment. The aim is a message
catalog and a description of the transport. Server rules cannot be derived
from one client's traffic.

## Steps

1. **Capture sources**
   - HAR/SAZ/qlog: `inspect_web_network_capture`.
   - Packet captures: `inspect_pcap_capture` (addresses, DNS, SNI, protocols)
     with `detail: "summary"` first; `inspect_packet_fields` and
     `inspect_packet_capture` for selected fields.
   - Preserve source digests across pages.
2. **Transport**: HTTPS, WebSocket, QUIC, custom TCP/UDP. Record endpoints, TLS
   server names, connection lifecycle, heartbeat interval where observed.
3. **Framing**: length prefixes, message ids, compression, sequence numbers,
   checksums. Report each as observed with example offsets.
4. **Serialization**: JSON, MessagePack, protobuf, FlatBuffers, custom. Prefer
   schemas the client declares (IL2CPP metadata, `.proto` descriptors in the
   package, JavaScript models) over schemas guessed from traffic.
   Use `scripts/schema_infer.py` for protobuf/MessagePack/JSON samples.
5. **Message catalog**: id, direction, fields, evidence, confidence
   ([../../templates/protocol-message-catalog.md](../../templates/protocol-message-catalog.md)).
6. **Coverage statement**: which features (login, matchmaking, store, chat) the
   capture exercised. Absence in a capture is not absence in the protocol.
7. **Encrypted payloads**: report opaque. Do not suggest key extraction from a
   live service.

## Do not

- Replay, fuzz or inject traffic against a production service without written
  authorization. Replay against the user's own lab server is fine.
- Describe how to gain advantage over other players from observed messages.
- Store session tokens, cookies or account identifiers found in captures.

## Client-authoritative findings

If the client computes prices, currency, cooldowns or hit results, report the
design weakness and a server-side fix for the developer. Do not supply an
exploit against a live service.

## Output

Transport and framing description, a message catalog ([template](../../templates/protocol-message-catalog.md)), coverage statement, and unknowns.

Report with [the evidence report format](../../templates/evidence-report.md): each finding has a type (observed, derived, inferred, unknown), evidence, boundary, confidence and unknowns, and every question is marked answered, partial or unresolved.
