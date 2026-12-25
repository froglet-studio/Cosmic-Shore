"""The bone out of a cuttlefish, which is not a bone but a building.

It has floors, and between the floors are walls as thin as paper, and every wall winds, because a wall that winds will not fold. Nobody lived in it.
The animal pumped the rooms dry to go up and let the sea back in to go down, and it added a floor whenever it had grown enough to need one. When it died
the rooms were dry, so the bone went up and stayed up, and one day it came ashore and somebody gave it to a budgerigar.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "risesink"
SEED = 977
NAME = "Rise and Sink"
DESCRIPTION = "The bone of a cuttlefish, bent round the core in three storeys of winding corridors with paper walls. Pick a corridor and follow it from one end of the bone to the other, or drop through a hole in the floor and carry on downstairs."
ORIGIN = {
    "maker": "a cuttlefish, one floor at a time, and it pumped the rooms dry to float",
    "today": "a creature's body stays standing when its crystals are taken",
    "needs": "a creature that lays down a new floor each time it has grown",
}
SHIELD, FLOOR, WALL = W.TEAMS
DECKS = (478.0, 640.0, 810.0, 985.0)
SWEEP = math.radians(306)
ROWS = 5


def frame():
    n = W.unit(np.array([0.28, 0.93, 0.22]))
    a, _ = W.tangent_pair(n)
    return a, np.cross(n, a), n


_a, _b, _n = frame()


def at(s, v, r):
    """A place in the bone: s from the old end to the new, v from edge to edge, r out from the core."""
    q = s * SWEEP
    return r * (math.cos(v) * (_a * math.cos(q) + _b * math.sin(q)) + math.sin(v) * _n)


def half(s, k):
    """Half the width of floor k at s, as an angle: a leaf shape, blunt at the new end. Each floor starts further along than the one below."""
    t = (s - 0.075 * k) / (1 - 0.075 * k)
    return 0.0 if t <= 0 or t >= 1 else 0.72 * min(1.0, 2.5 * t) ** 0.7 * min(1.0, 6.0 * (1 - t)) ** 0.5


def bend(s, row, k):
    """Where wall `row` of storey k runs at s, as a share of the half width: it winds, and its neighbour winds with it."""
    return (2 * row / (ROWS - 1) - 1) * 0.90 + 0.15 * math.sin(s * 52 + 1.9 * k) + 0.045 * math.sin(s * 101 + row + k)


def holes():
    rng = np.random.default_rng(SEED)
    out = []
    for k in (1, 2, 3):
        for j in range(5):
            s = 0.24 + 0.16 * j + 0.03 * rng.random()
            row = rng.integers(0, ROWS - 1)
            v = (bend(s, row, k - 1) + bend(s, row + 1, k - 1)) / 2 * half(s, k)
            out.append((k, at(s, v, DECKS[k])))
    return out


HOLES = holes()


def around(w):
    """What the owner of the bone left behind the last time it was frightened: ink, still curling."""
    e = setting.Empty(w, W.unit(np.array(SHOTS["whole"]["pos"])), 420)
    a = W.unit([0.3, 1.0, 0.4])
    way = lambda p: np.cross(a, p) + 280 * a * math.sin(p[0] / 210) + 0.35 * p * math.cos(p[2] / 190)
    for k, L in enumerate(e.lines(17, way, 640, 110, 260, 280)):
        setting.ink(w, L, SHIELD if k % 4 else WALL, wide=78, seed=k)


def build(w):
    rng = w.rng
    for k, r in enumerate(DECKS):
        w.part = "floor" if k < 3 else "shield"
        n = round(SWEEP * r / 74)
        for i in range(n):
            s = (i + 0.5) / n
            h = half(s, k)
            c = round(2 * h * r / 74)
            if c < 2:
                continue
            for j in range(c):
                v = h * (2 * (j + 0.5) / c - 1)
                p = at(s, v, r)
                if any(q == k and np.linalg.norm(p - m) < 92 for q, m in HOLES):
                    continue
                u = W.unit(p)
                along = W.unit(at(s + 0.002, v, r) - p)
                lift = 0.0 if k < 3 else 7 * ((i * 3 + j * 5) % 4)            # the back of it is all pimples
                rim = j in (0, c - 1)
                w.plate(p + u * lift, u, along, (2 * h * r / c * 0.95, 6 if k < 3 else 9, 70), W.BLUE if rim and i % 2 else SHIELD if k == 3 else FLOOR)
    for k in range(3):
        lo, hi = DECKS[k] + 6, DECKS[k + 1] - 6
        for row in range(ROWS):
            pts = []
            s = 0.075 * (k + 1) + 0.01
            while s < 0.992:
                h = half(s, k + 1)
                pts.append(at(s, bend(s, row, k) * h, 1.0))
                s += 0.0035
            pts = np.array(pts)
            mid = (lo + hi) / 2
            line = np.asarray(W.resample(pts * mid, 50))
            for i in range(len(line) - 1):
                p, q = line[i], line[i + 1]
                g = q - p
                long = np.linalg.norm(g)
                u = W.unit(p + q)
                side = W.unit(np.cross(u, g))
                if (i + 5 * row + 3 * k) % 17 in (0, 1):                     # and doors from one corridor to the next
                    continue
                for m in range(3):
                    f = (m + 0.5) / 3
                    w.part = "wall"
                    w.plate(u * (lo + (hi - lo) * f), side, g, ((hi - lo) / 3 * 0.95, 4.5, long * 0.96), W.BLUE if m == 1 and i % 4 == 0 else WALL)
                if i % 2 == 0:
                    w.part = "ledge"                                      # a day's growth shows as a ledge, on both faces
                    for m in (1, 2):
                        for face in (-1, 1):
                            w.plate(u * (lo + (hi - lo) * m / 3) + side * face * 9, u, g, (12, 4, long * 1.7), W.BLUE if m == 1 else WALL)
    w.part = "spike"                                                      # the point at the tail, that the animal reverses into things
    tail, back = at(0.03, 0.0, DECKS[0]), W.unit(at(0.0, 0.0, 1.0) - at(0.05, 0.0, 1.0))
    x, y = W.unit(tail), np.cross(back, W.unit(tail))
    for i in range(7):
        for j in range(6):
            q = math.tau * j / 6 + 0.26 * i
            o = x * math.cos(q) + y * math.sin(q)
            fat = 46 * (1 - i / 7.6)
            w.plate(tail + x * 40 + back * (34 * i - 10) + o * fat, W.unit(o + back * 0.2), back, (fat * 0.98, 6, 33), W.BLUE if (i + j) % 6 == 0 else SHIELD)
    w.part = "drop"                                                       # the last of the sea, still in the oldest rooms
    for k in range(110):
        s, lay = 0.12 + 0.5 * rng.random() ** 1.6, int(rng.integers(0, 3))
        row = int(rng.integers(0, ROWS - 1))
        if half(s, lay + 1) < 0.2:
            continue
        v = (bend(s, row, lay) + bend(s, row + 1, lay)) / 2 * half(s, lay + 1)
        p = at(s, v, DECKS[lay] + 34)
        r = 15 + 9 * rng.random()
        for o in W.fibonacci(8):
            x, _y = W.tangent_pair(o)
            w.plate(p + o * r * 0.9, o, x, (r * 1.02, r * 0.2, r * 1.02), SHIELD)
    for k in range(24):
        s = 0.2 + 0.74 * (k + 0.5) / 24
        p = at(s, half(s, 3) * (0.93 if k % 2 else -0.93), DECKS[3] + 42)
        w.sow(p, W.unit(p), (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
    land.first(w, "wall", "ledge")
    room.open_starts(w)
    around(w)


def eye(p, q, fov=92, up=None):
    s = {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov}
    if up is not None:
        s["up"] = np.asarray(up, float).round(3).tolist()
    return s


def lane(s, row, k):
    return at(s, (bend(s, row, k) + bend(s, row + 1, k)) / 2 * half(s, k + 1), (DECKS[k] + DECKS[k + 1]) / 2)


SHOTS = {
    "whole": eye(at(1.03, 0.62, 1120), at(0.80, 0.0, 420), 100, _n),
    "storeys": eye(at(1.055, 0.10, 760), at(0.93, 0.0, 740), 104, W.unit(at(1.05, 0, 1.0))),
    "lane": eye(lane(0.50, 1, 1), lane(0.545, 1, 1), 104, W.unit(lane(0.50, 1, 1))),
    "side": eye(at(0.45, 1.25, 1000), at(0.55, 0.2, 700), 96, _n),
    "tail": eye(at(-0.10, 0.25, 900), at(0.12, 0.0, 560), 96, _n),
}
PARTS = {"nucleus": "Windings", "membrane": "Kelp", "cytoplasm": ("Drop", "layers"), "sky": "Starfield"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlowThreads", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Space", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Charge"), ("Wisp", "Space"), ("Glasscud", "Time"), ("Isopod", "Mass"), ("Plume", "Time"))]
HIVES = []
