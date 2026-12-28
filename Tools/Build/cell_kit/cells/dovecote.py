"""Twelve round bowls that stand on the core shoulder to shoulder, lined from foot to rim with niches. Somebody lit a lamp
in a third of them, and the lamps climb each bowl in six strings.
"""
import math

import numpy as np

import world as W

KEY = "dovecote"
SEED = 193
NAME = "Dovecote"
DESCRIPTION = "Twelve great bowls, wall to wall, each lined to the rim with little stone niches. Follow a string of lamps down one, go through the arch at its foot, and look up into the next."
ORIGIN = {
    "maker": "built by a flock, niche by niche, each bird walling its own on top of the last",
    "today": "the world lays the niches; hives in the game grow cells, but only flat combs",
    "needs": "a hive that lays its comb round a hollow, with the open side in",
}
D = np.array([W.unit(np.array(v, float)) for a in (1, -1) for b in (1, -1) for v in
              ((0, a, b * 1.618034), (a, b * 1.618034, 0), (b * 1.618034, 0, a))]) @ W.frame([0.3, 0.5, 0.81]).T
FOOT, TALL, ROWS = 526.0, 80.0, 7


def wide(r):
    """The angle from a bowl's middle to its wall: as wide as its neighbours leave room for, all the way up."""
    return 0.5535 - 66.0 / r


def build(w):
    for i, d in enumerate(D):
        near = D[np.argsort(-(D @ d))[1]]                      # niches are counted from a neighbour, so arches face each other
        u = W.unit(near - d * (near @ d))
        v = np.cross(d, u)
        colour, lamp = W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3]
        way = 1 if i % 2 else -1

        def spot(r, f, back=0.0):
            a = wide(r) + back / r
            o = u * math.cos(f) + v * math.sin(f)
            return (d * math.cos(a) + o * math.sin(a)) * r, W.unit(o * math.cos(a) - d * math.sin(a)), -u * math.sin(f) + v * math.cos(f)

        for k in range(ROWS + 1):
            r = FOOT + TALL * k
            many = 5 * round(math.tau * r * math.sin(wide(r)) / 5 / 82)
            a1 = math.tau / many
            across = r * math.sin(wide(r))
            for q in range(many):
                f, g = a1 * q, a1 * (q + 0.5)
                off = lambda x: abs(((x / math.tau * 5 + 0.5) % 1) - 0.5) / 5 * math.tau * across      # how far from facing a neighbour
                arch, arch2 = k < 2 and off(f) < 74, k < 2 and off(g) < 74
                w.part = "shelf"
                p, o, t = spot(r, g, 22)
                if not (arch2 and k == 1):
                    w.plate(p, W.unit(p), t, (42, 8, a1 * across * 0.90), W.BLUE if k in (0, 2, ROWS) else colour)
                if k == ROWS:
                    continue
                w.part = "wall"
                if not arch:
                    p, o, t = spot(r + TALL / 2, f, 22)
                    w.plate(p, t, W.unit(p), (40, 8, TALL * 0.82), colour)
                if arch2:
                    continue
                w.part = "back"
                p, o, t = spot(r + TALL / 2, g, 47)
                w.plate(p, o, t, (TALL * 0.86, 6, a1 * across * 0.92), colour)
                turn = (g / math.tau * 6 + way * k * 0.32) % 1     # six strings of lamps wind up the bowl
                if turn < 0.34:
                    w.part = "lamp"
                    p, o, t = spot(r + 23, g, 20)
                    w.plate(p, o, W.unit(p), (30, 30, 30), lamp)
                    p, o, t = spot(r + 46, g, 20)
                    w.plate(p, o, W.unit(p), (17, 17, 13), W.BLUE)
                elif 0.6 < turn < 0.72 and k % 2:
                    p, o, t = spot(r + 8, g, 14)
                    w.sow(p, W.unit(W.unit(p) - 0.5 * o), (W.CLIMB, W.LEDGE)[(k // 2 + i) % 2])
        w.part = "perch"                                       # hoops hung in the middle of the bowl, to fly through
        for k, R in ((0, 84), (1, 108), (2, 132)):
            w.ring(d * (690 + 130 * k), d, R, 13, 13, 14 + 4 * k, lamp if k % 2 else W.BLUE)
        w.sow(d * 480, d, W.BASKET)
    w.part = "floor"                                           # paving in rings about each bowl's foot
    for x in W.fibonacci(1000):
        i = int(np.argmax(D @ x))
        a = math.acos(np.clip(D[i] @ x, -1, 1)) * 470
        o = W.unit(D[i] - x * (x @ D[i])) if a > 8 else W.tangent_pair(x)[0]
        ring = int(a // 44)
        w.plate(x * (474 - 4 * (ring % 2)), x, o, (45, 9, 45), W.BLUE if ring in (1, 4) else W.TEAMS[(i + (ring > 4)) % 3])
        if ring == 2 and int(a) % 4 == 0:
            w.sow(x * 476, x, W.BED)


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


_a = D[2]
_b = D[int(np.argsort(-(D @ _a))[1])]
_s = np.cross(_a, W.unit(_b - _a * (_a @ _b)))
SHOTS = {
    "whole": {"azimuth": 24, "elevation": 22, "radius": 1010, "distance": 1.0, "centreOrigin": True, "fov": 48},
    "down": eye(_a * 1130 + _s * 60, _a * 500 - _s * 60, 92),
    "up": eye(_a * 540 - _s * 90, _a * 1000 + _s * 90, 96),
    "arch": eye(_a * 590 - W.unit(_b - _a * (_a @ _b)) * 120, _b * 640, 94),
}
PARTS = {"nucleus": "Potterswheel", "membrane": "Masonry", "cytoplasm": ("Lamplight", "streams"), "sky": "Recitals"}
FLORA = [
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 0.6},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 1.0},
    {"species": "LanternCap", "element": "Space", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 1.1},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Time"), ("Flittermouse", "Space"), ("Harvestman", "Charge"), ("Wisp", "Mass"), ("Beetle", "Space"))]
HIVES = []
