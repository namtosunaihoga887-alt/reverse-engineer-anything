#!/usr/bin/env python3
"""Match class/package names against known third-party SDK prefixes.

Usage:
  sdk_match.py NAMES_FILE [--sigs assets/data/sdk-signatures.json] [--json]

NAMES_FILE: one class or package name per line. Dotted (com.foo.Bar), slashed
(com/foo/Bar) and smali (Lcom/foo/Bar;) forms are all accepted; '-' reads stdin.

A match is an OBSERVATION that a class name exists in the package. It does not
show the SDK runs, what it collects, or where it sends data. Pair it with
manifest declarations, code evidence and captured traffic.
"""
import argparse, csv, json, os, sys
from collections import defaultdict

def norm(line):
    s = line.strip()
    if not s or s.startswith("#"):
        return None
    if s.startswith("L") and s.endswith(";"):
        s = s[1:-1]
    return s.replace("/", ".")

def load_sigs(path):
    """Signatures from JSON or CSV (name,category,prefixes with ';' separators).
    The format is detected from the content, so a renamed copy (for example
    sdk-signatures.json.txt for platforms that only accept .txt) works too."""
    text = open(path, encoding="utf-8").read()
    if text.lstrip().startswith("{"):
        return json.loads(text)["sdks"]
    out = []
    for row in csv.DictReader(text.splitlines()):
        out.append({"name": row["name"], "category": row["category"],
                    "prefixes": [x.strip() for x in row["prefixes"].split(";") if x.strip()]})
    return out

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    base = os.path.join(here, "..", "assets", "data", "sdk-signatures")
    default = next((base + e for e in (".json", ".json.txt", ".csv") if os.path.exists(base + e)), base + ".json")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names")
    ap.add_argument("--sigs", default=default)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    sigs = load_sigs(a.sigs)
    fh = sys.stdin if a.names == "-" else open(a.names, encoding="utf-8", errors="replace")
    names = [n for n in (norm(l) for l in fh) if n]
    hits = defaultdict(lambda: {"count": 0, "prefixes": set(), "example": None})
    for n in names:
        for sdk in sigs:
            for p in sdk["prefixes"]:
                if n == p or n.startswith(p + "."):
                    h = hits[(sdk["name"], sdk["category"])]
                    h["count"] += 1; h["prefixes"].add(p)
                    h["example"] = h["example"] or n
    rows = [{"sdk": k[0], "category": k[1], "classes_matched": v["count"],
             "prefixes": sorted(v["prefixes"]), "example": v["example"]}
            for k, v in sorted(hits.items(), key=lambda kv: (kv[0][1], kv[0][0]))]
    if a.json:
        print(json.dumps({"names_read": len(names), "matches": rows,
                          "note": "name match only; behavior unknown"}, indent=2))
        return
    print("names read: %d; SDK signatures matched: %d (name match only; behavior unknown)\n" % (len(names), len(rows)))
    print("| SDK | Category | Classes | Example |\n| --- | --- | --- | --- |")
    for r in rows:
        print("| %s | %s | %d | `%s` |" % (r["sdk"], r["category"], r["classes_matched"], r["example"]))

if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
