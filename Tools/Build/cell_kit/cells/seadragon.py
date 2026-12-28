"""A leafy sea dragon, hanging in the water round the core and being, as far as anybody can tell, a piece of weed.

The leaves are no use for swimming. They are only for being mistaken for something else. It has been looking straight at you.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "seadragon"
SEED = 523
NAME = "Only Weed"
DESCRIPTION = "There is nothing here but some weed that has drifted round the core. Fly along it from stem to stem, in and out of the leaves, until you come to the end that has an eye."
PARTS = {"nucleus": "Longship", "membrane": "Swimmingbaths", "cytoplasm": ("Minnow", "clumps"), "sky": "Kelpbeds"}
ORIGIN = {
    "maker": "a living sea dragon, keeping quite still",
    "today": "every creature can be told from every plant at a glance",
    "needs": "a creature that passes for a plant: it stands among the flora, sways when they sway, is not hunted while it does, and gives itself away only by moving",
}
Y = W.unit(np.array([0.12, 0.99, -0.04]))
Z = W.unit(np.array([0.30, 0.0, -0.95]) - Y * (np.array([0.30, 0.0, -0.95]) @ Y))
X = np.cross(Y, Z)
LEAF, SKIN, SAND = W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def way(s):
    """From the base of the neck, down round the core, to the tip of the tail."""
    a = 1.05 + 4.55 * s
    r = 690 + 90 * math.sin(2.6 * a) + 70 * s
    return X * math.cos(a) * r + Y * math.sin(a) * r * 1.02 + Z * (210 * math.sin(1.5 * a + 0.6) + 40)


def frond(w, root, d, side, L, k, level=0):
    """A stalk that forks, with a lobed leaf at each end."""
    Q = [hold(root + d * L * t + side * L * 0.22 * math.sin(2.2 * t), 500, 1150) for t in np.linspace(0, 1, 6)]
    w.part = "stalk"
    w.rod(Q, 17, 17, L / 5 * 0.92, SKIN, normal=side, taper=lambda u: 1.2 - 0.4 * u)
    g = W.unit(Q[-1] - Q[-2])
    if level == 0:
        for m in (-1, 1):
            frond(w, Q[3], W.unit(d * 0.75 + side * m * 0.75), side * m, L * 0.52, k, 1)
    n = W.unit(np.cross(g, side) + 1e-6)
    s_ = np.cross(n, g)
    size = (236 if level == 0 else 172) * k
    rows = int(size / 30)
    for i in range(rows):                                                   # the leaf: waisted, so that it looks torn
        t = (i + 0.5) / rows
        half = size * 0.30 * math.sin(math.pi * min(1, t * 0.92 + 0.10)) ** 0.7 * (1 - 0.34 * (math.sin(t * 15) > 0.3))
        for m in (-1, 1):
            p = Q[-1] + g * (14 + size * t) + s_ * m * (half * 0.5 + 3) + n * 26 * math.sin(3 * t)
            if 490 < np.linalg.norm(p) < 1155:
                w.part = "leaf"
                w.plate(p, W.unit(n + s_ * m * 0.35), g, (half * 0.94, 16, size / rows * 0.92), W.BLUE if i == rows - 1 else LEAF)


def dragon(w):
    body = B.Body(way, [(0, 62), (0.10, 84), (0.26, 104), (0.42, 78), (0.55, 48), (0.8, 32), (1, 18)], [(0, 72), (0.10, 102), (0.26, 130), (0.42, 92), (0.55, 54), (0.8, 34), (1, 18)])
    rows = 70
    for i in range(rows):                                                   # plated in rings, with a corner at every eighth
        s = (i + 0.5) / rows
        L = np.linalg.norm(way(s + 0.5 / rows) - way(s - 0.5 / rows))
        g = W.unit(way(s + 0.005) - way(s - 0.005))
        for q in range(8):
            f = math.tau * (q + 0.5) / 8
            p, o = body.at(s, f), body.out(s, f)
            wd = np.linalg.norm(body.at(s, f + math.pi / 8) - body.at(s, f - math.pi / 8))
            if np.linalg.norm(p) < 480:
                continue
            m = 2 if wd > 60 else 1
            for h in range(m):
                x = np.cross(o, g)
                w.part = "plate"
                w.plate(p + x * wd * ((h + 0.5) / m - 0.5), o, g, (wd / m * 0.86, 17, L * 0.80), W.BLUE if i % 6 == 5 else SKIN)
        if i % 3 == 1:
            for q in (0, 2, 6):
                p, o = body.at(s, math.tau * q / 8, 12), body.out(s, math.tau * q / 8)
                w.part = "thorn"
                w.rod([hold(p + o * e + g * 0.3 * e, 470, 1150) for e in (4, 26, 48)], 13, 13, 22, W.BLUE, normal=np.cross(o, g), taper=lambda u: 1.3 - 0.9 * u)
    n0 = way(0)                                                             # neck, bent forward, and the long face
    c = hold(n0 + W.unit(X * 0.75 + Y * 0.45 + Z * 0.45) * 190, 640, 1000)
    neck = B.Body(B.path(B.bezier([way(0.02), n0 + Y * 60, c - Y * 40, c], 24)), [(0, 76), (0.5, 56), (1, 66)])
    w.part = "plate"
    neck.lay(w, 7, 38, lambda s, f, i, q: W.BLUE if i % 4 == 3 else SKIN, thick=16, fill=0.88)
    look = W.unit(X * 0.80 - Y * 0.52 + Z * 0.30)
    up = W.unit(Y - look * (Y @ look))
    x = np.cross(up, look)
    skull = B.Body(B.path([c - look * 74, c, c + look * 86], 16), [(0, 50), (0.45, 80), (1, 34)], [(0, 60), (0.45, 92), (1, 40)], back=up)
    w.part = "face"
    skull.lay(w, 5, 34, SKIN, thick=16, fill=0.88)
    for i in range(8):                                                      # the snout, a pipe that opens at the end
        t = i / 7
        w.ring(hold(c + look * (100 + 33 * i) - up * 8 * t, 480, 1140), look, 30 - 10 * math.sin(math.pi * t * 0.9) + (10 if i == 7 else 0), 29, 14, 7, W.BLUE if i in (2, 5) else SKIN)
    for m in (-1, 1):
        p, o = skull.at(0.52, m * 1.25, 6), skull.out(0.52, m * 1.25)
        w.part = "eye"
        w.plate(p + o * 26, o, up, (27, 13, 27), SAND)
        w.ring(p + o * 14, o, 33, 21, 15, 9, W.BLUE, face="axis")
    frond(w, skull.at(0.35, 0, 8), W.unit(up - look * 0.35), x, 120, 0.85)
    for j, s in enumerate((0.03, 0.09, 0.15, 0.21, 0.27, 0.33, 0.39, 0.46, 0.53, 0.60, 0.67, 0.74, 0.81, 0.88, 0.96)):
        g = W.unit(way(min(1, s + 0.01)) - way(max(0, s - 0.01)))
        for q, f in enumerate((0.25, 2.1, -2.0) if s < 0.45 else ((0.4, -1.9) if j % 2 else (2.2, -0.5))):
            o = body.out(s, f)
            r = way(s)
            if (r + o * 330) @ (r + o * 330) > 1150 ** 2:
                L = 130
            elif o @ W.unit(r) < -0.62:                                     # toward the core: no room for it
                continue
            else:
                L = 210
            frond(w, body.at(s, f, 6), W.unit(o + g * 0.45 * (1 if j % 2 else -1)), g, L * (1 - 0.25 * s), 1.05 - 0.3 * s)
    for s in (0.2, 0.5, 0.8):
        w.sow(body.at(s, 0, 60), body.out(s, 0), W.LEDGE)


def sand(w):
    """The floor, in ripples, with the real weed standing on it."""
    rm = D.Room(w)
    for i, d in enumerate(W.fibonacci(3000)):
        if d @ Y > -0.50 + 0.06 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        ph = 21 * (d @ X) + 3.2 * math.sin(6 * d @ Z)
        p = d * (1122 - 17 * math.sin(ph))
        if not rm.free(p, 24, 3):
            continue
        g = W.unit(np.cross(d, X + Z * 0.4 * math.cos(6 * d @ Z)))
        w.part = "sand"
        w.plate(p, -d, g, (43, 13, 50), W.BLUE if math.sin(ph) > 0.86 else SAND)
        if i % 90 == 0:
            w.sow(p - d * 26, -d, W.CLIMB)


def build(w):
    dragon(w)
    sand(w)
    B.first(w, "eye", "face", "plate", "stalk", "leaf", "thorn")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1150).tolist(), "target": at(0, 20, 0).tolist(), "fov": 108},
    "face": {"pos": at(240, 420, 1060).tolist(), "target": at(560, 620, 200).tolist(), "fov": 84},
    "along": {"pos": at(-940, 380, 440).tolist(), "target": at(-420, 160, 0).tolist(), "fov": 104},
    "tail": {"pos": at(-300, -520, 960).tolist(), "target": at(160, -420, 60).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Halimeda", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.0},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MermaidCup", "element": "Space", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("SeaDragon", "Time"), ("Seahorse", "Mass"), ("Krill", "Charge"), ("Cuttlefish", "Space"))]
HIVES = []
