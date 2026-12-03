# Portable toolkit

All scripts are standard-library Python 3, read-only, and print observations or
candidates. They do not execute, extract to disk or contact a network. Run them
on copies of files. Output volume is capped; use the `--all` flag only for a
named question.

| Task | REA tool (if connected) | Script | Optional CLI | Notes |
| --- | --- | --- | --- | --- |
| Identify a file | `inspect_artifact` | `identify_bundle.py FILE` | `file` | Magic bytes and version markers |
| Inventory archive, APK, IPA, folder | `open_binary`, `inspect_artifact` | `inventory.py PATH` | `unzip -l`, `tar -tf` | Engine hints, native libs, hashes |
| Strings and indicators | `inspect_artifact` | `strings_scan.py FILE` | `strings` | Secrets reported by rule and offset only |
| ELF/PE/Mach-O summary | `open_binary` and `inspect_pe_*` | `binary_summary.py FILE` | `readelf`, `objdump`, `nm` | Headers, sections, imports; no disassembly |
| Network capture (HAR) | `inspect_web_network_capture` | `har_summary.py FILE.har` | `jq` | Endpoint table; values redacted |
| Network capture (pcap) | `inspect_pcap_capture` | none | `tshark` | Needs REA or tshark |
| iOS plist, IPA | `open_bundle_resources` | `plist_summary.py FILE` | `plutil` | Permissions, URL schemes, ATS |
| SQLite save or app data | `inspect_sqlite_database` | `sqlite_summary.py FILE.db` | `sqlite3` | Opened read-only |
| Protobuf, MessagePack, JSON samples | none | `schema_infer.py` | `protoc --decode_raw` | Candidate schema, inferred |
| SDK names | `search_android_classes` | `sdk_match.py NAMES` | none | Name match is not behavior |
| YARA triage | `inspect_yara_matches` | `lint_yara.py RULES` | `yara` | Lint is structural only |
| Report validation | none | `report_check.py REPORT.md` | none | Enforces finding fields |
| Self-test of the toolkit | none | `selftest.py` | none | Runs all scripts on fixtures |

## Needs REA or an external tool

Native function analysis and call paths, IL2CPP metadata linking to native code,
Android class and method tracing, managed decompilation, Hermes and Dart
decoding, runtime observation. In portable mode report these as not done, name
the tool that would do it (for example a managed decompiler, `jadx`, a Hermes
disassembler) and label any output the user pastes back as external.

## Habits

- Compute and record the SHA-256 of every input first (`inventory.py` does).
- Prefer the script summary; open raw output only for a specific question.
- If a script fails on a file, report the failure; do not guess the result.
- Never run the sample. Never extract an archive to execute its contents.
