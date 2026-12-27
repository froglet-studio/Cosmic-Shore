"""The tree of a placenta hanging in a lake of blood: one thick trunk by the core that divides and divides into soft fingers, a vessel looping round in every one of them, and warm jets coming up from holes in the floor.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "lunchisserved"
SEED = 2437
NAME = "Room Service for One"
DESCRIPTION = "It is a tree and it is upside down and it is standing in a lake. The core is where the cord comes in. From there it goes out into boughs, and the boughs into twigs, and at the end of every twig there is a soft finger with a loop of blood in it, just under the skin. The lake is hers. The tree is his. The two of them never touch, there is a wall between them as thin as a soap bubble, and everything goes through that wall. Air. Sugar. Some of last night's curry. Come down among the fingers and feel the jets come up through the floor, one from each hole, eighty times a minute. Nobody asked her for any of this. She was only having a sit down. He has just had his elevenses. It is room service, for one, for nine months, and he has never once said thank you."
ORIGIN = {
    "maker": "two people who have not met yet",
    "today": "the twenty-second week, a sit down, and a kick",
    "needs": "a great many fingers, a lake, and a wall too thin to see",
}
TREE, LOOP, LAKE = (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1])
UP = np.array([0.0, 1.0, 0.0])


def ok(p, lo=446, hi=1160):
    return lo < np.linalg.norm(p) < hi


def bezier(a, b, c, n):
    return [a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t * t for t in np.linspace(0, 1, n)]


def tube(w, part, pts, r0, r1, col, pale, sides=6, thick=9, start=462):
    """A soft pipe with a wall of patches; `pale` picks the rows that shine."""
    P = np.array(pts)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    m = max(1, int(L[-1] / max(34, r0 * 1.15)))
    Q = np.stack([np.interp(np.linspace(0, L[-1], m + 1), L, P[:, k]) for k in range(3)], axis=1)
    o = None
    for i in range(m):
        c, g = (Q[i] + Q[i + 1]) / 2, Q[i + 1] - Q[i]
        s = np.linalg.norm(g)
        g = g / s
        o = W.tangent_pair(g)[0] if o is None else W.unit(o - g * float(o @ g))
        b = np.cross(g, o)
        r = r0 + (r1 - r0) * (i + 0.5) / m
        for j in range(sides):
            f = math.tau * (j + 0.5 * (i % 2)) / sides
            d = o * math.cos(f) + b * math.sin(f)
            if ok(c + d * r, start):
                w.part = part
                w.plate(c + d * r, d, g, (2 * r * math.tan(math.pi / sides) * 0.93, thick, s * 0.93), W.BLUE if pale(i, j, m) else col)


def finger(w, p, g, rng, big):
    """The end of a twig: a soft thumb with a round top, one half of it glass, and the loop of blood inside."""
    g = W.unit(g + UP * -0.22 * rng.uniform(0, 1))
    o, b = W.tangent_pair(g)
    r, L = 34 * big, 128 * big
    a0 = rng.uniform(0, math.tau)
    for i, (h, q) in enumerate(((0.12, 0.8), (0.42, 1.0), (0.72, 0.97))):
        for j in range(6):
            f = a0 + math.tau * j / 6
            if j in (1, 2):                                                  # you can see in
                continue
            d = o * math.cos(f) + b * math.sin(f)
            c = p + g * L * h + d * r * q
            if ok(c):
                w.part = "finger"
                w.plate(c, d, g, (r * q * 1.06, 7, L * 0.28), W.BLUE if j == 0 or i == 2 and j % 2 else TREE)
    for j in range(5):
        f = a0 + math.tau * j / 5
        d = o * math.cos(f) + b * math.sin(f)
        c = p + g * (L * 0.93 + r * 0.42) + d * r * 0.56
        if ok(c):
            w.part = "finger"
            w.plate(c, d * 0.7 + g, g - d, (r * 0.62, 7, r * 0.7), W.BLUE if j % 2 else TREE)
    f = a0 + math.tau * 1.5 / 6
    side = o * math.cos(f + math.pi / 2) + b * math.sin(f + math.pi / 2)
    pts = [p + side * 15 * big * math.cos(t) + g * (L * 0.12 + L * 0.72 * math.sin(t)) for t in np.linspace(0, math.pi, 9)]
    w.part = "loop"
    w.rod([q for q in pts if ok(q)], 13 * big, 13 * big, 34, LOOP)


def tree(w, rng):
    """Seven boughs, each three times divided. Fingers stand clear of one another: a place that is taken is left."""
    tips, taken = [], []
    for k, d in enumerate(W.fibonacci(11)):
        if d[1] > 0.72 or k == 5:
            continue
        d = W.unit(d + UP * -0.12)
        a = d * 476
        u, v = W.tangent_pair(d)
        f0 = rng.uniform(0, math.tau)
        e0 = a + d * 150 + (u * math.cos(f0) + v * math.sin(f0)) * 40
        tube(w, "bough", bezier(a, a + d * 80, e0, 9), 47, 36, TREE, lambda i, j, m: j == 0, 7, 11, 456)
        for m in range(3):
            f = f0 + math.tau * m / 3
            s = u * math.cos(f) + v * math.sin(f)
            e1 = W.unit(e0 + s * 205) * (np.linalg.norm(e0) + 105)
            way = bezier(e0 + (e1 - e0) * 0.10, e0 + d * 70 + s * 50, e1, 8)
            tube(w, "twig", way, 25, 17, TREE, lambda i, j, m: j == 0, 5, 8)
            g = W.unit(way[-1] - way[-2])
            for q in range(6):
                h = math.tau * q / 5 + f
                x, y = W.tangent_pair(g)
                out = W.unit(g * (0.95 if q < 5 else 3) + (x * math.cos(h) + y * math.sin(h)) * (1.0 if q < 5 else 0))
                p = e1 + out * 26
                tips.append((p, out))
            for t in (0.35, 0.62):                                           # and along the twig
                i = int(t * 7)
                g = W.unit(way[i + 1] - way[i])
                x, y = W.tangent_pair(g)
                h = rng.uniform(0, math.tau)
                out = W.unit(g * 0.4 + x * math.cos(h) + y * math.sin(h))
                tips.append((way[i] + out * 32, out))
    for p, g in tips:
        big = rng.uniform(1.35, 1.75)
        mid = p + g * 115
        if np.linalg.norm(p + g * 230) > 1130 or np.linalg.norm(p + g * 150) < 500 or any(np.linalg.norm(mid - q) < 138 for q in taken):
            continue
        taken.append(mid)
        finger(w, p, g, rng, big)
    return taken


def cord(w):
    """Where the cord comes in: three pipes in a lazy twist, out through the top."""
    for k, (r, col) in enumerate(((44, LOOP), (30, TREE), (30, TREE))):
        pts = []
        for t in np.linspace(0, 1, 40):
            f = math.tau * k / 3 + 5.5 * t
            pts.append(UP * (470 + 660 * t) + np.array([math.cos(f), 0, math.sin(f)]) * 66 + np.array([1.0, 0, 0.3]) * 170 * t * t)
        tube(w, "cord", pts, r, r, col, lambda i, j, m: (i + j) % 6 == 0, 7, 10)


def jets(w, rng, taken):
    """From holes in the floor of the lake: a curl that opens like a mushroom, and red cells tumbling in it."""
    for k in range(6):
        f = math.tau * k / 6 + 0.3
        c = np.array([math.cos(f), 0, math.sin(f)]) * (560 if k % 2 else 760)
        y0 = -math.sqrt(1125 ** 2 - (560 if k % 2 else 760) ** 2)
        for j in range(12):                                                  # the hole
            e = np.array([math.cos(math.tau * j / 12), 0, math.sin(math.tau * j / 12)])
            w.part = "hole"
            w.plate(c + UP * y0 + e * 62, UP - e * 0.5, np.cross(UP, e), (44, 13, 29), W.BLUE if j % 3 == 0 else LAKE)
        for s in range(3):
            pts = [c + UP * (y0 + 18 + 380 * t) + np.array([math.cos(q), 0, math.sin(q)]) * (18 + 92 * t ** 1.6) for t in np.linspace(0, 1, 22) for q in (6.4 * t + math.tau * s / 3,)]
            w.part = "jet"
            w.rod([p for p in pts if ok(p)], 19, 12, 40, W.BLUE if s == 0 else LAKE)
    n = 0
    for _ in range(1500):
        if n == 150:
            break
        d = W.unit(rng.normal(size=3))
        p = d * rng.uniform(560, 1125)
        if p[1] > 420 or any(np.linalg.norm(p - q) < 130 for q in taken):
            continue
        n += 1
        o = W.unit(rng.normal(size=3))
        u, v = W.tangent_pair(o)
        for j in range(5):                                                   # a red cell: a ring that is thin in the middle
            a = math.tau * j / 5
            w.part = "red"
            w.plate(p + (u * math.cos(a) + v * math.sin(a)) * 22, o, u * math.cos(a) + v * math.sin(a), (27, 13, 20), LAKE)


def build(w):
    rng = np.random.default_rng(SEED)
    taken = tree(w, rng)
    cord(w)
    jets(w, rng, taken)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bough", "cord", "loop", "twig", "finger", "hole", "jet", "red")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([760, 420, 760], [0, 40, 0], 112),
    "fingers": eye([-640, -90, 520], [-300, -330, -160], 104),
    "lake": eye([330, -900, 420], [0, -60, 0], 112),
    "cord": eye([-520, 860, -330], [60, 330, 0], 108),
}
PARTS = {"nucleus": "Rubberduck", "membrane": "Bodyworks", "cytoplasm": ("Bloodstream", "streams"), "sky": "Gullet"}
FLORA = [
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Koi", "Time", 4), ("Hippo", "Mass", 2), ("Moth", "Space", 4), ("Firefly", "Charge", 4))]
HIVES = []
