"""A quarry the size of a world: the ground cut away in square benches, and what is left standing because nobody has got to it yet.

The world is laid out as a cube blown up into a ball, so every cut is square to its neighbours. The height of each column is a hill, rounded
down to a whole number of benches: that is all a quarry is.
"""
import math

import numpy as np

import land
import world as W

KEY = "quarry"
SEED = 761
NAME = "The Quarry"
DESCRIPTION = "A whole world cut away in square steps, with uncut towers left between the pits. Drop down the benches to the floor, swing under a hoisted block, and climb out by another face."
ORIGIN = {
    "maker": "a colony that eats the ground in straight lines and moves on",
    "today": "grazers here take whatever is nearest and leave no edge (ECOSYSTEM 41.3)",
    "needs": "a bite that is always the same size",
}
H = W.frame([0.44, 0.31, 0.84], [0.8, 0.3, -0.5])
M, STEP, FLOOR = 12, 46.0, 452.0
AXES = [(np.array(n, float), np.array(u, float)) for n, u in (((1, 0, 0), (0, 1, 0)), ((0, 1, 0), (0, 0, 1)), ((0, 0, 1), (1, 0, 0)), ((-1, 0, 0), (0, 0, 1)), ((0, -1, 0), (1, 0, 0)), ((0, 0, -1), (0, 1, 0)))]
PITS = [(H @ W.unit(np.array(v, float)), r) for v, r in (((1, 0.5, 0.3), 0.75), ((-0.6, 0.9, -0.2), 0.62), ((-0.5, -0.7, 0.8), 0.7), ((0.4, -0.8, -0.7), 0.66), ((-0.7, 0.2, -0.9), 0.5))]


def spot(f, i, j):
    """The direction of a corner or a middle (i and j run 0 to M) on face f."""
    n, u = AXES[f]
    v = np.cross(n, u)
    a, b = (math.tan((t / M - 0.5) * math.pi / 2) for t in (i, j))
    return H @ W.unit(n + u * a + v * b)


def height(d):
    """Benches above the floor: a hill everywhere, and nothing where a pit has been dug."""
    near = min(math.acos(np.clip(d @ p, -1, 1)) / r for p, r in PITS)
    rough = 0.5 * math.sin(7 * d[0] + 2) + 0.5 * math.sin(8 * d[1] + 4 * d[2])
    return int(np.clip(round(5.2 * (near - 0.40) + 0.9 * rough), 0, 5))


def block(w, c, x, y, z, half, team, part="block"):
    """A cut block: six faces, and the two lifting pins on its top."""
    w.part = part
    for n, a, b, p, q, r in ((x, y, z, *[half[i] for i in (0, 1, 2)]), (y, z, x, *[half[i] for i in (1, 2, 0)]), (z, x, y, *[half[i] for i in (2, 0, 1)])):
        for s in (-1, 1):
            w.plate(c + n * s * p, n, b, (2 * q - 9, 7, 2 * r - 9), team)


