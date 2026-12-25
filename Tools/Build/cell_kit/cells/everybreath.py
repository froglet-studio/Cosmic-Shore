"""Inside a leaf, coming in the way the air does: between the two lips of a pore, into the round chamber under it, and on.

The skin is a jigsaw with twenty pores in it, some wide open, some half shut, some closed for the night. Under every pore the leaf
keeps a room empty. Round the rooms hangs a net of loose cells, each with four hollow arms, and each arm meets the arm of the next
cell end to end, so one tunnel runs through the whole leaf. Below, close round the core, the tall cells stand packed in the light.
"""
import math

import numpy as np
from scipy.spatial import SphericalVoronoi

import land
import room
import world as W

KEY = "everybreath"
SEED = 611
NAME = "Every Breath"
DESCRIPTION = "The inside of a leaf, entered as the air enters it. Slip between the lips of an open pore, drop into the round room below, then take any hollow arm. They all meet, and one tunnel runs through the whole leaf."
ORIGIN = {
    "maker": "a living plant whose one leaf has closed round the core, and which opens and shuts its pores as the light moves",
    "today": "plants grow, are eaten and grow back; no part of one opens or closes",
    "needs": "a plant with pores that open while a cell is calm and shut when it is in a frenzy, so the way in changes",
}
NET, TALL_CELL, LIP = W.JADE, W.RUBY, W.GOLD
PHI = (1 + 5 ** 0.5) / 2
TILT = W.frame([0.31, 0.52, 0.80], [0.70, 0.45, -0.56])
SKIN, HANG = 1062.0, 772.0


def turned(vs):
    return [TILT @ W.unit(np.array(v, float)) for v in vs]


# a pore over each face of a twenty-sided solid, a loose cell at the middle of each edge: so three arms ring every chamber
CORNERS = turned([v for a in (-1, 1) for b in (-PHI, PHI) for v in ((0, a, b), (a, b, 0), (b, 0, a))])
PORES, LINKS = [], []
for _i in range(12):
    for _j in range(_i + 1, 12):
        if CORNERS[_i] @ CORNERS[_j] < 0.4:
            continue
        LINKS.append(W.unit(CORNERS[_i] + CORNERS[_j]))
        PORES += [W.unit(CORNERS[_i] + CORNERS[_j] + CORNERS[_k]) for _k in range(_j + 1, 12) if min(CORNERS[_i] @ CORNERS[_k], CORNERS[_j] @ CORNERS[_k]) > 0.4]
GAPE = [(78, 78, 34, 78, 4)[k % 5] for k in range(20)]           # half the width of each opening


def nodes():
    rng = np.random.default_rng(SEED)
    return [W.unit(d + 0.075 * rng.normal(size=3)) * (HANG + rng.uniform(-62, 62)) for d in LINKS]


NODES = nodes()
ARMS = [(i, j) for i in range(30) for j in range(i + 1, 30) if LINKS[i] @ LINKS[j] > 0.75]


def axes(k):
    d = PORES[k]
    a, b = W.tangent_pair(d)
    e = 2.4 * k
    return d, a * math.cos(e) + b * math.sin(e), b * math.cos(e) - a * math.sin(e)


def hose(w, P, R, sides, dom, up, lattice=False):
    """A hollow pipe down the line P whose half-width at each point is R, as a lattice with every second pane of every second row left out."""
    P, R = np.asarray(P, float), np.asarray(R, float)
    for i in range(len(P) - 1):
        t = P[i + 1] - P[i]
        c, r = (P[i] + P[i + 1]) / 2, (R[i] + R[i + 1]) / 2
        u = W.unit(up - W.unit(t) * (up @ W.unit(t)))
        v = np.cross(W.unit(t), u)
        for s in range(sides):
            if lattice and i % 2 and s % 2:
                continue
            e = math.tau * (s + 0.5) / sides
            o = u * math.cos(e) + v * math.sin(e)
            run = t + o * (R[i + 1] - R[i])
            w.plate(c + o * r, np.cross(np.cross(run, o), run), run, (2 * r * math.tan(math.pi / sides) * 0.90, 8, np.linalg.norm(run) * 0.92), dom)


def lips(w):
    """Two bent sausages joined at their ends. Full of water they bow apart and the pore is open."""
    for k in range(20):
        d, g, h = axes(k)
        for s in (-1, 1):
            t = np.linspace(-1, 1, 11)
            R = 25 + 22 * (1 - t ** 2) ** 0.7
            off = R * 0.98 + GAPE[k] * (1 - t ** 2)
            P = np.array([W.unit(d * SKIN + g * 182 * q + h * s * f) * SKIN for q, f in zip(t, off)])
            w.part = "lip"
            hose(w, P, R, 7, LIP, d)
            if GAPE[k] > 20:                                     # the hard edge that meets its twin when the pore shuts
                w.part = "ledge"
                E = np.array([W.unit(d * SKIN + g * 182 * q + h * s * (f - r - 9)) * (SKIN + 20) for q, f, r in zip(t[2:-2], off[2:-2], R[2:-2])])
                w.rod(E, 12, 8, 32, W.BLUE, normal=lambda c: W.unit(c))
        w.sow(d * (SKIN - 4) + g * 262, -d, W.CLIMB)
        if k % 2:
            w.sow(d * (SKIN - 4) - g * 262, -d, W.BASKET)


