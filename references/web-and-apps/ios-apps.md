# iOS apps (IPA)

Scope rules: the user's own app or an authorized review. Games:
[../games/android-ios-games.md](../games/android-ios-games.md). Related:
[mobile-apps.md](mobile-apps.md).

## 1. Package inventory

`python3 scripts/inventory.py app.ipa` lists members. An IPA is a zip with
`Payload/<Name>.app/` containing the executable, `Info.plist`, `Frameworks/`,
resources, `_CodeSignature/`, `embedded.mobileprovision` (non-App-Store builds)
and, from recent SDKs, `PrivacyInfo.xcprivacy`.

## 2. Declared metadata

`python3 scripts/plist_summary.py app.ipa` reports bundle identity, minimum OS,
usage-description keys (the privacy prompts the app can show), URL schemes,
queried schemes, App Transport Security settings, background modes, privacy
manifest keys and embedded frameworks. With REA, use `open_bundle_resources`.

Read as declarations:

- `NSAllowsArbitraryLoads` true means ATS is relaxed for the whole app.
- Usage-description keys show capabilities requested, not use.
- Privacy manifest entries are the developer's declarations about tracking
  domains, collected data types and required-reason APIs.

## 3. Executable

`python3 scripts/binary_summary.py Payload/<Name>.app/<Executable>` (extract that
one member to a working folder first): architecture, linked libraries, and the
Mach-O encryption flag. `cryptid=1` means the binary is encrypted; its contents
are unknown until the owner supplies a decrypted copy of their own app. This
skill gives no decryption method.

Entitlements live in the code signature. Report them only if the user supplies
`codesign -d --entitlements -` output (user-supplied).

## 4. SDK inventory

Framework folder names (`FirebaseAnalytics.framework`, ad and attribution
SDKs) are a name-based inventory. Hand off to
[../privacy/sdk-data-flow-audit.md](../privacy/sdk-data-flow-audit.md) for data
flow.

## 5. Network behavior

Analyze captures from the user's own device and account with
`har_summary.py` or the REA capture tools. If the app pins certificates, report
that content is unavailable. This skill does not cover defeating pinning in
third-party apps.

## Output

Identity and declarations table, framework inventory, executable summary,
privacy-manifest versus observed-traffic comparison (as questions), and
unknowns.
