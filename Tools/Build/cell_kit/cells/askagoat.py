"""The cave of an oracle who has stayed in bed, and the goat who is standing in."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, box, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "askagoat"
SEED = 1223
NAME = "The Oracle Is Unwell"
DESCRIPTION = "The cave of the oracle, on a busy morning. The oracle is not here. She has a cold. It came as a complete surprise. The core is a goat, who was only in here for the laurel, and who has been put on the stool with the scarf on its head and told not to say anything. They have been coming since six. There is a king. There is a man about a horse. They ask it their question through the smoke, and it looks at them, for quite a long time, and goes on chewing, and they turn white and say, yes, I see, I should have known. It has a better record than she does. They have started to leave larger baskets."
ORIGIN = {
    "maker": "a crack in a mountain with something warm at the bottom",
    "today": "a cell answers without knowing the question; people find that this helps",
    "needs": "smoke to fly up through, a queue that goes most of the way round, and one goat",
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

FACE = W.unit(Z + UP * 0.08)


def goat(w):
    """It is thinking about the basket."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):                                           # with the slot across, as they have
        n = W.unit(FACE + side * e * 0.46 + UP * 0.24)
        c = n * 486
        for k in range(18):
            g = math.tau * k / 18
            o = np.cross(UP, n) * math.cos(g) + UP * math.sin(g)
            w.plate(c + n * 4 + o * 84, n, o, (27, 20, 30), RUBY)
        for x in (-1, 0, 1):
            for y in (-1, 0, 1):
                w.plate(c + n * 18 + np.cross(UP, n) * 42 * x + UP * 34 * y, n, UP, (40, 20, 32), RUBY if y == 0 else W.BLUE)
    w.part = "muzzle"
    a, b = spot(FACE, 0, -0.10, 460)[0], FACE * 575 - UP * 185
    m = W.unit(b - a)
    limb(w, [a, b], 84, W.BLUE, 38, lambda t: 1.30 - 0.32 * t)
    ball(w, b, 80, m, W.BLUE, 32, 20, skip=lambda q: q @ m < 0.05)
    w.part = "nostril"
    for e in (-1, 1):
        ball(w, b + m * 74 + side * 36 * e + UP * 20, 24, m, RUBY, 16, 14)
    w.part = "laurel"                                           # what it came for
    for e in (-1, 1):
        pts = [b + m * 50 - UP * 62 + side * e * (20 + 60 * t) + FACE * 40 * t - UP * 50 * t * t for t in np.linspace(0, 3, 7)]
        w.rod(pts, 9, 9, 34, GOLD, normal=FACE, fill=0.94)
        for j, q in enumerate(pts[1:]):
            for z in (-1, 1):
                w.plate(q + UP * 24 * z, FACE, W.unit(side * e * 0.6 + UP * z), (24, 7, 50), JADE)
    w.part = "beard"
    for k in range(5):
        x = 26 * (k - 2)
        p0 = a * 0.45 + b * 0.55 - UP * 92 + side * x
        w.rod([p0, p0 - UP * 70, p0 - UP * (150 - 14 * abs(k - 2)) + FACE * 30], 24, 18, 44, GOLD, normal=FACE, fill=0.95)
    w.part = "horn"
    for e in (-1, 1):
        s = W.unit(side * e * 0.30 + UP * 0.95) * 480
        pts = [s + UP * 210 * math.sin(1.9 * t) - FACE * (300 * (1 - math.cos(1.5 * t))) + side * e * 150 * t for t in np.linspace(0, 1.25, 9)]
        limb(w, pts, 48, lambda j, mm: RUBY if j % 3 else W.BLUE, 34, lambda t: 1.1 - 0.75 * t)
    w.part = "ear"
    for e in (-1, 1):
        s = W.unit(side * e * 0.95 + UP * 0.32) * 480
        o = W.unit(side * e - UP * 0.42)
        t = W.unit(np.cross(FACE, o))
        for j in range(5):
            h = 82 * math.sin(math.pi * (j + 1) / 6.3)
            for x in (-1, 1):
                w.plate(s + o * (24 + 44 * j) + t * h * 0.5 * x, W.unit(FACE - t * x * 0.3), o, (h * 0.92, 20, 41), RUBY if j in (1, 2, 3) else W.BLUE)
    w.part = "scarf"                                            # told not to say anything
    for a_ in range(19):
        la = 1.02 - 0.115 * a_
        many = max(6, int(round(math.tau * 494 * max(0.2, math.cos(la)) / 66)))
        for k in range(many):
            d = at(la, math.tau * (k + 0.5 * (a_ % 2)) / many)
            f = float(d @ FACE)
            if f > 0.10 + 0.30 * max(0.0, d[1]) or abs(float(d @ side)) > 0.90 and d[1] > 0.1:
                continue
            t = W.unit(np.cross(UP, d))
            w.plate(d * (494 + 12 * math.sin(9 * math.atan2(d[2], d[0]))), d, UP - d * d[1], (math.tau * 494 * math.cos(la) / many * 0.92, 18, 53), GOLD if a_ % 6 == 5 else JADE)


