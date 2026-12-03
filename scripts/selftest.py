#!/usr/bin/env python3
"""Self-test for the portable toolkit and the skill's structure.

Usage: selftest.py

Builds synthetic fixtures in a temporary folder (a hand-made PE and Mach-O, an
APK-like and IPA-like zip, a HAR, a SQLite file, protobuf/MessagePack/JSON
samples, engine headers), runs every script on them and checks key output. It
also verifies that secrets placed in the fixtures are never printed, that
report_check accepts a good report and rejects a bad one, and that SKILL.md and
all relative links are sound. Exit code 1 if any check fails.

Fixtures are synthetic. Passing proves the scripts behave on these shapes, not
that they handle every real-world file.
"""
import json, os, plistlib, re, sqlite3, struct, subprocess, sys, tempfile, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
results = []

def run(script, *args, expect_rc=0):
    p = subprocess.run([sys.executable, os.path.join(HERE, script), *args], capture_output=True, text=True, timeout=120)
    return p.returncode, p.stdout + p.stderr

def check(name, cond, detail=""):
    results.append((name, bool(cond), detail))

# ------------------------------------------------------------------ builders
def build_pe(path):
    b = bytearray(0x800)
    b[0:2] = b"MZ"; struct.pack_into("<I", b, 0x3c, 0x80)
    b[0x80:0x84] = b"PE\x00\x00"
    struct.pack_into("<HHIIIHH", b, 0x84, 0x8664, 2, 0x5F5E1000, 0, 0, 240, 0x22)
    o = 0x98
    struct.pack_into("<H", b, o, 0x20b)
    struct.pack_into("<I", b, o + 16, 0x1000)
    struct.pack_into("<Q", b, o + 24, 0x140000000)
    struct.pack_into("<HH", b, o + 68, 3, 0)
    struct.pack_into("<I", b, o + 108, 16)
    struct.pack_into("<II", b, o + 112 + 8, 0x2000, 40)           # import directory
    so = o + 240
    for i, (name, va, vsz, rptr, rsz, fl) in enumerate([(b".text", 0x1000, 0x200, 0x400, 0x200, 0x60000020),
                                                         (b".idata", 0x2000, 0x200, 0x600, 0x200, 0xC0000040)]):
        b[so + 40 * i: so + 40 * i + len(name)] = name
        struct.pack_into("<IIII", b, so + 40 * i + 8, vsz, va, rsz, rptr)
        struct.pack_into("<I", b, so + 40 * i + 36, fl)
    base = 0x600
    struct.pack_into("<IIIII", b, base, 0x2040, 0, 0, 0x2080, 0x2040)
    struct.pack_into("<Q", b, base + 0x40, 0x2060)
    b[base + 0x60: base + 0x60 + 14] = b"\x00\x00MessageBoxA\x00"
    b[base + 0x80: base + 0x80 + 11] = b"user32.dll\x00"
    open(path, "wb").write(b)

def build_macho(path):
    name = b"/usr/lib/libSystem.B.dylib\x00"
    pad = (-len(name)) % 8
    c1 = struct.pack("<IIIIII", 0xC, 24 + len(name) + pad, 24, 2, 0, 0) + name + b"\x00" * pad
    c2 = struct.pack("<IIIIII", 0x2C, 24, 0x4000, 0x1000, 1, 0)
    hdr = struct.pack("<IiiIIIII", 0xFEEDFACF, 0x0100000C, 0, 2, 2, len(c1) + len(c2), 0, 0)
    open(path, "wb").write(hdr + c1 + c2)

def build_apk(path):
    elf = b"\x7fELF\x02\x01\x01" + b"\x00" * 100
    meta = bytes.fromhex("af1bb1fa") + struct.pack("<i", 29) + b"\x00" * 64
    hermes = bytes.fromhex("c61fbc03c103191f") + struct.pack("<I", 84) + b"\x00" * 64
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("AndroidManifest.xml", b"\x03\x00\x08\x00")
        z.writestr("classes.dex", b"dex\n035\x00" + b"\x00" * 64)
        z.writestr("lib/arm64-v8a/libil2cpp.so", elf)
        z.writestr("lib/arm64-v8a/libunity.so", elf)
        z.writestr("assets/bin/Data/Managed/Metadata/global-metadata.dat", meta)
        z.writestr("assets/index.android.bundle", hermes)
        z.writestr("assets/EasyAntiCheat/readme.txt", b"inventory only")

