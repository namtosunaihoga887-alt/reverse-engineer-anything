# Unity (Mono) playbook

1. `open_binary` on the player folder or APK; `inspect_artifact` summary lists
   assemblies and bundles.
2. Separate first-party assemblies (`Assembly-CSharp`, `Assembly-CSharp-firstpass`,
   project-named) from Unity, plugin and SDK assemblies before reading code.
3. `inspect_managed_artifact` on the first-party assemblies. Page types first,
   then read selected methods.
4. Trace one feature at a time (save, purchase flow, level load, config fetch)
   from a seed type or string. Summary first, then the chosen module.
5. Asset bundles: UnityFS inventory only; SerializedFile object decoding and
   decryption are not provided. Say so when the question needs object content.
6. Decompiled C# is a hypothesis. State which methods were read and which were
   only named. Obfuscated names are observed names; do not rename by guess.

## Practical details

- **Version**: `identify_bundle.py` on a UnityFS bundle prints the declared
  player version and engine revision. Record both; plugins and serialization
  differ between versions.
- **Assembly roles**: `Assembly-CSharp.dll` is the main game code;
  `Assembly-CSharp-firstpass.dll` holds early plugins; `UnityEngine*.dll` is the
  engine API; third-party SDKs ship their own DLLs. Report the share of code in
  each.
- **Obfuscation**: very short or non-printable identifiers and string
  encryption indicate an obfuscator. Report as observed names; do not rename by
  guess.
- **Mod loaders**: `BepInEx` or `MelonLoader` folders show the user's own mod
  setup; they are extension points, not part of the original game.
- **Save and config**: Unity writes under `%LOCALAPPDATA%Low\<studio>\<game>` on
  Windows and `Application.persistentDataPath` on mobile. Use
  [save-files.md](save-files.md) on copies.
- **Version diff**: compare member lists between builds for a mod or feature
  change ([mod-compatibility.md](mod-compatibility.md)).

Unknowns to keep: reflection and dynamic loading, runtime-downloaded
assemblies or bundles, remote config that changes behavior.

## Output

Assembly role table, feature traces (type, method, evidence, confidence), bundles inventoried, and unknowns.

Report with [the evidence report format](../../templates/evidence-report.md): each finding has a type (observed, derived, inferred, unknown), evidence, boundary, confidence and unknowns, and every question is marked answered, partial or unresolved.
