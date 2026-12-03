#!/usr/bin/env python3
"""Validate an evidence report against the skill's finding grammar.

Usage: report_check.py REPORT.md

Exit code 0 means no errors (warnings may be printed). Exit code 1 means the
report breaks the rules and must be fixed before delivery.

Grammar (see templates/evidence-report.md):

  ## Scope          must state the authorization basis
  ## Questions      table; Status in {answered, partial, unresolved}
  ## Findings       one block per finding:
      ### F1: title
      - **Claim**: ...
      - **Evidence type**: observed | derived | inferred | unknown
      - **Evidence**: refs (required unless type is unknown)
      - **Boundary**: what was searched or covered
      - **Confidence**: high | medium | low
      - **Unknowns**: ... (required unless observed with high confidence)
  ## Limitations    must be non-empty

Rules checked: required sections and fields; allowed values; observed/derived
need real evidence references; inferred cannot be high confidence and needs
unknowns; findings referenced in the Questions table exist; absence claims
("does not exist", "no such feature", "never") are flagged as warnings; possible
secrets (keys, tokens, JWTs, long hex) are errors.
"""
import re, sys

FIELDS = ["Claim", "Evidence type", "Evidence", "Boundary", "Confidence", "Unknowns"]
TYPES = {"observed", "derived", "inferred", "unknown"}
CONF = {"high", "medium", "low"}
STATUS = {"answered", "partial", "unresolved"}
EMPTY = {"", "n/a", "na", "none", "-", "tbd", "todo", "?"}
SECRETS = [
    ("AWS access key", r"AKIA[0-9A-Z]{16}"),
    ("private key block", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("JWT", r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}"),
    ("Google API key", r"AIza[0-9A-Za-z_-]{35}"),
    ("bearer token", r"(?i)bearer\s+[A-Za-z0-9._~+/-]{20,}"),
    ("webhook URL with token", r"discord(?:app)?\.com/api/webhooks/\d+/[\w-]{10,}"),
]
ABSENCE = re.compile(r"(?i)\b(does not exist|doesn't exist|no such (feature|function|endpoint)|is absent|never (calls|sends|uses)|not present anywhere)\b")

def section(text, title):
    m = re.search(r"(?mi)^##\s+%s\s*$(.*?)(?=^##\s|\Z)" % re.escape(title), text, re.S)
    return m.group(1).strip() if m else None

def main():
    if len(sys.argv) != 2: sys.exit(__doc__)
    text = open(sys.argv[1], encoding="utf-8").read()
    errors, warnings = [], []

    scope = section(text, "Scope")
    if scope is None or len(scope) < 15: errors.append("Scope section missing or too short (state the authorization basis)")
    lim = section(text, "Limitations")
    if lim is None or len(lim) < 10: errors.append("Limitations section missing or empty")

    findings_txt = section(text, "Findings")
    blocks = re.findall(r"(?ms)^###\s+(F\d+)[:\s]+(.*?)\n(.*?)(?=^###\s+F\d+|\Z)", findings_txt or "")
    if not blocks: errors.append("no findings found (expected '### F1: title' blocks under '## Findings')")
    ids = set()
    for fid, title, body in blocks:
        ids.add(fid)
        vals = {}
        for f in FIELDS:
            m = re.search(r"(?mi)^\s*[-*]\s+\*\*%s\*\*\s*:\s*(.*(?:\n(?!\s*[-*]\s+\*\*).*)*)" % re.escape(f), body)
            vals[f] = m.group(1).strip() if m else None
            if m is None: errors.append("%s: missing field '%s'" % (fid, f))
        t = (vals["Evidence type"] or "").lower().strip()
        c = (vals["Confidence"] or "").lower().strip()
        if vals["Evidence type"] is not None and t not in TYPES: errors.append("%s: Evidence type must be one of %s, got %r" % (fid, sorted(TYPES), t))
        if vals["Confidence"] is not None and c not in CONF: errors.append("%s: Confidence must be one of %s, got %r" % (fid, sorted(CONF), c))
        ev = (vals["Evidence"] or "").strip().lower()
        if t in ("observed", "derived") and ev in EMPTY: errors.append("%s: %s finding needs evidence references" % (fid, t))
        if t == "observed" and ev and not re.search(r"(\bE\d+\b|\bL\d+\b|0x[0-9a-f]+|offset|:\d+|\.\w{2,5}\b|sha256|digest)", vals["Evidence"] or "", re.I):
            warnings.append("%s: evidence reference looks vague (add an ID, file and location, or command plus digest)" % fid)
        if t == "inferred" and c == "high": errors.append("%s: inferred findings cannot have high confidence" % fid)
        unk = (vals["Unknowns"] or "").strip().lower()
        if unk in EMPTY and not (t == "observed" and c == "high"): errors.append("%s: Unknowns required unless observed with high confidence" % fid)
        if vals["Claim"] and ABSENCE.search(vals["Claim"]): warnings.append("%s: absence claim; restate as a bounded search result" % fid)
        if (vals["Boundary"] or "").strip().lower() in EMPTY: errors.append("%s: Boundary must say what was searched or covered" % fid)

    qs = section(text, "Questions")
    if qs is None:
        errors.append("Questions section missing")
    else:
        rows = [r for r in qs.splitlines() if r.strip().startswith("|") and not re.match(r"^\|[\s:|-]+\|?$", r.strip())]
        data = rows[1:] if rows else []
        if not data: errors.append("Questions table has no rows")
        for r in data:
            cells = [x.strip() for x in r.strip().strip("|").split("|")]
            if len(cells) < 3: errors.append("Questions row malformed: %s" % r.strip()[:60]); continue
            if cells[2].lower() not in STATUS: errors.append("Question status must be one of %s: %r" % (sorted(STATUS), cells[2]))
            for ref in re.findall(r"\bF\d+\b", " ".join(cells[3:])):
                if ref not in ids: errors.append("Question references %s but no such finding exists" % ref)
            if cells[2].lower() == "answered" and not re.search(r"\bF\d+\b", " ".join(cells[3:])): warnings.append("answered question without a finding reference: %s" % cells[0][:40])

    for label, rx in SECRETS:
        if re.search(rx, text): errors.append("possible secret in report (%s); remove it and keep type and location only" % label)
    for m in re.finditer(r"\b[0-9a-fA-F]{40,}\b", text):
        ctx = text[max(0, m.start() - 30):m.start()].lower()
        if "sha" not in ctx and "digest" not in ctx and "hash" not in ctx and "md5" not in ctx:
            warnings.append("long hex string without a hash label near offset %d (secret?)" % m.start())

    for w in warnings: print("warning: " + w)
    for e in errors: print("error: " + e)
    print("%d finding(s); %d error(s); %d warning(s)" % (len(blocks), len(errors), len(warnings)))
    sys.exit(1 if errors else 0)

if __name__ == "__main__":
    main()
