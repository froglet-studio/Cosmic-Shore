"""The loft of a very old cathedral, where the gargoyles come in to dry."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, stare, turned

KEY = "offthegutter"
SEED = 1811
NAME = "It Has Stopped, You Can Come In"
DESCRIPTION = "It has been raining since the fourteenth century. They do the gutters. All of it comes in at the back of the neck and goes out at the front, and everybody down there points up and says how horrible. But it has stopped, just now, for the first time since Tuesday, and they have all come in to get dry. There are towels. Somebody has made something hot. The one with the wings is wringing out his feet. The core is the oldest, from over the west door. He has had his mouth open for seven hundred years, and it does not shut any more, and he is still dripping. The new one was only put up in the spring. He is a dog, and he has been asking everybody whether he is frightening. They have all told him that he is. He has got a towel on his head."
ORIGIN = {
    "maker": "seven hundred years of rain, and a mason with a sense of humour",
    "today": "something hard can stand out in all weathers to keep the soft thing under it dry",
    "needs": "pointed windows all round a high loft, horned and winged beasts on the ledges, and towels on a line",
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


def dirn(x, y):
    """A place on the core's face: x to the side and y up, in radians from the front."""
    s = np.cross(UP, FACE)
    return W.unit((FACE * math.cos(y) + UP * math.sin(y)) * math.cos(x) + s * math.sin(x))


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


def wing(w, p, root, e, long, team, rib):
    """Folded, more or less. p is the frame of whoever has it."""
    x0, y0, z0 = root
    top = p(x0 - 10, y0 + long * 0.62, (z0 + long * 0.42) * e)
    limb(w, [p(x0, y0, z0 * e), top], long * 0.055, rib, long * 0.2)
    ends = [p(x0 - 24, y0 + long * y, (z0 + long * z) * e) for y, z in ((0.72, 1.22), (0.18, 1.30), (-0.26, 1.02), (-0.46, 0.60), (-0.40, 0.20))]
    for a, b in zip(ends, ends[1:]):                            # the skin between two fingers, in three wide bits
        for t0, t1 in ((0.06, 0.38), (0.40, 0.70), (0.72, 0.98)):
            m0, m1 = (top + ((a + b) / 2 - top) * t for t in (t0, t1))
            m, go = (m0 + m1) / 2, m1 - m0
            wide = float(np.linalg.norm(b - a)) * (t0 + t1) / 2
            n = np.cross(a - top, b - top)
            w.plate(m, W.unit(n), W.unit(go), (wide * 0.92, max(9, long * 0.05), float(np.linalg.norm(go)) * 0.95), team)


