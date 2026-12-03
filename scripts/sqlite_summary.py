#!/usr/bin/env python3
"""Summarize a SQLite database read-only. Secret-like columns are redacted.

Usage: sqlite_summary.py FILE.db [--sample 3]

Opens the file with mode=ro and immutable=1 (no WAL or journal is touched). Work
on a copy taken while the app is not running. Prints header facts, tables and
views, columns and types, row counts and a few sample rows. Values in columns
whose names look secret (token, password, secret, key, auth, cookie, session,
credential) are shown as <redacted>; blobs show only their length. Sample cells
are truncated to 40 characters.
"""
import argparse, re, sqlite3, sys

SECRET = re.compile(r"(token|passw|pwd|secret|key|auth|cookie|session|credential)", re.I)

def q(name):
    return '"' + name.replace('"', '""') + '"'

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file"); ap.add_argument("--sample", type=int, default=3)
    a = ap.parse_args()
    uri = "file:%s?mode=ro&immutable=1" % a.file.replace("?", "%3f").replace("#", "%23")
    try:
        con = sqlite3.connect(uri, uri=True)
        con.execute("select count(*) from sqlite_master").fetchone()
    except sqlite3.Error as e:
        sys.exit("cannot open as SQLite: %s" % e)
    uv = con.execute("pragma user_version").fetchone()[0]
    aid = con.execute("pragma application_id").fetchone()[0]
    print("file: %s; user_version: %s; application_id: %s; page_size: %s" % (a.file, uv, aid, con.execute("pragma page_size").fetchone()[0]))
    objs = con.execute("select type, name from sqlite_master where type in ('table','view') and name not like 'sqlite_%' order by type, name").fetchall()
    print("objects: %d" % len(objs))
    for typ, name in objs:
        cols = con.execute("pragma table_info(%s)" % q(name)).fetchall()
        try:
            n = con.execute("select count(*) from %s" % q(name)).fetchone()[0]
        except sqlite3.Error:
            n = "?"
        print("\n%s %s: %s rows" % (typ, name, n))
        print("  columns: " + ", ".join("%s %s%s" % (c[1], c[2] or "?", " PK" if c[5] else "") for c in cols))
        if a.sample and n not in (0, "?"):
            names = [c[1] for c in cols]
            try:
                rows = con.execute("select * from %s limit %d" % (q(name), a.sample)).fetchall()
            except sqlite3.Error:
                continue
            for r in rows:
                cells = []
                for cn, v in zip(names, r):
                    if SECRET.search(cn): cells.append("%s=<redacted>" % cn)
                    elif isinstance(v, (bytes, bytearray)): cells.append("%s=<blob %d bytes>" % (cn, len(v)))
                    else: cells.append("%s=%s" % (cn, str(v)[:40]))
                print("  - " + "; ".join(cells))
    print("\nnote: observations from one snapshot; app logic that interprets these values is not shown.")

if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
