# Flutter and Dart

REA analyzes the native ELF/Mach-O containers. It does not decompile the Dart
AOT snapshot in `libapp.so` or `App.framework/App`.

## Identify

1. Members: `lib/<abi>/libflutter.so`, `lib/<abi>/libapp.so`, `assets/flutter_assets/`.
   iOS: `Frameworks/Flutter.framework`, `Frameworks/App.framework`.
2. `scripts/identify_bundle.py libapp.so` reports whether Dart snapshot marker
   symbols (for example `_kDartVmSnapshotData`) appear. This is marker presence,
   not a version.
3. `flutter_assets/` holds fonts, images, `AssetManifest`, `NOTICES` and (in
   debug builds) kernel blobs. Inventory and list; these are declared resources.
4. Use `open_binary` for `libflutter.so`/`libapp.so` to see exports, strings and
   imports. Dart code is not recovered by this step.

## Dart AOT: external tools (caller-supplied, optional)

External tool output is not REA Evidence. Record tool, version, command and
input digest.

- `blutter` (worawit): static; builds against the Dart runtime matching the
  snapshot; at last check supports Android `libapp.so` arm64 only and recent
  Dart versions. Produces annotated assembly and an object-pool dump.
- `reFlutter`: repackages an APK with a patched Flutter engine for dynamic
  analysis and traffic capture. It modifies and re-signs the package, so it
  applies only to your own app or an authorized test. Its use against a
  third-party app's certificate pinning is not covered here.

Check current support yourself; Flutter and Dart change snapshot formats often.

## For your own Flutter app

- Prefer a debug or profile build with your own tooling (DevTools, logging,
  proxy settings) instead of reverse engineering the release build.
- Keep the obfuscation `--split-debug-info` symbols map from your own release to
  symbolicate crashes.

## Limits to state

- Strings and object-pool entries show data the app carries, not control flow.
- Obfuscated builds (`--obfuscate`) lose symbol names.
- iOS and non-arm64 targets may be unsupported by a given tool.
- Business logic may be in Dart only; absent Dart recovery, say "unknown".

## Output

Framework evidence (members, marker symbols), native-layer findings, any external-tool output labeled as such, and unknown Dart logic.

Report with [the evidence report format](../../templates/evidence-report.md): each finding has a type (observed, derived, inferred, unknown), evidence, boundary, confidence and unknowns, and every question is marked answered, partial or unresolved.
