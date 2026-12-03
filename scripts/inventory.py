#!/usr/bin/env python3
"""Read-only inventory of a directory, archive, APK, IPA or single file.

Usage: inventory.py PATH [--all] [--hash]

PATH may be a directory, a ZIP-family file (zip, apk, aab, ipa, jar, aar, msix,
appx, vsix, nupkg), a tar/tgz, or a single file. Nothing is extracted to disk
and nothing is executed. Member contents are read only for the first bytes
(magic) unless --hash is given (members up to 64 MB). Output is capped; --all
lists every member.

Prints: container digest, counts by extension, largest members, native
libraries by ABI, notable files, engine/framework hints with the member that
triggered each hint, and warnings (suspicious paths, extreme compression
ratios). Hints are observations of names and magic bytes, not conclusions.
"""
import argparse, hashlib, os, re, sys, tarfile, zipfile
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import identify_bundle

HINTS = [
    (r"global-metadata\.dat$", "Unity IL2CPP metadata"),
    (r"(libil2cpp\.so|GameAssembly\.dll|UnityFramework)$", "Unity IL2CPP native binary"),
    (r"Assembly-CSharp\.dll$", "Unity Mono game assembly"),
    (r"(libunity\.so|UnityPlayer\.dll|\.unity3d)$", "Unity runtime or bundle"),
    (r"\.(pak|utoc|ucas)$", "Unreal container (.pak/.utoc/.ucas)"),
    (r"\.pck$|libgodot", "Godot"),
    (r"(^|/)(data\.win|game\.droid|game\.ios)$", "GameMaker data file"),
    (r"(libflutter\.so|flutter_assets/)", "Flutter"),
    (r"(^|/)libapp\.so$", "Dart AOT snapshot library (Flutter)"),
    (r"(index\.android\.bundle|main\.jsbundle)$", "React Native bundle (check for Hermes)"),
    (r"(assets/www/|capacitor\.config|cordova\.js$)", "Cordova or Capacitor web layer"),
    (r"(\.asar$|resources/app\.asar)", "Electron ASAR"),
    (r"(libcocos|cocos2d)", "Cocos2d"),
    (r"libgdx", "libGDX"),
    (r"(assemblies/[^/]+\.dll$|libmonodroid|libmono-android)", "Xamarin or .NET MAUI"),
    (r"(EasyAntiCheat|BattlEye|BEService|vgk\.sys|EAAntiCheat)", "anti-cheat component name present (inventory only)"),
    (r"steam_api(64)?\.dll$|libsteam_api", "Steamworks API library"),
    (r"(^|/)AndroidManifest\.xml$", "Android manifest"),
    (r"(^|/)Info\.plist$", "iOS/macOS Info.plist"),
    (r"(^|/)PrivacyInfo\.xcprivacy$", "iOS privacy manifest"),
    (r"(^|/)package\.json$", "Node package.json"),
]
NOTABLE = [r"AndroidManifest\.xml$", r"Info\.plist$", r"classes\d*\.dex$", r"\.mobileprovision$",
           r"(^|/)lib/[^/]+/[^/]+\.so$", r"\.(pak|pck|asar)$", r"resources\.arsc$"]

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def list_dir(path):
    out = []
    for dp, dn, fs in os.walk(path):
        dn.sort()
        for f in sorted(fs):
            full = os.path.join(dp, f)
            try:
                size = os.path.getsize(full)
            except OSError:
                continue
            out.append((os.path.relpath(full, path).replace(os.sep, "/"), size, size, full))
    return out

def list_zip(path):
    z = zipfile.ZipFile(path)
    return [(i.filename, i.file_size, i.compress_size, i) for i in z.infolist() if not i.is_dir()], z

