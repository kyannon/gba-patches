# Klonoa 2: Dream Champ Tournament: full screen

This patch makes each vision fill the whole game screen. It is for Klonoa 2: Dream Champ Tournament (Game Boy Advance, 2002), which is called Kaze no Klonoa G2: Dream Champ Tournament in Japan. The game was developed and published by Namco.

Without the patch, a strip of wood covers the bottom 16 lines of the screen. It holds your hearts, sun stone, stars, gems, and lives. The game never finished most of the visions behind it. This patch takes the strip off the game screen and draws the missing part of every vision. GBA DS shows everything from the strip on the second screen.

- **Patches:**
  - `Klonoa 2 - Dream Champ Tournament (USA) (Full screen) v1.0.ips`
  - `Klonoa 2 - Dream Champ Tournament (USA) (Virtual Console) (Full screen) v1.0.ips`
  - `Kaze no Klonoa G2 - Dream Champ Tournament (Japan) (Full screen) v1.0.ips`
- **Date:** January 2, 2027

The patches do not include the game. You need your own copy.

## Before you use it

- **It needs GBA DS 2.0.1 or later.** Older versions still draw part of the strip over the picture.
- **In other emulators, you will not see your hearts, sun stone, stars, gems, or lives during play.** The patch takes them off the picture, and other emulators have no second screen to show them on.

## How to use it

### Check your ROM

The patch works only on an original ROM. Don't use it on a ROM that is already patched. There is no patch for Japan's Virtual Console version yet.

| | USA | USA, Virtual Console (Wii U) | Japan |
|---|---|---|---|
| Name | `Klonoa 2 - Dream Champ Tournament (USA).gba` | `Klonoa 2 - Dream Champ Tournament (USA) (Virtual Console).gba` | `Kaze no Klonoa G2 - Dream Champ Tournament (Japan).gba` |
| Size | 4 MB (4,194,304 bytes) | 4 MB (4,194,304 bytes) | 4 MB (4,194,304 bytes) |
| CRC32 | `8BD23A7F` | `766C7F9A` | `8D98DC2C` |
| MD5 | `CB1603C3CC3ED8A37F87B3971B0270D5` | `638F157064B6F57CC30D212068857B82` | `37F5B0E5B014994F923AC1E9E3300643` |
| SHA-1 | `35C05676E65FD4C92220861662CD3709342F36E2` | `455C6F19A703B2BD54A9A3A9588964239965E6DB` | `87A89B4144E1D6B0CB88AB9B63E2892F2882AB03` |
| CRC32 after patching | `6A557A93` | `E4A291CF` | `45E0A4CD` |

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

- Every vision fills the 160 lines of the screen: the EX visions, the flying ones, the rivals, and the last fight included.
- The ground, walls, ladders, pillars, and machines carry on to the bottom. They are made only from tiles that the vision already has.
- In 1-8, a tree trunk that ended just above the strip now goes on.
- The sky, the water's waves, and the road in the flying visions go down to the bottom.
- Nagapoko's hints open over the whole screen.

How the game plays is unchanged. The world map, its hints, the menus, and the results are too. The world map keeps its own strip.

## How it was tested

Everything below was done in an emulator (mGBA, the one inside GBA DS). It has not been tried on a real Game Boy Advance.

- **Japan:** a recorded run from the start to the credits was played in the original and the patched game side by side, 212,131 frames. Klonoa and the camera were in the same place in every frame, except at two doors, where the next room opened a frame apart. The test carried on from the original's state after each.
- **The visions that the run skips** were each started and looked at, in the USA version: 1-4, 1-7, EX-1, 2-4, 2-7, EX-2, 3-5, 3-8, EX-3, 4-5, 4-7, EX-4, 5-4, and 5-7. They were not played through.
- **USA and Wii U:** 9,000 frames with random buttons in Vision 1-1 and against Gantz (USA), and in Vision EX-5 (Wii U). Klonoa was in the same place in every frame.
- **Above the old strip,** some frames have a line of the waves drawn one step earlier or later than in the original, or the clouds of the second world one pixel off for one frame.

If something looks wrong, please [open an issue](https://github.com/kyannon/gba-ds/issues) with a screenshot.

## For developers: how it works

- **The game's own maps stay as they are.** The patch draws the new cells into video memory each frame, after the game has copied its map there. The code is in [`source/fullscreen.c`](source/fullscreen.c).
- **Each room has its own cells,** in [`source/rows.json`](source/rows.json): 5,820 of them. If the game has changed a cell, such as a block, the patch leaves the game's.
- **The strip is still in memory** at `0x03001370` (`0x03001380` in Japan's version), where GBA DS reads it. The strip's window (window 0) is made empty, and its lines are left as they were.
- **The sky** has the strip where its last two rows would be. The row above them is repeated, upside down and then upright.
- **Effects that stopped at line 144** now go on to line 160: the clouds' drift, the water's waves, the darkening when you lose a life, and the window that a hint opens in.
- **Flying visions:** the game has all 20 rows of the road but copied only 18. Now it copies all.
- **Room for the code.** The code and the cells are 38,644 bytes at `0x3F0000` in the ROM, which is empty in all three versions. It uses no extra memory.
- **A marker for GBA DS.** 32 bytes in the patch say that the picture is whole and where the strip is in memory. The [GBA DS docs](https://github.com/kyannon/gba-ds/blob/main/docs/FULLSCREEN.md) have the layout.

To build a patch from your own ROM, run `python3 build.py ROM OUT.ips` in [`source/`](source). You need clang with ARM support, lld, and LLVM's tools.

## Versions

- **1.0 (January 2, 2027):** first version.

## Credits

- **Idea, direction, and review of every vision:** kyannon
- **Drawing, code, and checks:** Claude, an AI model made by Anthropic

This is an unofficial fan patch. Klonoa 2: Dream Champ Tournament belongs to its owners, who did not make or approve this patch.
