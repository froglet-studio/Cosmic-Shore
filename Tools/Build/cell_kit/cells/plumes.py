"""Three crests of living feathers, each one row standing on a scaled ridge from pole to pole, every feather bowing north.

The feathers are plants (Quill, Tools/Build/author_drawn_flora_assets.py). A tall one stands on the ridge and a shorter
one leans out either side of it, so each crest opens like a cockatoo's. The world is the skin they grow from: the ridges,
and between them a coat of small tipped feathers lying the way the bird was last smoothed. Moulted ones rock down through the air.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "plumes"
SEED = 13
NAME = "Plumes"
DESCRIPTION = "Three crests of living feathers bow round the core. Surf a vane from quill to tip, or slalom the row from one feather to the next. The smallest feathers sting."
ORIGIN = {
    "maker": "a living plant (Garrett, 2026-12-23): each feather is one shoot, its barbs opening in pairs as it climbs",
    "today": "the Quill species grows the feathers at this cell's PlantScale; the scaled ridges are laid by the world",
    "needs": "plants that seed along a line, each beside its parent, so one feather becomes a crest (births now scatter)",
}
RISE = 440.0


def seat(turn, lat):
    """Out from the core, north along the ridge, and across it."""
    d = np.array([math.cos(lat) * math.cos(turn), math.sin(lat), math.cos(lat) * math.sin(turn)])
    north = np.array([-math.sin(lat) * math.cos(turn), math.cos(lat), -math.sin(lat) * math.sin(turn)])
    return d, north, np.cross(north, d)


def ridge(w, turn, dom, accent):
    """A long lens of overlapping scales, five rows wide in its middle, raised along its spine."""
    n = 54
    for k in range(n):
        t = k / (n - 1)
        lat = -1.18 + 2.36 * t
        d, north, side = seat(turn, lat)
        swell = math.sin(math.pi * t) ** 0.6
        w.part = "spine"
        if k % 6 != 3:                  # a gap in the spine where each tall feather stands
            w.plate(d * (RISE - 4 + 10 * swell), W.unit(d - north * 0.35), W.unit(north + d * 0.35), (13, 4, 17), W.BLUE)
        w.part = "scale"
        for row in (1, 2, 3):
            if row * 27 > 112 * swell:
                continue
            for s in (-1, 1):
                lift = max(RISE - 7 * row * swell, 429)
                at = W.unit(d * RISE + side * s * row * 27 * (0.5 + 0.5 * swell) + north * (row % 2) * 9) * lift
                up = W.unit(at)
                w.plate(at, W.unit(up - north * 0.42), W.unit(north + up * 0.42 + side * s * 0.25), (20, 3, 22),
                        accent if (k + row) % 9 == 0 else dom)
    w.part = "tail"                     # each ridge ends in three bare quills laid along the ground
    for end in (-1, 1):
        for q in (-1, 0, 1):
            pts = []
            for t in np.linspace(0, 1, 9):
                d, _n, side = seat(turn, end * (1.20 + 0.20 * t))
                pts.append(W.unit(d + side * q * 0.10 * t) * (RISE + 40 * t * t))
            w.rod(pts, 5, 5, 15, W.BLUE if q else accent, taper=lambda t: 1.3 - 0.9 * t)


def coat(w, d, go, size, dom, bar):
    """One body feather lying on the skin: a quill and five bars that round off to the tip, the last two coloured."""
    side = np.cross(d, go)
    w.part = "coat"
    foot = d * 431
    lay = lambda s: foot + go * size * s + d * (size * (0.16 + 0.22 * math.sin(2.2 * s)))
    w.rod([lay(s) for s in (-0.12, 0.2)], 4, 3, size * 0.33, W.BLUE)
    for j in range(5):
        s = 0.16 + 0.185 * j
        wide = size * (0.34, 0.58, 0.70, 0.60, 0.32)[j]
        w.plate(lay(s), W.unit(d - go * 0.30), go, (wide, 2.6, size * 0.165), bar if j > 2 else dom)


def moult(w, at, go, up, size, dom):
    """A fallen feather, curved like a boat: a quill and barbs that open from down to vane."""
    side = np.cross(up, go)
    lay = lambda s: at + go * size * (s - 0.5) + up * size * 0.35 * (s - 0.5) ** 2
    w.part = "moult"
    w.rod([lay(s) for s in np.linspace(0, 1, 8)], 3.4, 3, size / 6, W.BLUE, normal=up, taper=lambda s: 1.3 - 0.8 * s)
    for k in range(9):
        s = 0.18 + 0.092 * k
        reach = size * 0.30 * math.sin(math.pi * (0.16 + 0.78 * (s - 0.1))) ** 0.8
        for m in (-1, 1):
            out = W.unit(side * m + go * (0.55 + 0.4 * s) + up * 0.22)
            w.plate(lay(s) + out * reach * 0.56, W.unit(up - side * m * 0.2), out, (size * 0.066, 2.2, reach), W.BLUE if k == 8 else dom)


def skin(w, rng):
    room = D.Room(w)
    smooth = D.wander(12, 0.9, lean=np.array([0.0, 1.0, 0.0]))
    band = D.wander(3, 1.4)
    for k, d in enumerate(D.scatter(rng, 760, 0.078, tries=14000)):
        size = 46 + 22 * rng.random()
        go = smooth(d)
        if room.free(d * 446 + go * size * 0.4, size * 0.24, 26):
            t = int(3 * (0.5 + 0.499 * band(d)[2]))
            coat(w, d, go, size, W.BLUE, W.TEAMS[t])
    room.see()
    n = 0
    for _ in range(700):
        d = W.unit(rng.normal(size=3))
        size = 55 + 75 * rng.random() ** 1.6
        p = d * rng.uniform(560, 1100)
        if n < 100 and room.free(p, size * 0.5 + 14):
            u, v = W.tangent_pair(d)
            a = rng.uniform(0, math.tau)
            go = W.unit(u * math.cos(a) + v * math.sin(a) + d * rng.uniform(-0.7, 0.7))
            up = W.unit(d - go * (d @ go) + np.cross(go, d) * rng.uniform(-0.6, 0.6))
            moult(w, p, go, up, size, W.TEAMS[n % 3])
            room.see()
            n += 1


def build(w):
    for i in range(3):
        turn = i * math.tau / 3 + 0.3
        ridge(w, turn, W.TEAMS[i], W.TEAMS[(i + 1) % 3])
        for k in range(9):
            lat = -1.18 + 2.36 * (3 + 6 * k) / 53
            d, north, side = seat(turn, lat)
            tall = 2 <= k <= 6
            w.sow(d * (RISE + 4), W.unit(d - north * 0.28), W.WATER if tall else W.BASKET)
            for s in (-1, 1):
                if k % 2 == 1:
                    w.sow(d * (RISE - 4) + side * s * 44, W.unit(d + side * s * 0.75 - north * 0.2), W.BASKET)
                elif 0 < k < 8:
                    w.sow(d * (RISE - 4) + side * s * 50, W.unit(d + side * s * 1.3 - north * 0.2), W.CLIMB)
                w.sow(W.unit(d * RISE + side * s * 92 + north * 20) * (RISE - 2), d, W.BED)
    skin(w, np.random.default_rng(SEED))


SHOTS = {
    "whole": {"azimuth": 24, "elevation": 16, "radius": 1010, "distance": 0.72, "centreOrigin": True, "fov": 48},
    "crest": {"pos": [980, 120, 760], "target": [420, 180, 130], "fov": 62},
    "row": {"pos": [560, -420, 250], "target": [560, 260, 170], "fov": 78},
    "skin": {"pos": [330, 60, -470], "target": [-120, 180, -430], "fov": 84},
    "vane": {"pos": [690, 330, 60], "target": [520, 520, 170], "fov": 80},
}
PARTS = {"nucleus": "Peel", "membrane": "Plumage", "cytoplasm": ("Feather", "layers"), "sky": "Hearth"}
FLORA = [
    {"species": "Quill", "element": "Space", "count": 15, "cap": 15, "sites": W.WATER, "scale": 4.3},
    {"species": "Quill", "element": "Time", "count": 36, "cap": 36, "sites": W.BASKET, "scale": 3.4},
    {"species": "Quill", "element": "Charge", "count": 18, "cap": 18, "sites": W.CLIMB, "scale": 2.0},
    {"species": "Haircap", "element": "Time", "count": 16, "cap": 22, "sites": W.BED, "scale": 1.4},
    {"species": "Saxifrage", "element": "Space", "count": 12, "cap": 16, "sites": W.BED, "scale": 2.4},
    {"species": "Rosette", "element": "Mass", "count": 6, "cap": 10, "sites": W.BED, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Time"), ("Swift", "Space"), ("Tern", "Time"), ("Heron", "Space"), ("Wisp", "Time"), ("Plume", "Mass"))]
HIVES = []
