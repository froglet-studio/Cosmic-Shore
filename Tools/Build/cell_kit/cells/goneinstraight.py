"""A corkscrew going into a cork, with the core in the middle of the coil, and the wine waiting underneath.

Cork is little empty rooms, thousands to the thimble. It was the first thing anybody ever called cells.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "goneinstraight"
SEED = 1861
NAME = "It Has Not Gone In Straight"
DESCRIPTION = "Everybody is watching, which does not help. It was going down the middle, and then it was not, and there are crumbs. The core is inside the coil, going down with it, one slow turn after another. Look at the cork on the way. It is all small empty rooms, row upon row, with nobody in them. A man saw that through a glass three hundred and sixty years ago, and thought of the little rooms that monks have, and called them cells, and that is where the word comes from. So this is the first one. Down below, the wine has gone very quiet. Pull."
ORIGIN = {
    "maker": "somebody who said they knew how to do it",
    "today": "somebody else is already looking for a sieve",
    "needs": "a road that goes round and down through ten thousand empty rooms",
}
STEEL, WINE, CORK = W.TEAMS
AX = W.unit([-0.22, 0.95, 0.20])
S = W.unit(np.cross(AX, [0.0, 0.0, 1.0]))
T = np.cross(S, AX)
if T[2] < 0:
    T = -T
UP = np.array([0.0, 1.0, 0.0])


def at(a, r, h=0.0):
    return (S * math.sin(a) + T * math.cos(a)) * r + AX * h


def ok(p, lo=452, hi=1128):
    return lo < np.linalg.norm(p) < hi


def cut(a, wide=1.05):
    return abs((a + math.pi) % math.tau - math.pi) < wide


def screw(w):
    """The worm: a steel rod wound round the core, thinner to its point, then a shaft and a wooden handle at the top."""
    last = None
    n = 230
    for i in range(n + 1):
        t = i / n
        a = 0.35 + math.tau * 3.35 * t
        h = 700 - 1330 * t
        r = 545 * min(1.0, 0.18 + 7.0 * t) * (1.0 if t < 0.93 else 1 - 3.0 * (t - 0.93))
        q = at(a, r, h)
        if last is not None:
            p, d = (q + last) / 2, q - last
            g = W.unit(d)
            fat = 62 * min(1.0, 9 * (1 - t) + 0.10)
            for e in range(5):
                f = math.tau * e / 5
                u = W.unit(at(a, 1.0) - g * float(at(a, 1.0) @ g))
                v = np.cross(g, u)
                o = u * math.cos(f) + v * math.sin(f)
                if ok(p + o * fat * 0.5, 440):
                    w.part = "screw"
                    w.plate(p + o * fat * 0.62, o, g, (fat * 0.68, 9, np.linalg.norm(d) * 0.94), W.BLUE if e == 0 else STEEL)
        last = q
    for i in range(5):
        for j in range(8):
            a = math.tau * j / 8
            p = at(a, 58, 760 + 62 * i)
            if ok(p):
                w.part = "shaft"
                w.plate(p, at(a, 1.0), AX, (41, 11, 58), STEEL)
    for i in range(-6, 7):
        r = 74 + 16 * math.cos(i * 1.0)
        for j in range(9):
            a = math.tau * j / 9
            d = AX * math.cos(a) + T * math.sin(a)
            p = AX * 1040 + S * i * 58 + d * r * 0.8
            if ok(p):
                w.part = "handle"
                w.plate(p, d, S, (48, 12, 54), W.BLUE if abs(i) == 5 else CORK)


def cork(w):
    """The cork, cut open: two skins of small rooms, their walls standing out, and one long crack running down from the screw."""
    for q, r in enumerate((690, 768)):
        for i in range(15):
            h = 560 - 74 * i
            m = int(math.tau * r / 78)
            for j in range(m):
                a = math.tau * (j + 0.5 * (i % 2)) / m
                if cut(a, 1.02 + 0.10 * math.sin(h / 60)) or abs(a - 3.6 - 0.12 * math.sin(h / 90)) < 0.06:
                    continue
                p = at(a, r, h)
                if ok(p):
                    w.part = "cork"
                    if q:
                        w.plate(p, at(a, 1.0), AX, (math.tau * r / m * 0.92, 9, 68), CORK if (i * 5 + j * 3) % 11 else W.BLUE)
                    else:                                                    # rooms with no front: a floor and one side
                        w.plate(p, AX, at(a, 1.0), (math.tau * r / m * 0.90, 7, 64), CORK)
                        w.plate(at(a + math.pi / m, r, h - 37), np.cross(AX, at(a + math.pi / m, 1.0)), at(a + math.pi / m, 1.0), (54, 7, 60), W.BLUE if j % 4 == 0 else CORK)


def bottle(w):
    """The neck of the bottle outside it all, only some of its hoops, and torn foil at the lip."""
    for i in range(12):
        h = 460 - 100 * i
        r = 880 if h > -420 else 880 + 0.0009 * (h + 420) ** 2
        m = int(math.tau * r / 96)
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            p = at(a, r, h)
            if ok(p) and not cut(a, 1.25):
                w.part = "glass"
                w.plate(p, at(a, 1.0), np.cross(AX, at(a, 1.0)), (30, 12, math.tau * r / m * 0.95), W.BLUE if i % 3 else STEEL)


def wine(w):
    """The wine: rings of ripple with a hollow where the last crumb went in, and crumbs of cork on the way down."""
    rng = np.random.default_rng(SEED)
    for i in range(11):
        r = 40 + 72 * i
        m = max(6, int(math.tau * r / 74))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            h = -800 + 34 * math.cos(r / 62) * math.exp(-r / 600)
            p = at(a, r, h)
            sl = -34 / 62 * math.sin(r / 62) * math.exp(-r / 600)
            if ok(p):
                n = W.unit(AX - at(a, sl))
                w.part = "wine"
                w.plate(p, n, W.unit(at(a, 1.0) + AX * sl), (math.tau * r / m * 0.93, 12, 68), W.BLUE if i % 4 == 3 else WINE)
    for i in range(3):
        r = 740 - 120 * i
        m = int(math.tau * r / 80)
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            p = at(a, r, -870 - 58 * i)
            if ok(p):
                w.part = "wine"
                w.plate(p, W.unit(at(a, 1.0) - AX * 0.8), np.cross(AX, at(a, 1.0)), (76, 10, math.tau * r / m * 0.92), WINE)
    for k in range(110):
        a, r, h = rng.uniform(0, math.tau), 640 * math.sqrt(rng.random()), rng.uniform(-760, -470)
        p = at(a, r, h)
        if ok(p, 480):
            n = W.unit(rng.normal(size=3))
            z = rng.uniform(16, 40)
            w.part = "crumb"
            w.plate(p, n, W.tangent_pair(n)[0], (z, z * 0.5, z * 1.2), CORK if k % 5 else W.BLUE)


def build(w):
    screw(w)
    cork(w)
    wine(w)
    bottle(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "screw", "shaft", "handle", "cork", "wine", "crumb", "glass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(T * 1130 + UP * 100, UP * 0, 116),
    "rooms": eye(at(0.7, 900, 100), at(2.6, 700, -60), 104),
    "point": eye(at(-0.6, 1040, -480), AX * -480, 104),
    "above": eye(at(0.3, 640, 900), AX * -100, 108),
}
PARTS = {"nucleus": "Straightdownhesaid", "membrane": "Popped", "cytoplasm": ("Uncorked", "streams"), "sky": "Rifling"}
FLORA = [
    {"species": "Banksia", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Time", 4), ("Scarab", "Mass", 3), ("Starling", "Space", 4), ("Gecko", "Charge", 2))]
HIVES = []
