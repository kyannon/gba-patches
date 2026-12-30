#!/usr/bin/env python3
"""Make index.txt, the list GBA DS reads, from every patch's patch.json.

    python3 tools/index.py            write index.txt
    python3 tools/index.py --check    fail if index.txt is out of date

A patch.json is in the patch's own folder, two levels down
(translations/taxi-3/patch.json). It holds one patch, or a list of them:

    code   the game code in the ROM's header (4 letters)
    name   what GBA DS calls the patch: "English translation v1.0"
    file   the patch file, in the same folder (.ips, .ups, .bps, .xdelta)
    crc32  the CRC32 of every ROM that the patch works on, before patching
    ratio  (GBA DS widescreen patches only) the screen shape it's for: "16:9".
           It must match the marker inside the patch
"""
import glob
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = (".ips", ".ups", ".bps", ".xdelta", ".vcdiff")
MAX_CRCS = 8  # as many as GBA DS reads for one patch
HEADER = """# GBA DS patches (github.com/kyannon/gba-patches): made by tools/index.py, don't edit.
# code<TAB>name<TAB>file<TAB>size<TAB>SHA-256<TAB>the ROMs it works on (CRC32s before patching, comma-separated)[<TAB>a widescreen patch's screen shape]
"""
MARKER = b"GBADS-WIDESCREEN"  # then a version (1) and the shape's two numbers (gba-ds, docs/WIDESCREEN.md)


def marker_ratio(body):
    """The screen shape in a GBA DS widescreen patch, "16:9", or None."""
    at = body.find(MARKER)
    while at >= 0:
        b = body[at + len(MARKER):at + len(MARKER) + 3]
        if len(b) == 3 and b[0] == 1 and b[1] and b[2]:
            return "%d:%d" % (b[1], b[2])
        at = body.find(MARKER, at + 1)
    return None


def rows(path):
    folder = os.path.dirname(path)
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    for p in data if isinstance(data, list) else [data]:
        where = os.path.relpath(path, ROOT)

        def need(ok, what):
            if not ok:
                sys.exit("%s: %s" % (where, what))

        for key in ("code", "name", "file", "crc32"):
            need(p.get(key), 'needs "%s"' % key)
        need(re.fullmatch(r"[A-Za-z0-9]{4}", p["code"]), "code must be 4 letters or digits")
        need(not re.search(r"[\t\r\n]", p["name"]) and len(p["name"].encode()) < 100, "name must be one line, under 100 bytes")
        need(os.path.basename(p["file"]) == p["file"] and not re.search(r'[\t\r\n:\\*?"<>|]', p["file"]),
             "file must be a plain file name that an SD card can hold")
        need(p["file"].lower().endswith(KINDS), "file must be one of " + ", ".join(KINDS))
        full = os.path.join(folder, p["file"])
        need(os.path.exists(full), "%s isn't in this folder" % p["file"])
        crcs = p["crc32"]
        need(isinstance(crcs, list) and len(crcs) <= MAX_CRCS and all(re.fullmatch(r"[0-9A-Fa-f]{8}", c) for c in crcs),
             "crc32 must be a list of 1 to %d checksums of 8 digits" % MAX_CRCS)
        with open(full, "rb") as f:
            body = f.read()
        ratio, marked = p.get("ratio"), marker_ratio(body)
        need(ratio == marked, "%s: %s" % (p["file"],
             'it is a widescreen patch, so it needs "ratio": "%s"' % marked if marked else
             '"ratio" is only for a widescreen patch, and no marker was found in it (a UPS hides the marker: use IPS or BPS)'))
        yield "\t".join([p["code"], p["name"], os.path.relpath(full, ROOT).replace(os.sep, "/"), str(len(body)),
                         hashlib.sha256(body).hexdigest(), ",".join(c.lower() for c in crcs)] + ([ratio] if ratio else []))


def main():
    text = HEADER
    for path in sorted(glob.glob(os.path.join(ROOT, "*", "*", "patch.json"))):
        for row in rows(path):
            text += row + "\n"
    out = os.path.join(ROOT, "index.txt")
    if "--check" in sys.argv[1:]:
        have = open(out, encoding="utf-8", newline="").read() if os.path.exists(out) else ""
        if have != text:
            sys.exit("index.txt is out of date: run python3 tools/index.py")
        print("index.txt is up to date")
        return
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("index.txt: %d patches" % (text.count("\n") - HEADER.count("\n")))


if __name__ == "__main__":
    main()
