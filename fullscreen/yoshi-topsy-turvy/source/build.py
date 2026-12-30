#!/usr/bin/env python3
"""Make the full screen patch from the drawn rows.

    python3 build.py ROM OUT.ips

ROM is an unpatched copy of one of the three releases (known by its CRC32).
Needs only Python. The new rows are in rows.json, beside this file.
"""
import json, os, struct, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROM = 0x08000000
RECORD = 0x58      # bytes in a stage's record
STAGES = 0xEC      # the last stage's number
MARKER = b"GBADS-FULLSCREEN" + bytes(14) + b"\1\0"  # gba-ds, docs/FULLSCREEN.md: the game keeps its own HUD

# CRC32: the name, the stage table, the moving wall's sprite, the word that points to it, the bar's mode mask
RELEASES = {
    0xE64C265C: ("USA", 0x083E4184, 0x08126C30, 0x08014268, 0x0803E91C),
    0x05F4D0AA: ("Europe", 0x08483A0C, 0x08127B50, 0x08014258, 0x0803F008),
    0x31594B7A: ("Japan", 0x083DF900, 0x081275A0, 0x08014258, 0x0803E6AC),
}


def unpack(rom, at):
    """The game's own compression: (data, bytes used). 3 bytes of size, then an LZ whose bits come low bit first."""
    size = rom[at] << 16 | rom[at + 1] << 8 | rom[at + 2]
    p, out, bits, left = at + 3, bytearray(), 0, 0

    def bit():
        nonlocal p, bits, left
        if not left:
            bits, left, p = rom[p], 8, p + 1
        b = bits & 1
        bits, left = bits >> 1, left - 1
        return b

    while len(out) < size:
        if bit():
            out.append(rom[p])
            p += 1
            continue
        if bit():
            v = rom[p] | rom[p + 1] << 8
            p += 2
            back, n = 8192 - (v >> 3), (v & 7) + 2
            if not v & 7:
                n = rom[p] + 1
                p += 1
        else:
            n = bit() << 1
            n = (n | bit()) + 2
            back = 256 - rom[p]
            p += 1
        for _ in range(n):
            out.append(out[-back])
    return bytes(out[:size]), p + 3 - at  # (the end mark: up to 3 bytes)


def pack(b):
    """The same compression, choosing the longest match each time."""
    out, seen = bytearray(len(b).to_bytes(3, "big")), {}
    where, used = 0, 8

    def bit(v):
        nonlocal where, used
        if used == 8:
            where, used = len(out), 0
            out.append(0)
        out[where] |= v << used
        used += 1

    i = 0
    while i < len(b):
        n = back = 0
        for j in reversed(seen.get(b[i:i + 3], [])[-400:]):
            if i - j > 8191:
                break
            k = 3
            while k < 256 and i + k < len(b) and b[j + k] == b[i + k]:
                k += 1
            if i + k <= len(b) and k > n:
                n, back = k, i - j
        if n >= 3 and i + 3 <= len(b):
            if n <= 5 and back <= 256:
                for v in (0, 0, n - 2 >> 1, n - 2 & 1):
                    bit(v)
                out.append(256 - back)
            else:
                bit(0), bit(1)
                v = 8192 - back << 3
                out += struct.pack("<H", v | n - 2) if n <= 9 else struct.pack("<HB", v, n - 1)
        else:
            n = 1
            bit(1)
            out.append(b[i])
        for j in range(i, i + n):
            seen.setdefault(b[j:j + 3], []).append(j)
        i += n
    bit(0), bit(1)
    return bytes(out + b"\0\0\0")


