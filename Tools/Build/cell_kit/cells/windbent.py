"""Trees at the edge of where trees can stand, every one combed the same way by a wind that never stops.

A tree here grows only on its lee side: what the wind reaches dies. So each is a bent trunk with its crown streaming off
it in flat shelves, and together they draw the wind, which circles one tilted axis, is slow at its two still eyes and
fast between them. Follow the trees and you are flying downwind.
"""
import math

import numpy as np

import land
import room
import world as W
import wood as T

KEY = "windbent"
SEED = 121
NAME = "Windbent"
DESCRIPTION = "Old trees at the edge of where trees can stand, all bowed the same way by one wind. Fly with it from crown to crown, or turn into it and thread the bare side of the trunks."
ORIGIN = {
    "maker": "living plants whose buds die where the wind is, so only the sheltered side ever grew",
    "today": "phyllotactic flora have a tropism, one fixed lean for a species; wind in a cell moves vessels and no plant",
    "needs": "a plant that reads the current where it stands, leans with it, and loses tips on the side it comes from",
}
AXIS = W.unit(np.array([0.32, 0.88, 0.34]))
TREES = np.array([d for d in T.spread(18, 14, jitter=0.40) if abs(np.dot(d, AXIS)) < 0.90])
NEEDLE, HEATH, BARK = W.TEAMS


def wind(p):
    return W.unit(np.cross(AXIS, p))


def carry(p, far):
    """The point `far` units downwind of p, round the axis."""
    h = AXIS * float(p @ AXIS)
    o = p - h
    a = far / max(np.linalg.norm(o), 60)
    return h + o * math.cos(a) + np.cross(AXIS, o) * math.sin(a)


def tree(w, d, k, rng):
    s = W.unit(np.cross(d, wind(d)))
    H = (330, 250, 400, 210)[k % 4]                                          # how high it got before the wind had its way
    run = (470, 400, 540, 340)[k % 4] * (0.55 + 0.45 * math.sqrt(1 - float(d @ AXIS) ** 2))
    p = lambda t: carry(d * (T.FLOOR + 4 + H * math.sin(min(t * 1.25, 1) * math.pi / 2) + 34 * t), run * t ** 1.75) + s * 15 * math.sin(4.4 * t + k)
    r = 19 + H * 0.03
    w.part = "trunk"
    T.stem(w, [p(t) for t in np.linspace(0, 1, 24)], lambda t: r * (1.12 - 0.86 * t + 0.7 * math.exp(-t / 0.07)), 7, 36, BARK, thick=9, twist=2.2, stagger=0.5)
    # the crown: flat shelves of needles, each combed into locks that run downwind and end ragged
    shelves = 7
    for j in range(shelves):
        t = 0.36 + 0.60 * j / (shelves - 1)
        root = p(t)
        m = 1 if j % 2 else -1
        L = (330 - 24 * j) * (0.72 + 0.28 * math.sqrt(1 - float(d @ AXIS) ** 2)) * (1 + 0.10 * math.sin(3 * j + k))
        out = m * (74 - 5 * j)
        up = W.unit(root)
        lift = 26 + 7 * (j % 3)
        w.part = "bough"
        w.rod([carry(root + s * out * x + up * lift * x * x, L * 0.42 * x) for x in np.linspace(0.24, 1, 8)], 15, 13, 27, BARK, taper=lambda x: 1.15 - 0.6 * x, fill=0.93)
        w.part = "needle"
        n = 7
        for q in range(n):
            e = (q - (n - 1) / 2) / ((n - 1) / 2)                            # across the shelf, -1 to 1
            wide = 88 - 4 * j
            start = L * (0.10 + 0.24 * abs(e) ** 1.5)
            end = L * (1.02 - 0.34 * abs(e) ** 2 + 0.13 * math.sin(2.7 * q + 1.9 * j + k))
            lane = []
            for x in np.linspace(0, 1, 14):
                f = start + (end - start) * x
                spread = 0.45 + 0.55 * math.sin(math.pi * min(f / L, 0.62) / 1.24)
                lane.append(carry(root + s * (out + e * wide * spread) + up * (lift + 9 - 13 * e * e + 24 * (f / L) ** 2 + 5 * math.sin(5 * x + q)), f))
            w.rod(np.array(lane), 31, 8, 37, NEEDLE, normal=W.unit, taper=lambda x: 0.62 + 0.42 * math.sin(math.pi * min(x * 1.1, 1)) - 0.30 * x * x, fill=0.93)
        if j % 2 == 0:
            c = carry(root + s * out + up * (lift + 26), L * 0.5)
            w.sow(c, up, W.LEDGE)
    w.part = "dead"
    for j in range(6):                                                       # bare stubs on the side the wind comes from
        t = 0.22 + 0.12 * j
        c = p(t)
        f = W.unit(-wind(c) * 0.9 + W.unit(c) * 0.6 + s * 0.6 * (1 if j % 2 else -1))
        w.rod([c + f * (r * (1.15 - 0.7 * t) + 8 + (76 - 7 * j) * x) + wind(c) * 26 * x * x for x in np.linspace(0, 1, 5)], 9, 8, 19, W.BLUE, taper=lambda x: 1.2 - 0.8 * x)
    w.part = "root"
    to = wind(d)
    for j in range(7):                                                       # it holds on to windward
        a = (j - 3) * 0.46
        o = W.unit(-to * math.cos(a) + s * math.sin(a))
        far = 220 - 24 * abs(j - 3)
        w.rod([T.ground(d, W.unit(o + s * 0.16 * math.sin(6 * x + j)), r * 1.5 + far * x, 6 + 30 * (1 - x) ** 2.4) for x in np.linspace(0, 1, 9)], 18, 13, 25, BARK, normal=W.unit, taper=lambda x: 1.2 - 0.8 * x)
    for j in range(3):
        b = T.ground(d, W.unit(-to * math.cos(j - 1) + s * math.sin(j - 1)), r + 110, 2)
        w.sow(b, b, W.BED)


