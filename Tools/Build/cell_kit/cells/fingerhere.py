"""A plasma ball in a dark room: threads of light wandering from the core to the glass, and one thick one that has found a fingertip.

Each thread is a way through the gas that happens to be easy. It heats its own path, so it stays there, and it rises because it is hot.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import limb

KEY = "fingerhere"
SEED = 1583
NAME = "Go On, Touch It"
DESCRIPTION = "It is after bedtime. There is a glass ball on the desk with a small storm in it, and the storm is not very interested in anything. It feels about on the inside of the glass. Then somebody puts a finger on the outside, and it drops whatever it was doing and comes. It is only looking for a way out, and you are the best one it has met. Fly out along a thread to where it spreads on the glass. Then find the finger. All the others are thin because that one is not."
ORIGIN = {
    "maker": "a shop at a science museum, and somebody who saved up",
    "today": "one finger, on the left, for as long as they can stand it",
    "needs": "a light in the core that comes to whoever is nearest the wall",
}
GLASS, STORM, HEAT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
TOUCH = W.unit([-0.66, 0.24, 0.72])


def thread(w, d, rng, thick, part_dom, branch=0):
    """One thread from the core to the glass: a wandering line that leans up as it goes, with a glow round the thick ones."""
    u, v = W.tangent_pair(d)
    k = rng.uniform(0, 9, 4)
    P = []
    for t in np.linspace(0, 1, 40):
        r = 452 + 588 * t
        wob = 150 * math.sin(math.pi * t) * (0.6 if thick > 20 else 1.0)
        p = d * r + (u * math.sin(5.0 * t + k[0]) + v * math.sin(6.5 * t + k[1])) * wob * 0.7 + (u * math.sin(17 * t + k[2]) + v * math.sin(15 * t + k[3])) * 20
        p = p + UP * 110 * math.sin(math.pi * t) * (0.3 if thick > 20 else 1)
        P.append(W.unit(p) * r)
    w.part = "thread"
    w.rod(P, thick, thick, 48, part_dom, normal=u)
    if branch:
        i = 16 + int(rng.integers(0, 8))
        e = W.unit(P[-1] + (u * rng.choice([-1, 1]) + v * rng.uniform(-1, 1)) * 330) * 1040
        Q = [W.unit(P[i] * (1 - t) + e * t) * (np.linalg.norm(P[i]) * (1 - t) + 1040 * t) + u * 26 * math.sin(9 * t + k[0]) * math.sin(math.pi * t) for t in np.linspace(0.05, 1, 22)]
        w.rod(Q, thick * 0.66, thick * 0.66, 46, part_dom, normal=u)
        return P, Q
    return P, None


def foot(w, p, R, dom, rng):
    """Where a thread meets the glass it goes out over it in a star."""
    d = W.unit(p)
    u, v = W.tangent_pair(d)
    n = 9 if R > 100 else 6
    for q in range(n):
        a = math.tau * q / n + rng.uniform(-0.2, 0.2)
        L = R * rng.uniform(0.7, 1.1)
        Q = [W.unit(d * 1050 + (u * math.cos(a + 0.4 * s) + v * math.sin(a + 0.4 * s)) * L * s) * 1050 for s in np.linspace(0.16, 1, 6)]
        w.part = "foot"
        w.rod(Q, 24, 11, 38, dom, normal=d)


def finger(w):
    """The finger itself: its whorls, pressed flat on the glass, and the tip of it behind."""
    u = W.unit(UP - TOUCH * float(UP @ TOUCH))
    v = np.cross(TOUCH, u)
    for r in range(1, 9):
        a, b = 27 * r * 1.25, 27 * r
        n = max(6, int(math.tau * (a + b) / 2 / 46))
        for j in range(n):
            f = math.tau * (j + 0.5 * (r % 2)) / n
            if r > 4 and math.cos(f) < -0.86:
                continue
            p = W.unit(TOUCH * 1086 + u * a * math.cos(f) + v * b * math.sin(f)) * (1086 + 5 * r)
            w.part = "print"
            w.plate(p, W.unit(p), W.unit(-u * a * math.sin(f) + v * b * math.cos(f)), (18, 40, 40), HEAT if r % 2 else W.BLUE)


def ball(w):
    """The glass, only its shine: two bright curved windows, a seam, and the collar it stands in."""
    for c, wide, high in ((W.unit([0.62, 0.62, 0.48]), 5, 7), (W.unit([-0.5, -0.35, -0.8]), 4, 5)):
        u, v = W.tangent_pair(c)
        for i in range(-wide, wide + 1):
            for j in range(-high, high + 1):
                if i == 0 or j == 0:                                         # a window reflected in it, with its bars
                    continue
                p = W.unit(c * 1100 + u * 62 * i + v * 62 * j) * 1100
                w.part = "shine"
                w.plate(p, W.unit(p), v, (54, 8, 54), W.BLUE)
    for r in range(5):
        y = -760 - 66 * r
        R = 760 - 60 * r + 16 * (r % 2)
        n = int(math.tau * R / 82)
        for j in range(n):
            f = math.tau * (j + 0.5 * (r % 2)) / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            p = o * R + UP * y
            if np.linalg.norm(p) < 1140:
                w.part = "stand"
                w.plate(p, W.unit(o - UP * 0.4), np.cross(UP, o), (60, 8, 74), W.BLUE if r == 0 else GLASS)
    for k in range(3):
        w.part = "stand"
        w.ring(-UP * (560 + 80 * k), UP, 190 + 40 * k, 20, 16, 16, GLASS if k % 2 == 0 else W.BLUE)


def build(w):
    rng = np.random.default_rng(SEED)
    P, _ = thread(w, TOUCH, rng, 60, HEAT)
    for q in range(3):                                                       # two or three more lean over to see what it has found
        L = [p + W.tangent_pair(TOUCH)[0] * 58 * math.sin(i / 4.0 + 2.1 * q) + W.tangent_pair(TOUCH)[1] * 58 * math.cos(i / 4.0 + 2.1 * q) for i, p in enumerate(P)]
        L = [p for p in L if 440 < np.linalg.norm(p) < 1060]
        w.part = "glow"
        w.rod(L, 15, 15, 48, HEAT if q else W.BLUE, normal=TOUCH)
    foot(w, P[-1], 170, HEAT, rng)
    kept = []
    for d in W.fibonacci(160):
        if d @ TOUCH > 0.72 or d[2] > 0.90 or d @ UP < -0.62 or any(d @ e > 0.885 for e in kept):
            continue
        kept.append(d)
    for k, d in enumerate(kept):
        P, Q = thread(w, d, rng, 24, STORM, branch=d[2] < 0.72)
        foot(w, P[-1], 112, STORM if k % 2 else GLASS, rng)
        if Q is not None:
            foot(w, Q[-1], 90, GLASS, rng)
    finger(w)
    ball(w)
    e = setting.Empty(w, UP, 200)
    for k, p in enumerate(e.places(50, 30, 90, low=480)):                    # sparks that have lost their thread
        n = W.unit(rng.normal(size=3))
        w.part = "spark"
        w.plate(p, n, W.tangent_pair(n)[0], (12, 12, 44), GLASS if k % 2 else W.BLUE)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "thread", "print", "foot", "glow", "stand", "shine")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


Z = np.array([0.0, 0.0, 1.0])
SHOTS = {
    "whole": eye([120, 40, 1150], [-30, 0, 0], 114),
    "finger": eye(TOUCH * 560 + np.array([330, 260, 330]), TOUCH * 1000, 100),
    "out": eye([330, 520, -420], [820, 300, 420], 104),
    "under": eye([380, -560, 760], [-160, 200, 0], 108),
}
PARTS = {"nucleus": "Lookingatyou", "membrane": "Laboratory", "cytoplasm": ("Helix", "even"), "sky": "Attic"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "FrostFlower", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Firefly", "Charge", 6), ("Kitten", "Mass", 1), ("Silkmoth", "Time", 4), ("Hedgehog", "Space", 2))]
HIVES = []