def taller_wall(rom, at):
    """The moving wall's sprite with 16 more rows. The wall is three copies of a 64x48 sprite, one under the other, so it
    ends at row 144; the game's bar hid that. Each frame gets its own top 16 rows again under its last row. On the upper
    two copies they fall exactly on the next copy's top.
    A sprite: 4 frames of 4 bytes (where its pieces are, how long, the next one), then a frame's pieces, 8 bytes each
    (tiles / 16, x, y, size and flags; 0x80: the last), and its tiles."""
    head, frames = bytearray(rom[at:at + 20]), []
    for f in range(4):
        p = at + f * 4 + struct.unpack_from("<h", rom, at + f * 4)[0]
        pieces = [list(struct.unpack_from("<HhhH", rom, p + 8 * i)) for i in range(3)]
        assert [q[1:] for q in pieces] == [[0, 0, 0x0B], [0, 32, 0x0A], [32, 32, 0x8A]], "not the wall"
        tiles = [rom[at + q[0] * 16:at + q[0] * 16 + n * 32] for q, n in zip(pieces, (32, 8, 8))]
        top = lambda x: b"".join(tiles[0][(row * 8 + x) * 32:(row * 8 + x + 4) * 32] for row in (0, 1))
        frames.append(tiles + [top(0), top(4)])
    out, body = head + bytes(4 * 5 * 8), bytearray()
    first = (len(out) + 15) & ~15
    for f, tiles in enumerate(frames):
        p = 20 + f * 40
        struct.pack_into("<h", out, f * 4, p - f * 4)
        for i, (x, y, size) in enumerate(((0, 0, 0x0B), (0, 32, 0x0A), (32, 32, 0x0A), (0, 48, 0x0A), (32, 48, 0x8A))):
            struct.pack_into("<HhhH", out, p + i * 8, (first + len(body)) // 16, x, y, size)
            body += tiles[i]
    return bytes(out.ljust(first, b"\0") + body)


def ips(old, new):
    """An IPS patch. No record starts at the offset that spells EOF, and none is over 65,535 bytes."""
    out, runs = bytearray(b"PATCH"), []
    for i in (k for k in range(len(old)) if old[k] != new[k]):
        if runs and i - runs[-1][1] <= 8:
            runs[-1][1] = i
        else:
            runs.append([i, i])
    for a, b in runs:
        while a <= b:
            if a == 0x454F46:
                a -= 1
            n = min(b + 1 - a, 0xFFFF)
            if a + n == 0x454F46:
                n -= 1
            out += a.to_bytes(3, "big") + n.to_bytes(2, "big") + new[a:a + n]
            a += n
    return bytes(out + b"EOF")


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    old = open(sys.argv[1], "rb").read()
    if zlib.crc32(old) not in RELEASES:
        sys.exit("not an unpatched copy of a release this patch is for")
    name, table, wall, wall_word, bar_mask = RELEASES[zlib.crc32(old)]
    new = bytearray(old)
    word = lambda at: struct.unpack_from("<I", old, at - ROM)[0]
    # The words in the records that point to each map: 2 for the ground, 14 for the layer in front of it
    users = {}
    for stage in range(1, STAGES + 1):
        for k in (2, 14):
            users.setdefault(word(table + stage * RECORD + 4 * k), []).append(table + stage * RECORD + 4 * k)
    maps, room = [], []
    for m in json.load(open(os.path.join(HERE, "rows.json"))):
        at = word(table + m["stage"] * RECORD + (56 if m["layer"] else 8))
        data, used = unpack(old, at - ROM)
        assert zlib.crc32(data) == int(m["crc32"], 16), "stage %X: not the map the rows were drawn for" % m["stage"]
        data = bytearray(data)
        for i, tile in m.get("changed", []):
            struct.pack_into("<H", data, i * 2, tile)
        for row in m["rows"]:
            data += struct.pack("<%dH" % len(row), *row)
        maps.append((pack(bytes(data)), at))
        room.append([at - ROM, at - ROM + used - 3])  # (without the end mark, whose length isn't certain)
    # The moving wall reaches the bottom of the screen
    assert word(wall_word) == wall
    users[wall] = [wall_word]
    maps.append((taller_wall(old, wall - ROM), wall))
    # The lava sky: a 32x32 map whose last two rows (from row 144 of the screen) are one plain tile. The game's own rows
    # 27 to 29 are rows 26 to 24 upside down, so rows 30 and 31 go on the same way: 23 and 22
    lava = [r + 24 for r in range(table + RECORD, table + STAGES * RECORD + 1, RECORD) if word(r + 44) == 0x60]
    sky = word(lava[0])
    assert all(word(r) == sky for r in lava)
    data = list(struct.unpack("<1024H", unpack(old, sky - ROM)[0]))
    assert set(data[30 * 32:]) == {0x191}
    for row in (30, 31):
        data[row * 32:row * 32 + 32] = [t ^ 0x800 for t in data[(53 - row) * 32:(54 - row) * 32]]
    users[sky] = lava
    maps.append((pack(struct.pack("<1024H", *data)), sky))
    # From row 136 the game goes to screen mode 0, for the bar: a turning layer (the snowball, the big wheel) stopped there
    assert word(bar_mask) == 0xFFF8
    struct.pack_into("<I", new, bar_mask - ROM, 0xFFFF)
    # Where they go: the empty end of the ROM, then the places of the maps they replace
    end = len(old)
    while old[end - 1] == old[-1]:
        end -= 1
    end = (end + 0x100 + 15) & ~15
    new[end:end + 32] = MARKER
    room = [[end + 32, len(old)]] + sorted(room)
    inside = 0
    for data, at in sorted(maps, key=lambda m: -len(m[0])):
        place = next((r for r in room if r[1] - r[0] >= len(data)), None)
        assert place, "no room left"
        inside += place is not room[0]
        place[0] = place[0] + 15 & ~15 if at == wall else place[0]
        new[place[0]:place[0] + len(data)] = data
        for u in users[at]:
            struct.pack_into("<I", new, u - ROM, ROM + place[0])
        place[0] += len(data)
    patch = ips(old, new)
    open(sys.argv[2], "wb").write(patch)
    print("%s: %d maps, %d of them in an old map's place; %d bytes; patched ROM CRC32 %08X"
          % (name, len(maps) - 2, inside, len(patch), zlib.crc32(new)))


if __name__ == "__main__":
    main()
