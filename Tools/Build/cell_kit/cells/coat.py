"""A trypanosome in the blood, half way through changing its coat.

It is one cell, and it swims by a frill down its side. The body it lives in learns to know its coat and sends antibodies to fit it; by the time they come in
numbers, a few of its kind are wearing another. It has about two thousand to choose from. Here the old coat is still on the tail, with its takers all over
it, and the new one has reached the middle.
"""
import math

import numpy as np

import bodies as B
import detail
import land
import room
import setting
import world as W

KEY = "coat"
SEED = 1151
NAME = "Wrong Coat"
DESCRIPTION = "Something is swimming in the blood, curled round the core, with a frill down its side to swim by. Hundreds have come for it, and they know it by its coat. So it is changing, into the colour of the crowd. Ride the waves of the frill, slip in where the old coat ends and the new one begins, and come out at the end they no longer recognise."
ORIGIN = {
    "maker": "a swimmer of one cell with two thousand coats, and a body that learns every one of them a week late",
    "today": "a creature keeps the team it was born with until its crystal is taken",
    "needs": "a creature that changes what it looks like when it has been seen too often",
}
BODY, CELL, TAKER = W.TEAMS
AX = W.unit([0.30, 0.80, 0.52])
X, Y = W.tangent_pair(AX)
LENS = W.unit(AX * 0.95 + X * 0.28 - Y * 0.16)
SPAN, HALF = 5.9, 0.50                                                       # how far round it goes, and where the coats meet


def mid(s):
    a = -0.6 + SPAN * s
    r = 640 + 30 * math.sin(3 * a) + 700 * max(0, s - 0.84) + 900 * max(0, 0.14 - s)
    b = 0.24 * math.sin(1.5 * a + 0.6)
    return ((X * math.cos(a) + Y * math.sin(a)) * math.cos(b) + AX * math.sin(b)) * r


IT = B.Body(mid, [(0, 18), (0.10, 78), (0.28, 138), (0.52, 160), (0.74, 128), (0.90, 58), (1, 14)], [(0, 18), (0.10, 74), (0.28, 132), (0.52, 152), (0.74, 122), (0.90, 54), (1, 14)], back=AX)


def door(s, f):
    """Two long openings in the skin, one on either side, where one coat gives way to the other."""
    d = lambda a, b: abs((a - b + math.pi) % math.tau - math.pi)
    return (abs(s - 0.47) < 0.060 and d(f, 2.3) < 0.62) or (abs(s - 0.70) < 0.045 and d(f, -2.2) < 0.70) or (abs(s - 0.22) < 0.040 and d(f, -1.9) < 0.66)


def frill(w, body=IT, tall=215, waves=8.5, dom=BODY, edge=TAKER, big=1.0, n=116):
    """The fin it swims by: a sheet that stands along the back and swings from side to side, more the further forward, and the whip that drives it on its edge."""
    P = []
    for i in range(n + 1):
        s = 0.09 + 0.87 * i / n
        q = 1.15 * math.sin(math.tau * waves * s) * min(1, 6 * (s - 0.07))
        h = tall * min(1, 5 * (s - 0.07)) * min(1, 0.35 + 7 * (0.97 - s))
        root, o = body.at(s, 0.0, 8 * big), body.out(s, 0.0)
        z = body.frame(s)[1]
        side = np.cross(z, o)
        row = [root + (o * math.cos(q * t) + side * math.sin(q * t)) * h * t for t in np.linspace(0, 1, 4)]
        P.append(row)
    w.part = "frill"
    for i in range(n):
        for j in range(3):
            a, b, c, d = P[i][j], P[i][j + 1], P[i + 1][j], P[i + 1][j + 1]
            m = (a + b + c + d) / 4
            u, v = (b + d - a - c) / 2, (c + d - a - b) / 2
            nn = np.cross(u, v)
            if np.linalg.norm(nn) < 1e-3:
                continue
            w.plate(m, W.unit(nn), W.unit(v), (np.linalg.norm(u) * 0.90, 7, np.linalg.norm(v) * 0.88), W.BLUE if j == 1 else dom)
    w.part = "whip"
    L = [p[-1] + W.unit(p[-1] - p[0]) * 12 * big for p in P]
    f, z = L[-1], W.unit(L[-1] - L[-4])
    s = W.unit(np.cross(z, f))
    L += [f + z * 26 * k * big + s * 44 * big * math.sin(0.55 * k) + W.unit(f) * 5 * k * big for k in range(1, 15)]
    L = [p if np.linalg.norm(p) < 1140 else W.unit(p) * 1140 for p in L]
    w.rod(np.array(L), 34 * big, 28 * big, 34, edge, fill=0.93, taper=lambda t: 1.15 - 0.6 * t)


def antibody(w, c, up, side, size, dom=TAKER):
    """A Y: a stem of two and two arms of two, open toward `up`."""
    side = W.unit(side - up * (side @ up))
    n = np.cross(up, side)
    w.plate(c - up * size * 0.36, n, up, (size * 0.32, size * 0.25, size * 0.62), dom)
    for m in (-1, 1):
        g = W.unit(up * 0.72 + side * m)
        w.plate(c + g * size * 0.40 + up * size * 0.05, n, g, (size * 0.29, size * 0.24, size * 0.56), dom)
        w.plate(c + g * size * 0.80 + up * size * 0.05, n, g, (size * 0.40, size * 0.20, size * 0.19), W.BLUE)