def build(w):
    top = {}
    for f in range(6):
        for i in range(M):
            for j in range(M):
                top[f, i, j] = height(spot(f, i + 0.5, j + 0.5))
                if (i * 17 + j * 29 + f * 13) % 31 == 0 and 0 < i < M - 1 and 0 < j < M - 1:
                    top[f, i, j] += 5 + (i + j) % 3              # a stack left standing, to show where the ground once was
    for (f, i, j), h in top.items():
        d = spot(f, i + 0.5, j + 0.5)
        corners = [spot(f, i + a, j + b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
        r = FLOOR + STEP * h
        along = W.unit(corners[1] + corners[2] - corners[0] - corners[3])
        wide, deep = (np.linalg.norm(corners[a] + corners[b] - corners[c] - corners[e]) / 2 * r for a, b, c, e in ((1, 2, 0, 3), (2, 3, 0, 1)))
        w.part = "bench"
        w.plate(d * r, d, along, (deep * 0.9, 9, wide * 0.9), W.TEAMS[0] if h == 0 else W.TEAMS[2] if h > 5 else W.BLUE)
        for (a, b), (p, q) in (((1, 2), (1, 0)), ((3, 0), (-1, 0)), ((2, 3), (0, 1)), ((0, 1), (0, -1))):
            if (f, i + p, j + q) in top:
                low = top[f, i + p, j + q]
            else:
                low = height(W.unit(spot(f, i + 0.5 + p, j + 0.5 + q)))
            e = W.unit(corners[a] + corners[b])
            run = W.unit(corners[b] - corners[a])
            out = W.unit(e - d * (e @ d))
            for k in range(low, h):                              # the face, one course to a bench
                rr = FLOOR + STEP * (k + 0.5)
                L = np.linalg.norm(corners[b] - corners[a]) * rr
                w.part = "face"
                w.plate(e * rr - out * 5, out, run, (STEP * 0.84, 8, L * 0.88), W.TEAMS[2] if h > 5 and k >= 3 else W.TEAMS[1] if k % 2 else W.BLUE)
                if k == h - 1 and (i * 5 + j * 3 + f + p) % 7 == 0:
                    w.part = "drill"                             # the row of holes the next cut will follow
                    for s in range(-2, 3):
                        w.plate(e * (r + 9) - out * 22 + run * s * L * 0.17, d, run, (8, 8, 8), W.TEAMS[(k + 1) % 3])
        kind = (i * 7 + j * 11 + f * 5) % 9
        if h == 0 and kind < 2:
            w.sow(d * (r + 6), d, W.WATER)
        elif 1 <= h <= 4 and kind < 2:
            w.sow(d * (r + 6), d, (W.LEDGE, W.BED)[kind])
        elif h >= 5 and kind < 2:
            w.sow(d * (r + 6), d, W.CLIMB)
    for k, (d, size) in enumerate(PITS):                         # a hoist over each pit, with a block on its way up
        a, b = W.tangent_pair(d)
        e = 1.7 * k
        x = a * math.cos(e) + b * math.sin(e)
        y = np.cross(d, x)
        team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        head = d * 960
        w.part = "hoist"
        for i in range(3):
            q = math.tau * i / 3
            o = x * math.cos(q) + y * math.sin(q)
            foot = W.unit(d * math.cos(size * 0.6) + o * math.sin(size * 0.6))
            base = foot * (FLOOR + STEP * height(foot) + 14)
            w.rod([base, head + o * 16], 17, 17, 60, trim)
            for t in (0.3, 0.55, 0.8):
                p = base + (head - base) * t
                w.plate(p + d * 14, np.cross(d, o), W.unit(np.cross(np.cross(d, o), head - base)), (9, 9, 40), W.BLUE)
        lift = 640 + 50 * (k % 3)
        for s in (-1, 1):
            w.rod([d * (lift + 70) + x * s * 30, head + x * s * 9 - d * 30], 6, 6, 46, W.BLUE)
        turn = 0.5 * k
        u = x * math.cos(turn) + y * math.sin(turn)
        block(w, d * lift, u, d, np.cross(u, d), (64, 40, 46), team)
        w.sow(d * (lift + 48), d, W.BASKET)
        for i in range(4):                                       # and a few cut ones waiting on the floor
            q = 1.3 + 1.6 * i + k
            o = x * math.cos(q) + y * math.sin(q)
            p = W.unit(d + o * (0.11 + 0.035 * i))
            t = W.unit(np.cross(p, o + 0.4 * y))
            if height(p) == 0:
                block(w, p * (FLOOR + 32 + 40 * (i == 3)), t, p, np.cross(t, p), (30, 19, 22), team if i % 2 else trim, "cut")
    land.first(w, "drill", "block", "hoist", "cut")


def by(k, a, r, b, tr, ta=0.0, fov=92):
    d = PITS[k][0]
    x, y = W.tangent_pair(d)
    return {"pos": (d * r + x * a + y * b).tolist(), "target": (d * tr + x * ta).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "pit": by(0, 300, 860, 130, 520, -60),
    "floor": by(1, 130, 520, -90, 660, -160, 100),
    "hoist": by(2, -260, 720, 220, 700, 0, 90),
    "benches": by(3, 90, 960, 330, 480, 0, 92),
}
PARTS = {"nucleus": "Ziggurat", "membrane": "Minecarts", "cytoplasm": ("Wreck", "layers"), "sky": "Sierra"}
FLORA = [
    {"species": "Lupin", "element": "Charge", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Allium", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ram", "Mass", 5), ("Swallow", "Time", 6), ("Jerboa", "Time", 5), ("Beetle", "Mass", 5), ("Firefly", "Charge", 5), ("Crane", "Space", 3))]
HIVES = []
