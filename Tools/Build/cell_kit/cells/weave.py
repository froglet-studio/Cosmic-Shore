"""Six tunnels woven over and under one another into a ball, as cane is woven. Each is a closed loop round the whole world,
and wherever two of them touch there is a hatch from one road down into the other.
"""
import itertools
import math

import numpy as np

import land
import quilt as Q
import world as W

KEY = "weave"
SEED = 191
NAME = "Woven Roads"
DESCRIPTION = "Six tunnels plaited over and under one another into a ball. Each one is a loop with no end. Wherever two touch, a round hatch lets you drop from the road you are on into the one beneath."
ORIGIN = {
    "maker": "woven by six burrowers that set off together, each going over the first road it met and under the next",
    "today": "the world lays the tunnels; burrowers in the game leave no walls behind them",
    "needs": "a burrower that lines its way and climbs over a tunnel it did not dig",
}
MIDDLE, SWAY, BORE = 906.0, 122.0, 106.0
TURN = W.frame([0.36, 0.48, 0.8], [-0.3, 0.86, -0.4])
RINGS, MANY = 95, 12


def poles():
    """The six axes of an icosahedron: one for each road, which runs round the great circle between them."""
    g = (1 + 5 ** 0.5) / 2
    V = np.array([(0, 1, g), (0, 1, -g), (1, g, 0), (1, -g, 0), (g, 0, 1), (-g, 0, 1)], float)
    return W.unit(V) @ TURN.T


POLES = poles()


def roads():
    """[(u, v, sign)] so that each road, at height MIDDLE + sign * SWAY * cos(5 * turn), goes over and under by turns."""
    frames, meets = [], []
    for i, n in enumerate(POLES):
        u = W.unit(np.cross(n, POLES[(i + 1) % 6]))            # a crossing, so that crossings fall at every tenth of a turn
        frames.append((u, np.cross(n, u)))
    for i, j in itertools.combinations(range(6), 2):
        x = W.unit(np.cross(POLES[i], POLES[j]))
        for s in (1, -1):
            c = [math.cos(5 * math.atan2(s * x @ frames[k][1], s * x @ frames[k][0])) for k in (i, j)]
            meets.append((i, j, s * x, round(c[0]), round(c[1])))
    for signs in itertools.product((1, -1), repeat=6):
        if all(signs[i] * a == -signs[j] * b for i, j, _, a, b in meets):
            return [(u, v, s) for (u, v), s in zip(frames, signs)], meets
    raise ValueError("no way to weave them")


ROADS, MEETS = roads()


def at(k, t):
    """The middle of road k at turn t, and which way it runs."""
    u, v, s = ROADS[k]
    p = lambda a: (u * math.cos(a) + v * math.sin(a)) * (MIDDLE + s * SWAY * math.cos(5 * a))
    return p(t), W.unit(p(t + 1e-3) - p(t - 1e-3))