def animal(w):
    w.part = "skin"
    rows, rng = 64, np.random.default_rng(SEED)
    for i in range(rows):
        s = (i + 0.5) / rows
        c, z, o, side = IT.frame(s)
        r = max(np.linalg.norm(IT.at(s, a, 0) - c) for a in (0, math.pi / 2))
        m = max(int(math.tau * r / 46), 6)
        for k in range(m):
            f = math.tau * (k + 0.5 * (i % 2)) / m
            if door(s, (f + math.pi) % math.tau - math.pi):
                continue
            g = np.cross(IT.out(s, f), z)
            w.plate(IT.at(s, f, 0), IT.out(s, f), z, (math.tau * r / m * 0.88, 9, IT.length() / rows * 0.88), BODY)
            if abs((f + math.pi) % math.tau - math.pi) < 0.40:
                continue                                                     # the frill stands here
            line = HALF + 0.05 * math.sin(3 * f)
            old = s < line
            if old and (i + k) % 2:                                          # the old coat: round-headed pegs, nearly every one with a taker on it
                w.part = "old coat"
                w.plate(IT.at(s, f, 17), z, IT.out(s, f), (10, 10, 18), W.BLUE)
                w.plate(IT.at(s, f, 31), IT.out(s, f), z, (24, 9, 24), W.BLUE)
                if rng.random() < 0.86 and s > 0.05:
                    w.part = "taker"
                    antibody(w, IT.at(s, f, 76), -IT.out(s, f), z * math.cos(k) + g * math.sin(k), 44)
            elif not old and s < 0.94:                                       # the new: blades, all leaning back, and nobody on them
                w.part = "new coat"
                lean = W.unit(IT.out(s, f) * 0.80 - z * 0.75)
                w.plate(IT.at(s, f, 26), W.unit(np.cross(g, lean)), lean, (21, 7, 50), CELL)
            w.part = "skin"
    frill(w)
    # what is inside: the heart of the cell, and the linked rings that are its other set of plans
    w.part = "seed"
    c, z, o, side = IT.frame(0.58)
    for k in range(5):
        a = math.pi * k / 5
        w.ring(c, W.unit(o * math.cos(a) + side * math.sin(a)), 46, 13, 8, 15, CELL)
    w.part = "links"
    for k in range(9):
        c, z, o, side = IT.frame(0.13 + 0.0115 * k)
        w.ring(c + (o if k % 2 else side) * 9, W.unit(z * 0.5 + (o if k % 2 else side)), 24, 9, 9, 9, CELL)


def disc(w, c, n, R, bend=0.0):
    """A red cell: a thick rim and a dimple each side."""
    x, y = W.tangent_pair(n)
    w.part = "red cell"
    for r, h, wide, tilt in ((1.0, 0.0, 0.30, 0.0), (0.86, 0.17, 0.27, 0.9), (0.86, -0.17, 0.27, -0.9), (0.58, 0.12, 0.27, 2.0), (0.58, -0.12, 0.27, -2.0), (0.30, 0.06, 0.26, 1.7), (0.30, -0.06, 0.26, -1.7)):
        m = max(int(math.tau * r * R / (0.36 * R)), 6)
        for k in range(m):
            a = math.tau * k / m
            o = x * math.cos(a) + y * math.sin(a)
            p = c + o * r * R + n * (h * R + bend * R * math.cos(2 * a) * r * r)
            face = W.unit(o * math.cos(tilt) + n * math.sin(tilt)) if abs(tilt) < 1.6 else W.unit(n * (1 if h > 0 else -1) - o * 0.25)
            w.plate(p, face, np.cross(n, o), (wide * R, 5, math.tau * r * R / m * 0.92), CELL)


def crowd(w):
    e = setting.Empty(w, LENS, 430)
    for k, p in enumerate(e.places(46, 100, 215)):
        R = min(112, 0.80 * float(e.clear(p)[0]))
        disc(w, p, W.unit(np.cross(AX, p) / 900 + 0.8 * AX * math.sin(2.4 * k) + W.unit(p) * math.cos(1.3 * k)), R, 0.10 * (k % 3))
    e.see()
    w.part = "seeker"                                                        # those who came with the wrong key, going by the new coat
    for k, p in enumerate(e.places(170, 56, 112)):
        go = W.unit(np.cross(AX, p) * (1 if k % 2 else -1) / 900 + 0.7 * W.unit(p) * math.sin(k) + 0.5 * AX * math.cos(1.7 * k))
        antibody(w, p, go, np.cross(go, W.unit(p + 9)), 68)


def build(w):
    animal(w)
    crowd(w)
    for i, d in enumerate(W.fibonacci(26)):
        w.sow(d * (470 if i % 2 else 820), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "whip", "frill", "skin", "new coat")
    room.open_starts(w)


def eye(p, q, fov=92, up=AX):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


def by(s, f, off, s2, off2=0.0, fov=92):
    return eye(IT.at(s, f, off), IT.at(s2, f, off2), fov, IT.out(s, f))


SHOTS = {
    "whole": eye(LENS * 1165, np.zeros(3), 100, Y),
    "coats": by(0.62, 1.7, 230, 0.44, 20),
    "frill": by(0.80, 0.55, 190, 0.55, 80),
    "inside": eye(IT.frame(0.72)[0], IT.frame(0.55)[0], 106),
}
PARTS = {"nucleus": "Leaveitwithme", "membrane": "Hehasnotsaid", "cytoplasm": ("Infection", "streams"), "sky": "Onetoplease"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "Halimeda", "element": "Time", "count": 3, "cap": 5, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Horsefly", "Charge"), ("Chameleon", "Mass"), ("Cuttlefish", "Space"), ("Phage", "Time"))]
HIVES = []
