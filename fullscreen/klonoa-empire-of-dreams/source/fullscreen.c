/* Klonoa: Empire of Dreams, full screen: draws the 16 lines that the game's wooden strip covers.
 *
 * Runs in VBlank, once the game has copied its maps and sprites to video memory. The game's own maps in RAM are never
 * changed: Klonoa walks on what the original has, and a room's hidden rows can differ from the same rows of another. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
#define V8(a) (*(volatile u8*) (a))
#define V16(a) (*(volatile u16*) (a))
#define V32(a) (*(volatile u32*) (a))

/* The game's memory: the same in all three releases */
#define A_BG0MAP 0x03000900 /* the sky's map, as it's copied to video memory; the strip is its rows 18 and 19 */
#define A_BG2MAP 0x030047A4 /* where the level's whole map is */
#define A_CAMERA 0x03003470 /* the level layer's scroll: x, y */
#define A_ARENA  0x03003650 /* a boss's arena, as it's copied to video memory */
#define A_CLOCK  0x03004C24 /* a count of frames */
#define A_LEVEL  0x03004C2C /* level, world, room */

#define V_BG0 0x0600E000
#define V_BG2 0x0600F000
#define V_TILES 0x06008000

typedef struct { u16 row, col, rows, cols; const u8* cells; } Room; /* cells: the new ones, then the game's own */
typedef struct { u16 w, h; const Room* rooms; const u8* tiles; u8 nrooms, tile, ntiles, sky; } Level;
extern const Level levels[48]; /* data.s: build.py */

/* What GBA DS looks for (its docs/FULLSCREEN.md): the marker, and where the game keeps the strip, for its second screen */
__attribute__((used, section(".marker"), aligned(16))) static const struct {
	char magic[16];
	u32 cnt, strip, set;
	u16 stride;
	u8 version, zero;
} marker = { { 'G', 'B', 'A', 'D', 'S', '-', 'F', 'U', 'L', 'L', 'S', 'C', 'R', 'E', 'E', 'N' }, 0, A_BG0MAP + 18 * 64, 0, 0, 1, 0 };

/* Is this a vision? The strip's window is on and the level's layer is shown, and the strip has hearts on it, or with none
 * left, a key's outline. While a vision's picture shows before it starts, the strip is plain wood there: the game's own
 * screen, left as it is. So is the choice of a save, which uses the same routine */
static int vision(void) {
	const u16* strip = (const u16*) (A_BG0MAP + 18 * 64);
	const u32 heart = strip[2] >> 12;
	return (V16(0x04000000) & 0x2407) == 0x2401 && (heart == 12 || heart == 13 || (heart == 14 && strip[7] >> 12 == 13));
}

/* The sky never scrolls, and its map has the strip where its last two rows would be: its last row upside down, then
 * upright (or the last two, upside down) */
static void sky(int two) {
	const u16* s = (const u16*) (A_BG0MAP + 17 * 64);
	volatile u16* o = (volatile u16*) (V_BG0 + 18 * 64);
	for (int x = 0; x < 32; ++x) o[x] = s[x] ^ 0x800;
	if (two) for (int x = 0; x < 32; ++x) o[32 + x] = s[x - 32] ^ 0x800;
	else for (int x = 0; x < 32; ++x) o[32 + x] = s[x];
}

/* The tiles that the new rows need and the game doesn't have, after its own: put there again when something else has been */
static void tiles(const Level* l) {
	const u32* s = (const u32*) l->tiles;
	volatile u32* o = (volatile u32*) (V_TILES + l->tile * 64);
	for (int n = l->ntiles, k = 4; n && k; --n, s += 16, o += 16) {
		if (o[0] == s[0] && o[7] == s[7] && o[10] == s[10] && o[15] == s[15]) continue;
		for (int i = 0; i < 16; ++i) o[i] = s[i];
		--k;
	}
}

/* A cell of the new rows, unless the game has changed that one: a block, a turned room */
static inline u32 cell(const Level* l, const u8* c, const u8* old, const u8* now, int y) { return y < l->h && *now != *old ? *now : *c; }

/* A vision's level: 32 x 32 cells around the camera, copied to video memory in full each frame, before this */
static void ground(const Level* l, const Room* r) {
	int x = V16(A_CAMERA) >> 3, y = V16(A_CAMERA + 2) >> 3, n = 31, end = y + 21;
	if (y < r->row) y = r->row;
	if (end > r->row + r->rows) end = r->row + r->rows;
	if (x < r->col) n -= r->col - x, x = r->col;
	if (x + n > r->col + r->cols) n = r->col + r->cols - x;
	for (; y < end; ++y) {
		const u8* c = r->cells + (y - r->row) * r->cols + x - r->col;
		const u8* old = c + r->rows * r->cols;
		const u8* now = (const u8*) V32(A_BG2MAP) + y * l->w + x;
		const u32 at = V_BG2 + (y & 31) * 32;
		const int own = y < l->h;
		for (int i = x; i < x + n; ++i, ++c, ++old, ++now) {
			if (own && *c == *old) continue;
			const u32 v = cell(l, c, old, now, y);
			volatile u16* o = (volatile u16*) (at + (i & 30));
			*o = i & 1 ? (*o & 0xFF) | v << 8 : (*o & 0xFF00) | v;
		}
	}
}

/* A boss's arena: the game keeps all of it, 64 x 64 cells, in a map that only the screen uses. One row a frame there */
static void arena(const Level* l, const Room* r) {
	const u32 i = V8(A_CLOCK) & 15, y = r->row + i;
	if (i >= r->rows) return;
	const u8* c = r->cells + i * r->cols;
	const u8* old = c + r->rows * r->cols;
	const u8* now = (const u8*) V32(A_BG2MAP) + y * l->w + r->col;
	u8* o = (u8*) (A_ARENA + y * 64 + r->col);
	for (u32 x = 0; x < r->cols; ++x) o[x] = cell(l, c + x, old + x, now + x, y);
}

__attribute__((used)) void fullscreen(void) {
	const u32 lv = V8(A_LEVEL), world = V8(A_LEVEL + 1), room = V8(A_LEVEL + 2);
	if (lv - 1 > 7 || world - 1 > 5 || !vision()) return;
	const Level* l = &levels[(world - 1) * 8 + lv - 1];
	if (!l->w) return;
	/* The strip's window, made empty: every line is then outside it, as the game sets that (nothing but Klonoa as he loses
	 * a life). Its lines stay in WIN0V: GBA DS knows a vision by them */
	V16(0x04000040) = 0xF0F0;
	sky(l->sky);
	tiles(l);
	if (room - 1 < l->nrooms && l->rooms[room - 1].rows) (lv == 8 ? arena : ground)(l, &l->rooms[room - 1]);
}

/* In place of two instructions, in each of the game's two VBlank handlers: r0 = the byte at r6, compared with 0 */
__asm__(".text\n .thumb\n .syntax unified\n .global hook\n .thumb_func\nhook:\n push {r1-r3, lr}\n mov r1, r12\n push {r1}\n"
        " bl fullscreen\n pop {r1}\n mov r12, r1\n ldrb r0, [r6]\n cmp r0, #0\n pop {r1-r3, pc}\n");
