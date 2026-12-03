#!/usr/bin/env python3
"""Extract and classify strings from a file. Read-only; nothing is executed.

Usage: strings_scan.py FILE [--min 6] [--max-items 30] [--grep REGEX]

Finds ASCII and UTF-16LE strings, then reports counts and the most useful
classes: URLs (query strings removed, long opaque path segments masked), IPv4
addresses, file and registry paths, email addresses and secret-like markers.

Secret-like markers (API keys, tokens, private-key headers, webhook URLs, JWTs)
are reported by rule id, offset and length ONLY. Their values are never printed.
--grep prints matching strings truncated to 120 characters; do not use it to
dump secrets.

Everything here is an observation that the byte pattern exists in the file. It
does not show that the code uses it.
"""
import argparse, re, sys
from collections import Counter

MAX_READ = 256 * 1024 * 1024

SECRET_RULES = [
    ("aws-access-key-id", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("private-key-header", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("jwt-like", re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}")),
    ("google-api-key", re.compile(r"AIza[0-9A-Za-z_-]{35}")),
    ("slack-token", re.compile(r"xox[abprs]-[0-9A-Za-z-]{10,}")),
    ("discord-webhook-url", re.compile(r"discord(?:app)?\.com/api/webhooks/\d+/[\w-]+", re.I)),
    ("telegram-bot-api-url", re.compile(r"api\.telegram\.org/bot[\w:-]+", re.I)),
    ("assignment-with-literal", re.compile(r"(?i)(?:api[_-]?key|secret|token|passwd|password)\s*[:=]\s*['\"][^'\"]{8,}['\"]")),
]
URL = re.compile(r"https?://[^\s\"'<>\\)]+", re.I)
IPV4 = re.compile(r"(?<![\d.])(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)(?![\d.])")
WINPATH = re.compile(r"[A-Za-z]:\\[^\s\"'<>|]{3,}")
UNIXPATH = re.compile(r"/(?:usr|etc|var|home|tmp|data|sdcard|system|opt|proc)/[^\s\"'<>]{2,}")
REGKEY = re.compile(r"HKEY_[A-Z_]+\\[^\s\"']{2,}")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

def extract(data, minlen):
    out = []
    for m in re.finditer(rb"[\x20-\x7e]{%d,}" % minlen, data):
        out.append((m.start(), m.group().decode("ascii")))
    for m in re.finditer(rb"(?:[\x20-\x7e]\x00){%d,}" % minlen, data):
        out.append((m.start(), m.group().decode("utf-16le", "ignore")))
    out.sort()
    return out

def sanitize_url(u):
    u = u.split("?", 1)[0].split("#", 1)[0].rstrip(".,;")
    parts = u.split("/")
    for i in range(3, len(parts)):
        if len(parts[i]) >= 24 and re.fullmatch(r"[A-Za-z0-9_-]+", parts[i]):
            parts[i] = "<masked-segment>"
    return "/".join(parts)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--min", type=int, default=6)
    ap.add_argument("--max-items", type=int, default=30)
    ap.add_argument("--grep")
    a = ap.parse_args()
    with open(a.file, "rb") as fh:
        data = fh.read(MAX_READ + 1)
    truncated = len(data) > MAX_READ
    data = data[:MAX_READ]
    strs = extract(data, a.min)
    print("file: %s; scanned %d bytes%s; strings (min %d): %d" % (a.file, len(data), " (truncated at 256 MB)" if truncated else "", a.min, len(strs)))

    secrets, urls, ips, wp, up, rk, em = [], Counter(), Counter(), Counter(), Counter(), Counter(), Counter()
    for off, s in strs:
        for rid, rx in SECRET_RULES:
            for m in rx.finditer(s):
                secrets.append((rid, off + m.start(), len(m.group())))
        for m in URL.finditer(s):
            urls[sanitize_url(m.group())] += 1
        for m in IPV4.finditer(s):
            ips[m.group()] += 1
        for m in WINPATH.finditer(s):
            wp[m.group()[:100]] += 1
        for m in UNIXPATH.finditer(s):
            up[m.group()[:100]] += 1
        for m in REGKEY.finditer(s):
            rk[m.group()[:100]] += 1
        for m in EMAIL.finditer(s):
            em[m.group()] += 1

    def show(title, counter):
        if not counter: return
        print("\n%s (%d unique; showing %d):" % (title, len(counter), min(len(counter), a.max_items)))
        for k, c in counter.most_common(a.max_items):
            print("  %4dx  %s" % (c, k))

    hosts = Counter()
    for u in urls:
        m = re.match(r"https?://([^/:]+)", u, re.I)
        if m: hosts[m.group(1).lower()] += urls[u]
    show("hosts from URLs", hosts)
    show("URLs (query removed, long segments masked)", urls)
    show("IPv4 addresses", ips)
    show("Windows paths", wp)
    show("Unix paths", up)
    show("registry keys", rk)
    show("email addresses", em)

    print("\nsecret-like markers (values are never printed):")
    if secrets:
        c = Counter(r for r, _, _ in secrets)
        print("  rule counts: " + ", ".join("%s=%d" % kv for kv in c.items()))
        for rid, off, ln in secrets[: a.max_items]:
            print("  %s at offset %d, length %d" % (rid, off, ln))
        print("  action: treat as sensitive; report type and location only; rotate if real.")
    else:
        print("  none matched the rule set (this does not mean none exist)")

    if a.grep:
        rx = re.compile(a.grep)
        hits = [(o, s) for o, s in strs if rx.search(s)]
        print("\ngrep %r: %d matching strings (first %d, truncated to 120 chars):" % (a.grep, len(hits), a.max_items))
        for o, s in hits[: a.max_items]:
            print("  %d: %s" % (o, s[:120]))

if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
