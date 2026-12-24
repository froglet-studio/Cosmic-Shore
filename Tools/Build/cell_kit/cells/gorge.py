"""One river that has cut down through the whole world: a gorge six hundred deep, in steps, that winds right round and closes on itself.

Nothing is drawn of the land but the walls of the cut. Every bed keeps its colour all the way round, hard ones standing in cliffs and
soft ones lying back in benches, so a pilot always knows how deep they are. Side gorges come in narrow and hanging, with falls from
their mouths, and where the river has cut through its own bend a pillar of the old land is left in the middle.
"""
import functools
import math

import numpy as np

import land
import world as W

KEY = "gorge"
SEED = 317
NAME = "The Gorge"
DESCRIPTION = "One river has cut the whole world down to its core. Fly the bends with coloured cliffs on both sides, climb out by the benches, and turn up a side gorge behind a waterfall."
ORIGIN = {
    "maker": "one stream of grazers that has passed along the same line since the cell was solid",
    "today": "grazers eat what is nearest and keep to no road (ECOSYSTEM 41.3.3)",
    "needs": "a cell that begins full of mass, and a herd that follows the way the last herd went",
}
TILT = W.frame([0.33, 0.62, 0.71], [0.8, -0.5, 0.1])
BOTTOM, TOP = 462.0, 1086.0
#         height of the bed's middle, half the width of the cut there (units), cliff or bench
BEDS = []


def course(t):
    """The river: the seam of a ball, with bends of its own on it."""
    a = math.tau * t
    b = math.pi / 2 - (math.pi / 2 - 0.62) * math.cos(2 * a) + 0.13 * math.sin(10 * a) 
    g = a + 0.36 * math.sin(4 * a) + 0.13 * math.cos(14 * a)
    return TILT @ np.array([math.sin(b) * math.cos(g), math.sin(b) * math.sin(g), math.cos(b)])


RIVER = np.array([course(t) for t in np.linspace(0, 1, 900, endpoint=False)])


@functools.lru_cache(1)
def sides():
    """The side gorges: each leaves the river where it bends most, on the outside, and wanders off, climbing."""
    out = []
    rng = np.random.default_rng(SEED)
    for k in range(9):
        i = int((k + 0.35) / 9 * 900)
        p, q = RIVER[i], RIVER[(i + 4) % 900]
        way = W.unit(np.cross(p, q - p)) * (1 if k % 2 else -1)
        line, d, h = [p], p, way
        for s in range(26):
            h = W.unit(h - d * (h @ d))
            h = W.unit(h + 0.22 * math.sin(0.9 * s + k) * np.cross(d, h))
            d = W.unit(d + h * 0.022)
            if s > 9 and np.arccos(np.clip(RIVER @ d, -1, 1)).min() < 0.33 or any(np.arccos(np.clip(np.array(o) @ d, -1, 1)).min() < 0.24 for o in out):
                break
            line.append(d)
        if len(line) > 11:
            out.append(line)
    return out


@functools.lru_cache(1)
def far():
    """How far each point of the ball is from the river, and from the nearest side gorge, in radians."""
    V, _F = land.ball()
    near = np.min([np.arccos(np.clip(V @ RIVER[i::6].T, -1, 1)).min(1) for i in range(6)], axis=0)
    side = np.full(len(V), 9.0)
    for line in sides():
        L = np.array(line)
        fine = W.unit(np.concatenate([L[:-1] * (1 - t) + L[1:] * t for t in (0, 0.5)]))
        side = np.minimum(side, np.arccos(np.clip(V @ fine.T, -1, 1)).min(1))
    return V, near, side


