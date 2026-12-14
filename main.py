#!/usr/bin/env python3
"""One Eye Open, Loaf Leaning Left.

A tiny cream robot hoists its first lopsided sourdough on a board,
counter-leaning on tiptoe while the loaf slides toward the edge.
Procedural 1024x1024 PNG, Python standard library only.
"""
import math, os, struct, zlib

W = H = 1024
px = bytearray(W * H * 3)

def blend(x, y, c, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            px[i:i+3] = bytes(c)
        else:
            px[i]   = int(px[i]   * (1-a) + c[0] * a)
            px[i+1] = int(px[i+1] * (1-a) + c[1] * a)
            px[i+2] = int(px[i+2] * (1-a) + c[2] * a)

def ellipse(cx, cy, rx, ry, c, rot=0.0, a=1.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = int(max(rx, ry)) + 2
    for y in range(int(cy)-R, int(cy)+R+1):
        for x in range(int(cx)-R, int(cx)+R+1):
            dx, dy = x-cx, y-cy
            u, v = dx*cr + dy*sr, -dx*sr + dy*cr
            if (u/rx)**2 + (v/ry)**2 <= 1.0:
                blend(x, y, c, a)

def circle(cx, cy, r, c, a=1.0):
    ellipse(cx, cy, r, r, c, 0.0, a)

def poly(pts, c, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys))+1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]; x2, y2 = pts[(i+1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y-y1) * (x2-x1) / (y2-y1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            for x in range(int(nodes[i]), int(nodes[i+1])+1):
                blend(x, y, c, a)

def rrect(x0, y0, x1, y1, r, c, a=1.0):
    poly([(x0+r, y0), (x1-r, y0), (x1, y0+r), (x1, y1-r),
          (x1-r, y1), (x0+r, y1), (x0, y1-r), (x0, y0+r)], c, a)
    for cx, cy in ((x0+r, y0+r), (x1-r, y0+r), (x0+r, y1-r), (x1-r, y1-r)):
        circle(cx, cy, r, c, a)
    poly([(x0+r, y0), (x1-r, y0), (x1-r, y1), (x0+r, y1)], c, a)
    poly([(x0, y0+r), (x1, y0+r), (x1, y1-r), (x0, y1-r)], c, a)

def thick_line(x1, y1, x2, y2, w, c, a=1.0):
    n = max(1, int(math.hypot(x2-x1, y2-y1)))
    for i in range(n+1):
        t = i / n
        circle(x1 + (x2-x1)*t, y1 + (y2-y1)*t, w/2, c, a)

def arc(cx, cy, rx, ry, a0, a1, w, c, alpha=1.0):
    n = 90
    prev = None
    for i in range(n+1):
        t = a0 + (a1-a0) * i / n
        p = (cx + rx*math.cos(t), cy + ry*math.sin(t))
        if prev:
            thick_line(prev[0], prev[1], p[0], p[1], w, c, alpha)
        prev = p

# ---------- palette ----------
CREAM   = (252, 240, 214)
CREAM_D = (226, 205, 168)
TEAL    = (38, 116, 118)
TEAL_D  = (24, 78, 84)
FACE    = (34, 48, 52)
AMBER   = (255, 176, 48)
AMBER_L = (255, 214, 110)
WOOD    = (166, 112, 62)
WOOD_D  = (124, 80, 42)
CRUST   = (196, 116, 44)
CRUST_D = (150, 80, 30)
CRUST_L = (238, 172, 92)
FLOUR   = (255, 250, 238)
PINK    = (246, 150, 130)
DARK    = (40, 30, 26)

# ---------- background: dark brown-teal kitchen, warm glow ----------
for y in range(H):
    t = y / H
    top = (26, 44, 46); bot = (58, 38, 26)
    row = bytes(int(top[i]*(1-t) + bot[i]*t) for i in range(3))
    px[y*W*3:(y+1)*W*3] = row * W
for y in range(H):
    for x in range(W):
        d = math.hypot(x-500, y-420) / 560.0
        if d < 1.0:
            blend(x, y, (255, 190, 110), 0.20 * (1-d)**2)
# faint wall panels + hanging pans (silhouettes, no clutter)
for x in (120, 880):
    thick_line(x, 90, x, 150, 6, (18, 30, 32), 0.8)
    circle(x, 205, 58, (20, 34, 36), 0.75)
    circle(x, 205, 42, (28, 46, 48), 0.75)
poly([(0, 838), (W, 838), (W, H), (0, H)], (44, 30, 22))
thick_line(0, 838, W, 838, 5, (90, 62, 40), 0.9)
ellipse(530, 962, 330, 42, (24, 16, 12), 0, 0.55)   # ground shadow

# ---------- torn flour bag at the feet (single secondary gag) ----------
poly([(196, 842), (232, 806), (262, 838), (292, 800), (322, 840),
      (338, 952), (188, 952)], (198, 164, 116))
poly([(196, 842), (232, 806), (262, 838), (292, 800), (322, 840),
      (326, 884), (200, 884)], (214, 182, 132))
ellipse(262, 838, 62, 24, FLOUR)                     # flour mounded in the tear
ellipse(262, 958, 118, 20, FLOUR, 0, 0.85)           # spilled flour
for fx, fy, fr in ((180, 946, 12), (348, 950, 10), (300, 966, 8), (222, 968, 7)):
    circle(fx, fy, fr, FLOUR, 0.8)

# ---------- legs: one flat foot, one tiptoe (counter-lean) ----------
thick_line(478, 872, 462, 940, 34, TEAL_D)
ellipse(452, 952, 52, 20, CREAM_D)                   # flat foot
thick_line(612, 872, 652, 916, 34, TEAL_D)
ellipse(676, 934, 46, 17, CREAM_D, rot=-0.55)        # tiptoe foot, heel up
circle(650, 912, 15, CREAM)                          # ankle

# ---------- body, leaning right against the loaf ----------
poly([(408, 676), (668, 656), (700, 892), (392, 900)], TEAL)
poly([(408, 676), (500, 668), (478, 896), (392, 900)], TEAL_D, 0.55)
ellipse(548, 668, 132, 30, TEAL)                     # shoulders
# cream apron, flour-dusted
poly([(466, 706), (626, 696), (648, 884), (448, 890)], CREAM)
poly([(466, 706), (626, 696), (632, 752), (460, 760)], CREAM_D, 0.7)
for fx, fy, fr in ((520, 800, 30), (588, 846, 22), (492, 856, 16), (566, 776, 13)):
    ellipse(fx, fy, fr, fr*0.6, FLOUR, 0, 0.75)
circle(548, 728, 13, AMBER)                          # apron button light
circle(548, 728, 6, AMBER_L)

# ---------- arms up, mitten hands gripping the board from below ----------
thick_line(430, 692, 352, 500, 46, TEAL)             # left sleeve
thick_line(352, 500, 332, 372, 38, CREAM)            # left forearm
thick_line(656, 678, 706, 500, 46, TEAL)             # right sleeve
thick_line(706, 500, 716, 330, 38, CREAM)            # right forearm

# ---------- head: face fully visible below the board ----------
ellipse(540, 556, 172, 148, CREAM_D)                 # enamel shell shadow edge
ellipse(532, 548, 172, 148, CREAM)
rrect(404, 446, 664, 650, 74, FACE)                  # dark face plate
rrect(420, 458, 648, 512, 40, (58, 78, 80), 0.55)    # glass sheen
circle(532, 402, 13, AMBER)                          # antenna lamp
thick_line(532, 414, 532, 442, 9, CREAM_D)
ellipse(362, 556, 26, 44, TEAL)                      # ear caps
ellipse(706, 548, 26, 44, TEAL)
# eyes looking up at the loaf: left half-lidded with pride, right wide
ellipse(478, 548, 40, 34, AMBER_L, 0, 0.35)          # glow
ellipse(592, 540, 42, 46, AMBER_L, 0, 0.35)
ellipse(478, 546, 33, 24, AMBER)
ellipse(592, 540, 34, 40, AMBER)
circle(478, 534, 13, DARK)                           # pupils up
circle(592, 522, 15, DARK)
circle(484, 528, 5, FLOUR)
circle(599, 515, 6, FLOUR)
poly([(438, 512), (520, 506), (520, 540), (438, 546)], FACE)  # proud lid, left eye
arc(478, 540, 38, 26, math.pi*1.08, math.pi*1.92, 7, AMBER_L)
arc(452, 492, 34, 18, math.pi*1.15, math.pi*1.8, 8, CREAM)    # raised brow
arc(592, 478, 36, 18, math.pi*1.2, math.pi*1.85, 8, CREAM)
arc(534, 592, 40, 30, math.pi*0.12, math.pi*0.88, 9, AMBER_L) # proud smile
ellipse(446, 606, 30, 17, PINK, 0, 0.55)             # cheeks
ellipse(628, 600, 30, 17, PINK, 0, 0.45)
# big flour handprint on the right cheek
ellipse(642, 612, 21, 25, FLOUR, rot=0.35, a=0.92)
for hx, hy, hr in ((622, 580, 8), (638, 572, 9), (654, 574, 8), (666, 586, 7)):
    ellipse(hx, hy, hr, hr+6, FLOUR, rot=0.3, a=0.92)
for fx, fy, fr in ((452, 470, 10), (610, 462, 8), (500, 648, 9)):
    circle(fx, fy, fr, FLOUR, 0.65)                  # light dusting

# ---------- board, tilted, held high ----------
thick_line(292, 362, 806, 292, 34, WOOD_D)
thick_line(292, 354, 806, 284, 30, WOOD)
thick_line(320, 346, 780, 280, 7, (196, 142, 84), 0.9)
thick_line(330, 358, 772, 294, 4, WOOD_D, 0.65)       # wood grain under the loaf
for gx, gy in ((430, 336), (560, 322), (690, 308)):  # flour smears on the board
    ellipse(gx, gy, 26, 7, FLOUR, rot=-0.12, a=0.55)
# mitten hands over the board edges (no fingers)
ellipse(330, 352, 40, 34, CREAM, rot=-0.2)
ellipse(362, 330, 20, 15, CREAM, rot=-0.5)           # thumb
ellipse(718, 306, 40, 34, CREAM, rot=-0.15)
ellipse(688, 284, 20, 15, CREAM, rot=0.5)

# ---------- the lopsided loaf, leaning left, corner past the edge ----------
ellipse(428, 252, 282, 150, CRUST_D, rot=-0.30)      # crust shadow/base
ellipse(420, 228, 282, 150, CRUST, rot=-0.30)
ellipse(404, 196, 238, 116, CRUST_L, rot=-0.30)      # golden top
ellipse(168, 330, 62, 44, CRUST, rot=-0.5)           # drooping corner past edge
ellipse(158, 348, 44, 30, CRUST_L, rot=-0.5)
# scoring slashes
for sx, sy in ((300, 168), (420, 138), (540, 128)):
    arc(sx, sy, 62, 30, math.pi*0.95, math.pi*1.75, 15, (250, 226, 182))
    arc(sx, sy+8, 62, 30, math.pi*0.95, math.pi*1.75, 6, CRUST_D, 0.6)
# flour dusting on the crust
for fx, fy, fr in ((250, 210, 34), (470, 180, 40), (610, 190, 26), (360, 150, 24)):
    ellipse(fx, fy, fr, fr*0.45, FLOUR, rot=-0.3, a=0.5)
# thin flour trail + falling crumbs from the sliding corner
for i in range(9):
    circle(150 - i*3, 392 + i*34, 7 - i*0.4, FLOUR, 0.85 - i*0.07)
for cx_, cy_, cr_ in ((196, 452, 11), (236, 540, 9), (168, 612, 8),
                      (700, 420, 10), (742, 512, 8), (664, 596, 7)):
    circle(cx_, cy_, cr_, CRUST_L)
    circle(cx_-3, cy_-3, cr_*0.45, FLOUR, 0.8)
# sparkle dust in the warm light
for sx, sy in ((180, 240), (840, 380), (880, 620), (150, 560), (790, 160)):
    thick_line(sx-13, sy, sx+13, sy, 5, AMBER_L, 0.75)
    thick_line(sx, sy-13, sx, sy+13, 5, AMBER_L, 0.75)

# ---------- write PNG ----------
def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))

raw = b"".join(b"\x00" + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))
out_dir = "/output" if os.path.isdir("/output") else "."
with open(os.path.join(out_dir, "entry.png"), "wb") as f:
    f.write(png)
print("entry.png", len(png), "bytes ->", out_dir)
