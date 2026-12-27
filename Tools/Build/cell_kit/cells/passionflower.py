"""A passion flower with the core in its throat: a hundred and seventy banded filaments under five hanging anthers.

Ten petals lie flat behind. Over them stands the crown, three ranks of filaments striped in rings. A column rises from
the core through the middle and carries the anthers and three stigmas overhead. Corkscrew tendrils hold on behind.
"""
import math

import numpy as np

import detail as D
import ground as G
import world as W
from lineup import surface

KEY = "passionflower"
SEED = 510
NAME = "Passion Flower"
DESCRIPTION = "A passion flower has opened round the core. Fly the ring between its striped crown and the anthers hanging above, climb the column, and spin down a corkscrew tendril behind."
PARTS = {"nucleus": "Butterflybush", "membrane": "Blossom", "cytoplasm": ("Helix", "even"),
         "sky": "Spiral"}
ORIGIN = {
    "maker": "a living passion flower, open for one day, with the core where its nectar should be",
    "today": "a plant grows a drawn form (ECOSYSTEM 73) and stands on its own crystal",
    "needs": "a plant that opens round the core for a time and shuts again, and tendrils that take hold of what they touch",
}
FACE = W.unit(np.array([-0.40, 0.66, 0.63]))
_U, _V = W.tangent_pair(FACE)


def around(a):
    return _U * math.cos(a) + _V * math.sin(a)


def petals(w):
    w.part = "petal"
    for k in range(10):
        a = k * math.tau / 10
        e, side = around(a), around(a + math.pi / 2)
        inner = k % 2

        def at(u, v, e=e, side=side, inner=inner, k=k):
            x = (u - 0.5) * 2
            half = 148 * math.sin(math.pi * (0.20 + 0.73 * v)) ** 0.7
            back = -120 - 60 * inner - 95 * math.sin(2.2 * v) + 130 * v ** 2.5 * (1 if inner else 0.4)
            return e * (430 + 640 * v) + side * x * half + FACE * (back + 34 * x * x + 6 * math.cos(9 * x) + 20 * math.sin(k * 2 + 3 * v))
        surface(w, at, 9, 16, lambda i, j, k=k: W.BLUE if i == 4 or (i in (0, 8) and j % 2) else W.TEAMS[(k + (j < 5)) % 3 if k < 9 else (1 + (j < 5)) % 3], 4, 0.87)
        w.sow(at(0.5, 0.55) - FACE * 14, -FACE, W.WATER)
        if inner:
            w.sow(at(0.5, 0.75) + FACE * 14, FACE, W.LEDGE)
        tip = at(0.5, 0.97)
        w.plate(tip - FACE * 14, side, e - FACE * 0.8, (6, 6, 46), W.BLUE)


