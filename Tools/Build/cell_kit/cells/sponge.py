"""Glass Sponge: woven baskets stand on the core among the six-rayed glass they are knitted from; three old ones lie open.

The baskets are plants (VenusBasket, Tools/Build/subject_figures.py), each with its crystal in the foot. The world is
their glass: barbed six-rayed stars adrift, and three dead baskets on their sides with a flank broken away. They stand in a mat of the same glass,
long threads crossed by short ones, worn into holes; small stars and slivers settle on it from above.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "sponge"
SEED = 17
NAME = "Glass Sponge"
DESCRIPTION = "Dive into a woven glass basket, circle the crystal at its foot, and slip out between two ribs. Three old baskets lie broken open. Fly in at one end and out through the side."
ORIGIN = {
    "maker": "a living plant (Garrett, 2026-12-23): ribs climb from the crystal and throw out half hoops until they meet",
    "today": "the VenusBasket species grows the baskets at this cell's PlantScale; the stars and the old baskets are laid by the world",
    "needs": "a pair of shrimp that never leave their basket: a creature that takes a plant as its home and dies with it",
}
DIRS = W.fibonacci(10)
OLD = (2, 5, 7)


def star(w, c, R, L, dom, wide):
    """A six-rayed spicule: three needles crossing square, barbed toward their tips."""
    for i in range(3):
        n = R[:, (i + 1) % 3]
        for m in (-1, 1):
            z = R[:, i] * m
            w.rod([c + z * wide * 1.6, c + z * L], wide, wide, L / 5, dom if i else W.BLUE, normal=n, taper=lambda t: 1.2 - 0.85 * t)
            for q in (0.42, 0.62, 0.8):
                for k in range(4):
                    a = k * math.pi / 2 + math.pi / 4
                    o = n * math.cos(a) + np.cross(z, n) * math.sin(a)
                    b = c + z * L * q + o * wide * 0.8
                    w.rod([b, b + o * L * 0.13 + z * L * 0.11], 2.6, 2.6, L * 0.18, dom, normal=z)


def old_basket(w, p, axis, dom, other, L=430.0, R=92.0, n=16, rows=12):
    z, up = W.unit(axis), W.unit(p)
    y = W.unit(up - z * (up @ z))
    x = np.cross(y, z)
    rad = lambda t: R * (0.62 + 0.38 * math.sin(math.pi * min(1, t * 0.8 + 0.12)))
    ray = lambda a: x * math.cos(a) + y * math.sin(a)
    at = lambda a, t, out=0.0: p + ray(a) * (rad(t) + out) + z * (t - 0.5) * L

    def gone(k, t):                             # the broken flank, on the side away from the core
        off = abs((k / n * math.tau - 1.75 + math.pi) % math.tau - math.pi)
        return off < 0.8 * math.sin(math.pi * min(1, max(0, (t - 0.15) / 0.65)))
    w.part = "old basket"
    step = math.tau / n
    for k in range(n):
        a = k * step
        for j in range(rows):
            if gone(k, (j + 0.5) / rows):
                continue
            t0, t1 = j / rows, (j + 1) / rows
            A, B = at(a, t0), at(a, t1)
            w.add((A + B) / 2, W.frame(B - A, ray(a)), (6, 5, np.linalg.norm(B - A) * 0.8), dom if k % 2 else other)
            if gone(k + 1, (j + 0.5) / rows):
                continue
            m = a + step / 2
            if j % 2 == 0:
                C, D = at(a + 0.05, (j + 0.5) / rows, 7), at(a + step - 0.05, (j + 0.5) / rows, 7)
                w.add((C + D) / 2, W.frame(D - C, ray(m)), (5, 3.5, np.linalg.norm(D - C)), W.BLUE)
            elif (j // 2 + k) % 2:
                C, D = at(a + 0.12, t0 + 0.02, 1), at(a + step - 0.12, t1 - 0.02, 1)
                w.add((C + D) / 2, W.frame(D - C, ray(m)), (8, 2.6, np.linalg.norm(D - C) * 0.8), dom)
    for t in (0.06, 0.94):
        for a in (4.0, 5.4):
            w.sow(at(a, t, 14), ray(a), W.LEDGE)


def mat(w, rng):
    """The felt a sponge bed lies on: threads along a slow drift, tied across by short bars, with holes worn in it."""
    room = D.Room(w)
    drift, worn = D.wander(31, 1.3), D.wander(8, 2.4)
    lines = D.streams(drift, 0.072, step=0.055, longest=60, shortest=5, tries=1500, seed=4)
    for i, line in enumerate(lines):
        for k in range(len(line) - 1):
            d = W.unit(line[k] + line[k + 1])
            if worn(d)[2] > 0.52 or not room.free(d * 440, 7, 22):
                continue
            go = W.unit(line[k + 1] - line[k])
            lift = 432 + 6 * math.sin(k * 1.1 + i * math.pi)
            w.part = "thread"
            w.plate(d * lift, d, go, (4.6, 3.4, 21), W.BLUE if i % 3 else W.TEAMS[i // 3 % 3])
            if (k + i) % 2 == 0:
                w.part = "tie"
                w.plate(line[k] * 432 + np.cross(line[k], go) * 15, line[k], np.cross(line[k], go), (3.4, 3, 23), W.TEAMS[int(3 * (0.5 + 0.499 * worn(d)[0]))])


def small_star(w, c, size, dom, rng):
    """The same six rays without their barbs."""
    x = W.unit(rng.normal(size=3))
    y = W.unit(np.cross(x, rng.normal(size=3)))
    w.part = "small star"
    for i, z in enumerate((x, y, np.cross(x, y))):
        for m in (-1, 1):
            w.rod([c + z * m * 5, c + z * m * size], 4.4, 4.4, size / 2, W.BLUE if i == 0 else dom, taper=lambda t: 1.3 - 0.8 * t)


def settle(w, rng):
    room = D.Room(w)
    n = 0
    for _ in range(1300):
        d = W.unit(rng.normal(size=3))
        size = 16 + 30 * rng.random() ** 1.8
        p = d * (430 + size + 690 * rng.random() ** 1.3)
        if n < 190 and np.linalg.norm(p) < 1130 and room.free(p, size * 0.75 + 8, size + 20):
            small_star(w, p, size, W.TEAMS[n % 3], rng)
            room.see()
            n += 1


def build(w):
    big = []
    for i, d in enumerate(DIRS):
        if i in OLD:
            old_basket(w, d * 560, np.cross(d, DIRS[(i + 3) % 10]), W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3])
        else:
            big.append(d)
            w.sow(d * 418, d, W.WATER)
    w.part = "star"
    n = 0
    for i, q in enumerate(W.fibonacci(46)):
        p = q * (780 + 230 * math.sin(i * 2.4))
        if np.linalg.norm(p) < 470 or any(np.linalg.norm(p - d * np.clip(p @ d, 410, 1040)) < 235 for d in big):
            continue
        if any(np.linalg.norm(p - DIRS[o] * 560) < 330 for o in OLD):
            continue
        x = W.unit(w.rng.normal(size=3))
        y = W.unit(np.cross(x, q))
        star(w, p, np.stack([x, y, np.cross(x, y)], 1), (62, 92, 126)[n % 3], W.TEAMS[(n + n // 3) % 3], (6, 8, 10)[n % 3])
        n += 1
    k = 0
    for d in W.fibonacci(70):
        if max(d @ b for b in DIRS) < 0.93:
            w.sow(d * 420, d, W.BED if k % 2 else W.CLIMB)
            k += 1
    rng = np.random.default_rng(SEED)
    mat(w, rng)
    settle(w, rng)


_m, _o = DIRS[4], DIRS[5]
SHOTS = {
    "whole": {"azimuth": 24, "elevation": 18, "radius": 1010, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "mouth": {"pos": (_m * 1190 + np.array([40, 60, 0])).tolist(), "target": (_m * 500).tolist(), "fov": 72},
    "old": {"pos": (_o * 760 + np.cross(_o, [0, 1, 0]) * 300).tolist(), "target": (_o * 560).tolist(), "fov": 72},
    "mat": {"pos": [-60, -330, 420], "target": [-300, -330, -60], "fov": 84},
    "among": {"pos": [760, 420, 520], "target": [100, 200, -500], "fov": 74},
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Wicker", "cytoplasm": ("Splinter", "layers"), "sky": "Spiral"}
FLORA = [
    {"species": "VenusBasket", "element": "Time", "count": 7, "cap": 7, "sites": W.WATER, "scale": 5.0},
    {"species": "Lantern", "element": "Space", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.8},
    {"species": "GhostBells", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 2.0},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.6},
    {"species": "PixieCup", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.6},
    {"species": "Coral", "element": "Mass", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Time"), ("Copepod", "Charge"), ("Salp", "Time"), ("Salp", "Space"), ("Glasscud", "Time"), ("Brittlestar", "Mass"))]
HIVES = []
