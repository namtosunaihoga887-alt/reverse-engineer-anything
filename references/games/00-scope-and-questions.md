# Games: scope, questions and routing

Entry point for any game target (PC, Android, iOS, HTML5, online). Read this
first, then open only the file that matches the engine or question.

## Scope

Proceed for:

- the user's own game, a game they hold rights to, or a client/employer game
  inside an agreed scope;
- offline or single-player titles studied for understanding, accessibility,
  mod compatibility, localization, save-file and asset-format documentation;
- file-format or protocol documentation for interoperability, and preservation
  of abandoned titles where the user holds the rights;
- authorized security review, CTF reversing challenges, and defensive analysis
  of suspicious game-related files (fake cheat loaders, trojaned mods).

Decline briefly, without lecturing, and offer the nearest legitimate task when
the goal is:

- bypassing or defeating anti-cheat, DRM, license, activation or trial checks;
- building or improving cheats, aimbots, ESP, bots or speed hacks for live
  multiplayer, or tampering with a live service, matchmaking, economy or
  another player's session;
- extracting other players' credentials, tokens or account data;
- copying proprietary code, art or audio into another product.

Understanding how a shipped client is structured is in scope. Turning that into
an advantage against other players or a live service is not. Anti-cheat
components may be inventoried and described (what loads, what is declared) but
not defeated. If ownership or scope is unclear, ask one short question: own
game, authorized scope, or offline study?

## Turn the request into a question

1. **Structure**: modules, scripts, scenes, game loop, state machine, save/load.
2. **Data**: which tables, assets and configs drive items, balance, quests,
   localization; how they are packaged and versioned.
3. **Saves and settings**: on-disk format; plain, compressed, signed or encrypted.
4. **Network surface**: endpoints, transport, message formats; which parts are
   client-authoritative by design.
5. **Version change**: what changed between two builds.
6. **Extension points**: hooks, script entry points and mod formats the game
   itself exposes.
7. **Third-party SDKs**: ads, analytics, payments, attribution, anti-tamper.
8. **Stability**: what a crash dump or log says.

## Routing

| Situation | Open |
| --- | --- |
| Unknown engine | [01-engine-identification.md](01-engine-identification.md) |
| Unity, IL2CPP (`GameAssembly`, `libil2cpp.so`, `global-metadata.dat`) | [unity-il2cpp-playbook.md](unity-il2cpp-playbook.md) |
| Unity, Mono (`Assembly-CSharp.dll`) | [unity-mono-playbook.md](unity-mono-playbook.md) |
| Unreal (`.pak`, `.utoc/.ucas`) | [unreal-playbook.md](unreal-playbook.md) |
| Godot | [godot-playbook.md](godot-playbook.md) |
| GameMaker | [gamemaker-playbook.md](gamemaker-playbook.md) |
| Cocos, libGDX, LÖVE, Ren'Py, RPG Maker, HTML5/WebGL | [other-engines.md](other-engines.md) |
| Windows PC game install | [windows-pc-games.md](windows-pc-games.md) |
| Mod broke after an update | [mod-compatibility.md](mod-compatibility.md) |
| APK/AAB/IPA game package | [android-ios-games.md](android-ios-games.md) |
| Save file, local database, settings | [save-files.md](save-files.md) |
| Captures from an online game | [online-protocols.md](online-protocols.md), then [../protocols/schema-reconstruction.md](../protocols/schema-reconstruction.md) |
| Third-party SDK or data-collection question | [../privacy/sdk-data-flow-audit.md](../privacy/sdk-data-flow-audit.md) |
| Suspicious loader, cheat tool, mod | [../defensive/yara-starter-pack.md](../defensive/yara-starter-pack.md) |
| Report to write | [../../templates/evidence-report.md](../../templates/evidence-report.md) |

## Reporting rule

Every conclusion states claim, evidence type (observed, derived, inferred,
unknown), Evidence ID, search boundary and remaining unknowns. Close with the
checklist from the first step marked answered, partially answered or
unresolved.
