"""One sunflower with the core for its seed head: spirals of seeds on its face, and petals five hundred units long.

The seeds stand at the golden angle, so they fall into twenty-one curving arms. The middle is still shut, a ring is
ripe, and the outermost are open florets. Behind are three ranks of pointed bracts and a hollow, hairy stem.
"""
import math

import numpy as np

import detail as D
import ground as G
import world as W
from lineup import surface

KEY = "sunflower"
SEED = 34
NAME = "Sunflower"
DESCRIPTION = "The core is the seed head of one enormous sunflower. Skim the spiral arms of seeds, slip out between two petals, and fly up the hollow stem behind."
PARTS = {"nucleus": "SeedHead", "membrane": "Honeycomb", "cytoplasm": ("Hedgerow", "streams"),
         "sky": "Marbling"}
ORIGIN = {
    "maker": "a living sunflower that opened with the core at its heart and is setting seed on it",
    "today": "a plant grows a drawn form from its own crystal (ECOSYSTEM 73); none can take the core for its middle",
    "needs": "a plant that roots on the core and wraps it: the core is the heart of the bloom, and the seeds ripen from the edge in",
}
FACE = W.unit(np.array([0.52, 0.38, 0.77]))
_U, _V = W.tangent_pair(FACE)
SEEDS, SPREAD, PETALS = 252, 1.36, 21


def around(a):
    return _U * math.cos(a) + _V * math.sin(a)


def ball(th, a, r):
    return (FACE * math.cos(th) + around(a) * math.sin(th)) * r


def seeds(w):
    for i in range(SEEDS):
        q = (i + 0.5) / SEEDS
        th = math.acos(1 - q * (1 - math.cos(SPREAD)))
        a = i * W.GOLDEN
        n = ball(th, a, 1)
        out = W.unit(around(a) - n * float(around(a) @ n))
        side = np.cross(n, out)
        dom = W.TEAMS[i % 21 % 3]
        if q < 0.24:                                             # still shut: three scales leaning together
            w.part = "bud"
            for k in range(3):
                o = out * math.cos(k * 2.094) + side * math.sin(k * 2.094)
                w.plate(n * (436 + 10 * q) + o * 8, o + n * 0.5, n - o * 0.42, (17, 4, 30), dom if k else W.BLUE)
        elif q < 0.74:                                           # ripe: a striped seed standing in a cup
            w.part = "seed"
            tall = 44 + 30 * math.sin(math.pi * (q - 0.24) / 0.5)
            lean = W.unit(n + out * 0.25)
            for k in range(4):
                b = k * math.pi / 2 + 0.785
                o = side * math.cos(b) + np.cross(lean, side) * math.sin(b)
                w.plate(n * 426 + lean * tall * 0.5 + o * 10, o, lean - o * 0.12, (15, 4, tall), W.BLUE if k == 1 else dom)
            for k in range(3):
                o = out * math.cos(k * 2.094 + 1) + side * math.sin(k * 2.094 + 1)
                w.plate(n * 432 + o * 25, o, n + o * 0.5, (15, 3, 22), dom)
            if i % 9 == 0:
                w.sow(n * 424 + side * 34, n, W.BED)
        else:                                                    # open: a tube with five curled lips
            w.part = "floret"
            tall = 66 + 26 * (q - 0.74) / 0.26
            lean = W.unit(n + out * 0.35)
            x, y = side, np.cross(lean, side)
            w.plate(n * 432 + lean * tall * 0.45, x, lean, (13, 13, tall * 0.8), dom)
            for k in range(5):
                o = x * math.cos(k * 1.2566) + y * math.sin(k * 1.2566)
                w.plate(n * 432 + lean * (tall * 0.95) + o * 17, lean - o * 0.5, o + lean * 0.6, (13, 3, 27), dom)
            w.plate(n * 432 + lean * (tall + 16), x, lean, (5, 5, 38), W.BLUE)
            if i % 7 == 0:
                w.sow(n * 424 + out * 30, n, W.CLIMB)


