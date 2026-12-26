"""Forty minutes, on a low heat.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "othersock"
SEED = 2713
NAME = "It Has Got the Other Sock"
DESCRIPTION = "This is the inside of a tumble dryer. The drum goes all the way round the core, with holes in it and four big ribs, and it is turning, so everything is carried up one side to the top and then lets go and falls down the other. There are shirts with their arms out and trousers running, and towels, and a very small jumper that was a big one this morning. There are thirteen socks. The round door is at one end, with two people looking in through the glass. Go round with the washing, up the side and over the top."
ORIGIN = {
    "maker": "whoever looks after the machine on the end, which takes your money",
    "today": "things here go round the core and stay up, and none of them comes out warm",
    "needs": "a drum with holes in it, the right change, and an even number of socks",
}
G0 = 456.0
H = W.frame([0.74, 0.18, -0.65], [0.10, 0.94, 0.33])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
R, HALF = 1005.0, 330.0


def at(a, r, y):
    return (X * math.cos(a) + Z * math.sin(a)) * r + Y * y


def drum(w):
    w.part = "drum"
    n = 64
    for j in range(7):
        y = (j - 3) * 92
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            if (i + 2 * j) % 4 == 0:                             # the holes
                continue
            q, t = at(a, 1, 0), at(a + math.pi / 2, 1, 0)
            w.plate(q * R + Y * y, q, t, (86, 9, math.tau * R / n * 0.94), A if j == 3 else W.BLUE)
    w.part = "rib"
    for k in range(4):
        a0 = math.tau * k / 4 + 0.35
        for i in range(7):
            y = (i - 3) * 90
            for z, lean in ((-1, 0.6), (1, -0.6)):
                q, t = at(a0, 1, 0), at(a0 + math.pi / 2, 1, 0)
                w.plate(q * (R - 56) + t * z * 26 + Y * y, W.unit(t * z - q * 0.45), Y, (98, 10, 85), B)
            w.plate(at(a0, R - 108, y), at(a0, 1, 0), Y, (30, 10, 85), C)


def door(w):
    w.part = "door"
    for r, wide, tint in ((560, 52, C), (612, 40, W.BLUE), (660, 40, C)):
        n = round(math.tau * r / 58)
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            w.plate(at(a, r, -HALF - 62 + (612 - abs(r - 612)) * 0), Y, at(a + math.pi / 2, 1, 0), (wide, 15, math.tau * r / n * 0.94), tint)
    for r in (735, 830, 925):                                    # the wall the door is in
        n = round(math.tau * r / 92)
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            w.plate(at(a, r, -HALF - 50), Y, at(a + math.pi / 2, 1, 0), (88, 10, math.tau * r / n * 0.94), W.BLUE if r != 830 else A)
    w.part = "people"
    K = 2.0
    for z in (-1, 1):                                            # looking in
        u = Z
        c = X * z * 105 - Z * 560 - Y * (HALF + 170)
        person(w, c - u * 40, u, Y, (A, B)[z > 0], (B, C)[z > 0], (0.6, 2.2) if z > 0 else (2.2, 0.6), K)


def cloth(w, c, n, up, cells, size, hue, two, wave):
    """Something flat, bent as it goes: cells is rows of characters, x for the cloth and o for the trim."""
    s = np.cross(up, n)
    H_, W_ = len(cells), len(cells[0])
    for r, row in enumerate(cells):
        for q, ch in enumerate(row):
            if ch == ".":
                continue
            x, y = (q - (W_ - 1) / 2) * size, ((H_ - 1) / 2 - r) * size
            b = wave * math.sin(0.030 * y + 0.018 * x + wave)
            g = wave * 0.030 * math.cos(0.030 * y + 0.018 * x + wave)
            w.plate(c + s * x + up * y + n * b, W.unit(n - up * g - s * g * 0.6), up, (size * 0.95, 7, size * 0.95), two if ch == "o" else hue)


SHIRT = ("..xo.ox..", ".xxxoxxx.", "xxxxoxxxx", "x.xxxxx.x", "o.xxoxx.o", "..xxxxx..", "..xxoxx..", "..xxxxx..")
JUMPER = (".xoox.", "xxxxxx", "xooooo", "x.xx.x", "..oo..")
TROUSERS = ("ooooo..", "xxxxx..", "xxxxxx.", "xx..xxx", "xx...xx", "xx...oo", "oo.....")
TOWEL = ("oooooo", "xxxxxx", "xxxxxx", "xxxxxx", "xxxxxx", "xxxxxx", "xxxxxx", "oooooo")
SOCK = ("oo..", "xx..", "xx..", "xx..", "xxxo", "xxoo")


def washing(w):
    """Up one side against the drum, and off the top, and down."""
    kinds = (SHIRT, TOWEL, TROUSERS, SHIRT, TROUSERS, TOWEL, SHIRT, TROUSERS, SHIRT, TOWEL, TROUSERS, SHIRT)
    w.part = "washing"
    for k, cells in enumerate(kinds):
        t = (k + 0.5) / len(kinds)
        y = (-150, 130, 0)[k % 3]
        if t < 0.42:                                             # carried up, lying on the drum
            a = -1.3 + 2.6 * t / 0.42
            c, n, u = at(a, R - 92, y), -at(a, 1, 0), W.unit(at(a + math.pi / 2, 1, 0) + Y * 0.5 * math.sin(3 * k))
        else:                                                    # falling, all ways up, past the core
            q = (t - 0.42) / 0.58
            a = 1.7 + 2.9 * q
            c = at(a, 880 - 190 * math.sin(math.pi * q), y)
            u = at(a + 1.2 * math.sin(2 * k), 1, 0)
            n = W.unit(-Y + at(a + 1.7 * k, 0.45, 0))
        u = W.unit(u - n * (u @ n))
        cloth(w, c, n, u, cells, 37.0, (C, A, B)[k % 3], (B, C, A)[k % 3], 17)
    a = 5.6                                                      # this morning it was a big one
    cloth(w, at(a, 700, -60), W.unit(Y + X * 0.3), W.unit(np.cross(Y + X * 0.3, X)), JUMPER, 13.0, C, A, 5)
    w.part = "sock"
    for k in range(13):
        a = math.tau * k / 13 + 0.2
        c = at(a, 640 + 170 * (0.5 + 0.5 * math.sin(2.7 * k)), 215 * math.sin(1.9 * k))
        u = at(a + 2.2 * k, 1, 0)
        n = W.unit(-Y + at(1.3 * k, 0.6, 0))
        u = W.unit(u - n * (u @ n))
        pair = k // 2
        cloth(w, c, n, u, SOCK, 25.0, (A, B, C, A, B, C, C)[pair], (W.BLUE, C, A, C, A, W.BLUE, B)[pair], 7)


def fluff(w):
    w.part = "fluff"
    for k in range(70):
        a, r = 2.4 * k, 560 + 380 * ((0.618 * k) % 1.0)
        p = at(a, r, 270 * math.sin(1.31 * k))
        t = at(a + math.pi / 2, 1, 0)
        w.plate(p, W.unit(p), W.unit(t + Y * 0.3 * math.sin(k)), (9, 7, 24), W.BLUE)


def ball(w, rows, size, hue, lift=0.0):
    """The core in courses; hue(lat, q) says what colour a place is."""
    w.part = "core"
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        r = G0 * math.cos(lat)
        n = max(6, size * max(1, round(math.tau * r / 60 / size)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t, up = hue(lat, q)
            w.plate(d * (G0 - 14 + up), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / rows * 0.94, 9, math.tau * r / n * 0.94), t)
            if (3 * i + 5 * j) % 11 == 0 and abs(lat) > 0.3:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    door(w)
    washing(w)
    drum(w)
    fluff(w)
    core(w)
    land.first(w, "people", "sock", "washing", "rib", "door", "drum", "fluff", "core")
    room.open_starts(w)


def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (24 * K, 15 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (30 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -2, 94), u, f, (24 * K, 8 * K, 30 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 19, 0, 64) + v * 18 * K, s, v, (9 * K, 9 * K, 34 * K), hue)


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}


SHOTS = {
    "whole": look(Y * 960 + Z * 330, Y * -80, 100, Z),
    "round": look(at(4.9, 830, 0), at(5.9, 850, 0), 100, -at(4.9, 1, 0)),
    "falling": look(at(2.0, 760, 170), at(3.2, 780, -20), 98, Y),
    "door": look(-Y * 1030 + Z * 260 + X * 200, -Y * 300, 96, Z),
    "people": look(-Y * 150 - Z * 700 + X * 60, -Y * 500 - Z * 470, 96, Z),
    "socks": look(at(0.2, 900, -200), at(1.2, 700, 60), 98, Y),
}
PARTS = {"nucleus": "Peel", "membrane": "Roots", "cytoplasm": ("Dust", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Lupin", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Space", 6), ("Firefly", "Charge", 4), ("Swallow", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