def heath(w, rng):
    """Low heather, every clump lying down before the wind."""
    w.part = "heather"
    for i, d in enumerate(T.spread(210, 5, jitter=0.6)):
        if max(float(d @ e) for e in TREES) > 0.985:
            continue
        to = wind(d)
        s = np.cross(d, to)
        big = 0.75 + 0.5 * rng.random()
        for q in range(5):
            f = W.unit(to + s * (q - 2) * 0.30 + d * (0.62 - 0.10 * abs(q - 2)))
            b = d * T.FLOOR + s * (q - 2) * 9 * big + d * 5
            w.rod([b + f * 62 * big * x - d * 22 * big * x * x for x in np.linspace(0, 1, 4)], 15 * big, 12, 24 * big, HEATH, normal=d, taper=lambda x: 1.15 - 0.6 * x, fill=0.95)


def gusts(w):
    """The wind itself: long pale lines that circle the axis between the trees, to ride."""
    w.part = "gust"
    x, y = W.tangent_pair(AXIS)
    for k in range(22):
        z = -0.80 + 1.60 * (k + 0.5) / 22
        R = 640 + 480 * ((k * 0.618) % 1)
        a0 = k * W.GOLDEN
        L = []
        for a in np.linspace(0, 1.15 + 0.5 * (k % 3), 50):
            zz = z + 0.05 * math.sin(2 * a + k)
            q = AXIS * zz + (x * math.cos(a0 + a) + y * math.sin(a0 + a)) * math.sqrt(1 - zz * zz)
            L.append(q * R * (1 + 0.025 * math.sin(3 * a + k)))
        w.rod(np.array(L), 13, 4, 32, W.BLUE, normal=W.unit, taper=lambda t: 0.25 + 0.75 * math.sin(math.pi * t), fill=0.93)


def build(w):
    for k, d in enumerate(TREES):
        tree(w, d, k, w.rng)
    heath(w, w.rng)
    gusts(w)
    land.first(w, "trunk", "bough")
    room.open_starts(w)


A = TREES[np.argmin(np.abs(TREES @ AXIS))]
G = wind(A)
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1130, "distance": 0.72, "centreOrigin": True, "fov": 54},
    "eye": {"pos": (AXIS * 1900 + W.tangent_pair(AXIS)[0] * 260).tolist(), "target": [0, 0, 0], "fov": 62},
    "lee": {"pos": (A * 700 + G * 520 + AXIS * 160).tolist(), "target": (A * 700 + G * 60).tolist(), "fov": 82},
    "with": {"pos": (W.unit(A - G * .75 + AXIS * .15) * 760).tolist(), "target": (W.unit(A + G * .3) * 760).tolist(), "fov": 84},
}
PARTS = {"nucleus": "Firs", "membrane": "Oldmanofthewood", "cytoplasm": ("Millers", "streams"), "sky": "Treehouses"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 26, "cap": 36, "sites": W.BED, "scale": 1.2},
    {"species": "Llareta", "element": "Mass", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.6},
    {"species": "ReindeerLichen", "element": "Time", "count": 22, "cap": 32, "sites": W.BED, "scale": 1.8},
    {"species": "MossCampion", "element": "Space", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.7},
    {"species": "BeardLichen", "element": "Time", "count": 16, "cap": 24, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Conifer", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 1.1},
    {"species": "Saxifrage", "element": "Charge", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Time"), ("Tern", "Space"), ("Tern", "Charge"), ("Stag", "Mass"), ("BarnOwl", "Time"), ("Plowsnout", "Time"))]
HIVES = []
