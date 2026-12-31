# Klonoa: Empire of Dreams: full screen

This patch makes each level fill the whole game screen. It is for Klonoa: Empire of Dreams (Game Boy Advance, 2001), which is called Kaze no Klonoa: Yumemiru Teikoku in Japan. The game was developed and published by Namco.

Without the patch, a strip of wood covers the bottom 16 lines of the screen. It holds your health, keys, stars, gems, and lives. The game never finished most of the levels behind it. This patch takes the strip off the game screen and draws the missing part of every level. GBA DS shows everything from the strip on the second screen.

- **Patches:**
  - `Klonoa - Empire of Dreams (USA) (Full screen) v1.0.ips`
  - `Klonoa - Empire of Dreams (Europe) (Full screen) v1.0.ips`
  - `Kaze no Klonoa - Yumemiru Teikoku (Japan) (Full screen) v1.0.ips`
- **Date:** December 30, 2026

The patches do not include the game. You need your own copy.

## Before you use it

- **It needs GBA DS 2.0 or later.** Older versions still draw part of the strip over the picture.
- **In other emulators, you will not see your health, keys, stars, gems, or lives during play.** The patch takes them off the picture, and other emulators have no second screen to show them on.

## How to use it

### Check your ROM

The patch works only on an original ROM. Don't use it on a ROM that is already patched.

| | USA | Europe | Japan |
|---|---|---|---|
| Name | `Klonoa - Empire of Dreams (USA).gba` | `Klonoa - Empire of Dreams (Europe).gba` | `Kaze no Klonoa - Yumemiru Teikoku (Japan).gba` |
| Size | 4 MB (4,194,304 bytes) | 4 MB (4,194,304 bytes) | 4 MB (4,194,304 bytes) |
| CRC32 | `F74E1036` | `69492530` | `B51D97DE` |
| MD5 | `F4F23F40E29451150B46D4BBDEF63F13` | `31D227735FBC8220DE9F1A93DA10E199` | `DD311F91E8792544AF395C9E3690A478` |
| SHA-1 | `A0A298D9DBA1BA15D04A42FC2EB35893D1A9569B` | `E4A81713B134E0B7409708843DAD2A4948B903EF` | `F46410EC245DBB6FA90285C6D4071C09CC983B05` |
| CRC32 after patching | `06FD3982` | `98FA0C84` | `5C096B5A` |

### In GBA DS

GBA DS offers the patch by itself when your ROM is one of the three above.

1. Start the game and open the pause menu. **Patches** says "Patch available!"
2. Open **Patches** and choose **Download full screen patch v1.0**. GBA DS downloads it and switches it on.
3. To carry on from your saved game, switch **Separate battery save** off on the same page. If you leave it on, the patched game starts with a new save. Your old save stays as it is.
4. Close the page and choose **Restart now**.

GBA DS applies the patch each time the game starts. Your ROM file stays as it is. To play without the patch, switch it off in **Patches**.

### In other emulators, or on a flash cartridge

Apply the patch to a copy of your ROM with a program that reads `.ips` files, such as Lunar IPS or Flips. Then play the patched copy.

## What changes

- All 44 levels, boss fights included, fill the 160 lines of the screen.
- The ground, walls, platforms, and pillars carry on to the bottom. Almost all of it is made from tiles the level already has. Three levels have a few new tiles, made from their own: 1-8, 3-8, and 4-3.
- A few tiles just above the old strip changed too, so that they join the new rows: in 1-4 to 1-7, 2-5, 3-7, 3-8, 4-4, and 6-3, and at the ends of the blue pillars in worlds 5 and 6.
- The sky and the waves in the later boss fights go down to the bottom.

How the game plays is unchanged. The world map, menus, and the picture before each level are too, and those keep their own strip.

## How it was tested

Everything below was done in an emulator (mGBA, the one inside GBA DS). It has not been tried on a real Game Boy Advance.

- **Japan:** a recorded run that finishes every level was played in the original and the patched game side by side, 275,107 frames. Klonoa and the camera were in the same place in every frame. About 1,350 moments of the run were looked at, with the bottom of the screen in view.
- **USA and Europe:** 9,000 frames each of level 1-1 with random buttons, losing lives and reaching the Vision Over screen. Every line above the old strip was the same as in the original. The rest of these two versions has not been played, but their levels hold the same data as Japan's.
- **Above the old strip,** a few frames have a line or two drawn one step earlier or later than in the original.

If something looks wrong, please [open an issue](https://github.com/kyannon/gba-ds/issues) with a screenshot.

## For developers: how it works

- **The game's own maps stay as they are.** A map's tile numbers also say what is solid, so changing the map would change how the game plays. Instead, the patch draws the new rows into video memory each frame, after the game has copied its map there. The code is in [`source/fullscreen.c`](source/fullscreen.c).
- **Each room has its own rows.** Some rooms share a row of the map: one room's hidden row is the next room's ceiling. The patch can draw it differently for each.
- **Things that change in play still show.** If the game has changed a tile, such as a block or a room that turns, the patch draws the game's tile.
- **The strip is still in memory** at `0x03000D80`, where GBA DS reads it. The strip's window (window 0) is made empty, and its lines are left as they were.
- **The sky** never scrolls, and the strip was part of its map. Its last row is repeated upside down, then upright. In 2-8, the last two rows are mirrored.
- **Two effects stopped at line 144** and now go on to line 160: the waves in the boss fights of worlds 5 and 6, and the darkening when you lose a life.
- **Room for the code.** The code and the rows are 63,400 bytes at `0x36C000` in the ROM, which is empty in all three versions. It uses no extra memory.
- **A marker for GBA DS.** 32 bytes in the patch say that the picture is whole and where the strip is in memory. The [GBA DS docs](https://github.com/kyannon/gba-ds/blob/main/docs/FULLSCREEN.md) have the layout.

The source is in [`source/`](source). To build a patch from your own ROM, run `python3 build.py ROM OUT.ips`. You need clang with ARM support, lld, and LLVM's tools.

## Versions

- **1.0 (December 30, 2026):** first version.

## Credits

- **Idea, direction, and review of every level:** kyannon
- **Drawing, code, and checks:** Claude, an AI model made by Anthropic
- **Reference:** the [Klonoa: Empire of Dreams decompilation](https://github.com/macabeus/kl-eod-decomp) by macabeus

This is an unofficial fan patch. Klonoa: Empire of Dreams belongs to its owners, who did not make or approve this patch.
