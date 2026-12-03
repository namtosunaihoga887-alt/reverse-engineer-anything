#!/usr/bin/env python3
"""Infer a CANDIDATE schema from protobuf, MessagePack or JSON samples.

Everything this script prints is INFERRED from the samples you give it.
Field names are placeholders, protobuf type choices are heuristic, and a
field absent from every sample is simply unknown.

Usage:
  schema_infer.py pb      [--hex|--b64] [--skip N] [--tree] FILE...
  schema_infer.py msgpack [--hex|--b64] [--skip N] FILE...
  schema_infer.py json    FILE...

--hex / --b64  FILE contains the payload as hex or base64 text
--skip N       drop N leading bytes of every payload (framing such as the
               5-byte gRPC prefix: 1 flag byte + 4 length bytes)
--tree         (pb) also print each sample as a raw field tree

Use only on payloads you are entitled to analyze. Strip transport framing and
decrypt/decompress first if the client does so before parsing.
"""
import argparse, base64, binascii, json, sys
from collections import Counter, defaultdict

MAX_DEPTH = 6

# ---------------------------------------------------------------- protobuf --

def read_varint(b, i):
    shift = val = 0
    while True:
        if i >= len(b):
            raise ValueError("truncated varint")
        c = b[i]; i += 1
        val |= (c & 0x7F) << shift
        if not c & 0x80:
            return val, i
        shift += 7
        if shift > 70:
            raise ValueError("varint too long")

def parse_message(b):
    """Strict wire-format parse. Returns [(field_no, wire_type, value)]."""
    i, out = 0, []
    while i < len(b):
        key, i = read_varint(b, i)
        fn, wt = key >> 3, key & 7
        if fn == 0 or fn > 536870911:
            raise ValueError("bad field number")
        if wt == 0:
            v, i = read_varint(b, i)
        elif wt == 1:
            if i + 8 > len(b): raise ValueError("truncated fixed64")
            v = b[i:i + 8]; i += 8
        elif wt == 5:
            if i + 4 > len(b): raise ValueError("truncated fixed32")
            v = b[i:i + 4]; i += 4
        elif wt == 2:
            ln, i = read_varint(b, i)
            if i + ln > len(b): raise ValueError("truncated length-delimited")
            v = b[i:i + ln]; i += ln
        else:
            raise ValueError("unsupported wire type %d" % wt)
        out.append((fn, wt, v))
    return out

def is_text(v):
    try:
        s = v.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return len(s) > 0 and all(ch.isprintable() or ch in "\n\r\t" for ch in s)

def packed_varints(v):
    i, out = 0, []
    try:
        while i < len(v):
            x, i = read_varint(v, i); out.append(x)
    except ValueError:
        return None
    return out if len(out) >= 2 else None

def classify_len(v, depth):
    """Heuristic order: empty, text, nested message, packed varints, bytes."""
    if not v:
        return "empty", None
    if is_text(v):
        return "string", None
    if depth < MAX_DEPTH:
        try:
            sub = parse_message(v)
            if sub:
                return "message", sub
        except ValueError:
            pass
    if packed_varints(v):
        return "packed", None
    return "bytes", None

class PbNode:
    def __init__(self):
        self.n = 0
        self.fields = {}            # field_no -> PbField
    def add(self, items, depth=0):
        self.n += 1
        per = Counter()
        for fn, wt, v in items:
            per[fn] += 1
            f = self.fields.setdefault(fn, PbField())
            f.observe(wt, v, depth)
        for fn, c in per.items():
            f = self.fields[fn]
            f.present += 1
            f.max_count = max(f.max_count, c)

class PbField:
    def __init__(self):
        self.kinds = Counter()      # 'varint','fixed64','fixed32','string','message','packed','bytes','empty'
        self.present = 0
        self.max_count = 0
        self.examples = []
        self.node = None
        self.varints = []
    def observe(self, wt, v, depth):
        if wt == 0:
            kind = "varint"; self.varints.append(v)
        elif wt == 1:
            kind = "fixed64"
        elif wt == 5:
            kind = "fixed32"
        else:
            kind, sub = classify_len(v, depth + 1)
            if kind == "message":
                if self.node is None:
                    self.node = PbNode()
                self.node.add(sub, depth + 1)
        self.kinds[kind] += 1
        if len(self.examples) < 3:
            self.examples.append(show_value(kind, v))

def show_value(kind, v):
    if kind == "varint": return str(v)
    if kind == "string": return json.dumps(v.decode("utf-8"))[:40]
    if kind in ("fixed64", "fixed32", "bytes", "packed", "empty", "message"):
        return v.hex()[:24] + ("..." if len(v) * 2 > 24 else "")
    return "?"

