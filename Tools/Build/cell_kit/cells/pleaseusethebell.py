"""The inside of a front door lock at ten to three in the morning. There is a key coming in, and somebody lives here."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "pleaseusethebell"
SEED = 953
NAME = "Please Use the Bell"
DESCRIPTION = "The inside of a front door lock, at ten to three in the morning. Five pins stand in a row on their springs, and a key is coming in under them, a tooth at a time, held by somebody who is being very quiet and has missed twice. The core is in bed. He has lived in this lock for thirty years, and he has a candle and a clock, and he has put up a notice. It is a perfectly good bell. It is right there beside the door."
ORIGIN = {
    "maker": "cut from brass by a locksmith, who left a little more room than was needed",
    "today": "a cell's walls do nothing; these ones are all waiting for the one right shape",
    "needs": "pins at five heights that agree about one key, and a tenant who does not",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
WALL = 1130.0
TEAM = {"J": JADE, "R": RUBY, "G": GOLD}
FACE = W.unit(Z + UP * 0.10)                                     # the way he is lying
PIN_X = [-520, -290, -60, 170, 400]
BITE = [0, 74, 30, 96, 12]                                       # how far each cut goes down; the pins above them all end level
HOLE = W.unit(X * 1000 + UP * 545)

LETTERS = {
    "P": ("XX.", "X.X", "XX.", "X..", "X.."), "L": ("X..", "X..", "X..", "X..", "XXX"), "E": ("XXX", "X..", "XX.", "X..", "XXX"),
    "A": (".X.", "X.X", "XXX", "X.X", "X.X"), "S": (".XX", "X..", ".X.", "..X", "XX."), "U": ("X.X", "X.X", "X.X", "X.X", "XXX"),
    "T": ("XXX", ".X.", ".X.", ".X.", ".X."), "H": ("X.X", "X.X", "XXX", "X.X", "X.X"), "B": ("XX.", "X.X", "XX.", "X.X", "XX."),
}


def at(la, lo):
    return UP * math.sin(la) + (X * math.cos(lo) + Z * math.sin(lo)) * math.cos(la)


def written(word):
    return tuple(".".join(LETTERS[c][r] for c in word) for r in range(5))


def top(x):
    """The edge of the key, with the teeth cut in it."""
    near = [abs(x - p) for p in PIN_X]
    k = int(np.argmin(near))
    return 640 - BITE[k] * min(1.0, max(0.0, 1.55 - near[k] / 62))


def key(w):
    """Nearly."""
    w.part = "key"
    step = 46
    for k in range(int((1010 + 640) / step)):
        x = -640 + step * (k + 0.5)
        hi, lo = top(x), 492 + (44 if x < -590 else 0)
        rows = max(1, int(round((hi - lo) / 44)))
        for j in range(rows):
            for e in (-1, 1):
                if j == 1 and x < 900:
                    continue                                    # the groove down its side
                w.plate(X * x + UP * (lo + (hi - lo) * (j + 0.5) / rows) + Z * 24 * e, Z * e, UP, (step * 0.94, 14, (hi - lo) / rows * 0.94), GOLD)
        slope = (top(x + step / 2) - top(x - step / 2)) / step
        w.plate(X * x + UP * (hi + 5), W.unit(UP - X * slope), Z, (step * math.hypot(1, slope) * 0.92, 11, 62), GOLD)
    w.part = "groove"
    w.rod([X * -560 + UP * 558, X * 880 + UP * 558], 40, 16, 60, RUBY, normal=UP, fill=0.94)


def pins(w):
    """All five of them level, for the first time tonight."""
    for x in PIN_X:
        foot, shear = top(x) + 16, 772.0
        c = X * x
        roof = math.sqrt(WALL ** 2 - x * x) - 26
        w.part = "pin"
        turned(w, c + UP * foot, UP, [(0, 10), (34, 50), (shear - foot - 8, 50), (shear - foot - 6, 12)], lambda t, q: JADE, course=30, pane=32, thick=13)
        w.part = "driver"
        turned(w, c + UP * (shear + 8), UP, [(0, 12), (2, 50), (88, 50), (90, 12)], lambda t, q: RUBY, course=30, pane=32, thick=13)
        w.part = "spring"
        a, b = shear + 112, roof
        turns = 3.5
        n = int(turns * 13)
        pts = [c + UP * (a + (b - a) * k / n) + (X * math.cos(math.tau * turns * k / n) + Z * math.sin(math.tau * turns * k / n)) * 44 for k in range(n + 1)]
        w.rod(pts, 15, 15, 24, GOLD, normal=UP, fill=0.94)


def shell(w):
    """The part that stays where it is."""
    w.part = "shear"                                            # where a pin has to end if anybody is to get in
    for e in (-1, 1):
        for x in np.arange(-655, 560, 46):
            if min(abs(x - p) for p in PIN_X) > 0:
                w.plate(X * x + UP * 772 + Z * e * 96, UP, X, (44, 13, 42), W.BLUE)
    w.part = "ward"
    for x, r0 in ((-780, 0), (-560, 0), (-300, 0), (0, 0), (300, 0), (560, 0), (780, 0)):
        r = math.sqrt(1096.0 ** 2 - x * x)
        n = int(round(math.tau * r / 84))
        for k in range(n):
            f = math.tau * (k + 0.5) / n
            o = UP * math.cos(f) + Z * math.sin(f)
            if o[1] > 0.55 or (o[2] < 0.42 and -0.80 < o[1]) or (x > 500 and -0.80 < o[1]):   # the pins have the top and the notice has the back
                continue
            w.plate(X * x + o * r, W.unit(X * x + o * r), np.cross(X, o), (40, 32, math.tau * r / n * 0.93), RUBY)
    w.part = "plate"                                            # round the keyhole
    u = W.unit(UP - HOLE * float(HOLE @ UP))
    s = np.cross(u, HOLE)
    path = [(math.cos(f) * 150, 60 + math.sin(f) * 150) for f in np.linspace(-0.95, math.pi + 0.95, 19)] + [(-150, -250), (150, -250)]
    pts = [W.unit(HOLE * 1080 + s * x + u * y) * 1096 for x, y in path]
    w.rod(pts + pts[:1], 40, 34, 58, GOLD, normal=lambda q: W.unit(q), fill=0.94)
    w.part = "wall"
    rows = 40
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 118)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            z = float(d @ HOLE)
            x, y = (float(d @ s) / z * 1080, float(d @ u) / z * 1080) if z > 0.5 else (9e9, 9e9)
            if math.hypot(x, y - 60) < 175 or (-275 < y < 0 and abs(x) < 60 - 0.5 * y):
                continue
            w.plate(d * (WALL + 12), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.92, 14, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)


def bolt(w):
    """Shot, for the moment."""
    for y in (-150,):
        w.part = "bolt"
        for a in range(9):
            for b in range(6):
                f = math.tau * (b + 0.5) / 6
                o = UP * math.cos(f) + Z * math.sin(f)
                w.plate(X * (-1090 + 62 * a) + UP * y + o * 96, o, X, (98, 18, 58), GOLD if a > 5 else RUBY)
        for r in (32, 74):
            w.ring(X * (-1090 + 62 * 8.6) + UP * y, X, r, 34, 13, max(6, int(r / 7)), GOLD, fill=0.94)
        w.part = "keep"
        for x in (-960, -730):
            w.ring(X * x + UP * y, X, 134, 42, 26, 14, JADE, fill=0.94)


def notice(w):
    """He has asked nicely."""
    d = W.unit(X * 0.99 - Z * 0.14 - UP * 0.17)
    w.part = "notice"
    for r, word in enumerate(("PLEASE", "USE", "THE BELL".replace(" ", ""))):
        rows = written(word) if word != "THEBELL" else tuple(a + ".." + b for a, b in zip(written("THE"), written("BELL")))
        q = W.unit(d + UP * (0.30 - 0.29 * r))
        mosaic(w, on_wall(q, 1050, UP), rows, 40, {"X": JADE}, thick=22, fill=0.95)
    w.part = "board"
    pts = [W.unit(d + np.cross(UP, d) * x + UP * y) * 1050 for x, y in ((-0.68, 0.50), (0.68, 0.50), (0.68, -0.50), (-0.68, -0.50), (-0.68, 0.50))]
    for a, b in zip(pts, pts[1:]):
        w.rod([W.unit(a + (b - a) * t) * 1050 for t in np.linspace(0, 1, 9)], 34, 26, 64, GOLD, normal=lambda q: W.unit(q), fill=0.94)


WASH = (("..RR...RR..", ".RRRRRRRRR.", "RRRRRRRRRRR", "RR.RRRRR.RR", "RR.RGRGR.RR", "...RRRRR...", "...RRRRR...", "..RRRRRRR..", "..RRRRRRR.."),
        ("JJJ", "GGG", "JJJ", "GGG", "JJJJJ", "JJJJG"), ("JJJ", "GGG", "JJJ", "GGG", "JJJJJ", "JJJJG"),
        ("GGGGGGG", "GGGGGGG", "GGGRGGG", "GGG.GGG", "GGG.GGG"))


def washing(w):
    """Thursday is wash day. The line is a hair of theirs."""
    for n, (lo, rows) in enumerate(zip((-2.42, -2.02, -1.76, -1.44), WASH)):
        w.part = "washing"
        px = 34
        mosaic(w, on_wall(at(0.23 - 0.02 * (n % 2) - len(rows) * px / 2010, lo), 1005, UP, 26, 200), rows, px, TEAM, thick=17, fill=0.95)
        for e in (-1, 1):
            w.part = "peg"
            w.plate(at(0.25, lo + e * 0.05) * 1003, at(0.25, lo), UP, (14, 24, 54), GOLD if n != 3 else JADE)
    w.part = "hair"
    w.rod([at(0.27 + 0.05 * abs(t) ** 2, -1.92 + 0.86 * t) * 1005 for t in np.linspace(-1, 1, 24)], 9, 9, 52, JADE, normal=UP, fill=0.96)


def screws(w):
    """Holding the whole thing to the door."""
    for n, (la, lo) in enumerate(((0.30, 1.05), (0.30, 2.25), (-0.52, 2.75), (-0.62, 0.62), (-0.50, -1.95), (0.72, -1.2))):
        d = at(la, lo)
        c = d * 1086
        u, v = W.tangent_pair(d)
        g = 0.7 * n
        a, b = u * math.cos(g) + v * math.sin(g), v * math.cos(g) - u * math.sin(g)
        w.part = "slot"
        for go in (a, b):
            for k in (-2, -1, 0, 1, 2):
                if k or go is a:
                    w.plate(c - d * 16 + go * k * 40, d, go, (30, 20, 38), GOLD)
        w.part = "screw"
        for r, wide in ((34, 40), (74, 38), (114, 40)):
            w.ring(c, d, r, wide, 20, max(6, int(r / 6.5)), JADE if n % 2 else RUBY, fill=0.94)


def lodgings(w):
    """Everything he owns, and what they have pushed in here over the years."""
    c = X * 330 + Z * 700 - UP * 300                            # a candle
    w.part = "candle"
    turned(w, c - UP * 90, UP, [(0, 10), (2, 96), (22, 100), (24, 40)], lambda t, q: RUBY, course=26, pane=32, thick=12)
    turned(w, c - UP * 60, UP, [(0, 36), (150, 36), (152, 6)], lambda t, q: JADE, course=30, pane=28, thick=12)
    w.part = "flame"
    turned(w, c + UP * 112, UP, [(0, 6), (30, 30), (62, 25), (120, 4)], lambda t, q: GOLD, course=22, pane=20, thick=11)
    c = -X * 380 + Z * 760 - UP * 250                           # ten to three
    f = W.unit(-c)
    p, f, u, s = loose(c, UP, f)
    w.part = "clock"
    for r, wide, team in ((128, 46, RUBY), (104, 30, RUBY)):
        w.ring(p(0, 0), f, r, wide, 16, int(r / 5.5), team, fill=0.94)
    for k in range(12):
        g = math.tau * k / 12
        w.plate(p(4, 80 * math.cos(g), 80 * math.sin(g)), f, u * math.cos(g) + s * math.sin(g), (12, 12, 26 if k % 3 == 0 else 15), GOLD)
    w.part = "hand"
    for g, long in ((math.tau * 50 / 60, 62), (math.tau * 2.83 / 12, 42)):
        go = u * math.cos(g) + s * math.sin(g)
        w.plate(p(20 if long > 50 else 32, 0) + go * long / 2, f, go, (15, 11, long), JADE)
    w.part = "bell"
    for e in (-1, 1):
        q = p(0, 150, e * 84)
        ball(w, q, 48, W.unit(u + s * e * 0.55), GOLD, 25, 13, skip=lambda o, e=e: float(o @ W.unit(u + s * e * 0.55)) < 0)
        w.rod([p(0, -100, e * 76), p(0, -176, e * 112)], 17, 17, 30, GOLD, normal=f, fill=0.94)
    w.part = "slipper"
    for e in (-1, 1):
        q = Z * 640 - UP * 690 + X * (e * 82 + 10)
        p, f, u, s = loose(q, UP * 1 + Z * -0.35, Z * -1 + X * 0.18 * e)
        for k in range(7):
            g = (k - 3) / 3.2
            w.plate(p(-30 * 1.0 + 36 * k, 0), u, f, (92 * math.sqrt(max(0.12, 1 - 0.72 * g * g)), 13, 33), RUBY)
        for k in range(3):
            for j in range(5):
                h = math.pi * (j + 0.5) / 5
                w.plate(p(112 + 33 * k, 12 + (56 - 12 * k) * math.sin(h), 50 * math.cos(h)), W.unit(u * math.sin(h) + s * math.cos(h)), f, (31, 12, 31), JADE)
        ball(w, p(120, 84), 21, u, GOLD, 16, 10)
    w.part = "hairpin"                                          # 1987
    c = W.unit(-X * 0.62 - UP * 0.62 - Z * 0.40) * 860
    p, f, u, s = loose(c, W.unit(-c), X + Z * 0.7)
    w.rod([p(-190, 0, -34), p(-60, 0, -54), p(20, 0, -34), p(90, 0, -54), p(190, 0, -34), p(222, 0, 0), p(190, 0, 34), p(-210, 0, 34)], 20, 20, 30, JADE, normal=u, fill=0.95)
    w.part = "clip"                                             # 1994
    c = W.unit(X * 0.66 - UP * 0.60 - Z * 0.42) * 860
    p, f, u, s = loose(c, W.unit(-c), X - Z * 0.8)
    path = []
    for (x0, r), turn in (((130, 76), 0), ((-110, 58), 1), ((90, 40), 0)):
        path += [p(x0 + r * math.sin(g) * (1 if not turn else -1), 0, r * math.cos(g) * (1 if not turn else -1)) for g in np.linspace(0, math.pi, 7)]
    w.rod(path + [p(-60, 0, -40)], 18, 18, 30, GOLD, normal=u, fill=0.95)


def tenant(w):
    """Can hear them breathing."""
    side = np.cross(UP, FACE)                                   # right, seen from outside his face, is -side

    def spot(x, y, r=462):
        o = FACE * math.cos(y) + UP * math.sin(y)
        o = W.unit(o * math.cos(x) + side * math.sin(x))
        return o * r, o
    w.part = "eye"
    for e in (-1, 1):
        c, n = spot(e * 0.36, 0.20, 474)
        v = W.unit(UP - n * float(UP @ n))
        s = np.cross(v, n)
        for a in range(-2, 3):
            for b in range(-2, 3):
                if abs(a) + abs(b) > 3:
                    continue
                w.plate(c + s * 38 * a + v * 38 * b - n * 3 * (a * a + b * b), n, v, (36, 22, 36), RUBY if b == 2 or (b == 1) else JADE)
        w.plate(c + n * 22 - v * 14 + s * 16, n, v, (46, 16, 46), RUBY)
        w.part = "brow"
        for k in range(4):
            w.plate(c + n * 8 + s * (k - 1.5) * 44 + v * (112 + e * (k - 1.5) * 13), n, W.unit(s + v * e * 0.3), (22, 20, 42), GOLD)
        w.part = "eye"
    w.part = "nose"
    c, n = spot(0, 0.02, 500)
    ball(w, c, 54, UP, GOLD, 28, 13)
    w.part = "tash"
    for e in (-1, 1):
        for k in range(6):
            c, n = spot(e * (0.07 + 0.074 * k), -0.165 - 0.030 * math.sin(k * 0.62) * 2 + 0.028 * max(0, k - 3), 482)
            w.plate(c, n, W.unit(np.cross(UP, n)), (56 - 6 * k, 26, 33), RUBY)
    w.part = "cap"                                              # keeps his ears out of the draught
    back = W.unit(-FACE * 0.9 + UP * 0.34 + X * -0.25)
    pts = [W.unit(back) * r for r in (520, 600, 670)]
    limb(w, [back * 505, back * 600 + X * -30, back * 690 - X * 110 - UP * 40, back * 720 - X * 230 - UP * 170], 86, lambda k, n: (RUBY, JADE)[k % 2], 40, lambda t: 1.35 - 0.95 * t)
    ball(w, back * 720 - X * 256 - UP * 236, 56, UP, GOLD, 28, 14)


def coat(d):
    """A nightcap, a face, and a quilt his mother made."""
    if d @ W.unit(-FACE + UP * 0.75) > 0.10:
        return JADE if int((d @ W.unit(-FACE + UP * 0.75)) * 7) % 2 else RUBY
    if d[1] < -0.30:
        a = int(math.floor(math.atan2(d[2], d[0]) / (math.tau / 16)))
        return (GOLD, JADE, RUBY)[(a + int(math.floor(math.asin(d[1]) / 0.26))) % 3]
    return None


def build(w):
    key(w)
    pins(w)
    tenant(w)
    notice(w)
    lodgings(w)
    washing(w)
    screws(w)
    bolt(w)
    shell(w)
    w.part = "floor"
    floor(w, UP, FLOOR, coat)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.1 and d[1] < 0.3:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((-0.75, -0.35)[k % 2], math.tau * k / 18 + 0.2)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "key", "groove", "pin", "driver", "spring", "eye", "brow", "nose", "tash", "cap", "notice", "board", "candle", "flame", "clock", "hand", "bell",
            "slipper", "hairpin", "clip", "washing", "peg", "hair", "slot", "screw", "bolt", "keep", "plate", "shear", "ward")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 900 + UP * 330 - X * 330, UP * 300 + X * 40, UP, 100),
    "tenant": eye(FACE * 960 + UP * 60, UP * 60, UP, 78),
    "notice": eye(X * 460 + Z * 200 + UP * 60, X * 1050 - Z * 130 + UP * 20, UP, 112),
    "washing": eye(-Z * 560 + X * 330 + UP * 190, at(0.12, -1.80) * 1000, UP, 104),
    "keyhole": eye(-X * 300 + UP * 700 + Z * 330, X * 1000 + UP * 560, UP, 96),
    "pins": eye(Z * 600 + UP * 820 - X * 60, UP * 800 - X * 60, UP, 104),
    "bolt": eye(-X * 420 + Z * 620 - UP * 60, -X * 900 - UP * 150, UP, 92),
    "clock": eye(-Z * 0 + UP * -520 + X * 60, Z * 900 - UP * 190, UP, 104),
    "below": eye(-UP * 640 + Z * 200, -UP * 900 - Z * 640, UP, 112),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Veins", "cytoplasm": ("Pockets", "clumps"), "sky": "Murk"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Otter", "element": "Mass", "count": 3},
    {"species": "Raccoon", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Weaver", "element": "Space", "count": 4},
    {"species": "Beetle", "element": "Mass", "count": 3},
]
HIVES = []
