"""A wild bees' nest with no floor: four stands of comb round the core, with a dance floor between every two.

A stand is three parallel combs, one of each team, a flying lane apart: the bee's own spacing, grown to a vessel's. A
comb is a waved, lobed sheet of open six-sided cells, deep at its heart and shallow at its rim, that a pilot can see
through; a window is left at the heart to thread, honey stands round it (a shielded prism is an octahedron: a drop), and
the comb's shoulder is capped. Between each two stands hangs a waggle dance: the figure of eight a bee walks to tell the
nest where the flowers are, as a closed line to skim. The flowers grow from the capped cells and along the rims.
Below the nest is the meadow it was made from, flower by flower, and the air between is full of pollen.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "combwild"
SEED = 67
PARTS = {"nucleus": "Itsaiddonotopen", "membrane": "Alittleoffthetop", "cytoplasm": ("Longshipweather", "clumps"), "sky": "Wildflowers"}
NAME = "Combwild"
DESCRIPTION = "A wild bees' nest with no floor. Fly the lanes between the combs, thread their windows, and skim the dance that tells the bees where the flowers are."
ORIGIN = {
    "maker": "bees, over many seasons, laying comb from the mass they bring home",
    "today": "a Bee Hive builds a hexagonal comb cell by cell in all three teams' colours (ECOSYSTEM 66), 57 cells at most",
    "needs": "a hive with no last cell, that starts a new sheet one lane away when the old one is full",
}
HEX = 31.0               # a cell's side
LANE = 178.0             # between two combs of a stand
TETRA = W.unit(np.array([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)], float))


class Comb:
    """One sheet: plane coordinates (x across, y away from the core) to the world."""

    def __init__(self, w, at, across, offset, wide, tall, lift, turn, dom):
        self.w, self.at, self.across, self.dom, self.turn = w, at, across, dom, turn
        self.face = np.cross(at, across)
        self.centre = at * (795.0 + lift) + self.face * offset
        self.wide, self.tall, self.offset = wide, tall, offset

    def lay(self, x, y, z=0.0):
        def surface(x, y):
            wave = 34 * math.sin(x / 135.0 + self.turn) * math.cos(y / 210.0) + 20 * math.sin(y / 105.0 + self.turn * 2)
            r = self.centre + self.at * y + self.face * wave
            s = x / 820.0                                    # the sheet follows the core round
            return r * math.cos(s) + self.across * (np.linalg.norm(r) * math.sin(s))
        p = surface(x, y)
        n = W.unit(np.cross(surface(x + 1, y) - p, surface(x, y + 1) - p))
        n = n if n @ self.face > 0 else -n
        return p + n * z, n

    def rim(self, x, y):
        a = math.atan2(y / self.tall, x / self.wide)
        lobe = 1 + 0.09 * math.cos(3 * a + self.turn) + 0.08 * math.cos(5 * a - self.turn)
        return math.hypot(x / self.wide, y / self.tall) / lobe

    def build(self):
        w, apothem = self.w, HEX * math.sqrt(3) / 2
        cells = {}
        for q in range(-14, 15):
            for r in range(-14, 15):
                x, y = HEX * 1.5 * q, HEX * math.sqrt(3) * (r + q / 2)
                if self.rim(x, y) < 1 and math.hypot(x, y) > 70:
                    cells[q, r] = (x, y, self.rim(x, y))
        depth = lambda f: 50 - 30 * f ** 2
        sides = [((1, 0), 30), ((0, 1), 90), ((-1, 1), 150), ((-1, 0), 210), ((0, -1), 270), ((1, -1), 330)]
        w.part = "wall"
        for (q, r), (x, y, f) in cells.items():
            for i, ((dq, dr), deg) in enumerate(sides):
                edge = (q + dq, r + dr) not in cells
                if i >= 3 and not edge:
                    continue
                c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
                mx, my = x + c * apothem, y + s * apothem
                p, n = self.lay(mx, my)
                t = W.unit(self.lay(mx - s, my + c)[0] - self.lay(mx + s, my - c)[0])
                heart = edge and f < 0.6
                w.plate(p, np.cross(n, t), t, (depth(f) + (12 if heart else 0), 3.0 if edge else 1.2, HEX * 0.86),
                        W.BLUE if heart else self.dom)
        order = sorted(cells.items(), key=lambda c: c[1][2])
        for k, ((q, r), (x, y, f)) in enumerate(order):
            p, n = self.lay(x, y)
            e = W.unit(self.lay(x + 1, y)[0] - self.lay(x - 1, y)[0])
            g = np.cross(n, e)
            if k < 12:
                w.part = "honey"
                w.add(p, W.frame(n, e), (9.5, 9.5, 9.5), W.BLUE, W.SHIELDED)
                continue
            shoulder = 0.5 + 0.5 * math.sin(2.2 * math.atan2(y, x) + self.turn * 3)
            if f > 0.50 and shoulder > 0.62:
                # a cap is a six-sided lid cut in three strips: the middle one corner to corner
                w.part = "cap"
                z = (depth(f) / 2 + 1.2) * (1 if (q + r) % 2 else -1)
                top, n = self.lay(x, y, z)
                for m in (-1, 0, 1):
                    w.plate(top + g * m * HEX * 0.52, n, e, (HEX * 0.46, 1.6, HEX * (1.62 if m == 0 else 1.10)),
                            self.dom if m else W.BLUE)
                w.sow(top + n * math.copysign(3, z), n * math.copysign(1, z), W.BED)
            elif f > 0.4 and (q - r) % 3 == 0:
                w.sow(p, n if (q + r) % 2 else -n, W.BASKET)
        for (q, r), (x, y, f) in cells.items():
            if f > 0.84 and (q + r) % 2:
                p, _n = self.lay(x * 1.10, y * 1.09)
                q0 = self.lay(x, y)[0]
                w.sow(p, p - q0, W.LEDGE if y > -40 else W.WATER)
        # honey running from the inner lobe, drop by drop, curling round the core
        w.part = "drip"
        low = sorted((c for c in cells.values() if c[1] < -0.5 * self.tall), key=lambda c: c[1] + 0.2 * abs(c[0]))[:3]
        for i, (x, y, f) in enumerate(low):
            p, _n = self.lay(x, y - HEX * 1.3)
            d, pts = -self.at, [p]
            swing = np.cross(self.at, self.face) * (1 if i % 2 else -1) + self.face * math.copysign(0.5, self.offset or 1)
            for s in range(24):
                d = W.unit(d + swing * 0.07 + W.unit(p) * max(0.0, (575 - np.linalg.norm(p)) / 460))
                p = p + d * 15
                pts.append(p)
            for j in range(1, len(pts) - 1):
                b = 1.0 + 1.1 * abs(math.sin(j * 0.55 + i)) ** 2
                w.add(pts[j], W.frame(pts[j + 1] - pts[j - 1]), (3.6 * b, 3.6 * b, 10), W.BLUE)


def dance(w, at, along, dom, size=150.0):
    """The waggle dance: a straight run of side-to-side steps, and the two loops walked back from it."""
    side = np.cross(at, along)
    c = at * 815.0
    dome = lambda x, y: W.unit(c + along * x + side * y) * (815.0 + 18 * math.cos(x / 60))
    w.part = "dance"
    for i in range(23):
        s = (i - 11) * 11.5
        p = dome(s, 9 * (1 if i % 2 else -1))
        w.plate(p, W.unit(p), W.unit(along + side * (0.9 if i % 2 else -0.9)), (6, 4, 15), W.BLUE)
    for m in (-1, 1):
        pts = [dome(size * 1.0 * math.cos(a), m * (30 + size * 0.95 * math.sin(a))) for a in np.linspace(0.10, math.pi - 0.10, 60)]
        w.rod(pts, 9, 4, 17, dom, normal=lambda p: W.unit(p), fill=0.84)
        w.sow(dome(0, m * size * 0.55), at, W.CLIMB)
        w.sow(dome(0, m * size * 0.55) - at * 6, -at, W.CLIMB)


def blossom(w, d, lean, size, petals, dom, heart, tall):
    """A meadow flower on its stalk: petals of two plates that open like a dish, round a small raised heart."""
    up = W.unit(d + lean * 0.32)
    c = d * (431 + tall) + lean * tall * 0.2
    w.part = "stalk"
    w.rod([d * 430, d * (430 + tall * 0.55) + lean * tall * 0.03, c - up * 3], 3.6, 3.6, max(9.0, tall / 3), W.BLUE)
    u, v = W.tangent_pair(up)
    w.part = "petal"
    for k in range(petals):
        a = k * math.tau / petals + size
        o = u * math.cos(a) + v * math.sin(a)
        wide = size * math.tau / petals
        if size > 22:
            w.plate(c + o * size * 0.52 + up * size * 0.05, W.unit(up - o * 0.22), W.unit(o + up * 0.22), (wide * 0.46, 2.4, size * 0.46), dom)
        w.plate(c + o * size * 0.94 + up * size * 0.22, W.unit(up - o * 0.55), W.unit(o + up * 0.55), (wide * 0.62, 2.4, size * 0.40), dom)
    w.part = "heart"
    for k in range(3):
        a = k * math.tau / 3
        o = u * math.cos(a) + v * math.sin(a)
        w.plate(c + o * size * 0.13 + up * size * 0.14, W.unit(o + up), W.unit(up - o), (size * 0.2, 2.6, size * 0.24), heart)


def pollen(w, at, size, dom, rng):
    """A grain: twelve spines round a ball of six plates."""
    x = W.unit(rng.normal(size=3))
    y = W.unit(np.cross(x, rng.normal(size=3)))
    z = np.cross(x, y)
    w.part = "pollen"
    for a, b in ((x, y), (y, z), (z, x)):
        for m in (-1, 1):
            w.plate(at + a * m * size * 0.5, a, b, (size * 0.62, 3, size * 0.62), dom)
            w.add(at + W.unit(a * m + b * 0.9) * size * 1.02, W.frame(W.unit(a * m + b * 0.9)), (3, 3, size * 0.42), W.BLUE)


def meadow(w, rng):
    room = D.Room(w)
    breeze, kind = D.wander(14, 1.3), D.wander(27, 1.9)
    for k, d in enumerate(D.scatter(rng, 300, 0.100, tries=12000)):
        t = int(3 * (0.5 + 0.499 * kind(d)[1]))
        size, petals = ((25, 5), (31, 7), (27, 6))[t]
        size *= 0.75 + 0.6 * rng.random()
        tall = 16 + 46 * rng.random() ** 2
        if room.free(d * (436 + tall), size + 6, 26):
            blossom(w, d, breeze(d), size, petals, W.TEAMS[t] if k % 4 == 0 else W.BLUE, W.TEAMS[(t + 1) % 3] if k % 4 == 0 else W.TEAMS[t], tall)
    room.see()
    n = 0
    for _ in range(700):
        p = W.unit(rng.normal(size=3)) * rng.uniform(530, 1130)
        size = 9 + 13 * rng.random() ** 2
        if n < 66 and room.free(p, size * 1.4 + 14):
            pollen(w, p, size, W.TEAMS[n % 3], rng)
            room.see()
            n += 1


def build(w):
    for i, at in enumerate(TETRA):
        u, v = W.tangent_pair(at)
        spin = 0.5 + i * 2.39996
        across = u * math.cos(spin) + v * math.sin(spin)
        for k in (0, -1, 1):
            Comb(w, at, across, k * LANE, 305 if k == 0 else 235, 292 if k == 0 else 225, 0 if k == 0 else 28 * k,
                 i * 1.7 + k * 0.9, W.TEAMS[(i + k) % 3]).build()
    n = 0
    for i in range(4):
        for j in range(i + 1, 4):
            at = W.unit(TETRA[i] + TETRA[j])
            along = W.unit(np.cross(at, TETRA[i] - TETRA[j]) + 0.5 * W.unit(TETRA[i] - TETRA[j]))
            dance(w, at, along, W.TEAMS[n % 3])
            n += 1
    meadow(w, np.random.default_rng(SEED))


SHOTS = {
    "whole": {"azimuth": 38, "elevation": 24, "radius": 1010, "distance": 0.92, "centreOrigin": True, "fov": 48},
    "stand": {"pos": [1150, 260, 420], "target": [420, 480, 440], "fov": 62},
    "lane": {"pos": [980, -960, -300], "target": [460, -430, -520], "fov": 66},
    "dance": {"pos": [1110, 90, 330], "target": [760, 0, 0], "fov": 70},
    "near": {"pos": [560, 870, 250], "target": [430, 480, 520], "fov": 74},
    "meadow": {"pos": [-380, 60, 400], "target": [-420, 40, -300], "fov": 84},
    "lane_in": {"pos": [350, 700, 760], "target": [560, 330, 420], "fov": 84},
}

FLORA = [
    {"species": "Rosette", "element": "Mass", "count": 18, "cap": 28, "sites": W.BED, "scale": 1.7},
    {"species": "Saxifrage", "element": "Time", "count": 20, "cap": 30, "sites": W.BED, "scale": 2.2},
    {"species": "MossCampion", "element": "Charge", "count": 18, "cap": 26, "sites": W.BED, "scale": 2.4},
    {"species": "Lantern", "element": "Time", "count": 14, "cap": 22, "sites": W.BED, "scale": 1.4},
    {"species": "Frond", "element": "Time", "count": 6, "cap": 8, "sites": W.CLIMB, "scale": 1.0},
    {"species": "Spire", "element": "Space", "count": 10, "cap": 16, "sites": W.LEDGE, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 1.8},
    {"species": "BeardLichen", "element": "Time", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Beetle", "Mass"), ("Weaver", "Space"), ("Swift", "Time"), ("Tern", "Charge"), ("Heron", "Space"))]
HIVES = [("Bee Hive", "Time"), ("Bee Hive", "Charge")]