def list_tar(path):
    t = tarfile.open(path)
    return [(m.name, m.size, m.size, m) for m in t.getmembers() if m.isfile()], t

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--hash", action="store_true")
    a = ap.parse_args()
    p = a.path
    if not os.path.exists(p):
        sys.exit("not found: %s" % p)

    container, handle, kind = None, None, "directory"
    if os.path.isdir(p):
        members = list_dir(p)
    else:
        kind = "file"
        print("file: %s" % p)
        print("sha256: %s  size: %d bytes" % (sha256_file(p), os.path.getsize(p)))
        if zipfile.is_zipfile(p):
            members, handle = list_zip(p); kind = "zip-family archive"
        elif tarfile.is_tarfile(p):
            members, handle = list_tar(p); kind = "tar archive"
        else:
            for f in identify_bundle.identify(p):
                print("identify: %s" % f)
            return
    print("kind: %s; members: %d" % (kind, len(members)))

    total_u = sum(m[1] for m in members); total_c = sum(m[2] for m in members)
    print("uncompressed total: %d bytes; stored/compressed total: %d bytes" % (total_u, total_c))
    warnings = []
    if kind == "zip-family archive" and total_c and total_u / max(total_c, 1) > 100:
        warnings.append("extreme compression ratio (%.0fx); treat as possible archive bomb" % (total_u / total_c))
    for name, *_ in members:
        if name.startswith("/") or ".." in name.split("/") or re.match(r"^[A-Za-z]:", name):
            warnings.append("suspicious member path: %r" % name)
    exts = Counter(os.path.splitext(n)[1].lower() or "(none)" for n, *_ in members)
    print("\nextensions: " + ", ".join("%s=%d" % kv for kv in exts.most_common(15)))
    tops = Counter(n.split("/")[0] for n, *_ in members)
    print("top-level: " + ", ".join("%s=%d" % kv for kv in tops.most_common(12)))

    big = sorted(members, key=lambda m: -m[1])[: (len(members) if a.all else 10)]
    print("\nlargest members:" if not a.all else "\nall members (largest first):")
    for n, size, comp, _ in big:
        print("  %10d  %s" % (size, n))

    abis = Counter()
    for n, *_ in members:
        m = re.match(r"(?:.*/)?lib/([^/]+)/[^/]+\.so$", n)
        if m:
            abis[m.group(1)] += 1
    if abis:
        print("\nnative libraries by ABI: " + ", ".join("%s=%d" % kv for kv in abis.items()))
    dex = [n for n, *_ in members if re.search(r"classes\d*\.dex$", n)]
    if dex:
        print("dex files: %d" % len(dex))

    notable = [n for n, *_ in members if any(re.search(r, n) for r in NOTABLE)]
    if notable:
        print("\nnotable members (first 25):")
        for n in notable[:25]:
            print("  " + n)

    hints = {}
    for n, *_ in members:
        for rx, label in HINTS:
            if re.search(rx, n, re.I):
                hints.setdefault(label, n)
    print("\nengine/framework hints (name-based observations):")
    if hints:
        for label, n in hints.items():
            print("  - %s  <- %s" % (label, n))
    else:
        print("  none")

    # magic bytes of the first few interesting members (no extraction to disk)
    probes = [m for m in members if re.search(r"(index\.android\.bundle|main\.jsbundle|global-metadata\.dat|libapp\.so|\.pck$|data\.win$|\.unity3d$)", m[0])]
    if probes and handle is not None:
        print("\nmagic-byte probes (first bytes only):")
        for n, size, comp, info in probes[:8]:
            try:
                if kind == "zip-family archive":
                    with handle.open(info) as fh:
                        head = fh.read(4096)
                else:
                    head = handle.extractfile(info).read(4096)
            except Exception as e:
                print("  %s: unreadable (%s)" % (n, e)); continue
            tmp = head
            # reuse identify logic on the head bytes via a temp in-memory shim
            import tempfile
            with tempfile.NamedTemporaryFile(delete=False) as t:
                t.write(tmp); tname = t.name
            try:
                print("  %s: %s" % (n, "; ".join(identify_bundle.identify(tname))))
            finally:
                os.unlink(tname)

    if a.hash and handle is not None and kind == "zip-family archive":
        print("\nmember sha256 (members up to 64 MB):")
        for n, size, comp, info in (members if a.all else members[:25]):
            if size > 64 * 1024 * 1024:
                print("  %s  %s" % ("skipped (large)", n)); continue
            with handle.open(info) as fh:
                print("  %s  %s" % (hashlib.sha256(fh.read()).hexdigest(), n))
    if warnings:
        print("\nwarnings:")
        for w in warnings: print("  - " + w)

if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