def proto_type(f):
    kinds = set(f.kinds) - {"empty"}
    if not kinds:
        return "bytes", "only empty values seen"
    if len(kinds) > 1:
        return "bytes", "mixed encodings seen: " + ", ".join(sorted(kinds))
    k = next(iter(kinds))
    if k == "varint":
        vals = f.varints
        if vals and all(x in (0, 1) for x in vals):
            return "uint64", "varint; only 0/1 seen (bool?)"
        if vals and max(vals) < 2 ** 32:
            return "uint64", "varint; could be int32/uint32/enum/bool/sint*"
        return "uint64", "varint; could be int64/uint64/sint64"
    if k == "fixed64": return "fixed64", "could also be sfixed64/double"
    if k == "fixed32": return "fixed32", "could also be sfixed32/float"
    if k == "string": return "string", "valid printable UTF-8 in every sample"
    if k == "packed": return "bytes", "may be packed repeated varints"
    if k == "message": return None, "nested message"
    return "bytes", "not text, not a clean nested message"

def emit_proto(node, name, total, out, seen):
    lines = ["message %s {" % name]
    children = []
    for fn in sorted(node.fields):
        f = node.fields[fn]
        t, note = proto_type(f)
        rep = "repeated " if f.max_count > 1 else ""
        fname = "f%d" % fn
        if t is None:
            sub = "%s_%s" % (name, fname)
            children.append((f.node, sub))
            t = sub
        lines.append("  %s%s %s = %d;  // seen %d/%d; %s; e.g. %s" % (
            rep, t, fname, fn, f.present, node.n, note, ", ".join(f.examples)))
    lines.append("}")
    out.append("\n".join(lines))
    for child, sub in children:
        emit_proto(child, sub, child.n, out, seen)

def tree(items, indent=0):
    pad = "  " * indent
    for fn, wt, v in items:
        if wt == 2:
            kind, sub = classify_len(v, indent + 1)
            if kind == "message":
                print("%s%d: {" % (pad, fn)); tree(sub, indent + 1); print("%s}" % pad)
            elif kind == "string":
                print("%s%d: %s" % (pad, fn, json.dumps(v.decode())))
            else:
                print("%s%d: <%s %s>" % (pad, fn, kind, v.hex()[:32]))
        elif wt == 0:
            print("%s%d: %d" % (pad, fn, v))
        else:
            print("%s%d: <%s %s>" % (pad, fn, "fixed64" if wt == 1 else "fixed32", v.hex()))

# ---------------------------------------------------------------- msgpack ---

class Ext:
    def __init__(self, code, data): self.code, self.data = code, data

def mp_decode(b, i=0, depth=0):
    if depth > 64: raise ValueError("too deep")
    if i >= len(b): raise ValueError("truncated")
    t = b[i]; i += 1
    def need(n):
        if i + n > len(b): raise ValueError("truncated")
    if t <= 0x7F: return t, i
    if t >= 0xE0: return t - 256, i
    if 0xA0 <= t <= 0xBF:
        n = t & 0x1F; need(n); return b[i:i+n].decode("utf-8", "replace"), i + n
    if 0x90 <= t <= 0x9F: return mp_array(b, i, t & 0x0F, depth)
    if 0x80 <= t <= 0x8F: return mp_map(b, i, t & 0x0F, depth)
    if t == 0xC0: return None, i
    if t == 0xC2: return False, i
    if t == 0xC3: return True, i
    sizes = {0xCC:1,0xCD:2,0xCE:4,0xCF:8,0xD0:1,0xD1:2,0xD2:4,0xD3:8}
    if t in sizes:
        n = sizes[t]; need(n)
        return int.from_bytes(b[i:i+n], "big", signed=t >= 0xD0), i + n
    if t == 0xCA:
        need(4); import struct; return struct.unpack(">f", b[i:i+4])[0], i + 4
    if t == 0xCB:
        need(8); import struct; return struct.unpack(">d", b[i:i+8])[0], i + 8
    if t in (0xC4, 0xC5, 0xC6, 0xD9, 0xDA, 0xDB):
        w = {0xC4:1,0xC5:2,0xC6:4,0xD9:1,0xDA:2,0xDB:4}[t]; need(w)
        n = int.from_bytes(b[i:i+w], "big"); i += w; need(n)
        d = b[i:i+n]
        return (d if t <= 0xC6 else d.decode("utf-8", "replace")), i + n
    if t in (0xDC, 0xDD):
        w = 2 if t == 0xDC else 4; need(w)
        return mp_array(b, i + w, int.from_bytes(b[i:i+w], "big"), depth)
    if t in (0xDE, 0xDF):
        w = 2 if t == 0xDE else 4; need(w)
        return mp_map(b, i + w, int.from_bytes(b[i:i+w], "big"), depth)
    if 0xD4 <= t <= 0xD8:
        n = 1 << (t - 0xD4); need(n + 1)
        return Ext(b[i], b[i+1:i+1+n]), i + 1 + n
    if t in (0xC7, 0xC8, 0xC9):
        w = {0xC7:1,0xC8:2,0xC9:4}[t]; need(w)
        n = int.from_bytes(b[i:i+w], "big"); i += w; need(n + 1)
        return Ext(b[i], b[i+1:i+1+n]), i + 1 + n
    raise ValueError("unknown msgpack type 0x%02x" % t)