def build_ipa(path):
    info = {"CFBundleIdentifier": "com.example.testgame", "CFBundleName": "TestGame", "CFBundleShortVersionString": "1.2.3",
            "CFBundleVersion": "45", "MinimumOSVersion": "14.0", "NSCameraUsageDescription": "Scan codes",
            "CFBundleURLTypes": [{"CFBundleURLSchemes": ["testgame"]}], "UIBackgroundModes": ["audio"],
            "NSAppTransportSecurity": {"NSAllowsArbitraryLoads": True}, "LSApplicationQueriesSchemes": ["fb", "twitter"]}
    priv = {"NSPrivacyTracking": True, "NSPrivacyTrackingDomains": ["track.example.com"],
            "NSPrivacyCollectedDataTypes": [{"NSPrivacyCollectedDataType": "NSPrivacyCollectedDataTypeDeviceID"}]}
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("Payload/TestGame.app/Info.plist", plistlib.dumps(info, fmt=plistlib.FMT_BINARY))
        z.writestr("Payload/TestGame.app/PrivacyInfo.xcprivacy", plistlib.dumps(priv))
        z.writestr("Payload/TestGame.app/Frameworks/FirebaseAnalytics.framework/FirebaseAnalytics", b"x")
        z.writestr("Payload/TestGame.app/embedded.mobileprovision", b"x")

def build_har(path):
    def e(method, url, status, mime, size, headers=None):
        return {"startedDateTime": "2026-01-01T00:00:00Z", "request": {"method": method, "url": url, "headers": headers or [], "cookies": []},
                "response": {"status": status, "content": {"mimeType": mime, "size": size}}}
    auth = [{"name": "Authorization", "value": "Bearer SECRETTOKENVALUE1234567890"}, {"name": "Cookie", "value": "sid=COOKIEVALUESECRET; theme=dark"}]
    har = {"log": {"entries": [
        e("GET", "https://api.example.com/v1/users/1001/inventory?apikey=QUERYSECRETVALUE", 200, "application/json", 500, auth),
        e("GET", "https://api.example.com/v1/users/1002/inventory?apikey=QUERYSECRETVALUE", 200, "application/json", 700, auth),
        e("POST", "https://cdn.example.net/telemetry", 204, "", 0),
    ]}}
    har["log"]["entries"][2]["_webSocketMessages"] = [{"type": "send", "opcode": 1, "data": "SHOULDNOTPRINT"}]
    json.dump(har, open(path, "w"))

def build_sqlite(path):
    con = sqlite3.connect(path)
    con.execute("create table players(id integer primary key, name text, session_token text, blob_data blob)")
    con.execute("insert into players values (1,'ana','TOKENVALUESECRET',x'0102')")
    con.commit(); con.close()

def varint(n):
    out = b""
    while True:
        bte = n & 0x7F; n >>= 7
        if n: out += bytes([bte | 0x80])
        else: return out + bytes([bte])

def pb(samples_dir):
    def v(fn, n): return varint(fn << 3) + varint(n)
    def s(fn, t): t = t.encode() if isinstance(t, str) else t; return varint(fn << 3 | 2) + varint(len(t)) + t
    data = [v(1, 150) + s(2, "alice") + s(3, v(1, 7) + s(2, "sword")) + v(4, 1) + v(4, 2),
            v(1, 300) + s(2, "bob") + s(3, v(1, 9) + s(2, "shield")) + v(4, 5)]
    paths = []
    for i, d in enumerate(data):
        p = os.path.join(samples_dir, "s%d.bin" % i); open(p, "wb").write(d); paths.append(p)
    return paths

GOOD_REPORT = """# Test report

## Scope
Own test fixture built by the self-test; authorization basis: synthetic data owned by the tester.

## Questions
| # | Question | Status | Findings |
| --- | --- | --- | --- |
| 1 | What engine is the sample? | answered | F1 |
| 2 | Is there a license check? | unresolved | F2 |

## Findings
### F1: Engine marker
- **Claim**: The package contains an IL2CPP metadata file.
- **Evidence type**: observed
- **Evidence**: L1 inventory.py sample.apk, member assets/bin/Data/Managed/Metadata/global-metadata.dat
- **Boundary**: Package member names and the first 4 KB of selected members.
- **Confidence**: high
- **Unknowns**: Whether the metadata matches the native binary.

### F2: License handling
- **Claim**: No license-related strings were found in the scanned range.
- **Evidence type**: unknown
- **Evidence**: n/a
- **Boundary**: strings_scan.py with minimum length 6 over the native library only.
- **Confidence**: low
- **Unknowns**: Behavior outside the scanned file.

## Limitations
Static inventory only; nothing was executed; packed sections were not unpacked.
"""
BAD_REPORT = GOOD_REPORT.replace("- **Evidence**: L1 inventory.py sample.apk, member assets/bin/Data/Managed/Metadata/global-metadata.dat", "- **Evidence**: none") \
    .replace("- **Confidence**: low", "- **Confidence**: certain") + "\nToken: AKIAIOSFODNN7EXAMPLE\n"

