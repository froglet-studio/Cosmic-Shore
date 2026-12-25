"""Three suspension bridges, each closed into a ring right round the world, one over another, with the sea below.

A bridge is all in its lines: towers, a cable slung from top to top, and hangers let down from the cable to hold the road. Each ring crosses
the other two at the middle of a span, where its own cable dips lowest, so there is always room above for the next road.
"""
import math

import numpy as np

import land
import world as W

KEY = "spans"
SEED = 611
NAME = "Great Spans"
DESCRIPTION = "Three bridges run right round the world, one road above another, over a rolling sea. Shoot through the towers, weave the hangers, and cross from road to road where the spans meet."
ORIGIN = {
    "maker": "anything that spins a line from one high place to the next and lets shorter lines down from it",
    "today": "spiders' lines carry nothing below them (ECOSYSTEM 41.3)",
    "needs": "a builder that hangs one line from another",
}
F = W.frame([0.35, 0.80, 0.48], [0.9, -0.3, 0.2])
#        the ring's axis, height of its road, its colour, the colour of its cables
RINGS = [(F[:, 0], 600, W.TEAMS[0], W.TEAMS[2]), (F[:, 1], 765, W.TEAMS[1], W.TEAMS[0]), (F[:, 2], 930, W.TEAMS[2], W.TEAMS[1])]
TOWERS = 8
HALF = 46                                                      # from the middle of the road to its cables
RISE = 165                                                     # from the road to the top of a tower


def ring(k):
    """A place on ring k: (angle, height, off to the side)."""
    ax = RINGS[k][0]
    u, v = F[:, (k + 1) % 3], F[:, (k + 2) % 3]
    return lambda t, r, x=0.0: (u * math.cos(t) + v * math.sin(t)) * r + ax * x


def bridge(w, k):
    ax, R, team, rope = RINGS[k]
    at = ring(k)
    step = math.tau / TOWERS
    out = lambda c: W.unit(c - ax * (c @ ax))
    w.part = "tower"
    for q in range(TOWERS):
        t = (q + 0.5) * step
        d = at(t, 1.0)
        go = np.cross(ax, d)
        for s in (-1, 1):
            foot, top = at(t, 458, s * (HALF + 26)), at(t, R + RISE, s * HALF)
            n = max(3, round((R + RISE - 458) / 46))
            for p in range(n):
                c = foot + (top - foot) * (p + 0.5) / n
                w.plate(c, go, top - foot, (24 - 7 * p / n, 30 - 8 * p / n, np.linalg.norm(top - foot) / n * 0.95), team)
            w.plate(at(t, R + RISE + 9, s * HALF), d, go, (28, 12, 38), rope)
        for z in (R - 74, R + 62, R + 138):                      # the beams that tie the two legs
            if z > 500:
                w.plate(at(t, z), d, ax, (18, 14, 2 * HALF - 30), team)
        for z in (R + 100,):                                     # and a cross between them, high enough to fly under
            for s in (-1, 1):
                w.plate(at(t, z) + go * 9 * s, go, at(t, z + 26, s * 30) - at(t, z - 26, -s * 30), (8, 6, 70), W.BLUE)
        w.sow(at(t, R + RISE + 18, HALF), d, W.BASKET)
        w.sow(at(t, 460, HALF + 74), d, W.LEDGE)
    w.part = "cable"
    dip = lambda t: R + 14 + (RISE - 14) * abs((t / step) % 1.0 - 0.0 - 0.5 + (0.5 if (t / step) % 1.0 < 0.5 else -0.5)) ** 2 * 4
    N = TOWERS * 40
    for s in (-1, 1):
        pts = [at(math.tau * i / N, dip(math.tau * i / N), s * HALF) for i in range(N)]
        w.rod(np.array(pts), 11, 11, 44, rope, normal=lambda c: ax, closed=True)
    w.part = "hanger"
    for i in range(TOWERS * 14):
        t = math.tau * (i + 0.5) / (TOWERS * 14)
        z = dip(t)
        if z - R < 34:
            continue
        for s in (-1, 1):
            n = max(1, round((z - R - 16) / 52))
            for p in range(n):
                c = R + 10 + (z - R - 18) * (p + 0.5) / n
                w.plate(at(t, c, s * HALF), ax, at(t, 1.0), (5, 5, (z - R - 18) / n * 0.92), W.BLUE)
    w.part = "road"
    m = round(math.tau * R / 46)
    for i in range(m):
        t = math.tau * (i + 0.5) / m
        d = at(t, 1.0)
        go = np.cross(ax, d)
        L = math.tau * R / m
        for s in (-1, 1):
            w.plate(at(t, R, s * 19), d, go, (35, 7, L * 0.93), team)
            w.plate(at(t, R - 6, s * (HALF - 1)), ax, go, (20, 6, L * 0.93), W.BLUE if i % 2 else rope)   # the edge beam the hangers hold
        if i % 11 == 4:
            w.sow(at(t, R + 5, 0), d, W.BED)
        if i % 13 == 6:
            w.sow(at(t, R - 14, 0), -d, W.WATER)
    w.part = "truck"
    for i in range(9):                                           # a little traffic, all going one way
        t = math.tau * (i + 0.31 * k) / 9 + 0.21
        d = at(t, 1.0)
        go = np.cross(ax, d)
        w.plate(at(t, R + 19, 19), d, go, (22, 22, 40), W.TEAMS[(i + k) % 3])
        w.plate(at(t, R + 15, 19) + go * 30, d, go, (20, 14, 14), W.BLUE)


