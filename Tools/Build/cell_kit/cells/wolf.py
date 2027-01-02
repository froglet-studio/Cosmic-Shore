"""A wolf sitting on a rock with its head back, and the core for a moon.

The call goes out of its mouth in rings that open as they go, and round the wall of the world others have sat down to answer it.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "wolf"
SEED = 347
NAME = "The Answer"
DESCRIPTION = "A wolf has thrown its head back beside the core and called. Fly up the rings the sound makes, round the core, and find the three on the far ridges who are answering."
PARTS = {"nucleus": "Allthebettertohear", "membrane": "Cleanover", "cytoplasm": ("Bedtime", "streams"), "sky": "Nearmoon"}
ORIGIN = {
    "maker": "a living wolf, and the rest of its family a long way off",
    "today": "creatures of a kind only find each other by bumping into each other",
    "needs": "a call: a sound that one creature makes, that carries across a cell, and that turns the others of its kind towards it",
}
Y = W.unit(np.array([0.04, 0.99, -0.12]))
Z = W.unit(np.array([-0.88, 0.0, 0.47]) - Y * (np.array([-0.88, 0.0, 0.47]) @ Y))      # the way it faces
X = np.cross(Y, Z)
PELT, PALE, STONE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def at(x, y, z):
    return X * x + Y * y + Z * z


def hold(p, lo=462.0, hi=1130.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


class Wolf:
    """One of the small ones, sitting, in its own frame: feet at the origin, y up, z the way it faces. Placed by `o`, turned by the frame, scaled by `k`."""

    def __init__(self, w, o, x, y, z, k, fine):
        self.w, self.o, self.x, self.y, self.z, self.k, self.fine = w, o, x, y, z, k, fine

    def p(self, x, y, z):
        return self.o + (self.x * x + self.y * y + self.z * z) * self.k

    def d(self, x, y, z):
        return W.unit(self.x * x + self.y * y + self.z * z)

    def body(self, pts, wide, tall=None, n=50, back=None):
        k = self.k
        size = lambda L: [(s, a * k) for s, a in L]
        return B.Body(B.path(B.bezier([self.p(*q) for q in pts], n)), size(wide), size(tall) if tall else None, back=back)

    def fur(self, part, body, rows, pane, dom, long=1.5, along=1, out=0.2, seed=1):
        self.w.part = part
        f = self.fine
        B.tufts(self.w, body, max(3, round(rows * f)), pane * self.k / f, dom, along=along, out=out, long=long, thick=max(7, 11 * self.k), seed=seed)

    def draw(self):
        w, k = self.w, self.k
        chest = lambda s, f, i, q: PALE if abs(f) > 1.95 else W.BLUE if (i + 2 * q) % 9 == 0 else PELT
        back = self.d(0, 0.35, -1)
        # sitting: the back goes from the rump on the ground up to the neck, and the head goes on up
        trunk = self.body([(0, 95, -330), (0, 230, -330), (0, 370, -190), (0, 500, -30), (0, 640, 40)], [(0, 90), (0.25, 150), (0.55, 128), (0.85, 122), (1, 84)], [(0, 80), (0.25, 128), (0.55, 128), (0.85, 146), (1, 96)], back=back)
        neck = self.body([(0, 600, 30), (0, 730, 40), (0, 840, 30), (0, 930, 60)], [(0, 104), (0.5, 86), (1, 72)], [(0, 122), (0.5, 92), (1, 72)], back=back)
        up = self.d(0, 0.88, 0.48)                                          # where the nose points
        brow = self.d(0, 0.48, -0.88)
        c = self.p(0, 960, 70)
        skull = B.Body(B.path([c - up * 70 * k, c + up * 20 * k, c + up * 96 * k], 20), [(0, 84 * k), (0.5, 108 * k), (1, 66 * k)], [(0, 84 * k), (0.5, 100 * k), (1, 60 * k)], back=brow)
        for m in (-1, 1):
            w.part = "ear"
            r0 = skull.at(0.30, m * 0.72, 0)
            g = W.unit(brow * 0.75 - up * 0.62 + self.x * m * 0.30)           # laid back
            n = W.unit(self.x * m + brow * 0.4)
            n = W.unit(n - g * (n @ g))
            for i in range(4):
                w.plate(r0 + g * (30 + 40 * i) * k, n, g, (92 * (1 - 0.24 * i) * k, max(7, 12 * k), 36 * k), PALE if i in (1, 2) else PELT)
        # the muzzle, open: a long upper jaw and a short lower one
        w.part = "muzzle"
        tip = c + up * 96 * k
        for i in range(5):
            wd = (74 - 8 * i) * k
            for q in range(3):
                a = (q - 1) * 0.95
                o = W.unit(brow * math.cos(a) + self.x * math.sin(a))
                w.plate(tip + up * (16 + 31 * i) * k + o * wd * 0.52 + brow * 10 * k, o, up, (wd * 0.62, max(7, 14 * k), 28 * k), PELT if q == 1 else PALE)
        w.part = "nose"
        w.plate(tip + up * 176 * k + brow * 22 * k, up, self.x, (34 * k, 17 * k, 38 * k), W.BLUE)
        w.part = "jaw"
        g = W.unit(up * 0.86 - brow * 0.50)
        o = W.unit(-brow - g * (-brow @ g))
        for i in range(4):
            wd = (50 - 7 * i) * k
            for q in (-1, 1):
                w.plate(tip - brow * 34 * k + g * (14 + 29 * i) * k + self.x * q * wd * 0.27, W.unit(o + self.x * q * 0.7), g, (wd * 0.60, max(7, 13 * k), 26 * k), PALE)
        self.fur("head", skull, 6, 25, lambda s, f, i, q: PALE if abs(f) > 1.75 else PELT, long=1.4, along=-1)
        self.fur("ruff", neck, 11, 27, chest, long=1.6, along=-1, out=0.26, seed=2)
        self.fur("pelt", trunk, 17, 33, chest, long=1.7, along=-1, seed=3)
        for m in (-1, 1):
            fore = self.body([(m * 92, 520, 90), (m * 108, 330, 150), (m * 88, 170, 130), (m * 88, 34, 152)], [(0, 76), (0.4, 48), (0.7, 34), (1, 34)])
            self.fur("leg", fore, 13, 27, lambda s, f, i, q: PALE if s > 0.72 else PELT, long=1.45, seed=5 + m)
            haunch = self.body([(m * 120, 285, -300), (m * 172, 270, -170), (m * 176, 150, -60), (m * 150, 70, -20)], [(0, 100), (0.4, 122), (1, 52)])
            self.fur("leg", haunch, 9, 31, PELT, long=1.5, seed=8 + m)
            for px, pz in ((88, 160), (150, 10)):
                w.part = "paw"
                for t in range(2):
                    q = (t - 0.5) * 46
                    w.rod([self.p(m * px + q, 21, pz + L) for L in (4, 34, 64, 92)], 40 * k, 30 * k, 28 * k, PALE, normal=self.y, taper=lambda t: 1.05 - 0.25 * t)
        tail = self.body([(0, 80, -340), (150, 50, -400), (300, 48, -260), (330, 46, -40), (270, 44, 150)], [(0, 34), (0.4, 66), (0.8, 58), (1, 20)])
        self.fur("tail", tail, 16, 27, lambda s, f, i, q: W.BLUE if s > 0.88 else PALE if abs(f) > 2.1 else PELT, long=1.9, out=0.28, seed=12)
        return tip + up * 200 * k, up


def crag(w, o, y, wide, high, seed):
    """A rock in ledges: rings of broken slabs, each course set back from the one below."""
    rng = np.random.default_rng(seed)
    u, v = W.tangent_pair(y)
    w.part = "rock"
    course = 38
    n = int(high / course)
    ph = rng.uniform(0, 6.28, 3)
    for i in range(n):
        h = -course * (i + 0.5)
        r = wide * (0.52 + 0.48 * ((i + 1) / n) ** 0.7) + (14 if (i // 2) % 2 else 0)
        m = max(6, int(2 * math.pi * r / 78))
        for k in range(m):
            a = 2 * math.pi * (k + 0.5 * (i % 2)) / m
            rr = r * (1 + 0.13 * math.sin(3 * a + ph[0]) + 0.08 * math.sin(5 * a + ph[1]))
            d = u * math.cos(a) + v * math.sin(a)
            z = -u * math.sin(a) + v * math.cos(a)
            p = o + y * h + d * rr
            if np.linalg.norm(p) > 1128:
                continue
            w.plate(p, d, z, (34, 30, 2 * math.pi * rr / m * 0.86), W.BLUE if (i * 5 + k) % 11 == 0 else STONE)
            if i % 4 == 1 and k % 5 == 0:
                w.sow(p + d * 24, W.unit(d + y), W.LEDGE)
    for i, rr in enumerate((0.20, 0.42)):
        m = 6 + 5 * i
        for k in range(m):
            a = 2 * math.pi * (k + 0.3) / m
            d = u * math.cos(a) + v * math.sin(a)
            w.plate(o - y * 18 + d * wide * rr, y, d, (2 * math.pi * wide * rr / m * 0.84, 28, wide * 0.19), STONE)


def howler(w):
    """The near one, standing, as big as the floor: its back runs along under the core and its neck goes up beside it."""
    lo = lambda P, m=466.0, h=1116.0: np.array([hold(p, m, h) for p in P])

    def fur(part, body, rows, pane, dom, long=1.5, along=1, out=0.2, seed=1):
        w.part = part
        B.tufts(w, body, rows, pane, dom, along=along, out=out, long=long, thick=12, seed=seed)

    def chest(s, f, i, k):
        return PALE if abs(f) > 2.0 else W.BLUE if (i + 2 * k) % 10 == 0 else PELT
    trunk = B.Body(B.path(B.bezier([at(0, -560, -640), at(0, -660, -420), at(0, -690, 0), at(0, -640, 360), at(0, -500, 640)], 60)),
                   [(0, 96), (0.2, 138), (0.5, 122), (0.78, 160), (1, 124)], [(0, 90), (0.2, 128), (0.5, 122), (0.78, 170), (1, 140)], back=Y)
    neck = B.Body(B.path(B.bezier([at(0, -600, 520), at(0, -400, 690), at(0, -190, 740), at(0, 10, 720)], 40)), [(0, 150), (0.5, 128), (1, 92)], [(0, 168), (0.5, 134), (1, 92)], back=-Z)
    up = W.unit(at(0, 0.93, 0.36))
    brow = W.unit(at(0, 0.36, -0.93))
    c = at(0, 60, 712)
    skull = B.Body(B.path([c - up * 86, c + up * 24, c + up * 118], 20), [(0, 96), (0.5, 128), (1, 78)], [(0, 96), (0.5, 118), (1, 70)], back=brow)
    for m in (-1, 1):
        w.part = "eye"
        p, o = skull.at(0.74, m * 0.98, 6), skull.out(0.74, m * 0.98)
        w.rod([p + W.unit(up * 0.85 - brow * 0.3) * q + o * (8 - 0.010 * q * q) for q in (-40, -20, 0, 20, 40)], 17, 15, 19, W.BLUE, normal=o)      # shut
        w.part = "ear"
        r0 = skull.at(0.20, m * 0.78, 0)
        g = W.unit(-up * 0.72 + brow * 0.50 + X * m * 0.42)                # laid back
        n = W.unit(X * m + brow * 0.5)
        n = W.unit(n - g * (n @ g))
        b = np.cross(g, n)
        for i in range(6):
            wd = 104 * (1 - 0.155 * i)
            for q in (-1, 1):
                w.plate(r0 + g * (26 + 31 * i) + b * q * wd * 0.26, W.unit(n + b * q * 0.35), g, (wd * 0.48, 13, 28), W.BLUE if i == 5 else PELT if q > 0 else PALE)
    tip = c + up * 118
    w.part = "muzzle"
    for i in range(7):
        wd = 92 - 7 * i
        for q in range(5):
            a = (q - 2) * 0.62
            o = W.unit(brow * math.cos(a) + X * math.sin(a))
            w.plate(tip + up * (18 + 31 * i) + o * wd * 0.50 + brow * 14, o, up, (wd * 0.30, 15, 28), PELT if abs(q - 2) < 2 else PALE)
    w.part = "nose"
    w.plate(tip + up * 240 + brow * 30, up, X, (46, 26, 54), W.BLUE)
    w.part = "tooth"
    for m in (-1, 1):
        w.plate(tip + up * 182 + X * m * 22 - brow * 26, X, -brow, (13, 11, 40), W.BLUE)
    w.part = "jaw"
    g = W.unit(up * 0.80 - brow * 0.60)
    o = W.unit(-brow - g * (-brow @ g))
    for i in range(6):
        wd = 74 - 7 * i
        for q in (-1, 1):
            w.plate(tip - brow * 50 + g * (16 + 29 * i) + X * q * wd * 0.27, W.unit(o + X * q * 0.7), g, (wd * 0.50, 14, 26), PALE)
    fur("head", skull, 7, 30, lambda s, f, i, k: PALE if abs(f) > 1.75 else PELT, long=1.4, along=-1, out=0.14)
    fur("ruff", neck, 13, 32, chest, long=1.7, along=-1, out=0.26, seed=2)
    fur("pelt", trunk, 24, 36, chest, long=1.6, along=-1, out=0.16, seed=3)
    mark = lambda s, f, i, k: PALE if s > 0.70 else PELT
    for m, fz, hz in ((1, 480, -560), (-1, 330, -420)):
        fore = B.Body(B.path(lo(B.bezier([at(m * 105, -600, 470), at(m * 135, -760, 440), at(m * 125, -880, fz), at(m * 120, -985, fz + 10)], 40))), [(0, 104), (0.35, 62), (0.7, 42), (1, 40)])
        fur("leg", fore, 13, 30, mark, long=1.5, seed=5 + m)
        hind = B.Body(B.path(lo(B.bezier([at(m * 100, -590, -520), at(m * 160, -720, hz + 160), at(m * 140, -830, hz - 90), at(m * 130, -960, hz)], 40))), [(0, 126), (0.35, 92), (0.65, 46), (1, 40)])
        fur("leg", hind, 14, 32, mark, long=1.5, seed=8 + m)
        for z0, y0 in ((fz + 10, -1000), (hz, -975)):
            w.part = "paw"
            for t in range(4):
                q = (t - 1.5) * 30
                w.rod([hold(at(m * 122 + q, y0 - 8, z0 + L), 466, 1112) for L in (0, 36, 72, 108)], 27, 34, 31, PALE, normal=Y, taper=lambda t: 1.08 - 0.3 * t)
    tail = B.Body(B.path(lo(B.bezier([at(0, -540, -660), at(30, -430, -860), at(60, -640, -900), at(80, -800, -720)], 40), h=1040)), [(0, 42), (0.4, 88), (0.8, 74), (1, 22)])
    fur("tail", tail, 15, 32, lambda s, f, i, k: W.BLUE if s > 0.88 else PALE if abs(f) > 2.1 else PELT, long=1.8, out=0.26, seed=12)
    for s in (0.3, 0.6):
        w.sow(trunk.at(s, 0, 16), trunk.out(s, 0), W.CLIMB)
    return tip + up * 262, up


def pack(w):
    mouth, up = howler(w)
    # the call: rings that open and thin as they go up past the core
    w.part = "call"
    axis = B.bezier([mouth, mouth + up * 220, at(0, 860, 420), at(0, 960, -120), at(0, 640, -720), at(0, 120, -950)], 90)
    walk = W.resample(axis, 66)
    for i in range(1, len(walk) - 1):
        t = i / len(walk)
        g = W.unit(walk[i + 1] - walk[i - 1])
        r = 34 + 185 * t ** 0.8
        n = max(8, int(2 * math.pi * r / 44))
        u, v = W.tangent_pair(g)
        for k in range(n):
            a = 2 * math.pi * k / n
            p = walk[i] + (u * math.cos(a) + v * math.sin(a)) * r
            if 470 < np.linalg.norm(p) < 1130:
                w.plate(p, u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a), (15, 10, 2 * math.pi * r / n * (0.86 - 0.35 * t)), W.BLUE if i % 4 == 0 else PALE)
    # the ones who answer, small with distance, on ridges round the wall
    for k, (dx, dy, dz, size) in enumerate(((-0.80, -0.10, -0.56, 0.36), (-0.74, 0.16, 0.64, 0.30), (-0.96, -0.30, 0.10, 0.40))):
        d = W.unit(at(dx, dy, dz))
        y = W.unit(Y * 0.94 - d * 0.34)
        o = d * 1000 - y * 90
        z = -d - y * (-d @ y)
        z = W.unit(z)
        x = np.cross(y, z)
        m2, up2 = Wolf(w, o, x, y, z, size, 0.72).draw()
        crag(w, o - y * 4, y, 175, 260, 5 + k)
        w.part = "call"
        for i in range(5):
            r = 20 + 13 * i
            p0 = m2 + up2 * (24 + 40 * i)
            if np.linalg.norm(p0) < 1090:
                w.ring(p0, up2, r, 12, 9, 8 + 2 * i, PALE)


def ground(w):
    """Snow, blown into long low ribs, all lying the same way."""
    rm = D.Room(w)
    w.part = "snow"
    c = -Y
    n = 0
    for i in range(-9, 10):
        for k in range(-24, 25):
            a, b = i * 0.118, k * 0.053
            wave = 0.05 * math.sin(3.1 * b + 1.7 * i) + 0.03 * math.sin(7 * b)
            d = W.unit(c + X * math.tan(max(-1.2, min(1.2, a + wave))) + Z * math.tan(max(-1.2, min(1.2, b))))
            if d @ c < 0.42:
                continue
            p = d * (1136 - 16 * math.sin(2.2 * b + i))
            if not rm.free(p, 32, 4):
                continue
            z = W.unit(Z + X * (0.05 * 3.1 * math.cos(3.1 * b + 1.7 * i)) - d * (Z @ d))
            z = W.unit(z - d * (z @ d))
            side = np.cross(z, d)
            w.plate(p, W.unit(-d * 0.9 + side * 0.44), z, (62, 11, 54), W.BLUE if i % 3 == 0 else PALE)
            if n % 40 == 0:
                w.sow(p - d * 20, -d, W.CLIMB)
            n += 1


def build(w):
    pack(w)
    ground(w)
    B.first(w, "eye", "nose", "tooth", "muzzle", "jaw", "ear", "paw", "head")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 3, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(1085, -120, 60).tolist(), "target": at(0, -110, -60).tolist(), "fov": 100},
    "head": {"pos": at(560, 200, 960).tolist(), "target": at(0, 120, 660).tolist(), "fov": 90},
    "answer": {"pos": at(700, 300, 200).tolist(), "target": at(-800, -100, 0).tolist(), "fov": 100},
    "call": {"pos": at(-760, 620, 420).tolist(), "target": at(0, 160, -160).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Snowdrop", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BeardLichen", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Conifer", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wolf", "Time"), ("Stag", "Mass"), ("BarnOwl", "Charge"), ("Hare", "Space"))]
HIVES = []
