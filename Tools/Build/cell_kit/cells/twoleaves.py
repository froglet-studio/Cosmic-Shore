"""Welwitschia: a plant that makes two leaves in its life, and never stops making them.

They come out of a wooden cup like paper from a press, a hand's breadth a year for a thousand years. The wind splits them
into straps, and the straps heave over one another, stand up in loops, curl and fray. So the desert here is nothing but
ribbons, and every loop is a gate.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "twoleaves"
SEED = 503
NAME = "Two Leaves"
DESCRIPTION = "Nine plants, two leaves each, and every leaf a thousand years long. The wind has torn them into straps that loop and heave over the ground, and each loop is a gate."
ORIGIN = {
    "maker": "living plants older than the cells round them, which have never grown a third leaf",
    "today": "every plant stops when it is full grown",
    "needs": "a leaf that grows from its foot for as long as the round lasts, so its length is the age of the game",
}
CUPS = T.spread(9, 151, jitter=0.3)
DOMS = T.share([1 + 0.002 * k for k in range(9)])


def strap(w, d, o, k, q, j, dom, lanes=3):
    """One torn strap: out over the cup's lip, then waves that grow, and a frayed curl at the end."""
    side = np.cross(d, o)
    L = 1250 + 200 * math.sin(j * 2.1 + k * 1.3 + q)
    bend = (j - 1.5) * 0.36 + 0.20 * math.sin(k + j)
    ph = j * 1.9 + k + q
    high = 330 + 150 * math.sin(j * 2.7 + k)
    n = round(L / 31)
    pts = []
    c = d
    g = W.unit(o + side * (j - 1.5) * 0.34)
    for i in range(n + 1):
        t = i / n
        h = 74 * math.exp(-t * 9) + 14 + high * (0.45 + 0.75 * t) * (0.5 - 0.5 * math.cos(ph + t * 13)) * min(1, t * 7)
        if t > 0.86:                                            # the curl
            h += 90 * ((t - 0.86) / 0.14) ** 1.5
        pts.append(c * (T.FLOOR + h))
        g = W.unit(g - c * np.dot(g, c))
        g = W.unit(g + np.cross(c, g) * (bend * 0.05 + 0.028 * math.sin(t * 9 + ph)))
        step = math.sqrt(max(60.0, 31.0 ** 2 - (0.0 if i == 0 else min(27.0, abs(np.linalg.norm(pts[-1]) - np.linalg.norm(pts[-2])))) ** 2))
        c = W.unit(c * T.FLOOR + g * (30 if i == 0 else step * (T.FLOOR / np.linalg.norm(pts[-1]))))
    pts = np.array(pts)
    w.part = "strap"
    tan = W.unit(np.gradient(pts, axis=0))
    wide = 25 - 1.5 * (j % 2)
    for i in range(n):
        t = i / n
        a, b = pts[i], pts[i + 1]
        x = W.unit(np.cross(W.unit(a), tan[i]))
        roll = 0.35 * math.sin(t * 7 + ph)
        nrm = np.cross(tan[i], x)
        for z in range(lanes):
            y = z - (lanes - 1) / 2
            fray = (t - 0.72) / 0.28 if t > 0.72 else 0         # torn apart toward the tip
            if fray > 0.5 and (i + z) % 3 == 0:
                continue
            off = x * y * wide * (0.94 + 0.7 * fray) + nrm * (y * y * 5 + y * roll * wide * 0.6)
            w.add((a + b) / 2 + off, W.frame(b - a, nrm + x * (roll * 0.6 - y * 0.35)), (wide * 0.84 * (1 - 0.35 * fray), 5, np.linalg.norm(b - a) * 0.95), W.BLUE if (i * 3 + z + j) % 43 == 0 else dom)
    for i in range(5, n - 4, 9):
        u = W.unit(pts[i])
        w.sow(pts[i] + u * 12, u, W.LEDGE)


def plant(w, d, k, dom):
    o = T.round_about(d, k * 1.37)
    bark = T.after(dom)
    w.part = "cup"                                              # a split wooden bowl, both lips curled out
    for i in range(20):
        a = i * math.tau / 20
        g = T.round_about(d, k * 1.37 + a)
        lip = abs(math.cos(a))
        for j in range(3):
            r = 44 + 13 * j + 6 * lip * j
            w.plate(d * (T.FLOOR + 16 + 26 * j) + g * r, W.unit(g - d * (0.25 + 0.35 * j)), W.unit(d + g * (0.25 + 0.35 * j)), (r * math.tau / 20 * 0.86, 9, 26), W.BLUE if (i + j * 7) % 31 == 0 else bark)
    w.part = "cone"                                             # cones on forked stalks, standing along the lips
    for i in range(10):
        a = i * math.tau / 10 + 0.2
        g = T.round_about(d, k * 1.37 + a)
        p = lambda t: d * (T.FLOOR + 74 + 128 * t) + g * (52 + 62 * t * t)
        w.rod([p(t) for t in np.linspace(0, 1, 6)], 8, 8, 30, bark, normal=g)
        c, u = p(1.0), W.unit(d + g * 0.9)
        for z in range(5):
            for m in range(4):
                h = T.round_about(u, (m + 0.5 * (z % 2)) * math.tau / 4)
                w.plate(c + u * (8 + 11 * z) + h * 11 * (1 - 0.13 * z), W.unit(h + u * 0.3), u + h * 0.25, (14, 5, 15), T.after(dom, 2))
    for q in (-1, 1):
        for j in range(4):
            strap(w, d, o * q, k, q, j, dom)
    for i in range(3):
        b = T.ground(d, T.round_about(d, k * 1.37 + math.pi / 2 + (i - 1) * 0.4 + math.pi * (i % 2)), 150 + 40 * i, 2)
        w.sow(b, b, W.BED)


def build(w):
    for k, d in enumerate(CUPS):
        plant(w, d, k, DOMS[k])


D0 = CUPS[2]
O0 = T.round_about(D0, 2 * 1.37)
S0 = np.cross(D0, O0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "cup": {"pos": (D0 * 760 - S0 * 270).tolist(), "target": (D0 * 500).tolist(), "fov": 90},
    "loops": {"pos": (W.unit(D0 + O0 * 0.95) * 560).tolist(), "target": (W.unit(D0 + O0 * 0.35) * 530).tolist(), "fov": 94},
    "over": {"pos": (W.unit(D0 + O0 * 0.7) * 1090).tolist(), "target": (W.unit(D0 + O0 * 0.4) * 440).tolist(), "fov": 86},
}
PARTS = {"nucleus": "DesertRose", "membrane": "Ivy", "cytoplasm": ("Drought", "streams"), "sky": "Leafcarriers"}
FLORA = [
    {"species": "Groundsel", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Protea", "element": "Mass", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
    {"species": "Edelweiss", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Allium", "element": "Charge", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Time"), ("Gecko", "Charge"), ("StagBeetle", "Mass"), ("Porcupine", "Time"), ("Mantid", "Space"), ("BarnOwl", "Time"), ("Horsefly", "Charge"))]
HIVES = [("Bee Hive", "Time")]
