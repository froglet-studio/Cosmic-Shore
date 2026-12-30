"""A mine, half a mile down, where the letters come from."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, box, eye, floor, limb, loose, turned

KEY = "goodseamof"
SEED = 1987
NAME = "There Is a Good Seam of E"
DESCRIPTION = "They have to come from somewhere. This is the only pit still working. The vowels are near the top, and you can get those out with a trowel. Below that it is mostly T and N and S, and that is what pays the wages. There is a good seam of E, and there always has been, and nobody knows what they would do without it. It is the deep ones that are hard. They have had one man on the X for a fortnight. They have only ever found the one Z, and they cannot get it to lie down. The core is a full stop. It is the biggest one that anybody has ever brought up. It took nine of them, and a horse. They were very pleased with it. It was only when they had got it out, and stood back, that they found they had nothing left to say."
ORIGIN = {
    "maker": "a pit, a lamp, and a horse",
    "today": "everything anybody ever said was dug up somewhere",
    "needs": "great stone letters standing out of the walls at every angle, some half dug, with ladders, trucks on a rail and small miners with lamps",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
TEAM = {"J": JADE, "R": RUBY, "G": GOLD, "B": W.BLUE}
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
WALL = 1130.0


def at(la, lo):
    return UP * math.sin(la) + (X * math.cos(lo) + Z * math.sin(lo)) * math.cos(la)


def spot(front, x, y, r):
    """A place on the core's face: x to one side and y up, in radians, and the way out from there."""
    side = np.cross(UP, front)
    o = W.unit((front * math.cos(y) + UP * math.sin(y)) * math.cos(x) + side * math.sin(x))
    return o * r, o


def wall(w, team=lambda d: W.BLUE, hole=lambda d: False, rows=40, wide=118):
    w.part = "wall"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not hole(d):
                w.plate(d * (WALL + 12), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.92, 14, math.tau * math.cos(la) * WALL / n * 0.95), team(d))

FACE = W.unit(Z + UP * 0.06)


def rock(w, open_, rows=28, wide=164):
    """The cave itself: big plates, none of them quite straight."""
    w.part = "rock"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if open_(d):
                continue
            j = math.sin(a * 3.1 + b * 1.7)
            t = W.unit(np.cross(UP, d) + UP * 0.10 * j)
            w.plate(d * (WALL + 6 + 16 * j), W.unit(d + t * 0.20 * j + UP * 0.12 * math.cos(b * 2.3 + a)), t, (math.pi * WALL / rows * 0.88, 24, math.tau * math.cos(la) * WALL / n * 0.90), W.BLUE)


GLYPH = {
    "A": ("01110", "10001", "11111", "10001", "10001"), "E": ("11111", "10000", "11110", "10000", "11111"), "S": ("01111", "10000", "01110", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100"), "N": ("10001", "11001", "10101", "10011", "10001"), "O": ("01110", "10001", "10001", "10001", "01110"),
    "R": ("11110", "10001", "11110", "10010", "10001"), "X": ("10001", "01010", "00100", "01010", "10001"), "Z": ("11111", "00010", "00100", "01000", "11111"),
    "H": ("10001", "10001", "11111", "10001", "10001"), "I": ("111", "010", "010", "010", "111"), "Q": ("01110", "10001", "10101", "10010", "01101"),
    "U": ("10001", "10001", "10001", "10001", "01110"), "K": ("10010", "10100", "11000", "10100", "10010"), "M": ("10001", "11011", "10101", "10001", "10001"),
    "G": ("01111", "10000", "10011", "10001", "01111"), "B": ("11110", "10001", "11110", "10001", "11110"), "W": ("10001", "10001", "10101", "11011", "10001")}


def letter(w, ch, c, n, up, px, team, deep=2):
    """You can get those out with a trowel."""
    up = W.unit(up - n * float(up @ n))
    s = np.cross(n, up)                                         # left to right for whoever is looking at it
    g = GLYPH[ch]
    wide = len(g[0])
    side = GOLD if team != GOLD else RUBY
    for y, row in enumerate(g):
        for x, on in enumerate(row):
            if on == "0":
                continue
            q = c + s * (x - (wide - 1) / 2) * px + up * (2 - y) * px
            w.plate(q + n * px * 0.45 * deep, n, up, (px * 0.95, px * 0.40, px * 0.95), team)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):   # the sides of it, which are a different colour
                if 0 <= x + dx < wide and 0 <= y - dy < 5 and g[y - dy][x + dx] == "1":
                    continue
                o = s * dx + up * dy
                w.plate(q + o * px * 0.42 + n * px * 0.10 * deep, o, n, (px * 0.84, px * 0.13, px * 0.40 * deep), W.BLUE if team == GOLD else side if px > 46 else W.BLUE)


