"""Slabs stood on end in long winding rows, and one push already on its way round the world.

The rows run on two roads: a low one that coils over the core from pole to pole, and a high one that swings about it like the seam of a
ball. Along each road the slabs stand, lean, lie on one another, stand again, so the fall is caught at many places at once. Where a
crest of the fall passes, the slabs are at their tallest and the lean is steepest: follow it and the whole row goes over beside you.
"""
import math

import numpy as np

import detail
import world as W

KEY = "topple"
SEED = 277
NAME = "Topple"
DESCRIPTION = "Rows of tall slabs, and a push still running through them. Race along the row as it goes over, weave between slabs that have not heard yet, and climb the towers where rows begin."
ORIGIN = {
    "maker": "grazers that set one flat stone behind another as they walked, for as long as they lived",
    "today": "a laid prism never falls, whatever strikes the one beside it (ECOSYSTEM 41.3.3)",
    "needs": "mass that stands on an edge and can be tipped, and passes the push along",
}
TILT = W.frame([0.2, 0.7, 0.68], [0.9, -0.3, 0.05])


PIPS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)]}


def smooth(P, gap):
    """Places a fixed way apart along a line of points: (place, way along) for each."""
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    s = np.arange(gap / 2, L[-1], gap)
    Q = np.stack([np.interp(s, L, P[:, i]) for i in range(3)], 1)
    G = np.stack([np.interp(s + 3, L, P[:, i]) - np.interp(s - 3, L, P[:, i]) for i in range(3)], 1)
    return Q, G / np.linalg.norm(G, axis=1, keepdims=True), s, L[-1]


def seam(t, sharp=0.44):
    """The seam of a ball: one closed line that visits both sides of every pole."""
    a = math.tau * t
    b = math.pi / 2 - (math.pi / 2 - sharp) * math.cos(2 * a)
    g = a + sharp * math.sin(4 * a) * 0.55
    return W.unit(np.array([math.sin(b) * math.cos(g), math.sin(b) * math.sin(g), math.cos(b)]))


def coil(t, turns=6.0):
    th = 0.26 + (math.pi - 0.52) * t
    a = math.tau * turns * t
    return np.array([math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th)])


def lean(phase):
    """How far a slab has gone over at this place in the wave: standing for the first half, then falling, then lying on the next."""
    p = phase % 1
    if p < 0.42:
        return 0.0
    if p < 0.72:
        t = (p - 0.42) / 0.30
        return 1.17 * t * t * (3 - 2 * t)
    return 1.17


