"""Sinkholes. Rain ate the rock from below until the roof fell in, fourteen times over, and each hole opens into the same
drowned hall. Trees on the rim let their roots down the whole depth of it to drink, and every root rings the water.
"""
import math

import numpy as np

import land
import world as W

KEY = "cenotes"
SEED = 163
NAME = "Cenotes"
DESCRIPTION = "Fourteen sinkholes that open into one drowned hall. Dive in beside the long hanging roots, level out over the rings on the water, and fly under the arches from one hole to the next."
ORIGIN = {
    "maker": "dissolved by the water of the core, which rose, ate the rock from beneath and sank again",
    "today": "the world lays the rock; the hanging roots are laid too, not grown",
    "needs": "a plant that grows downwards from a ledge until it finds the core, then thickens",
}
HOLES = 14
D = W.fibonacci(HOLES) @ W.frame([0.5, 0.2, 0.84]).T
FLOOR = 478.0
ROOF, LOWER, ROOT = W.RUBY, W.JADE, W.GOLD


def width(r):
    """How wide a hole is at a height: a neck near the rim, a bell beneath it."""
    t = np.clip((1060 - r) / 520, 0, 1)
    return 134 + 210 * t ** 1.5 + 0.0 * r


def lobed(i, f, r):
    return float(width(r)) * (1 + 0.07 * math.sin(3 * f + i) + 0.04 * math.sin(5 * f + 2 * i + r * 0.01))


def in_other(p, i, slack=0.0):
    """Whether a point of one bell lies inside another."""
    r = np.linalg.norm(p)
    for j, d in enumerate(D):
        if j != i:
            h = p @ d
            if h > 0 and np.linalg.norm(p - d * h) < float(width(h)) - slack:
                return True
    return False


