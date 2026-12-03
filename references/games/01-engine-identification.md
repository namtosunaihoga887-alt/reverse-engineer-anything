# Engine identification

Inventory first with `open_binary` and `inspect_artifact` (`detail: "summary"`
for large packages). Match observed members, not file names alone.

| Observed member or marker | Engine family | First move |
| --- | --- | --- |
| `*_Data/Managed/Assembly-CSharp.dll` | Unity, Mono | [unity-mono-playbook.md](unity-mono-playbook.md) |
| `GameAssembly.dll`, `libil2cpp.so`, `UnityFramework`, `global-metadata.dat` | Unity, IL2CPP | [unity-il2cpp-playbook.md](unity-il2cpp-playbook.md) |
| UnityFS bundles (`.bundle`, `.ab`, `data.unity3d`) | Unity assets | UnityFS inventory in `../core/native-and-artifacts.md` |
| `.pak`, `.utoc` / `.ucas`, `Engine/` directory | Unreal | [unreal-playbook.md](unreal-playbook.md) |
| `.pck` | Godot | [godot-playbook.md](godot-playbook.md) |
| `data.win`, `game.droid`, `.ios` | GameMaker | [gamemaker-playbook.md](gamemaker-playbook.md) |
| `www/js/`, `package.json`, `nw.exe`, Electron layout | RPG Maker MV/MZ, NW.js, Electron | `analyze_javascript_application` |
| `.wasm` plus JS glue and `.data` | WebGL/HTML5 export | `inspect_wasm_artifact`, `analyze_javascript_application` |
| `libgdx*`, `libcocos2d*.so`, `.luac`, `.jsc` | libGDX, Cocos2d-x | [android-ios-games.md](android-ios-games.md) |
| `.love`, `.rpy`/`.rpyc`, `.lua` | LÖVE, Ren'Py, Lua-scripted | [other-engines.md](other-engines.md) |
| `libflutter.so`, `libapp.so` | Flutter/Flame | [../mobile-frameworks/flutter-dart.md](../mobile-frameworks/flutter-dart.md) |
| Go, Rust or PyInstaller markers | Custom/indie engine | `inspect_go_binary`, `inspect_rust_binary`, PyInstaller route |

Record: engine, version when declared, scripting backend, which layer holds game
logic. Mixed targets are common (a native engine plus an embedded script
runtime plus a web view); analyze each layer separately and say which layers
were not examined. An unmatched target stays "engine unknown" rather than a
guess.

## Output

Engine and version with the member or marker that supports each claim, the layers that hold game logic, and layers not examined.

Report with [the evidence report format](../../templates/evidence-report.md): each finding has a type (observed, derived, inferred, unknown), evidence, boundary, confidence and unknowns, and every question is marked answered, partial or unresolved.
