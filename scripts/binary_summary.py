#!/usr/bin/env python3
"""Header-level summary of ELF, PE and Mach-O files. Read-only; no disassembly.

Usage: binary_summary.py FILE [--all]

Reports architecture, type, entry point, sections with entropy, imported
libraries and functions, exports, and a few declarations (Authenticode data
present, .NET header present, Mach-O encryption flag). Lists are capped; --all
removes the cap.

Everything printed is observed from headers. Entropy flags (high entropy, W+X
sections) are hints that something may be packed or self-modifying; they are not
proof. Timestamps are as declared and can be forged. No code is analyzed.
"""
import argparse, math, os, struct, sys
from collections import Counter

LIMIT = 40

def entropy(b):
    if not b: return 0.0
    c = Counter(b); n = len(b)
    return -sum(v / n * math.log2(v / n) for v in c.values())

def cstr(data, off, maxlen=300):
    if off < 0 or off >= len(data): return ""
    end = data.find(b"\x00", off, off + maxlen)
    return data[off:end if end != -1 else off + maxlen].decode("latin-1")

def cap(items, all_):
    items = list(items)
    return items if all_ else items[:LIMIT], max(0, len(items) - LIMIT) if not all_ else 0

# ----------------------------------------------------------------------- ELF
ELF_MACH = {3: "x86", 62: "x86-64", 40: "ARM", 183: "AArch64", 8: "MIPS", 243: "RISC-V", 20: "PowerPC", 21: "PowerPC64"}
ELF_TYPE = {1: "relocatable", 2: "executable", 3: "shared object or PIE", 4: "core"}

