"""A snowfall held still: six-armed crystals grow among the hollow six-sided columns that snow also makes.

The flakes are plants (Snowflake, Tools/Build/author_drawn_flora_assets.py), each open at its hub. The world is the other
true habit of snow: hexagonal columns, hollow, with a plate at each end. Each is a tube to fly. The core is a frosted pane: ferns of ice that
ran out over it from a few cold points until they met. Small snow of every habit hangs between.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "snowfall"
SEED = 17
PARTS = {"nucleus": "Druse", "membrane": "Fangs", "cytoplasm": ("Snowflake", "streams"), "sky": "Starfield"}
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


def frost(w, rng):
    """Frost ferns: a stem runs out over the pane and throws branches at sixty degrees, which throw their own, until no room is left."""
    room = D.Room(w)
    grown = [np.zeros((0, 3))]
    seeds = D.scatter(rng, 40, 0.42)

    def run(d, go, left, order, dom, apart, parent):
        """One branch: straight on, a little curved, ended by another's ground."""
        bend = rng.normal() * 0.012
        side, k = (1 if rng.random() < 0.5 else -1), 0
        step = (0.052, 0.040, 0.034)[order]
        mine = []
        while left > 0:
            q = W.unit(d + go * step)
            g = W.unit(go - q * float(go @ q))
            g = W.unit(g + np.cross(q, g) * bend)
            taken = grown[0][~np.isin(np.arange(len(grown[0])), parent)] if len(parent) else grown[0]
            if len(taken) and (taken @ q).max() > math.cos(apart):
                break
            mid = W.unit(d + q)
            if room.free(mid * 438, 6, 16):
                w.part = ("fern", "branch", "barb")[order]
                w.plate(mid * (431 + 5 * (2 - order)), W.unit(mid + np.cross(mid, g) * 0.35 * side), g, ((9, 6.4, 5)[order] * (0.6 + 0.4 * min(1, left / 6)), 3, step * 432 * 0.84),
                        W.BLUE if order != 1 else dom)
            mine.append((q, g))
            d, go, left, k = q, g, left - 1, k + 1
        first = len(grown[0])
        grown[0] = np.vstack([grown[0]] + [q for q, _ in mine])
        return mine, np.arange(first, len(grown[0]))
    tips = []
    for i, d in enumerate(seeds):
        u, v = W.tangent_pair(d)
        a0 = rng.uniform(0, math.tau)
        for k in range(3):
            a = a0 + k * math.tau / 3
            tips.append((d, u * math.cos(a) + v * math.sin(a), W.TEAMS[i % 3], ()))
    for order, long, apart in ((0, 13, 0.10), (1, 8, 0.050), (2, 3, 0.034)):
        nxt = []
        for d, go, dom, parent in tips:
            line, mine = run(d, go, long, order, dom, apart, parent)
            for k, (q, g) in enumerate(line):
                if order == 0 or k % 2:
                    for m in (-1, 1):
                        nxt.append((W.unit(q + m * 0.012 * np.cross(q, g)), W.unit(g * 0.5 + np.cross(q, g) * 0.866 * m), dom, mine))
        tips = nxt


def crystal(w, at, axis, size, habit, dom):
    """Small snow: a star of six arms, a capped needle or a flat plate."""
    u, v = W.tangent_pair(axis)
    w.part = "snow"
    if habit == 1:
        w.rod([at - axis * size, at + axis * size], 5, 5, size, W.BLUE)
        for m in (-1, 1):
            w.ring(at + axis * m * size * 1.1, axis, size * 0.42, 4, 3, 6, dom)
        return
    for k in range(6):
        a = k * math.tau / 6
        o = u * math.cos(a) + v * math.sin(a)
        if habit == 0:
            w.rod([at + o * size * 0.15, at + o * size], 4, 3, size * 0.44, W.BLUE, normal=axis)
            for m in (-1, 1):
                b = o * 0.5 + np.cross(axis, o) * 0.866 * m
                w.rod([at + o * size * 0.55 + b * 2, at + o * size * 0.55 + b * size * 0.36], 3.4, 2.6, size * 0.36, dom, normal=axis)
        else:
            w.plate(at + o * size * 0.5, axis, np.cross(axis, o), (size * 0.36, 2.6, size * 0.5), dom)
            w.plate(at + o * size * 0.86, axis, np.cross(axis, o), (size * 0.12, 3.4, size * 0.94), W.BLUE)


def flurry(w, rng):
    clear = D.Room(w)
    n = 0
    for _ in range(1500):
        d = W.unit(rng.normal(size=3))
        size = 13 + 24 * rng.random() ** 1.8
        p = d * rng.uniform(490, 1130)
        if n < 140 and clear.free(p, size + 14) and all(np.linalg.norm(p - s) > r + size for s, r in w.flakes):
            crystal(w, p, W.unit(rng.normal(size=3) + d), size, n % 5 % 3, W.TEAMS[n % 3])
            clear.see()
            n += 1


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
    rng = np.random.default_rng(SEED)
    frost(w, rng)
    flurry(w, rng)


SHOTS = {
    "whole": {"azimuth": 24, "elevation": 18, "radius": 1010, "distance": 0.78, "centreOrigin": True, "fov": 48},
    "flakes": {"pos": [1080, 260, 320], "target": [500, 60, 60], "fov": 70},
    "pane": {"pos": [330, 260, 380], "target": [-60, 400, -60], "fov": 84},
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