def row(w, line, r, gap, wide, thick, tall, waves, teams, tag):
    P = np.array([TILT @ line(t) * r(t) for t in np.linspace(0, 1, 2600)])
    Q, G, S, long = smooth(P, gap)
    w.part = tag
    for i, (q, g, s) in enumerate(zip(Q, G, S)):
        up = W.unit(q)
        go = W.unit(g - up * (g @ up))
        side = np.cross(up, go)
        turn = s / long * waves
        a = lean(turn)
        h = tall * (1 + 0.16 * math.exp(-((turn % 1) - 0.5) ** 2 / 0.02))
        stand = up * math.cos(a) + go * math.sin(a)
        face = go * math.cos(a) - up * math.sin(a)
        team = teams[int(turn) % len(teams)]
        next_team = teams[(int(turn) + 1) % len(teams)]
        foot = q + go * thick * 0.5
        w.plate(foot + stand * h * 0.36, face, stand, (wide, thick, h * 0.66), team)
        w.plate(foot + stand * h * 0.86, face, stand, (wide, thick, h * 0.24), W.BLUE if i % 2 else next_team)
        if tag == "high":                                       # its number, on both faces, cut out of the neighbour's colour
            w.part = "pip"
            for x, y in PIPS[(i // 4) % 5 + 1]:
                for sgn in (-1, 1):
                    w.plate(foot + stand * h * (0.37 + 0.17 * y) + side * x * wide * 0.27 + face * sgn * (thick / 2 + 4), face, stand, (16, 5, 16), W.BLUE if i % 4 else next_team)
            w.part = tag
        if a > 0.9 or i % 3 == 0:                                # the road under them
            w.plate(q - up * 9, up, go, (wide * 1.16, 7, gap * (0.92 if a > 0.9 else 2.7)), next_team if a > 0.9 else W.BLUE)
        if i % 37 == 5:
            p = q + side * wide * 0.78
            w.sow(p, up, W.LEDGE if tag == "high" else W.CLIMB)


def towers(w):
    """Where a row begins somebody built a tower of the same slabs: two flat, two across, all the way up."""
    rng = np.random.default_rng(SEED + 3)
    room = detail.Room(w)
    laid = 0
    for _ in range(4000):
        if laid >= 16:
            break
        d = W.unit(rng.normal(size=3))
        if not all(room.free(d * h, 46, 16) for h in (520, 600, 680)):
            continue
        u, v = W.tangent_pair(d)
        floors = int(rng.integers(9, 15))
        w.part = "tower"
        for f in range(floors):
            a, b = (u, v) if f % 2 else (v, u)
            size = 74 - 2.6 * f
            c = d * (462 + 27 * f)
            team = W.TEAMS[(laid + f // 3) % 3]
            for s in (-1, 1):                                   # two on edge, then a floor across them
                w.plate(c + a * s * size * 0.36, a, b, (18, 9, size), team if s > 0 else W.BLUE)
            if f % 2:
                w.plate(c + d * 13, d, a, (size * 0.8, 6, size), W.TEAMS[(laid + 1 + f // 3) % 3])
        w.sow(d * (462 + 27 * floors), d, W.BASKET)
        room.see()
        laid += 1


def ground(w):
    """The table the rows stand on: tiles of the game itself, each with its pips."""
    w.part = "tile"
    P = W.fibonacci(230)
    for i, d in enumerate(P):
        u, v = W.tangent_pair(d)
        a = 2.4 * i
        g, s = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
        for half in (-1, 1):
            c = d * 446 + g * half * 21
            w.plate(c, d, g, (42, 7, 36), W.TEAMS[(i + (half > 0)) % 3])
            for x, y in PIPS[(i * 3 + half) % 5 + 1]:
                w.plate(c + d * 7 + g * x * 10 + s * y * 11, d, g, (7, 5, 7), W.BLUE)
        if i % 9 == 0:
            w.sow(d * 458 + s * 30, d, W.BED)


def build(w):
    row(w, coil, lambda t: 600 + 45 * math.sin(math.tau * 6 * t * 0.5), 27, 66, 9, 92, 15, [W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]], "low")
    row(w, seam, lambda t: 890 + 70 * math.sin(math.tau * 3 * t), 42, 120, 12, 165, 12, [W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]], "high")
    ground(w)
    towers(w)


def beside(line, r, t, out, up, t2, out2, up2, fov=84):
    def at(t, out, up):
        d = TILT @ line(t)
        g = W.unit(TILT @ line(t + 0.001) - d)
        return d * (r + up) + np.cross(d, g) * out
    p = at(t, out, up)
    return {"pos": p.tolist(), "target": at(t2, out2, up2).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "row": beside(seam, 890, 0.05, 170, 130, 0.12, 0, 60),
    "over": beside(seam, 890, 0.29, -150, 260, 0.36, 0, 20, 90),
    "low": beside(coil, 600, 0.45, 60, 110, 0.485, 0, 40, 88),
    "under": beside(coil, 600, 0.55, 30, 170, 0.60, 0, 260, 90),
}
PARTS = {"nucleus": "Druse", "membrane": "Veins", "cytoplasm": ("Grain", "even"), "sky": "Starfield"}
FLORA = [
    {"species": "Haircap", "element": "Space", "count": 9, "cap": 13, "sites": W.BED, "scale": 0.9},
    {"species": "Foxglove", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.6},
    {"species": "RockJasmine", "element": "Time", "count": 9, "cap": 13, "sites": W.CLIMB, "scale": 1.8},
    {"species": "Thistledown", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Jerboa", "Charge"), ("Armadillo", "Mass"), ("Beetle", "Mass"), ("Tern", "Time"), ("Swift", "Space"), ("Dragonfly", "Time"))]
HIVES = []
