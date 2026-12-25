"""Six lotus flowers standing out of a drowned pond: pads at three heights round every stalk, and the pond's floor below.

The flowers are plants (Lotus, Tools/Build/author_drawn_flora_assets.py), a wide one with a small one in its bowl. The
world laid here is the plant's other parts: stalks, notched pads, a seed pod between each three flowers, and buds. Every stalk that breaks the
water sends out rings, and where two sets of rings meet they stop; duckweed and fallen petals ride on them.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "lotus"
SEED = 21
PARTS = {"nucleus": "Bud", "membrane": "Roots", "cytoplasm": ("Leaf", "streams"), "sky": "Starfield"}
NAME = "Lotus"
DESCRIPTION = "Six lotus flowers, each open as wide as your turn. Climb past the pads, drop into the bowl and slip out between two petals. The flowers that stand on the seed pods sting."
ORIGIN = {
    "maker": "a living plant (Garrett, 2026-12-23): each petal is one shoot, and its blade opens in pairs as it climbs",
    "today": "the Lotus species grows the flowers at this cell's PlantScale; stalks, pads and pods are laid by the world",
    "needs": "a plant that grows more than one kind of part, so the pads and the pod come from the flower's own crystal",
}
CORNERS = [np.array(v, float) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1))]
FLOWER = 690.0


class Seat:
    def __init__(self, at, axis, spin=0.0):
        u, v = W.tangent_pair(axis)
        self.o, self.z = np.asarray(at, float), W.unit(axis)
        self.x = u * math.cos(spin) + v * math.sin(spin)
        self.y = np.cross(self.z, self.x)

    def out(self, a):
        return self.x * math.cos(a) + self.y * math.sin(a)

    def at(self, r, a, z=0.0):
        return self.o + self.out(a) * r + self.z * z


def pad(w, s, R, dom):
    """A round pad: ribs from its heart, panes between them that widen in steps, a turned-up rim, and the notch."""
    w.part = "pad"
    ribs = 15
    for k in range(1, ribs):                    # the notch is where rib 0 would be
        a = k * math.tau / ribs
        w.rod([s.at(r, a, -5 + 0.0011 * r * r) for r in np.linspace(12, R * 0.97, 7)], 5, 6, R / 6, W.BLUE, normal=s.z,
              taper=lambda t: 1.2 - 0.5 * t)
    r = 30.0
    while r < R:
        deep = 21 + r * 0.05
        for k in range(ribs):
            if k in (0, ribs - 1):
                continue
            n = 1 if r < 75 else 2
            for j in range(n):
                a = (k + (j + 0.5) / n) * math.tau / ribs
                wide = r * math.tau / ribs / n * 0.80 - 3
                if wide < 5:
                    continue
                lean = 0.0022 * r
                w.plate(s.at(r, a, 0.0011 * r * r), W.unit(s.z - s.out(a) * lean), W.unit(s.out(a) + s.z * lean),
                        (wide, 2.4, deep * 0.84), dom)
        r += deep
    for k in range(3, 42):                      # the rim stands up
        a = k * math.tau / 44
        w.plate(s.at(r - 4, a, 0.0011 * r * r + 9), s.out(a), s.z, (r * math.tau / 44 * 0.8, 2.4, 17), W.BLUE if k % 4 == 0 else dom)


def flower_seat(w, d, i):
    dom = W.TEAMS[i % 3]
    s = Seat(d * 420, d, i * 0.9)
    bow = lambda t: s.at(34 * math.sin(math.pi * t), 1.0, (FLOWER - 14 - 420) * t)
    w.part = "stalk"
    w.rod([bow(t) for t in np.linspace(0, 1, 24)], 15, 15, 17, W.BLUE, normal=s.x, taper=lambda t: 1.2 - 0.35 * t)
    w.sow(d * FLOWER, d, W.WATER)
    w.sow(d * (FLOWER + 6), d, W.BASKET)
    for k, (h, R, far) in enumerate(((92, 104, 190), (150, 84, 232), (40, 92, 262))):
        a = k * math.tau / 3 + i
        c = s.at(far, a, h)
        up = W.unit(c * 0.6 + d * 300 + s.out(a) * 40 * (k - 1))
        p = Seat(c, up, a + 2.2)
        pad(w, p, R, dom if k != 1 else W.TEAMS[(i + 1) % 3])
        w.part = "stem"
        foot = W.unit(c - d * 30) * 418
        w.rod([foot + (c - up * 16 - foot) * t + s.out(a + 1.5) * 24 * math.sin(math.pi * t) for t in np.linspace(0, 1, 12)],
              7, 7, 15, W.BLUE)
        w.sow(p.at(R * 0.5, 2.4, 10), up, W.BED)
        w.sow(p.at(R * 0.62, 4.4, 12), up, W.BED)
        w.sow(p.at(R * 0.4, 1.0, -9), -up, W.LEDGE)


def pod(w, d, i):
    """The seed head after the petals fall: a cone that opens to a flat face with a seed in every hole."""
    dom = W.TEAMS[i % 3]
    s = Seat(d * 420, d, i)
    H, R = 300, 66
    w.part = "pod"
    w.rod([s.at(26 * math.sin(math.pi * t), 2.0, (H - 96) * t) for t in np.linspace(0, 1, 18)], 11, 11, 14, W.BLUE, taper=lambda t: 1.3 - 0.4 * t)
    for row in range(6):
        t = row / 5
        r = 14 + (R - 14) * t ** 0.8
        n = max(8, int(r * math.tau / 24))
        for k in range(n):
            a = (k + row * 0.5) * math.tau / n
            w.plate(s.at(r, a, H - 92 + 88 * t), W.unit(s.out(a) - s.z * 0.55), W.unit(s.z + s.out(a) * 0.55),
                    (r * math.tau / n * 0.82, 3, 15.5), W.BLUE if row == 5 and k % 2 else dom)
    for k in range(19):                         # the seeds, each in its ring
        r, a = 14.5 * math.sqrt(k), k * W.GOLDEN
        w.ring(s.at(r, a, H + 2), s.z, 5.4, 2.2, 3, 6, dom)
        w.add(s.at(r, a, H + 6), W.frame(s.z, s.x), (4.4, 4.4, 8), W.BLUE)
    w.sow(s.at(0, 0, H + 14), d, W.CLIMB)


def petal(w, at, up, go, size, dom):
    """A dropped petal, cupped like a boat: a spine and three pairs of panes."""
    side = np.cross(up, go)
    w.part = "petal"
    for j in range(5):
        s = (j - 2) / 2.3
        wide = size * 0.36 * math.cos(s * 1.15)
        c = at + go * size * 0.62 * s + up * size * 0.30 * s * s
        n = W.unit(up - go * 0.55 * s)
        for m in (-1, 1):
            w.plate(c + side * m * wide * 0.54 + up * wide * 0.16, W.unit(n - side * m * 0.34), W.unit(go + up * 0.55 * s), (wide, 2.4, size * 0.24),
                    W.BLUE if j == 4 else dom)


def water(w, rng):
    """Rings on the pond from every stalk, each as far as the next stalk's rings; then what floats on it."""
    room = D.Room(w)
    feet = CORNERS + [W.unit([a, b, c]) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    F = np.array(feet)
    for i, d in enumerate(feet):
        u, v = W.tangent_pair(d)
        w.part = "ring"
        for j, lat in enumerate((0.11, 0.17, 0.235, 0.305, 0.38, 0.46, 0.545)):
            n = int(math.tau * math.sin(lat) * 432 / (27 + j))
            for k in range(n):
                a = (k + 0.5 * (j % 2)) * math.tau / n
                o = u * math.cos(a) + v * math.sin(a)
                q = d * math.cos(lat) + o * math.sin(lat)
                if (F @ q).argmax() != i or not room.free(q * 436, 7, 10):
                    continue
                out = W.unit(o - q * float(o @ q))
                w.plate(q * (431 + 7 * (1 - j / 9)), W.unit(q + out * 0.75), np.cross(q, out), (15 - j, 3, (27 + j) * 0.82), W.TEAMS[i % 3] if j == 2 else W.BLUE)
    room.see()
    for k, d in enumerate(D.scatter(rng, 300, 0.095, tries=6000)):      # duckweed: three leaves and a root
        if not room.free(d * 450, 11, 24):
            continue
        u, v = W.tangent_pair(d)
        w.part = "duckweed"
        size = 13 + 9 * rng.random()
        for m in range(3):
            a = k + m * math.tau / 3
            o = u * math.cos(a) + v * math.sin(a)
            w.plate(d * 452 + o * size * 0.66, W.unit(d - o * 0.12), o, (size * 0.8, 2.6, size), W.TEAMS[k % 3])
        w.rod([d * 450, d * 432], 2.4, 2.4, 9, W.BLUE)
    room.see()
    n = 0
    fall = D.wander(5, 1.2)
    for _ in range(900):
        d = W.unit(rng.normal(size=3))
        size = 42 + 44 * rng.random() ** 1.5
        p = d * rng.uniform(500, 1120)
        if n < 130 and room.free(p, size * 0.6 + 14):
            up = W.unit(d + 0.8 * rng.normal(size=3) * 0.6)
            go = fall(d)
            petal(w, p, up, W.unit(go - up * float(go @ up)), size, W.TEAMS[n % 3])
            room.see()
            n += 1


def build(w):
    for i, d in enumerate(CORNERS):
        flower_seat(w, d, i)
    cube = [W.unit([a, b, c]) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    for i, d in enumerate(cube):
        pod(w, d, i)
    water(w, np.random.default_rng(SEED))


SHOTS = {
    "whole": {"azimuth": 32, "elevation": 22, "radius": 1010, "distance": 0.76, "centreOrigin": True, "fov": 48},
    "flower": {"pos": [1120, 420, 380], "target": [760, 0, 0], "fov": 62},
    "pads": {"pos": [620, 330, 420], "target": [540, 60, -60], "fov": 80},
    "water": {"pos": [360, 330, 260], "target": [60, 330, -330], "fov": 84},
    "bowl": {"pos": [1010, 60, 60], "target": [650, -20, -20], "fov": 84},
}
FLORA = [
    {"species": "Lotus", "element": "Time", "count": 6, "cap": 6, "sites": W.WATER, "scale": 7.4},
    {"species": "Lotus", "element": "Space", "count": 6, "cap": 6, "sites": W.BASKET, "scale": 1.9},
    {"species": "Lotus", "element": "Charge", "count": 8, "cap": 8, "sites": W.CLIMB, "scale": 3.4},
    {"species": "Saxifrage", "element": "Space", "count": 12, "cap": 16, "sites": W.BED, "scale": 1.8},
    {"species": "Rosette", "element": "Mass", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.2},
    {"species": "Tendril", "element": "Space", "count": 12, "cap": 16, "sites": W.LEDGE, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Dragonfly", "Space"), ("Heron", "Time"), ("Rootvole", "Mass"), ("Wisp", "Time"), ("Salp", "Space"))]
HIVES = [("Bee Hive", "Time")]
