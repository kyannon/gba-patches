# Gunstar Super Heroes: full screen

This patch lets the game's picture fill the whole screen during play. It is for Gunstar Super Heroes (Game Boy Advance, 2005), which is called Gunstar Future Heroes in Europe. The game was developed by Treasure and published by Sega.

Without the patch, the top 15 lines of the screen belong to the health bar, score and weapon icons. The game never finished the picture behind them. GBA DS moves the health bar to the second screen, so it has to cover those lines with a black strip. This patch draws the missing part of the picture, and GBA DS then leaves the strip out.

- **Patches:**
  - `Gunstar Super Heroes (USA) (Full screen) v1.1.ips`
  - `Gunstar Future Heroes (Europe) (Full screen) v1.1.ips`
  - `Gunstar Super Heroes (Japan) (Full screen) v1.1.ips`
- **Date:** December 30, 2026

The patches do not include the game. You need your own copy.

## Before you use it

- **It needs GBA DS 2.0 or later.** The health bar, score and weapon icons are then on the second screen, as they are without the patch. Older versions still draw the black strip, and leave the weapon icons out.
- **GBA DS on the New Nintendo 3DS does not support it yet.**
- **In other emulators, you will not see the health bar, score or weapons during play.** The patch takes them off the picture, and other emulators have no second screen to show them on. They come back when you pause.

## How to use it

### Check your ROM

The patch works only on an original ROM. Don't use it on a ROM that is already patched.

| | USA | Europe | Japan |
|---|---|---|---|
| Name | `Gunstar Super Heroes (USA).gba` | `Gunstar Future Heroes (Europe) (En,Ja,Fr,De,Es,It).gba` | `Gunstar Super Heroes (Japan).gba` |
| Patch | USA | Europe | Japan |
| Size | 8 MB (8,388,608 bytes) | 8 MB (8,388,608 bytes) | 8 MB (8,388,608 bytes) |
| CRC32 | `7CD86B02` | `8C541D13` | `6D4307F7` |
| MD5 | `A5B75829DEBC9262B08076A94C8473EB` | `5A3DB0C384D089BDA397E395DF4270F8` | `ED09ECF8C9D1AE485CF3C12CF2184756` |
| SHA-1 | `5F3CE44716754BF0423AEDDE7CB1693CEA328A0D` | `F30AB501B09026AE045FAF8573220D4F9C113376` | `6894ED29AF5A1603C72E3B55047A5C9F5D5DDB6B` |
| CRC32 after patching | `C7E294E9` | `40756768` | `7EEBDAFB` |

### In GBA DS

GBA DS offers the patch by itself when your ROM is one of the three above.

1. Start the game and open the pause menu. **Patches** says "Patch available!"
2. Open **Patches** and choose **Download full screen patch v1.1**. GBA DS downloads it and switches it on.
3. To carry on from your saved game, switch **Separate battery save** off on the same page. If you leave it on, the patched game starts with a new save. Your old save stays as it is.
4. Close the page and choose **Restart now**.

GBA DS applies the patch each time the game starts. Your ROM file stays as it is. To play without the patch, switch it off in **Patches**.

You can also put the patch in the same folder as your ROM and give it the same name as the ROM. For example, `Gunstar Super Heroes (USA).ips` goes with `Gunstar Super Heroes (USA).gba`. It is then always on.

### In other emulators, or on a flash cartridge

Apply the patch to a copy of your ROM with a program that reads `.ips` files, such as Lunar IPS or Flips. Then play the patched copy.

## What changes

- The scene fills all 160 lines of the screen in every stage, boss fight and board room.
- Backgrounds that tilt, spin, ripple or flash do so right up to the top edge.
- Characters, bosses, bullets and explosions show right up to the top edge. The original game removes them once they are behind the health bar.
- Where a room's picture stops short of the top, its last row carries on upward. This happens in the stage 1 factory, its secret rooms and the hall, the stage 3 train tunnel, and five rooms of the stage 4 board: the watch tower, steam room, turret room, hot spring and junk town. In the stage 1 hall, the poles and wires that hold the lift go on up too.
- The large carrier in the Moon 2 helicopter stage was drawn with a flat top, which the health bar hid. Its hull now goes on past the top edge.
- In the Moon 1 jungle, the clouds drift at their own speed at every height.

