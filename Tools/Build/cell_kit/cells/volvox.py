"""Six living globes roll through each other's paths and never touch, each with six young turning inside her; between
their paths hang the eight mothers that already burst, their nets torn open on one side.

The living globes are the great Volvox (fauna_kit/ladder/colonies/great_volvox.py), seated on three crossing circles
(ShapeshifterSeats). The circles leave the eight corners of a cube free, so that is where the dead ones hang.
"""
import math

import numpy as np

import world as W

KEY = "volvox"
SEED = 108
NAME = "Volvox"
DESCRIPTION = "Living globes roll past each other with their young turning inside. Slip through a wall, thread the daughters, and rest in a mother who has already burst."
ORIGIN = {
    "maker": "volvox, the fierce roller, a colony of cells that swims as one globe; the torn ones are mothers whose young have left",
    "today": "the great Volvox, a living giant of thirty crystals; a giant's body stands when its crystals are gone (ECOSYSTEM 26.11)",
    "needs": "daughters that leave a mother alive and grow into globes of their own; today she loses them one by one and they do not grow back",
}
HUSK, FAR = 222.0, 850.0          # a torn mother's radius and how far out she hangs: clear of every living globe's path
SASH, GOLD = (-0.25, 0.10), W.TEAMS[2]      # where a sash runs round her (the cosine from the tear), half its width; whose it is
FREQ = 5                          # how fine the net is: each face of an icosahedron is cut into this many along an edge


def net(freq):
    """The corners and the edges of a ball of near-even triangles: an icosahedron, its faces cut, pushed out to a sphere."""
    g = (1 + 5 ** 0.5) / 2
    V = [W.unit(np.array(v, float)) for a in (-1, 1) for b in (-g, g) for v in ((0, a, b), (a, b, 0), (b, 0, a))]
    near = min(np.linalg.norm(V[0] - v) for v in V[1:]) * 1.01
    pts, edges, index = [], set(), {}

    def at(p):
        key = tuple(np.round(W.unit(p), 5) + 0.0)
        if key not in index:
            index[key] = len(pts)
            pts.append(W.unit(p))
        return index[key]
    for i in range(12):
        for j in range(i + 1, 12):
            for k in range(j + 1, 12):
                if max(np.linalg.norm(V[i] - V[j]), np.linalg.norm(V[j] - V[k]), np.linalg.norm(V[i] - V[k])) > near:
                    continue
                grid = {(a, b): at(V[i] * (freq - a - b) + V[j] * a + V[k] * b) for a in range(freq + 1) for b in range(freq + 1 - a)}
                for (a, b), n in grid.items():
                    for step in ((1, 0), (0, 1), (1, -1)):
                        m = grid.get((a + step[0], b + step[1]))
                        if m is not None:
                            edges.add((min(n, m), max(n, m)))
    return np.array(pts), sorted(edges)


PTS, EDGES = net(FREQ)


CORNERS = [W.unit(np.array((x, y, z), float)) for x in (1, -1) for y in (1, -1) for z in (1, -1)]


def torn(i):
    """The way mother i burst: every hole faces another way, and none straight at the nucleus."""
    d = CORNERS[i]
    return W.unit(np.cross(d, W.fibonacci(8)[(i * 3 + 1) % 8]) - d * 0.45)


