# Unreal Engine playbook

REA inventories containers and analyzes native code; it does not decode cooked
Unreal assets or Blueprints. Keep the playbook to what can be evidenced.

## Steps

1. **Package inventory**: `open_binary` plus `inspect_artifact` on the install
   or package. List `Paks` (`.pak`), IoStore (`.utoc`/`.ucas`), `Engine/`,
   `Binaries/`, plugin folders and `*.uplugin`/`*.uproject` files if present.
2. **Encryption status**: note which containers declare encryption or have an
   unknown directory. Encrypted members have unknown content identity. Do not
   suggest key extraction from a shipped game.
3. **Executable**: native analysis of the main module and of game-specific DLLs
   or `.so` files. Use `inspect_pe_imports`, `inspect_pe_resources`,
   `inspect_binary_hardening`, then `open_binary`.
4. **Engine version and modules**: report only what strings, version resources
   or plugin descriptors state. Do not infer a version from folder layout.
5. **Plugins and SDKs**: list `*.uplugin` names and linked third-party SDKs
   (online subsystem, analytics, anti-tamper). Anti-cheat is inventoried, not
   analyzed for evasion.
6. **Command line and config**: report declared `.ini` files and command-line
   switches seen in strings or config files; mark behavior unknown unless code
   evidence supports it.
7. **Version diff**: compare package inventories (added/removed/changed
   members by hash and size) and native function sets between builds.

## Unknowns to keep

- Cooked asset semantics, Blueprint logic, gameplay rules stored in assets.
- Contents of encrypted or compressed-with-unknown-scheme containers.
- Server-side validation and economy rules.

## Output

Container table (name, kind, size, encryption status, member count, coverage),
module/plugin list with evidence, and an explicit "not decoded" list.
