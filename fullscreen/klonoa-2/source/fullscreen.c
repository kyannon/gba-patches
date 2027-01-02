/* Klonoa 2: Dream Champ Tournament, full screen: draws the 16 lines that the game's wooden strip covers.
 *
 * Runs in VBlank, once the game has copied its maps to video memory. The game's own maps in RAM are never changed: Klonoa
 * walks on what the original has. OFF: how much lower the game's memory is than Japan's (build.py). */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
#define V8(a) (*(volatile u8*) (a))
#define V16(a) (*(volatile u16*) (a))
#define V32(a) (*(volatile u32*) (a))

#define A_STRIP  (0x03001380 - OFF) /* the strip's map, two rows of 32, as it's copied to video memory */
#define A_GROUND (0x03004394 - OFF) /* where the level's whole map is */
#define A_CAMERA (0x03004060 - OFF) /* the level layer's scroll: x, y */
#define A_LEVEL  (0x03004CBC - OFF) /* vision, world, room */
#define A_DRIFT  (0x03004028 - OFF) /* the sky's scroll, in sixteenths */
#define A_WAVES0 (0x030052AC - OFF) /* where the two tables of waves are: the sky's scroll for each line, and BG1's */
#define A_WAVES1 (0x03000EF4 - OFF)

#define MAP(n) (0x06000000 + (V16(0x04000008 + (n) * 2) >> 8 & 31) * 0x800) /* a layer's map in video memory */

typedef struct { u16 row, col, n, zero; const u16* cells; } Run; /* cells: the n new ones, then the game's own */
typedef struct { const Run* runs; u32 n; } Room;
typedef struct { const Room* rooms; u16 w, nrooms; } Level;
extern const Level levels[57]; /* build.py: (world - 1) * 11 + vision, the last fight the last */

/* What GBA DS looks for (its docs/FULLSCREEN.md): the marker, and where the game keeps the strip, for its second screen */
__attribute__((used, section(".marker"), aligned(16))) static const struct {
	char magic[16];
	u32 cnt, strip, set;
	u16 stride;
	u8 version, zero;
} marker = { { 'G', 'B', 'A', 'D', 'S', '-', 'F', 'U', 'L', 'L', 'S', 'C', 'R', 'E', 'E', 'N' }, 0, A_STRIP, 0, 0, 1, 0 };

/* The strip's two carved ends, one the other's mirror */
static int wood(const u16* s) { return s[0] >> 12 == 13 && s[29] == (s[0] ^ 0x400) && s[32] >> 12 == 13 && s[61] == (s[32] ^ 0x400); }

/* A vision's strip: the sun stone's two wings on it, and no name's board where the hearts are. The world map's strip, and the
 * one under the sign before a boss, are the game's own screens, left as they are */
static int vision(const u16* s) { return s[12] == (s[7] ^ 0x400) && s[44] == (s[39] ^ 0x400) && s[7] >> 12 != 12 && s[2] >> 12 != 12; }

/* A sky's last two rows: the one above them upside down, then upright */
static void sky(u32 map) {
	volatile u32* o = (volatile u32*) (map + 17 * 64);
	for (int n = 4; n; --n, o += 4) {
		const u32 a = o[0], b = o[1], c = o[2], d = o[3], flip = 0x08000800;
		o[16] = a ^ flip, o[17] = b ^ flip, o[18] = c ^ flip, o[19] = d ^ flip;
		o[32] = a, o[33] = b, o[34] = c, o[35] = d;
	}
}

/* The new cells in view, but where the game has changed its own: a block, a switch */
static void ground(const Level* l, const Room* r) {
	const u16* map = (const u16*) V32(A_GROUND);
	volatile u16* o = (volatile u16*) MAP(2);
	const int X = V16(A_CAMERA) >> 3, Y = V16(A_CAMERA + 2) >> 3;
	const Run* u = r->runs;
	for (u32 k = r->n; k; --k, ++u) {
		if ((u32) (u->row - Y) > 20) continue;
		int a = u->col, b = a + u->n;
		if (a < X) a = X;
		if (b > X + 31) b = X + 31;
		for (; a < b; ++a) {
			const u16* c = u->cells + a - u->col;
			if (c[u->n] != 0xFFFF && map[u->row * l->w + a] != c[u->n]) continue;
			o[(u->row & 31) * 32 + (a & 31)] = *c;
		}
	}
}

__attribute__((used)) void fullscreen(void) {
	const u16* s = (const u16*) A_STRIP;
	if ((V16(0x04000000) & 0x2507) != 0x2500 || !wood(s)) return;
	if (!vision(s)) {
		V16(0x04000040) = 0x00F0; /* the strip's window as the game has it */
		return;
	}
	/* The strip's window, made empty: every line is then outside it, as the game sets that. Its lines stay in WIN0V: GBA DS
	 * knows a vision by them */
	V16(0x04000040) = 0xF0F0;
	sky(MAP(0)); /* (nothing there in a flying vision: nothing below it either) */
	const u32 lv = V8(A_LEVEL), world = V8(A_LEVEL + 1), room = V8(A_LEVEL + 2);
	if (lv - 1 > 9 || world - 1 > 5) return;
	if (lv == 4) {
		if (world == 2) sky(MAP(3));
		return;
	}
	const Level* l = &levels[world == 6 ? 56 : (world - 1) * 11 + lv];
	if (room - 1 < l->nrooms) ground(l, &l->rooms[room - 1]);
}

/* In place of two instructions at the end of the VBlank handlers of a vision, a flying one and a hint: *r1 = 1 */
__asm__(".text\n .thumb\n .syntax unified\n .global hook\n .thumb_func\nhook:\n push {r1, lr}\n bl fullscreen\n pop {r1}\n movs r0, #1\n"
        " strh r0, [r1]\n pop {pc}\n");

/* A hint's window, black and then its board, opens from the middle of the picture to all of it but the strip's lines: here to
 * all of it. The bottom line for the game's (the top is in the high byte) */
__attribute__((used)) u32 box(u32 bottom, u32 top) {
	if (bottom > 80 && bottom <= 144 && (top >> 8) + bottom == 144 && (V16(0x04000000) & 0x4000)) {
		const u16* s = (const u16*) A_STRIP;
		if (wood(s) && vision(s)) bottom += (bottom - 80) >> 2;
	}
	return bottom | top;
}
/* In place of two instructions where the main loop sets the display up: r0 |= r1, and to the register at r3 */
__asm__(".text\n .thumb\n .syntax unified\n .global boxhook\n .thumb_func\nboxhook:\n push {r3, lr}\n bl box\n pop {r3}\n strh r0, [r3]\n pop {pc}\n");

/* Two of the game's line interrupts, which put the sky's scroll back to 0 at line 144, for the strip. Here only while the
 * strip is on the screen: the sky's drift in the second world, and the waves of the fourth's and fifth's */
static inline int strip(u32 y) { return y >= 143 && y < 160 && V16(MAP(0) + 18 * 64) == V16(A_STRIP); }
__attribute__((used)) void drift(void) {
	const u32 y = V8(0x04000006);
	if (y == 143 ? strip(y) : y == 159) V16(0x04000010) = 0;
	else if (!y) V16(0x04000010) = (u16) (V16(A_DRIFT) << 3) >> 7;
}
__attribute__((used)) void waves(void) {
	const u32 y = V8(0x04000006);
	V16(0x04000010) = strip(y) ? 0 : V16(V32(A_WAVES0) + y * 2);
	V16(0x04000014) = V16(V32(A_WAVES1) + y * 2);
}
