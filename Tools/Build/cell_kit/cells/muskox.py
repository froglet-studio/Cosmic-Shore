"""Musk oxen in a ring, horns out, standing on the core in a blizzard with the calves in the middle.

From over them it is a flower of eight backs. From the wall it is eight foreheads, each a helmet of horn, over skirts of hair that
reach the ground. Under their feet the wind has cut the snow into long ridges.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "muskox"
SEED = 251
NAME = "Standing Together"
DESCRIPTION = "Eight musk oxen stand in a ring on the core with their horns out and their calves in the middle. Race the ring under eight pairs of horns, squeeze between two shaggy sides, and drop in where the calves are."
PARTS = {"nucleus": "Andpointthetoe", "membrane": "Astride", "cytoplasm": ("Rightofway", "streams"), "sky": "Notinthemood"}
ORIGIN = {
    "maker": "a herd of living musk oxen that has smelled something in the storm",
    "today": "a creature under attack runs, or fights alone",
    "needs": "a stand: a herd that forms a ring round its young when a vessel comes close, and holds it",
}
Y = W.unit(np.array([0.10, 0.94, 0.34]))
Z = W.unit(np.array([0.20, 0.0, 0.98]) - Y * (np.array([0.20, 0.0, 0.98]) @ Y))
X = np.cross(Y, Z)
COAT, SADDLE, HORN = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def hold(p, lo=440.0, hi=1130.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def dirs(a, h):
    """a round the ring, h up from its middle."""
    return (Z * math.cos(a) + X * math.sin(a)) * math.cos(h) + Y * math.sin(h)


def ox(w, a, size, seed, r0=0.0, h0=0.0):
    """One animal: rump toward the crown of the core, head low and out."""
    k = size
    f = lambda h, r: dirs(a, h + h0) * (r + r0)
    P = B.path([f(1.10, 660 * 1), f(0.86, 700 + 60 * k), f(0.52, 720 + 130 * k), f(0.24, 700 + 60 * k)], 40)
    body = B.Body(P, [(0, 80 * k), (0.18, 150 * k), (0.6, 172 * k), (0.9, 150 * k), (1, 110 * k)], [(0, 80 * k), (0.18, 130 * k), (0.62, 170 * k), (0.9, 130 * k), (1, 90 * k)])
    w.part = "coat"
    B.tufts(w, body, max(6, int(10 * k)), 46 * max(0.7, k), lambda s, q, i, j: SADDLE if 0.34 < s < 0.62 and abs(q) < 1.0 else COAT, along=1, out=0.20, long=1.6, thick=9, seed=seed,
            skip=lambda s, q, i, j: abs(q) > 2.1)
    n = max(6, int(15 * k))
    for m in (-1, 1):                                    # the skirt: guard hair to the ground, combed by the wind
        for row in range(2):
            for i in range(n):
                s = 0.06 + 0.88 * (i + 0.5 * row) / n
                p = body.at(s, m * (1.25 + 0.35 * row), 6)
                o = W.unit(p)
                c, z, up, side = body.frame(s)
                L = np.linalg.norm(p) - 462 - 14 * ((i * 7 + seed) % 4)
                g = side * m * 0.10 + X * 0.16
                w.rod([hold(p - o * L * t + g * L * t * t) for t in np.linspace(0, 1, 6)], 40 * max(0.7, k), 9, 52, COAT if (i + row) % 3 else SADDLE, normal=side, taper=lambda t: 1.15 - 0.55 * t)
    hc = f(0.10, 690 + 20 * k)
    out = W.unit(dirs(a, h0 + 0.10))
    down = W.unit(-Y + out * (out @ Y))
    look = W.unit(down * 0.62 + out * 0.78)              # brow to the storm
    crown = W.unit(out * 0.62 - down * 0.78)
    crown = W.unit(crown - look * (crown @ look))
    side = np.cross(crown, look)
    head = B.Body(lambda s: hc + look * (-90 + 330 * s) * k - crown * 60 * s * s * k, [(0, 96 * k), (0.35, 104 * k), (0.8, 72 * k), (1, 34 * k)], [(0, 90 * k), (0.35, 92 * k), (0.8, 66 * k), (1, 30 * k)], back=crown)
    w.part = "head"
    head.lay(w, max(5, int(8 * k)), 38 * max(0.75, k), lambda s, q, i, j: SADDLE if s > 0.78 else COAT, thick=13, stagger=0.5, fill=0.9)
    for m in (-1, 1):
        w.part = "eye"
        p, nn = head.at(0.46, m * 1.2, 6), head.out(0.46, m * 1.2)
        w.ring(p + nn * 10, nn, 9 * k, 17 * k, 12, 6, W.BLUE, face="axis")
        w.ring(p + nn * 3, nn, 27 * k, 16 * k, 12, 10, HORN, face="axis")
        if k < 0.7:
            continue
        w.part = "horn"                                  # flat over the brow, down past the eye, and up at the tip
        root = head.at(0.16, m * 0.12, 26)
        Q = B.path([root, root + side * m * 130 + crown * 30, root + side * m * 240 - crown * 60 + look * 40, root + side * m * 260 - crown * 210 + look * 130, root + side * m * 270 - crown * 150 + look * 270, root + side * m * 300 + crown * 10 + look * 300], 40)
        B.Body(Q, [(0, 66), (0.3, 44), (0.7, 30), (1, 6)], [(0, 40), (0.3, 34), (0.7, 27), (1, 6)]).lay(w, 13, 27, HORN, thick=13, stagger=0.5, fill=0.92)
    w.part = "beard"
    for i in range(int(9 * k)):
        q = (i / max(1, int(9 * k) - 1) - 0.5) * 2
        p = head.at(0.45, math.pi - q * 0.9, 4)
        w.rod([hold(p - crown * 130 * k * t + X * 26 * t * t) for t in np.linspace(0, 1, 4)], 26, 10, 44, COAT, normal=look, taper=lambda t: 1.2 - 0.7 * t)


def herd(w):
    for i in range(8):
        ox(w, i * math.tau / 8 + 0.06 * math.sin(i * 2.3), 1.0 + 0.06 * math.sin(i * 1.7), i)
    for i in range(3):
        ox(w, i * math.tau / 3 + 0.5, 0.40, 20 + i, r0=-150, h0=0.62)


def storm(w):
    """Snow cut into ridges under them, and the wind itself in long strands across the open half."""
    wind = X
    w.part = "drift"
    for j in range(17):
        h = -1.42 + 0.085 * j
        n = max(6, int(math.tau * math.cos(h) * 1110 / 88))
        for k in range(n):
            a = (k + 0.5 * (j % 2)) / n * math.tau
            d = dirs(a, h)
            wave = math.sin(5.0 * (d @ Z) * 2 + 1.3 * math.sin(3 * (d @ X)) + 0.8)
            if wave < 0.10 or h > -0.16:
                continue
            g = W.unit(wind - d * (wind @ d) + 1e-6)
            r = 1122 - 62 * wave
            w.plate(d * r, W.unit(-d + np.cross(g, d) * 0.5 * math.cos(9 * (d @ Z))), g, (74, 12, 92), HORN if wave > 0.86 else W.BLUE)
    w.part = "gust"
    for i, d in enumerate(D.scatter(np.random.default_rng(SEED), 160, 0.24)):
        if d @ Y > -0.05 or i > 70:
            continue
        g = W.unit(wind - d * (wind @ d))
        r = 640 + 330 * ((i * 0.618) % 1)
        P = [W.unit(d + g * s + Y * 0.07 * math.sin(5 * s + i)) * (r + 40 * math.sin(3 * s + i)) for s in np.linspace(-0.45, 0.45, 15)]
        w.rod(P, 20, 8, 58, W.BLUE if i % 3 else SADDLE, normal=W.unit, taper=lambda t: 0.25 + math.sin(math.pi * t))
        if i % 6 == 0:
            w.sow(P[7] - d * 60, -d, W.WATER)


def build(w):
    herd(w)
    storm(w)
    B.first(w, "eye", "horn")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, air=(430, 480))
    B.plots(w, W.WATER, 7, air=(620, 1050))
    B.plots(w, W.LEDGE, 7, air=(640, 1080))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (dirs(math.pi / 8, 0.02) * 1165).tolist(), "target": (Y * 100).tolist(), "fov": 106},
    "over": {"pos": (Y * 1165 + X * 60).tolist(), "target": (Y * 100).tolist(), "fov": 106},
    "horns": {"pos": (Z * 1130 + X * 240 - Y * 120).tolist(), "target": (Z * 500 + Y * 120).tolist(), "fov": 84},
    "side": {"pos": (X * 1130 - Y * 160).tolist(), "target": (Y * 120).tolist(), "fov": 106},
}
FLORA = [
    {"species": "Saxifrage", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "CottonGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Snowflake", "element": "Time", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("MuskOx", "Charge"), ("Wolf", "Space"), ("Hare", "Mass"), ("Skua", "Time"))]
HIVES = []
