# Yoshi Topsy-Turvy: full screen

This patch lets each level fill the whole screen. It is for Yoshi Topsy-Turvy (Game Boy Advance, 2004), which is called Yoshi's Universal Gravitation in Europe and Yoshi no Banyuuinryoku in Japan. The game was developed by Artoon and published by Nintendo.

Without the patch, a pink bar with apples covers the bottom 24 lines of the screen during play. In most levels the game has nothing to show behind it. This patch draws the missing part of each level. GBA DS then takes the bar off the game screen and shows it only on the second screen.

- **Patches:**
  - `Yoshi Topsy-Turvy (USA) (Full screen) v1.0.ips`
  - `Yoshis Universal Gravitation (Europe) (Full screen) v1.0.ips`
  - `Yoshi no Banyuuinryoku (Japan) (Full screen) v1.0.ips`
- **Date:** December 30, 2026

The patches do not include the game. You need your own copy.

## Before you use it

- **It needs GBA DS 2.0 or later.** Older versions keep the bar on the game screen.
- **It is made for GBA DS.** In other emulators the bar still covers the new part of the levels. On pages with a big wheel, a pirate ship or a large snowball, the bar and its egg count are missing there.
- **It has not been tried on the New Nintendo 3DS version of GBA DS.**
- **Load your save, not an old save state.** A state saved without the patch shows leftover tiles along the bottom until the next page.

## How to use it

### Check your ROM

The patch works only on an original ROM. Don't use it on a ROM that is already patched.

| | USA | Europe | Japan |
|---|---|---|---|
| Name | `Yoshi Topsy-Turvy (USA).gba` | `Yoshi's Universal Gravitation (Europe) (En,Fr,De,Es,It).gba` | `Yoshi no Banyuuinryoku (Japan).gba` |
| Patch | USA | Europe | Japan |
| Size | 8 MB (8,388,608 bytes) | 8 MB (8,388,608 bytes) | 8 MB (8,388,608 bytes) |
| CRC32 | `E64C265C` | `05F4D0AA` | `31594B7A` |
| MD5 | `E66D2E98947A5BD1068228E4084B06DA` | `F9DE621B65084BCDAFF6E6B0CDC7C413` | `91E86D6ADB495236293E75D5F0FA82B8` |
| SHA-1 | `947498CB1DB918D305500257E8223DEEADDF561D` | `045BE1369964F141009F3701839EC0A8DCCB25C1` | `A3F2035CA2BDC2BC59E9E46EFBB6187705EBE3D1` |
| CRC32 after patching | `596B9AE2` | `5D43467C` | `58DE3D07` |

### In GBA DS

GBA DS offers the patch by itself when your ROM is one of the three above.

1. Start the game and open the pause menu. **Patches** says "Patch available!"
2. Open **Patches** and choose **Download full screen patch v1.0**. GBA DS downloads it and switches it on.
3. To carry on from your saved game, switch **Separate battery save** off on the same page. If you leave it on, the patched game starts with a new save. Your old save stays as it is.
4. Close the page and choose **Restart now**.

GBA DS applies the patch each time the game starts. Your ROM file stays as it is. To play without the patch, switch it off in **Patches**.

## What changes

- Every level has three more rows of tiles below its last one: the ground, walls and scenery carry on down.
- The moving wall of spikes in chapter 6 reaches the bottom of the screen. It used to stop 16 lines short.
- The lava sky in chapter 6 carries on to the bottom. It used to end in a plain band.
- Snowballs, big wheels and pirate ships are no longer cut off where the bar was.
- One tile in 6-8 that was already in the game is different, so that a half triangle in the scenery is gone.

In GBA DS, the pink bar and its egg count are on the second screen, and "Press L and R to tilt!" is at the top of it.

The menus, story and controls are unchanged, and so is where Yoshi can stand and what can hurt him. The new rows are only a picture.

## How it was tested

It was tried in GBA DS on an Anbernic RG DS Plus. Everything below was done in an emulator (mGBA, the one inside GBA DS). It has not been tried on a real Game Boy Advance.

- **All three versions:** every map in the patched ROM was unpacked again and compared with the drawings.
- **USA:** all 204 pages of the game were started, and the bottom of each one was looked at. The layers matched the drawings.
- **Europe and Japan:** the same 204 pages were started by a program. It checked 197 of them in each version. On the other 7 the game had already moved on, so they were not checked in play.
- The game has not been played from start to finish with the patch.

If something looks wrong, please [open an issue](https://github.com/kyannon/gba-ds/issues) with a screenshot.

## For developers: how it works

- **Levels.** Each stage has a record with pointers to its tiles, maps and palettes. The patch unpacks 185 maps, adds four rows to each (three show, and the game always loads one more), packs them again and points the records to them. They go in the empty end of the ROM. The European ROM has less room, so some go where the old maps were.
- **The collision map is not touched.** Neither is the level's size, so the camera stops where it did.
- **The wall of spikes** is one sprite, 64 by 48, shown three times. The patch gives the sprite its own top 16 lines again below its last one. On the upper two copies, those lines fall exactly on the next copy.
- **The lava sky** repeats its rows upside down toward the bottom, but the last two rows were left plain. The patch carries the mirrored rows on.
- **Turning layers.** At line 135 the game switches the screen to mode 0 to show the bar, and that cuts off snowballs and wheels. The patch keeps the mode as it was.
- **A marker for GBA DS.** 32 bytes in the patch say that the picture is whole. See [GBA DS's notes](https://github.com/kyannon/gba-ds/blob/main/docs/FULLSCREEN.md).

The source is in [`source/`](source). To build a patch from your own ROM, run `python3 build.py ROM OUT.ips`. It needs only Python. The new rows are in `rows.json`.

## Versions

- **1.0 (December 30, 2026):** first version.

## Credits

- **Idea, direction and review of every level:** kyannon
- **Drawing, code and checks:** Claude, an AI model made by Anthropic

This is an unofficial fan patch. Yoshi Topsy-Turvy belongs to its owners, who did not make or approve this patch.
