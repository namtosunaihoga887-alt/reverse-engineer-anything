# Godot playbook

Scope rules: [00-scope-and-questions.md](00-scope-and-questions.md). Typical goals
on the user's own game or an offline title: document structure and assets, find
declared network endpoints, identify the engine version, check what a mod can
reach.

## 1. Identify

- A standalone `.pck`, or a `.pck` embedded in the executable. Run
  `python3 scripts/identify_bundle.py game.pck`: for a standalone file it prints
  the pack format and the engine version declared in the header.
- With REA, use the Godot PCK inventory in `../core/native-and-artifacts.md`.
- Exported projects also ship the engine runtime (a native executable or
  `libgodot*.so`) and often a `.so`/`.dll` for GDExtension or C# assemblies.

## 2. Inventory

List PCK members by path and size. Typical project content: scenes (`.tscn`,
`.scn`), scripts (`.gd`, `.gdc`, or tokenized variants), resources (`.tres`,
`.res`), imported assets under `.godot/imported` or `.import`, translations, and
`project.binary` or `project.godot` with settings. Record member counts by type.

## 3. Read what is readable

- `project.godot` or the binary project settings: name, main scene, feature
  tags, autoloads and input actions are declared there. Report as declared.
- Scripts exported as text can be read. Tokenized or compressed script exports
  are not decoded by this skill: report names, sizes and that the content is
  unknown.
- C# projects ship .NET assemblies; use the managed route
  (`inspect_managed_artifact`).
- GDExtension libraries are native; use the native route.

## 4. Network surface

Search readable scripts and project settings for URLs, host names, protocol
names and `HTTPRequest`, `WebSocketPeer`, `ENet` and multiplayer API usage.
Report found declarations; client code showing a call does not show the call
happens at runtime.

## 5. Encrypted packs

If a pack declares encryption or the directory is unreadable, the contents are
unknown. Do not suggest extracting an embedded key from a shipped game.

## Output

Container table, scene and script inventory, declared settings, declared network
usage, and a not-decoded list (tokenized scripts, encrypted members, imported
binary resources).
