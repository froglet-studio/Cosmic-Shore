"""A balloon that has been rubbed on a jumper and is held over a head: the core is inside the balloon, and every hair stands up to touch it.

The balloon has too much of something and the hair too little. They do not care what. They want to be next to each other.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "onmyjumper"
SEED = 1669
NAME = "Rub It on Your Jumper"
DESCRIPTION = "Do it again. Rub it on your jumper, fast, now hold it over my head, now is it working, is it working? It is working. Two thousand hairs have got up and are leaning on tiptoe to touch the balloon, and none of them could tell you why. If you ask a scientist it takes them a good deal longer and it comes to the same thing. The core is in the balloon. Fly up through the hair from the roots, go round the outside where the ends are feeling about, and go in by the knot, where somebody has tied it very badly."
ORIGIN = {
    "maker": "one jumper, one balloon, and somebody's little sister",
    "today": "it is working",
    "needs": "a thing that makes everything near it stand up and reach",
}
HAIR, RUBBER, SPARK = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
KNOT = W.unit([0.62, 0.62, 0.48])                                            # where the balloon was tied


def shape(d):
    """A balloon is a ball that is drawn out towards its knot."""
    t = float(d @ KNOT)
    return 520 + 26 * t + 70 * max(0.0, t - 0.80) / 0.20


def balloon(w):
    """Bands round it from the knot to the crown, tight as a drum, the mouth left open, a window of shine, and a string."""
    u, v = W.tangent_pair(KNOT)
    rows = 15
    for i in range(rows):
        a = math.pi * (i + 1.35) / (rows + 0.9)
        r = 520 * math.sin(a)
        m = max(8, int(math.tau * r / 108))
        for j in range(m):
            f = math.tau * (j + 0.5 * (i % 2)) / m
            o = u * math.cos(f) + v * math.sin(f)
            d = KNOT * math.cos(a) + o * math.sin(a)
            if (i * 3 + j) % 5 == 0 and i > 2:                               # you can see through it, more or less
                continue
            shine = float(d @ W.unit([-0.5, 0.6, 0.62])) > 0.93
            w.part = "rubber"
            w.plate(d * shape(d), d, np.cross(KNOT, o), (100, 9, math.tau * r / m * 0.93), W.BLUE if shine or i % 5 == 4 else RUBBER)
    for k in range(4):
        w.part = "knot"
        w.ring(KNOT * (606 + 34 * k), KNOT, (74, 42, 58, 96)[k], 18, 32, (12, 8, 10, 14)[k], RUBBER if k % 2 == 0 else W.BLUE)
    P = [KNOT * (740 + 330 * t) + u * 70 * math.sin(7 * t) * (0.3 + t) - UP * 260 * t * t for t in np.linspace(0, 1, 40)]
    w.part = "string"
    w.rod(P, 15, 13, 40, W.BLUE)


def head(w):
    """The top of a head, a very wide low hill, in patches of scalp with a parting down it."""
    c = np.array([0.0, -1560.0, 0.0])
    for i in range(1, 10):
        a = 0.075 * i
        m = int(math.tau * 760 * math.sin(a) / 104)
        for j in range(m):
            f = math.tau * (j + 0.5 * (i % 2)) / m
            d = np.array([math.sin(a) * math.cos(f), math.cos(a), math.sin(a) * math.sin(f)])
            p = c + d * 780
            if abs(p[0] - 90) < 40 or not 460 < np.linalg.norm(p) < 1125:
                continue
            w.part = "scalp"
            w.plate(p, d, W.unit(np.cross(d, [0, 0, 1.0])), (92, 13, 92), W.BLUE)


def hairs(w):
    """Every hair starts on the head, bends over to the balloon and ends a hand off it, facing it."""
    rng = np.random.default_rng(SEED)
    root = np.array([0.0, -1560.0, 0.0])
    n = 118
    for k in range(n):
        r = 0.72 * math.sqrt((k + 0.5) / n)
        f = k * 2.39996
        d = np.array([math.sin(r) * math.cos(f), math.cos(r), math.sin(r) * math.sin(f)])
        a = root + d * 800
        side = W.unit(np.array([a[0], 0.0, a[2]]) + 1e-6)
        climb = 0.10 + 1.62 * (math.hypot(a[0], a[2]) / 520) ** 0.9 + rng.normal() * 0.05   # how far round the balloon it gets
        climb = min(climb, 2.05)
        e = -UP * math.cos(climb) + side * math.sin(climb)
        end = e * (585 + 22 * rng.random())
        m1 = a + d * 170 + side * 40
        m2 = end + e * (190 + 40 * rng.random()) - UP * 40
        P = [a * (1 - t) ** 3 + 3 * m1 * t * (1 - t) ** 2 + 3 * m2 * t * t * (1 - t) + end * t ** 3 for t in np.linspace(0, 1, 40)]
        L = W.resample(np.array(P), 64)
        for i in range(len(L) - 1):
            p = (L[i] + L[i + 1]) / 2
            if not 455 < np.linalg.norm(p) < 1130:
                continue
            g = W.unit(L[i + 1] - L[i])
            q = W.unit(W.unit(p) - g * float(W.unit(p) @ g))
            t = i / len(L)
            w.part = "hair"
            w.plate(p, q, g, (30 * (1 - 0.35 * t), 9, 60), W.BLUE if k % 6 == 0 else HAIR)


def sparks(w):
    """The part that crackles: small forked jumps between the balloon and the nearest hair, and up in the empty sky."""
    rng = np.random.default_rng(SEED + 1)
    for k, d in enumerate(W.fibonacci(40)):
        if d[1] < -0.35:
            continue
        d = W.unit(d + rng.normal(size=3) * 0.1)
        if float(d @ KNOT) > 0.75:
            continue
        u, v = W.tangent_pair(d)
        p = d * 610
        for i in range(5):
            q = p + d * rng.uniform(46, 78) + (u * rng.normal() + v * rng.normal()) * 46
            if np.linalg.norm(q) < 1110:
                g = q - p
                w.part = "spark"
                w.plate((p + q) / 2, W.tangent_pair(W.unit(g))[0], g, (44 - 5 * i, 32, float(np.linalg.norm(g)) * 0.92), SPARK)
            p = q


def build(w):
    balloon(w)
    hairs(w)
    head(w)
    sparks(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hair", "rubber", "knot", "spark", "scalp", "string")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-160, 60, 1160], [0, -60, 0], 114),
    "roots": eye([330, -900, 520], [-60, -420, 0], 106),
    "knot": eye(KNOT * 1090 + np.array([-160, 60, 160]), [0, 0, 0], 104),
    "ends": eye([-1040, -240, 260], [0, -160, 0], 106),
}
PARTS = {"nucleus": "Jackinthebox", "membrane": "Balloonrace", "cytoplasm": ("Thunderstorm", "layers"), "sky": "Thunderhead"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Porcupine", "Charge", 2), ("Gecko", "Time", 3), ("Tern", "Space", 3), ("Kitten", "Mass", 2))]
HIVES = []
