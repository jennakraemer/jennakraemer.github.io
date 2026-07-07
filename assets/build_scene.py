#!/usr/bin/env python3
"""Render a cozy pixel-art desk scene at low resolution.
Output is saved at 1x logical pixels; the browser scales it up with
image-rendering: pixelated so every pixel stays crisp.
"""
import random
from PIL import Image

W, H = 200, 200
random.seed(7)

img = Image.new("RGB", (W, H), (0, 0, 0))
px = img.load()

# transparent overlay layer for the swaying hanging plant
plant = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ppx = plant.load()

# ---- palette -------------------------------------------------------------
WALL        = (79, 97, 122)
WALL_DK     = (66, 80, 102)
WALL_BASE   = (52, 64, 84)

FRAME_LT    = (138, 155, 176)
FRAME       = (107, 125, 149)
FRAME_DK    = (62, 77, 99)

BLIND       = (150, 160, 174)
BLIND_LT    = (178, 188, 200)
BLIND_DK    = (110, 120, 136)

SKY_TOP     = (244, 201, 168)   # peach
SKY_TOP2    = (240, 184, 150)
SKY_MID     = (232, 169, 176)   # pink
SKY_MID2    = (221, 150, 168)
SKY_LOW     = (180, 140, 176)   # lavender
SKY_LOW2    = (157, 123, 162)
CLOUD_LT    = (246, 211, 196)
CLOUD_PK    = (201, 160, 184)

CITY_FAR    = (74, 66, 100)
CITY        = (52, 47, 80)
CITY_DK     = (38, 34, 62)
LIGHT       = (240, 200, 96)

GREEN_LT    = (110, 158, 80)
GREEN       = (74, 122, 58)
GREEN_DK    = (47, 84, 40)
GREEN_DKR   = (33, 60, 32)

POT_LT      = (188, 104, 64)
POT         = (160, 82, 46)
POT_DK      = (120, 58, 32)

DESK_LT     = (206, 200, 196)
DESK        = (180, 173, 170)
DESK_DK     = (150, 143, 142)
DESK_EDGE   = (120, 113, 114)

MON_BODY    = (34, 34, 50)
MON_LT      = (52, 52, 72)
MON_DK      = (22, 22, 36)
SCREEN_BG   = (10, 28, 46)
SCREEN_GL   = (16, 44, 64)
SCREEN_TXT  = (60, 214, 150)

BOOK_R      = (168, 70, 70)
BOOK_B      = (66, 104, 160)
BOOK_G      = (201, 162, 58)
BOOK_R_DK   = (120, 46, 46)
BOOK_B_DK   = (44, 74, 120)
BOOK_G_DK   = (150, 116, 36)

BOARD       = (58, 63, 74)
BOARD_FR    = (40, 44, 54)
PAPER       = (210, 210, 206)
PAPER_DK    = (150, 150, 148)
CUP         = (40, 46, 70)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1 + 1)):
        for x in range(max(0, x0), min(W, x1 + 1)):
            px[x, y] = c


def dot(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        px[x, y] = c


def pdot(x, y, c):
    """draw onto the transparent plant overlay (c is RGB; alpha forced opaque)"""
    if 0 <= x < W and 0 <= y < H:
        ppx[x, y] = (c[0], c[1], c[2], 255)


def prect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1 + 1)):
        for x in range(max(0, x0), min(W, x1 + 1)):
            ppx[x, y] = (c[0], c[1], c[2], 255)


# ---- wall ----------------------------------------------------------------
rect(0, 0, W - 1, H - 1, WALL)
# subtle vertical shading on right edge
rect(W - 14, 0, W - 1, H - 1, WALL_DK)
# baseboard / lower wall darker
rect(0, 150, W - 1, H - 1, WALL_BASE)


# ---- window --------------------------------------------------------------
WX0, WY0, WX1, WY1 = 50, 14, 152, 128         # outer frame
FT = 5                                         # frame thickness
GX0, GY0 = WX0 + FT, WY0 + FT                  # glass area
GX1, GY1 = WX1 - FT, WY1 - FT

# outer frame
rect(WX0, WY0, WX1, WY1, FRAME)
rect(WX0, WY0, WX1, WY0 + 1, FRAME_LT)        # top highlight
rect(WX0, WY0, WX0 + 1, WY1, FRAME_LT)        # left highlight
rect(WX1 - 1, WY0, WX1, WY1, FRAME_DK)        # right shadow
rect(WX0, WY1 - 1, WX1, WY1, FRAME_DK)        # bottom shadow

