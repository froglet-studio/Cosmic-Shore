"""A pincushion like a tomato, with the core inside it: eight fat puffs drawn in with cord, a cap of felt leaves, a great many pins with round heads, and one needle still trailing its thread.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "whodroppedone"
SEED = 2281
NAME = "There Were a Hundred of Them"
DESCRIPTION = "Do not sit down. The core has been a tomato for a hundred and forty years, nobody can tell you why, it was lucky to have a tomato on the shelf and in the winter there were none, so somebody made one out of a curtain. It is full of sawdust. It has been stabbed more than anybody who ever lived, and it likes it, it has a job. Fly between the pins, low, near the cloth, where it is like a wood with the leaves all gone round and shiny. One of them is a needle and it still has its bit of thread. Every one of these was in the hem of somebody who had to stand on a chair and not breathe. She is counting them back in now. Ninety-seven. Ninety-eight. There were a hundred of them. Do not walk about in your socks."
ORIGIN = {
    "maker": "somebody with a curtain left over and a shelf that looked unlucky",
    "today": "the last fitting, and the bride has had a sandwich",
    "needs": "something soft that never minds, and a great many small sharp things that want putting down",
}
CLOTH, PIN, LEAF = (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])
T = W.unit([0.16, 0.90, 0.40])                                               # the top of it, tipped to the pilot
U, V = W.tangent_pair(T)


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def skin(a, f):
    """A place on the cushion: a down from the top, f round. Eight puffs, and a dimple at each end."""
    r = 655 * (1 - 0.20 * math.exp(-(a / 0.42) ** 2) - 0.18 * math.exp(-((math.pi - a) / 0.5) ** 2))
    r *= 1 - 0.13 * (1 - abs(math.sin(4 * f))) ** 2.2 * math.sin(a) ** 0.6
    return (T * math.cos(a) * 0.86 + (U * math.cos(f) + V * math.sin(f)) * math.sin(a) * 1.05) * r


def normal(a, f):
    e = 0.02
    n = np.cross(skin(a + e, f) - skin(a - e, f), skin(a, f + e) - skin(a, f - e))
    n = W.unit(n)
    return n if float(n @ skin(a, f)) > 0 else -n


def cushion(w):
    rows = 22
    for i in range(1, rows):
        a = math.pi * (i + 0.5) / (rows + 0.6)
        n = max(8, int(round(math.tau * math.sin(a) * 690 / 88 / 8)) * 8)
        for j in range(n):
            f = math.tau * (j + 0.5) / n
            split = 5.35 < f < 5.75 and 1.05 < a < 2.0                       # one seam has burst, to go in by
            p, q = skin(a, f), skin(a + 0.05, f)
            if ok(p) and not split:
                w.part = "cloth"
                w.plate(p, normal(a, f), q - p, (np.linalg.norm(skin(a, f + math.tau / n) - p) * 0.90, 7, 84 * 0.95), W.BLUE if (i + j) % 7 == 0 else CLOTH)
    for k in range(8):                                                       # the cord that draws it in
        f = math.tau * k / 8
        pts = [skin(a, f) + normal(a, f) * 26 for a in np.linspace(0.22, 2.9, 32)]
        w.part = "cord"
        w.rod([p for p in pts if ok(p, 455, 1130)], 24, 24, 50, LEAF)


def cap(w):
    """Five felt leaves and a stalk on the top."""
    for k in range(6):
        f0 = math.tau * k / 6 + 0.2
        for i in range(6):
            t = (i + 0.5) / 6
            wide = 150 * math.sin(math.pi * (0.16 + 0.80 * t)) * (1 - 0.3 * t)
            a = 0.16 + 0.80 * t
            for s in (-1, 0, 1):
                f = f0 + s * wide * 0.34 / (655 * max(0.2, math.sin(a)))
                p = skin(a, f) + normal(a, f) * (58 + 34 * math.sin(math.pi * t) + 60 * max(0, t - 0.7))
                if ok(p) and (s == 0 or 0 < i < 5):
                    w.part = "leaf"
                    w.plate(p, normal(a, f), skin(a + 0.05, f) - skin(a, f), (wide * 0.60, 14, 84), W.BLUE if s == 0 and i % 2 else LEAF)
    for i in range(5):
        for j in range(5):
            f = math.tau * j / 5
            p = T * (520 + 50 * i) + (U * math.cos(f) + V * math.sin(f)) * (44 - 3 * i) + U * 7 * i * i
            if ok(p):
                w.part = "leaf"
                w.plate(p, U * math.cos(f) + V * math.sin(f), T, (44, 16, 46), LEAF)


def pins(w):
    """The pins, each at its own slant: a long thin shaft and a round head. They stand thickest where a right hand comes."""
    rng = np.random.default_rng(SEED)
    pts = []
    tries = 0
    while len(pts) < 62 and tries < 4000:
        tries += 1
        a, f = math.acos(rng.uniform(-0.62, 0.66)), rng.uniform(0, math.tau)
        if 5.2 < f < 5.9 or (abs(math.sin(4 * f)) < 0.3):
            continue
        p = skin(a, f)
        if any(np.linalg.norm(p - q) < 175 for q in pts):
            continue
        pts.append(p)
        k = len(pts)
        g = W.unit(normal(a, f) + rng.normal(size=3) * 0.20)
        long = rng.uniform(230, 390)
        m = int(long / 58)
        for i in range(m):
            c = p + g * (28 + 58 * (i + 0.5))
            if ok(c):
                w.part = "pin"
                w.plate(c, W.tangent_pair(g)[0], g, (13, 13, 55), W.BLUE)
        c = p + g * (long + 40)
        col = PIN if k % 4 else LEAF
        for d in W.fibonacci(14):
            q = c + d * 32
            if ok(q):
                w.part = "head"
                w.plate(q, d, W.tangent_pair(d)[0], (28, 15, 28), col)


def needle(w):
    """The one that is a needle, with a long eye, and the thread wandering off from it."""
    a, f = 1.12, 0.62
    p = skin(a, f)
    g = W.unit(normal(a, f) + T * 0.45)
    s = W.tangent_pair(g)[0]
    for i in range(5):
        c = p + g * (30 + 56 * i)
        if ok(c):
            w.part = "needle"
            w.plate(c, s, g, (22, 16, 53), PIN)
    for e in (-1, 1):
        for i in range(3):
            c = p + g * (315 + 50 * i) + np.cross(g, s) * e * (17 if i == 1 else 11)
            if ok(c):
                w.part = "needle"
                w.plate(c, s, g, (12, 14, 47), PIN)
    e = p + g * 365
    pts = []
    for t in np.linspace(0, 1, 90):
        h = 2.7 * t
        d = W.unit(W.unit(e) * math.cos(h) + W.unit(np.cross(e, UP + [0.3, 0, 0.2])) * math.sin(h) + UP * 0.35 * math.sin(3 * h))
        pts.append(d * (np.linalg.norm(e) + 50 * math.sin(9 * t) - 30 * t))
    w.part = "thread"
    w.rod([q for q in pts if ok(q, 470, 1130)], 17, 17, 44, PIN)


def build(w):
    needle(w)
    pins(w)
    cap(w)
    cushion(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "needle", "head", "pin", "leaf", "cord", "thread", "cloth")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


_f = 5.55
_d = U * math.cos(_f) + V * math.sin(_f)
SHOTS = {
    "whole": eye(_d * 1080 + T * 260, [0, 0, 0], 114),
    "wood": eye(skin(1.0, 1.4) * 1.36 + T * 60, skin(1.5, 2.2) * 1.02, 104, normal(1.0, 1.4)),
    "top": eye(T * 1050 + _d * 330, [0, 0, 0], 112),
    "needle": eye(skin(1.12, 0.62) * 1.55 + _d * 260, skin(1.1, 0.7) * 1.2, 104),
}
PARTS = {"nucleus": "Sewingmachine", "membrane": "Knitting", "cytoplasm": ("Fixings", "layers"), "sky": "Yarnballs"}
FLORA = [
    {"species": "PricklyPear", "element": "Charge", "count": 4, "cap": 5, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Mass", 3), ("Moth", "Space", 4), ("Beetle", "Charge", 4), ("Hare", "Time", 3))]
HIVES = []