def seams(w):
    got, k = [], 0
    text = "ETANOSEHRIEUETSANKEGBMOEWTESNREAXHIE"
    for px, tries, cap in ((74, 300, 11), (54, 700, 27), (36, 1300, 62), (24, 2200, 96)):
        for i, d in enumerate(W.fibonacci(tries)):
            r = px * 3.5 / 1060
            if k >= cap or d @ W.unit(Z + UP * 0.02) > math.cos(0.36 + r) or any(math.acos(float(np.clip(d @ q, -1, 1))) < (r + b) * 0.98 for q, b in got):
                continue
            if any(math.acos(float(np.clip(d @ q, -1, 1))) < r + b for q, b in ((ZED, 0.30), (EKS, 0.26))):
                continue
            got.append((d, r))
            up = UP if abs(d[1]) < 0.85 else -Z
            up = W.unit(up - d * float(up @ d))
            t = 0.42 * math.sin(k * 2.3)
            up = up * math.cos(t) + np.cross(d, up) * math.sin(t)
            n = W.unit(-d + Z * 0.35 * (d[2] > -0.3) + np.cross(d, up) * 0.2 * math.sin(k * 1.7))
            w.part = "letter"
            letter(w, text[k % len(text)], d * (1090 - px * 1.1), n, up, px, (JADE, RUBY, GOLD)[int(2.999 * abs(math.sin(k * 6.1 + 2)))])
            k += 1


ZED = at(0.05, 0.42)
EKS = at(0.02, 2.72)


def hard_ones(w):
    """They cannot get it to lie down."""
    w.part = "zed"
    n = W.unit(-ZED + Z * 0.9)
    letter(w, "Z", ZED * 900, n, W.unit(UP + X * 0.20), 62, RUBY)
    n = W.unit(-EKS + Z * 0.9)
    letter(w, "X", EKS * 900, n, W.unit(UP - X * 0.15), 58, JADE)
    w.part = "ladder"
    for q, m, team in ((ZED * 850 + X * 30, 9, GOLD), (EKS * 850 - X * 20, 8, GOLD)):
        o = W.unit(-q + UP * q[1] + Z * 600)
        s = np.cross(UP, o)
        for e in (-1, 1):
            limb(w, [q + s * 30 * e - UP * 270 + o * 80, q + s * 30 * e + UP * 130 + o * 10], 7, team, 42)
        for i in range(m):
            w.plate(q - UP * (250 - 44 * i) + o * (77 - 7.7 * i), o, s, (11, 11, 58), team)


def miner(w, c, look, k, team, act):
    p, f, u, s = loose(c, UP, look)
    w.part = "miner"
    limb(w, [p(0, -40), p(0, 0), p(4, 34)], 26, team, 25, lambda t: 1.1 - 0.25 * t)
    h = p(8, 62)
    ball(w, h, 24, UP, GOLD if team != GOLD else JADE, 17, 8)
    turned(w, h + UP * 10, UP, [(0, 34), (4, 27), (20, 20), (26, 4)], lambda t, q: RUBY if team != RUBY else JADE, course=14, pane=19, thick=7)
    w.ring(h + f * 26 + UP * 20, f, 8, 12, 10, 6, W.BLUE, fill=0.93)
    for e in (-1, 1):
        limb(w, [p(0, -44, 13 * e), p(6, -86, 15 * e)], 10, team, 24)
        limb(w, [p(4, 24, 24 * e), p(36, 22 + 18 * act, 24 * e), p(56, 34 + 30 * act, 8 * e)], 8, team, 22)
    a = p(56, 34 + 30 * act)
    limb(w, [a - u * 20 - f * 14, a + u * 56 + f * 26], 5, W.BLUE, 28)
    for j in (-2, -1, 0, 1, 2):
        w.plate(a + u * (58 - 5 * j * j) + f * (28 + 17 * j), s, W.unit(f - u * 0.3 * j), (11, 11, 18), GOLD if team != GOLD else RUBY)


