"""A clock goes round in the tail of it, and every time it goes round there is one more piece of you.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "oneaftertheother"
SEED = 2701
NAME = "It Has a List and It Starts at the Head"
DESCRIPTION = "The first thing a body does is decide which end is which. Then a clock starts in it. In a chick it goes round every hour and a half, and every time it goes round a new block is cut off the end of a long soft rod, one on the left and one on the right, always in pairs, from the head down to the tail. There will be a rib on that one and not on that one. A mouse is cut sixty five times and a snake over three hundred, and all that is different is how fast the clock goes. Nobody has told the last ones yet what they are."
SUBJECT = "Somites, blocks of an embryo's back cut off one after another by a clock, that become the backbone."
ORIGIN = {
    "maker": "a clock in the tail",
    "today": "the nineteenth pair, and a bit more rod than yesterday",
    "needs": "to know which end is the head, and to keep time",
}
BLOCK, ROD, CLOCK = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def spine(t):
    """The long soft rod: the head at the top on one side, once and a quarter round the core, and the tail going off underneath."""
    f = -2.15 + math.tau * 1.22 * t
    lat = 0.78 - 1.50 * t
    r = 735 + 45 * math.sin(math.pi * t)
    return np.array([math.cos(f) * math.cos(lat), math.sin(lat), math.sin(f) * math.cos(lat)]) * r


def at(t):
    """Where it is, the way it goes, outward, and to the side."""
    c = spine(t)
    d = W.unit(spine(t + 0.002) - spine(t - 0.002))
    o = W.unit(c - d * float(c @ d))
    return c, d, o, np.cross(d, o)


def block(w, c, d, o, s, a, b, h, done, k):
    """One of a pair, a pillow with six sides; the newest are not quite square yet."""
    for n, along, wide, tall, deep in ((o, d, b, a, h), (-o, d, b, a, h), (s, d, h, a, b), (-s, d, h, a, b), (d, s, h, b, a), (-d, s, h, b, a)):
        for i in (-1, 1):
            for j in (-1, 1):
                e = np.cross(n, along)
                x = c + n * deep * 0.5 * done + e * i * wide * 0.25 + along * j * tall * 0.25
                w.part = "block"
                w.plate(x, W.unit(n + 0.22 * (e * i + along * j)), along, (wide * 0.44, 12, tall * 0.44), W.BLUE if (i, j, k % 4) == (1, 1, 0) else BLOCK)


def body(w):
    pairs = 30
    for k in range(pairs):                                                   # cut off in pairs, one on the left and one on the right
        t = 0.155 + 0.60 * k / pairs
        c, d, o, s = at(t)
        size = 1.0 - 0.32 * abs(k / pairs - 0.42)
        done = 1.0 if k < pairs - 3 else 0.82
        for e in (-1, 1):
            block(w, c + s * e * 82, d, o, s, 88 * size, 88 * size, 92 * size, done, k)
        if 7 <= k <= 18:                                                     # there will be a rib on that one
            for e in (-1, 1):
                long = 150 + 60 * math.sin(math.pi * (k - 7) / 11)
                pts = [c + s * e * (142 + 70 * math.sin(1.5 * u)) + o * (20 + long * u) for u in np.linspace(0, 1, 16)]
                w.part = "rib"
                w.rod([x for x in pts if fits(x)], 17, 13, 40, W.BLUE if k % 4 == 0 else BLOCK)
    pts = [spine(t) for t in np.linspace(0.02, 0.99, 260)]                    # the rod down the middle, in three cords
    for m in range(3):
        cord = []
        for i, t in enumerate(np.linspace(0.02, 0.99, 260)):
            c, d, o, s = at(t)
            f = math.tau * m / 3 + 34 * t
            cord.append(c + (o * math.cos(f) + s * math.sin(f)) * 19)
        w.part = "rod"
        w.rod(cord, 21, 16, 46, ROD)
    n = 34
    for i in range(n):                                                       # what has not been cut yet, soft, and getting narrower
        t = 0.765 + 0.215 * i / n
        c, d, o, s = at(t)
        r = 116 * (1 - i / n) ** 0.6 + 18
        ring = max(6, int(math.tau * r / 40))
        for j in range(ring):
            f = math.tau * (j + 0.5 * (i % 2)) / ring
            e = o * math.cos(f) * 0.62 + s * math.sin(f)
            if fits(c + e * r):
                beat = math.sin(26 * (t - 0.765) ** 0.8 * 1.9)               # the clock goes up it in waves
                w.part = "clock" if beat > 0.25 else "tail"
                w.plate(c + e * r, W.unit(o * math.cos(f) + s * math.sin(f) * 0.62), d, (30, 17 if beat > 0.25 else 11, 25), CLOCK if beat > 0.25 else ROD)


def head(w):
    """The head, much too big, with the beginnings of an eye."""
    c, d, o, s = at(0.055)
    c = c + o * 26
    for i, q in enumerate(W.fibonacci(120)):
        x = c + (d * q[0] * 1.32 + o * q[1] + s * q[2] * 0.90) * 138
        n = W.unit(d * q[0] / 1.32 + o * q[1] + s * q[2] / 0.90)
        if fits(x, 455) and float(q @ [1, 0, 0]) < 0.86:
            w.part = "head"
            w.plate(x, n, W.tangent_pair(n)[0], (38, 13, 38), ROD if i % 8 else W.BLUE)
    for e in (-1, 1):
        x = c - d * 62 + s * e * 142 + o * 20
        for m, r in enumerate((14, 37, 60)):
            count = (1, 9, 15)[m]
            for i in range(count):
                f = math.tau * i / count
                y = x + (d * math.cos(f) + o * math.sin(f)) * (0 if m == 0 else r)
                if fits(y):
                    w.part = "eye"
                    w.plate(y, s * e, d * -math.sin(f) + o * math.cos(f), (26 if m == 0 else 18, 17, 26 if m == 0 else math.tau * r / count * 0.82), W.BLUE if m == 1 else CLOCK)


def dial(w):
    """The clock itself, drawn large by the tail: once round, one pair."""
    c = np.array([-330.0, -790.0, -520.0])
    n = W.unit([-0.10, 0.52, -0.85])
    p, q = W.tangent_pair(n)
    for m, r in enumerate((86, 128, 170, 212)):
        count = int(math.tau * r / 31)
        for i in range(count):
            f = math.tau * i / count
            on = (f / math.tau + 0.17 * m) % 1 < 0.62
            x = c + (p * math.cos(f) + q * math.sin(f)) * r
            if fits(x):
                w.part = "dial"
                w.plate(x, n, -p * math.sin(f) + q * math.cos(f), (27, 13 + 9 * on, 25), CLOCK if on else W.BLUE)
    for i in range(5):
        x = c + (p * 0.6 + q * 0.8) * (30 + 44 * i) + n * 30
        if fits(x):
            w.part = "hand"
            w.plate(x, n, p * 0.6 + q * 0.8, (20 - 2 * i, 14, 40), CLOCK)


def build(w):
    dial(w)
    head(w)
    body(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "hand", "dial", "block", "clock", "head", "rib", "rod", "tail")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([40, 260, -1120], [0, 0, 0], 112),
    "head": eye([-960, 660, -160], [-120, 160, -160], 104),
    "tail": eye([-420, -480, -950], [-40, -400, 0], 104),
    "above": eye([200, 1100, -160], [0, 0, 0], 110),
}
PARTS = {"nucleus": "Allthewayround", "membrane": "Clocktower", "cytoplasm": ("Bone", "hourglass"), "sky": "Eclipse"}
FLORA = [
    {"species": "LatticeCage", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "CenturyPlant", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Cobra", "Mass", 3), ("Centipede", "Time", 3), ("Polliwog", "Charge", 5), ("Giraffe", "Space", 1))]
HIVES = []
