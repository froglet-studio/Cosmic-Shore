"""An ants' nest with the ground taken away: fifteen colonies of flat round rooms strung on winding shafts, each opening at
the rim through a crater of cast-up earth, joined by short galleries where their rooms come near each other.

It is drawn as the plaster casts show one: only the lining of the rooms is left. The roofs are cut open on the side
that looks out, so what they keep can be seen: brood, seed and the fungus they farm.
"""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "formicary"
SEED = 29
NAME = "Formicary"
DESCRIPTION = "An ants' nest without the ground round it. Drop in at a crater, wind down the shaft from room to room, and take a gallery across to the next colony. Some rooms hold eggs, some hold seed."
ORIGIN = {
    "maker": "built by a colony of living builders, a pinch of earth at a time: they lined what they dug and carried the rest up to the crater",
    "today": "builder colonies lay walls from stolen prisms and stop at a set size (Docs/BUILDERS_AND_THIEVES.md); the nest is laid by the world",
    "needs": "a builder that lays the lining of a hollow, a room for each so many of its young, in place of a wall across open space",
}
N = 15
HEADS = [W.frame([0.32, 0.21, 0.92], [0.1, 0.97, -0.2]) @ d for d in W.fibonacci(N)]
TOP, FOOT = 1112.0, 470.0
FLOORS = (985.0, 835.0, 695.0, 560.0)
WIDE = (232.0, 212.0, 180.0, 138.0)


def shaft(i):
    """The way down from crater i: a slack corkscrew."""
    d = HEADS[i]
    u, v = W.tangent_pair(d)
    out = []
    for r in np.linspace(TOP, FOOT, 34):
        a = i * 1.3 + (TOP - r) / 95 * (1 if i % 2 else -1)
        out.append(d * r + (u * math.cos(a) + v * math.sin(a)) * 40 * r / 800)
    return np.array(out)


def rooms():
    """(centre, frame with y up, half axes, colony, floor)."""
    out = []
    for i, d in enumerate(HEADS):
        u, v = W.tangent_pair(d)
        for k, (r, w) in enumerate(zip(FLOORS, WIDE)):
            a, w = i * 0.9 + k * 2.4, w * (1 + 0.12 * math.sin(3 * i + 2 * k))
            o = u * math.cos(a) + v * math.sin(a)
            at = d * (r + 16 * math.sin(5 * i + k)) + o * w * 0.55
            out.append((at, W.frame(np.cross(W.unit(at), o), W.unit(at)), np.array([w, 58.0 + 6 * (k % 2), w * 0.84]), i, k))
    return out


def galleries():
    """Short joins between rooms of neighbouring colonies on the same floor, where they come near each other."""
    out = []
    for m, (at, _F, half, i, k) in enumerate(ROOMS):
        for at2, _F2, half2, j, k2 in ROOMS[m + 1:]:
            gap = np.linalg.norm(at - at2) - half[0] * 0.9 - half2[0] * 0.9
            if k == k2 and i != j and gap < 75 and (i + j + k) % 3:
                r = (np.linalg.norm(at) + np.linalg.norm(at2)) / 2
                out.append(np.array([W.unit(at * (1 - t) + at2 * t) * r for t in np.linspace(0, 1, 7)]))
    return out


ROOMS = rooms()
SHAFTS, GALLERIES = [shaft(i) for i in range(N)], galleries()


def hollow(P, skip=None):
    """How far a point is inside the dug space (negative inside), leaving out the room or passage `skip`."""
    P = np.atleast_2d(P)
    f = np.full(len(P), 1e4)
    for m, line in enumerate(SHAFTS + GALLERIES):
        if skip != ("way", m):
            f = np.minimum(f, Q.tube(P, line, BORE[m]))
    for m, (at, F, half, _i, _k) in enumerate(ROOMS):
        if skip != ("room", m):
            f = np.minimum(f, Q.pebble(P, at, F, half))
    return f


BORE = [50.0] * len(SHAFTS) + [42.0] * len(GALLERIES)


def room(w, m, dom, other):
    """A lens of courses: a floor of rings, a pale waist, and a roof whose middle has gone."""
    at, F, half, i, k = ROOMS[m]
    x, y, z = F.T
    f = lambda a, t: at + x * half[0] * math.cos(t) * math.cos(a) + z * half[2] * math.cos(t) * math.sin(a) + y * half[1] * math.sin(t)
    rows = [(-1.40, 0.13), (-1.13, 0.14), (-0.86, 0.13), (-0.60, 0.13), (-0.34, 0.13), (0.0, 0.17), (0.34, 0.13), (0.60, 0.13)]
    plates = []
    for j, (t, dt) in enumerate(rows):
        c, e = math.cos(t), 0.0001
        round_ = math.tau * c * (half[0] + half[2]) / 2
        n = max(5, int(round(round_ / 46)))
        for q in range(n):
            a = (q + 0.5 * (j % 2)) * math.tau / n
            p = f(a, t)
            b, u = f(a + e, t) - f(a - e, t), f(a, t + dt) - f(a, t - dt)
            plates.append((p, np.cross(b, u), u, (np.linalg.norm(f(a + math.pi / n, t) - f(a - math.pi / n, t)) * 0.88, 6, np.linalg.norm(u) * 0.86), W.BLUE if j == 5 else other if j == 7 else dom))
    P = np.array([x[0] for x in plates])
    clear = hollow(P, ("room", m)) > 16
    for ok, x in zip(clear, plates):
        if ok:
            w.plate(*x)