def stool(w):
    """Three legs. It matters, apparently."""
    w.part = "stool"
    for r in (430, 500):
        w.ring(-UP * 330, UP, r, 40, 34, int(r / 11), RUBY if r > 450 else GOLD, fill=0.94) if r > 450 else None
    for k in range(3):
        g = math.tau * (k + 0.25) / 3
        o = X * math.cos(g) + Z * math.sin(g)
        limb(w, [o * 500 - UP * 340, o * 560 - UP * 560, o * 640 - UP * 820], 34, GOLD, 44, lambda t: 1.0 - 0.35 * t)
    w.part = "smoke"                                            # that will be the crack
    for k in range(5):
        pts = []
        for t in np.linspace(0, 1, 34):
            r = 560 + 190 * math.sin(2.4 * t + k)
            g = math.tau * (k / 5 + 0.85 * t) + 0.5
            h = -900 + 1840 * t
            q = X * r * math.cos(g) + Z * r * math.sin(g) + UP * h
            n = np.linalg.norm(q)
            pts.append(q * min(1.0, 1080 / n))
        for j, (p0, p1) in enumerate(zip(pts, pts[1:])):
            m = (p0 + p1) / 2
            if m @ Z > 560 and abs(m[0]) < 420 or np.linalg.norm(m) < 520:
                continue
            o = W.unit(np.cross(p1 - p0, m))
            wide = 12 + 16 * math.sin(math.pi * j / 32)
            for x in (-1, 1):
                w.plate(m + o * wide * x * 1.0, W.unit(m + o * x * 60), p1 - p0, (wide * 1.7, 9, float(np.linalg.norm(p1 - p0)) * 0.92), W.BLUE)
    w.part = "crack"
    for j in range(15):
        z = -700 + 100 * j
        for e in (-1, 1):
            q = X * (e * (46 + 30 * math.sin(j * 1.1)) + 60 * math.sin(j * 0.7)) + Z * z - UP * 960
            n = np.linalg.norm(q)
            w.plate(q * min(1.0, 1075 / n), UP, Z + X * 0.3 * math.sin(j * 1.7), (66, 46, 92), RUBY)


def asker(w, c, team, trim, kind, size=1.75):
    """Yes. I see. I should have known."""
    p, f, u, s = loose(c, UP, -c * np.array([1, 0, 1]))
    b = Big(w, c, size)
    w.part = "asker"
    turned(b, p(0, -92), u, [(0, 44), (40, 36), (100, 27), (146, 24), (156, 12)], lambda t, q: trim if t > 0.94 or t < 0.12 else team, course=21, pane=19, thick=9)
    ball(b, p(4, 88), 21, u, GOLD if team != GOLD else W.BLUE, 13, 9)
    for e in (-1, 1):
        limb(b, [p(4, 48, 25 * e), p(30, 32, 34 * e), p(48, 62 if kind else 46, 14 * e)], 9, team, 15)
        b.plate(p(24, 92, 9 * e), f, u, (7, 6, 10), RUBY)
    if kind == 1:                                               # there is a king
        for k in range(7):
            g = math.tau * k / 7
            o = f * math.cos(g) + s * math.sin(g)
            b.plate(p(2, 112) + o * 19 * size, o, u, (15, 6, 24), JADE)
    elif kind == 2:                                             # a man, about a horse
        turned(b, p(2, 98), u, [(0, 34), (6, 33), (10, 20), (28, 16)], lambda t, q: RUBY, course=11, pane=15, thick=6)


