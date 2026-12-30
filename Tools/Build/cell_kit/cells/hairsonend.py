"""Goosebumps, from under the skin: hairs leaning in their pockets, a small muscle pulling each one up, and the skin rising round it in a hill.

The muscle is there to fluff up a coat. We have not had the coat for a long time.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "hairsonend"
SEED = 1873
NAME = "Somebody Walked Over It"
DESCRIPTION = "It was a door, or a note in a song, or somebody has just walked over the place where you will be buried. Nobody knows. But every hair on your arm has stood up. The core is the root of one of them. There is a tiny muscle tied to the side of it, and it has pulled, and up came the hair, and up came the skin round it in a little hill. All the others have done the same. It was meant to make you look bigger, when you had fur. You have not had any for quite some time. Go up beside the hair, out over the hill, and look at them all, standing up. It is very sweet. They are trying to help."
ORIGIN = {
    "maker": "a muscle as long as an eyelash is wide, which nobody has told",
    "today": "it was only the wind",
    "needs": "a road that climbs out of the skin along a hair",
}
MUSCLE, SKIN, HAIR = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
X = np.array([1.0, 0.0, 0.0])
Z = np.array([0.0, 0.0, 1.0])
MAIN = W.unit([0.16, 0.98, -0.10])


def ok(p, lo=446, hi=1130):
    return lo < np.linalg.norm(p) < hi


HILLS = [(0.0, 0.0)] + [(560 * math.cos(a), 560 * math.sin(a)) for a in np.arange(6) * math.pi / 3 + 0.35] + [(930 * math.cos(a), 930 * math.sin(a)) for a in np.arange(13) * math.tau / 13]


def ground(x, z):
    """The height of the skin: flat, with a round hill at every hair."""
    y = 470.0
    for i, (a, b) in enumerate(HILLS):
        q = math.hypot(x - a, z - b)
        y += (150 if i == 0 else 135) * math.exp(-(q / 150) ** 2)
    return y - 0.00052 * (x * x + z * z)


def skin(w):
    """The top of the skin in hexagon patches, then the layer under it in low waves, and a cut face towards the first view."""
    for i in range(-17, 18):
        for j in range(-17, 18):
            x, z = i * 62.0 + (j % 2) * 31, j * 55.0
            if z > 330 and abs(x) < 620 or min(math.hypot(x - a, z - b) for a, b in HILLS) < 52:
                continue
            y = ground(x, z)
            p = np.array([x, y, z])
            if not ok(p):
                continue
            e = 8.0
            n = W.unit([-(ground(x + e, z) - ground(x - e, z)) / 2 / e, 1.0, -(ground(x, z + e) - ground(x, z - e)) / 2 / e])
            u = W.unit(X - n * float(X @ n))
            top = any(math.hypot(x - a, z - b) < 118 for a, b in HILLS)
            w.part = "skin"
            w.plate(p, n, u, (49, 8, 58), W.BLUE if top else SKIN)
            if (i + j) % 3 == 0 and ok(p - UP * 74):
                w.part = "under"
                w.plate(p - UP * 74, n, u, (46, 8, 54), SKIN if (i * 3 + j) % 7 else W.BLUE)


def strand(w, foot, d, long, r0, r1, bend, colour, sides, step, part):
    """A hair with scales: rings of plates that overlap like roof tiles, thinner to the tip."""
    p = np.array(foot, float)
    g = W.unit(d)
    n = int(long / step)
    for i in range(n):
        t = i / n
        r = r0 + (r1 - r0) * t
        u, v = W.tangent_pair(g)
        for j in range(sides):
            a = math.tau * (j + 0.5 * (i % 2)) / sides
            o = u * math.cos(a) + v * math.sin(a)
            q = p + o * r
            if ok(q):
                w.part = part
                w.plate(q, W.unit(o + g * 0.22), g, (math.tau * r / sides * 0.9, 9 if r > 20 else 7, step * 0.92), W.BLUE if i % 6 == 5 else colour)
        p = p + g * step
        g = W.unit(g + np.asarray(bend) * step)
    return p


def follicle(w):
    """The pocket round the core: three cups, open towards the first view, and the root sheath running up to the skin."""
    for q, (R, c) in enumerate(((520, W.BLUE), (600, HAIR), (690, SKIN))):
        count = int(4 * math.pi * R * R / 78 ** 2 * 0.86)
        for k, d in enumerate(W.fibonacci(count)):
            up = float(d @ MAIN)
            if up > 0.35 or d[2] > 0.10 + 0.13 * (2 - q) or (q < 2 and up > 0.2):
                continue
            u, v = W.tangent_pair(d)
            f = k * 2.39996
            w.part = "cup"
            w.plate(d * R, d, u * math.cos(f) + v * math.sin(f), (62, 8, 62), W.BLUE if k % 9 == 0 else c)
    for i in range(3):                                                       # vessels coming in under it
        a = 0.7 + i * 1.0
        prev = None
        for t in np.linspace(0, 1, 34):
            c = np.array([math.cos(a) * 300 * (1 - t) + 90 * math.sin(5 * t + i), -1080 + 330 * t, -math.sin(a) * 260 + 200 * t])
            if prev is not None and ok((c + prev) / 2, 470):
                g = W.unit(c - prev)
                w.part = "vessel"
                for e in range(4):
                    u, v = W.tangent_pair(g)
                    o = u * math.cos(math.tau * e / 4) + v * math.sin(math.tau * e / 4)
                    w.plate((c + prev) / 2 + o * 19, o, g, (27, 8, np.linalg.norm(c - prev) * 0.93), SKIN if i % 2 else MUSCLE)
            prev = c


def muscle(w):
    """The muscle: a sheaf of twelve fibres from the side of the pocket up to the skin, fat in the middle, banded, pulling."""
    a, b = np.array([600.0, -250.0, 60.0]), np.array([850.0, 130.0, 60.0])
    a2 = np.array([470.0, -420.0, 60.0])
    for k in range(19):
        f, r = k * 2.39996, 26 * math.sqrt(k)
        last = None
        for i in range(27):
            t = i / 26
            c = a2 * (1 - t) ** 2 + 2 * a * 1.22 * t * (1 - t) + b * t * t
            g = W.unit(2 * (1 - t) * (a * 1.22 - a2) + 2 * t * (b - a * 1.22))
            u = W.unit(np.cross(g, Z))
            swell = 0.45 + 0.75 * math.sin(math.pi * t)
            q = c + (u * math.cos(f) + Z * math.sin(f)) * r * swell
            if last is not None:
                p, d = (q + last) / 2, q - last
                if ok(p):
                    gg = W.unit(d)
                    o = u * math.cos(f) + Z * math.sin(f)
                    w.part = "muscle"
                    w.plate(p, W.unit(o - gg * float(o @ gg)), gg, (36 * swell + 6, 15, np.linalg.norm(d) * 0.92), W.BLUE if i % 4 == 0 else MUSCLE)
            last = q


def build(w):
    strand(w, MAIN * 452, MAIN, 640, 118, 70, (0.0, 0.0, 0.0), HAIR, 12, 46, "hair")
    muscle(w)
    follicle(w)
    skin(w)
    rng = np.random.default_rng(SEED)
    for i, (x, z) in enumerate(HILLS[1:]):
        if z > 330 and abs(x) < 620:
            continue
        y = ground(x, z)
        strand(w, (x, y - 90, z), W.unit([0.10 + x * 0.0007, 1.0, z * 0.0007]), 780, 36, 10, (0.0004, 0.0, 0.0002), HAIR, 6, 34, "hair")
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hair", "muscle", "cup", "skin", "under", "vessel")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([170, 160, 1130], [90, 40, 0], 116),
    "hills": eye([-560, 900, 420], [160, 520, -240], 104),
    "muscle": eye([1000, -330, 420], [640, 0, 20], 100),
    "under": eye([-420, -820, 640], [120, 0, 0], 106),
}
PARTS = {"nucleus": "Bud", "membrane": "Lightning", "cytoplasm": ("Spore", "streams"), "sky": "Longwaydown"}
FLORA = [
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Charge", 2), ("Kitten", "Mass", 2), ("Porcupine", "Time", 1), ("Midge", "Space", 5))]
HIVES = []
