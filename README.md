# GBA patches

Patches for Game Boy Advance games, made for [GBA DS](https://github.com/kyannon/gba-ds) but not only for it. The patches don't include the games. You need your own copy.

| Game | Patch | Works on |
|---|---|---|
| Gunstar Super Heroes (Gunstar Future Heroes in Europe) | [Full screen v1.1](fullscreen/gunstar-super-heroes): the picture fills the whole screen during play. The health bar is on GBA DS's second screen | the USA, Europe and Japan games (CRC32 `7CD86B02`, `8C541D13`, `6D4307F7`) |
| Klonoa 2: Dream Champ Tournament (Kaze no Klonoa G2 in Japan) | [Full screen v1.0](fullscreen/klonoa-2): each vision fills the whole screen. Your hearts, sun stone, stars, gems, and lives are on GBA DS's second screen | the USA, USA Virtual Console, and Japan games (CRC32 `8BD23A7F`, `766C7F9A`, `8D98DC2C`) |
| Klonoa: Empire of Dreams (Kaze no Klonoa: Yumemiru Teikoku in Japan) | [Full screen v1.0](fullscreen/klonoa-empire-of-dreams): each level fills the whole screen. Your health, lives, keys, stars, and gems are on GBA DS's second screen | the USA, Europe and Japan games (CRC32 `F74E1036`, `69492530`, `B51D97DE`) |
| Madden NFL 2005 | [2027 Edition v1.0](updates/madden-nfl-2005): the teams, players and logos of the 2026 season | the USA game (CRC32 `0B79A67B`) |
| Taxi 3 | [English translation v1.0](translations/taxi-3) | the French game (CRC32 `2D2B0C11`) |
| Yoshi Topsy-Turvy (Yoshi's Universal Gravitation in Europe) | [Full screen v1.0](fullscreen/yoshi-topsy-turvy): each level fills the whole screen. The pink bar is on GBA DS's second screen | the USA, Europe and Japan games (CRC32 `E64C265C`, `05F4D0AA`, `31594B7A`) |
| GBA DS Widescreen Test | [Widescreen 16:9, 16:10 and 4:3](widescreen/gba-ds-widescreen-test): for trying widescreen patches | GBA DS's own test ROM (CRC32 `84079440`) |

## How to use a patch

- **In GBA DS 2.0 or later:** GBA DS checks this list by itself. When there is a patch for your copy of a game, **Patches** says "Patch available!" in the game's options and in the pause menu. Open **Patches** and choose the download.
- **Widescreen patches work only in GBA DS.** They show more of the game, at the shape of your screen. GBA DS offers one, with "Patch available!", only when it matches the shape of one of your screens.
- **Full screen patches are made for GBA DS too.** They take the health bar or score off the game's picture, and GBA DS shows it on the second screen. Other emulators don't show it, or still show it over the picture: each patch's page says which.
- **In other emulators, or on a flash cartridge:** download the patch file from its folder and apply it to a copy of your ROM. Each patch's page says how.

## How to add a patch

1. Make a folder for it: the kind of patch, then the game, such as `translations/taxi-3`, `updates/madden-nfl-2005`, `fullscreen/gunstar-super-heroes` or `widescreen/gba-ds-widescreen-test`.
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
   - `ratio` is for GBA DS widescreen patches only: the screen shape, such as `"16:9"`. Use an `.ips` or `.bps` file for these. [How to make one](https://github.com/kyannon/gba-ds/blob/main/docs/WIDESCREEN.md).

   A folder with more than one patch has a list of them in its `patch.json`: `[{...}, {...}]`.
4. Run `python3 tools/index.py`. It updates `index.txt`, the list that GBA DS reads.
5. Add the patch to the table above, then commit everything.

**When you change a patch, give the file a new name,** such as `v1.1`. GBA DS uses the name to tell that it is new.
