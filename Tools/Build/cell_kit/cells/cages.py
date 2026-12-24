"""Eight open cages, each with a smaller one inside it, among six many-armed stinkhorns, on the husks they burst from.

All of it that has form is a plant (Tools/Build/fungi_figures.py): Lattice Cages of the wide Space form with Time ones
hung above their hearts, and Devil's Fingers between them. The world laid here is the split husks, the cords that join
them, and the swarm of small motes that every cage breathes out, which is the line to fly: in by one window, out by another.
"""
import math

import numpy as np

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


C0 = W.unit(np.array([1.0, 1, 1]))
SHOTS = {
    "whole": {"azimuth": 24, "elevation": 22, "radius": 1010, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "window": {"pos": (C0 * MIDDLE + np.array([250, -40, -150])).tolist(), "target": (C0 * MIDDLE).tolist(), "fov": 74},
    "inside": {"pos": (C0 * (MIDDLE - 40) + np.array([-110, 60, 60])).tolist(), "target": (C0 * (MIDDLE + 50)).tolist(), "fov": 92},
    "fingers": {"pos": [560, 170, 250], "target": [590, -20, -20], "fov": 84},
}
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
