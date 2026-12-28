"""One tunnel and no forks. A worm wound it round the whole cell like thread on a ball, from one pole to the other, and it
turns its stripes as it goes. Windows look in on the hollow in the middle, where the worm left its casts.
"""
import math

import numpy as np

import land
import quilt as Q
import world as W

KEY = "burrow"
SEED = 101
NAME = "Long Burrow"
DESCRIPTION = "One tunnel, no forks, wound round the whole cell like thread on a ball. Its stripes turn as you go, and the windows let you cut across the hollow middle to a coil you have not reached yet."
ORIGIN = {
    "maker": "dug by one living worm, which never crossed its own path",
    "today": "burrowers in the fauna kit dive and come up again but leave no tunnel (fauna ground grazers); the world lays this one",
    "needs": "a burrower that lines the way it came, so that its path stays open behind it",
}
AXIS = W.unit(np.array([0.45, 0.82, 0.35]))
_x, _y = W.tangent_pair(AXIS)
SHELL, BORE, COILS = 1008.0, 124.0, 8
RING = 61.0


def path():
    """The middle of the tunnel: level coils from pole to pole that sway a little, with a dive to the hollow at each end."""
    t = np.linspace(0, 1, 6000)
    lat = -1 + 2 * t                                           # even coils: the same height gained in every turn
    lat = np.sin(lat * math.pi / 2 * 0.93) * 0.35 + lat * 0.65
    lat = lat / lat.max() * (math.pi / 2 - 0.20)
    lon = math.tau * COILS * t
    lat = lat + 0.035 * np.sin(5 * lon) * np.cos(lat)
    r = SHELL + 10 * np.sin(3 * lon + 1)
    d = np.cos(lat)[:, None] * (np.cos(lon)[:, None] * _x + np.sin(lon)[:, None] * _y) + np.sin(lat)[:, None] * AXIS
    P = d * r[:, None]
    ends = []
    for k, s in ((0, -1), (-1, 1)):                            # an elbow at each pole, down to the hollow
        go = W.unit(P[0] - P[1]) if s < 0 else W.unit(P[-1] - P[-2])
        a, b = P[k], AXIS * s * 640 + go * 60
        u = np.linspace(0, 1, 160)[1:, None]
        ends.append((1 - u) ** 2 * a + 2 * u * (1 - u) * (a + go * 260 - AXIS * s * 40) + u ** 2 * b)
    return W.resample(np.vstack([ends[0][::-1], P, ends[1]]), RING)


PATH = path()
GO = W.unit(np.gradient(PATH, axis=0))


