#!/usr/bin/env python3
"""Make the full screen patch from its source.

    python3 build.py ROM OUT.ips

ROM is an unpatched copy of one of the three releases (known by its CRC32).
rows.json has the new cells, by vision and room: each run's row and column in
the vision's ground map, and its map entries in hex, four digits each.
Needs clang with ARM support, lld and llvm-objcopy / llvm-nm.
"""
import json, os, struct, subprocess, sys, tempfile, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = 0x083F0000  # free space at the end of the ROM, in all three releases

# By CRC32: how much lower the game's memory is than Japan's; the table of visions (five pointers each: the four layers and
# the palette); the last two instructions of the VBlank handlers of a vision, a flying one and a hint; where the addresses of two
# line interrupts are kept, and the interrupts (the sky's drift, the waves); the waves' table of lines; the line where the
# darkening ends as he loses a life; where a hint's window is set; how much of the flying road's map is copied, twice
RELEASES = {
    0x8BD23A7F: (0x10, 0x08052AFC, (0x08000B58, 0x08000EB0, 0x08001172), ((0x08001E68, 0x0803BB08), 0x08001299), ((0x08001EA0, 0x0803BB1C), 0x080012CD),
                 0x0800CDF0, 0x0802DC58, (0x0800CF9A, 0x0800D17E, 0x0800E5C8, 0x08043D90), (0x08000ED8, 0x080432A0)),  # Klonoa 2 - Dream Champ Tournament (USA)
    0x766C7F9A: (0x10, 0x08052AFC, (0x08000B58, 0x08000EB0, 0x08001172), ((0x08001E68, 0x0803BB08), 0x08001299), ((0x08001EA0, 0x0803BB1C), 0x080012CD),
                 0x0800CDF0, 0x0802DC58, (0x0800CF9A, 0x0800D17E, 0x0800E5C8, 0x08043D90), (0x08000ED8, 0x080432B0)),  # the same, Virtual Console (Wii U)
    0x8D98DC2C: (0, 0x08052E00, (0x08000B5C, 0x08000EB4, 0x08001176), ((0x08001E58, 0x0803BC8C), 0x0800129D), ((0x08001E90, 0x0803BCA0), 0x080012D1),
                 0x0800CE30, 0x0802DD48, (0x0800CFDA, 0x0800D1BE, 0x0800E608, 0x08043F52), (0x08000EDC, 0x08043454)),  # Kaze no Klonoa G2 - Dream Champ Tournament (Japan)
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


def unpack(rom, at):
    """One of the game's packed files, without the four bytes before its data"""
    size = struct.unpack_from("<I", rom, at)[0]
    d = rom[at + 4:at + 0x40000]
    if size >> 31:
        d = huffman(d)
    return lz77(d)[4:] if size >> 30 else d[:size]


def ground(rom, table, i):
    """The vision's own ground map: its width, height and cells"""
    layer = struct.unpack_from("<I", rom, table + i * 20 + 8 - 0x08000000)[0] - 0x08000000
    _, w, h, _, _, at = struct.unpack_from("<HHHHII", rom, layer)
    return w, h, struct.unpack("<%dH" % (w * h), unpack(rom, at - 0x08000000)[:w * h * 2])


def data(rom, table):
    """rows.json as the code reads it (fullscreen.c, Level, Room and Run), as assembly"""
    visions = json.load(open(os.path.join(HERE, "rows.json")))
    head, body = [" .word 0, 0"] * 57, []
    for name, rooms in visions.items():
        world, vision = name.split("-")
        i = 56 if world == "6" else (int(world) - 1) * 11 + (10 if vision == "EX" else int(vision))
        w, h, cells = ground(rom, table, i)
        list_ = []
        for r in range(1, max(map(int, rooms)) + 1):
            runs = []
            for row, col, new in rooms.get(str(r), []):
                new = [int(new[k:k + 4], 16) for k in range(0, len(new), 4)]
                n, tag = len(new), "c%d_%d_%d" % (i, r, len(runs))
                assert col + n <= w, (name, r, row)
                old = list(cells[row * w + col:][:n]) if row < h else [0xFFFF] * n
                body.append("%s: .hword %s" % (tag, ", ".join(map(str, new + old))))
                runs.append(" .hword %d, %d, %d, 0\n .word %s" % (row, col, n, tag))
            if runs:
                body.append(" .balign 4\nr%d_%d:\n%s" % (i, r, "\n".join(runs)))
            list_.append(" .word %s, %d" % ("r%d_%d" % (i, r) if runs else "0", len(runs)))
        body.append(" .balign 4\nl%d:\n%s" % (i, "\n".join(list_)))
        head[i] = " .word l%d\n .hword %d, %d" % (i, w, len(list_))
    return " .section .rodata\n .global levels\n .balign 4\nlevels:\n" + "\n".join(head + body) + "\n"


def compile_code(assembly, lower):
    with tempfile.TemporaryDirectory() as tmp:
        c, s, d, elf, out = (os.path.join(tmp, n) for n in ("c.o", "d.s", "d.o", "f.elf", "f.bin"))
        open(s, "w").write(assembly)
        subprocess.check_call(["clang", "-target", "armv4t-none-eabi", "-mcpu=arm7tdmi", "-mthumb", "-O2", "-ffreestanding",
                               "-mno-unaligned-access", "-fno-jump-tables", "-fno-builtin", "-Wall", "-DOFF=%d" % lower, "-c", os.path.join(HERE, "fullscreen.c"), "-o", c])
        subprocess.check_call(["clang", "-target", "armv4t-none-eabi", "-mcpu=arm7tdmi", "-c", s, "-o", d])
        subprocess.check_call(["ld.lld", "--section-start=.marker=0x%X" % BASE, "-Ttext=0x%X" % (BASE + 32), "--no-rosegment", "-e", "hook", c, d, "-o", elf])
        subprocess.check_call(["llvm-objcopy", "-O", "binary", "-j", ".marker", "-j", ".text", "-j", ".rodata", elf, out])
        names = subprocess.check_output(["llvm-nm", elf], text=True).split("\n")
        return open(out, "rb").read(), {n.split()[2]: int(n.split()[0], 16) & ~1 for n in names if n}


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
    lower, table, hooks, drift, waves, lines, dark, box, road = release
    code, at = compile_code(data(old, table), lower)
    new = bytearray(old)

    def put(address, b, was):
        k = address - 0x08000000
        assert new[k:k + len(was)] == was, hex(address)
        new[k:k + len(b)] = b

    def word(address, v, was):
        put(address, struct.pack("<I", v), struct.pack("<I", was))

    put(BASE, code, bytes(len(code)))
    for h, name, was in [(h, "hook", "01200880") for h in hooks] + [(h, "boxhook", "08431880") for h in box]:
        d = at[name] - (h + 4)
        put(h, struct.pack("<HH", 0xF000 | d >> 12 & 0x7FF, 0xF800 | d >> 1 & 0x7FF), bytes.fromhex(was))
    for name, (places, was) in (("drift", drift), ("waves", waves)):
        for p in places:
            word(p, at[name] | 1, was)
    put(lines, bytes.fromhex("6130"), bytes.fromhex("7130"))  # the waves' lines: 0 from line 159 on, not 143
    put(lines + 6, bytes.fromhex("4328"), bytes.fromhex("5328"))
    word(dark, 0xFFFF9F00, 0xFFFF8F00)
    for p in road:
        word(p, 0x80000280, 0x80000240)  # all 20 rows of it, not 18
    open(sys.argv[2], "wb").write(ips(old, bytes(new)))
    print("%s: %d bytes added, patched CRC32 %08X" % (os.path.basename(sys.argv[2]), len(code), zlib.crc32(new)))


if __name__ == "__main__":
    main()