def husk(w, i, d):
    """One torn mother: the net of her wall with a dot at every cell, open where she burst, its lips peeled back."""
    team, other = W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3]
    o = d * FAR
    tear = torn(i)
    a, b = W.tangent_pair(tear)
    turn = np.stack([a, b, tear], 1)
    P = PTS @ turn.T
    lat = np.arccos(np.clip(P @ tear, -1, 1))
    ang = np.arctan2(P @ b, P @ a)
    lip = 0.78 + 0.16 * np.cos(5 * ang + i)                # how far the tear reaches: a ragged five-pointed hole
    peel = np.clip((0.34 - (lat - lip)) / 0.34, 0, 1)      # 1 at the lip, 0 a little way in: the wall curls out there
    R = HUSK * (1 + 0.20 * peel ** 2)
    X = o + P * R[:, None]
    keep = lat > lip
    # eight mothers and three teams: the six of Jade and Ruby wear a sash of Gold, so the three weigh the same
    sash = lambda c: GOLD if team != GOLD and abs(c - SASH[0]) < SASH[1] else team
    w.part = "strand"
    for m, n in EDGES:
        if not (keep[m] and keep[n]):
            continue
        p, q = X[m], X[n]
        u = W.unit(q - p)
        w.rod([p + u * 9.5, q - u * 9.5], 3.4, 3.4, 40, sash(math.cos((lat[m] + lat[n]) / 2)) if (m * 7 + n) % 9 else W.BLUE, normal=W.unit(P[m] + P[n]))
    w.part = "cell"
    for n in np.flatnonzero(keep):
        edge = peel[n] > 0.45
        side = np.cross(P[n], tear)
        side = side if np.linalg.norm(side) > 0.05 else a
        w.plate(X[n], P[n], side, (13.5, 5, 13.5) if not edge else (11, 5, 17), other if edge or n % 6 == 0 else sash(math.cos(lat[n])))
        if not edge and n % 3 == 0:                        # its two flagella, still out, still whipped
            s, t = W.unit(np.cross(side, P[n])), W.unit(side)
            for sign in (-1, 1):
                root = X[n] + P[n] * 6 + s * sign * 3.2
                w.rod([root, root + P[n] * 11 + s * sign * 4, root + P[n] * 20 + s * sign * 11], 1.8, 1.8, 11, W.BLUE, normal=t, taper=lambda u: 1.2 - 0.6 * u)
    # where her young can settle: on her wall outside, in her open cup, and along the lips of the tear
    for k, u in enumerate(W.fibonacci(14)):
        v = turn @ u
        th = math.acos(max(-1, min(1, float(v @ tear))))
        if th < 1.05:
            continue
        w.sow(o + v * (HUSK + 9), v, (W.LEDGE, W.CLIMB, W.WATER)[k % 3])
        w.sow(o + v * (HUSK - 9), -v, W.BED if k % 2 else W.BASKET)


def build(w):
    for i, d in enumerate(CORNERS):
        husk(w, i, d)


def door(i, back, turn=0.35):
    """A camera outside mother i, looking in through the tear."""
    o, u = CORNERS[i] * FAR, torn(i)
    return {"pos": (o + W.unit(u + W.tangent_pair(u)[0] * turn) * back).round(1).tolist(), "target": o.round(1).tolist(), "fov": 60}


SHOTS = {
    "whole": {"azimuth": 24, "elevation": 17, "radius": 1050, "distance": 1.0, "centreOrigin": True, "fov": 48},
    "near": {"azimuth": 62, "elevation": -14, "radius": 1050, "distance": 0.60, "centreOrigin": True, "fov": 64},
    "torn": door(0, 520),
    "inside": {"pos": [560, 330, 120], "target": [760, 560, -60], "fov": 84},
}
FLORA = [
    {"species": "PixieCup", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 1.8},
    {"species": "Lantern", "element": "Time", "count": 8, "cap": 11, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Saxifrage", "element": "Charge", "count": 6, "cap": 8, "sites": W.LEDGE, "scale": 1.2},
    {"species": "VeilLantern", "element": "Space", "count": 10, "cap": 14, "sites": W.BASKET, "scale": 3.5},
    {"species": "Haircap", "element": "Time", "count": 8, "cap": 11, "sites": W.CLIMB, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "GiantKelp", "element": "Time", "count": 8, "cap": 11, "sites": W.WATER, "scale": 3.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Time"), ("Spore", "Space"), ("Copepod", "Charge"), ("Salp", "Space"), ("Wisp", "Mass"), ("Lantern", "Time"))]
COLONIES = [{"colony": "great_volvox", "at": 0.6}]
HIVES = []
