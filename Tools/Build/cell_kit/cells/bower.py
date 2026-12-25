"""A bowerbird's avenue, built round the core because the core is the best blue thing it has ever found.

Two walls of sticks stand either side and lean together at the top. In front of them everything else blue is laid out by size,
and the bird is holding one more feather and cannot decide where it goes.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "bower"
SEED = 419
NAME = "Anything Blue"
DESCRIPTION = "A bowerbird has built its avenue round the core, which is the bluest thing it has ever found, and set out the rest of its collection by size. Fly through between the walls, up over the stick tips, and low across the blue things on the mat."
PARTS = {"nucleus": "Druse", "membrane": "Veins", "cytoplasm": ("Petal", "layers"), "sky": "Abyss"}
ORIGIN = {
    "maker": "a living bowerbird, over six weeks, starting again twice",
    "today": "things of one colour are only ever together by chance",
    "needs": "a collector: a creature that carries home loose things of one colour, sorts them, builds round the best of them, and steals from the collector next door",
}
Y = W.unit(np.array([0.03, 0.99, -0.05]))
Z = W.unit(np.array([-0.55, 0.0, 0.84]) - Y * (np.array([-0.55, 0.0, 0.84]) @ Y))      # out of the front of the avenue
X = np.cross(Y, Z)
BIRD, STRAW, STICK = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def avenue(w):
    """Every stick is one unbroken line from the mat to its tip; the walls are four deep, thinnest inside."""
    rm = D.Room(w)
    for m in (-1, 1):
        for lay in range(4):
            n = 19 - lay
            for k in range(n):
                z0 = ((k + 0.5 * (lay % 2)) / (n - 1) * 2 - 1) * 420
                j = math.sin(k * 2.7 + 3 * lay + m)
                R = 610 + 62 * lay
                top = 1.02 + 0.20 * j - 0.10 * lay
                P = []
                for t in np.linspace(0, 1, 26):
                    a = -1.02 + 0.05 * lay + (top + 1.02) * t
                    z = z0 * (1 - 0.16 * t) + 46 * j * (t - 0.3)
                    r = R + 26 * math.sin(5 * t + k) * t
                    P.append(hold(at(m * r * math.cos(a), r * math.sin(a) * 1.06, z), 500, 1112))
                walk = W.resample(np.array(P), 66)
                run = [p for p in walk if rm.free(p, 9, 3)]
                if len(run) > 5:
                    w.part = "stick"
                    w.rod(walk, 17 - lay, 11.5, 61, W.BLUE if (k + 2 * lay) % 9 == 0 else STICK, normal=W.unit, taper=lambda t: 1.2 - 0.62 * t)
                if lay == 3 and k % 6 == 2:
                    w.sow(walk[len(walk) // 2] * 1.05, W.unit(walk[len(walk) // 2]), W.LEDGE)


class Bird:
    """Feet at `o`, up `y`, facing `z`, `k` the size."""

    def __init__(self, w, o, y, z, k, dom, seed):
        self.w, self.o, self.y, self.k, self.dom, self.seed = w, o, W.unit(y), k, dom, seed
        self.z = W.unit(z - self.y * (z @ self.y))
        self.x = np.cross(self.y, self.z)

    def p(self, x, y, z):
        return self.o + (self.x * x + self.y * y + self.z * z) * self.k

    def fur(self, part, body, rows, pane, long=1.6, along=1, out=0.13, sd=0):
        self.w.part = part
        B.tufts(self.w, body, max(5, int(rows * (0.45 + 0.55 * self.k))), max(24, pane * self.k), lambda s, f, i, q: W.BLUE if (3 * i + q) % 17 == 0 else self.dom, along=along, out=out, long=long, thick=15, seed=self.seed + sd)

    def draw(self, look, gift):
        w, k, p = self.w, self.k, self.p
        trunk = B.Body(B.path(B.bezier([p(0, 230, -250), p(0, 270, -90), p(0, 340, 80), p(0, 455, 130)], 40)), [(0, 60 * k), (0.35, 126 * k), (0.7, 112 * k), (1, 62 * k)], [(0, 52 * k), (0.35, 112 * k), (0.7, 104 * k), (1, 60 * k)], back=self.y)
        c = p(0, 690, 225)
        look = W.unit(look)
        up = W.unit(self.y - look * (self.y @ look))
        s_ = np.cross(up, look)
        skull = B.Body(B.path([c - look * 84 * k, c, c + look * 88 * k], 20), [(0, 70 * k), (0.45, 104 * k), (1, 52 * k)], [(0, 70 * k), (0.45, 98 * k), (1, 50 * k)], back=up)
        for m in (-1, 1):
            w.part = "bird eye"
            q, o = skull.at(0.66, m * 1.25, 7), skull.out(0.66, m * 1.25)
            w.plate(q + o * 13 * k, o, up, (24 * k + 3, 12, 24 * k + 3), W.BLUE)
            w.ring(q + o * 5, o, 27 * k + 3, 20 * k, 14, 9, STRAW, face="axis")
        w.part = "bill"
        for m in (1, -1):
            for i in range(4):
                t = i / 4
                for q in (-1, 1):
                    w.plate(c + look * (100 + 32 * i) * k + up * m * (17 - 3 * i) * k - up * 7 * i * t * k + s_ * q * 15 * (1 - 0.6 * t) * k, W.unit(up * m + s_ * q * 0.8), look, (31 * (1 - 0.6 * t) * k + 3, 13 * k + 2, 29 * k), STRAW)
        if gift:                                                            # one blue feather, held across
            w.part = "gift"
            e = c + look * 212 * k
            g = W.unit(s_ + up * 0.25)
            w.rod([e + g * L for L in np.linspace(-150, 250, 9)], 10, 12, 46, STRAW, normal=look)
            for i in range(9):
                L = -60 + 36 * i
                wd = 74 * math.sin(math.pi * (i + 1) / 10.5) ** 0.7
                for m in (-1, 1):
                    d = W.unit(up * m + g * 0.55)
                    w.plate(e + g * L + d * (12 + wd / 2), look, d, (31, 11, wd), W.BLUE)
        self.fur("bird head", skull, 8, 27, long=1.4, along=-1, sd=3)
        neck = B.Body(B.path([trunk.path(0.98), (trunk.path(1.0) + c) / 2, c - look * 34 * k - up * 50 * k], 12), [(0, 72 * k), (0.5, 58 * k), (1, 66 * k)])
        self.fur("bird neck", neck, 8, 27, sd=4)
        self.fur("bird body", trunk, 16, 33, along=-1, sd=1)
        w.part = "bird tail"
        for j in range(7):
            q = (j - 3) / 3
            g = W.unit(-self.z + self.y * 0.62 + self.x * q * 0.30)
            w.rod([hold(p(q * 30, 236 - 10 * abs(q), -250) + g * L * k, 480, 1125) for L in np.linspace(6, 300, 7)], 40 * k, 12, 42 * k, W.BLUE if j % 3 == 0 else self.dom, normal=self.y)
        for m in (-1, 1):
            w.part = "wing"
            for row in range(3):
                for j in range(8 - row):
                    s = 0.86 - 0.085 * j - 0.05 * row
                    q, o = trunk.at(s, m * (0.92 + 0.36 * row), 18 + 9 * (2 - row)), trunk.out(s, m * (0.92 + 0.36 * row))
                    g = W.unit(-self.z - self.y * 0.20)
                    g = W.unit(g - o * (g @ o))
                    w.rod([q + g * L * k for L in (16, 62, 108)], 34 * k, 11, 42 * k, W.BLUE if (j + row) % 4 == 0 else self.dom, normal=o)
            w.part = "bird leg"
            a, b = p(m * 60, 210, -20), p(m * 66, 14, 10)
            w.rod([a + (b - a) * t for t in np.linspace(0, 1, 7)], 27 * k, 25 * k, 32 * k, STRAW, normal=self.x)
            for d in ((-0.45, 1), (0, 1.1), (0.45, 1), (0, -0.8)):
                g = W.unit(self.x * d[0] + self.z * d[1])
                w.rod([b + g * L * k for L in (16, 48, 80, 110)], 21 * k, 21 * k, 30 * k, STRAW, normal=self.y, taper=lambda t: 1.1 - 0.4 * t)


def birds(w):
    o = hold(at(-530, -755, 590), 474, 1092)
    he = Bird(w, o, W.unit(Y * 0.92 + X * 0.10), at(0.96, 0, 0.26), 0.92, BIRD, 3)
    he.draw(at(0.80, -0.12, 0.60), True)
    o = hold(at(30, -905, -90), 474, 1100)                                  # and the one it is all for, inside, saying nothing
    she = Bird(w, o, Y, at(-0.35, 0, 0.94), 0.62, BIRD, 43)
    she.draw(at(-0.50, 0.10, 0.86), False)


def treasure(w):
    """Flowers, shells, rings, berries and feathers, largest at the back; each kind drawn as itself."""
    rm = D.Room(w)
    n = 0
    for row in range(4):
        e = 0.30 + 0.235 * row                                              # how far out in front of the doorway
        m = 4 + row
        size = 128 - 17 * row
        for k in range(m):
            b = ((k + 0.5) / m * 2 - 1) * (0.60 + 0.05 * row)
            d = W.unit(-Y * math.cos(e) * math.cos(b) + Z * math.sin(e) * math.cos(b) + X * math.sin(b))
            c = d * 1100
            if not rm.free(c - d * 26, size * 0.8, 4):
                continue
            o = -d
            u, v = W.tangent_pair(o)
            kind = (k * 2 + row * 3) % 5
            w.part = "blue"
            if kind == 0:                                                   # a flower
                for q in range(6):
                    a = 2 * math.pi * q / 6
                    g = u * math.cos(a) + v * math.sin(a)
                    for L, wd in ((0.42, 0.50), (0.80, 0.42)):
                        w.plate(c + g * L * size + o * (10 + 30 * L), W.unit(o - g * 0.45), g, (wd * size, 14, 0.36 * size), W.BLUE)
                w.ring(c + o * 16, o, 0.16 * size + 5, 20, 14, 5, STRAW)
            elif kind == 1:                                                 # a ring off something
                w.ring(c + o * 20, o, 0.70 * size, 24, 18, 14, W.BLUE)
                w.ring(c + o * 20, o, 0.42 * size, 24, 13, 9, STRAW)
            elif kind == 2:                                                 # a snail shell
                for q in range(19):
                    a = 0.62 * q
                    r = size * 0.86 * 0.915 ** q
                    g = u * math.cos(a) + v * math.sin(a)
                    w.plate(c + g * r + o * (12 + 2.8 * q), W.unit(g + o * 0.5), W.unit(-u * math.sin(a) + v * math.cos(a)), (0.40 * r + 9, 15, 0.56 * r + 5), STRAW if q % 6 == 5 else BIRD)
            elif kind == 3:                                                 # berries
                for q in range(4):
                    a = 1.571 * q + k
                    g = (u * math.cos(a) + v * math.sin(a)) * size * 0.50
                    for t in range(3):
                        w.ring(c + g + o * (10 + 15 * t), o, size * (0.24, 0.29, 0.17)[t], 15, 13, 6, W.BLUE)
            else:                                                           # a feather, lying flat
                g = W.unit(u * math.cos(k * 1.3) + v * math.sin(k * 1.3))
                s = np.cross(o, g)
                for q in range(7):
                    L = (-0.8 + 0.27 * q) * size
                    wd = size * 0.46 * math.sin(math.pi * (q + 1) / 8.5)
                    for h in (-1, 1):
                        dd = W.unit(s * h + g * 0.6)
                        w.plate(c + g * L + dd * (wd / 2 + 6) + o * 12, o, dd, (0.23 * size, 24, wd), BIRD)
                    w.plate(c + g * L + o * 14, o, g, (9, 15, 0.24 * size), STRAW)
            if n % 7 == 0:
                w.sow(c + o * 60 + u * size, o, W.CLIMB)
            rm.see()
            n += 1


def mat(w):
    """Straw, trodden flat, running out from the avenue like a drive."""
    rm = D.Room(w)
    n = 0
    w.part = "straw"
    for i in range(-15, 16):
        for k in range(-13, 14):
            a = i * 0.086 + 0.03 * math.sin(k * 1.9)
            b = k * 0.112 + 0.03 * math.sin(i * 2.3)
            if abs(a) > 1.25 or abs(b) > 1.25:
                continue
            d = W.unit(-Y + X * math.tan(a) + Z * math.tan(b))
            if d @ Y > -0.40:
                continue
            p = d * (1141 - 7 * ((i + k) % 3))
            t = 0.16 * math.sin(i * 1.7 + k * 2.9) + 0.6 * a
            g = W.unit(Z * math.cos(t) + X * math.sin(t) - d * ((Z * math.cos(t) + X * math.sin(t)) @ d))
            if rm.free(p, 15, 3):
                w.plate(p, -d, g, (30, 13, 118), W.BLUE if (5 * i + 3 * k) % 23 == 0 else STRAW)
                if n % 60 == 0:
                    w.sow(p - d * 24, -d, W.CLIMB)
                n += 1


def build(w):
    birds(w)
    avenue(w)
    treasure(w)
    mat(w)
    B.first(w, "bird eye", "bill", "gift", "wing", "bird head", "bird leg", "bird tail", "bird body", "blue")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 3, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(90, 130, 1090).tolist(), "target": at(0, -110, 0).tolist(), "fov": 108},
    "bird": {"pos": at(330, -120, 1010).tolist(), "target": at(-420, -330, 560).tolist(), "fov": 86},
    "blue": {"pos": at(260, -230, 960).tolist(), "target": at(20, -900, 420).tolist(), "fov": 96},
    "tips": {"pos": at(-180, 1010, 420).tolist(), "target": at(20, 0, -60).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Clover", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 3, "cap": 5, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Thistledown", "element": "Space", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Ladybird", "Time"), ("Swallow", "Space"), ("Beetle", "Charge"))]
HIVES = []