# glass background (fallback)
rect(GX0, GY0, GX1, GY1, SKY_MID)

# ---- sunset sky with dithering ------------------------------------------
# bands top->bottom: peach, pink, lavender, with checker transitions
bands = [
    (GY0,        GY0 + 22, SKY_TOP, SKY_TOP2),
    (GY0 + 22,   GY0 + 48, SKY_MID, SKY_MID2),
    (GY0 + 48,   GY1 - 22, SKY_LOW, SKY_LOW2),
]
for (by0, by1, ca, cb) in bands:
    for y in range(by0, by1):
        for x in range(GX0, GX1 + 1):
            px[x, y] = ca if ((x + y) % 2 == 0) else cb

# dither blend on band seams
def dither_seam(yc, top_c, bot_c, spread=3):
    for y in range(yc - spread, yc + spread):
        if y < GY0 or y > GY1:
            continue
        # probability of bottom color grows as we go down
        t = (y - (yc - spread)) / (2 * spread)
        for x in range(GX0, GX1 + 1):
            px[x, y] = bot_c if random.random() < t else top_c

dither_seam(GY0 + 22, SKY_TOP2, SKY_MID)
dither_seam(GY0 + 48, SKY_MID2, SKY_LOW)

# ---- clouds (soft pixel blobs) ------------------------------------------
def cloud(cx, cy, w, c):
    for i in range(w):
        x = cx - w // 2 + i
        # rounded top profile
        h = int(2.2 * (1 - abs(i - w / 2) / (w / 2)) ** 0.6) + 1
        for yy in range(h):
            dot(x, cy - yy, c)
            dot(x, cy, c)
        # scattered fluff
        if random.random() < 0.3:
            dot(x, cy - h, c)

cloud(78, GY0 + 14, 40, CLOUD_LT)
cloud(120, GY0 + 30, 34, CLOUD_PK)
cloud(95, GY0 + 40, 46, CLOUD_PK)
cloud(70, GY0 + 52, 30, CLOUD_LT)
cloud(125, GY0 + 58, 30, CLOUD_PK)

# ---- city silhouette -----------------------------------------------------
CITY_TOP = GY1 - 24
# back layer (lighter, further)
buildings_far = [(GX0, 8, 18), (GX0+20, 14, 10), (GX0+34, 6, 22),
                 (GX0+58, 12, 14), (GX0+74, 18, 12), (GX0+88, 9, 16)]
for (bx, bh, bw) in buildings_far:
    rect(bx, CITY_TOP - bh, bx + bw, GY1, CITY_FAR)

# front layer (darker, nearer)
rect(GX0, CITY_TOP + 4, GX1, GY1, CITY)
buildings = [(GX0+2, 16, 12), (GX0+16, 24, 9), (GX0+27, 12, 14),
             (GX0+44, 30, 10), (GX0+56, 18, 12), (GX0+70, 26, 11),
             (GX0+83, 14, 13)]
for (bx, bh, bw) in buildings:
    rect(bx, CITY_TOP + 4 - bh, min(bx + bw, GX1), GY1, CITY)
    # rim of dusk light on top edge
    rect(bx, CITY_TOP + 4 - bh, min(bx + bw, GX1), CITY_TOP + 4 - bh, CITY_DK)
    # windows
    for wy in range(CITY_TOP + 6 - bh, GY1 - 1, 4):
        for wx in range(bx + 2, min(bx + bw, GX1) - 1, 4):
            if random.random() < 0.45:
                dot(wx, wy, LIGHT)

# ---- window mullions (cross bars) ---------------------------------------
MULX = (GX0 + GX1) // 2
MULY1 = GY0 + (GY1 - GY0) // 3
MULY2 = GY0 + 2 * (GY1 - GY0) // 3
rect(MULX - 1, GY0, MULX + 1, GY1, FRAME)
rect(MULX - 1, GY0, MULX - 1, GY1, FRAME_LT)
rect(MULX + 1, GY0, MULX + 1, GY1, FRAME_DK)
for my in (MULY1, MULY2):
    rect(GX0, my - 1, GX1, my + 1, FRAME)
    rect(GX0, my - 1, GX1, my - 1, FRAME_LT)
    rect(GX0, my + 1, GX1, my + 1, FRAME_DK)

