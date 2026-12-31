#!/usr/bin/env python3
"""Make the full screen patch from its source.

    python3 build.py ROM OUT.ips

ROM is an unpatched copy of one of the three releases (known by its CRC32).
rows.json has the new rows, by level and room: the first row and column in the
level's map, and each row's tile numbers in hex. Tiles the game doesn't have
are there too (8 x 8 palette numbers each), with the number of the first.
Needs clang with ARM support, lld and llvm-objcopy / llvm-nm.
"""
import json, os, struct, subprocess, sys, tempfile, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = 0x0836C000  # free space at the end of the ROM, in all three releases
HOOKS = {0x08000A66: "90683078", 0x08000D78: "30780028"}  # in the VBlank handlers of a level and of a boss, after their copies

# Two effects that stop at line 144, where the strip was: the waves in world 5's and 6's boss fights, a table of the 160
# lines; and the darkening as a game ends, which an interrupt ends at line 143 (now 159: the address is in RELEASES)
WAVES = 0x0800C288, "8f2e", "9f2e"

# CRC32: the end of the darkening; the table of maps, and the maps' widths and heights (a vision's three layers, nine levels a world)
RELEASES = {
    0xF74E1036: (0x08024E78, 0x081892BC, 0x08051C76, 0x08051DBA),  # Klonoa - Empire of Dreams (USA)
    0x69492530: (0x08024E78, 0x081892D0, 0x08051C8A, 0x08051DCE),  # Klonoa - Empire of Dreams (Europe)
    0xB51D97DE: (0x08024E6C, 0x08189328, 0x08051CC2, 0x08051E06),  # Kaze no Klonoa - Yumemiru Teikoku (Japan)
}


def lz77(d):
    size, out, p = int.from_bytes(d[1:4], "little"), bytearray(), 4
    while len(out) < size:
        flags, p = d[p], p + 1
        for bit in range(7, -1, -1):
            if flags >> bit & 1:
                back = ((d[p] & 15) << 8 | d[p + 1]) + 1
                for _ in range((d[p] >> 4) + 3):
                    out.append(out[-back])
                p += 2
            else:
                out.append(d[p])
                p += 1
            if len(out) >= size:
                break
    return bytes(out[:size])


def huffman(d):
    bits, size = d[0] & 15, int.from_bytes(d[1:4], "little")
    p, root = 4 + (d[4] + 1) * 2, 5
    out, node, word, have = bytearray(), root, 0, 0
    while len(out) < size:
        stream, p = struct.unpack_from("<I", d, p)[0], p + 4
        for i in range(31, -1, -1):
            side, n = stream >> i & 1, d[node]
            node = (node & ~1) + (n & 63) * 2 + 2 + side
            if n >> (7 - side) & 1:
                word |= d[node] << have
                have += bits
                node = root
                if have == 32:
                    out += word.to_bytes(4, "little")
                    word = have = 0
                    if len(out) >= size:
                        break
    return bytes(out[:size])


def level_map(rom, tables, world, level):
    """The level's own map: its width, height and cells"""
    i = (world - 1) * 27 + level * 3 + 2
    at = struct.unpack_from("<I", rom, tables[0] + i * 4 - 0x08000000)[0] - 0x08000000
    w, h = (struct.unpack_from("<H", rom, t + i * 2 - 0x08000000)[0] for t in tables[1:])
    packed = struct.unpack_from("<I", rom, at)[0]
    d = rom[at + 4:at + 0x10000]
    cells = lz77(huffman(d) if packed >> 31 else d)[4:]
    return w, h, cells


