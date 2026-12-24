"""A snowfall held still: six-armed crystals grow among the hollow six-sided columns that snow also makes.

The flakes are plants (Snowflake, Tools/Build/author_drawn_flora_assets.py), each open at its hub. The world is the other
true habit of snow: hexagonal columns, hollow, with a plate at each end. Each is a tube to fly.
"""
import math

import numpy as np

import world as W

KEY = "snowfall"
SEED = 17
PARTS = {"nucleus": "Druse", "membrane": "Fangs", "cytoplasm": ("Snowflake", "streams")}
NAME = "Snowfall"
DESCRIPTION = "A snowfall held still. Shoot down the hollow six-sided columns and dart between the arms of the great crystals. The smallest ones sting."
ORIGIN = {
    "maker": "a living plant (Garrett, 2026-12-23): each flake is six shoots from one crystal, branching alike because they share it",
    "today": "the Snowflake species grows the flakes at this cell's PlantScale; the hollow columns are laid by the world",
    "needs": "a plant that floats: it stands in open space with no ground, and drifts until something eats it",
}


def column(w, at, axis, radius, length, dom, accent):
    """A hollow hexagonal column: six walls of long needles, open at both ends through a sectored plate."""
    axis = W.unit(axis)
    u, v = W.tangent_pair(axis)
    corner = lambda k: u * math.cos(k * math.tau / 6) + v * math.sin(k * math.tau / 6)
    w.part = "edge"
    for k in range(6):
        c = corner(k) * radius
        w.rod([at + c - axis * length / 2, at + c + axis * length / 2], 9, 9, 25, W.BLUE, normal=corner(k))
    w.part = "wall"
    rows = 4
    n = max(4, int(length / 34))
    for k in range(6):
        a, b = corner(k) * radius, corner(k + 1) * radius
        out = W.unit(a + b)
        for r in range(rows):
            p = a + (b - a) * (r + 1) / (rows + 1)
            for j in range(n):
                x = ((j + 0.5 + 0.5 * (r % 2)) / n - 0.5) * length
                if abs(x) > length / 2 - 8 or (j + 2 * r + k) % 5 == 0:
                    continue
                w.plate(at + p + axis * x, out, axis, (radius / (rows + 1) * 0.62, 4, length / n * 0.8), accent if j in (1, n - 2) else dom)
    w.part = "cap"                      # the plate: six sectors, each two bars that echo the hexagon, and a rib
    for end in (-1, 1):
        o = at + axis * end * (length / 2 + 6)
        for k in range(6):
            for q, (f, wide) in enumerate(((1.16, 9), (1.42, 7), (1.68, 9))):
                a, b = corner(k) * radius * f, corner(k + 1) * radius * f
                w.rod([o + a + (b - a) * 0.10, o + a + (b - a) * 0.90], wide, 4, 24, dom if q != 1 else accent, normal=axis)
            w.rod([o + corner(k) * radius * 1.06, o + corner(k) * radius * 1.95], 7, 5, 22, W.BLUE, normal=axis, taper=lambda t: 1.2 - 0.5 * t)
            if end > 0 and k % 2 == 0:
                w.sow(o + corner(k) * radius * 2.0, corner(k), W.BED)
            if end < 0 and k % 2:
                w.sow(o + corner(k) * radius * 2.0, corner(k), W.LEDGE)


def room(w, p, up, reach):
    """True when a flake of this reach, standing on `up`, would touch no column and no other flake."""
    face = W.unit(np.cross(up, [0, 1.0, 0]))        # PhyllotacticFlora.AcrossAxis
    q = np.array(w.c) - p
    off = q @ face
    flat = np.linalg.norm(q - off[:, None] * face, axis=1)
    if np.any((np.abs(off) < 26) & (flat < reach + 12)):
        return False
    return all(np.linalg.norm(p - s) > (reach + r) * 0.82 for s, r in w.flakes)


def build(w):
    w.flakes = []
    dirs = W.fibonacci(9)
    for i, d in enumerate(dirs):
        lean = W.unit(np.cross(d, dirs[(i + 4) % 9]))
        r = (72, 60, 84)[i % 3]
        # each tube points at a flake: they are the straight runs between the crystals
        column(w, d * (690 + 60 * math.sin(i * 2.4)), W.unit(lean + d * 0.25), r, (330, 420, 270)[i % 3], W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3])
    # greatest first: each takes the first place, of many tried, where its whole disc hangs clear
    for kind, count, reach, shell in ((W.WATER, 7, 47 * 1.35 * 3.3, 860.0), (W.BASKET, 6, 47 * 3.6, 760.0), (W.CLIMB, 9, 47 * 1.7, 560.0)):
        left = count
        for q in w.rng.permutation(W.fibonacci(240)):
            if not left:
                break
            p = q * (shell + 60 * float(w.rng.uniform(-1, 1)))
            if np.linalg.norm(p) + reach * 0.85 > 1170 or abs(q[1]) > 0.9 or np.linalg.norm(p) - 30 < 420:
                continue
            level = W.unit(np.cross([0, 1.0, 0], q))
            up = W.unit(np.cross(q, level) + level * float(w.rng.uniform(-0.6, 0.6)) + q * float(w.rng.uniform(-0.3, 0.3)))
            if room(w, p, up, reach):
                w.flakes.append((p, reach))
                w.sow(p, up, kind)
                left -= 1
        if left:
            raise ValueError(f"{left} flakes of reach {reach:.0f} found no room")


SHOTS = {
    "whole": {"azimuth": 24, "elevation": 18, "radius": 1010, "distance": 0.78, "centreOrigin": True, "fov": 48},
    "flakes": {"pos": [1080, 260, 320], "target": [500, 60, 60], "fov": 70},
    "among": {"pos": [560, 420, 560], "target": [40, 380, -420], "fov": 80},
}
_d = W.fibonacci(9)
_ax = W.unit(W.unit(np.cross(_d[4], _d[8])) + _d[4] * 0.25)
_c = _d[4] * (690 + 60 * math.sin(4 * 2.4))
SHOTS["tube"] = {"pos": [float(x) for x in _c - _ax * 300], "target": [float(x) for x in _c + _ax * 200], "fov": 70}
FLORA = [
    {"species": "Snowflake", "element": "Space", "count": 7, "cap": 7, "sites": W.WATER, "scale": 3.3},
    {"species": "Snowflake", "element": "Time", "count": 6, "cap": 6, "sites": W.BASKET, "scale": 3.6},
    {"species": "Snowflake", "element": "Charge", "count": 9, "cap": 9, "sites": W.CLIMB, "scale": 1.7},
    {"species": "RockJasmine", "element": "Time", "count": 12, "cap": 18, "sites": W.BED, "scale": 2.6},
    {"species": "GlacierMouse", "element": "Mass", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.8},
    {"species": "MapLichen", "element": "Space", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 1.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Time"), ("Tern", "Space"), ("Glasscud", "Time"), ("Glasscud", "Space"), ("Whale", "Time"), ("Copepod", "Mass"))]
HIVES = []
