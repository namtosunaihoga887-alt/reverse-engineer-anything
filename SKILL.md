---
name: reverse-engineer-anything
description: Evidence-first reverse engineering of shipped software the user owns or is authorized to examine. Covers native binaries, managed assemblies, Electron/JavaScript apps, Android and iOS apps, websites, game clients (Unity, Unreal, Godot, GameMaker, HTML5), online-game protocols from the user's own captures, firmware and packages. Use it to explain features, trace code paths, compare versions, document file formats and protocols, audit SDK data flows, triage suspicious files defensively, or solve CTF crackmes. Runs on REA tools when connected, otherwise on bundled portable Python scripts. Not for ordinary source-code analysis, cheats, anti-cheat or license bypass, or malware.
metadata:
  version: "63"
  local_release: "2.0.0"
---

# Reverse Engineer Anything

Answer questions about software from the artifacts it ships, and prove each
answer with evidence. Every conclusion states what was observed, what was
derived, what was only inferred, and what is unknown.

## 1. Preflight (before any tool call)

Details: [preflight](references/method/preflight.md).

1. **Scope.** Proceed for the user's own software, an authorized scope, offline
   study, interoperability, defensive triage or a CTF/crackme. If the target's
   owner or the goal is unclear, ask one short question. Decline briefly and
   offer the closest legitimate task for: anti-cheat/DRM/license/trial bypass,
   cheats or bots for live multiplayer, tampering with a live service or another
   person's session, extracting other people's credentials or data, copying
   proprietary code or assets, building malware.
2. **Capability.** Pick exactly one mode:
   - **REA mode**: REA tools are connected. Read
     [rea-connection](references/core/rea-connection.md), then
     [rea-target-routes](references/core/rea-target-routes.md).
   - **Portable mode**: no REA tools but code execution exists. Run
     `python3 scripts/capabilities.py`, then follow
     [portable toolkit](references/portable/toolkit.md).
   - **Guide mode**: no tools at all. Give the user exact commands to run and
     analyze what they paste back, labeled as user-supplied and unverified
     ([capability check](references/portable/capability-check.md)).
3. **Questions and budget.** Restate the request as numbered questions. Pick
   `quick`, `standard` or `deep`
   ([modes and budgets](references/method/modes-and-budgets.md)). Default:
   `standard`.

## 2. Route

Open only the file the row names.

| Target or situation | Open |
| --- | --- |
| Unknown file | `scripts/identify_bundle.py`, then `scripts/inventory.py` |
| Game, engine unknown | [games/00-scope-and-questions](references/games/00-scope-and-questions.md), [engine identification](references/games/01-engine-identification.md) |
| Unity IL2CPP / Unity Mono | [il2cpp](references/games/unity-il2cpp-playbook.md) / [mono](references/games/unity-mono-playbook.md) |
| Unreal | [unreal](references/games/unreal-playbook.md) |
| Godot / GameMaker / other engines | [godot](references/games/godot-playbook.md) / [gamemaker](references/games/gamemaker-playbook.md) / [other](references/games/other-engines.md) |
| Windows PC game install | [windows-pc-games](references/games/windows-pc-games.md) |
| Android or iOS game package | [android-ios-games](references/games/android-ios-games.md) |
| Save file, settings, local database | [save-files](references/games/save-files.md) |
| Mod broke after an update | [mod-compatibility](references/games/mod-compatibility.md) |
| Online game or app captures (HAR, pcap) | [online-protocols](references/games/online-protocols.md), then [schema reconstruction](references/protocols/schema-reconstruction.md) |
| Website or web app | [websites](references/web-and-apps/websites.md) |
| Android app / iOS app | [mobile-apps](references/web-and-apps/mobile-apps.md) / [ios-apps](references/web-and-apps/ios-apps.md) |
| React Native (Hermes) / Flutter (Dart) | [react-native-hermes](references/mobile-frameworks/react-native-hermes.md) / [flutter-dart](references/mobile-frameworks/flutter-dart.md) |
| Desktop app (Electron, native, .NET, Go, Rust, Python) | [desktop-apps](references/web-and-apps/desktop-apps.md) |
| SDKs, permissions, data flow, privacy review | [sdk-data-flow-audit](references/privacy/sdk-data-flow-audit.md) |
| Suspicious loader, fake cheat tool, trojaned mod | [yara-starter-pack](references/defensive/yara-starter-pack.md) |
| Dynamic observation of the user's own Android build | [own-app lab](references/labs/android-own-app-lab.md) |
| CTF, crackme, training binary | [ctf-mode](references/ctf/ctf-mode.md) |
| Want to see a finished investigation | [examples](references/examples/README.md) |
| Everything else, or REA core guides | [INDEX](references/INDEX.md) |

## 3. Rules that always apply

- **Evidence labels.** `observed` (read directly from the artifact or a tool
  result), `derived` (computed from observed facts), `inferred` (best
  explanation, not shown), `unknown`. Inferred conclusions never get high
  confidence.
- **Static first.** Do not execute the target unless the user declared it and an
  isolated environment exists. Prefer inventory and parsers to guessing from
  names or layout.
- **Summary first.** Start with overviews and inventories; page into detail
  only for a concrete question.
- **Bounded negatives.** A search that finds nothing is bounded by what was
  searched. Never state that a feature does not exist.
- **External output is a hypothesis.** Decompiler or third-party tool output is
  not evidence of source. Record tool, version, command and input digest.
- **Secrets.** Never print, store or repeat tokens, keys or credentials found in
  artifacts or captures. Report type, location and rule id only.
- **No invention.** Use only tool names, parameters and files that exist. If a
  needed tool is missing, say so and use the portable route.
- **Stop rules.** Stop when two consecutive steps add no new fact or the budget
  is used. Report what is left.

## 4. Work loop

1. Fill the [investigation card](templates/investigation-card.md): questions,
   scope basis, mode, budget.
2. Inventory, identify, narrow, corroborate. One question at a time.
3. Log each finding in the [evidence ledger](templates/evidence-ledger.md) as it
   is made. Checkpoint every 10 tool calls or script runs.
4. Run the [pre-final review](references/method/pre-final-review.md). It is
   mandatory and can downgrade or remove claims.
5. Deliver with the [evidence report](templates/evidence-report.md) format. When
   code execution exists, check it: `python3 scripts/report_check.py report.md`.
6. If work remains, finish with the ledger's resume block so a new chat can
   continue.

## 5. Portable toolkit (standard-library Python 3, read-only)

`capabilities.py`, `identify_bundle.py`, `inventory.py`, `strings_scan.py`,
`binary_summary.py`, `har_summary.py`, `plist_summary.py`, `sqlite_summary.py`,
`schema_infer.py`, `sdk_match.py`, `lint_yara.py`, `report_check.py`,
`selftest.py`. Run them on copies, never on the target in place. Output is
observation or candidate, not conclusion. Usage:
[toolkit](references/portable/toolkit.md).

Platform notes for Claude, ChatGPT and Gemini:
[platform-notes](references/portable/platform-notes.md).