def data(rom, tables):
    """rows.json as the code reads it (fullscreen.c, Level and Room), as assembly"""
    levels = json.load(open(os.path.join(HERE, "rows.json")))
    head, body = [], []
    for world in range(1, 7):
        for level in range(1, 9):
            name = "%d-%d" % (world, level)
            if name not in levels:
                head.append(" .hword 0, 0\n .word 0, 0\n .byte 0, 0, 0, 0")
                continue
            l, tag = levels[name], "l%d%d" % (world, level)
            w, h, cells = level_map(rom, tables, world, level)
            count, rooms = max([int(r) for r in l["rooms"]] or [0]), []
            for r in range(1, count + 1):
                q = l["rooms"].get(str(r))
                if not q:
                    rooms.append(" .hword 0, 0, 0, 0\n .word 0")
                    continue
                new = [bytes.fromhex(c) for c in q["cells"]]
                n = len(new[0])
                old = [cells[(q["row"] + y) * w + q["col"]:][:n] if q["row"] + y < h else bytes(n) for y in range(len(new))]
                assert q["col"] + n <= w and all(len(c) == n for c in new + old), (name, r)
                rooms.append(" .hword %d, %d, %d, %d\n .word %sr%d" % (q["row"], q["col"], len(new), n, tag, r))
                body.append("%sr%d: .byte %s" % (tag, r, ", ".join(map(str, b"".join(new + old)))))
            body.append(" .balign 4\n%srooms:\n%s" % (tag, "\n".join(rooms)))
            tiles = [bytes.fromhex(t) for t in l.get("tiles", [])]
            if tiles:
                body.append(" .balign 4\n%stiles: .byte %s" % (tag, ", ".join(map(str, b"".join(tiles)))))
            head.append(" .hword %d, %d\n .word %srooms, %s\n .byte %d, %d, %d, %d" % (
                w, h, tag, tag + "tiles" if tiles else "0", count, l.get("first", 0), len(tiles), l.get("sky", 0)))
    return " .section .rodata\n .global levels\n .balign 4\nlevels:\n" + "\n".join(head + body) + "\n"


def compile_code(assembly):
    with tempfile.TemporaryDirectory() as tmp:
        c, s, d, elf, out = (os.path.join(tmp, n) for n in ("c.o", "d.s", "d.o", "f.elf", "f.bin"))
        open(s, "w").write(assembly)
        subprocess.check_call(["clang", "-target", "armv4t-none-eabi", "-mcpu=arm7tdmi", "-mthumb", "-O2", "-ffreestanding",
                               "-mno-unaligned-access", "-fno-jump-tables", "-fno-builtin", "-Wall", "-c", os.path.join(HERE, "fullscreen.c"), "-o", c])
        subprocess.check_call(["clang", "-target", "armv4t-none-eabi", "-mcpu=arm7tdmi", "-c", s, "-o", d])
        subprocess.check_call(["ld.lld", "--section-start=.marker=0x%X" % BASE, "-Ttext=0x%X" % (BASE + 32), "--no-rosegment", "-e", "hook", c, d, "-o", elf])
        subprocess.check_call(["llvm-objcopy", "-O", "binary", "-j", ".marker", "-j", ".text", "-j", ".rodata", elf, out])
        names = subprocess.check_output(["llvm-nm", elf], text=True).split("\n")
        return open(out, "rb").read(), next(int(n.split()[0], 16) & ~1 for n in names if n.endswith(" hook"))


def ips(old, new):
    out, runs = b"PATCH", []
    for i in (k for k in range(len(old)) if old[k] != new[k]):
        if runs and i - runs[-1][1] <= 8 and i - runs[-1][0] < 0xFFF0:
            runs[-1][1] = i
        else:
            runs.append([i, i])
    for a, b in runs:
        out += a.to_bytes(3, "big") + (b + 1 - a).to_bytes(2, "big") + new[a:b + 1]
    return out + b"EOF"


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    old = open(sys.argv[1], "rb").read()
    release = RELEASES.get(zlib.crc32(old))
    if not release:
        sys.exit("not an unpatched copy of a release this patch is for")
    dark, *tables = release
    code, hook = compile_code(data(old, tables))
    new = bytearray(old)

    def put(address, b, was):
        at = address - 0x08000000
        assert new[at:at + len(was)] == was, hex(address)
        new[at:at + len(b)] = b

    put(BASE, code, bytes(len(code)))
    for at, was in HOOKS.items():
        d = hook - (at + 4)
        put(at, struct.pack("<HH", 0xF000 | d >> 12 & 0x7FF, 0xF800 | d >> 1 & 0x7FF), bytes.fromhex(was))
    put(WAVES[0], bytes.fromhex(WAVES[2]), bytes.fromhex(WAVES[1]))
    put(dark, struct.pack("<I", 0xFFFF9F00), struct.pack("<I", 0xFFFF8F00))
    open(sys.argv[2], "wb").write(ips(old, bytes(new)))
    print("%s: %d bytes added, patched CRC32 %08X" % (os.path.basename(sys.argv[2]), len(code), zlib.crc32(new)))


if __name__ == "__main__":
    main()
