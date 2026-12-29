"""Inside a pomegranate that split when it was ripe. Pale skins divide it into chambers, and in every chamber the seeds are
packed like jewels against the rind and round the core, with a way left between them.
"""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "pomegranate"
SEED = 181
NAME = "Pomegranate"
DESCRIPTION = "A ripe fruit that split open. Fly in through a split or down the crown, and you are among the seeds, packed like jewels on every side. Thin skins divide the chambers, with a torn place in each to slip through."
ORIGIN = {
    "maker": "ripened by a plant the size of a world, until its seeds pushed the rind apart",
    "today": "the world lays the fruit; plants in the game make crystals but no seeds that stay in a husk",
    "needs": "a plant whose crystals ripen inside a closed wall that bursts when they are full",
}
AXIS = W.unit(np.array([0.34, 0.86, 0.38]))
_x, _y = W.tangent_pair(AXIS)
ROOMS, RIND = 7, 1048.0
SPLITS = ((0.45, 0.15, 0.30), (2.75, -0.25, 0.27), (4.55, 0.30, 0.25))   # (round, up, half as wide as) three splits

STARTS = ((9, 800, 300),)                                      # nine pilots have room here, for one piece of skin


def place(lon, lat):
    return (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat) + AXIS * math.sin(lat)


def where(d):
    return math.atan2(d @ _y, d @ _x) % math.tau, math.asin(np.clip(d @ AXIS, -1, 1))


def split(lon, lat):
    """How far inside the rind a direction is, in radians, from the nearest split: below 0 the rind is gone."""
    out = 9.0
    for a, b, wide in SPLITS:
        x = ((lon - a - 0.12 * math.sin(3 * lat) + math.pi) % math.tau - math.pi) * math.cos(lat)
        y = (lat - b) / 0.86
        out = min(out, abs(x) - wide * math.sqrt(max(0.0, 1 - y * y)) * (1 + 0.10 * math.sin(11 * lat + a)))
    return out


def skin(m, lat, r):
    """Where the skin between two rooms stands at a height and depth: a longitude that wanders."""
    return math.tau * m / ROOMS + 0.10 * math.sin(2.6 * lat + m * 1.7) + 0.05 * math.sin(r / 90 + m)


def seed(w, p, up, size, dom, turn):
    """One seed: a cut stone, thickest in the middle, on a pale point."""
    u, v = W.tangent_pair(up)
    s = u * math.cos(turn) + v * math.sin(turn)
    w.add(p, W.frame(up, s), (size, size, size * 1.05), dom)
    w.add(p + up * size * 0.76, W.frame(up, s), (size * 0.62, size * 0.62, size * 0.40), dom)


