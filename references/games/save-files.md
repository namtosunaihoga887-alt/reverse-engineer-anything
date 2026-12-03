# Save files, settings and local databases

Goal: document what a file declares so the user can read, migrate, back up or
test it. Not to forge state for a live online account.

## Steps

1. **Identify the container**: magic bytes, compression, text format (JSON, XML,
   INI), binary format (protobuf, MessagePack, custom), SQLite. A quiescent
   snapshot is required; do not read a live database with its WAL.
2. **SQLite**: `inspect_sqlite_database`. Schema first, then selected tables.
3. **Structured text**: parse and report the key set, types and value ranges seen.
4. **Binary formats**: build a field table (offset, length, type, example values,
   confidence). Compare several saves that differ by one in-game action; a
   changed field is a lead, not a proof of meaning.
5. **Protobuf or MessagePack payloads**: use
   [../protocols/schema-reconstruction.md](../protocols/schema-reconstruction.md)
   and `scripts/schema_infer.py`.
6. **Integrity fields**: a checksum, MAC or signature is a declaration of
   integrity checking. Describe the location and apparent scope. Do not provide
   forged saves or bypasses for a service that validates them.
7. **Encryption or obfuscation**: report as encrypted/unknown. Do not suggest key
   extraction from a shipped client.

## Output

Format table plus an evidence line per field: observed values, how many samples,
evidence type, confidence, unknowns. Say which samples came from which game
version, since formats change between builds.
