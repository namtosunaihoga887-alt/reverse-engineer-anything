#!/usr/bin/env python3
"""Report what this environment can do, so the right mode is chosen.

Usage: capabilities.py [--json]

Checks Python, platform, analysis tools on PATH and a few optional Python
modules. It cannot see REA tools: those are known only from the assistant's own
tool list. If REA tools are listed there, use REA mode; otherwise use portable
mode (this script running means code execution exists).
"""
import importlib.util, json, os, platform, shutil, sys, tempfile

TOOLS = ["file", "strings", "unzip", "zip", "tar", "readelf", "objdump", "nm", "jq",
         "tshark", "yara", "sqlite3", "node", "java", "jadx", "apktool", "aapt2",
         "ilspycmd", "monodis", "radare2", "r2", "ghidra", "wasm-objdump", "protoc",
         "git", "curl", "plutil"]
MODULES = ["msgpack", "google.protobuf", "yaml", "pefile", "elftools", "lief",
           "capstone", "androguard", "z3", "scapy", "requests"]

def main():
    found = {t: shutil.which(t) for t in TOOLS}
    mods = {}
    for m in MODULES:
        try:
            mods[m] = importlib.util.find_spec(m) is not None
        except (ImportError, ValueError):
            mods[m] = False
    try:
        with tempfile.NamedTemporaryFile(dir=os.getcwd()):
            writable = True
    except OSError:
        writable = False
    out = {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "machine": platform.machine(),
        "cwd_writable": writable,
        "tools_present": sorted(t for t, p in found.items() if p),
        "tools_missing": sorted(t for t, p in found.items() if not p),
        "python_modules_present": sorted(m for m, ok in mods.items() if ok),
        "recommended_mode": "portable (REA tools are known only from the assistant's tool list)",
        "notes": ["All bundled scripts need only the Python standard library.",
                  "Never run the analysis target. Use these tools on copies, read-only."],
    }
    if "--json" in sys.argv:
        print(json.dumps(out, indent=2))
        return
    print("python %s on %s (%s); cwd writable: %s" % (out["python"], out["platform"], out["machine"], writable))
    print("tools present: %s" % (", ".join(out["tools_present"]) or "none"))
    print("tools missing: %s" % (", ".join(out["tools_missing"]) or "none"))
    print("optional python modules present: %s" % (", ".join(out["python_modules_present"]) or "none"))
    print("mode: %s" % out["recommended_mode"])

if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