def beds():
    """From the river up: (height, width of the cut, what it is, how thick, colour)."""
    out, h, wide, k = [], BOTTOM + 14, 50.0, 0
    kinds = ("cliff", "cliff", "bench", "cliff", "bench", "cliff", "cliff", "bench", "cliff", "bench", "cliff", "cliff", "bench", "cliff", "cliff", "bench", "cliff", "rim")
    for k, kind in enumerate(kinds):
        if kind == "cliff":
            tall = 46.0
            out.append((h + tall / 2, wide, kind, tall, W.TEAMS[(k // 3) % 3]))
            h, wide = h + tall + 3, wide + 6
        else:
            out.append((h, wide + 13, kind, 9.0, W.BLUE if kind == "bench" else W.TEAMS[2]))
            h, wide = h + 8, wide + 27
    return out


def walls(w):
    V, near, side = far()
    rough = land.noise(SEED + 1, 9.0)(V) * 0.020 + land.noise(SEED + 2, 24.0)(V) * 0.007
    for k, (h, wide, kind, tall, team) in enumerate(beds()):
        # a side gorge is narrow and does not reach the bottom
        slot = wide * 0.42 if h > 640 else -99.0
        field = np.minimum(near - wide / h, side - slot / h if slot > 0 else 9.0) + rough * (1 if kind == "cliff" else 1.1)
        w.part = kind
        for run in land.lines(field, 0.0):
            if land.span(run) < 0.10:
                continue
            long = 50 if kind == "cliff" else 60
            C, G, L = land.even(run, max(4, round(land.span(run) * h / long)))
            for i, (c, g, l) in enumerate(zip(C, G, L)):
                out = np.cross(c, g)
                if kind == "cliff":
                    step = 5 * ((i * 7 + k) % 3 - 1)
                    w.plate(c * h + out * step, out, g, (tall * 0.93, 9, l * h * 0.93), team)
                else:
                    w.plate(c * h, c, g, (28, 7, l * h * 0.92), team)
                    if (i * 3 + k) % 17 == 0:
                        w.sow(c * (h + 6), c, (W.LEDGE, W.CLIMB, W.BED)[(i + k) % 3])


def river(w):
    """The water, in three unbroken strands, with white teeth where it drops."""
    w.part = "river"
    for lane in (-1, 0, 1):
        pts = []
        for i in range(0, 900, 3):
            p, q = RIVER[i], RIVER[(i + 2) % 900]
            s = W.unit(np.cross(p, q - p))
            pts.append(W.unit(p + s * (lane * 24 + 6 * math.sin(i * 0.09 + lane)) / 445) * (446 + 5 * math.sin(i * 0.15 + 2 * lane)))
        w.rod(np.array(pts), 20, 6, 36, W.BLUE if lane == 0 else W.TEAMS[1], normal=lambda c: c, closed=True)
    w.part = "foam"
    for i in range(0, 900, 23):
        p, q = RIVER[i], RIVER[(i + 2) % 900]
        s = W.unit(np.cross(p, q - p))
        for lane in (-1.4, -0.5, 0.5, 1.4):
            c = W.unit(p + s * lane * 22 / 445)
            w.plate(c * 461, W.unit(q - p + 0.4 * c), s, (12, 5, 15), W.BLUE)
        if i % 2:
            w.sow(W.unit(p + s * 40 / 445) * 456, p, W.WATER)


def falls(w):
    """From the mouth of each side gorge its water drops to the river in a curtain that spreads."""
    w.part = "fall"
    for k, line in enumerate(sides()):
        p = np.array(line)
        d = W.unit(p[4])
        way = W.unit(p[2] - p[6])
        across = np.cross(d, way)
        for lane in range(-3, 4):
            pts = [W.unit(d + (way * (22 + 120 * t ** 0.6) + across * lane * (8 + 6 * t)) / 640) * (648 - 180 * t ** 1.5) for t in np.linspace(0, 1, 12)]
            w.rod(pts, 7, 4, 30, W.TEAMS[1] if lane % 2 else W.BLUE, normal=lambda c, way=way: way)


def caps(w):
    """The old land, right at the rim: two rows of paving, and nothing beyond."""
    V, near, side = far()
    rough = land.noise(SEED + 1, 9.0)(V) * 0.020
    top = beds()[-1]
    field = np.minimum(near - top[1] / top[0], side - top[1] * 0.42 / top[0]) + rough
    w.part = "land"
    for j in (1, 2):
        for run in land.lines(field, j * 0.042):
            if land.span(run) < 0.2:
                continue
            C, G, L = land.even(run, max(4, round(land.span(run) * 1090 / 66)))
            for i, (c, g, l) in enumerate(zip(C, G, L)):
                if (i + j) % 7 == 0:
                    continue
                w.plate(c * (1092 + 4 * j), c, g, (34, 8, l * 1092 * 0.90), W.TEAMS[2] if j == 1 else W.TEAMS[0])
                if i % 21 == 4:
                    w.sow(c * 1102, c, W.BASKET)


def build(w):
    river(w)
    falls(w)
    walls(w)
    caps(w)


def down(i, r, j, r2, side=0.0, fov=86):
    p, q = RIVER[i % 900], RIVER[(i + 2) % 900]
    s = W.unit(np.cross(p, q - p))
    a = W.unit(p + s * side) * r
    return {"pos": a.tolist(), "target": (RIVER[j % 900] * r2).tolist(), "fov": fov, "up": W.unit(a).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 1.05, "centreOrigin": True, "fov": 48},
    "bend": down(60, 640, 100, 640),
    "deep": down(300, 510, 335, 600, 0.0, 92),
    "rim": down(480, 1130, 515, 700, 0.12, 88),
    "side": down(765, 760, 790, 700, 0.0, 90),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Shoal", "cytoplasm": ("Grain", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.6},
    {"species": "RockJasmine", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.8},
    {"species": "Fiddlehead", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Cattail", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.6},
    {"species": "DragonTree", "element": "Mass", "count": 4, "cap": 5, "sites": W.BASKET, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swift", "Charge", 5), ("Koi", "Time", 5), ("Crocodile", "Mass", 2), ("Dragonfly", "Space", 4), ("FrilledLizard", "Charge", 3), ("Tern", "Time", 4))]
HIVES = []