# --------------------------------------------------------------------- tests
def main():
    tmp = tempfile.mkdtemp(prefix="rea-selftest-")
    P = lambda n: os.path.join(tmp, n)

    # identify_bundle: engine headers
    gm = b"FORM" + struct.pack("<I", 8 + 12 + 8 + 4) + b"GEN8" + struct.pack("<I", 12) + b"\x00" * 12 + b"STRG" + struct.pack("<I", 4) + b"\x00" * 4
    open(P("data.win"), "wb").write(gm)
    open(P("game.pck"), "wb").write(b"GDPC" + struct.pack("<4I", 2, 4, 2, 1) + b"\x00" * 40)
    open(P("a.unity3d"), "wb").write(b"UnityFS\x00" + struct.pack(">I", 6) + b"5.x.x\x00" + b"2021.3.20f1\x00" + b"\x00" * 40)
    for f, needle in [("data.win", "GEN8"), ("game.pck", "4.2.1"), ("a.unity3d", "2021.3.20f1")]:
        rc, out = run("identify_bundle.py", P(f))
        check("identify_bundle %s" % f, rc == 0 and needle in out, out[:120])

    # inventory
    build_apk(P("sample.apk"))
    rc, out = run("inventory.py", P("sample.apk"), "--hash")
    check("inventory finds IL2CPP + Unity + anti-cheat name + ABI",
          rc == 0 and "Unity IL2CPP metadata" in out and "arm64-v8a=2" in out and "anti-cheat component name" in out, out[-300:])
    check("inventory probes Hermes bundle magic", "Hermes bytecode, bytecode version 84" in out)

    # binary_summary
    build_pe(P("t.exe")); build_macho(P("t.macho"))
    rc, out = run("binary_summary.py", P("t.exe"))
    check("binary_summary PE machine and import", rc == 0 and "x86-64" in out and "user32.dll: MessageBoxA" in out, out[:300])
    rc, out = run("binary_summary.py", P("t.macho"))
    check("binary_summary Mach-O dylib and cryptid", rc == 0 and "libSystem.B.dylib" in out and "cryptid=1" in out, out[:300])
    real = os.path.realpath(sys.executable)
    rc, out = run("binary_summary.py", real)
    check("binary_summary on the Python interpreter itself", rc == 0 and "format:" in out, out[:200])

    # strings_scan: secrets must never be printed
    blob = b"junk\x00https://api.example.com/path?token=QUERYVALUE123&x=1\x00AKIAIOSFODNN7EXAMPLE\x00" \
           b"https://discord.com/api/webhooks/123456789012345678/ABCDEFGHIJKLMNOPQRSTUVWXYZabcdef\x00C:\\Users\\Test\\AppData\\x\x00"
    open(P("blob.bin"), "wb").write(blob)
    rc, out = run("strings_scan.py", P("blob.bin"))
    check("strings_scan reports secret rules by id", rc == 0 and "aws-access-key-id" in out and "discord-webhook-url" in out, out[:400])
    check("strings_scan never prints secret values", "AKIAIOSFODNN7EXAMPLE" not in out and "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdef" not in out and "QUERYVALUE123" not in out)

    # har_summary: redaction
    build_har(P("t.har"))
    rc, out = run("har_summary.py", P("t.har"))
    check("har_summary normalizes ids and groups", rc == 0 and "/v1/users/{id}/inventory" in out and "| 2 |" in out, out[:500])
    check("har_summary redacts values", all(x not in out for x in ["SECRETTOKENVALUE", "COOKIEVALUESECRET", "QUERYSECRETVALUE", "SHOULDNOTPRINT"]) and "Bearer=2" in out and "sid" in out)

    # plist_summary
    build_ipa(P("t.ipa"))
    rc, out = run("plist_summary.py", P("t.ipa"))
    check("plist_summary identity, permissions, privacy manifest",
          rc == 0 and "com.example.testgame" in out and "NSCameraUsageDescription" in out and "track.example.com" in out and "FirebaseAnalytics.framework" in out, out[:400])

    # sqlite_summary redaction
    build_sqlite(P("t.db"))
    rc, out = run("sqlite_summary.py", P("t.db"))
    check("sqlite_summary redacts secret columns and blobs", rc == 0 and "TOKENVALUESECRET" not in out and "session_token=<redacted>" in out and "<blob 2 bytes>" in out, out[:300])

    # schema_infer
    paths = pb(tmp)
    rc, out = run("schema_infer.py", "pb", *paths)
    check("schema_infer protobuf nested + repeated", rc == 0 and "message Msg_f3" in out and "repeated" in out and "string f2" in out, out[:400])

    # sdk_match and lint_yara
    open(P("names.txt"), "w").write("Lcom/appsflyer/AppsFlyerLib;\ncom.mygame.Player\n")
    rc, out = run("sdk_match.py", P("names.txt"))
    check("sdk_match finds AppsFlyer, ignores first-party", rc == 0 and "AppsFlyer" in out and "mygame" not in out, out[:200])
    yar = os.path.join(ROOT, "assets", "yara")
    for f in sorted(os.listdir(yar)) if os.path.isdir(yar) else []:
        rc, out = run("lint_yara.py", os.path.join(yar, f))
        check("lint_yara %s" % f, rc == 0, out[:200])

    # report_check
    open(P("good.md"), "w").write(GOOD_REPORT); open(P("bad.md"), "w").write(BAD_REPORT)
    rc, out = run("report_check.py", P("good.md"))
    check("report_check accepts a good report", rc == 0, out[:300])
    rc, out = run("report_check.py", P("bad.md"))
    check("report_check rejects a bad report", rc == 1 and "needs evidence" in out and "Confidence must be" in out and "possible secret" in out, out[:400])
    exdir = os.path.join(ROOT, "references", "examples")
    if os.path.isdir(exdir):
        for f in sorted(os.listdir(exdir)):
            if re.match(r"\d\d-.*\.md$", f):
                rc, out = run("report_check.py", os.path.join(exdir, f))
                check("example passes report_check: %s" % f, rc == 0, out[:300])

    # skill structure
    skill = os.path.join(ROOT, "SKILL.md")
    text = open(skill, encoding="utf-8").read()
    fm = re.match(r"---\n(.*?)\n---\n", text, re.S)
    name = re.search(r"(?m)^name:\s*(\S+)", fm.group(1)).group(1) if fm else ""
    desc = re.search(r"(?m)^description:\s*(.*)$", fm.group(1)).group(1) if fm else ""
    check("SKILL.md name is kebab-case", re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) is not None, name)
    check("SKILL.md description length 1..1024", 0 < len(desc) <= 1024, str(len(desc)))
    check("SKILL.md stays a router (under 16 KB)", len(text.encode()) < 16000, "%d bytes" % len(text.encode()))
    bad = []
    for dp, _, fs in os.walk(ROOT):
        if "evals" in dp.split(os.sep): continue
        for f in fs:
            if f.endswith(".md"):
                t = re.sub(r"```.*?```", "", open(os.path.join(dp, f), encoding="utf-8").read(), flags=re.S)
                for m in re.finditer(r"\]\(([^)\s]+)\)", t):
                    l = m.group(1)
                    if l.startswith(("http", "mailto:", "#")): continue
                    pth = l.split("#")[0]
                    if pth and not os.path.exists(os.path.normpath(os.path.join(dp, pth))):
                        bad.append("%s -> %s" % (os.path.relpath(os.path.join(dp, f), ROOT), l))
    check("all relative links resolve", not bad, "; ".join(bad[:5]))
    scripts = [f for f in os.listdir(HERE) if f.endswith(".py")]
    check("every script has a docstring", all(open(os.path.join(HERE, f), encoding="utf-8").read().lstrip().split("\n", 2)[1:2] and '"""' in open(os.path.join(HERE, f), encoding="utf-8").read()[:200] for f in scripts))

    width = max(len(n) for n, _, _ in results)
    failed = 0
    for n, ok, d in results:
        print("%s  %s%s" % ("PASS" if ok else "FAIL", n.ljust(width), "" if ok else "   <- " + d.replace("\n", " ")[:200]))
        failed += (not ok)
    print("\n%d checks, %d failed" % (len(results), failed))
    sys.exit(1 if failed else 0)

if __name__ == "__main__":
    main()