def build(w):
    rng = w.rng
    seats = []

    def spot(k, t, f):                                         # a point of the wall of road k
        c, go = at(k, t)
        up = W.unit(W.unit(c) - go * (W.unit(c) @ go))
        return c + (up * math.sin(f) + np.cross(go, up) * math.cos(f)) * BORE

    hatch = [x for _, _, x, _, _ in MEETS]
    for k in range(6):
        colour = W.TEAMS[k % 3]
        for m in range(RINGS):
            t = math.tau * (m + 0.5) / RINGS
            c, go = at(k, t)
            up = W.unit(W.unit(c) - go * (W.unit(c) @ go))
            side = np.cross(go, up)
            tenth = (t / math.tau * 10 + 0.5) % 1 - 0.5        # 0 at a crossing, half way between two at +-0.5
            window = abs(abs(tenth) - 0.5) * math.tau * MIDDLE / 10
            w.part = "road"
            for q in range(MANY):
                f = math.tau * (q + 0.5 * (m % 2)) / MANY
                o = up * math.sin(f) + side * math.cos(f)
                p = c + o * BORE
                if any(np.linalg.norm(p - x * (p @ x)) < 84 and p @ x > 0 and abs(o @ up) > 0.6 and abs(p @ x - MIDDLE) < 60 for x in hatch):
                    continue
                if window < 100 and abs(o @ side) > 0.55 and ((o @ side) > 0) == (int(t / math.tau * 10) % 2 == 0):
                    continue                                   # a long window half way, by turns on the left and the right
                run = spot(k, t + math.pi / RINGS, f) - spot(k, t - math.pi / RINGS, f)
                step = np.linalg.norm(run)                     # shorter inside a bend, longer outside it
                if w.plate(p, o, run, (math.tau * BORE / MANY * 0.9, 9, step * 0.88), W.BLUE if m % 9 == 4 and abs(tenth) > 0.2 else colour):
                    seats.append((p, -o, abs(tenth)))
    w.part = "hatch"
    for i, j, x, _, _ in MEETS:
        w.ring(x * MIDDLE, x, 88, 15, 34, 18, W.BLUE)
        for s in (1, -1):
            w.ring(x * (MIDDLE + s * 25), x, 104, 14, 9, 18, W.TEAMS[(i if s > 0 else j) % 3])
    w.part = "sill"                                            # rims round the long windows
    for k in range(6):
        for h in range(10):
            t0 = math.tau * (h + 0.5) / 10
            s = 1 if h % 2 == 0 else -1
            for q in range(26):
                pts = []
                for f in (math.tau * q / 26, math.tau * (q + 1) / 26):
                    c, go = at(k, t0 + 118 * math.cos(f) / MIDDLE)
                    up = W.unit(W.unit(c) - go * (W.unit(c) @ go))
                    side = np.cross(go, up) * s
                    a = 0.92 * math.sin(f)
                    pts.append(c + (side * math.cos(a) + up * math.sin(a)) * (BORE + 9))
                L = np.linalg.norm(pts[1] - pts[0])
                w.plate((pts[0] + pts[1]) / 2, W.unit((pts[0] + pts[1]) / 2 - at(k, t0)[0]), pts[1] - pts[0], (14, 12, L * 0.86), W.BLUE)
    w.part = "basket"                                          # a finer weave over the core: the same six ways, three strands to each
    for k in range(6):
        u, v, s = ROADS[k]
        for lane in (-1, 0, 1):
            for m in range(66):
                a = math.tau * (m + 0.5) / 66
                r = 494 + s * 17 * math.cos(5 * a)
                d = u * math.cos(a) + v * math.sin(a)
                p = W.unit(d + POLES[k] * lane * 0.098) * r
                w.plate(p, W.unit(p), -u * math.sin(a) + v * math.cos(a), (40, 9, 43), W.BLUE if lane == 0 else W.TEAMS[(k + 1) % 3])
        for e in (1, -1):
            w.sow(POLES[k] * e * 446, POLES[k] * e, W.BED)
            for h in range(3):
                f = math.tau * h / 3
                x = W.unit(POLES[k] * e + 0.12 * (u * math.cos(f) + v * math.sin(f)))
                w.sow(x * 446, x, W.LEDGE)
    w.part = "knot"                                            # a hanging knot of three rings in each of the twelve open places
    for k, e in itertools.product(range(6), (1, -1)):
        c = POLES[k] * e * 850
        u, v = W.tangent_pair(POLES[k])
        for h in range(3):
            f = math.pi * h / 3
            w.ring(c, u * math.cos(f) + v * math.sin(f), 62 + 9 * h, 13, 11, 16 + 2 * h, W.TEAMS[(k + h) % 3])
        w.sow(c - POLES[k] * e * 80, -POLES[k] * e, W.WATER)
    P = np.array([p for p, _, _ in seats])
    order = rng.permutation(len(seats))
    for i, j in enumerate(Q.spaced(P[order], 185, 110)):
        p, n, _ = seats[order[j]]
        w.sow(p + n * 6, n, (W.CLIMB, W.BASKET)[i % 2])
    land.first(w, "sill", "hatch")


def eye(at_, to, fov=84):
    return {"pos": np.asarray(at_, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


_x = MEETS[4][2]
SHOTS = {
    "whole": {"azimuth": -91, "elevation": -9, "radius": 1010, "distance": 1.0, "centreOrigin": True, "fov": 48},
    "road": eye(at(0, 0.02)[0], at(0, 0.42)[0], 92),
    "window": eye(at(1, math.tau * 0.045)[0], at(1, math.tau * 0.16)[0] * 0.93, 94),
    "inside": eye(POLES[2] * 700, W.unit(POLES[2] * 0.2 + POLES[4]) * 760, 96),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Barb", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 9, "cap": 12, "sites": W.WATER, "scale": 1.2},
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 0.8},
    {"species": "TubeWorm", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 1.0},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.2},
    {"species": "GhostBells", "element": "Space", "count": 7, "cap": 9, "sites": W.BASKET, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Harvestman", "Time"), ("Olm", "Mass"), ("Flittermouse", "Charge"), ("Wisp", "Space"), ("Beetle", "Time"))]
HIVES = []