def works(w):
    """And that is what pays the wages."""
    w.part = "rail"
    m = 66
    for i in range(m):
        lo = math.tau * i / m
        o = at(0, lo)
        if o[2] > 0.88:
            continue
        for e in (-1, 1):
            w.plate(o * (800 + 34 * e) - UP * 470, UP, np.cross(UP, o), (11, 15, math.tau * 800 / m * 0.96), JADE)
        w.plate(o * 800 - UP * 486, UP, o, (24, 12, 116), W.BLUE)
    for k, lo in enumerate((0.62, 2.30, 3.30, 4.10, 4.90, 5.70)):
        o = at(0, lo)
        t = np.cross(UP, o)
        c = o * 800 - UP * 412
        w.part = "truck"
        team = (RUBY, JADE, GOLD)[k % 3]
        box(w, c, t, UP, o, (150, 76, 104), team, cut=((1, 1),))
        for e in (-1, 1):
            for g in (-1, 1):
                w.ring(c + t * 48 * e + o * 46 * g - UP * 44, o, 14, 16, 10, 7, W.BLUE, fill=0.93)
        w.part = "load"
        letter(w, "ESTAEN"[k], c + UP * 66, W.unit(-o + UP * 0.8 + Z * 0.4), W.unit(UP + t * 0.4), 24, (GOLD, RUBY, JADE)[k % 3])
        letter(w, "OENRTE"[k], c + UP * 58 + t * 60 + o * 20, W.unit(-o + UP * 1.2 - t * 0.5), W.unit(UP - t * 0.8), 19, (JADE, GOLD, RUBY)[k % 3])
    for k, (la, lo, r, act) in enumerate(((-0.36, 0.72, 820, 1), (-0.36, 2.42, 820, 1), (-0.40, 3.02, 860, 0), (-0.40, 4.45, 860, 1), (-0.40, 5.30, 860, 0), (0.12, 0.72, 820, 1), (0.16, 2.98, 800, 0))):
        c = at(la, lo) * r
        miner(w, c, W.unit(np.cross(UP, c) * (1 if k % 2 else -1) + Z * 260), k, (JADE, RUBY, GOLD, RUBY, JADE, GOLD, RUBY)[k], act)


def stop(w):
    """It took nine of them, and a horse."""
    w.part = "rope"
    for a in (-0.5, 0.0, 0.5):
        n = 44
        for i in range(n):
            g = math.tau * i / n
            d = at(a + 0.10 * math.sin(2 * g + a * 5), g)
            w.plate(d * 470, d, W.unit(np.cross(UP, d) + UP * 0.2 * math.cos(2 * g + a * 5)), (24, 22, math.tau * 470 * math.cos(a) / n * 0.95), GOLD)


def build(w):
    stop(w)
    hard_ones(w)
    works(w)
    seams(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if abs(d[1]) < 0.9 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.80, -0.86)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "rope", "zed", "ladder", "miner", "load", "truck", "rail", "letter", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "zed": eye(at(0.0, 1.20) * 900, at(-0.08, 0.50) * 900, UP, 94),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
    "up": eye(Z * 700 - UP * 260, UP * 900 + X * 80, UP, 110),
}
PARTS = {"nucleus": "Bismuth", "membrane": "Goldmine", "cytoplasm": ("Procession", "clumps"), "sky": "Upwelling"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "StarMole", "element": "Mass", "count": 3},
    {"species": "MoleCricket", "element": "Time", "count": 4},
    {"species": "WeaverBird", "element": "Charge", "count": 4},
    {"species": "Rootvole", "element": "Space", "count": 4},
    {"species": "Flittermouse", "element": "Mass", "count": 3},
]
HIVES = []