def window(k):
    """Every so often a window: in towards the hollow, or out to the sky. Returns (which side, how far along it), or None."""
    m = k % 15
    if m in (6, 7, 8):
        return (1 if (k // 15) % 3 == 1 else -1), m - 7
    return None


def build(w):
    w.part = "wall"
    seats = []
    many = 12
    for k in range(len(PATH) - 1):
        c, go = (PATH[k] + PATH[k + 1]) / 2, W.unit(PATH[k + 1] - PATH[k])
        up = W.unit(c - go * (c @ go))
        side = np.cross(go, up)
        hole = window(k)
        band = k % 15 in (4, 10)
        for q in range(many):
            f = math.tau * (q + 0.5 * (k % 2)) / many
            o = up * math.cos(f) + side * math.sin(f)
            if hole and (o @ up) * hole[0] > (0.58 if hole[1] == 0 else 0.74):
                continue
            stripe = int(math.floor((f / math.tau * 3 + k / 7.0) % 3))
            p = c + o * BORE
            if w.plate(p, o, go, (math.tau * BORE / many * 0.9, 6, RING * 0.88), W.TEAMS[stripe]):
                seats.append((p, -o))
        if band:
            for q in range(18):
                f = math.tau * q / 18
                o = up * math.cos(f) + side * math.sin(f)
                w.plate(PATH[k] + o * (BORE - 13), o, np.cross(go, o), (11, 9, math.tau * (BORE - 13) / 18 * 0.88), W.BLUE)
    w.part = "sill"                                            # pale rims round the windows
    for k in range(7, len(PATH) - 8, 15):
        s = window(k)[0]
        c, go = (PATH[k] + PATH[k + 1]) / 2, GO[k]
        up = W.unit(c - go * (c @ go))
        side = np.cross(go, up)
        for q in range(18):
            f = math.tau * q / 18
            across = 0.86 * math.sin(f)
            o = up * s * math.cos(across) + side * math.sin(across)
            g = f + 0.05
            o2 = up * s * math.cos(0.86 * math.sin(g)) + side * math.sin(0.86 * math.sin(g))
            p = c + o * (BORE + 9) + go * 98 * math.cos(f)
            w.plate(p, o, c + o2 * (BORE + 9) + go * 98 * math.cos(g) - p, (13, 12, 31), W.BLUE)
    w.part = "mouth"
    for k, s in ((0, -1), (-1, 1)):
        w.ring(PATH[k] + GO[k] * s * 26, GO[k], BORE + 6, 18, 16, 22, W.BLUE)
    w.part = "cast"                                            # what the worm passed: ropes of earth in coiled heaps on the core
    for m, d in enumerate(W.fibonacci(40)):
        if abs(d @ AXIS) > 0.97:
            continue
        u, v = W.tangent_pair(d)
        size = 0.75 + 0.5 * ((m * 0.618) % 1)
        pts = []
        for a in np.linspace(0, math.tau * 3.6, 90):
            t = a / (math.tau * 3.6)
            R = (76 * (1 - t) ** 0.8 + 7) * size
            pts.append(d * (438 + 74 * size * t ** 0.9) + (u * math.cos(a + m) + v * math.sin(a + m)) * R)
        w.rod(pts, 17 * size, 17 * size, 25, W.TEAMS[m % 3] if m % 2 else W.BLUE, normal=d, fill=0.84, taper=lambda t: 1 - 0.45 * t)
        w.sow(W.unit(d + 0.24 * u) * 424, W.unit(d + 0.24 * u), (W.BED, W.LEDGE)[m % 2])
    w.part = "root"                                            # fine roots that came through the wall into the hollow
    rng = w.rng
    inner = [i for i, (p, n) in enumerate(seats) if n @ W.unit(p) > 0.8]
    outer = np.array([seats[i][0] for i in inner])
    pick = rng.permutation(len(inner))
    for j in np.array(pick)[Q.spaced(outer[pick], 120, 60)]:
        p, n = seats[inner[j]]
        d = -n
        u, v = W.tangent_pair(d)
        bend, L, c = rng.uniform(0, math.tau), rng.uniform(110, 260), W.TEAMS[int(rng.integers(3))]
        t = np.linspace(0, 1, 30)[:, None]
        curl = np.sin(t * 5 + bend) * u * 20 * t + np.cos(t * 4 + bend) * v * 20 * t
        w.rod(p + d * 12 + d * L * t + curl, 7, 7, 27, c, normal=u, fill=0.8, taper=lambda t: 1 - 0.55 * t)
    order = rng.permutation(len(seats))
    P = np.array([p for p, _ in seats])
    for k, j in enumerate(Q.spaced(P[order], 175, 150)):
        p, n = seats[order[j]]
        w.sow(p + n * 5, n, (W.BASKET, W.CLIMB, W.WATER)[k % 3])
    land.first(w, "sill")


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


_k = len(PATH) // 2 - (len(PATH) // 2) % 15 + 2
SHOTS = {
    "whole": {"azimuth": 145, "elevation": -29, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "tunnel": eye(PATH[_k], PATH[_k + 7], 92),
    "window": eye(PATH[_k + 20] + W.unit(PATH[_k + 20]) * 40, PATH[_k + 20] * 0.4 + GO[_k] * 60, 92),
    "hollow": eye(_x * 760, -_y * 700 + AXIS * 260, 92),
}
PARTS = {"nucleus": "Thisisnottheallotment", "membrane": "Undersoil", "cytoplasm": ("Afterlightsout", "clumps"), "sky": "Cavemouth"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 9, "cap": 12, "sites": W.WATER, "scale": 1.6},
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 0.9},
    {"species": "TubeWorm", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 1.2},
    {"species": "LanternCap", "element": "Space", "count": 8, "cap": 10, "sites": W.BASKET, "scale": 0.9},
    {"species": "StarMoss", "element": "Space", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Beetle", "Space"), ("Rootvole", "Mass"), ("StarMole", "Time"), ("StarMole", "Space"), ("Wisp", "Charge"), ("Copepod", "Mass"), ("Glasscud", "Time"))]
HIVES = []