def petals(w):
    w.part = "petal"
    for rank in range(2):
        for k in range(PETALS):
            a0 = (k + 0.5 * rank) * math.tau / PETALS
            long = (640 - 90 * rank) * (1 + 0.07 * math.sin(k * 2.7))
            e, side = around(a0), around(a0 + math.pi / 2)
            sway, curl = 0.35 * math.sin(k * 1.9 + rank), 1 + 0.5 * math.sin(k * 3.1)

            def at(u, v, e=e, side=side, long=long, rank=rank, sway=sway, curl=curl):
                x = (u - 0.5) * 2
                half = 84 * math.sin(math.pi * (0.13 + 0.85 * v)) ** 0.75
                p = e * (462 + long * v * (1 - 0.06 * curl * v)) + FACE * (60 - 95 * rank + 190 * math.sin(1.9 * v) * (1 - 0.5 * rank) - 150 * curl * v ** 3)
                return p + side * (x * half + 60 * sway * v * v) + FACE * (abs(x) * 26 * (1 - v) + 7 * math.cos(x * 7))
            dom = W.TEAMS[(k + rank) % 3]
            surface(w, at, 5, 14 - rank, lambda i, j, dom=dom, k=k: W.BLUE if i == 2 and j > 0 else W.TEAMS[(k + rank + 1) % 3] if j < 2 else dom, 4, 0.86)
            if rank == 0 and k % 3 == 0:
                w.sow(at(0.5, 0.35) + FACE * 10, FACE, W.LEDGE)
            if rank and k % 3 == 0:
                w.sow(at(0.5, 0.5) - FACE * 12, -FACE, W.WATER)


def bracts(w):
    w.part = "bract"
    for rank in range(4):
        n = (24, 21, 18, 12)[rank]
        th0 = 1.62 + 0.30 * rank
        for k in range(n):
            a = (k + 0.5 * (rank % 2)) * math.tau / n
            base = ball(th0 + 0.42, a, 428)
            tip = ball(th0 - 0.05, a, 560 + 30 * math.sin(k * 2.1))
            side = around(a + math.pi / 2)
            for j in range(6):
                v = (j + 0.5) / 6
                p = base + (tip - base) * v + W.unit(base) * 34 * math.sin(math.pi * v)
                half = 40 * math.sin(math.pi * (0.25 + 0.72 * v)) * (1 - 0.12 * rank)
                go = tip - base
                for m in (-1, 1):
                    w.plate(p + side * m * (half * 0.5 + 1), W.unit(base) + side * m * 0.3, go, (half * 0.92, 4, np.linalg.norm(go) / 6 * 0.86), W.TEAMS[(k + rank) % 3] if j < 5 else W.BLUE)
            if k % 6 == 0:
                w.sow(tip * 1.03, W.unit(tip), W.LEDGE)