# ---- rolled blind at top -------------------------------------------------
rect(WX0 - 2, 6, WX1 + 2, 18, BLIND)
rect(WX0 - 2, 6, WX1 + 2, 7, BLIND_LT)
rect(WX0 - 2, 16, WX1 + 2, 18, BLIND_DK)
# a little pulled-down sheet at an angle (left high -> right low)
for x in range(GX0, GX1 + 1):
    edge = 19 + int((x - GX0) / (GX1 - GX0) * 6)
    rect(x, 18, x, edge, BLIND_DK)
    dot(x, edge, BLIND)

# ---- windowsill ----------------------------------------------------------
rect(WX0 - 4, WY1, WX1 + 4, WY1 + 3, FRAME_LT)
rect(WX0 - 4, WY1 + 3, WX1 + 4, WY1 + 4, FRAME_DK)


# ============================================================ PLANTS =======
def leaf_cluster(cx, cy, r, shades, density=0.7, layer=False):
    setp = pdot if layer else dot
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r and random.random() < density:
                c = random.choice(shades)
                setp(cx + dx, cy + dy, c)


# ---- hanging pothos (top right) -- drawn on the swaying overlay ----------
HX = 174
# cords from ceiling
for i, off in enumerate((-10, 0, 10)):
    for y in range(6, 40):
        t = y / 40
        pdot(HX + int(off * (1 - t)), y, FRAME_DK)
# knot
prect(HX - 2, 38, HX + 2, 41, POT_DK)
# pot (dark planter)
prect(HX - 12, 42, HX + 12, 56, (54, 44, 40))
prect(HX - 12, 42, HX + 12, 43, (74, 62, 56))
prect(HX - 10, 56, HX + 10, 58, (40, 32, 30))
# foliage mound on top
leaf_cluster(HX, 44, 11, [GREEN, GREEN_LT, GREEN_DK], 0.85, layer=True)
leaf_cluster(HX - 7, 46, 6, [GREEN_LT, GREEN], 0.8, layer=True)
leaf_cluster(HX + 7, 46, 6, [GREEN_DK, GREEN], 0.8, layer=True)
# trailing vines
vines = [HX - 9, HX - 3, HX + 4, HX + 10]
for vx in vines:
    length = random.randint(26, 46)
    x = vx
    for y in range(58, 58 + length):
        if random.random() < 0.3:
            x += random.choice((-1, 0, 0, 1))
        c = random.choice([GREEN, GREEN_DK, GREEN_LT])
        pdot(x, y, c)
        if random.random() < 0.45:
            pdot(x + random.choice((-1, 1)), y, GREEN_DK)
        # occasional leaf
        if random.random() < 0.15:
            leaf_cluster(x + random.choice((-2, 2)), y, 2, [GREEN_LT, GREEN], 0.9, layer=True)

