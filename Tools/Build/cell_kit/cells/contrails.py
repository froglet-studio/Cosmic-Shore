"""One long chase, kept: three pilots wound round each other for two laps and every prism of their trails still hangs.

The lead line is a trefoil knot, so it never crosses itself. The three trails braid round it, closing up until they
almost touch and swinging wide again, with the marks a fight leaves: stolen lengths, boost cones and burst prisms.
"""
import math

import numpy as np

import world as W

KEY = "contrails"
SEED = 7
NAME = "Contrails"
DESCRIPTION = "Three pilots chased each other here and their trails never faded. Fly down the middle of the braid, through the boost cones and past the bursts, and learn how they flew."
PARTS = {"nucleus": "Armillary", "membrane": "Cilia", "cytoplasm": ("Barb", "even"),
         "sky": "Starfield"}
ORIGIN = {
    "maker": "three vessels, one of each team, that flew one unbroken chase",
    "today": "a trail is mass and stays until it is stolen, broken or eaten, and a stolen prism takes the thief's colour",
    "needs": "a way to keep the trails of a real match and open them later as a cell",
}
P, Q = 2, 3
RING, TUBE = 775.0, 255.0
AXIS = W.unit(np.array([0.34, 0.86, 0.38]))
_U, _V = W.tangent_pair(AXIS)


def lead(t):
    a, b = t * math.tau * P, t * math.tau * Q
    out = _U * math.cos(a) + _V * math.sin(a)
    return out * (RING + TUBE * math.cos(b)) + AXIS * TUBE * 1.75 * math.sin(b)


def frame(t):
    z = W.unit(lead(t + 1e-4) - lead(t - 1e-4))
    c = lead(t)
    a = t * math.tau * P
    x = W.unit(np.cross(z, c - (_U * math.cos(a) + _V * math.sin(a)) * RING))
    return c, x, np.cross(z, x), z


def wide(t):
    """How far from the lead line each pilot flies: tight in the scissors, wide on the breaks."""
    return 96 + 34 * (0.5 - 0.5 * math.cos(t * math.tau * 9)) ** 1.4


def pilot(i, t):
    c, x, y, _z = frame(t)
    a = i * math.tau / 3 + t * math.tau * 17 + 0.5 * math.sin(t * math.tau * 5)
    return c + (x * math.cos(a) + y * math.sin(a)) * wide(t)


