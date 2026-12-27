"""A mobile over a cot, seen from inside it: a cross of bars hanging above the core, five soft animals on threads going slowly round, a moon, and the rails of the cot standing below.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "oncemoreround"
SEED = 2423
NAME = "He Was Nearly Gone"
DESCRIPTION = "Do not say anything. Do not breathe out. The core is the night light, and over it and round it, on threads, there is a whale and a moon and a bird and an elephant and one that was meant to be a sheep. They go round at the speed that the world goes when you are four months old. Everybody has a different idea of what he looks at. It is the elephant. It is always the elephant. Fly round with them, they do not mind, they are only felt. The key on the top is running down and the tune has got to the slow bit, where there is a very long time between one note and the next. That is the dangerous bit. Down there the floor has a board in it that creaks. You know which one. You have stood on it. He was nearly gone."
ORIGIN = {
    "maker": "an aunt with a bag of felt and four evenings",
    "today": "twenty past three in the morning, for the third time",
    "needs": "a cross of sticks, five animals on threads, and a floor with one bad board",
}
FELT, WOOD, CALM = (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])


def ok(p, lo=446, hi=1165):
    return lo < np.linalg.norm(p) < hi


def ring(f):
    return np.array([math.cos(f), 0, math.sin(f)]), np.array([-math.sin(f), 0, math.cos(f)])


class Toy:
    """A soft animal hung at a place, looking along g: every part of it is an egg covered in stitched patches."""

    def __init__(self, w, c, f, col, size=1.0):
        self.w, self.c, self.col, self.k = w, np.asarray(c, float), col, size
        self.e, self.g = ring(f)

    def at(self, a, s, t):
        return self.c + (self.g * a + self.e * s + UP * t) * self.k

    def egg(self, q, r, n, pale=None, col=None):
        n = int(n * 1.9)
        for d in W.fibonacci(n):
            r3 = np.asarray(r, float) * self.k
            p = self.at(*q) + self.g * d[0] * r3[0] + self.e * d[1] * r3[1] + UP * d[2] * r3[2]
            o = self.g * d[0] / r3[0] + self.e * d[1] / r3[1] + UP * d[2] / r3[2]
            s = math.sqrt(4 * math.pi / n) * (r3.prod() ** (1 / 3)) * 0.80
            if ok(p):
                self.w.part = "toy"
                self.w.plate(p, o, self.g if abs(W.unit(o) @ self.g) < 0.9 else UP, (s, 8, s), W.BLUE if pale and pale(d) else col or self.col)

    def limb(self, pts, r, col=None):
        self.w.part = "toy"
        self.w.rod([self.at(*p) for p in pts], r * self.k, r * self.k, 40 * self.k, col or self.col)

    def eye(self, q):
        self.w.part = "eye"
        for s in (-1, 1):
            self.w.plate(self.at(q[0], q[1] * s, q[2]), self.e, UP, (22 * self.k, 12, 22 * self.k), WOOD)

    def flap(self, q, n, along, size, col=None):
        self.w.part = "toy"
        self.w.plate(self.at(*q), self.g * n[0] + self.e * n[1] + UP * n[2], self.g * along[0] + self.e * along[1] + UP * along[2], np.asarray(size, float) * self.k, col or self.col)


def elephant(t):
    t.egg((0, 0, 0), (128, 88, 92), 58, lambda d: abs(d[0]) < 0.2)
    t.egg((140, 0, 44), (66, 58, 62), 26)
    t.limb([(196, 0, 34), (232, 0, -16), (238, 0, -74), (262, 0, -112), (300, 0, -112)], 30)
    for s in (-1, 1):
        for i in range(3):                                                   # an ear, in three strips, held out
            for j in range(3):
                q = (104 - 20 * i, (72 + 36 * i) * s, 84 - 40 * j - 6 * i)
                t.flap(q, (0.8, 0.5 * s, 0), (0, 0, 1), (39, 13, 37 - 5 * (i == 2 and j != 1)), W.BLUE if i == 2 else None)
        for a in (-74, 62):
            t.limb([(a, 48 * s, -66), (a, 50 * s, -108), (a, 50 * s, -150)], 48)
            t.flap((a, 50 * s, -164), (0, 0, 1), (1, 0, 0), (54, 16, 54), W.BLUE)
    t.limb([(-126, 0, 30), (-160, 0, 0), (-170, 0, -44)], 14)
    t.eye((176, 52, 66))


def whale(t):
    t.egg((0, 0, 0), (170, 92, 84), 66, lambda d: d[2] < -0.35)
    t.limb([(-150, 0, 10), (-196, 0, 34), (-232, 0, 76)], 50)
    for s in (-1, 1):
        t.flap((-252, 48 * s, 112), (0.6, 0, 0.8), (-0.4, 0.9 * s, 0.3), (62, 16, 100))
        t.flap((30, 112 * s, -40), (0.1, 0.3 * s, 1), (-0.5, 1 * s, -0.3), (56, 15, 96), W.BLUE)
    for a in (-0.6, -0.2, 0.2, 0.6):
        t.limb([(66, 0, 96), (66 + 40 * a, 60 * a, 146), (66 + 130 * a, 130 * a, 158)], 13, W.BLUE)
    t.eye((118, 68, 6))


def bird(t):
    t.egg((0, 0, 0), (98, 60, 62), 38, lambda d: d[2] < -0.5)
    t.egg((96, 0, 48), (46, 42, 44), 18)
    t.limb([(140, 0, 46), (176, 0, 38)], 20, WOOD)
    for s in (-1, 1):
        for k in range(4):
            t.flap((26 - 26 * k, (70 + 44 * k) * s, 34 + 26 * k), (0.1, -0.5 * s, 1), (0.25, 1 * s, 0.5), (104 - 16 * k, 14, 48), W.BLUE if k % 2 else None)
    for k in (-1, 0, 1):
        t.flap((-128, 24 * k, 8), (0.1, 0, 1), (-1, 0.35 * k, 0.1), (34, 13, 88), W.BLUE if k == 0 else None)
    t.eye((116, 36, 60))


def sheep(t):
    for d in W.fibonacci(17):                                                # all curls
        t.egg((d[0] * 92, d[1] * 62, d[2] * 62), (44, 40, 40), 10, lambda q: q[2] > 0.45)
    t.egg((146, 0, 18), (50, 34, 40), 16, col=WOOD)
    for s in (-1, 1):
        t.flap((124, 52 * s, 34), (0.3, 0.3 * s, 1), (0, 1 * s, -0.4), (26, 12, 46), WOOD)
        for a in (-62, 58):
            t.limb([(a, 36 * s, -96), (a, 36 * s, -152)], 24, WOOD)


def moon(w, c, f):
    """A crescent with a long nose, and a night cap."""
    e, g = ring(f)
    for i in range(17):
        a = -1.9 + 3.8 * i / 16
        wide = 74 * math.cos(a / 1.9 * math.pi / 2) ** 0.8 + 14
        q = c - g * 132 * math.cos(a) + UP * 150 * math.sin(a)
        o = W.unit(-g * math.cos(a) + UP * math.sin(a))
        for s in (-1, 1):
            w.part = "toy"
            w.plate(q + e * 24 * s, e, np.cross(e, o), (wide, 15, 34), W.BLUE if i % 4 == 2 else FELT)
    w.part = "toy"
    w.rod([c - g * 70 + UP * 6, c - g * 24 - UP * 10], 26, 26, 30, FELT)
    top = c + UP * 156 - g * 20
    w.rod([top, top + UP * 60 - g * 34, top + UP * 88 - g * 96, top + UP * 40 - g * 150], 40, 40, 44, CALM)
    for d in W.fibonacci(8):
        w.plate(top + UP * 18 - g * 172 + d * 20, d, W.tangent_pair(d)[0], (20, 9, 20), W.BLUE)


def frame(w):
    """The bars, the threads, the musical box on top with its key, and the hook that all of it hangs from."""
    spots = []
    for k, r in enumerate((760, 800, 740, 790, 770)):
        f = math.tau * k / 5 + 0.35
        e, g = ring(f)
        y = (40, -170, 110, -60, 190)[k]
        w.part = "bar"
        w.rod([e * t + UP * (640 + 34 * math.cos(t / 830 * math.pi)) for t in np.linspace(70, r + 40, 9)], 38, 30, 90, WOOD)
        w.part = "string"
        w.rod([e * r + UP * h for h in np.linspace(y + 150, 594, max(3, int((594 - y - 190) / 60)))], 9, 9, 52, W.BLUE)
        for d in W.fibonacci(10):
            if ok(e * (r + 62) + UP * 606 + d * 26):
                w.part = "bead"
                w.plate(e * (r + 62) + UP * 606 + d * 26, d, W.tangent_pair(d)[0], (24, 10, 24), CALM)
        spots.append((e * r + UP * y, f))
    for i, y in enumerate((700, 752, 804)):
        for j in range(16):
            e, g = ring(math.tau * j / 16)
            w.part = "box"
            w.plate(e * 124 + UP * y, e, UP, (45, 14, 48), W.BLUE if i == 1 else CALM if j % 2 else WOOD)
    for r in (30, 86):
        for j in range(5 if r < 50 else 13):
            e, g = ring(math.tau * j / (5 if r < 50 else 13))
            w.part = "box"
            w.plate(e * r + UP * 836, UP, e, (38, 14, 50), CALM)
    w.part = "key"
    w.rod([UP * y for y in (858, 900, 940)], 24, 24, 40, WOOD)
    for s in (-1, 1):
        for j in range(10):
            a = math.tau * j / 10
            w.plate(UP * (990 + 40 * math.sin(a)) + np.array([s * 56 + 44 * math.cos(a), 0, 0]), [0, 0, 1], [-math.sin(a) * 44, math.cos(a) * 40, 0], (17, 18, 26), WOOD)
    return spots


def cot(w):
    """The rails, the quilt with its hills where somebody small is, and out over the side, the floor."""
    X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
    for s in (-1, 1):
        for i in range(-6, 7):
            p = X * i * 100 + Z * s * 440
            w.part = "rail"
            w.rod([p + UP * y for y in (-860, -790, -720, -650, -580, -510)], 27, 27, 66, W.BLUE if i % 3 == 0 else WOOD)
        w.part = "rail"
        w.rod([X * x + Z * s * 440 + UP * -470 for x in np.linspace(-660, 660, 13)], 44, 36, 100, WOOD)
    for i in range(-7, 8):
        for j in range(-4, 5):
            x, z = i * 86.0, j * 86.0
            lump = 150 * math.exp(-((x + 110) / 210) ** 2 - (z / 120) ** 2) + 70 * math.exp(-((x - 230) / 160) ** 2 - ((z - 50) / 100) ** 2)
            h = 0.6 * 20 * math.sin(x / 70 + z / 90)
            p = np.array([x, -870 + lump + h, z])
            nx = lump * (x + 110) * 2 / 210 ** 2
            nz = lump * z * 2 / 120 ** 2
            if ok(p):
                w.part = "quilt"
                w.plate(p, [min(1, max(-1, nx)), 1, min(1, max(-1, nz))], X, (80, 17, 80), W.BLUE if (i + j) % 2 else CALM)
    head = np.array([-470.0, -800, 0])                                       # him
    for d in W.fibonacci(30):
        if ok(head + d * 82):
            w.part = "him"
            w.plate(head + d * 82, d, W.tangent_pair(d)[0], (50, 13, 50), FELT)
    for s in (-1, 1):
        q = head + np.array([90, 60, 92 * s])
        for d in W.fibonacci(12):
            if ok(q + d * 32):
                w.part = "him"
                w.plate(q + d * 32, d, W.tangent_pair(d)[0], (28, 10, 28), FELT)


def build(w):
    spots = frame(w)
    elephant(Toy(w, spots[0][0], spots[0][1], FELT, 1.3))
    whale(Toy(w, spots[1][0], spots[1][1], CALM, 1.2))
    moon(w, spots[2][0], spots[2][1])
    sheep(Toy(w, spots[3][0], spots[3][1], CALM, 1.25))
    bird(Toy(w, spots[4][0], spots[4][1], FELT, 1.35))
    cot(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "toy", "him", "box", "key", "bar", "rail", "string", "bead", "quilt")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


_e, _g = ring(0.35)
SHOTS = {
    "whole": eye(ring(0.98)[0] * 1120 + UP * 130, [0, 10, 0], 114),
    "elephant": eye(_e * 1090 + _g * 330 + UP * 60, _e * 500 + UP * 20, 100),
    "cot": eye([-120, -480, 950], [-60, -260, 0], 112),
    "above": eye([-330, 560, -900], [0, 60, 0], 112),
}
PARTS = {"nucleus": "Spacewalk", "membrane": "Twobytwo", "cytoplasm": ("Birthday", "layers"), "sky": "Bedroom"}
FLORA = [
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Firefly", "Charge", 5), ("Hippo", "Mass", 2), ("Hare", "Time", 2))]
HIVES = []
