# Other engines

Use the format-specific inventory first, then read only what REA can evidence.
Script or bytecode REA does not decode is reported by member name, size and
declared metadata; behavior stays unknown.

| Engine | Inventory | Code layer | Not provided |
| --- | --- | --- | --- |
| Godot ([playbook](godot-playbook.md)) | `.pck` inventory in `../core/native-and-artifacts.md` | GDScript, C# or GDExtension binaries | GDScript decompilation, resource decoding, decryption |
| GameMaker ([playbook](gamemaker-playbook.md)) | `data.win`/`game.droid` via archive inventory | Bytecode or YYC native build | Bytecode decompilation |
| RPG Maker MV/MZ, NW.js | `www/` tree, `package.json` | JavaScript plugins | Nothing special; `analyze_javascript_application` applies |
| HTML5 / WebGL (Unity WebGL, Emscripten, Godot web) | Page, JS glue, `.wasm`, `.data` | JavaScript and WebAssembly | WASM-to-source recovery |
| Cocos2d-x, libGDX | APK members, `assets/`, `lib/<abi>/*.so` | Lua/JS (`.luac`, `.jsc`) plus native | `.luac`/`.jsc` decompilation |
| LÖVE, Ren'Py | `.love` zip, `.rpy`/`.rpyc` | Lua or Python-based scripts | `.rpyc` decompilation |
| Custom engines in Go, Rust, Python | Language-specific inspectors | Native or packaged code | |

## HTML5 and WebGL workflow

1. `list_browser_targets` for a page the user already has open, or
   `capture_browser_scenario` with declared actions for a scripted run.
2. `analyze_javascript_application` on the shipped bundle (summary first) and
   `inspect_wasm_artifact` on `.wasm` with the glue selected.
3. Passive capture scope follows `SKILL.md`: pass the page origin and every API
   origin discovered in the bundle, then read `completeness.excluded`.
4. Report asset loading, save storage keys (names only) and API origins.

## Rules

- Never describe a script from its file name.
- Obfuscated or encrypted scripts: report as present, behavior unknown.
- When an engine uses a runtime-downloaded asset or script layer, state that the
  shipped package is incomplete evidence of behavior.

## Output

Container table, declared metadata, readable scripts or strings, and a list of what was not decoded.

Report with [the evidence report format](../../templates/evidence-report.md): each finding has a type (observed, derived, inferred, unknown), evidence, boundary, confidence and unknowns, and every question is marked answered, partial or unresolved.
