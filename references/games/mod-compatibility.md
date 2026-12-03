# Mod compatibility after a game update

Goal: tell the user what changed between two game versions that affects a mod
they own or maintain, for a single-player or private-server-free game. Scope
rules: [00-scope-and-questions.md](00-scope-and-questions.md). Does not cover mods
that alter fairness in live multiplayer.

## Inputs

- Old and new game builds (same platform and architecture).
- The mod's list of referenced game members (types, methods, fields, resource
  names). Ask the user to export it, or read it from the mod assembly with
  `inspect_managed_artifact`.

## Steps

1. **Version facts.** Record digests and declared versions of both builds
   (`identify_bundle.py`, `inventory.py`).
2. **Member inventories.**
   - Unity Mono: `inspect_managed_artifact` on `Assembly-CSharp.dll` for both builds.
   - Unity IL2CPP: `inspect_il2cpp_metadata` for both metadata files; compare type
     and method lists.
   - Other engines: compare script, resource and config member names and sizes.
3. **Diff the referenced surface only.** For each member the mod uses, classify:
   unchanged, renamed (candidate), signature changed, removed, behavior possibly
   changed (same name, different size or call graph via `compare_functions`).
4. **Rank breakage risk.** Removed or signature-changed members are certain
   breaks; renamed candidates need confirmation; behavior-changed members are
   risks.
5. **Report** using [../../templates/version-diff.md](../../templates/version-diff.md),
   limited to the mod's surface.

## Rules

- Renames are inferred unless a mapping exists; label them so.
- A removed string or type is not proof the feature was removed; it can have
  moved or been obfuscated.
- Say which parts were compared (names only, or code) and which were not.
- Do not hand over the vendor's new code. Describe the change and let the mod
  author adapt their own code.

## Output

Table: mod member, old signature, new status, evidence, confidence, suggested
action for the mod author.
