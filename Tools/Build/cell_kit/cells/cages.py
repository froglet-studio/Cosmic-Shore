"""Eight open cages, each with a smaller one inside it, among six many-armed stinkhorns, on the husks they burst from.

All of it that has form is a plant (Tools/Build/fungi_figures.py): Lattice Cages of the wide Space form with Time ones
hung above their hearts, and Devil's Fingers between them. The world laid here is the split husks, the cords that join
them, and the swarm of small motes that every cage breathes out, which is the line to fly: in by one window, out by another.
On the core lie the eggs the next ones will come from, at every age: whole, split, and with a little cage standing half out.
"""
import math

import numpy as np

import detail as D
import world as W
from ground import FLOOR, arc, cord, husk, neighbours, tour

KEY = "cages"
SEED = 9
NAME = "Lantern Cages"
DESCRIPTION = "Eight great open cages with a light at the heart of each. Fly in by one window, round the smaller cage inside, and out by another toward the arms of the devil's fingers."
ORIGIN = {
    "maker": "living plants: each cage burst whole from a husk at its foot and unfolded round its crystal",
    "today": "Lattice Cage and Devils Fingers grow at this cell's PlantScale; husks, cords and motes are laid by the world",
    "needs": "a plant that grows folded in a husk and opens all at once when it is ripe",
}
CORNERS = [W.unit(np.array([a, b, c], float)) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
FACES = [np.array(v, float) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1))]
BIG, SMALL = 5.4, 3.2
FOOT = 24.59                      # how high the Lattice Cage's crystal stands at scale 1 (author_figure_flora_assets.py)
MIDDLE = FLOOR + 2 * FOOT * BIG
LIFT = 98.0                       # the small cage hangs this far above the big one's crystal, so both lights show


def mote(w, at, turn, dom, g):
    d = W.unit(at)
    u, v = W.tangent_pair(d)
    o = u * math.cos(turn) + v * math.sin(turn)
    w.add(at, W.frame(o, d), (6 * g, 6 * g, 9 * g), W.BLUE)
    for m in (-1, 1):
        w.plate(at + np.cross(d, o) * m * 9 * g + d * 2 * g, W.unit(d - np.cross(d, o) * m * 0.5), o, (9 * g, 1.6, 13 * g), dom)


def egg(w, d, size, age, dom, turn):
    """A stinkhorn's egg on its roots. age 0: whole, netted. 1: split at the top. 2: a cage half out of it."""
    u, v = W.tangent_pair(d)
    mid = d * (430 + size * 0.8)
    round_ = lambda a: u * math.cos(a) + v * math.sin(a)
    w.part = "egg"
    for j, (lat, n) in enumerate(((-0.75, 5), (-0.1, 8), (0.55, 7), (1.15, 3))):
        if j == 3 and age:
            continue
        for k in range(n):
            o = round_(turn + (k + 0.5 * (j % 2)) * math.tau / n)
            out = W.unit(o * math.cos(lat) + d * math.sin(lat))
            up = W.unit(d * math.cos(lat) - o * math.sin(lat))
            at = mid + out * size
            if j == 2 and age:                              # the torn lip folds back
                out, up, at = W.unit(d * 0.8 - o * 0.6), W.unit(o + d * 0.8), mid + o * size * 1.12 + d * size * 0.62
            w.plate(at, out, up, (size * math.tau * max(0.42, math.cos(lat)) / n * 0.78, 3, size * 0.56), dom if j % 2 else W.BLUE)
    w.part = "root"
    for k in range(3):
        a = turn + 0.6 + k * math.tau / 3
        path = [W.unit(d * 430 + round_(a + 0.5 * t) * size * (1.0 + 2.6 * t)) * 431 for t in np.linspace(0, 1, 7)]
        w.rod(path, 6, 4, 15, W.BLUE, normal=W.unit, taper=lambda t: 1.3 - 0.8 * t)
    if age == 0:
        return
    w.part = "bud"
    r, c = size * 0.62, mid + d * size * (0.35 if age == 1 else 1.05)
    if age == 1:
        for k in range(5):
            o = round_(turn + k * math.tau / 5)
            w.plate(c + o * r * 0.5 + d * r * 0.7, W.unit(o + d), W.unit(d - o), (r * 0.5, 3, r * 0.7), dom)
        return
    for m in (-1, 1):                                       # two sets of bars winding opposite ways make the windows
        for k in range(4):
            def bar(t, m=m, k=k):
                lat, a = -1.1 + 2.3 * t, turn + k * math.tau / 4 + m * 1.1 * t
                return c + (round_(a) * math.cos(lat) + d * math.sin(lat) * 1.25) * r * (1.25 + 0.10 * m)
            w.rod([bar(t) for t in np.linspace(0, 1, 9)], 4, 4, r * 0.62, dom if m > 0 else W.BLUE)


