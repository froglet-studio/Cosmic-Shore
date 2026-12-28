"""One water flea, and the core is the first of her eggs. Her shell is a net of glass, open down the front, and everything inside it shows: the
gut running round her back, the small quick heart, seven young nearly ready to go. One great eye fills her head. She rows with two branched
arms, feathered to push the water, and behind the open front five pairs of combs keep it moving.
"""
import math

import numpy as np

import bodies as B
import detail as D
import ground as G
import world as W

KEY = "waterflea"
SEED = 1669
NAME = "Water Flea"
DESCRIPTION = "You are inside a glass animal, and the core is her egg. Follow the gut round her back past seven young ones, look out through her single great eye, then leave by the open front, between the combs, under her feathered oars."
PARTS = {"nucleus": "Bootcaught", "membrane": "Pondwater", "cytoplasm": ("Bounce", "clumps"), "sky": "Cygnets"}
ORIGIN = {
    "maker": "the water flea herself, alive, with the cell's core for her egg",
    "today": "the world lays her whole, at the end of a stroke; the drifters she would eat live round her",
    "needs": "a giant that carries its young where you can see them, and lets them go when they are ready",
}
GLASS, WORKS, ARMS = W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]      # shell and head; gut, combs and young; oars, eye and heart
UP = W.unit([0.22, 0.93, 0.30])
FRONT = W.unit(np.cross(UP, [0.85, 0.05, -0.50]))
SIDE = np.cross(UP, FRONT)
HEAD = UP * 905 + FRONT * 95


def direction(lat, a):
    """`a` is 0 at the front and runs to either side; `lat` climbs to the head."""
    return UP * math.sin(lat) + (FRONT * math.cos(a) + SIDE * math.sin(a)) * math.cos(lat)


def shell(d, out=0.0):
    """How far out her shell stands: deep at the back, flat at the sides, drawn to a point at the tail."""
    up, front, side = float(d @ UP), float(d @ FRONT), float(d @ SIDE)
    return d * (770 + 90 * max(0, -front) ** 1.5 - 120 * side * side + 250 * max(0, -up) ** 6 + 10 * max(0, up) + out)


def slit(lat):
    """Half the width of the opening down her front, in radians round her."""
    return 0.62 * math.cos(0.8 * (lat + 0.15)) ** 0.7


def net(w):
    """The shell: two sets of ribs crossing in diamonds, one just inside the other, and a hem of beads along the opening."""
    w.part = "shell"
    for way, out in ((1, 9), (-1, -9)):
        for k in range(30):
            line = []
            a0 = k * math.tau / 30
            for lat in np.linspace(-1.42, 0.98, 74):
                a = (a0 + way * 1.05 * lat + math.pi) % math.tau - math.pi
                if abs(a) < slit(lat) + 0.05:
                    if len(line) > 4:
                        w.rod(line, 15, 6, 44, lambda i, n, k=k: W.BLUE if (i + k) % 6 == 0 else GLASS, normal=lambda p: p)
                    line = []
                    continue
                line.append(shell(direction(lat, a), out))
            if len(line) > 4:
                w.rod(line, 15, 6, 44, lambda i, n, k=k: W.BLUE if (i + k) % 6 == 0 else GLASS, normal=lambda p: p)
    w.part = "hem"
    for m in (-1, 1):
        edge = [shell(direction(lat, m * slit(lat)), 4) for lat in np.linspace(-1.40, 0.90, 90)]
        w.rod(edge, 24, 20, 28, W.BLUE, normal=lambda p: p)
        for i in range(8, 82, 3):                                 # short spines, longer toward the tail
            d = W.unit(edge[i])
            o = W.unit(FRONT * 0.8 - SIDE * m * 0.5 - UP * 0.4)
            w.rod([edge[i] + o * (16 + (52 - 0.45 * i) * t) for t in (0, 0.5, 1)], 8, 8, 20, GLASS, normal=d, taper=lambda t: 1.2 - 0.7 * t)
    w.part = "spine"
    foot = shell(-UP)
    w.rod([foot * t for t in np.linspace(0.985, 1.15, 10)], 30, 30, 26, lambda i, n: W.BLUE if i % 3 == 2 else GLASS, normal=SIDE, taper=lambda t: 1.2 - 0.9 * t)


