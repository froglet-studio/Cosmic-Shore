"""The inside of a mitochondrion, which used to be somebody else.

It was a bacterium. Another cell swallowed it, about two billion years ago, and for once did not digest it, and it has been in there ever since, burning
sugar and paying rent. It still has two skins, its own and the one it was swallowed in. The inner one is folded back and forth into shelves because the
work is done on the surface and it ran out of surface. Every shelf is set with small wheels on stalks, and every breath you take is for these.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "furnace"
SEED = 1019
NAME = "What the Breath Is For"
DESCRIPTION = "The power station inside a living cell. Its inner skin is folded back and forth into deep shelves, open on one side and then the other, so the way through is a long weave from end to end past the core. The edges of the shelves are set with little wheels on stalks, which is where the work gets done."
ORIGIN = {
    "maker": "a lodger, swallowed whole two billion years ago and never digested",
    "today": "a creature eats a plant and the plant is gone",
    "needs": "a creature that swallows another, keeps it, and is stronger for the rest of its life",
}
SHELL, SHELF, WHEEL = W.TEAMS
INNER, OUTER = 1030.0, 1108.0
FACE = 430.0                                                               # the shelves are cut off square here, so you can see how they go
STEP, SHELVES = 318.0, 6                                                   # the shelves are this far apart
DOOR = 330.0                                                              # the open end of a shelf stops this far short of the wall
OPEN = W.unit(np.array([0.10, 1.0, 0.16]))                                # the skins are cut away on this side


def level(k, x, y):
    """The height of shelf `k` over a point: none of them is quite flat."""
    z = (k - (SHELVES - 1) / 2) * STEP
    return z + 46 * np.sin(x * 0.0070 + y * 0.0022 + 0.5) + 30 * np.sin(y * 0.0083 - x * 0.0016) + 12 * np.sin(x * 0.011 - k * 1.3)


def lip(k, y):
    """How far along x shelf `k` goes before it turns back on itself."""
    wide = math.sqrt(max(INNER ** 2 - ((k - (SHELVES - 1) / 2) * STEP) ** 2, 1.0))
    return wide - DOOR + 46 * math.sin(y * 0.0085 + k * 2.1)


def build(w):
    rng = w.rng
    tile = 84.0

    def wheel(p, up, big):
        """A stalk with a knob of six on the end of it."""
        a, b = W.tangent_pair(up)
        w.part = "stalk"
        w.plate(p + up * 22, a, up, (13, 13, 42), W.BLUE)
        w.part = "wheel"
        for i in range(6):
            q = math.tau * i / 6
            o = a * math.cos(q) + b * math.sin(q)
            w.plate(p + up * 66 + o * 16 * big, o, up, (13.5 * big, 13 * big, 25 * big), WHEEL)

    for k in range(SHELVES):
        side = 1 if k % 2 else -1                                         # which side this one is open on
        z0 = (k - (SHELVES - 1) / 2) * STEP
        wide = math.sqrt(max(INNER ** 2 - z0 ** 2, 1.0))
        rows = int(2 * wide / tile)
        for j in range(rows):
            y = (j + 0.5) * 2 * wide / rows - wide
            if y > FACE:
                continue
            reach = math.sqrt(max(wide ** 2 - y ** 2, 0.0)) - 14
            a, b = -reach, min(reach, lip(k, y))
            n = int((b - a) / tile)
            if n < 1:
                continue
            for i in range(n):
                x = side * (a + (i + 0.5) * (b - a) / n)
                z = float(level(k, x, y))
                h = 6.0
                nrm = W.unit(np.array([-(level(k, x + h, y) - level(k, x - h, y)) / (2 * h), -(level(k, x, y + h) - level(k, x, y - h)) / (2 * h), 1.0]))
                for e in (-1, 1):
                    w.part = "shelf"
                    w.plate(np.array([x, y, z]) + nrm * e * 25, nrm, np.array([1.0, 0, 0]), (2 * wide / rows * 0.94, 7 if e > 0 else 5, (b - a) / n * 0.94),
                            W.BLUE if (i * 3 + j * 5 + k) % 13 == 0 else SHELF if e > 0 else SHELL)
                    up = level(k, x, y) - level(k, x + 95, y), level(k, x, y) - level(k, x - 95, y)
                    if e * up[0] > 4 and e * up[1] > 4 and n - i > 2:    # they stand in rows along the ridges, where the skin is tightest
                        wheel(np.array([x, y, z]) + nrm * e * 30, nrm * e, 1.75)
                    elif (2 * i + 3 * j + (e > 0)) % 5 == 0:              # the rest of the works, sunk in the skin
                        w.part = "stud"
                        g = rng.random() * math.tau
                        d = np.array([math.cos(g), math.sin(g), 0.0])
                        for v, big in ((-15, 25), (13, 18)):
                            w.plate(np.array([x, y, z]) + nrm * e * 37 + d * v, nrm, d, (big, 14, big), W.BLUE if v > 0 else WHEEL)
            if b < reach - 40:                                            # the turned edge, and a row of wheels along it
                x = side * (b + 8)
                c = np.array([x, y, float(level(k, x, y))])
                o = np.array([float(side), 0, 0])
                w.part = "lip"
                for q in (-1, 0, 1):
                    d = W.unit(o * math.cos(q * 1.0) + np.array([0, 0, 1.0]) * math.sin(q * 1.0))
                    w.plate(c + d * 25, d, np.array([0, 1.0, 0]), (26, 10, 2 * wide / rows * 0.96), W.BLUE if q == 0 else SHELF)
                if j % 2 == 0:
                    wheel(c + o * 30, o, 1.75)
    w.part = "seam"                                                       # the cut edge, drawn in one line: out along a shelf, round its end, back, and on to the next
    y = FACE + 6
    far = np.array([0, 1.0, 0])
    for k in range(SHELVES):
        side = 1 if k % 2 else -1
        z0 = (k - (SHELVES - 1) / 2) * STEP
        reach = math.sqrt(max(INNER ** 2 - z0 ** 2 - y ** 2, 0.0))
        xs = np.linspace(-reach, min(reach, lip(k, y)) + 20, 80) * side
        w.rod(np.stack([xs, np.full(80, y), level(k, xs, y)], 1), 78, 24, 74, WHEEL, normal=far, fill=0.98)
    ring = math.sqrt(INNER ** 2 - y ** 2)
    for side in (-1, 1):
        a = np.linspace(-1.12, 1.12, 60)
        w.rod(np.stack([side * np.cos(a) * ring, np.full(60, y), np.sin(a) * ring], 1), 46, 20, 74, WHEEL, normal=far, fill=0.98)
    for part, r, size, dom in (("inner", INNER, 104, SHELF), ("outer", OUTER, 128, SHELL)):
        w.part = part
        rows = int(math.pi * r / size)
        for m in range(rows):
            lat = (m + 0.5) * math.pi / rows - math.pi / 2
            n = max(int(math.tau * r * math.cos(lat) / size), 1)
            for i in range(n):
                q = math.tau * (i + 0.5 * (m % 2)) / n
                u = np.array([math.cos(q) * math.cos(lat), math.sin(q) * math.cos(lat), math.sin(lat)])
                edge = u @ OPEN + 0.05 * math.sin(6 * math.atan2(u[2], u[0]))
                if edge > (0.30 if part == "outer" else 0.36):
                    continue
                if part == "inner" and (i + m) % 3 == 0:                  # it is let go here and there, so the outer one shows through
                    continue
                w.plate(u * r, u, np.array([0, 0, 1.0]) + 0.001 * u, (size * 0.92, 8 if part == "inner" else 6, size * 0.92),
                        W.BLUE if (i + 2 * m) % 9 == 0 else dom)
                if part == "outer" and (3 * i + m) % 8 == 0:              # pores, which it lets things in by
                    w.part = "pore"
                    a, b = W.tangent_pair(u)
                    for v in range(5):
                        g = math.tau * v / 5
                        o = a * math.cos(g) + b * math.sin(g)
                        w.plate(u * (r - 26) + o * 24, o, u, (24, 8, 32), SHELL)
                    w.part = part
    w.part = "own"                                                        # it still keeps its own instructions, in loops, as it did when it lived alone
    for k, (x0, y0, big) in enumerate(((-560, -120, 118), (520, 60, 128), (-420, 180, 104), (600, -330, 112))):
        mid = (k - 1.5) * STEP * 0.98
        n = 40
        for i in range(n):
            q = math.tau * i / n
            o = np.array([math.cos(q), math.sin(q), 0.0])
            t = np.array([-math.sin(q), math.cos(q), 0.0])
            c = np.array([x0, y0, float(level(k + 1, x0, y0) + level(k + 2, x0, y0)) / 2]) + o * (big + 16 * math.sin(3 * q))
            a = o * math.cos(q * 5) + np.array([0, 0, 1.0]) * math.sin(q * 5)
            w.plate(c, np.cross(t, a), a, (9, 7, 40), W.BLUE)
            for e in (-1, 1):
                w.plate(c + a * e * 24, a, t, (15, 9, math.tau * big / n * 1.1), WHEEL if e > 0 else SHELL)
    spots = 0
    for t in range(400):                                                  # beds, on the tops and the undersides of the shelves
        k = int(rng.integers(1, SHELVES - 1))
        x, y = rng.uniform(-760, 760), rng.uniform(-760, 380)
        z = float(level(k, x, y))
        side = 1 if k % 2 else -1
        if not 520 < math.sqrt(x * x + y * y + z * z) < 960 or side * x > lip(k, y) - 110:
            continue
        e = 1 if spots % 2 else -1
        w.sow(np.array([x, y, z + e * 32]), np.array([0, 0, float(e)]), (W.BED, W.LEDGE, W.CLIMB, W.WATER)[spots // 2 % 4])
        spots += 1
        if spots == 24:
            break
    land.first(w, "seam", "own", "wheel", "pore", "stalk", "lip")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": list(up)}


SHOTS = {
    "whole": eye((160, 1150, 90), (0, 0, 0), 110),
    "weave": eye((-640, 760, 330), (260, 40, -60), 100),
    "turn": eye((800, 60, 330), (100, 420, 0), 108),
    "edge": eye((-640, -330, 10), (260, -560, -10), 104),
}
PARTS = {"nucleus": "Druse", "membrane": "Foam", "cytoplasm": ("Drop", "layers"), "sky": "Tissue"}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Charge", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Space"), ("Wisp", "Time"), ("Glasscud", "Mass"), ("Isopod", "Charge"), ("Plume", "Space"))]
HIVES = []