def beast(w, c, look, team, size, k, what):
    """Everybody down there points up and says how horrible."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    trim = GOLD if team != GOLD else JADE
    turned(b, p(-4, -64), W.unit(u + f * 0.12), [(0, 50), (30, 60), (78, 46), (110, 32)], lambda t, q: team, course=26, pane=30, thick=11)
    h = p(26, 80)
    ball(b, h, 40, u, team, 24, 12)
    for j in (-1, 1):                                           # a mouth that is for something
        b.plate(h + f * 46 + u * (17 * j - 10), W.unit(u * j + f * 0.2), s, (34, 12, 42), team)
        b.plate(h + f * 60 + u * (8 * j - 10) + s * 14 * j, f, u, (8, 8, 14), W.BLUE)
    b.plate(h + f * 38 - u * 10, f, s, (13, 8, 30), RUBY if team != RUBY else GOLD)
    for e in (-1, 1):
        b.ring(h + f * 34 + u * 17 + s * 18 * e, W.unit(f + s * 0.4 * e + u * 0.3), 9, 11, 10, 7, trim, fill=0.93)
        if what != "dog":
            limb(b, [h + u * 28 + s * 20 * e, h + u * 58 + s * 32 * e - f * 6, h + u * 80 + s * 22 * e + f * 6], 8, trim, 18, lambda t: 1.3 - 0.8 * t)
        else:
            limb(b, [h + u * 30 + s * 30 * e, h + u * 20 + s * 54 * e, h - u * 12 + s * 56 * e], 12, team, 18)
        limb(b, [p(26, -30, 40 * e), p(66, -44, 44 * e), p(60, -78, 40 * e)], 17, team, 24)       # haunches
        for j in range(3):
            b.plate(p(84, -84, (28 + 13 * j) * e), u, f, (11, 11, 24), trim)
        if what == "feet":                                      # wringing them out
            limb(b, [p(10, 30, 40 * e), p(52, 6, 46 * e), p(86, -34, 22 * e)], 11, team, 22)
        elif what == "hot":
            limb(b, [p(10, 30, 40 * e), p(56, 14, 50 * e), p(84, 30, 18 * e)], 11, team, 22)
        else:
            limb(b, [p(10, 30, 42 * e), p(34, -10, 58 * e), p(62, -34, 52 * e)], 11, team, 22)
        if what != "dog":
            wing(b, p, (-34, 26, 26), e, 128, team, trim)
    if what == "hot":
        turned(b, p(98, 10), u, [(0, 15), (32, 20)], lambda t, q: trim, course=17, pane=16, thick=7)
        for j in range(3):
            b.plate(p(98 + 5 * math.sin(j * 2), 58 + 18 * j, 5 * math.cos(j * 2)), f, W.unit(u + s * 0.5 * (-1) ** j), (6, 6, 17), W.BLUE)
    if what in ("dog", "towel"):                                # a towel on his head
        for i in range(-2, 3):
            for j in (-1, 0, 1):
                g = 0.55 * i
                b.plate(h + (u * math.cos(g) + s * math.sin(g)) * 52 - f * 26 * j, u * math.cos(g) + s * math.sin(g), f, (27, 8, 25), W.BLUE if j == 1 else JADE if team != JADE else RUBY)
    if what == "gargle":
        limb(b, [h + f * 62 - u * 12, h + f * 84 - u * 34, h + f * 90 - u * 80], 6, W.BLUE, 18)


SITTING = [  # where, how high, team, size, what he is up to
    (0.62, -0.10, JADE, 1.45, "feet"), (2.52, -0.10, GOLD, 1.45, "hot"), (3.24, -0.12, RUBY, 1.4, "towel"), (4.02, -0.10, JADE, 1.5, "gargle"), (5.42, -0.10, RUBY, 1.5, "hot"), (6.14, -0.12, GOLD, 1.4, "gargle"),
    (0.40, 0.50, RUBY, 1.3, "gargle"), (2.74, 0.50, JADE, 1.3, "towel"), (4.12, -0.55, GOLD, 1.5, "feet"), (5.30, -0.55, JADE, 1.5, "towel")]


def loft(w):
    """High up, and full of draughts."""
    for lo, la, team, size, what in SITTING:
        d = at(la, lo)
        c = d * 910
        o = W.unit(d - UP * d[1])
        s = np.cross(UP, o)
        w.part = "ledge"
        for i in range(-2, 3):
            for j in range(-1, 3):
                w.plate(c + s * 62 * size * i + o * 58 * size * j - UP * 98 * size, UP, s, (54 * size, 26, 57 * size), W.BLUE)
        for i in range(3):
            w.plate(c + o * (30 * i) * size - UP * (126 + 34 * i) * size, W.unit(-o - UP), s, (40, 24, (190 - 50 * i) * size * 0.8), W.BLUE)
    w.part = "window"
    for k, lo in enumerate((3.70, 4.12, 5.72, 5.30, 0.02, 3.12)):
        window(w, at(0.36, lo) * 1040 if k % 2 or k == 4 else at(0.80, lo) * 1000, 120, (GOLD, RUBY, JADE)[k % 3])


def window(w, c, half, team):
    """A pointed one, with the light coming through."""
    o = W.unit(W.unit(-c + UP * c[1]) + Z * 0.5)
    s = np.cross(UP, o)
    P = [(-half, -210), (-half, -70)] + [(half - 2 * half * math.cos(g), 2 * half * math.sin(g) - 70) for g in np.linspace(0.12, math.pi / 3, 6)]
    for e in (-1, 1):
        limb(w, [c + s * x * e + UP * y for x, y in P], 19, team, 44)
        Q = [(0, -210), (0, 30), (half * 0.42 * e, 100)]
        limb(w, [c + s * x + UP * y for x, y in Q], 10, team, 40)
    w.ring(c + UP * 72, o, 34, 20, 18, 10, team, fill=0.93)


def rose(w):
    """And the good one, at the end."""
    w.part = "rose"
    c = -Z * 400 + UP * 930
    n = W.unit(Z * 1.0 - UP * 0.55)
    u, s = W.unit(UP - n * n[1]), None
    s = np.cross(u, n)
    for r, team, wide, thick in ((62, GOLD, 24, 24), (250, RUBY, 40, 34)):
        w.ring(c, n, r, wide, thick, max(10, int(math.tau * r / 46)), team, fill=0.94)
    for k in range(12):
        g = math.tau * k / 12
        o = u * math.cos(g) + s * math.sin(g)
        w.rod([c + o * 82, c + o * 172], 14, 14, 46, GOLD)
        w.ring(c + o * 206, n, 38, 18, 18, 9, JADE if k % 2 else GOLD, fill=0.93)


def line_(w):
    """There are towels."""
    w.part = "towel"
    for a, b, k in ((at(0.50, 0.92) * 900, at(0.62, 5.1) * 860, 0), (at(0.62, 4.35) * 860, at(0.50, 2.22) * 900, 1)):
        P = [a + (b - a) * t - UP * 90 * math.sin(math.pi * t) for t in np.linspace(0, 1, 15)]
        P = [W.unit(q) * max(620, float(np.linalg.norm(q))) for q in P]
        limb(w, P, 6, W.BLUE, 50)
        for i in range(1, 13, 2):
            q, go = (P[i] + P[i + 1]) / 2, W.unit(P[i + 1] - P[i])
            n = W.unit(np.cross(go, UP))
            team = (GOLD, JADE, RUBY)[(i // 2 + k) % 3]
            long = 3 + (i // 2 + k) % 2
            for x in (-1, 0, 1):
                for y in range(long):
                    w.plate(q + go * 34 * x - UP * (24 + 36 * y) + n * 7 * math.sin(1.5 * y + x), n, UP, (31, 9, 33), W.BLUE if y == long - 2 else team)


def oldest(w):
    """From over the west door."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.40 * e, 0.36, ((20, RUBY, 38), (56, W.BLUE, 28), (82, GOLD, 24)), lid=0.12, colour=JADE)
        limb(w, [dirn(0.16 * e, 0.62) * 520, dirn(0.42 * e, 0.72) * 536, dirn(0.72 * e, 0.60) * 514], 30, GOLD, 40)          # a brow like a shelf
    ball(w, dirn(0, 0.16) * 500, 66, UP, JADE, 30, 14)
    w.part = "mouth"                                            # it does not shut any more
    m = dirn(0, -0.32)
    v = W.unit(UP - m * m[1])
    for r, out, team, wide in ((150, 492, RUBY, 62), (92, 478, W.BLUE, 60), (36, 474, W.BLUE, 50)):
        for k in range(20):
            g = math.tau * k / 20
            o = s * math.cos(g) * 1.18 + v * math.sin(g) * 0.86
            w.plate(m * out + o * r, W.unit(m + o * (0.4 if r > 100 else 0)), W.unit(np.cross(m, o)), (wide, 26, math.tau * r / 20 * 0.94), team)
    for x in (-0.75, -0.25, 0.25, 0.75):
        for y in (-1, 1):
            if abs(x) > 0.5 or y > 0:
                q = m * 540 + s * 128 * x + v * y * 92 * math.sqrt(1 - x * x * 0.6)
                w.plate(q - v * y * 14, m, v, (28, 20, 48), GOLD)
    limb(w, [m * 500 - v * 40, m * 580 - v * 60, m * 612 - UP * 130], 40, RUBY, 36, lambda t: 1.1 - 0.35 * t)
    w.part = "drip"                                             # he is still dripping
    P = [m * 628 - UP * 110, m * 650 - UP * 220, m * 650 - UP * 420]
    for i, q in enumerate(W.resample(P, 46)):
        w.plate(q, f, UP, (24 - i, 24 - i, 36), W.BLUE if i % 2 else JADE)
    w.part = "horn"
    for e in (-1, 1):
        limb(w, [W.unit(UP + s * 0.55 * e) * 462, W.unit(UP + s * 0.72 * e) * 590 - Z * 20, UP * 690 + s * 330 * e - Z * 30, UP * 770 + s * 200 * e + Z * 10], 46, GOLD, 42, lambda t: 1.2 - 0.85 * t)
        ear = W.unit(s * e + UP * 0.30)
        for j in range(4):
            w.plate(ear * (486 + 44 * j) + UP * 16 * j, W.unit(f + UP * 0.1), W.unit(ear + UP * 0.3), (92 - 20 * j, 20, 42), JADE)
    w.part = "wing"
    p = lambda x, y, z=0.0: f * x + UP * y + s * z              # noqa: E731
    for e in (-1, 1):
        wing(w, p, (-250, 90, 420), e, 420, JADE, GOLD)


