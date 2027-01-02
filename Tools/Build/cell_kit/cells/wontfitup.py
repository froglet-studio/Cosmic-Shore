"""Bubble tea: the core is a black pearl that has gone into the straw and got stuck, with a cup full of others waiting underneath.

The straw is as wide as it is so that they fit, just. One in a hundred is a little too big.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "wontfitup"
SEED = 1777
NAME = "Suck Harder"
DESCRIPTION = "It has stopped. There was tea and now there is no tea, there is only a noise, and everybody has turned round. The core is a pearl, a black one, soft on the outside and chewy in the middle, and it was on its way up the straw with the others when it met a part of the straw that was not quite wide enough. The ones underneath have come up to see what the matter is. Fly down the outside with the milk as it curls into the tea, go in at the cut end, and give it a push from below. Mind your eyes. It will go all at once."
ORIGIN = {
    "maker": "a shop with a queue out of the door",
    "today": "it is stuck",
    "needs": "a wide road with something in it that is a tiny bit wider",
}
STRAW, PEARL, MILK = W.TEAMS
AX = W.unit([0.30, 0.94, 0.12])
S = W.unit(np.cross(AX, [0.0, 0.0, 1.0]))
T = np.cross(S, AX)
if T[2] < 0:
    T = -T
UP = np.array([0.0, 1.0, 0.0])


def at(a, r, h=0.0):
    return (S * math.sin(a) + T * math.cos(a)) * r + AX * h


def ok(p, lo=452, hi=1128):
    return lo < np.linalg.norm(p) < hi


def straw(w):
    """The straw, bulging where the pearl is, striped the long way round, open on the near side, its foot cut to a point."""
    for i in range(27):
        h = -960 + 74 * i
        r = 500 + 60 * math.exp(-(h / 330) ** 2)
        m = 44
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            c = (a + math.pi) % math.tau - math.pi
            if abs(c) < 0.74 + 0.10 * math.sin(h / 70):
                continue
            if h < -560 + 330 * math.cos(a - 0.9):                           # the cut
                continue
            p = at(a, r, h)
            if ok(p):
                stripe = (j * 1.0 / m * 4 + h / 520) % 1.0
                w.part = "straw"
                w.plate(p, at(a, 1.0), AX, (math.tau * r / m * 0.93, 10, 67), STRAW if stripe < 0.55 else W.BLUE)


def ball(w, c, R, dom, seed):
    """A pearl: bands of plates, with a shine on the upper left as wet black things have."""
    ax = W.unit(np.random.default_rng(seed).normal(size=3))
    u, v = W.tangent_pair(ax)
    rows = 7 if R > 105 else 5
    for i in range(rows):
        t = math.pi * (i + 0.5) / rows
        r = R * math.sin(t)
        m = max(5, int(math.tau * r / (math.pi * R / rows)))
        for j in range(m):
            f = math.tau * (j + 0.5 * (i % 2)) / m
            d = ax * math.cos(t) + (u * math.cos(f) + v * math.sin(f)) * math.sin(t)
            p = c + d * (R - 9)
            if ok(p, 440, 1150):
                shine = float(d @ W.unit([-0.5, 0.7, 0.5])) > 0.84
                w.part = "pearl"
                w.plate(p, d, np.cross(ax, d), (math.pi * R / rows * 0.92, 14, math.tau * r / m * 0.92), W.BLUE if shine else dom)


def pearls(w):
    """The queue in the straw under it, and the crowd at the bottom of the cup."""
    put = []
    for k, (a, r, h, R) in enumerate(((2.6, 250, -560, 135), (4.2, 290, -700, 130), (3.3, 330, -880, 128))):
        put.append((at(a, r, h), R))
    rng = np.random.default_rng(SEED)
    for k in range(3000):
        if len(put) > 27:
            break
        R = rng.uniform(112, 142)
        a = rng.uniform(0, math.tau)
        r = 990 * math.sqrt(rng.random())
        h = rng.uniform(-930, -330)
        p = at(a, 0) + np.array([r * math.cos(a), h, r * math.sin(a)])
        if not 470 + R < np.linalg.norm(p) < 1120 - R or (p[1] > -420 and rng.random() < 0.7):
            continue
        q = p - AX * float(p @ AX)
        if 360 < np.linalg.norm(q) < 500 + R + 30 and float(p @ AX) > -900:
            continue
        if p[2] > 500 and p[1] > -520:                                       # leave the front clear
            continue
        if any(np.linalg.norm(p - x) < R + y + 4 for x, y in put):
            continue
        put.append((p, R))
    for k, (p, R) in enumerate(put):
        ball(w, p, R, PEARL, k)


def milk(w):
    """Milk going into tea: a curtain that comes down outside the straw and rolls up at its edges into curls."""
    rng = np.random.default_rng(SEED + 1)
    for k in range(12):
        a = 0.55 + math.tau * k / 12
        if abs((a + math.pi) % math.tau - math.pi) < 0.5:
            continue
        ln = 780 + 150 * math.sin(k * 2.3)
        for q in range(-1, 2):
            P = []
            for t in np.linspace(0, 1, 36):
                roll = max(0.0, t - 0.62) / 0.38
                r = 760 + 66 * math.sin(5 * t + k) - 40 * roll + 105 * roll * math.sin(7.5 * roll)
                h = 720 - ln * min(t, 0.62 + 0.38 * math.sin(roll * 1.5) / 1.5 * 1.6) - 105 * roll * (1 - math.cos(7.5 * roll)) * 0.5
                b = a + 0.085 * q + 0.10 * math.sin(4 * t + k)
                P.append(at(b, r, h))
            L = W.resample(np.array(P), 62)
            for i in range(len(L) - 1):
                p = (L[i] + L[i + 1]) / 2
                if not ok(p):
                    continue
                g = W.unit(L[i + 1] - L[i])
                o = at(a + 0.085 * q, 1.0)
                w.part = "milk"
                w.plate(p, W.unit(o - g * float(o @ g)), g, (58, 11, 58), W.BLUE if q == 0 and k % 2 else MILK)


def ice(w):
    """Three lumps of ice, as frames, at the top."""
    for k, (a, r, h, s) in enumerate(((2.2, 790, 520, 190), (4.0, 800, 460, 170), (5.35, 800, 600, 160))):
        c = at(a, r, h)
        e1 = W.unit(np.random.default_rng(k).normal(size=3))
        e2, e3 = W.tangent_pair(e1)
        for (x, y, z) in ((e1, e2, e3), (e2, e3, e1), (e3, e1, e2)):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    for t in (-1, 0, 1):
                        p = c + x * t * s * 0.33 + (y * sy + z * sz) * s / 2
                        if ok(p):
                            w.part = "ice"
                            w.plate(p, y, x, (26, 26, s * 0.30), W.BLUE)


def build(w):
    straw(w)
    pearls(w)
    ice(w)
    milk(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 940), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "pearl", "straw", "ice", "milk")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(T * 1150 + UP * 60, UP * -60, 116),
    "pearls": eye(T * 820 + S * 560 - UP * 300, UP * -420, 104),
    "milk": eye(T * 760 - S * 760 + AX * 300, -S * 300 + AX * 60, 104),
    "top": eye(AX * 1090 + T * 200, AX * 0, 108, T),
}
PARTS = {"nucleus": "Crockery", "membrane": "Pagodatower", "cytoplasm": ("Elevenses", "globes"), "sky": "Teapots"}
FLORA = [
    {"species": "Bamboo", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Magnolia", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Koi", "Space", 3), ("Polliwog", "Time", 4), ("Elephant", "Mass", 1), ("Dragonfly", "Charge", 4))]
HIVES = []
