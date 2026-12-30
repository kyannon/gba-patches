# GBA patches

Patches for Game Boy Advance games, made for [GBA DS](https://github.com/kyannon/gba-ds) but not only for it. The patches don't include the games. You need your own copy.

| Game | Patch | Works on |
|---|---|---|
| Madden NFL 2005 | [2027 Edition v1.0](updates/madden-nfl-2005): the teams, players and logos of the 2026 season | the USA game (CRC32 `0B79A67B`) |
| Taxi 3 | [English translation v1.0](translations/taxi-3) | the French game (CRC32 `2D2B0C11`) |

## How to use a patch

- **In GBA DS 2.0 or later:** GBA DS checks this list by itself. When there is a patch for your copy of a game, **Patches** says "Patch available!" in the game's options and in the pause menu. Open **Patches** and choose the download.
- **In other emulators, or on a flash cartridge:** download the patch file from its folder and apply it to a copy of your ROM. Each patch's page says how.

## How to add a patch

1. Make a folder for it: the kind of patch, then the game, such as `translations/taxi-3` or `updates/madden-nfl-2005`.
2. Put in the patch file (`.ips`, `.ups`, `.bps` or `.xdelta`) and a `README.md` that says what it does and who made it.
3. Add a `patch.json` beside it:

   ```json
   {
     "code": "AXQF",
     "name": "English translation v1.0",
     "file": "Taxi 3 (English) v1.0.ips",
     "crc32": ["2D2B0C11"]
   }
   ```

   - `code` is the 4-letter game code in the ROM.
   - `name` is what GBA DS shows. GBA DS puts "Download" before it.
   - `crc32` lists every ROM that the patch works on, before patching. GBA DS offers the patch only for these.
4. Run `python3 tools/index.py`. It updates `index.txt`, the list that GBA DS reads.
5. Add the patch to the table above, then commit everything.

**When you change a patch, give the file a new name,** such as `v1.1`. GBA DS uses the name to tell that it is new.
