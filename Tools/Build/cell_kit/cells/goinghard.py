"""Cement going hard: broken grains of clinker, each growing a coat of needles, and the needles of one locking into the needles of the next.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "goinghard"
SEED = 2027
NAME = "It Is Not Drying, It Is Growing"
DESCRIPTION = "Everybody says to leave it and let it dry. It is not drying. You could pour it at the bottom of the sea and it would set. The core is one grain of cement, about four hours after it met the water, and it has started to grow. So has everybody else. Needles come out all over, very thin, very slowly, and they go out into the wet looking for somebody. Fly along them. They meet in the middle, and go in between each other like fingers, and that is it. That is what a bridge is. There are some flat six-sided plates as well, just growing about in the gaps on their own. Round the other side there is a very large hole with four toes, because next door has a cat."
ORIGIN = {
    "maker": "a man with a mixer, a board to kneel on and a sign that says WET",
    "today": "he has gone in for five minutes",
    "needs": "bridges that both sides are building at once",
}
GRAIN, NEEDLE, PLATE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
G = [(np.array(c, float), r) for c, r in (
    ([760, 210, -150], 205), ([-640, 470, -120], 190), ([-560, -420, 330], 215), ([330, -700, -170], 200), ([190, 640, -480], 195),
    ([-90, -330, -760], 190), ([-300, 700, 430], 150), ([560, -200, 600], 150))]


def ok(p, lo=446, hi=1140):
    return lo < np.linalg.norm(p) < hi


def grains(w):
    """Broken grains: each a lump of flat facets, a few of the facets knocked in."""
    rng = np.random.default_rng(SEED)
    for c, r in G:
        n = 60
        for i, d in enumerate(W.fibonacci(n)):
            R = r * (0.86 + 0.14 * abs(math.sin(3.1 * d[0] + 5.3 * d[1] + 4.7 * d[2])))
            p = c + d * R
            if ok(p):
                z = R * 0.40
                w.part = "grain"
                w.plate(p, W.unit(d + rng.normal(size=3) * 0.16), rng.normal(size=3), (z, 16, z), W.BLUE if i % 7 == 0 else GRAIN)


def needles(w):
    """Needles off every grain: long ones on the side that faces a neighbour or the core, short ones elsewhere, alternating so that two coats mesh."""
    rng = np.random.default_rng(SEED + 1)
    taken = []

    def one(p, d, long, colour):
        q = p + d * long
        for t in (0.5, 1.0):
            m = p + (q - p) * t
            if any(np.linalg.norm(m - x) < 30 for x in taken):
                return
        n = max(1, int(round(long / 92)))
        for i in range(n):
            m = p + d * long * (i + 0.5) / n
            if not ok(m, 440):
                return
            z = 25 * (1 - 0.55 * (i + 0.5) / n)
            w.part = "needle"
            w.plate(m, W.tangent_pair(d)[0], d, (z, z, long / n * 0.95), colour)
        taken.extend([p + d * long * t for t in (0.35, 0.65, 0.98)])

    homes = G + [(np.zeros(3), 430.0)]
    for a, (c, r) in enumerate(homes):
        others = [(e, s) for b, (e, s) in enumerate(homes) if b != a]
        for d in W.fibonacci(96 if a < len(G) else 210):
            d = W.unit(d + rng.normal(size=3) * 0.10)
            p = c + d * (r + 14)
            gap = min((np.linalg.norm(e - p) - s for e, s in others if float((e - p) @ d) > 0.80 * np.linalg.norm(e - p)), default=9999)
            if gap < 420:
                long = gap * rng.uniform(0.62, 0.84)
            else:
                long = rng.uniform(70, 170) if a < len(G) else rng.uniform(50, 120)
            if long > 40:
                one(p, d, long, W.BLUE if rng.random() < 0.10 else NEEDLE)


def plates(w):
    """Six-sided plates in the gaps, in small stacks."""
    rng = np.random.default_rng(SEED + 2)
    put = []
    for t in range(4000):
        if len(put) > 19:
            break
        c = W.unit(rng.normal(size=3)) * rng.uniform(640, 1000)
        R = rng.uniform(80, 135)
        if any(np.linalg.norm(c - g) < s + R + 60 for g, s in G) or any(np.linalg.norm(c - q) < 280 for q in put):
            continue
        put.append(c)
        n = W.unit(rng.normal(size=3))
        u, v = W.tangent_pair(n)
        for k in range(int(rng.integers(1, 4))):
            for e in range(6):
                f = math.tau * e / 6 + 0.12 * k
                d = u * math.cos(f) + v * math.sin(f)
                for q in range(2):
                    p = c + d * R * (0.36 + 0.42 * q) + n * 40 * k
                    if ok(p):
                        w.part = "plate"
                        w.plate(p, n, d, (R * (0.42 + 0.46 * q), 16, R * 0.38), W.BLUE if q and k == 0 and e % 3 == 0 else PLATE)


def build(w):
    needles(w)
    plates(w)
    grains(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "plate", "needle", "grain")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([80, 160, 1120], [0, 0, 0], 112),
    "bridge": eye([420, 520, 560], [420, 60, -200], 100),
    "between": eye([-820, 40, 620], [-350, 60, 0], 104),
    "under": eye([120, -1020, 330], [0, -200, -150], 106),
}
PARTS = {"nucleus": "Cementmixer", "membrane": "Throughtheeye", "cytoplasm": ("Burr", "layers"), "sky": "Knockingoff"}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Mass", 2), ("Tern", "Space", 4), ("Gecko", "Time", 3), ("Isopod", "Charge", 4))]
HIVES = []