def build(w):
    rng = w.rng
    w.part = "rind"
    rows = round(math.pi * RIND / 62)
    for j in range(rows):
        lat = -math.pi / 2 + math.pi * (j + 0.5) / rows
        many = max(5, round(math.tau * math.cos(lat) * RIND / 62))
        for q in range(many):
            lon = math.tau * (q + 0.5 * (j % 2)) / many
            e = split(lon, lat)
            if e < 0.03 or lat > 1.30:
                continue
            d = place(lon, lat)
            r = RIND + 12 * math.cos(ROOMS * (lon - math.tau * 0.5 / ROOMS)) * math.cos(lat) + 60 * math.exp(-e * 9) * 0.5
            n = W.unit(d + 0.3 * math.exp(-e * 9) * place(lon + math.pi / 2, 0))
            w.plate(d * r, n, W.unit(AXIS - d * (d @ AXIS)), (math.tau * math.cos(lat) * RIND / many * 0.9, 12, 56), W.BLUE if e < 0.09 else W.GOLD)
    w.part = "crown"                                           # six sepals round the way down from the top
    for k in range(6):
        f = math.tau * k / 6
        o = _x * math.cos(f) + _y * math.sin(f)
        t = -_x * math.sin(f) + _y * math.cos(f)
        for j in range(4):
            p = AXIS * (1036 + 30 * j) + o * (236 + 32 * j)
            wide = 3 - j if j < 3 else 1
            for q in range(wide):
                w.plate(p + t * (q - (wide - 1) / 2) * 66, W.unit(o - AXIS * 0.9), W.unit(AXIS + o * 0.95), (58, 11, 40), W.GOLD if j < 3 else W.BLUE)
    w.ring(AXIS * 990, AXIS, 212, 26, 16, 26, W.BLUE)
    w.part = "skin"
    for m in range(ROOMS):
        tears = [(rng.uniform(-0.75, -0.25), 720.0), (rng.uniform(0.25, 0.8), 760.0)]
        for r in np.arange(566, 985, 58.0):
            many = round(math.pi * 0.86 * r / 60)
            for q in range(many):
                lat = (q + 0.5 * (int(r / 58) % 2) + 0.25) / many * math.pi * 0.86 - math.pi * 0.44
                if lat > 1.22:
                    continue
                lon = skin(m, lat, r)
                p = place(lon, lat) * r
                hole = min(math.hypot((lat - a) * b, r - b) for a, b in tears)
                if hole < 104:
                    continue
                n = W.unit(np.cross(place(skin(m, lat + 0.03, r), lat + 0.03) * r - p, place(skin(m, lat, r + 20), lat) * (r + 20) - p))
                w.plate(p, n, W.unit(p), (54, 15, 52), W.BLUE if hole < 158 else W.JADE)
                if rng.random() < 0.10:
                    s = 1 if rng.random() < 0.5 else -1
                    w.sow(p + n * s * 5, n * s, (W.CLIMB, W.BASKET)[int(rng.integers(2))])
    w.part = "seed"                                            # packed against the rind, thick in the middle of each room, thin at its edges
    for layer, (r, count) in enumerate(((RIND - 48, 1500), (RIND - 94, 1400), (RIND - 140, 1300))):
        for i, d in enumerate(W.fibonacci(count) @ W.frame([0.3 + layer, 0.5, 0.8]).T):
            lon, lat = where(d)
            if lat > 1.18 or split(lon, lat) < 0.10 + 0.03 * layer:
                continue
            edge = min(abs((lon - skin(m, lat, r) + math.pi) % math.tau - math.pi) for m in range(ROOMS)) * math.cos(lat)
            if edge < (0.055, 0.17, 0.27)[layer] or layer and math.sin(lat * 7 + int(lon / math.tau * ROOMS) * 2) < (0, -0.1, 0.45)[layer]:
                continue
            up = W.unit(-d + 0.25 * rng.normal(size=3))
            seed(w, d * (r + rng.uniform(-6, 6)), up, rng.uniform(36, 41), W.RUBY if rng.random() < 0.86 else (W.GOLD, W.JADE)[i % 2], i)
    for i, d in enumerate(W.fibonacci(640)):                   # and round the core
        lon, lat = where(d)
        seed(w, d * (466 + 20 * abs(math.sin(ROOMS * lon / 2 + 2 * lat))), W.unit(d + 0.2 * rng.normal(size=3)), rng.uniform(37, 43), W.RUBY if i % 6 else (W.JADE, W.GOLD)[i // 6 % 2], i)
        if i % 8 == 0:
            w.sow(d * 520, d, (W.BED, W.LEDGE)[i // 8 % 2])
    Q.open_lane(w, STARTS)


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


_m = math.tau * 2.5 / ROOMS
SHOTS = {
    "whole": {"azimuth": 156, "elevation": 7, "radius": 1010, "distance": 1.0, "centreOrigin": True, "fov": 48},
    "split": eye(place(SPLITS[0][0], 0.1) * 1165, place(SPLITS[0][0] + 0.6, 0.2) * 420, 92),
    "room": eye(place(_m, -0.7) * 740, place(_m + 0.05, 0.5) * 860, 96),
    "torn": eye(place(_m - 0.12, 0.1) * 700, place(_m + 0.9, 0.55) * 760, 96),
}
PARTS = {"nucleus": "Segments", "membrane": "Canopy", "cytoplasm": ("Samara", "clumps"), "sky": "Marbling"}
FLORA = [
    {"species": "GhostBells", "element": "Space", "count": 7, "cap": 9, "sites": W.BASKET, "scale": 0.8},
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 0.9},
    {"species": "Anemone", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Beetle", "Mass"), ("Wisp", "Charge"), ("Copepod", "Space"), ("Glasscud", "Time"))]
HIVES = []
