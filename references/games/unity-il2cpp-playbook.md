# Unity IL2CPP playbook

IL2CPP turns C# into native code plus a metadata file. Names live in the
metadata; logic lives in the native binary. The goal is to link the two without
claiming more than the evidence shows.

## Preconditions

- Files: `global-metadata.dat` (under `*_Data/il2cpp_data/Metadata/` or
  `assets/bin/Data/Managed/Metadata/`) and the matching native binary
  (`GameAssembly.dll`, `libil2cpp.so`, `UnityFramework`).
- Both must come from the same build and architecture. A mismatch is a finding,
  not something to coerce.

## Steps

1. **Metadata**: `inspect_il2cpp_metadata` for types, methods, string literals,
   namespaces and index ranges. Start with a summary and page selected ranges.
   No Unity install or execution is needed.
2. **Separate code ownership**: first-party namespaces versus Unity, SDK and
   plugin namespaces. Work first-party first.
3. **Link names to code**: call `inspect_il2cpp_metadata` again with the native
   file as `binary_path` to attach method addresses. Record how many methods
   linked and how many did not.
4. **Native analysis**: `open_binary` on the native file. Use linked addresses
   as seeds for `analyze_function`, `build_call_path` and `compare_functions`.
   Summary first; the full dossier stays retained under `parent_evidence_id`.
5. **Feature trace**: pick a seed (a string literal, a type name, a method name)
   and follow callers/callees. Mark indirect calls through the runtime's method
   tables as unknown unless resolved by evidence.
6. **Version diff**: compare metadata inventories between builds (types added,
   removed, renamed), then `compare_functions` on selected pairs.

## Limits to state

- Encrypted, stripped or custom-loaded metadata is unsupported; names are
  unknown, not recoverable by guessing.
- Generic instantiations and shared generics hide call targets; report partial
  coverage.
- Decompiled native pseudocode is a hypothesis about C#-like behavior, not the
  original source.
- Runtime-generated or server-delivered logic (hot update, Lua, remote
  assemblies) is outside the shipped binary.

## Output

Feature trace table: seed, method (metadata name), native address, callers,
callees, evidence ID, evidence type, confidence, unknowns.
