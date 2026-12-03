# Android and iOS game packages

## Android (APK, AAB, split APKs, OBB)

1. `inspect_android_package`: package identity, SDK levels, permissions,
   exported components, deep links, declared SDK services, native libraries.
2. `inspect_artifact` / `open_binary` on the package: `lib/<abi>/*.so`,
   `assets/bin/Data` (Unity), `assets/` bundles, OBB or asset-pack references.
   Note which ABIs are present; analyze one ABI deeply and state the others were
   not compared.
3. Identify the engine ([01-engine-identification.md](01-engine-identification.md))
   and continue in that playbook.
4. `inspect_android_jni_bindings` where Java and native code meet (Unity
   plugins, Cocos, custom engines). Summary first; matched means a candidate was
   observed, and runtime registration stays unknown.
5. `inspect_apk_signature`: signer identity and scheme versions. This is an
   integrity and identity observation, not a trust verdict.
6. With a release `mapping.txt`, pass `mapping_path` to `inspect_android_class`
   or `inspect_android_method`. Without it, report obfuscated names as observed.
7. SDK inventory from declared services, receivers and package names; hand off to
   [../privacy/sdk-data-flow-audit.md](../privacy/sdk-data-flow-audit.md) when the
   question is about data collection.

## iOS (IPA)

1. `open_bundle_resources` for `Info.plist`, entitlements, ATS settings, URL
   schemes, associated domains and `PrivacyInfo.xcprivacy` when present.
2. `open_binary` for the Mach-O; `inspect_signature` for hardened runtime and
   entitlements; `inspect_native_initializers` for pre-`main` code.
3. FairPlay-encrypted binaries are not analyzable until the owner has a
   decrypted copy of their own app; this skill gives no decryption method.

## Game-specific points

- In-app purchase and ad flows: list the SDKs and the declared billing
  permissions; the server-side validation is outside the client.
- Anti-tamper or integrity SDKs: name and version, where declared; do not
  analyze for evasion.
- Remote config and hot-update systems (asset bundles, Lua, remote DLLs): note
  their presence; shipped code is then not the whole behavior.
- Sideloaded or cracked builds change the evidence: record the signer and the
  digest, and say the build may not be the vendor's.

## Output

Package identity, engine, SDK inventory (name-based), declared permissions or entitlements, remote-update systems noted, and unknowns.

Report with [the evidence report format](../../templates/evidence-report.md): each finding has a type (observed, derived, inferred, unknown), evidence, boundary, confidence and unknowns, and every question is marked answered, partial or unresolved.