def stem(w):
    w.part = "stem"
    line = [-FACE * r + _U * 330 * ((r - 470) / 640) ** 2 for r in np.linspace(475, 1060, 40)]
    S = np.array(line)
    G.loft(w, S, np.interp(np.linspace(0, 1, 40), (0, .12, 1), (165, 112, 92)), lambda i, k, m, n: W.BLUE if k % 6 == 0 else W.TEAMS[(k // 6) % 3], step=32, thick=5, count=18,
           skip=lambda i, k, m, n: (i // 4 + k // 6) % 3 == 0 and i % 4 in (1, 2) and k % 6 in (2, 3, 4))
    w.part = "hair"
    P = W.resample(S, 27)
    for i in range(3, len(P) - 1):
        z = W.unit(P[i + 1] - P[i])
        x, y = W.tangent_pair(z)
        for k in range(7):
            a = k * math.tau / 7 + i * 0.6
            o = x * math.cos(a) + y * math.sin(a)
            w.plate(P[i] + o * 132, z, o + z * 0.3, (4, 4, 36), W.TEAMS[(i + k) % 3])
    w.part = "leaf"
    for m, q in ((-1, 0.36), (1, 0.62)):
        root = S[int(q * 39)]
        go = W.unit(_V * m + _U * (-0.55 if m > 0 else 0.1) + FACE * 0.15)
        up = W.unit(-FACE - go * float(-FACE @ go))
        side = np.cross(go, up)

        def at(u, v, root=root, go=go, up=up, side=side):
            x = (u - 0.5) * 2
            half = 210 * math.sin(math.pi * min(1, 0.10 + 0.88 * v ** 0.8)) ** 0.8 * (1 + 0.05 * math.sin(26 * v))
            return root + go * (110 + 560 * v) + side * x * half + up * (90 * math.sin(2.4 * v) - 70 * x * x * math.sin(math.pi * v) + 5 * math.cos(v * 40))
        keep = lambda i, j, at=at: np.linalg.norm(at((i + 0.5) / 10, (j + 0.5) / 15)) > 1150
        surface(w, at, 10, 15, lambda i, j, m=m: W.BLUE if i in (4, 5) or (j + abs(i - 4.5) + 0.5) % 5 == 0 else W.TEAMS[(j // 3 + (m > 0) + (i > 4)) % 3], 4, 0.86, skip=keep)
        w.sow(at(0.5, 0.45) + up * 12, up, W.LEDGE)
        w.sow(at(0.3, 0.6) - up * 12, -up, W.WATER)


def pollen(w):
    """Grains of pollen adrift, each a small spiked ball, thickest over the face."""
    w.part = "pollen"
    rng = np.random.default_rng(SEED)
    k = 0
    for d in W.fibonacci(170):
        lift = float(d @ FACE)
        if lift < -0.75 or (abs(lift) < 0.34 and k % 2) or rng.random() > 0.70 + 0.3 * lift:
            k += 1
            continue
        c = d * rng.uniform(620, 1090)
        r = rng.uniform(11, 21)
        for q, o in enumerate(W.fibonacci(12)):
            if q % 2:
                w.plate(c + o * r * 0.8, W.tangent_pair(o)[0], o, (4, 4, r * 1.5), W.BLUE)
            else:
                w.plate(c + o * r * 0.62, o, W.tangent_pair(o)[0], (r * 0.95, 4, r * 0.95), W.TEAMS[k % 3])
        k += 1


def build(w):
    petals(w)
    bracts(w)
    stem(w)
    seeds(w)
    pollen(w)
    a, b, c = W.TEAMS
    ring = lambda at, _i: b if np.linalg.norm(at - FACE * float(at @ FACE)) < 680 else c      # a dark ring at the foot of gold petals
    D.paint(w, petal=ring, seed=b, floret=b, pollen=c, bract=a, stem=a, leaf=a, bud=a, hair=a)


SHOTS = {
    "whole": {"pos": (FACE * 2050 + _U * 900 + _V * 300).tolist(), "target": [0.0, 0.0, 0.0], "fov": 52},
    "seeds": {"pos": ball(0.95, 0.6, 690).tolist(), "target": ball(0.15, 0.9, 440).tolist(), "fov": 80},
    "petals": {"pos": (around(1.0) * 700 + FACE * 330).tolist(), "target": (around(1.75) * 760 + FACE * 90).tolist(), "fov": 84},
    "behind": {"pos": (-FACE * 1150 - _U * 820 + _V * 500).tolist(), "target": (-FACE * 380).tolist(), "fov": 62},
}
FLORA = [
    {"species": "Thistledown", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Trumpet", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.8},
    {"species": "MossCampion", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "RockJasmine", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Haircap", "element": "Space", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Rosette", "element": "Mass", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
    {"species": "BeardLichen", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Beetle", "Time"), ("Beetle", "Mass"), ("Silkmoth", "Space"), ("Swift", "Time"), ("Wisp", "Charge"))]
HIVES = []
