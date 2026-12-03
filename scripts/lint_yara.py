#!/usr/bin/env python3
"""Structural linter for YARA rule files. NOT a YARA compiler.

Usage: lint_yara.py RULES.yar [RULES2.yar ...]   (any file path works)

Checks: balanced braces, unique rule names, meta fields (description,
confidence, severity), strings and condition sections present, every defined
$string used in the condition, and conditions that rely on a single weak
indicator. Always compile with the real `yara`/`yarac` and test against a clean
corpus before trusting a rule; this linter cannot see syntax errors the real
compiler would.
"""
import re, sys

REQ_META = ("description", "confidence", "severity")

def rules(text):
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"//[^\n]*", "", text)
    for m in re.finditer(r"\brule\s+([A-Za-z_][A-Za-z0-9_]*)\s*(?::[^{]*)?\{", text):
        start, depth, i = m.end(), 1, m.end()
        while i < len(text) and depth:
            c = text[i]
            if c == '"':
                i += 1
                while i < len(text) and text[i] != '"':
                    i += 2 if text[i] == "\\" else 1
            elif c == "{": depth += 1
            elif c == "}": depth -= 1
            i += 1
        yield m.group(1), text[start:i - 1], depth == 0

def lint(path):
    problems, seen = [], set()
    text = open(path, encoding="utf-8").read()
    count = 0
    for name, body, closed in rules(text):
        count += 1
        if name in seen: problems.append("%s: duplicate rule name" % name)
        seen.add(name)
        if not closed: problems.append("%s: unbalanced braces" % name)
        for sec in ("strings:", "condition:", "meta:"):
            if sec not in body: problems.append("%s: missing %s" % (name, sec))
        for k in REQ_META:
            if not re.search(r"\b%s\s*=" % k, body): problems.append("%s: meta missing '%s'" % (name, k))
        cond = body.split("condition:", 1)[-1].strip() if "condition:" in body else ""
        strs = body.split("strings:", 1)[-1].split("condition:", 1)[0] if "strings:" in body else ""
        defined = re.findall(r"^\s*(\$[A-Za-z0-9_]*)\s*=", strs, flags=re.M)
        for d in defined:
            stem = d.rstrip("0123456789")
            if d not in cond and (stem + "*") not in cond and "them" not in cond:
                problems.append("%s: string %s is never used in condition" % (name, d))
        if re.fullmatch(r"(filesize[^a]*and\s+)?(any of them|\$\w+)", cond.strip(), flags=re.S):
            problems.append("%s: condition rests on a single weak indicator" % name)
        if re.search(r"\bany of them\b", cond) and "meta:" in body and 'severity = "info"' not in body:
            problems.append("%s: 'any of them' is broad; require several indicators" % name)
    if count == 0:
        problems.append("no rules found")
    return count, problems

def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    bad = 0
    for p in sys.argv[1:]:
        n, probs = lint(p)
        print("%s: %d rule(s), %d problem(s)" % (p, n, len(probs)))
        for x in probs: print("  - " + x)
        bad += len(probs)
    print("NOTE: structural lint only. Compile with real yara before use.")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
