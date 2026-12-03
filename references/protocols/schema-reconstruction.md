# Schema reconstruction (protobuf, MessagePack, JSON)

Goal: a repeatable way to turn captured payloads into a candidate schema with
honest confidence. Everything derived from traffic alone is inferred.

## Inputs you may use

Payloads from captures the user is entitled to make (own account/device, lab
server, authorized test). Strip transport framing first; decrypt or decompress
only when the client itself does so as a normal step and the user holds the
data legitimately. Never extract keys from a live service to read payloads.

## Order of evidence (strongest first)

1. A schema the client declares: `.proto` descriptors or generated classes in
   the package, IL2CPP metadata types, JavaScript models, FlatBuffers `.fbs`
   compiled artifacts. Use `inspect_android_class`, `inspect_il2cpp_metadata`,
   `analyze_javascript_application` to find them.
2. Server or SDK documentation the user is entitled to use.
3. Inference from payload samples (this guide).

## Workflow with `scripts/schema_infer.py`

1. Collect 10+ samples per message type, covering different actions and values.
   One sample shows almost nothing about optional and repeated fields.
2. Separate samples by endpoint or message id before inferring. Mixed message
   types in one run produce a misleading union.
3. Run:
   ```bash
   python3 scripts/schema_infer.py pb --skip 5 --tree samples/*.bin   # gRPC-framed protobuf
   python3 scripts/schema_infer.py msgpack samples/*.bin
   python3 scripts/schema_infer.py json samples/*.json
   ```
   Use `--hex` or `--b64` when samples are stored as text, `--skip N` for
   length prefixes (gRPC uses 5 bytes: flag plus 4-byte length).
4. Read the output as a hypothesis table:
   - `seen K/N` is how often the field appeared. A field in fewer than all
     samples may be optional, conditional or one-of.
   - `repeated` means a field repeated within one message in some sample.
   - Protobuf wire types do not reveal signedness, enum meaning, or
     float-versus-integer. The script lists the possibilities in comments.
   - A length-delimited field is classified by order: printable UTF-8 string,
     then clean nested message, then packed varints, then bytes. A string that
     parses as a message, or the reverse, can be misclassified.
5. Vary one thing per sample (change a name, change a count) and see which
   field moves. This is the main way to attach meaning to a field number.
6. Record each field in the message catalog template with evidence type and
   confidence ([../../templates/protocol-message-catalog.md](../../templates/protocol-message-catalog.md)).

## MessagePack and JSON

The script prints a shape tree: types per key and how often each key appears.
MessagePack maps with integer keys, extension types and arrays-as-structs are
common; those show as `int` keys or `ext(n)` and need client code to name them.

## Limits to state

- Field names are placeholders (`f1`, `f2`); real names are unknown unless the
  client declares them.
- Absent fields are unknown, not nonexistent.
- Samples from one account/version describe that session only.
- Compression, encryption and custom wrappers must be handled before the script;
  its failure to parse is a finding.

## Do not

- Replay or craft requests to a production service from the inferred schema
  without written authorization.
- Keep tokens, session ids or account ids from samples; redact before sharing.

## Output

Candidate schema marked inferred, per-field evidence and sample counts, the varied-sample tests run, and unknowns.

Report with [the evidence report format](../../templates/evidence-report.md): each finding has a type (observed, derived, inferred, unknown), evidence, boundary, confidence and unknowns, and every question is marked answered, partial or unresolved.
