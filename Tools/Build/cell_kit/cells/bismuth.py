"""Hopper crystals: stairs that go down and in, square inside square, on every face of every block.

A crystal here grew fastest along its edges, so each face was left behind and became a pit of square steps. Large blocks, middling ones
grown into their corners, all of a cluster square to one another. The sheen changes with the depth of the step, as it does on the metal,
so the way down is always the way the colours run. The ground is the same thing begun again, flat: square spirals set edge to edge.
"""
import math

import numpy as np

import detail
import world as W

KEY = "bismuth"
SEED = 313
NAME = "Hopper Crystals"
DESCRIPTION = "Great metal crystals whose every face is a square stair going down. Drop into one, follow the colours to the middle, and come out through the opposite face."
ORIGIN = {
    "maker": "loose mass setting on the edges of a block faster than on its faces, one row at a time",
    "today": "mass laid beside mass does not grow, and has no edges it prefers (ECOSYSTEM 41.3.3)",
    "needs": "a block that takes in loose prisms along its rims and leaves its faces behind",
}
FACES = [(np.array(n, float), np.array(a, float), np.array(b, float)) for n, a, b in (
    ((1, 0, 0), (0, 1, 0), (0, 0, 1)), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), ((0, 1, 0), (0, 0, 1), (1, 0, 0)),
    ((0, -1, 0), (1, 0, 0), (0, 0, 1)), ((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (0, 1, 0), (1, 0, 0)))]