def trail(w, i):
    pts = np.array([pilot(i, t) for t in np.linspace(0, 1, 16000)])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    n = int(d[-1] / 27)
    at = np.interp(np.arange(n) * d[-1] / n, d, np.linspace(0, 1, 16000))
    for k in range(n):
        t = at[k]
        p, z = pilot(i, t), W.unit(pilot(i, t + 5e-5) - pilot(i, t - 5e-5))
        out = p - lead(t)
        out = W.unit(out - z * float(out @ z))
        side = np.cross(z, out)
        fast = 0.5 + 0.5 * math.sin(t * math.tau * 9 + i * 2.1)
        gap, wd = 17 + 7 * fast, 15 - 4 * fast
        stolen = (k // 11 + 5 * i) % 13 == 4                     # a length the pilot behind took
        dom = W.TEAMS[(i + 1) % 3] if stolen else W.TEAMS[i]
        w.part = "trail"
        for m in (-1, 1):
            w.plate(p + side * m * gap, W.unit(out + side * m * 0.55), z, (wd, 3.6, 22), dom)
        w.part = "wake"
        if k % 2 == 0:                                           # chevrons down the middle point the way it flew
            for m in (-1, 1):
                q = W.unit(z - side * m * 0.75)
                w.plate(p + side * m * 5.6 - out * 4, out, q, (4.2, 2.6, 15), W.BLUE if k % 8 == 0 else dom)
        if k % 58 == 10 + 9 * i:
            w.sow(p + out * 16, out, W.LEDGE)
        if k % 58 == 40 + 5 * i:
            w.sow(p + out * 16, out, W.WATER)


def cone(w, t, k):
    """A boost: rings thrown back and spreading, open in the middle."""
    w.part = "cone"
    for j in range(6):
        c, _x, _y, z = frame(t - 0.0034 * j)
        r = 168 + 13 * j
        w.ring(c, z, r, 9 - j, 4, 38 - 3 * j, W.BLUE if j == 0 else W.TEAMS[(k + (j > 2)) % 3], fill=0.82 - 0.09 * j, face="axis")


def burst(w, k):
    """Where two met head on, in the middle of the knot's own ring: the shards of a shield, still flying outward."""
    w.part = "burst"
    a = (k + 0.5) * math.tau / 6
    out = _U * math.cos(a) + _V * math.sin(a)
    o = out * RING
    for q, d in enumerate(W.fibonacci(92)):
        L = (30, 20, 13)[q % 3]
        r = (46, 70, 90)[q % 3] + 5 * math.sin(q * 1.7)
        w.plate(o + d * r, W.tangent_pair(d)[0], d, (6.5, 3, L), W.TEAMS[(k + q % 2) % 3] if q % 3 else W.BLUE)
    w.sow(o + out * 4, out, W.BASKET)


def build(w):
    for i in range(3):
        trail(w, i)
    for k in range(2 * Q):                                       # on the climbs and dives, clear of the core and the wall
        cone(w, (k + 0.5) / (2 * Q), k)
    for k in range(6):
        burst(w, k)
    w.part = "shore"                                             # scorched rings on the shore under each pole, where they dived
    for m in (-1, 1):
        u, v = W.tangent_pair(AXIS * m)
        for j in range(9):
            r = 40 + 38 * j
            z = math.sqrt(max(0, 436 ** 2 - r * r)) + 6 * j
            for k in range(int(r / 5.2)):
                a = k * math.tau / int(r / 5.2) + j * 0.35
                o = u * math.cos(a) + v * math.sin(a)
                p = AXIS * m * z + o * r
                w.plate(p, W.unit(p), W.unit(np.cross(W.unit(p), o) + W.unit(p) * 0.35), (8, 3, 19), W.TEAMS[(j + (k // 9)) % 3] if j % 3 else W.BLUE)
            if j % 2:
                for k in range(j + 1):
                    a = k * math.tau / (j + 1)
                    o = u * math.cos(a) + v * math.sin(a)
                    p = W.unit(AXIS * m * z + o * (r + 19)) * 450
                    w.sow(p, p, (W.BED, W.CLIMB)[k % 3 == 0])


def ride(t, ahead=0.02, fov=88, off=(0, 0)):
    c, x, y, _z = frame(t)
    return {"pos": (c + x * off[0] + y * off[1]).tolist(), "target": lead(t + ahead).tolist(), "fov": fov}


SHOTS = {
    "whole": {"pos": (AXIS * 1250 + _U * 1450 + _V * 500).tolist(), "target": [0.0, 0.0, 0.0], "fov": 52},
    "braid": ride(0.297),
    "over": ride(0.41, 0.03, 72, (300, 190)),
    "pole": {"pos": (AXIS * 1120 + _U * 200).tolist(), "target": (AXIS * 300).tolist(), "fov": 76},
}
FLORA = [
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.6},
    {"species": "Lantern", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.2},
    {"species": "StarMoss", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 0.9},
    {"species": "Rosette", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.9},
    {"species": "Snowflake", "element": "Space", "count": 5, "cap": 6, "sites": W.BASKET, "scale": 0.7},
    {"species": "MossCampion", "element": "Mass", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BeardLichen", "element": "Time", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Time"), ("Swift", "Charge"), ("Tern", "Space"), ("Wisp", "Time"), ("Dragonfly", "Mass"), ("Heron", "Time"))]
HIVES = []