def crown(w):
    """The stripes are rings: every filament changes colour at the same distance from the middle."""
    w.part = "crown"
    for rank, (n, r0, r1, lift, rise, wide) in enumerate(((84, 445, 985, -40, 90, 12), (60, 452, 760, 30, 250, 10), (45, 440, 600, 120, 330, 9))):
        for k in range(n):
            a = (k + 0.5 * (rank % 2)) * math.tau / n
            wig = math.sin(k * 2.4) * 0.5 + 0.5
            pts = []
            for q in np.linspace(0, 1, 30):
                b = a + 0.030 * math.sin(9 * q + k) * q ** 2 + 0.05 * q ** 3 * math.sin(k * 1.3)
                pts.append(around(b) * (r0 + (r1 - r0) * q * (0.94 + 0.10 * wig)) + FACE * (lift + rise * q ** 1.4 + 16 * math.sin(7 * q + 2 * k) * q ** 3))
            w.rod(pts, wide, wide * 0.7, 27, lambda i, m, rank=rank: W.BLUE if i % 5 == 4 else W.TEAMS[(i // 5 * 2 + (i % 5 > 1) + rank) % 3], normal=FACE, taper=lambda t: 1.25 - 0.75 * t ** 2)
            if rank < 2 and k % 2 == 0:                          # a club at the tip
                w.add(pts[-1], W.frame(W.unit(pts[-1] - pts[-2]), FACE), (15, 13, 18), W.TEAMS[(k // 2) % 3])
    w.part = "fringe"
    for k in range(110):                                         # a fold of short hairs that keeps small thieves out
        a = k * math.tau / 110
        d = W.unit(FACE * 0.80 + around(a) * 0.62)
        w.plate(d * 440 + FACE * 10, around(a + 1.57), d + FACE * 0.7, (8, 4, 40), W.TEAMS[(k // 2) % 3] if k % 2 else W.BLUE)


def column(w):
    w.part = "column"
    S = [FACE * r for r in np.linspace(428, 850, 30)]
    G.loft(w, S, np.interp(np.linspace(0, 1, 30), (0, .15, .7, 1), (74, 40, 34, 58)), lambda i, k, m, n: W.BLUE if k % 3 == 0 else W.TEAMS[(i // 3 + k // 3) % 3], step=19, count=9, thick=5)
    w.part = "ovary"
    for j in range(1, 9):
        th = math.pi * j / 9
        n = max(5, int(22 * math.sin(th)))
        for k in range(n):
            a = (k + 0.5 * (j % 2)) * math.tau / n
            o = FACE * math.cos(th) * 1.35 + around(a) * math.sin(th)
            w.plate(FACE * 930 + o * 72, o, around(a + 1.57), (24, 5, math.tau * 72 * math.sin(th) / n * 0.86), W.BLUE if j == 4 else W.TEAMS[j // 2 % 3])
    w.part = "anther"
    for k in range(5):                                           # five anthers swing on their arms, faces down
        a = (k + 0.25) * math.tau / 5
        e, side = around(a), around(a + math.pi / 2)
        arm = G.smooth(np.array([FACE * 838 + e * 40, FACE * 850 + e * 150, FACE * 800 + e * 285]), 24)
        w.rod(arm, 20, 13, 24, W.TEAMS[k % 3], normal=side, taper=lambda t: 1.2 - 0.5 * t)
        c = arm[-1] - FACE * 8
        for i in range(11):
            x = (i - 5) * 25
            p = c + side * x - FACE * (x / 125) ** 2 * 34
            half = 34 * math.cos(x / 125 * 1.15) + 8
            w.plate(p + FACE * 7, FACE, side, (2 * half, 6, 21), W.TEAMS[(k + 1) % 3] if i % 5 else W.BLUE)
            for m in (-1, 0, 1):                                 # laden with pollen
                w.add(p - FACE * 7 + e * m * half * 0.55, W.frame(FACE, e), (12, 13, 13), W.TEAMS[(k + 2) % 3] if (i + m) % 2 else W.BLUE)
        w.sow(c + FACE * 18, FACE, W.LEDGE)
    w.part = "stigma"
    for k in range(3):
        a = (k + 0.1) * math.tau / 3
        e = around(a)
        arm = G.smooth(np.array([FACE * 1010 + e * 20, FACE * 1050 + e * 130, FACE * 1010 + e * 270, FACE * 925 + e * 370]), 26)
        w.rod(arm, 18, 15, 25, W.TEAMS[k], normal=around(a + 1.57), taper=lambda t: 0.8 + 0.5 * t)
        for o in W.fibonacci(14):
            w.plate(arm[-1] + o * 24, o, W.tangent_pair(o)[0], (17, 6, 17), W.BLUE if o @ FACE > 0.4 else W.TEAMS[(k + 1) % 3])


def tendrils(w):
    """Four corkscrews behind, each wound one way and then the other, as the real ones are."""
    w.part = "tendril"
    for k in range(4):
        a = (k + 0.5) * math.tau / 4
        e, side = around(a), around(a + math.pi / 2)
        axis = G.smooth(np.array([-FACE * 470 + e * 60, -FACE * 640 + e * 230, -FACE * 730 + e * 520, -FACE * 560 + e * 830]), 400)
        go = W.unit(np.gradient(axis, axis=0))
        turn, pts = 0.0, []
        for i in range(400):
            t = i / 399
            r = 62 * math.sin(math.pi * min(1, 0.05 + t)) ** 0.5
            turn += (0.17 if t < 0.5 else -0.17) * min(1, abs(t - 0.5) * 14 + 0.05)
            x = W.unit(np.cross(go[i], side + FACE * 0.02))
            pts.append(axis[i] + (x * math.cos(turn) + np.cross(go[i], x) * math.sin(turn)) * r)
        w.rod(pts, 15, 10, 26, lambda i, n, k=k: W.BLUE if i % 9 == 8 else W.TEAMS[(i // 9 + k) % 3], normal=lambda p, axis=axis: p - axis[np.argmin(np.linalg.norm(axis - p, axis=1))], taper=lambda t: 1.3 - 0.7 * t)
        for q in (120, 280):
            w.sow(axis[q] - FACE * 80, -FACE, W.WATER)
    w.part = "stalk"
    G.loft(w, [-FACE * r + _U * 90 * math.sin((r - 430) / 230) for r in np.linspace(432, 1120, 40)], np.interp(np.linspace(0, 1, 40), (0, .1, 1), (120, 62, 44)), lambda i, k, m, n: W.BLUE if i % 8 == 7 else W.TEAMS[(k * 3 // n + i // 8) % 3], step=27, pane=27, thick=5)
    w.part = "bract"
    for k in range(3):                                           # three leafy bracts cup the back of the core
        a0 = (k + 0.5) * math.tau / 3

        def at(u, v, a0=a0):
            x = (u - 0.5) * 2
            th = 0.36 + 1.02 * v
            wide = 0.92 * math.sin(math.pi * (0.14 + 0.80 * v)) ** 0.7 * (1 + 0.07 * math.sin(24 * v))
            d = -FACE * math.cos(th) + around(a0 + x * wide / max(0.45, math.sin(th)) * 0.72) * math.sin(th)
            return d * (438 + 34 * v * v + 8 * abs(x) + 5 * math.cos(16 * v + 5 * abs(x)))
        surface(w, at, 14, 14, lambda i, j, k=k: W.BLUE if i in (6, 7) and j % 2 or (j + abs(i - 6.5) + 0.5) % 5 == 0 else W.TEAMS[(k + (j + int(abs(i - 6.5))) // 5) % 3], 4, 0.86)
        w.sow(at(0.3, 0.6) * 1.02, W.unit(at(0.3, 0.6)), W.BED)
        w.sow(at(0.7, 0.5) * 1.02, W.unit(at(0.7, 0.5)), W.BED)


def build(w):
    column(w)
    petals(w)
    crown(w)
    tendrils(w)
    a, b, c = W.TEAMS
    # flat sky-coloured petals, a gold crown ringed in white, and everything that holds the flower up in purple
    D.paint(w, petal=a, stalk=a, crown=c, fringe=c, bract=b, tendril=b, anther=b, column=b, ovary=b, stigma=b)
    for k in range(18):
        a, th = k * W.GOLDEN, 0.42 + 0.012 * k
        d = FACE * math.cos(th) + around(a) * math.sin(th)
        w.sow(d * 424, d, (W.CLIMB, W.BASKET)[k % 2])
    for k in range(16):
        d = W.unit(around(k * math.tau / 16) - FACE * (0.12 + 0.1 * (k % 2)))
        w.sow(d * 424, d, (W.BED, W.CLIMB)[k % 2])


SHOTS = {
    "whole": {"pos": (FACE * 1900 + _U * 1150 + _V * 200).tolist(), "target": (FACE * 100).tolist(), "fov": 54},
    "ring": {"pos": (around(0.9) * 640 + FACE * 560).tolist(), "target": (around(1.9) * 560 + FACE * 520).tolist(), "fov": 88},
    "over": {"pos": (FACE * 1500 + _V * 260).tolist(), "target": (FACE * 400).tolist(), "fov": 62},
    "behind": {"pos": (-FACE * 1500 + _U * 700 + _V * 500).tolist(), "target": (-FACE * 300).tolist(), "fov": 62},
}
FLORA = [
    {"species": "Trumpet", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Fiddlehead", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.9},
    {"species": "RockJasmine", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.8},
    {"species": "MossCampion", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "Haircap", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Tendril", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.7},
    {"species": "BeardLichen", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Time"), ("Dragonfly", "Time"), ("Beetle", "Time"), ("Silkmoth", "Mass"), ("Wisp", "Space"), ("Spore", "Charge"))]
HIVES = []