def fly(w, at, way, dom, g):
    """What carries the spores: a fat fly with two swept wings."""
    up = W.unit(at - way * (at @ way))
    side = np.cross(up, way)
    w.part = "fly"
    w.plate(at + way * 5 * g, up, way, (6 * g, 5 * g, 6 * g), W.BLUE)
    w.plate(at - way * 5 * g, up, way, (8 * g, 6 * g, 11 * g), dom)
    for m in (-1, 1):
        w.plate(at + side * m * 13 * g + up * 6 * g - way * 5 * g, W.unit(up - side * m * 0.5), W.unit(side * m + up * 0.5 - way * 0.7), (7 * g, 1.6, 18 * g), W.BLUE)


def patch(w, rng):
    room = D.Room(w)
    old, blow = D.wander(41, 1.8), D.wander(5, 1.4)
    n = 0
    for k, d in enumerate(D.scatter(rng, 240, 0.145, tries=9000)):
        size = 17 + 14 * rng.random()
        if room.free(d * (430 + size), size * 1.35, 30):
            egg(w, d, size, min(2, int(1.5 + 1.5 * old(d)[1])), W.TEAMS[n % 3], k)
            n += 1
    room.see()
    n = 0
    for c in D.scatter(rng, 60, 0.3):
        h = rng.uniform(490, 1080)
        for j in range(9):
            at = W.unit(c + 0.13 * rng.normal(size=3)) * (h + 34 * rng.normal())
            if n < 260 and 450 < np.linalg.norm(at) < 1140 and room.free(at, 22, 34):
                fly(w, at, blow(W.unit(at)), W.TEAMS[n % 3], 0.8 + 0.5 * rng.random())
                n += 1


def build(w):
    for i, d in enumerate(CORNERS):
        husk(w, d, W.TEAMS[i % 3], i * 0.9, 1.25)
        w.sow(d * FLOOR, d, W.WATER)
        w.sow(d * (MIDDLE + LIFT - FOOT * SMALL), d, W.BASKET)
    for i, d in enumerate(FACES):
        husk(w, d, W.TEAMS[(i + 1) % 3], i * 1.3, 1.0)
        w.sow(d * (FLOOR + 6), d, W.CLIMB)
    both = np.array(CORNERS + FACES)
    for k, (i, j) in enumerate(neighbours(both, 3)):
        cord(w, both[i], both[j], W.TEAMS[k % 3], k, clear=112.0)
    w.part = "mote"
    order = tour(CORNERS)
    for k in range(8):                                    # from cage to cage, a loose double file
        a, b = CORNERS[order[k]], CORNERS[order[(k + 1) % 8]]
        side = W.unit(np.cross(a, b))
        for j in range(24):
            t = 0.29 + 0.42 * (j + 0.5) / 24
            at = arc(a, b, t) * (MIDDLE + 46 * math.sin(j * 0.8)) + side * (40 + 12 * math.cos(j * 1.7)) * (1 if j % 2 else -1)
            mote(w, at, j * 0.9, W.TEAMS[(j // 2 + k) % 3], 0.8 + 0.1 * (j % 4))
    patch(w, np.random.default_rng(SEED))


C0 = W.unit(np.array([1.0, 1, 1]))
SHOTS = {
    "whole": {"azimuth": 24, "elevation": 22, "radius": 1010, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "window": {"pos": (C0 * MIDDLE + np.array([250, -40, -150])).tolist(), "target": (C0 * MIDDLE).tolist(), "fov": 74},
    "inside": {"pos": (C0 * (MIDDLE - 40) + np.array([-110, 60, 60])).tolist(), "target": (C0 * (MIDDLE + 50)).tolist(), "fov": 92},
    "fingers": {"pos": [560, 170, 250], "target": [590, -20, -20], "fov": 84},
}
PARTS = {"nucleus": "Itisagiant", "membrane": "Doorwasopen", "cytoplasm": ("Spore", "clumps"), "sky": "Fortymorepages"}
FLORA = [
    {"species": "LatticeCage", "element": "Space", "count": 8, "cap": 8, "sites": W.WATER, "scale": BIG},
    {"species": "LatticeCage", "element": "Time", "count": 8, "cap": 8, "sites": W.BASKET, "scale": SMALL},
    {"species": "DevilsFingers", "element": "Time", "count": 6, "cap": 6, "sites": W.CLIMB, "scale": 5.6},
    {"species": "DevilsFingers", "element": "Charge", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.5},
    {"species": "Earthstar", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 2.0},
    {"species": "GhostBells", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.9},
    {"species": "ReindeerLichen", "element": "Time", "count": 12, "cap": 18, "sites": W.LEDGE, "scale": 1.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Space"), ("Beetle", "Time"), ("Glasscud", "Space"), ("Weaver", "Time"), ("Salp", "Time"), ("Copepod", "Mass"))]
HIVES = []