def queue(w):
    """Since six."""
    kinds = (1, 0, 2, 0, 0, 2, 0, 1, 0, 0)
    n = 0
    for k in range(10):
        lo = math.pi / 2 + 0.60 + 0.52 * k
        q = at(-0.42, lo) * 900
        team = (RUBY, GOLD, JADE)[k % 3]
        asker(w, q, team, (GOLD, JADE, RUBY)[k % 3], kinds[k])
        w.part = "basket"
        if k % 2 == 0:
            c = q * 0.86 - UP * 150
            turned(w, c, UP, [(0, 44), (34, 66), (62, 72)], lambda t, qq: GOLD if t < 0.7 else RUBY, course=22, pane=25, thick=11)
            for j in range(4):
                g = math.tau * j / 4
                ball(w, c + UP * 66 + (X * math.cos(g) + Z * math.sin(g)) * 34, 24, UP, (JADE, RUBY)[j % 2], 17, 12)
    w.part = "path"
    for k in range(64):
        lo = math.pi / 2 + 0.35 + 5.5 * k / 64
        for j in (-1, 0, 1):
            d = at(-0.62 + 0.0 * j, lo)
            o = W.unit(d * np.array([1, 0, 1]))
            q = o * (810 + 76 * j) - UP * 548
            w.plate(q, UP, np.cross(UP, o), (70, 24, 80), RUBY if (k + j) % 9 == 0 else W.BLUE)


def cave(w):
    w.part = "column"
    for k in range(8):
        lo = math.tau * (k + 0.5) / 8
        if abs(lo - math.pi / 2) < 0.5:
            continue
        o = X * math.cos(lo) + Z * math.sin(lo)
        for j in range(17):
            y = -480 + 62 * j
            r = 1020 - 0.00036 * y * y
            q = o * r + UP * y
            if np.linalg.norm(q) > 1110:
                continue
            fat = 58 if j in (0, 16) or y > 420 else 42
            w.ring(q, UP, fat, 59, 14, 8, GOLD if y > 430 or j < 1 else W.BLUE, fill=0.92)


def build(w):
    goat(w)
    stool(w)
    queue(w)
    cave(w)
    wall(w, hole=lambda d: d[1] > 0.93)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > 0.1 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < -0.05:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.45, 0.15)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1090, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nostril", "muzzle", "laurel", "beard", "horn", "ear", "scarf", "stool", "asker", "basket", "column", "path", "smoke", "crack")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 940 + X * 170 + UP * 120, UP * -20, UP, 112),
    "goat": eye(FACE * 960 + X * 60, UP * 20, UP, 94),
    "king": eye(-X * 60 + Z * 760 - UP * 130, at(-0.42, math.pi / 2 + 0.60) * 900, UP, 100),
    "queue": eye(-X * 700 + Z * 120 + UP * 60, at(-0.42, math.pi / 2 + 2.4) * 900, UP, 108),
    "back": eye(-Z * 900 + X * 60 + UP * 60, UP * -20, UP, 112),
    "smoke": eye(X * 330 - Z * 560 - UP * 330, X * 200 - Z * 330 + UP * 960, UP, 108),
}
PARTS = {"nucleus": "Rootball", "membrane": "Thistles", "cytoplasm": ("Ash", "layers"), "sky": "Sierra"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Ram", "element": "Mass", "count": 4},
    {"species": "Cobra", "element": "Time", "count": 2},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Mantid", "element": "Space", "count": 2},
    {"species": "Ammon", "element": "Mass", "count": 3},
]
HIVES = []