Menus, story scenes and the pause screen are unchanged. So are the controls and the difficulty.

## Known issues

- **Last boss, and one moment in a stage 4 board room:** see-through effects are one frame later than in the original.
- **Moon 2 carrier:** as it blows up, its hull briefly shows in front of an explosion in one place and behind it in another.
- **Hot spring (stage 4 board):** when the camera is at its highest, the slanted pipes have a small step near the top.
- **Last stage:** the blue frame around the picture, which the game draws itself, now also shows along the top edge.

## How it was tested

Everything below was done in an emulator (mGBA, the one inside GBA DS). It has not been tried on a real Game Boy Advance.

- **USA:** a recorded run of the whole game, played as Blue on Hard, reaches the ending. It takes 1.3 seconds longer than in the original game, over 26 minutes.
- **USA, the top lines:** two programs searched every frame of that run. One finds things that show for only one to three frames. The other finds background pieces that show in the top lines and nowhere else. The places they found were looked at, and the wrong ones fixed.
- **USA, below the top lines:** 553 moments were compared with the original. The picture is the same, except for the see-through effects in "Known issues", two lines in scenes that turn, and a few effects that are a frame earlier or later.
- **USA, what the run skips:** the story scenes between stages, the ending, the game over screen, a start as Red and the other board rooms were watched.
- **USA, secret rooms:** a recorded session on an Anbernic RG DS Plus went through the ones in stage 1. Secret rooms in other stages, if the recorded run skips them, have not been looked at.
- **Europe and Japan:** every stage was started and played for about a minute with random buttons. In each version, 84 moments were compared with the original, with the same result as for the USA. Neither version has been played from start to finish.

If something looks wrong, please [open an issue](https://github.com/kyannon/gba-ds/issues) with a screenshot.

## For developers: how it works

The game changes the display settings partway down the screen. Lines 0 to 13 use settings for the health bar, and an interrupt at line 14 switches to the scene's.

- **Scene settings from line 0.** The patch adds an interrupt at line 200, while nothing is being drawn. It sets up the scene for the top lines. The game's own switch at line 14 still runs, so the rest of the picture stays as it was.
- **Sprites.** The game leaves out sprites that end above line 14. The patch makes it compare with the top of the screen instead. It then hides the health bar's own sprites, which are always at the same three places.
- **Large turning sprites low on the screen.** The hardware shows the part past line 255 at the top of the screen. The patch keeps these sprites off until line 32.
- **Effects that change on each line.** The game's tables for these start at line 16. The patch works out the lines above by continuing the first lines of each table upward.
- **Strips that move at their own speed.** The game leaves out strips that end above line 16. The patch keeps them and changes from one to the next at the right line.
- **Scrolling maps.** In some layers the game loads new tiles only from the row below the health bar. The patch loads two more rows above.
- **Room for the code.** The code is 6,736 bytes at `0x7C0000` in the ROM, which is empty in all three versions. It uses memory from `0x0203F800` to `0x0203FFF0`, which the game never uses.
- **The health bar's data stays in memory.** GBA DS can still draw it on the second screen. Its layer setting is at `0x030062BC` (Japan: `0x03005F3C`), and its sprites are in the list at `0x020277D0`.
- **A marker for GBA DS.** 32 bytes in the patch say that the picture is whole and where the health bar is in memory. GBA DS looks for them. The layout is at the top of [`source/fullscreen.c`](source/fullscreen.c).

The source is in [`source/`](source). To build a patch from your own ROM, run `python3 build.py ROM OUT.ips`. You need clang with ARM support, lld and LLVM's tools.

## Versions

- **1.1 (December 30, 2026):** fixes two places in stage 1. The secret rooms had a white strip above the ceiling, and the sky above a corridor in the hall had a black square in it.
- **1.0 (December 30, 2026):** first version.

## Credits

- **Idea and direction:** kyannon
- **Code and checks:** Claude, an AI model made by Anthropic
- **Recorded run used for testing:** TASVideos submission 2442

This is an unofficial fan patch. Gunstar Super Heroes belongs to its owners, who did not make or approve this patch.