def elf(data, all_):
    cls, enc = data[4], data[5]
    if cls not in (1, 2) or enc not in (1, 2):
        print("ELF with unsupported class/encoding"); return
    e = "<" if enc == 1 else ">"; is64 = cls == 2
    if is64:
        (etype, mach, _v, entry, phoff, shoff, _fl, _eh, _ps, phnum, shentsize, shnum, shstrndx) = struct.unpack(e + "HHIQQQIHHHHHH", data[16:64])
    else:
        (etype, mach, _v, entry, phoff, shoff, _fl, _eh, _ps, phnum, shentsize, shnum, shstrndx) = struct.unpack(e + "HHIIIIIHHHHHH", data[16:52])
    print("format: ELF %d-bit %s-endian; machine: %s; type: %s" % (32 * cls, "little" if enc == 1 else "big", ELF_MACH.get(mach, mach), ELF_TYPE.get(etype, etype)))
    print("entry point: 0x%x [observed: header]" % entry)
    secs = []
    for i in range(shnum):
        o = shoff + i * shentsize
        if o + shentsize > len(data): break
        if is64:
            nm, st, fl, addr, off, size, link, info, al, es = struct.unpack(e + "IIQQQQIIQQ", data[o:o + 64])
        else:
            nm, st, fl, addr, off, size, link, info, al, es = struct.unpack(e + "IIIIIIIIII", data[o:o + 40])
        secs.append(dict(nm=nm, type=st, flags=fl, addr=addr, off=off, size=size, link=link, es=es))
    if not secs:
        print("no section headers (stripped or packed layout)"); return
    strtab = secs[shstrndx] if shstrndx < len(secs) else None
    for s in secs:
        s["name"] = cstr(data, strtab["off"] + s["nm"]) if strtab else ""
    print("\nsections:")
    hints = []
    for s in secs[: (None if all_ else 30)]:
        ent = entropy(data[s["off"]:s["off"] + min(s["size"], 4 << 20)]) if s["type"] != 8 and s["size"] else 0.0
        flag = ""
        if s["flags"] & 1 and s["flags"] & 4: flag += " W+X"; hints.append("section %s is writable and executable" % s["name"])
        if ent > 7.2 and s["size"] > 4096: flag += " high-entropy"; hints.append("section %s has entropy %.2f" % (s["name"], ent))
        print("  %-18s size=%-9d entropy=%.2f%s" % (s["name"] or "(null)", s["size"], ent, flag))
    names = {s["name"] for s in secs}
    print("\nhas .symtab: %s (absent usually means stripped)" % (".symtab" in names))
    dyn = next((s for s in secs if s["type"] == 6), None)
    if dyn:
        dstr = secs[dyn["link"]]
        esz = 16 if is64 else 8
        needed, rpath = [], []
        for i in range(dyn["size"] // esz):
            tag, val = struct.unpack(e + ("qQ" if is64 else "iI"), data[dyn["off"] + i * esz: dyn["off"] + (i + 1) * esz])
            if tag == 0: break
            if tag == 1: needed.append(cstr(data, dstr["off"] + val))
            if tag in (15, 29): rpath.append(cstr(data, dstr["off"] + val))
        print("needed libraries: %s" % (", ".join(needed) or "none"))
        if rpath: print("rpath/runpath: %s" % ", ".join(rpath))
    ds = next((s for s in secs if s["type"] == 11), None)
    if ds:
        esz = 24 if is64 else 16
        dstr = secs[ds["link"]]
        imports, exports = [], []
        for i in range(1, ds["size"] // esz):
            o = ds["off"] + i * esz
            if is64:
                nm, info, _oth, shndx, val, sz = struct.unpack(e + "IBBHQQ", data[o:o + 24])
            else:
                nm, val, sz, info, _oth, shndx = struct.unpack(e + "IIIBBH", data[o:o + 16])
            name = cstr(data, dstr["off"] + nm)
            if not name: continue
            if shndx == 0: imports.append(name)
            elif info & 0xf == 2 and val: exports.append(name)
        lst, more = cap(imports, all_)
        print("\nimported symbols (%d): %s%s" % (len(imports), ", ".join(lst), " ... +%d more" % more if more else ""))
        lst, more = cap(exports, all_)
        print("exported functions (%d): %s%s" % (len(exports), ", ".join(lst), " ... +%d more" % more if more else ""))
    for h in hints: print("hint: " + h + " (not proof)")

# ------------------------------------------------------------------------ PE
PE_MACH = {0x14c: "x86", 0x8664: "x86-64", 0x1c0: "ARM", 0x1c4: "ARM Thumb-2", 0xaa64: "ARM64"}
PE_SUBSYS = {1: "native", 2: "Windows GUI", 3: "Windows console", 9: "Windows CE", 10: "EFI application"}

def pe(data, all_):
    lf = struct.unpack("<I", data[0x3c:0x40])[0]
    if data[lf:lf + 4] != b"PE\x00\x00":
        print("MZ header without a PE signature (DOS or other format)"); return
    mach, nsec, ts, _ps, _ns, sizeopt, chars = struct.unpack("<HHIIIHH", data[lf + 4:lf + 24])
    opt = lf + 24
    magic = struct.unpack("<H", data[opt:opt + 2])[0]
    plus = magic == 0x20b
    if magic not in (0x10b, 0x20b):
        print("unknown optional header magic 0x%x" % magic); return
    entry = struct.unpack("<I", data[opt + 16:opt + 20])[0]
    base = struct.unpack("<Q", data[opt + 24:opt + 32])[0] if plus else struct.unpack("<I", data[opt + 28:opt + 32])[0]
    subsys, dllch = struct.unpack("<HH", data[opt + 68:opt + 72])
    nrva = struct.unpack("<I", data[opt + (108 if plus else 92):opt + (112 if plus else 96)])[0]
    ddo = opt + (112 if plus else 96)
    dirs = [struct.unpack("<II", data[ddo + 8 * i:ddo + 8 * i + 8]) for i in range(min(nrva, 16))]
    print("format: PE%s; machine: %s; %s; subsystem: %s" % ("32+ (64-bit)" if plus else "32", PE_MACH.get(mach, hex(mach)), "DLL" if chars & 0x2000 else "executable", PE_SUBSYS.get(subsys, subsys)))
    print("declared build timestamp: %d (can be forged); image base: 0x%x; entry RVA: 0x%x" % (ts, base, entry))
    so = opt + sizeopt
    secs = []
    for i in range(nsec):
        o = so + 40 * i
        name = data[o:o + 8].rstrip(b"\x00").decode("latin-1")
        vsz, va, rsz, rptr = struct.unpack("<IIII", data[o + 8:o + 24])
        flags = struct.unpack("<I", data[o + 36:o + 40])[0]
        secs.append(dict(name=name, vsz=vsz, va=va, rsz=rsz, rptr=rptr, flags=flags))
    def rva2off(r):
        for s in secs:
            if s["va"] <= r < s["va"] + max(s["vsz"], s["rsz"]):
                return r - s["va"] + s["rptr"]
        return None
    print("\nsections:")
    hints = []
    for s in secs:
        ent = entropy(data[s["rptr"]:s["rptr"] + min(s["rsz"], 4 << 20)]) if s["rsz"] else 0.0
        flag = ""
        if s["flags"] & 0x20000000 and s["flags"] & 0x80000000: flag += " W+X"; hints.append("section %s is writable and executable" % s["name"])
        if ent > 7.2 and s["rsz"] > 4096: flag += " high-entropy"; hints.append("section %s has entropy %.2f" % (s["name"], ent))
        print("  %-10s raw=%-9d virtual=%-9d entropy=%.2f%s" % (s["name"], s["rsz"], s["vsz"], ent, flag))
    if len(dirs) > 1 and dirs[1][0]:
        io = rva2off(dirs[1][0]); mods = []
        while io is not None and io + 20 <= len(data):
            oft, _t, _f, nm, ft = struct.unpack("<IIIII", data[io:io + 20])
            if nm == 0 and ft == 0: break
            dll = cstr(data, rva2off(nm) or 0)
            tho = rva2off(oft or ft); funcs = []
            step = 8 if plus else 4
            while tho is not None and tho + step <= len(data):
                v = struct.unpack("<Q" if plus else "<I", data[tho:tho + step])[0]
                if v == 0: break
                if v >> (63 if plus else 31): funcs.append("#%d" % (v & 0xffff))
                else:
                    no = rva2off(v & 0x7fffffff)
                    funcs.append(cstr(data, no + 2) if no is not None else "?")
                tho += step
            mods.append((dll, funcs)); io += 20
        print("\nimports (%d libraries):" % len(mods))
        for dll, funcs in mods[: (None if all_ else LIMIT)]:
            lst, more = cap(funcs, all_)
            print("  %s: %s%s" % (dll, ", ".join(lst), " ... +%d more" % more if more else ""))
    if len(dirs) > 0 and dirs[0][0]:
        eo = rva2off(dirs[0][0])
        if eo and eo + 40 <= len(data):
            nnames, _af, an, _ao = struct.unpack("<IIII", data[eo + 24:eo + 40])
            ao = rva2off(an); names = []
            for i in range(min(nnames, 500)):
                r = struct.unpack("<I", data[ao + 4 * i:ao + 4 * i + 4])[0]
                names.append(cstr(data, rva2off(r) or 0))
            lst, more = cap(names, all_)
            print("\nexports (%d): %s%s" % (nnames, ", ".join(lst), " ... +%d more" % more if more else ""))
    if len(dirs) > 4 and dirs[4][1]:
        print("\ncertificate table present: %d bytes of Authenticode data (not verified here)" % dirs[4][1])
    if len(dirs) > 14 and dirs[14][0]:
        print("CLR header present: this is a managed (.NET) assembly; use a managed decompiler")
    for h in hints: print("hint: " + h + " (not proof)")

# --------------------------------------------------------------------- Mach-O
CPU = {7: "x86", 0x01000007: "x86-64", 12: "ARM", 0x0100000c: "ARM64"}
FTYPE = {1: "object", 2: "executable", 6: "dylib", 8: "bundle"}

def macho(data, all_):
    magic = data[:4]
    if magic == bytes.fromhex("cafebabe"):
        n = struct.unpack(">I", data[4:8])[0]
        print("format: Mach-O universal (fat) binary with %d slice(s):" % n)
        for i in range(min(n, 8)):
            cpu, _sub, off, size, _al = struct.unpack(">iiIII", data[8 + 20 * i:28 + 20 * i])
            print("  slice %d: cpu %s, offset %d, size %d" % (i, CPU.get(cpu, cpu), off, size))
        print("analyze one slice at a time; this script summarizes thin files")
        return
    if magic not in (bytes.fromhex("cffaedfe"), bytes.fromhex("cefaedfe")):
        print("Mach-O variant not supported by this script (big-endian thin file)"); return
    is64 = magic == bytes.fromhex("cffaedfe")
    hdr = 32 if is64 else 28
    cpu, _sub, ftype, ncmds, sizecmds, _fl = struct.unpack("<iiIIII", data[4:28])
    print("format: Mach-O %d-bit; cpu: %s; type: %s; load commands: %d" % (64 if is64 else 32, CPU.get(cpu, cpu), FTYPE.get(ftype, ftype), ncmds))
    off, dylibs, rpaths, notes = hdr, [], [], []
    for _ in range(ncmds):
        if off + 8 > len(data): break
        cmd, size = struct.unpack("<II", data[off:off + 8])
        if cmd in (0xC, 0x80000018, 0x8000001F):
            no = struct.unpack("<I", data[off + 8:off + 12])[0]
            dylibs.append(cstr(data, off + no))
        elif cmd == 0x8000001C:
            no = struct.unpack("<I", data[off + 8:off + 12])[0]; rpaths.append(cstr(data, off + no))
        elif cmd in (0x21, 0x2C):
            cryptid = struct.unpack("<I", data[off + 16:off + 20])[0]
            notes.append("encryption info present, cryptid=%d (1 means the binary is encrypted; contents are not analyzable until decrypted by the owner)" % cryptid)
        elif cmd == 0x1D:
            notes.append("code signature load command present (not verified here)")
        if size == 0: break
        off += size
    lst, more = cap(dylibs, all_)
    print("linked libraries (%d): %s%s" % (len(dylibs), ", ".join(lst), " ... +%d more" % more if more else ""))
    if rpaths: print("rpaths: " + ", ".join(rpaths))
    for n in notes: print(n)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file"); ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    if os.path.getsize(a.file) > 1 << 29:
        sys.exit("file larger than 512 MB; not loaded")
    data = open(a.file, "rb").read()
    print("file: %s (%d bytes)" % (a.file, len(data)))
    if data[:4] == b"\x7fELF": elf(data, a.all)
    elif data[:2] == b"MZ": pe(data, a.all)
    elif data[:4] in (bytes.fromhex("cffaedfe"), bytes.fromhex("cefaedfe"), bytes.fromhex("cafebabe")): macho(data, a.all)
    else: print("not an ELF, PE or Mach-O file (try identify_bundle.py)")

if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
    except (struct.error, IndexError) as e:
        sys.exit("header parse failed (truncated or unusual file): %s" % e)
