#!/usr/bin/env python3
"""Summarize an iOS/macOS Info.plist, an .app folder or an .ipa. Read-only.

Usage: plist_summary.py PATH

PATH: Info.plist (XML or binary), a .app directory, or an .ipa/.zip. Reports bundle
identity, minimum OS, device family, usage-description keys (privacy prompts),
URL schemes, queried schemes, ATS settings, background modes, privacy manifest
keys, embedded frameworks and whether a provisioning profile is present.

Entitlements are inside the code signature, not in Info.plist. Use `codesign -d
--entitlements -` on macOS or a Mach-O tool for them. Everything here is
declared metadata; it does not show runtime behavior.
"""
import os, plistlib, re, sys, zipfile

def load_plist(b):
    return plistlib.loads(b)

def find_in_zip(z):
    names = z.namelist()
    info = next((n for n in names if re.fullmatch(r"Payload/[^/]+\.app/Info\.plist", n)), None)
    app = info.rsplit("/", 1)[0] if info else None
    priv = next((n for n in names if n.endswith("PrivacyInfo.xcprivacy") and (app is None or n.startswith(app))), None)
    frameworks = sorted({n.split("/")[3] for n in names if app and n.startswith(app + "/Frameworks/") and n.count("/") > 3 and n.split("/")[3].endswith(".framework")})
    prov = any(n.endswith("embedded.mobileprovision") for n in names)
    return info, priv, frameworks, prov

def show(info, priv_bytes, frameworks, prov):
    g = info.get
    print("bundle id: %s; name: %s; version: %s (%s)" % (g("CFBundleIdentifier"), g("CFBundleDisplayName") or g("CFBundleName"), g("CFBundleShortVersionString"), g("CFBundleVersion")))
    print("executable: %s; minimum OS: %s; device family: %s" % (g("CFBundleExecutable"), g("MinimumOSVersion") or g("LSMinimumSystemVersion"), g("UIDeviceFamily")))
    usage = {k: v for k, v in info.items() if k.endswith("UsageDescription")}
    print("\nusage descriptions (privacy prompts the app can show): %d" % len(usage))
    for k in sorted(usage): print("  %s: %s" % (k, str(usage[k])[:100]))
    schemes = [s for t in info.get("CFBundleURLTypes", []) for s in t.get("CFBundleURLSchemes", [])]
    print("\nURL schemes it handles: %s" % (", ".join(schemes) or "none"))
    q = info.get("LSApplicationQueriesSchemes", [])
    print("schemes it may query: %d%s" % (len(q), (" (" + ", ".join(q[:15]) + (" ..." if len(q) > 15 else "") + ")") if q else ""))
    ats = info.get("NSAppTransportSecurity")
    print("ATS: %s" % (ats if ats is not None else "default (not overridden in Info.plist)"))
    print("background modes: %s" % (", ".join(info.get("UIBackgroundModes", [])) or "none"))
    print("required device capabilities: %s" % (info.get("UIRequiredDeviceCapabilities") or "none"))
    if priv_bytes is not None:
        p = load_plist(priv_bytes)
        print("\nprivacy manifest: present")
        print("  NSPrivacyTracking: %s" % p.get("NSPrivacyTracking"))
        print("  tracking domains: %s" % (", ".join(p.get("NSPrivacyTrackingDomains", [])) or "none"))
        types = [d.get("NSPrivacyCollectedDataType") for d in p.get("NSPrivacyCollectedDataTypes", [])]
        print("  collected data types declared: %s" % (", ".join(map(str, types)) or "none"))
        apis = [d.get("NSPrivacyAccessedAPIType") for d in p.get("NSPrivacyAccessedAPITypes", [])]
        print("  required-reason APIs declared: %s" % (", ".join(map(str, apis)) or "none"))
    else:
        print("\nprivacy manifest: not found in the inspected path")
    if frameworks is not None:
        print("embedded frameworks (%d): %s" % (len(frameworks), ", ".join(frameworks[:40]) or "none"))
    if prov is not None:
        print("embedded.mobileprovision present: %s" % prov)
    print("\nnote: declared metadata only; entitlements and behavior are not shown here.")

def main():
    if len(sys.argv) != 2: sys.exit(__doc__)
    p = sys.argv[1]
    if os.path.isdir(p):
        ip = os.path.join(p, "Info.plist")
        priv = os.path.join(p, "PrivacyInfo.xcprivacy")
        fw = sorted(d for d in os.listdir(os.path.join(p, "Frameworks"))) if os.path.isdir(os.path.join(p, "Frameworks")) else []
        show(load_plist(open(ip, "rb").read()), open(priv, "rb").read() if os.path.exists(priv) else None, fw, os.path.exists(os.path.join(p, "embedded.mobileprovision")))
    elif zipfile.is_zipfile(p):
        z = zipfile.ZipFile(p)
        info, priv, fw, prov = find_in_zip(z)
        if not info: sys.exit("no Payload/*.app/Info.plist in this archive")
        show(load_plist(z.read(info)), z.read(priv) if priv else None, fw, prov)
    else:
        show(load_plist(open(p, "rb").read()), None, None, None)

if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
    except (plistlib.InvalidFileException, ValueError, OSError) as e:
        sys.exit("cannot read plist: %s" % e)
