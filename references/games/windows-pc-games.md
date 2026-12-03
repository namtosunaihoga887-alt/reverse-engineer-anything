# Windows PC game installs

For a game installed on Windows (Steam, GOG, Epic, store apps, standalone).
Scope rules: [00-scope-and-questions.md](00-scope-and-questions.md). Anti-cheat and
DRM components are inventoried and named, never analyzed for evasion.

## 1. Layout inventory

Run `python3 scripts/inventory.py "<install folder>"`. Look for:

| Marker | Meaning (observation) |
| --- | --- |
| `<name>_Data/Managed/`, `GameAssembly.dll`, `UnityPlayer.dll` | Unity (Mono or IL2CPP) |
| `*.pak`, `*.utoc`, `Engine/`, `<Name>/Binaries/Win64/` | Unreal |
| `data.win` | GameMaker |
| `.pck` | Godot |
| `steam_api64.dll`, `steam_appid.txt`, `Steamworks` | Steamworks API library |
| `EasyAntiCheat/`, `BattlEye/`, `BEService*`, `vgk*` | Anti-cheat component names |
| `unins000.exe`, `uninstall*`, redistributables | Installer remnants |
| `BepInEx/`, `MelonLoader/`, `UE4SS` | Mod framework present |

## 2. Executables

For each main executable and large DLL:

- `python3 scripts/binary_summary.py game.exe`: machine, subsystem, sections,
  imports. Graphics API imports (`d3d11.dll`, `d3d12.dll`, `vulkan-1.dll`),
  `winmm`, `ws2_32` and `wininet`/`winhttp` show declared dependencies, not usage.
- High-entropy sections or W+X sections are hints that a packer or protector may
  be present. Name the hint; do not attempt removal.
- Authenticode presence is reported as data present, not verified trust.

## 3. Data locations

Typical save and config folders: `%APPDATA%`, `%LOCALAPPDATA%`,
`%LOCALAPPDATA%Low\<studio>\<game>` (Unity), `Documents\My Games\`, and the
install folder. Inspect copies only, with the game closed. See
[save-files.md](save-files.md).

## 4. Modding surface (single-player, own copy)

Name the loader that is present, list the folders it reads plugins from, and
the game assemblies a mod would reference. Follow
[mod-compatibility.md](mod-compatibility.md) for breakage after updates. Do not
help build or tune mods that change multiplayer fairness.

## Output

Install table (engine, launcher, DRM/anti-cheat names, mod loader), executable
summary table, data-location list, and unknowns (packed code, encrypted
containers, server-side rules).
