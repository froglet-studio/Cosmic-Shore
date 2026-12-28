"""How a coat gets its pattern: spots at one end, stripes round the middle, and at the other end the spots are the gaps.

Nobody draws it. Two dyes spread through a skin, one eggs the colour on and one puts it off, and the second travels faster. That is the whole recipe, and it does all three.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball, bend, limb

KEY = "nobodydecided"
SEED = 1471
NAME = "Nobody Decided This"
DESCRIPTION = "There is no picture of a leopard inside a leopard. There are two dyes in the skin before it is born. One says yes, here. The other says not so close to me, and it travels faster. That is all of it. Left to argue, they come out as spots. Give them a bit more room and the spots join up into stripes, and a bit more again and the stripes close up round the gaps. The core is what is going to be wearing it. Go in past the sleeping one, turn round, and look at the coat it is going to be given. Then fly along one stripe until it stops being one."
ORIGIN = {
    "maker": "two dyes that disagree, in the skin of somebody not yet born",
    "today": "the pattern is laid once and stays",
    "needs": "prisms that spread to a neighbour or fade beside one, by two rules that never change",
}
SPOT, STRIPE, NET = W.TEAMS
UP = W.unit([0.42, 1.0, 0.24])
Z = np.array([0.0, 0.0, 1.0])
Z = W.unit(Z - UP * float(Z @ UP))
X = np.cross(UP, Z)


def argue():
    """The two dyes, left to it: yes to the near, no to the not so near, and a little more yes toward the far end, until nobody moves."""
    D = W.fibonacci(3600)
    A = np.arccos(np.clip(D @ D.T, -1, 1))
    N = np.exp(-(A / 0.092) ** 2)
    F = np.exp(-(A / 0.165) ** 2)
    N, F = N / N.sum(1, keepdims=True), F / F.sum(1, keepdims=True)
    lean = -0.085 * np.tanh(2.6 * (D @ UP))
    f = np.random.default_rng(SEED).normal(size=len(D)) * 0.2
    for _ in range(90):
        f = np.tanh(6.0 * (N @ f - F @ f + lean) + 0.55 * (N @ f))
    return D, f


ALL, SAID = argue()


def dye(d):
    """What was settled at any place, read smoothly from the places round it."""
    d = np.atleast_2d(d)
    k = np.exp((d @ ALL.T - 1) * 2 / 0.050 ** 2)
    return (k @ SAID) / k.sum(1)


def kind(d):
    h = float(d @ UP)
    return SPOT if h > 0.36 else STRIPE if h > -0.36 else NET


def coat(w):
    """The skin, laid in courses with the pattern standing up out of it, all round whoever is going to wear it."""
    R, step = 1092, 57
    rows = int(math.pi * R / step)
    for i in range(1, rows):
        lat = math.pi * i / rows
        m = max(3, int(math.tau * R * math.sin(lat) / step))
        f = [math.tau * (j + 0.5 * (i % 2)) / m for j in range(m)]
        D = np.array([UP * math.cos(lat) + (X * math.cos(a) + Z * math.sin(a)) * math.sin(lat) for a in f])
        S = dye(D)
        for a, d, v in zip(f, D, S):
            if d @ Z > 0.90:                                                 # the way in
                continue
            east = Z * math.cos(a) - X * math.sin(a)
            if v > 0:
                w.part = "coat"
                lift = 46 * min(1.0, v / 0.7)
                w.plate(d * (R - lift), d, east, (step * 0.90, 17, step * 0.90), kind(d))
            elif v > -0.32:
                w.part = "kerb"
                w.plate(d * (R + 10), d, east, (step * 0.62, 9, step * 0.62), W.BLUE)


def curl(f, r):
    """A place on the curl of the back: f runs from the nose to the tail."""
    return (X * math.cos(f) + UP * math.sin(f)) * r + Z * 40 * math.sin(2 * f)


def cub(w):
    """Somebody, asleep, wrapped round the core: a back, a big head, four feet and a tail, and no pattern yet."""
    back = [curl(f, 640 + 20 * math.sin(f * 1.5)) for f in np.linspace(0.55, 4.35, 60)]
    limb(w, back, (92, 104, 128, 150, 146, 138, 108, 60), 13, 44, 13, "cub", W.BLUE, band=0)
    tail = [curl(f, 640 + 20 * math.sin(f * 1.5) + 26 * (f - 4.35) ** 2 * 6) + Z * 60 * (f - 4.35) for f in np.linspace(4.35, 5.55, 24)]
    limb(w, tail, (46, 30, 24, 28, 16), 7, 38, 11, "cub", W.BLUE, band=0)
    h = curl(0.12, 668) + Z * 30
    g = W.unit(curl(0.0, 640) - curl(0.4, 640))                              # the way it is facing
    o = W.unit(h - g * float(h @ g))
    s = np.cross(g, o)
    ball(w, h, ((g, 1.12), (o, 0.98), (s, 1.0)), 172, 92, "cub", W.BLUE, lambda q: False, 14)
    ball(w, h + g * 176 - o * 34, ((g, 0.9), (o, 0.7), (s, 0.95)), 92, 44, "cub", W.BLUE, lambda q: True, 12)
    w.part = "nose"
    w.plate(h + g * 268 - o * 16, g, s, (54, 14, 36), SPOT)
    for q in (-1, 1):
        for k in range(3):                                                   # small round ears
            w.part = "nose"
            w.ring(h - g * 30 + o * 168 + s * q * 112, W.unit(s * q + g * 0.6), 52 - 15 * k, 22, 12, 11 - 3 * k, SPOT)
        w.part = "lid"                                                       # an eye, shut
        w.rod([h + g * 148 + o * (62 - 26 * math.sin(math.pi * t)) + s * q * (58 + 74 * t) - g * 26 * t for t in np.linspace(0, 1, 7)], 14, 14, 22, W.BLUE, normal=g)
        for f, long in ((1.35, 1.0), (3.7, 1.15)):                           # and feet, tucked in and crossed
            hip = curl(f, 610) + Z * q * 120
            way = W.unit(curl(f - 0.9, 640) - hip)
            knee = hip + way * 170 * long + Z * q * 74 + W.unit(hip) * 60
            foot = knee + W.unit(curl(f - 1.0, 520) - knee) * 170 * long + Z * q * 30
            P = [p if np.linalg.norm(p) > 500 else W.unit(p) * 500 for p in bend([hip, knee, foot])]
            limb(w, P, (72, 50, 40, 50), 8, 38, 12, "cub", W.BLUE, band=0)


def build(w):
    coat(w)
    cub(w)
    rng = np.random.default_rng(SEED + 1)
    s = setting.Empty(w, Z, 240)
    for k, p in enumerate(s.places(60, 34, 95, low=440)):                    # dye, on its way: yes, and not so close
        d = W.unit(rng.normal(size=3))
        w.part = "yes" if k % 2 else "no"
        w.plate(p, d, W.tangent_pair(d)[0], (26, 26, 26), SPOT if k % 2 else NET)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 1000), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "nose", "lid", "cub", "coat", "kerb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 1165, UP * 0, 112),
    "stripes": eye(-Z * 760 + X * 420, X * 1000 + Z * 300 + UP * 60, 104),
    "face": eye(X * 760 + Z * 620 - UP * 260, X * 640 + UP * 60, 96),
    "back": eye(-Z * 900 + UP * 500, -UP * 900 + Z * 200, 110),
}
PARTS = {"nucleus": "Minotaur", "membrane": "Itisforyou", "cytoplasm": ("Grain", "even"), "sky": "Murk"}
FLORA = [
    {"species": "Fritillary", "element": "Mass", "count": 4, "cap": 5, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Foxglove", "element": "Time", "count": 3, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "MapLichen", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Leopard", "Charge", 3), ("Zebra", "Mass", 3), ("Giraffe", "Space", 2), ("Angelfish", "Time", 5))]
HIVES = []