def mp_array(b, i, n, depth):
    out = []
    for _ in range(n):
        v, i = mp_decode(b, i, depth + 1); out.append(v)
    return out, i

def mp_map(b, i, n, depth):
    out = {}
    for _ in range(n):
        k, i = mp_decode(b, i, depth + 1)
        v, i = mp_decode(b, i, depth + 1)
        out[k if isinstance(k, (str, int)) else repr(k)] = v
    return out, i

# ------------------------------------------------------------- JSON shapes --

class Shape:
    def __init__(self):
        self.n = 0
        self.types = Counter()
        self.fields = defaultdict(Shape)
        self.items = None
    def add(self, o):
        self.n += 1
        if o is None: self.types["null"] += 1
        elif isinstance(o, bool): self.types["bool"] += 1
        elif isinstance(o, int): self.types["int"] += 1
        elif isinstance(o, float): self.types["float"] += 1
        elif isinstance(o, str): self.types["string"] += 1
        elif isinstance(o, (bytes, bytearray)): self.types["bytes"] += 1
        elif isinstance(o, Ext): self.types["ext(%d)" % o.code] += 1
        elif isinstance(o, list):
            self.types["array"] += 1
            if self.items is None: self.items = Shape()
            for el in o: self.items.add(el)
        elif isinstance(o, dict):
            self.types["object"] += 1
            for k, v in o.items(): self.fields[str(k)].add(v)
        else:
            self.types[type(o).__name__] += 1
    def show(self, name, parent_n, pad=0):
        t = "|".join(sorted(self.types))
        print("%s%s: %s  (present %d/%d)" % ("  " * pad, name, t, self.n, parent_n))
        if self.items is not None:
            it = self.items
            print("%s[items]: %s  (%d element(s) across %d array(s))" % (
                "  " * (pad + 1), "|".join(sorted(it.types)), it.n, self.types["array"]))
            for k in sorted(it.fields):
                it.fields[k].show(k, it.n, pad + 2)
            if it.items is not None:
                print("%s[items][items]: nested arrays seen" % ("  " * (pad + 2)))
        for k in sorted(self.fields):
            self.fields[k].show(k, self.n, pad + 1)

# -------------------------------------------------------------------- main --

def load(path, mode, skip):
    raw = open(path, "rb").read()
    if mode == "hex":
        raw = binascii.unhexlify(b"".join(raw.split()))
    elif mode == "b64":
        raw = base64.b64decode(raw)
    return raw[skip:]

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=["pb", "msgpack", "json"])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--hex", action="store_true")
    ap.add_argument("--b64", action="store_true")
    ap.add_argument("--skip", type=int, default=0)
    ap.add_argument("--tree", action="store_true")
    a = ap.parse_args()
    mode = "hex" if a.hex else "b64" if a.b64 else "raw"
    ok = bad = 0

    if a.kind == "pb":
        root = PbNode()
        for p in a.files:
            try:
                items = parse_message(load(p, mode, a.skip))
            except (ValueError, binascii.Error) as e:
                print("# skipped %s: %s" % (p, e), file=sys.stderr); bad += 1; continue
            ok += 1
            if a.tree:
                print("## %s" % p); tree(items)
            root.add(items)
        if not ok: sys.exit("no sample parsed as a protobuf message")
        print("// CANDIDATE schema, INFERRED from %d sample(s) (%d skipped). Names are placeholders." % (ok, bad))
        print('syntax = "proto3";')
        out = []
        emit_proto(root, "Msg", root.n, out, set())
        print("\n\n".join(out))
        return

    shape = Shape()
    for p in a.files:
        try:
            if a.kind == "json":
                obj = json.loads(open(p, encoding="utf-8").read())
            else:
                obj, end = mp_decode(load(p, mode, a.skip))
                if end != len(load(p, mode, a.skip)):
                    print("# note: %s has %d trailing bytes" % (p, len(load(p, mode, a.skip)) - end), file=sys.stderr)
        except (ValueError, binascii.Error, json.JSONDecodeError) as e:
            print("# skipped %s: %s" % (p, e), file=sys.stderr); bad += 1; continue
        ok += 1; shape.add(obj)
    if not ok: sys.exit("no sample parsed")
    print("# CANDIDATE shape, INFERRED from %d sample(s) (%d skipped)" % (ok, bad))
    shape.show("$", ok)

if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