def skin(w):
    """The jigsaw: cells whose edges wander into each other, drawn as ridges so the light comes through."""
    w.part = "ridge"
    V = SphericalVoronoi(np.array([W.unit(p) for p in W.fibonacci(92)]))
    V.sort_vertices_of_regions()
    S = np.array(PORES)
    done = set()
    for reg in V.regions:
        for x, y in zip(reg, reg[1:] + reg[:1]):
            if (min(x, y), max(x, y)) in done:
                continue
            done.add((min(x, y), max(x, y)))
            p, q = V.vertices[x], V.vertices[y]
            side = W.unit(np.cross(p, q))
            L = math.acos(np.clip(p @ q, -1, 1)) * SKIN
            waves = max(1, round(L / 170))
            pts = [W.unit(p + (q - p) * t + side * 0.028 * math.sin(math.tau * waves * t)) * (SKIN + 14) for t in np.linspace(0, 1, 9 * waves + 1)]
            run = []
            for c in pts + [None]:
                if c is None or (S @ W.unit(c)).max() > math.cos(0.225):
                    if len(run) > 3:
                        w.rod(np.array(run), 15, 8, 40, W.BLUE, normal=lambda c: W.unit(c))
                    run = []
                else:
                    run.append(c)


def net(w):
    """The loose cells: a ball with no wall where an arm leaves it, and a pale seam where two arms touch."""
    for i, j in ARMS:
        p, q = NODES[i], NODES[j]
        t = np.linspace(0, 1, 10)
        bow = W.unit(p + q) * 34
        P = np.array([p + (q - p) * (0.155 + 0.69 * s) + bow * math.sin(math.pi * s) for s in t])
        R = 35 + 30 * np.abs(2 * t - 1) ** 1.9
        w.part = "arm"
        hose(w, P, R, 6, NET, W.unit(p + q), True)
        w.part = "seam"
        a = W.unit(q - p)
        u = W.unit(W.unit(p + q) - a * (a @ W.unit(p + q)))
        v = np.cross(a, u)
        for s in range(7):
            e = math.tau * s / 7
            o = u * math.cos(e) + v * math.sin(e)
            w.plate((P[4] + P[5]) / 2 + o * 48, o, np.cross(a, o), (12, 7, 38), W.BLUE)
    w.part = "cap"                                               # the outer cheek of each ball, between its arms
    for i, p in enumerate(NODES):
        d = W.unit(p)
        a, b = W.tangent_pair(d)
        for r, n, lift in ((21, 5, 72), (50, 9, 58)):
            for m in range(n):
                e = math.tau * m / n
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(p + d * lift + o * r, W.unit(d * lift + o * r * 1.2), np.cross(d, o), (27, 8, math.tau * r / n * 0.84), NET)
        w.sow(p + d * 82, d, (W.BED, W.WATER)[i % 2])


def tall(w):
    """The palisade: hollow columns, shoulder to shoulder, with green beads up the inside wall of each."""
    S = np.array(PORES)
    for i, d in enumerate(W.fibonacci(112)):
        near = (S @ d).max()
        a, b = W.tangent_pair(d)
        high = 640 - 95 * max(0, (near - 0.93) / 0.07) + 16 * math.sin(2.3 * i)       # lower under a pore, so the room is round
        w.part = "column"
        rows = 4 if high > 590 else 3
        zs = np.linspace(440, high, rows + 1)
        for q in range(rows):
            z = (zs[q] + zs[q + 1]) / 2
            r = 35 * z / 520
            for s in range(6):
                if (s + q + i) % 6 == 0:
                    continue
                e = math.tau * s / 6 + i
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(d * z + o * r, o, d, (r * 1.02, 8, (zs[q + 1] - zs[q]) * 0.92), TALL_CELL)
        w.part = "crown"
        for s in range(6):
            e = math.tau * s / 6 + i
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(d * (high + 10) + o * 27, W.unit(d + o * 0.8), np.cross(d, o), (18, 7, 24), W.BLUE)
        if i % 4 == 0:
            w.sow(d * (high + 20), d, W.LEDGE)


def build(w):
    lips(w)
    net(w)
    tall(w)
    skin(w)
    land.first(w, "lip", "arm")
    room.open_starts(w)


def eye(p, q, fov=90, up=None):
    s = {"pos": np.asarray(p).round(1).tolist(), "target": np.asarray(q).round(1).tolist(), "fov": fov}
    return s if up is None else dict(s, up=np.asarray(up).round(3).tolist())


_D, _G, _H = axes(0)
_I, _J = ARMS[7]
_P, _Q = NODES[_I], NODES[_J]
SHOTS = {
    "whole": eye(LINKS[4] * 1040, LINKS[4] * 300, 104, _G),
    "pore": eye(_D * 860 + _G * 90, _D * 1062, 96, _G),
    "chamber": eye(_D * 990 + _G * 60, _D * 640 - _G * 90, 100, _G),
    "arm": eye(_P + (_Q - _P) * 0.10, _Q, 96, W.unit(_P)),
    "under": eye(W.unit(_D + _G * 0.42) * 900, W.unit(_D - _G * 0.35) * 780, 92, _D),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Foam", "cytoplasm": ("Drop", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.6},
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Glasscud", "Time"), ("Wisp", "Space"), ("Spore", "Mass"), ("Isopod", "Charge"), ("Plume", "Time"))]
HIVES = []
