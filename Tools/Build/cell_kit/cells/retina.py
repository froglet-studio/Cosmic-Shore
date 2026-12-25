"""The back of an eye, and the core is the light coming in.

Everything stands with its foot to the light and its head to the dark, which is the wrong way round and works. The cones come in three
kinds, one to each colour, and the rods between them see no colour at all. What catches the light is a stack of thin discs, and in a cone the
stack is open down the middle, so each one is a tunnel of rings with a round room under it and a splayed foot for a door.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "retina"
SEED = 757
NAME = "Where Light Lands"
DESCRIPTION = "The back of an eye, with the core for the light. Three kinds of cone, one to a colour, stand among pale rods that see no colour at all. Go in at a cone's foot, up through the round room and out along a tunnel of thin rings, or weave between the rods."
ORIGIN = {
    "maker": "an animal that had to know which way the light was, and then could not stop looking",
    "today": "domains are colours that cells and vessels wear; nothing in the world can see one",
    "needs": "a plant that wakes only for one domain, and passes the word to its neighbours when that colour flies past",
}
CONES = 20


def around(d):
    x = W.unit(np.cross(d, [0.31, 0.12, 0.94]))
    return x, np.cross(d, x)


def sites():
    """Where the cones stand and which colour each one sees, neighbours as unlike as they can be; then the rods, in what room is left."""
    rng = np.random.default_rng(SEED)
    cones = np.array([W.unit(g + rng.normal(size=3) * 0.05) for g in W.fibonacci(CONES)])
    near = np.argsort(-(cones @ cones.T), axis=1)[:, 1:6]
    best = None
    for _ in range(600):
        kind = rng.permutation([i % 3 for i in range(CONES)])
        clash = sum(kind[i] == kind[j] for i in range(CONES) for j in near[i])
        if best is None or clash < best[0]:
            best = (clash, kind)
    rods = []
    for g in rng.permutation(W.fibonacci(1500)):
        if (cones @ g).max() < math.cos(0.29) and all(g @ q < math.cos(0.265) for q in rods):
            rods.append(g)
    return cones, best[1], np.array(rods)


def cone(w, d, dom, turn):
    x, y = around(d)
    o = lambda a: x * math.cos(a) + y * math.sin(a)
    at = lambda r, a, h: d * h + o(a) * r
    w.part = "disc"                                              # the stack that catches the light, narrowing as it goes out
    n = 15
    for k in range(n):
        h = 762 + 27 * k
        r = 96 - 2.0 * k
        m = 12
        for j in range(m):
            a = turn + math.tau * (j + 0.5 * (k % 2)) / m
            w.plate(at(r, a, h), d, o(a), (math.tau * (r - 19) / m * 0.95, 9, 38), dom)
            if k == n - 1 and j % 4 == 0:
                w.sow(at(r, a, h + 6), d, W.LEDGE)
    w.part = "stem"                                              # three thin ribs outside the stack hold it to the room below
    for j in range(3):
        a = turn + math.tau * j / 3
        w.rod([at(125 - 2.0 * (h - 762) / 27, a, h) for h in np.linspace(742, 1130, 9)], 9, 9, 48, W.BLUE)
    w.part = "bulb"                                              # the round room, its wall made of long leaves
    prof = lambda h: 74 + 56 * math.sin(math.pi * (h - 545) / 190) ** 0.8
    for j in range(12):
        a = turn + math.tau * j / 12
        hs = np.linspace(550, 730, 5)
        for h0, h1 in zip(hs[:-1], hs[1:]):
            p, q = at(prof(h0), a, h0), at(prof(h1), a, h1)
            r = (prof(h0) + prof(h1)) / 2
            w.plate((p + q) / 2, np.cross(q - p, np.cross(d, o(a))), q - p, (math.tau * r / 12 * 0.80, 8, np.linalg.norm(q - p) * 0.9), dom)
        if j % 4 == 1:
            w.sow(at(prof(640) + 8, a, 640), o(a), W.CLIMB)
    w.part = "collar"
    for j in range(11):
        a = turn + math.tau * j / 11
        w.plate(at(84, a, 742), d, o(a), (math.tau * 74 / 11 * 0.94, 13, 28), W.BLUE)
        w.plate(at(72, a, 536), d, o(a), (math.tau * 62 / 11 * 0.94, 13, 26), W.BLUE)
    w.part = "foot"                                              # eight toes, spread towards the light, a bead at the end of each
    for j in range(8):
        a = turn + math.tau * j / 8
        pts = [at(66 + 92 * q ** 1.5, a + 0.25 * q, 524 - 78 * q) for q in np.linspace(0.05, 1, 6)]
        w.rod(pts, 17, 10, 30, dom, taper=lambda q: 1.2 - 0.5 * q)
        if j % 2:
            w.sow(pts[3] + d * 10, d, W.BED if j % 4 == 1 else W.WATER)


def rod(w, d, k):
    """A rod sees only that there is light: a thin pile of square leaves, all pale, each turned a little on the last."""
    x, y = around(d)
    sway = lambda h: 13 * math.sin(h / 135 + 1.7 * k)
    at = lambda h: d * h + x * sway(h) + y * 13 * math.cos(h / 160 + k)
    w.part = "rod"
    for i in range(23):
        h = 662 + 21 * i
        a = 0.13 * i + k
        w.plate(at(h), d, x * math.cos(a) + y * math.sin(a), (58, 8, 58), W.BLUE)
    w.part = "thread"
    w.rod([at(h) for h in np.linspace(478, 640, 6)], 11, 11, 36, W.BLUE)
    c = at(560)
    for g in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)):             # open at both ends, where the thread goes through
        m = x * g[0] + y * g[1] + d * g[2]
        w.part = "bead"
        w.plate(c + m * 21, m, np.cross(m, d + x * 0.3 + y * 0.2), (31, 8, 31), W.TEAMS[k % 3])


def build(w):
    cones, kind, rods = sites()
    for i, d in enumerate(cones):
        cone(w, d, W.TEAMS[kind[i]], i * 0.7)
    for k, d in enumerate(rods):
        rod(w, d, k)
    land.first(w, "disc", "collar", "bulb")
    room.open_starts(w)


_C = sites()[0]
_d = _C[8]
_x, _y = around(_d)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": np.asarray(p).round(1).tolist(), "target": np.asarray(q).round(1).tolist(), "fov": fov, "up": np.asarray(up).round(3).tolist()}


SHOTS = {
    "whole": eye(_d * 1010 - _x * 620 + _y * 330, _d * 560 + _x * 160 - _y * 60, 100, _d),
    "wood": eye(_d * 900 + _x * 270, _d * 640 - _x * 420 + _y * 120, 98, _d),
    "tunnel": eye(_d * 1158, _d * 500, 92, _x),
    "feet": eye(-_d * 60 + _x * 445, _d * 620 + _x * 330, 100, _y),
    "room": eye(_d * 566 + _x * 30, _d * 720 - _x * 60, 104, _y),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Veins", "cytoplasm": ("Dust", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.3},
    {"species": "StarMoss", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Tendril", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.3},
    {"species": "Haircap", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Glasscud", "Time"), ("Spore", "Mass"), ("Wisp", "Space"), ("Isopod", "Charge"), ("Plume", "Time"))]
HIVES = []