# ---- bulletin board (left wall) -----------------------------------------
BX0, BY0, BX1, BY1 = 2, 44, 32, 116
rect(BX0 - 2, BY0 - 2, BX1 + 2, BY1 + 2, BOARD_FR)
rect(BX0, BY0, BX1, BY1, BOARD)
# pinned papers
def paper(x, y, w, h, tilt=0):
    for j in range(h):
        for i in range(w):
            xx = x + i + int((j) * tilt)
            dot(xx, y + j, PAPER if (i+j) % 7 else PAPER_DK)
    # text lines
    for ln in range(2, h - 1, 3):
        for i in range(2, w - 2):
            if random.random() < 0.7:
                dot(x + i + int(ln * tilt), y + ln, PAPER_DK)
    dot(x + w // 2, y - 1, BOOK_R)  # pin

paper(6, 50, 18, 16, 0.05)
paper(8, 74, 18, 18, -0.04)
# little photo (greenish)
rect(8, 96, 24, 112, (70, 96, 86))
rect(10, 98, 22, 110, (96, 128, 110))
dot(15, 94, BOOK_B)


# ============================================================ DESK =========
DESK_TOP = 156
rect(0, DESK_TOP, W - 1, DESK_TOP + 2, DESK_LT)
rect(0, DESK_TOP + 2, W - 1, H - 1, DESK)
# warm sunset light pooling on desk surface near window (clean soft band)
for x in range(46, 150):
    dot(x, DESK_TOP + 2, (214, 192, 182))
for x in range(54, 142, 2):
    dot(x, DESK_TOP + 3, (200, 184, 178))
# desk front panel lines + drawers
rect(0, DESK_TOP, W - 1, DESK_TOP, DESK_EDGE)
rect(0, H - 1, W - 1, H - 1, DESK_DK)
rect(150, DESK_TOP + 4, 152, H - 1, DESK_DK)   # drawer seam
rect(8, DESK_TOP + 8, 10, H - 1, DESK_DK)

# ---- monstera (potted, desk left of monitor) ----------------------------
MPX = 36
# pot
rect(MPX - 11, DESK_TOP - 12, MPX + 11, DESK_TOP, POT)
rect(MPX - 11, DESK_TOP - 12, MPX + 11, DESK_TOP - 11, POT_LT)
rect(MPX - 13, DESK_TOP - 14, MPX + 13, DESK_TOP - 11, POT_LT)
rect(MPX - 13, DESK_TOP - 11, MPX + 13, DESK_TOP - 10, POT_DK)
rect(MPX - 9, DESK_TOP - 1, MPX + 9, DESK_TOP, POT_DK)
# big monstera leaves (split-leaf): draw fan of pointed leaves
def monstera_leaf(cx, cy, r, ang_shades):
    leaf_cluster(cx, cy, r, ang_shades, 0.92)
    # carve splits (notches) by stamping wall-color slots
    for k in range(-1, 2):
        sx = cx + k * (r - 1)
        for yy in range(cy - r + 2, cy + 1):
            if random.random() < 0.5:
                dot(sx, yy, WALL)
monstera_leaf(MPX - 8, DESK_TOP - 26, 8, [GREEN_DK, GREEN])
monstera_leaf(MPX + 8, DESK_TOP - 28, 8, [GREEN, GREEN_DK])
monstera_leaf(MPX, DESK_TOP - 38, 10, [GREEN, GREEN_LT, GREEN_DK])
monstera_leaf(MPX - 6, DESK_TOP - 44, 7, [GREEN_LT, GREEN])
monstera_leaf(MPX + 7, DESK_TOP - 42, 7, [GREEN, GREEN_DK])
# stems
for sx, sy in [(MPX-8, -26), (MPX+8, -28), (MPX, -38)]:
    for y in range(DESK_TOP + sy, DESK_TOP - 12):
        dot(MPX + (sx - MPX)//2, y, GREEN_DK)

# ---- philodendron (small pot on windowsill, center) ---------------------
PHX = 100
sill = WY1 + 1
rect(PHX - 7, sill, PHX + 7, sill + 9, POT_LT)
rect(PHX - 7, sill, PHX + 7, sill + 1, (210, 130, 88))
rect(PHX - 7, sill + 9, PHX + 7, sill + 10, POT_DK)
# heart-leaf trailing philodendron
leaf_cluster(PHX, sill - 8, 7, [GREEN, GREEN_LT, GREEN_DK], 0.9)
leaf_cluster(PHX - 6, sill - 5, 4, [GREEN_LT, GREEN], 0.85)
leaf_cluster(PHX + 6, sill - 6, 5, [GREEN_DK, GREEN], 0.85)
leaf_cluster(PHX - 1, sill - 14, 5, [GREEN_LT, GREEN], 0.85)

# ---- pen cup (desk far left) --------------------------------------------
rect(12, DESK_TOP - 12, 22, DESK_TOP, CUP)
rect(12, DESK_TOP - 12, 22, DESK_TOP - 11, (60, 68, 96))
for i, c in enumerate([(210,90,90),(90,150,210),(220,200,90),(180,180,180)]):
    pxn = 14 + i * 2
    rect(pxn, DESK_TOP - 22 + (i % 2) * 2, pxn, DESK_TOP - 12, (90, 90, 90))
    dot(pxn, DESK_TOP - 22 + (i % 2) * 2 - 1, c)

# ---- stack of books (desk right of monitor) -----------------------------
def book(x0, y0, x1, y1, c, cdk):
    rect(x0, y0, x1, y1, c)
    rect(x0, y0, x1, y0, (min(c[0]+30,255), min(c[1]+30,255), min(c[2]+30,255)))
    rect(x0, y1, x1, y1, cdk)
    rect(x0, y0, x0 + 1, y1, cdk)         # spine shadow
    # pages edge
    rect(x1 - 1, y0 + 1, x1, y1 - 1, (224, 220, 210))

BKX = 150
book(BKX, DESK_TOP - 9, BKX + 36, DESK_TOP - 1, BOOK_R, BOOK_R_DK)
book(BKX + 2, DESK_TOP - 17, BKX + 34, DESK_TOP - 9, BOOK_B, BOOK_B_DK)
book(BKX + 4, DESK_TOP - 24, BKX + 30, DESK_TOP - 17, BOOK_G, BOOK_G_DK)
# tiny plant or trinket atop books? leave clean

# ============================================================ MONITOR ======
MX0, MX1 = 74, 134
MTY0, MTY1 = 110, 150            # monitor body
SX0, SY0, SX1, SY1 = MX0 + 4, MTY0 + 4, MX1 - 4, MTY1 - 4

# stand
rect(99, MTY1, 109, DESK_TOP - 6, MON_DK)
rect(92, DESK_TOP - 7, 116, DESK_TOP - 4, MON_BODY)
rect(92, DESK_TOP - 7, 116, DESK_TOP - 7, MON_LT)
# body
rect(MX0, MTY0, MX1, MTY1, MON_BODY)
rect(MX0, MTY0, MX1, MTY0, MON_LT)
rect(MX0, MTY1, MX1, MTY1, MON_DK)
rect(MX0, MTY0, MX0, MTY1, MON_LT)
rect(MX1, MTY0, MX1, MTY1, MON_DK)
# screen
rect(SX0, SY0, SX1, SY1, SCREEN_BG)
# soft inner glow
rect(SX0, SY0, SX1, SY0, SCREEN_GL)
rect(SX0, SY0, SX0, SY1, SCREEN_GL)
# scanlines
for y in range(SY0, SY1 + 1, 2):
    for x in range(SX0, SX1 + 1):
        r, g, b = px[x, y]
        px[x, y] = (max(0, r - 4), max(0, g - 6), max(0, b - 6))
# power LED
dot(MX1 - 2, MTY1 - 2, SCREEN_TXT)

# ---- 3x5 pixel font ------------------------------------------------------
FONT = {
    'A': ["010", "101", "111", "101", "101"],
    'E': ["111", "100", "111", "100", "111"],
    'J': ["001", "001", "001", "101", "010"],
    'K': ["101", "110", "100", "110", "101"],
    'M': ["101", "111", "111", "101", "101"],
    'N': ["101", "111", "111", "101", "101"],
    'R': ["110", "101", "110", "101", "101"],
    ' ': ["000", "000", "000", "000", "000"],
}
# distinguish N from M slightly
FONT['N'] = ["101", "111", "101", "101", "101"]


def text(s, x, y, c):
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[' '])
        for j, row in enumerate(glyph):
            for i, bit in enumerate(row):
                if bit == '1':
                    dot(cx + i, y + j, c)
        cx += 4
    return cx


def text_centered(s, cy, c):
    width = len(s) * 4 - 1
    x = (SX0 + SX1) // 2 - width // 2
    return text(s, x, cy, c)

# name on screen, two lines
text_centered("JENNA", SY0 + 9, SCREEN_TXT)
text_centered("KRAEMER", SY0 + 19, SCREEN_TXT)
# blinking cursor baked? keep static line under
rect((SX0+SX1)//2 - 8, SY0 + 27, (SX0+SX1)//2 + 7, SY0 + 27, (40, 120, 90))

# keyboard on desk
rect(82, DESK_TOP - 4, 126, DESK_TOP - 1, MON_LT)
rect(82, DESK_TOP - 4, 126, DESK_TOP - 4, (70, 70, 92))
for kx in range(84, 125, 3):
    dot(kx, DESK_TOP - 3, MON_DK)
# mouse
rect(130, DESK_TOP - 3, 136, DESK_TOP - 1, MON_LT)

# subtle screen glow spill onto desk (tidy line, not noise)
for x in range(SX0 + 2, SX1 - 1, 3):
    dot(x, DESK_TOP + 1, (28, 74, 64))

base = "/Users/jennakraemer/Personal/Coding/website/claude_website/assets/"
img.save(base + "home-scene.png")
plant.save(base + "home-plant.png")
print("saved home-scene.png + home-plant.png", img.size)