def passage(w, m, line, dom):
    """The lining of a shaft or a gallery, a ring every forty units, absent inside any room."""
    p = W.resample(line, 40)
    radius, rings = BORE[m], []
    for j in range(len(p) - 1):
        go, c = W.unit(p[j + 1] - p[j]), (p[j] + p[j + 1]) / 2
        u, v = W.tangent_pair(go)
        for q in range(8):
            a = (q + 0.5 * (j % 2)) * math.tau / 8
            o = u * math.cos(a) + v * math.sin(a)
            rings.append((c + o * radius, o, go, (2 * radius * math.tan(math.pi / 8) * 0.86, 5, 34), W.BLUE if q == 0 else dom))
    clear = hollow(np.array([x[0] for x in rings]), ("way", m)) > 8
    for ok, x in zip(clear, rings):
        if ok:
            w.plate(*x)


def build(w):
    w.part = "crater"
    for i, d in enumerate(HEADS):
        at = SHAFTS[i][0]
        u, v = W.tangent_pair(d)
        for row, (rad, h, n) in enumerate(((62, 0, 10), (88, 25, 14), (118, 26, 18), (150, 6, 22))):
            for k in range(n):
                a = (k + 0.5 * (row % 2)) * math.tau / n
                o = u * math.cos(a) + v * math.sin(a)
                lean = (0.9, 0.35, -0.35, -0.7)[row]
                w.plate(at + d * h + o * rad, W.unit(d - o * lean), np.cross(d, o), (30, 9, math.tau * rad / n * 0.8), W.BLUE if row == 1 else W.TEAMS[(i + row) % 3])
    w.part = "room"
    for m, (at, F, half, i, k) in enumerate(ROOMS):
        room(w, m, W.TEAMS[(i + k) % 3], W.TEAMS[(i + k + 1) % 3])
    w.part = "passage"
    for m, line in enumerate(SHAFTS + GALLERIES):
        passage(w, m, line, W.TEAMS[(m + 1) % 3])
    w.part = "keep"
    for m, (at, F, half, i, k) in enumerate(ROOMS):
        x, y, z = F.T
        spots = [(x * math.cos(q * W.GOLDEN) + z * math.sin(q * W.GOLDEN), math.sqrt((q + 0.5) / 30) * 0.74) for q in range(30)]
        floor = lambda o, s: at + o * s * half[0] * 0.95 - y * half[1] * math.sqrt(1 - s * s)
        open_ = hollow(np.array([floor(o, s) for o, s in spots]), ("room", m)) > 26
        spots = [x for x, ok in zip(spots, open_) if ok]
        for q, (o, s) in enumerate(spots):
            if m % 3 == 0 and q < 20:                          # brood: pale drops in a round clutch
                w.add(floor(o, s) + y * 22, W.frame(y, o), (5, 5, 8), W.BLUE, W.SHIELDED)
            elif m % 3 == 1:                                   # seed: grains heaped to the middle
                for up in range(1 + (s < 0.5) + (s < 0.3)):
                    w.plate(floor(o, s) + y * (16 + 17 * up), W.unit(o + y * 0.6), z, (14, 13, 21), W.TEAMS[(i + k + 2) % 3])
            elif m % 3 == 2 and q < 18:                        # a fungus garden: upright lobes
                w.plate(floor(o, s) + y * (17 + 13 * (1 - s)), o, y, (17, 5, 22 + 24 * (1 - s)), W.BLUE if q % 3 else W.TEAMS[(i + k + 1) % 3])
        w.sow(at - y * (half[1] - 8), y, (W.BED, W.BASKET)[k % 2])
        w.sow(at + x * half[0] * 0.5 - y * (half[1] * 0.75), y, W.BED)
        w.sow(at + z * half[2] * 0.8 + y * (half[1] * 0.4), -y, W.WATER)
        w.sow(at + x * half[0] * 1.03, x, W.LEDGE)
    for d in HEADS:
        w.sow(d * 1020, d, W.CLIMB)


def eye(at, to, fov=84):
    return {"pos": np.asarray(at).tolist(), "target": np.asarray(to).tolist(), "fov": fov}


_r = ROOMS[5]
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "colony": eye(_r[0] * 1.15 + _r[1][:, 0] * 640, _r[0] * 1.02, 62),
    "room": eye(_r[0] - _r[1][:, 0] * 175 + _r[1][:, 1] * 22, _r[0] + _r[1][:, 0] * 60 - _r[1][:, 1] * 10, 92),
    "shaft": eye(SHAFTS[1][3], SHAFTS[1][9], 92),
}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 12, "cap": 16, "sites": W.BED, "scale": 1.2},
    {"species": "LanternCap", "element": "Time", "count": 12, "cap": 16, "sites": W.BASKET, "scale": 1.56},
    {"species": "Earthstar", "element": "Mass", "count": 8, "cap": 12, "sites": W.BASKET, "scale": 0.84},
    {"species": "Haircap", "element": "Space", "count": 10, "cap": 14, "sites": W.BED, "scale": 0.84},
    {"species": "GlowThreads", "element": "Time", "count": 10, "cap": 12, "sites": W.WATER, "scale": 0.84},
    {"species": "Marram", "element": "Time", "count": 10, "cap": 14, "sites": W.CLIMB, "scale": 1.44},
    {"species": "Rosette", "element": "Time", "count": 12, "cap": 16, "sites": W.LEDGE, "scale": 1.56},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Beetle", "Space"), ("Beetle", "Mass"), ("Weaver", "Charge"), ("Rootvole", "Time"), ("Wisp", "Time"), ("Dragonfly", "Space"))]
HIVES = []
