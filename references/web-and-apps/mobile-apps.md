# Mobile apps (Android and iOS)

Games have their own guide: [../games/android-ios-games.md](../games/android-ios-games.md).
Framework-specific code layers: [../mobile-frameworks/](../mobile-frameworks/).

## Android

1. `inspect_android_package`: identity, SDK levels, permissions, exported
   components, intent filters and deep links, network security config,
   `allowBackup`, `debuggable`, services and receivers.
2. **Recognize the framework from members** and analyze that layer:
   native Kotlin/Java (DEX), React Native (`index.android.bundle`; Hermes
   bytecode or JavaScript), Flutter (`libflutter.so`, `libapp.so`), Xamarin or
   .NET MAUI (`assemblies/*.dll`), Cordova/Capacitor (`assets/www`), Unity or
   other engines.
3. DEX: `search_android_classes`, `inspect_android_class`,
   `inspect_android_method`, `trace_android_references`. JNI:
   `inspect_android_jni_bindings`. Release builds: `mapping_path`.
4. JavaScript-hosted layers: `analyze_javascript_application`.
5. `inspect_apk_signature` for signer identity.
6. Permission versus feature consistency: report a declared permission with no
   traced use as an observation with limits; reflection and dynamic loading are
   unknown.
7. Exposure checklist: `debuggable`, cleartext traffic allowance, exported
   components without declared permission, `allowBackup`, embedded keys by rule
   id and location only. Declarations, not security verdicts.

## iOS

1. `open_bundle_resources`: `Info.plist`, entitlements, ATS, URL schemes,
   associated domains, privacy manifest.
2. `open_binary` for the Mach-O; `inspect_signature`; `inspect_native_initializers`.
3. Encrypted (FairPlay) binaries: owner-supplied decrypted copy only. No
   decryption method is given for apps the user does not own.

## Network behavior

Analyze captures the user made on their own device and account
(`inspect_web_network_capture`, `inspect_pcap_capture`): hosts, SNI, endpoints,
payload shapes, SDK traffic. If the app pins certificates, report that pinning is
declared or observed and that payload content is unavailable. For the user's
own app, use a debug build or the platform's documented debug network
configuration (see [../labs/android-own-app-lab.md](../labs/android-own-app-lab.md)).
This skill does not walk through defeating pinning in third-party apps.

## Output

Endpoint table, SDK inventory, exposure checklist, version diff
(templates in `../../templates/`).
