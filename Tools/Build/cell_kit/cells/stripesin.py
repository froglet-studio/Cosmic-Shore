"""Striped toothpaste, coming out: a rope in three stripes that has coiled down round the core, and the cut-open nozzle where the stripes are made.

The stripes are not stripes in the tube. The colours sit in a collar round the end of the nozzle and are wiped on through little slots as the white goes by.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "stripesin"
SEED = 1823
NAME = "How Do They Get the Stripes In"
DESCRIPTION = "You have wondered since you were four, and now you are in it, so you may as well look. The stripes are not in the tube at all. There is a collar round the end of the nozzle with the colours sitting in it, and small slots, and each stripe is wiped on as the white goes past. That is all it is. It has come out in one long rope and wound itself down round the core, three times, much more than anybody needs. Follow one stripe the whole way and it never touches another. You cannot put it back in. People have tried."
ORIGIN = {
    "maker": "somebody who leaned on the sink with one hand on the tube",
    "today": "it is all over the tap",
    "needs": "a road that you can follow by its colour, once round for every stripe",
}
MINT, BERRY, AMBER = W.TEAMS
AX = W.unit([0.16, 0.97, 0.18])
S = W.unit(np.cross(AX, [0.0, 0.0, 1.0]))
T = np.cross(S, AX)
if T[2] < 0:
    T = -T
UP = np.array([0.0, 1.0, 0.0])


def at(a, r, h=0.0):
    return (S * math.sin(a) + T * math.cos(a)) * r + AX * h


def ok(p, lo=446, hi=1128):
    return lo < np.linalg.norm(p) < hi


def middle(t):
    """Where the rope runs, from the nozzle down: a small hook at the top, then wider and wider turns."""
    h = 840 - 1500 * t
    if t < 0.10:
        r = 0.0 + 250 * (t / 0.10) ** 2
    else:
        q = (t - 0.10) / 0.90
        r = 250 + 560 * math.sin(math.pi / 2 * min(1.0, q * 2.1)) - 190 * max(0.0, q - 0.55) / 0.45
    return at(0.6 + math.tau * 3.05 * t ** 0.86, r, h)


def rope(w):
    """The paste: twelve strips round it, three colours with white between them, turning slowly as they go."""
    t = np.linspace(0.0, 1.0, 1200)
    P = np.array([middle(x) for x in t])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = int(s[-1] / 66)
    side = None
    colour = (MINT, MINT, W.BLUE, W.BLUE, BERRY, BERRY, W.BLUE, W.BLUE, AMBER, AMBER, W.BLUE, W.BLUE)
    for i in range(n):
        q = (i + 0.5) / n
        k = min(1198, int(np.searchsorted(s, q * s[-1])))
        g = W.unit(P[k + 1] - P[k - 1])
        side = W.unit(side - g * float(side @ g)) if side is not None else W.unit(np.cross(g, UP) if abs(g @ UP) < 0.95 else np.cross(g, S))
        up = np.cross(g, side)
        r = 112 * (1.0 if q < 0.955 else math.sqrt(max(0.05, (1 - q) / 0.045)))
        for e in range(12):
            a = math.tau * e / 12 + q * 9.0
            d = side * math.cos(a) + up * math.sin(a)
            p = P[k] + d * r
            if ok(p):
                w.part = "paste"
                w.plate(p, d, g, (math.tau * r / 12 * 0.93, 9, 63), colour[e])


def nozzle(w):
    """The end of the tube, cut away in front: a thread outside, three pots of colour in a collar, and a slot under each."""
    def cut(a):
        return abs((a + math.pi) % math.tau - math.pi) < 0.75
    for i in range(6):
        h = 800 + 58 * i
        for j in range(20):
            a = math.tau * j / 20
            p = at(a, 262, h)
            if ok(p) and not cut(a):
                w.part = "nozzle"
                w.plate(p, at(a, 1.0), AX, (74, 12, 54), W.BLUE)
            if i % 2 == 0 and ok(at(a, 292, h)) and not cut(a):
                w.part = "thread"
                w.plate(at(a, 296, h + 12 * j / 20), AX, at(a, 1.0), (84, 16, 40), W.BLUE)
    for q, c in enumerate((MINT, BERRY, AMBER)):
        for j in range(5):
            for i in range(4):
                a = math.tau * q / 3 + 0.35 + 0.28 * j
                p = at(a, 196, 846 + 58 * i)
                if ok(p):
                    w.part = "pot"
                    w.plate(p, at(a, 1.0), AX, (50, 40, 54), c)
    for i in range(3):                                                       # the shoulders of the tube
        r = 330 + 66 * i
        m = int(math.tau * r / 80)
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            p = at(a, r, 1040 - 30 * i)
            if ok(p) and not cut(a):
                w.part = "tube"
                w.plate(p, W.unit(AX + at(a, 0.45)), at(a, 1.0), (62, 10, math.tau * r / m * 0.92), W.BLUE if j % 3 else MINT)


def sink(w):
    """The basin: rings of shallow tiles with the plughole in the middle, spots of paste, and drops from the tap."""
    rng = np.random.default_rng(SEED)
    for i in range(9):
        r = 130 + 82 * i
        m = int(math.tau * r / 84)
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            p = at(a, r, -1010 + 0.00072 * r * r)
            if ok(p, 600):
                n = W.unit(AX - at(a, 0.00144 * r))
                w.part = "sink"
                w.plate(p, n, W.unit(at(a, 1.0) + AX * 0.00144 * r), (math.tau * r / m * 0.92, 10, 76), W.BLUE if (i + j) % 6 else MINT)
    for k in range(26):
        a, r = rng.uniform(0, math.tau), rng.uniform(160, 720)
        c = at(a, r, -1010 + 0.00072 * r * r + 34)
        col = (MINT, BERRY, AMBER)[k % 3]
        R = rng.uniform(18, 46)
        for q in range(6):
            f = math.tau * q / 6
            d = S * math.cos(f) + T * math.sin(f)
            if ok(c + d * R):
                w.part = "spot"
                w.plate(c + d * R, W.unit(AX + d * 0.7), d, (R * 0.95, 12, R * 1.1), col)
    for k in range(34):
        c = at(4.1 + rng.normal() * 0.13, 900 + rng.normal() * 40, 560 - 34 * k)
        if ok(c, 500, 1100):
            u, v = S, T
            for q in range(4):
                f = math.tau * q / 4
                d = u * math.cos(f) + v * math.sin(f)
                w.part = "drop"
                w.plate(c + d * 12, W.unit(d + AX * 0.3), AX, (17, 6, 32), W.BLUE if k % 4 else MINT)


def build(w):
    rope(w)
    nozzle(w)
    sink(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "paste", "pot", "nozzle", "spot", "thread", "sink", "tube", "drop")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(T * 1140 + UP * 160, UP * 0, 116),
    "nozzle": eye(at(0.35, 960, 560), AX * 760, 100),
    "along": eye(at(2.2, 1080, 40), at(3.4, 620, -140), 104),
    "down": eye(at(0.5, 560, 960), at(0.5, 80, -500), 104),
}
PARTS = {"nucleus": "Pancakeday", "membrane": "Foam", "cytoplasm": ("Lastofafly", "layers"), "sky": "Doyoumind"}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hippo", "Mass", 1), ("Silverfish", "Time", 4), ("Swallow", "Space", 3), ("Zebra", "Charge", 2))]
HIVES = []