def build(w):
    rng = w.rng
    for i, d in enumerate(D):
        u, v = W.tangent_pair(d)
        w.part = "wall"
        rows = 11
        hs = np.linspace(1064, 512, rows + 1)
        for k in range(rows):
            h = (hs[k] + hs[k + 1]) / 2
            many = max(12, round(math.tau * float(width(h)) / 60))
            for q in range(many):
                f = math.tau * (q + 0.5 * (k % 2)) / many
                o, t = u * math.cos(f) + v * math.sin(f), -u * math.sin(f) + v * math.cos(f)
                R = lobed(i, f, h)
                p = d * h + o * R
                if np.linalg.norm(p) < 500 or in_other(p, i, 26):
                    continue
                run = W.unit(d * (hs[k] - hs[k + 1]) + o * (lobed(i, f, hs[k]) - lobed(i, f, hs[k + 1])))
                long = math.hypot(hs[k] - hs[k + 1], float(width(hs[k])) - float(width(hs[k + 1])))
                w.plate(p, W.unit(np.cross(run, t)), run, (math.tau * R / many * 0.9, 9, long * 0.9), W.BLUE if k == 5 else ROOF if k < 5 else LOWER)
                if k in (2, 4, 7) and q % 4 == 0:
                    w.sow(p - o * 8, W.unit(d * 0.5 - o), (W.CLIMB, W.BASKET)[q // 4 % 2])
        w.part = "arch"                                        # pale edges where one bell breaks into the next
        for q in range(150):
            f = math.tau * q / 150
            o = u * math.cos(f) + v * math.sin(f)
            low = next((h for h in np.arange(1040, 520, -6) if in_other(d * h + o * lobed(i, f, h), i, 6)), None)
            if low and q % 2 == 0:
                p = d * low + o * lobed(i, f, low)
                f2 = f + math.tau / 75
                o2 = u * math.cos(f2) + v * math.sin(f2)
                low2 = next((h for h in np.arange(1040, 520, -6) if in_other(d * h + o2 * lobed(i, f2, h), i, 6)), low)
                p2 = d * low2 + o2 * lobed(i, f2, low2)
                L = np.linalg.norm(p2 - p)
                if L < 60:
                    w.plate((p + p2) / 2, o, p2 - p, (15, 13, L * 0.86), W.BLUE)
        w.part = "rim"                                         # the forest floor round the hole, tilted down into it
        for j in range(5):
            R = 160 + 50 * j
            many = round(math.tau * R / 56)
            h = 1090 + 12 * math.sin(min(j, 3) * 0.8)
            for q in range(many):
                f = math.tau * (q + 0.5 * (j % 2)) / many
                o = u * math.cos(f) + v * math.sin(f)
                p = W.unit(d * h + o * R) * (1106 + 10 * j - (22 if j == 0 else 0))
                near = np.sort(-(D @ W.unit(p)))
                if j > 2 and near[1] - near[0] < 0.05:
                    continue
                w.plate(p, W.unit(W.unit(p) - o * 0.25), o, (50, 11, 46), W.BLUE if j == 0 else ROOT)
        w.part = "root"
        n = 9 + i % 3
        for q in range(n):
            f = math.tau * (q + 0.6 * rng.random()) / n
            o, t = u * math.cos(f) + v * math.sin(f), -u * math.sin(f) + v * math.cos(f)
            R = rng.uniform(70, 104)
            end = FLOOR + 16 if q % 3 else rng.uniform(600, 780)
            s = np.linspace(0, 1, 60)
            hh = 1100 + (end - 1100) * s
            P = d * hh[:, None] + o * (R + (118 - R) * (1 - s) ** 6 + 40 * s * (q % 2))[:, None] + (o[None] * np.sin(s * 7 + q)[:, None] + t[None] * np.cos(s * 6 + q * 2)[:, None]) * 9 * s[:, None]
            w.rod(P, 15, 15, 37, ROOT, normal=o, fill=0.9, taper=lambda x: 1.15 - 0.6 * x)
            if q % 3:                                          # where it drinks, the water rings
                foot = W.unit(P[-1])
                w.ring(foot * (FLOOR + 6), foot, 26, 9, 7, 9, ROOT)
        for q in range(3):
            w.sow(d * (1088 - 30 * q) + (u * math.cos(q * 2.1) + v * math.sin(q * 2.1)) * 112, -d, W.WATER)
    w.part = "water"                                           # rings that run out from under every hole until they meet
    for x in W.fibonacci(900):
        i = int(np.argmax(D @ x))
        a = math.acos(np.clip(D[i] @ x, -1, 1)) * FLOOR
        wave = int(a // 46) % 3
        o = W.unit(D[i] - x * (x @ D[i])) if a > 8 else W.tangent_pair(x)[0]
        w.plate(x * (FLOOR + 5 * math.cos(a / 46 * math.pi)), W.unit(x + o * 0.13 * math.sin(a / 46 * math.pi)), o, (47, 7, 47), W.BLUE if wave == 0 else LOWER)
        if a < 60 or 210 < a < 250:
            w.sow(x * (FLOOR + 6), x, (W.BED, W.LEDGE)[int(a) % 2])
    land.first(w, "arch")


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


_a = D[6]
_b = D[int(np.argsort(-(D @ _a))[1])]
_s = W.unit(np.cross(_a, _b))
SHOTS = {
    "whole": {"azimuth": 24, "elevation": 22, "radius": 1010, "distance": 1.0, "centreOrigin": True, "fov": 48},
    "dive": eye(_a * 1160 + _s * 60, _a * 500 - _s * 40, 92),
    "hall": eye(_a * 640 - _b * 170 + _s * 40, _b * 700 + _s * 60, 94),
    "up": eye(_a * 530 + _s * 120, _a * 1100 - _s * 60, 92),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Geckos", "cytoplasm": ("Downpour", "streams"), "sky": "Skylights"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.5},
    {"species": "Lotus", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.9},
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 0.9},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.4},
    {"species": "GhostBells", "element": "Space", "count": 7, "cap": 9, "sites": W.BASKET, "scale": 0.8},
    {"species": "RootCurtain", "element": "Time", "count": 7, "cap": 9, "sites": W.WATER, "scale": 1.6},
    {"species": "FallFern", "element": "Space", "count": 6, "cap": 8, "sites": W.WATER, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("CaveFish", "Time"), ("Olm", "Space"), ("Glasscud", "Charge"), ("Wisp", "Mass"), ("Flittermouse", "Time"))]
HIVES = []