def build(w):
    oldest(w)
    for k, (lo, la, team, size, what) in enumerate(SITTING):
        w.part = "beast"
        d = at(la, lo)
        o = W.unit(-d + UP * d[1])
        beast(w, d * 910, W.unit(o + Z * (0.7 if d[2] > -0.2 else 0.0)), team, size, k, what)
    w.part = "dog"                                              # they have all told him that he is
    c = at(-0.56, 1.05) * 860
    beast(w, c, Z + X * 0.25, GOLD, 1.35, 3, "dog")
    loft(w)
    rose(w)
    line_(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ FACE > -0.2 else W.BLUE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.86, -0.80)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "mouth", "horn", "drip", "beast", "dog", "rose", "window", "towel", "wing", "ledge", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 60, UP, 118),
    "ledge": eye(at(0.10, 1.15) * 700, at(0.0, 0.52) * 960, UP, 98),
    "back": eye(X * 620 - Z * 160 + UP * 120, -Z * 900 + UP * 60, UP, 112),
    "dog": eye(at(-0.20, 1.35) * 1100, at(-0.52, 1.05) * 840, UP, 88),
}
PARTS = {"nucleus": "Shattered", "membrane": "Carillon", "cytoplasm": ("Candlelit", "clumps"), "sky": "Galleries"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Swift", "element": "Mass", "count": 4},
    {"species": "Flittermouse", "element": "Time", "count": 4},
    {"species": "Kestrel", "element": "Charge", "count": 4},
    {"species": "BarnOwl", "element": "Space", "count": 4},
    {"species": "Tumbleweed", "element": "Mass", "count": 3},
]
HIVES = []