def head(w):
    """A helmet with a beak, and one eye made of many."""
    x, y, z = SIDE, FRONT, UP
    w.part = "helmet"
    rows = 11
    for i in range(rows):
        f = math.pi * (i + 0.7) / (rows + 0.8)
        n = max(5, int(math.tau * 190 * math.sin(f) / 41))
        for k in range(n):
            b = (k + 0.5 * (i % 2)) * math.tau / n
            d = z * math.cos(f) + (x * math.cos(b) + y * math.sin(b)) * math.sin(f)
            if d @ UP < -0.62 or (d @ FRONT > 0.50 and abs(d @ SIDE) < 0.62 and -0.45 < d @ UP < 0.55) or (abs(d @ SIDE) > 0.80):
                continue                                         # the neck, a window in front of the eye, and one to each side
            r = 192 + 78 * max(0, d @ W.unit(FRONT - UP * 0.75)) ** 7
            w.plate(HEAD + d * r, d, np.cross(d, z) + 1e-6 * x, (math.pi * 190 / rows * 0.86, 6, math.tau * 190 * math.sin(f) / n * 0.86), W.BLUE if i % 4 == 2 else GLASS)
    w.part = "eye"
    c = HEAD + FRONT * 45 + UP * 12
    for i, d in enumerate(W.fibonacci(58)):
        w.plate(c + d * 88, d, W.tangent_pair(d)[0], (28, 30, 28), W.BLUE if i % 4 == 0 else ARMS)
    for d in W.fibonacci(14):
        w.plate(c + d * 44, d, W.tangent_pair(d)[0], (26, 8, 26), W.BLUE)
    w.sow(HEAD + UP * 206, UP, W.LEDGE)