def sheen(k, shift):
    """The colour of the k-th step down: two steps to a colour, and a bright lip where it changes."""
    return W.TEAMS[(k // 2 + shift) % 3]


def hopper(w, c, F, half, step, shift, skip=()):
    """One block: `half` from its middle to a face, stairs `step` wide going in on all six sides, until a way through is left."""
    door = max(34.0, half * 0.24)
    n = int((half - door) / step)
    w.part = "stair"
    for f, (nn, aa, bb) in enumerate(FACES):
        if f in skip:
            continue
        up, a, b = F @ nn, F @ aa, F @ bb
        for k in range(n):
            h = half - 11 - k * step                             # half the square: held in from the edge, where the next face begins
            z = half - k * step * 0.80
            team = sheen(k, shift)
            for q in range(4):                                   # four bars, each running past the next, as the crystal spirals
                x, y = ((a, b), (b, -a), (-a, -b), (-b, a))[q]
                long = 2 * h - step
                m = max(1, round(long / 54))
                for i in range(m):
                    t = (i + 0.5) / m - 0.5
                    p = c + up * (z - 5) + y * (h - step / 2) + x * (t * long + step / 2)
                    w.plate(p, up, x, (step * 0.88, 9, long / m * 0.92), team)
                if k % 2 == 0:                                   # the lip that catches the light
                    m = max(1, round(long / 80))
                    for i in range(m):
                        t = (i + 0.5) / m - 0.5
                        w.plate(c + up * (z + 3) + y * (h - 3) + x * (t * long + step / 2), up, x, (5, 8, long / m * 0.95), W.BLUE)
        if half > 90:
            w.sow(c + up * (half - 2 * step * 0.8 + 3) + a * (half - 2.5 * step) + b * (half - 2.5 * step), up, (W.LEDGE, W.CLIMB, W.BASKET)[f % 3])


def clusters(w):
    rng = np.random.default_rng(SEED)
    room = detail.Room(w)
    seats = W.fibonacci(9)
    for i, d in enumerate(seats):
        d = W.unit(d + 0.10 * rng.normal(size=3))
        half = (150, 122, 136)[i % 3]
        r = (800, 905, 720)[(i * 2) % 3]
        spin = W.unit(rng.normal(size=3))
        F = W.frame(W.unit(d + 0.45 * spin), W.unit(np.cross(d, spin)))
        c = d * r
        hopper(w, c, F, half, half / 7.2, i)
        # the young ones, square to it, each grown from a corner
        corners = [np.array((x, y, z), float) for x in (1, -1) for y in (1, -1) for z in (1, -1)]
        rng.shuffle(corners)
        grown = 0
        for e in corners:
            small = half * (0.52, 0.40, 0.30)[grown % 3]
            p = c + F @ e * (half + small * 0.94)
            if not 416 + small * 1.75 < np.linalg.norm(p) < 1172 - small * 1.75 or any(
                    np.linalg.norm(p - seats[j] * (800, 905, 720)[(j * 2) % 3]) < 215 + small for j in range(9) if j != i):
                continue
            hopper(w, p, F, small, small / 4.3, i + 1 + grown)
            grown += 1
            if grown == 3:
                break
    room.see()
    # crystals still loose in the melt
    laid = 0
    for _ in range(3000):
        if laid >= 16:
            break
        p = W.unit(rng.normal(size=3)) * rng.uniform(520, 1090)
        half = rng.uniform(26, 44)
        if not room.free(p, half * 1.75, 14):
            continue
        axis = W.unit(rng.normal(size=3))
        F = W.frame(axis, W.unit(np.cross(axis, rng.normal(size=3))))
        w.part = "seed"
        for nn, aa, bb in FACES:                                 # a hollow frame, two steps deep
            up, a, b = F @ nn, F @ aa, F @ bb
            for k, team in ((0, W.TEAMS[laid % 3]), (1, W.TEAMS[(laid + 1) % 3])):
                h = half * (1 - 0.36 * k)
                for x, y in ((a, b), (b, -a), (-a, -b), (-b, a)):
                    w.plate(p + up * (half - 0.3 * half * k) + y * (h - 5) + x * 4, up, x, (8.5, 6, 2 * h * 0.84), team)
        room.see()
        laid += 1


def ground(w):
    """Square spirals over the core, six great fields of them, each turned to the field beside it."""
    w.part = "key"
    n = 4
    for f, (nn, aa, bb) in enumerate(FACES):
        for i in range(n):
            for j in range(n):
                def at(x, y):
                    s, t = math.tan(((i + x) / n - 0.5) * math.pi / 2), math.tan(((j + y) / n - 0.5) * math.pi / 2)
                    return W.unit(nn + aa * s + bb * t)
                own = W.TEAMS[(i + j + f) % 3]
                turn = (i + 2 * j + f) % 4
                corners = [(0.08, 0.08), (0.92, 0.08), (0.92, 0.92), (0.08, 0.92), (0.08, 0.29), (0.71, 0.29), (0.71, 0.71), (0.29, 0.71), (0.29, 0.50), (0.52, 0.50)]
                pts = [(x, y) if turn == 0 else (1 - y, x) if turn == 1 else (1 - x, 1 - y) if turn == 2 else (y, 1 - x) for x, y in corners]
                for q in range(len(pts) - 1):
                    p0, p1 = at(*pts[q]), at(*pts[q + 1])
                    long = np.linalg.norm(p1 - p0) * 440
                    m = max(1, round(long / 40))
                    for s in range(m):
                        p = W.unit(p0 * (1 - (s + 0.5) / m) + p1 * (s + 0.5) / m)
                        lift = 440 + 3.2 * q
                        w.plate(p * lift, p, p1 - p0, (17, 7, long / m * 0.94), own)
                if (i * j + f) % 3 == 0:
                    p = at(0.5, 0.5)
                    w.sow(p * 476, p, W.BED if (i + j) % 2 else W.WATER)


def build(w):
    clusters(w)
    ground(w)


_S = W.fibonacci(9)


def near(i, a, b, c, look, fov=86):
    d = _S[i]
    u, v = W.tangent_pair(d)
    r = (800, 905, 720)[(i * 2) % 3]
    p = d * r + u * a + v * b + d * c
    return {"pos": p.tolist(), "target": (d * r + d * look).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "face": near(1, 210, 90, 120, 0),
    "inside": near(3, 40, 30, 70, -200, 96),
    "cluster": near(4, -330, 120, 60, 0),
    "ground": near(6, 120, 260, -190, -330, 90),
}
PARTS = {"nucleus": "Puzzlecube", "membrane": "Mindthecandles", "cytoplasm": ("Topofthestairs", "even"), "sky": "Giantrise"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 9, "cap": 13, "sites": W.BED, "scale": 0.9},
    {"species": "Spire", "element": "Charge", "count": 7, "cap": 10, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Snowflake", "element": "Space", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 7, "sites": W.BASKET, "scale": 0.5},
    {"species": "Coral", "element": "Time", "count": 7, "cap": 10, "sites": W.WATER, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Swift", "Charge"), ("Glasscud", "Space"), ("Dragonfly", "Time"), ("Copepod", "Space"), ("Silkmoth", "Time"))]
HIVES = []
