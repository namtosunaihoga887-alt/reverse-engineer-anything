#!/usr/bin/env python3
"""Summarize a HAR capture into hosts and an endpoint table. Values are redacted.

Usage: har_summary.py FILE.har [--max-items 40]

Prints: entry count and time span, hosts, an endpoint table (method, host,
normalized path, statuses, mime types, count, average size), authentication
SHAPE (Authorization scheme names and cookie NAMES only), query parameter NAMES
only, and WebSocket message counts when the HAR carries them (Chrome's
_webSocketMessages). Header values, cookies, query values and bodies are never
printed.

Use only on captures the user is entitled to analyze (own account and device, a
lab server, or an authorized test). One capture describes one session; absence
of an endpoint here does not mean it does not exist.
"""
import argparse, json, re, sys
from collections import Counter, defaultdict
from urllib.parse import urlsplit, parse_qsl

UUID = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")

def norm_segment(seg):
    if seg.isdigit() or UUID.match(seg) or re.fullmatch(r"[0-9a-fA-F]{16,}", seg):
        return "{id}"
    if len(seg) >= 24 and re.fullmatch(r"[A-Za-z0-9_-]+", seg):
        return "{token}"
    return seg

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file"); ap.add_argument("--max-items", type=int, default=40)
    a = ap.parse_args()
    try:
        har = json.load(open(a.file, encoding="utf-8"))
        entries = har["log"]["entries"]
    except (ValueError, KeyError, OSError) as e:
        sys.exit("not a readable HAR file: %s" % e)

    hosts = Counter(); groups = defaultdict(lambda: {"n": 0, "status": Counter(), "mime": Counter(), "size": 0, "qkeys": set()})
    auth, cookie_names, times, ws_total, ws_ops = Counter(), Counter(), [], 0, Counter()
    for e in entries:
        req, resp = e.get("request", {}), e.get("response", {})
        u = urlsplit(req.get("url", ""))
        host = u.netloc.lower() or "(unknown)"
        hosts[host] += 1
        path = "/" + "/".join(norm_segment(s) for s in u.path.split("/") if s)
        key = (req.get("method", "?"), host, path)
        g = groups[key]
        g["n"] += 1
        g["status"][resp.get("status", 0)] += 1
        mime = (resp.get("content", {}) or {}).get("mimeType", "") or "?"
        g["mime"][mime.split(";")[0]] += 1
        size = (resp.get("content", {}) or {}).get("size", 0) or 0
        g["size"] += max(size, 0)
        for k, _ in parse_qsl(u.query, keep_blank_values=True):
            g["qkeys"].add(k)
        for h in req.get("headers", []):
            n = h.get("name", "").lower()
            if n == "authorization":
                auth[(h.get("value", "").split(" ")[0] or "(empty)")[:20]] += 1
            elif n == "cookie":
                for part in h.get("value", "").split(";"):
                    if "=" in part: cookie_names[part.split("=", 1)[0].strip()] += 1
        for c in req.get("cookies", []) or []:
            if c.get("name"): cookie_names[c["name"]] += 1
        for h in req.get("headers", []):
            if h.get("name", "").lower() in ("x-api-key", "x-auth-token", "x-csrf-token", "x-xsrf-token"):
                auth["header:" + h["name"].lower()] += 1
        if e.get("startedDateTime"): times.append(e["startedDateTime"])
        msgs = e.get("_webSocketMessages") or []
        ws_total += len(msgs)
        for m in msgs:
            ws_ops["opcode %s %s" % (m.get("opcode", "?"), m.get("type", "?"))] += 1

    print("entries: %d; hosts: %d; groups: %d" % (len(entries), len(hosts), len(groups)))
    if times: print("time span: %s to %s" % (min(times), max(times)))
    print("\nhosts:")
    for h, c in hosts.most_common(a.max_items): print("  %4d  %s" % (c, h))
    print("\nendpoints (method, host, normalized path | count | statuses | mime | avg bytes | query keys):")
    for (m, h, p), g in sorted(groups.items(), key=lambda kv: -kv[1]["n"])[: a.max_items]:
        print("  %-6s %s%s | %d | %s | %s | %d | %s" % (
            m, h, p, g["n"], ",".join(str(s) for s in sorted(g["status"])), ",".join(sorted(g["mime"])),
            g["size"] // max(g["n"], 1), ",".join(sorted(g["qkeys"])) or "-"))
    print("\nauthentication shape (names only):")
    print("  authorization schemes / auth headers: %s" % (", ".join("%s=%d" % kv for kv in auth.items()) or "none seen"))
    print("  cookie names (%d unique): %s" % (len(cookie_names), ", ".join(sorted(cookie_names)[:25]) or "none seen"))
    if ws_total:
        print("\nwebsocket messages: %d (%s); bodies not printed" % (ws_total, ", ".join("%s=%d" % kv for kv in ws_ops.items())))
    print("\nlimits: values redacted; one session only; unseen endpoints are unknown, not absent.")

if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