def gut(w):
    """From the beak over the core, round the back, down and out by the tail, with a tail claw to sweep the front clear."""
    P = [HEAD - UP * 30 + FRONT * 120, HEAD - UP * 150 + FRONT * 10] + [direction(lat, math.pi) * r for lat, r in ((1.02, 640), (0.62, 610), (0.22, 610), (-0.18, 600), (-0.58, 590), (-0.98, 590))] + [-UP * 610 + FRONT * 40, -UP * 560 + FRONT * 300]
    path = G.smooth(np.array(P), 90)
    w.part = "gut"
    s = np.linspace(0, 1, len(path))
    G.loft(w, path, [46 + 9 * math.sin(44 * t) for t in s], lambda i, k, m, n: W.BLUE if i % 5 == 0 else WORKS, step=24, thick=8, count=10, ref=SIDE,
           skip=lambda i, k, m, n: i % 5 != 0 and (k + i // 5 * 3) % 10 < 3)
    end, go = path[-1], W.unit(path[-1] - path[-3])
    w.part = "claw"
    for m in (-1, 1):
        w.rod([end + go * (20 + 150 * t) + SIDE * m * (22 + 10 * t) + UP * 90 * t * t for t in np.linspace(0, 1, 8)], 22, 16, 24, WORKS, normal=SIDE, taper=lambda t: 1.3 - 0.9 * t)
        for i in range(7):
            t = i / 7
            p = end + go * (20 + 150 * t) + SIDE * m * (22 + 10 * t) + UP * 90 * t * t
            w.plate(p + UP * 24 - go * 6, SIDE, UP, (6, 6, 24), W.BLUE)
    w.part = "heart"                                              # high on the back, a loose basket with a slit
    c = direction(0.92, math.pi) * 735
    for i in range(9):
        b = i * math.tau / 9
        z, x, y = W.unit(c), *W.tangent_pair(W.unit(c))
        o = x * math.cos(b) + y * math.sin(b)
        w.rod([c + o * 58 * math.sin(math.pi * q) + z * 50 * math.cos(math.pi * q) for q in np.linspace(0.1, 0.9, 7)], 24, 9, 22, ARMS, normal=o)


def small_one(w, c, up, front, size):
    """One of the young, curled as its mother is: a round shell with a dark eye and its arms still folded."""
    side = np.cross(up, front)
    w.part = "young"
    for i, d in enumerate(W.fibonacci(44)):
        if d @ front > 0.72:
            continue
        r = size * (1 - 0.18 * (d @ side) ** 2 + 0.35 * max(0, -(d @ up)) ** 6)
        w.plate(c + d * r, d, W.tangent_pair(d)[0], (size * 0.42, 6, size * 0.42), W.BLUE if i % 5 == 0 else WORKS)
    h = c + up * size * 1.25 + front * size * 0.35
    w.part = "young eye"
    for d in W.fibonacci(12):
        w.plate(h + d * size * 0.26, d, W.tangent_pair(d)[0], (size * 0.24, 8, size * 0.24), ARMS)
    w.part = "young"
    for m in (-1, 1):
        w.rod([h + side * m * size * (0.35 + 0.75 * math.sin(1.7 * t)) - up * size * 1.5 * t for t in np.linspace(0, 1, 6)], 9, 7, 22, W.BLUE, normal=side)


def young(w):
    for k, (lat, a) in enumerate(((0.55, 2.35), (0.48, -2.40), (0.02, 2.62), (-0.05, -2.55), (0.05, 1.95), (-0.02, -1.92), (-0.50, 2.30), (-0.55, -2.32))):
        d = direction(lat, a)
        up = W.unit(UP - d * float(UP @ d) + 0.5 * np.cross(d, UP) * math.sin(2.1 * k))
        small_one(w, d * 590, up, W.unit(np.cross(d, up)), 64)


def oar(w, m):
    """One arm: a thick stem out of the side of the head, then two jointed branches, each with long feathers in a fan."""
    root = HEAD + SIDE * m * 165 - UP * 45
    elbow = W.unit(UP * 0.62 + SIDE * m * 0.80 + FRONT * 0.30) * 1075
    w.part = "oar"
    stem = B.bezier([root, root + SIDE * m * 95 + UP * 35, elbow], 24)
    G.loft(w, stem, [44 - 8 * t for t in np.linspace(0, 1, 24)], lambda i, k, mm, n: W.BLUE if i % 4 == 3 else ARMS, step=24, count=9, thick=8, ref=UP)
    for branch, (lean, drop) in enumerate(((0.62, 0.35), (-0.55, 0.05))):
        ends = [W.unit(W.unit(elbow) * math.cos(t) + W.unit(SIDE * m * 0.55 + FRONT * lean - UP * (0.55 + drop) - W.unit(elbow) * float(W.unit(elbow) @ (SIDE * m * 0.55 + FRONT * lean - UP * (0.55 + drop)))) * math.sin(t)) * (1075 + 18 * math.sin(3 * t))
                for t in np.linspace(0.02, 0.92, 40)]
        w.part = "oar"
        joints = np.array(ends)
        G.loft(w, joints, [27 * (1 - 0.55 * t) * (1 + 0.18 * abs(math.cos(math.pi * 4 * t)) ** 8) for t in np.linspace(0, 1, 40)], lambda i, k, mm, n: W.BLUE if i % 8 == 7 else ARMS, step=25, count=7, thick=7, ref=UP)
        w.part = "feather"
        for i in range(8, 40, 4):                                 # each feather trails, with barbs to both sides
            p, go = joints[i], W.unit(joints[i] - joints[i - 1])
            back = W.unit(-W.unit(p) * 0.55 + go * 0.85 - FRONT * 0.45 * (1 if branch == 0 else -1))
            line = [p + back * (24 + 190 * t) + go * 40 * t * t for t in np.linspace(0, 1, 9)]
            w.rod(line, 6, 6, 26, W.BLUE, normal=p, taper=lambda t: 1.2 - 0.6 * t)
            flat = W.unit(np.cross(back, W.unit(p)))
            for j in range(1, 8):
                for s in (-1, 1):
                    w.plate(line[j] + flat * s * 19 + back * 9, W.unit(p), W.unit(flat * s + back * 0.9), (6, 4, 31 - 2 * j), ARMS)


def combs(w):
    """Five pairs of leaf shaped legs in the opening, each a paddle with a fine comb along its edge."""
    for k in range(5):
        lat = 0.50 - 0.27 * k
        for m in (-1, 1):
            root = direction(lat, m * 0.50) * 500
            tip = direction(lat - 0.16, m * 0.20) * 700
            up = W.unit(np.cross(tip - root, SIDE * m))
            line = [root + (tip - root) * t + SIDE * m * 52 * math.sin(math.pi * t) for t in np.linspace(0, 1, 9)]
            w.part = "paddle"
            w.rod(line, 46, 9, 27, lambda i, n: W.BLUE if i % 4 == 0 else WORKS, normal=up, taper=lambda t: 0.55 + 0.65 * math.sin(math.pi * min(1, t * 0.9 + 0.1)))
            w.part = "comb"
            for i in range(1, 9):
                p = line[i]
                o = W.unit(FRONT * 0.75 + SIDE * m * 0.65 - UP * 0.25)
                w.rod([p + o * (30 + 74 * t) - UP * 16 * t * t for t in (0, 0.33, 0.66, 1)], 7, 5, 24, WORKS, normal=up)
            w.sow(tip + FRONT * 26, FRONT, W.WATER)


def food(w):
    """Green cells in rafts of four, drawn in toward the front from all round, and a skin of them on the egg."""
    rng = np.random.default_rng(SEED)
    room = D.Room(w)
    w.part = "raft"
    n = 0
    for _ in range(4000):
        c = W.unit(rng.normal(size=3) + FRONT * 0.7) * rng.uniform(560, 1120)
        inside = np.linalg.norm(c) < np.linalg.norm(shell(W.unit(c))) + 46
        if (inside and abs(math.atan2(c @ SIDE, c @ FRONT)) > 0.4) or not room.free(c, 50):
            continue
        go = W.unit(FRONT * 0.4 + rng.normal(size=3))
        x, y = W.tangent_pair(go)
        for i in range(4):
            q = c + x * (i - 1.5) * 21
            w.plate(q, y, go, (18, 15, 46 if i in (1, 2) else 36), GLASS if n % 3 else ARMS)
            if i in (0, 3):
                for s in (-1, 1):
                    w.plate(q + go * s * 34 + x * (i - 1.5) * 8, y, W.unit(go * s + x * (i - 1.5) * 0.6), (4, 4, 30), W.BLUE)
        room.see()
        n += 1
        if n >= 62:
            break
    w.part = "egg skin"
    for i, d in enumerate(W.fibonacci(260)):
        w.plate(d * 440, d, W.tangent_pair(d)[0], (30, 9, 30), W.BLUE if i % 5 == 0 else W.TEAMS[int(2.999 * (0.5 + 0.5 * float(d @ UP)))])
    for k, d in enumerate(W.fibonacci(60)):
        w.sow(d * 428, d, (W.BED, W.CLIMB, W.BASKET)[k % 3])


def build(w):
    head(w)
    gut(w)
    young(w)
    combs(w)
    for m in (-1, 1):
        oar(w, m)
    net(w)
    food(w)
    B.plots(w, W.LEDGE, 10, parts=("shell",))


_n = lambda v: [int(round(x)) for x in v]
SHOTS = {
    "whole": {"pos": _n(W.unit(FRONT + UP * 0.10) * 1155), "target": _n(UP * 170), "fov": 102},
    "side": {"pos": _n(W.unit(SIDE + FRONT * 0.12 - UP * 0.42) * 1160), "target": _n(UP * 60), "fov": 100},
    "back": {"pos": _n(direction(0.30, math.pi - 0.42) * 700), "target": _n(direction(-0.40, math.pi + 0.10) * 600), "fov": 98},
    "eye": {"pos": _n(HEAD + FRONT * 420 - UP * 60 + SIDE * 150), "target": _n(HEAD + FRONT * 20 - UP * 10), "fov": 84},
}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 0.8},
    {"species": "Tendril", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Radiolarian", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Frogspawn", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.7},
    {"species": "Anemone", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Mass"), ("Copepod", "Time"), ("Spore", "Space"), ("Glasscud", "Space"), ("Salp", "Time"))]
HIVES = []