def sea(w):
    """One long swell, laid in rows from pole to pole, that lifts and falls as it goes."""
    w.part = "sea"
    G = W.frame([0.2, 0.5, 0.84], [1, 0, 0])
    rows = 25
    for j in range(rows):
        b = math.pi * (j + 0.7) / (rows + 0.4)
        m = max(4, round(math.tau * 455 * math.sin(b) / 50))
        for i in range(m):
            a = math.tau * (i + 0.5 * (j % 2)) / m
            d = G @ np.array([math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b)])
            lift = math.sin(3 * a + 5.0 * b)
            along = W.unit(np.cross(G[:, 2], d))
            tilt = 0.24 * math.cos(3 * a + 5.0 * b)
            w.plate(d * (458 + 9 * lift), W.unit(d - along * tilt), along, (44, 6, math.tau * 455 * math.sin(b) / m * 0.90), W.TEAMS[1] if lift > 0.72 else W.BLUE)
            if (3 * i + 7 * j) % 41 == 0:
                w.sow(d * (464 + 9 * lift), d, W.CLIMB)


def build(w):
    for k in range(3):
        bridge(w, k)
    sea(w)
    land.first(w, "truck", "tower", "cable")


def eye(k, t, r, x, t2, r2, x2=0.0, fov=86):
    at = ring(k)
    p = at(t, r, x)
    return {"pos": p.tolist(), "target": at(t2, r2, x2).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "road": eye(1, 0.10, 800, 0, 0.62, 800),
    "beside": eye(2, 0.30, 960, 250, 0.60, 990),
    "tower": eye(0, 0.10, 640, 170, 0.42, 690, 0, 92),
    "crossing": eye(1, -0.32, 660, 120, 0.05, 780, 0, 92),
}
PARTS = {"nucleus": "Windings", "membrane": "Veins", "cytoplasm": ("Drop", "streams"), "sky": "Nursery"}
FLORA = [
    {"species": "Kelp", "element": "Mass", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Barnacle", "element": "Charge", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Samphire", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gull", "Space", 5), ("Tern", "Time", 5), ("Osprey", "Charge", 3), ("Seal", "Mass", 4), ("Crab", "Mass", 4), ("Orca", "Charge", 2))]
HIVES = []
