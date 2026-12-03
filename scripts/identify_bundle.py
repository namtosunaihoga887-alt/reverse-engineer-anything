#!/usr/bin/env python3
"""Identify a file by magic bytes and a few format markers. Static, read-only.

Usage: identify_bundle.py FILE [FILE...]

Prints one line per file: what the bytes declare and the confidence. A marker
is an observation about this file's bytes; it does not establish behavior.
Covers: Hermes bytecode, Metro JS bundle, Dart snapshot symbols (ELF/Mach-O),
IL2CPP metadata, UnityFS (declared Unity version), Godot PCK (declared engine
version), GameMaker/IFF FORM chunk list, Unreal pak footer, PyInstaller cookie,
WebAssembly, DEX, ZIP/APK, SQLite, gzip.
"""
import struct, sys

DART_MARKERS = [b"_kDartVmSnapshotData", b"_kDartIsolateSnapshotData",
                b"_kDartVmSnapshotInstructions", b"_kDartIsolateSnapshotInstructions"]

def identify(path):
    with open(path, "rb") as fh:
        data = fh.read()
    n = len(data)
    head, tail = data[:16], data[-512:]
    found = []
    if head[:8] == bytes.fromhex("c61fbc03c103191f") and n >= 12:
        found.append("Hermes bytecode, bytecode version %d (magic at offset 0)" % struct.unpack("<I", data[8:12])[0])
    if head[:4] == bytes.fromhex("af1bb1fa") and n >= 8:
        found.append("IL2CPP global-metadata, metadata version %d (magic at offset 0)" % struct.unpack("<i", data[4:8])[0])
    if head[:8] == b"UnityFS\x00":
        msg = "UnityFS asset bundle (signature at offset 0)"
        try:
            fmt = struct.unpack(">I", data[8:12])[0]
            end1 = data.index(b"\x00", 12)
            end2 = data.index(b"\x00", end1 + 1)
            player = data[12:end1].decode("ascii", "replace")
            engine = data[end1 + 1:end2].decode("ascii", "replace")
            if len(player) < 40 and len(engine) < 40:
                msg += "; bundle format %d, declared player version %r, engine revision %r" % (fmt, player, engine)
        except (ValueError, struct.error):
            pass
        found.append(msg)
    if head[:4] == b"GDPC":
        msg = "Godot PCK (GDPC magic at offset 0)"
        if n >= 20:
            pv, vmaj, vmin, vrev = struct.unpack("<4I", data[4:20])
            if vmaj < 100 and vmin < 100 and vrev < 1000:
                msg += "; pack format %d, header declares engine version %d.%d.%d" % (pv, vmaj, vmin, vrev)
        found.append(msg)
    if head[:4] == b"FORM" and n >= 12 and struct.unpack("<I", data[4:8])[0] == n - 8:
        chunks, i = [], 8
        while i + 8 <= n and len(chunks) < 40:
            name = data[i:i + 4]
            size = struct.unpack("<I", data[i + 4:i + 8])[0]
            if not (name.isalnum() and name.isupper()) or i + 8 + size > n:
                break
            chunks.append("%s(%d)" % (name.decode(), size))
            i += 8 + size
        if chunks:
            found.append("IFF FORM container with chunks %s (the layout used by GameMaker data.win; GEN8 holds general info)" % ", ".join(chunks[:12]) + (" ..." if len(chunks) > 12 else ""))
    if head[:4] == b"\x00asm":
        found.append("WebAssembly module, version %d" % struct.unpack("<I", data[4:8])[0])
    if head[:4] == b"dex\n":
        found.append("DEX, version %s" % data[4:7].decode("ascii", "replace"))
    if head[:15] == b"SQLite format 3":
        found.append("SQLite database")
    if head[:2] == b"\x1f\x8b":
        found.append("gzip stream")
    if head[:4] == b"PK\x03\x04":
        found.append("ZIP container (APK/AAB/IPA/JAR/ZIP; inventory with open_binary)")
    if bytes.fromhex("e1126f5a") in tail:
        found.append("Unreal pak footer magic seen in last 512 bytes (low confidence; verify with an inventory)")
    if b"MEI\x0c\x0b\x0a\x0b\x0e" in data[-4096:]:
        found.append("PyInstaller CArchive cookie seen near end of file")
    is_elf = head[:4] == b"\x7fELF"
    is_macho = head[:4] in (bytes.fromhex("cffaedfe"), bytes.fromhex("cefaedfe"), bytes.fromhex("cafebabe"), bytes.fromhex("feedfacf"), bytes.fromhex("feedface"))
    if is_elf or is_macho:
        kind = "ELF" if is_elf else "Mach-O"
        hits = [m.decode() for m in DART_MARKERS if m in data]
        found.append(kind + " executable" + (("; Dart snapshot marker symbols present: " + ", ".join(hits)) if hits else ""))
    if head[:2] == b"MZ":
        found.append("PE/DOS executable (MZ); use inspect_pe_* tools")
    if not found:
        sample = data[:4096]
        try:
            txt = sample.decode("utf-8")
            if "__d(" in txt or "__BUNDLE_START_TIME__" in txt:
                found.append("Plain-text Metro (React Native) JavaScript bundle markers")
            elif txt.lstrip().startswith(("{", "[")):
                found.append("Text that looks like JSON")
            else:
                found.append("UTF-8 text, no known binary magic")
        except UnicodeDecodeError:
            found.append("Unknown binary; first bytes: " + head.hex())
    return found

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for p in sys.argv[1:]:
        try:
            for f in identify(p):
                print("%s: %s [observed: byte markers]" % (p, f))
        except OSError as e:
            print("%s: cannot read (%s)" % (p, e), file=sys.stderr)

if __name__ == "__main__":
    main()
