"""Fan palms as flat as a hand, every one turned a little from the last, so the wood opens and shuts like a blind.

A traveller's palm keeps all its leaves in one plane. Seen edge on it is a line; seen face on it is a wheel wider than the
core. They stand along a winding row, each a few degrees round from its neighbour, so a pilot who flies the row passes
wheel, slats, line, slats, wheel. The leaf stalks cross at the foot like fingers.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "travellers"
SEED = 263
NAME = "Traveller's Fans"
DESCRIPTION = "Eighteen palms spread flat fans wider than a hangar, each turned a little from the last. Fly the row as the fans open and close, and slip between the slats."
ORIGIN = {
    "maker": "living palms that turn their flat fans to the light, each shading the next one round a little further",
    "today": "Frond and BirdOfParadise grow flat sprays from one crystal, but no plant looks at what its neighbour does",
    "needs": "a plant that reads the facing of the nearest of its kind and grows turned a few degrees on from it",
}
N = 18
TILT = W.frame([0.30, 0.52, 0.80], [0.9, 0.1, -0.4]).T


def spot(k):
    """Along a seam like a tennis ball's, which visits the whole core and never crosses itself. (direction, travel)."""
    def at(t):
        a = t * math.tau
        p = np.array([math.cos(a) + 0.42 * math.cos(3 * a), math.sin(a) - 0.42 * math.sin(3 * a), 1.30 * math.sin(2 * a)])
        return W.unit(p) @ TILT
    t = (k + 0.5) / N
    d = at(t)
    g = at(t + 0.004) - at(t - 0.004)
    return d, W.unit(g - d * np.dot(g, d))


def blade(w, a, g, face, L, wide, dom, k):
    """A banana leaf, torn by wind along its veins into strips that hang from the rib a little unevenly."""
    s = np.cross(face, g)
    n = max(6, int(L / 24))
    w.part = "rib"
    w.rod([a + g * L * t for t in np.linspace(0, 1, 8)], 6.5, 6, 31, W.BLUE, normal=face, taper=lambda t: 1.15 - 0.7 * t)
    w.part = "blade"
    for j in range(n):
        t = (j + 0.5) / n
        half = wide * math.sin(math.pi * (0.10 + 0.84 * t)) ** 0.6
        for m in (-1, 1):
            if (j * 5 + k * 3 + (m > 0)) % 13 == 0:
                continue
            h = W.unit(s * m + g * 0.34 + face * 0.13 * math.sin(j * 1.7 + k + m))
            w.plate(a + g * L * t + h * (4 + half / 2), W.unit(face - h * np.dot(face, h)), h, (L / n * 0.80, 2.4, half), dom)


def palm(w, k):
    d, go = spot(k)
    side = np.cross(d, go)
    turn = k * math.tau / 9 * 0.5                               # half a turn in nine palms
    face = go * math.cos(turn) + side * math.sin(turn)
    flat = np.cross(face, d)
    dom = W.TEAMS[k % 3]
    H = 150 + 80 * (0.5 + 0.5 * math.sin(k * 2.2))
    w.part = "trunk"
    T.stem(w, [d * (T.FLOOR + 4 + (H + 20) * t) for t in np.linspace(0, 1, 8)], lambda t: 21 - 5 * t, 8, 17, lambda j, i: W.BLUE if j % 4 == 0 else dom, thick=6)
    hub = d * (T.FLOOR + H + 14)
    n = 15
    for i in range(n):
        a = (i - (n - 1) / 2) / ((n - 1) / 2) * 1.62
        g = d * math.cos(a) + flat * math.sin(a)
        start = hub - flat * math.sin(a) * 24 + face * (5 if i % 2 else -5) - d * (4 + 9 * abs(a))
        stalk = 175 + 18 * math.cos(a)
        w.part = "stalk"
        w.rod([start + g * stalk * t for t in np.linspace(0, 1, 6)], 11, 7, 34, dom, normal=face, taper=lambda t: 1.25 - 0.55 * t)
        room = 1140 - np.linalg.norm(start + g * stalk)
        blade(w, start + g * stalk, W.unit(g - d * 0.05), face * (1 if i % 2 else -1), min(265, max(110, room * (1.0 if abs(a) < 0.8 else 1.5))), 37, dom, i + k)
    w.part = "flower"
    for m in (-1, 1):                                           # stacked boat shaped bracts, one on each face
        for j in range(5):
            t = j / 5
            g = W.unit(flat * (1 if j % 2 else -1) + d * 0.75)
            w.plate(hub + face * m * (24 + 5 * j) + d * (8 + 21 * j) + g * 21, face, g, (13 - 1.5 * j, 6, 40 - 4 * j), W.TEAMS[(k + 1) % 3])
    w.sow(hub + d * 70, d, W.LEDGE)
    for m in (-1, 1):
        w.sow(d * (T.FLOOR + H * 0.6) + face * m * 28, W.unit(face * m + d * 0.4), W.CLIMB)
        for q in (-1, 1):
            b = T.ground(d, W.unit(face * m + flat * q * 0.8), 92, 2)
            w.sow(b, b, W.BED)
    w.part = "root"
    for i in range(8):
        o = T.round_about(d, i * math.tau / 8 + k)
        w.rod([T.ground(d, o, 24 + 58 * t, 4 + 18 * (1 - t) ** 2) for t in np.linspace(0, 1, 5)], 7, 6, 20, dom, normal=W.unit, taper=lambda t: 1.1 - 0.6 * t)
    w.sow(T.ground(d, go, 125, 2), d, W.WATER)


def build(w):
    for k in range(N):
        palm(w, k)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, blade=W.TEAMS[0], stalk=W.TEAMS[2], trunk=W.TEAMS[1], root=W.TEAMS[1], flower=W.TEAMS[1])


D0, G0 = spot(4)
D1, _g = spot(6)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 24, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "row": {"pos": (D0 * 880 - G0 * 260).tolist(), "target": (D1 * 780).tolist(), "fov": 92},
    "slats": {"pos": (D0 * 690 + np.cross(D0, G0) * 190 + G0 * 120).tolist(), "target": (D0 * 780).tolist(), "fov": 94},
    "foot": {"pos": (D0 * 520 - G0 * 170).tolist(), "target": (D0 * 720).tolist(), "fov": 90},
}
PARTS = {"nucleus": "Totempole", "membrane": "Palacebyelephant", "cytoplasm": ("Teahouse", "streams"), "sky": "Shafts"}
FLORA = [
    {"species": "BirdOfParadise", "element": "Time", "count": 12, "cap": 16, "sites": W.BED, "scale": 1.0},
    {"species": "Monstera", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.0},
    {"species": "Heliconia", "element": "Mass", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.0},
    {"species": "AirPlant", "element": "Time", "count": 10, "cap": 14, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Lotus", "element": "Space", "count": 8, "cap": 10, "sites": W.WATER, "scale": 0.8},
    {"species": "Saxifrage", "element": "Charge", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Toucan", "Time"), ("Toucan", "Mass"), ("Toucan", "Charge"), ("SugarGlider", "Time"), ("Hummingbird", "Space"), ("TreeFrog", "Time"), ("Gecko", "Time"))]
HIVES = [("Bee Hive", "Space")]
