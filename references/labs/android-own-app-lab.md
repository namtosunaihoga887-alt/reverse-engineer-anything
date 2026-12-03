# Own-app dynamic analysis lab (Android)

Applies to an app the user owns or is authorized to test, run in an emulator or
a test device the user controls. The purpose is observing behavior of a
debuggable build: requests, storage, lifecycle, crashes.

## Prerequisites

- A debug or internal-test build of your own app, built with source or build
  access, or a vendor-supplied test build with written authorization.
- A fresh emulator image or a spare device with no personal accounts.
- A separate, disposable test account and test backend where possible.

## Layout

1. **Static first**: `inspect_android_package` for permissions, exported
   components and `debuggable`; `inspect_apk_signature` for signer identity.
2. **Isolation**: emulator snapshot before each run; no real credentials; network
   limited to the test backend; notes on what the app can reach.
3. **Observation**: `adb logcat` for app logs; Android Studio profilers and
   debugger for CPU, memory and threads; the app's own debug logging.
4. **Network**: use the platform's documented debug network configuration for
   your own build (a debug `network_security_config` that trusts a test CA) and a
   proxy you control. Capture to HAR and analyze with
   `inspect_web_network_capture`. Persist captures with digests.
5. **Storage**: copy the app's data directory from your own debug build and
   inspect SQLite (`inspect_sqlite_database`) and shared preferences from a
   quiescent snapshot.
6. **Runtime tooling**: for native or managed code in your own build, REA's
   runtime guide covers declared launch, attach and instrumentation:
   `../core/runtime-observation.md`. Use it only for the declared target and
   lifecycle.

## Evidence discipline

- Record device image, OS version, app build digest, test account, time window.
- Separate static facts (manifest says X) from runtime observations (the app
  sent Y in this session).
- A run covers the exercised paths only; list what was not exercised.
- Clean up: remove test CAs, reset the emulator, delete captured tokens.

## Out of scope

- Defeating certificate pinning, root detection or integrity checks in apps you
  do not own or are not authorized to test.
- Production backends, other users' data, or real accounts.
- Persistent changes to a third-party app.

## Output

Run log (build digest, environment, steps), network table, storage findings,
crash/log findings, and a not-exercised list.
