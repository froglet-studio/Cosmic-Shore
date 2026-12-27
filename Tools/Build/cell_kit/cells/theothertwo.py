"""Inside a proton: three small things that can never be got out, tied together by strings that pull harder the further you stretch them, in a crowd of pairs that come and go.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "theothertwo"
SEED = 2641
NAME = "You Can Only Have Them in Threes"
DESCRIPTION = "There are three of them in there. Nobody has ever seen one out. If you take hold of one and pull, the string gets longer, and it does not get weaker like other strings, it pulls just the same, and you pull, and in the end it snaps, and where it snapped there are two new ends, and each end is another one. So now you have got more than you started with, and still nobody is out. Nearly all of what you weigh is the string."
ORIGIN = {
    "maker": "nobody knows, but it was all done in the first second",
    "today": "the same as every other day for about fourteen thousand million years",
    "needs": "three of them, in three colours, and string that does not get tired",
}
ONE, TWO, THREE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
HOMES = [np.array([math.cos(a), math.sin(a), 0.16 * k - 0.16]) * 800 for k, a in enumerate((math.pi * 0.86, math.pi * 1.62, math.pi * 0.27))]


def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def string(w, a, b, da, db, bow, gap=None):
    """The string: a spring wound round nothing, one colour at this end and the other at that, as fat in the middle as at the ends."""
    mid = (a + b) / 2
    out = W.unit(mid) * bow
    n = 104
    d = W.unit(b - a)
    for i in range(n):
        t = (i + 0.5) / n
        if gap and abs(t - gap) < 0.055:
            continue
        c = a + (b - a) * (0.10 + 0.80 * t) + out * math.sin(math.pi * t)
        r = np.linalg.norm(c)
        c = c if r > 560 else c * (560 / r)
        o, u = W.unit(c), np.cross(d, W.unit(c))
        f = math.tau * 6.5 * t
        p = c + (o * math.cos(f) + u * math.sin(f)) * 82
        along = d * 42 + (u * math.cos(f) - o * math.sin(f)) * 32
        w.part = "string"
        w.plate(p, o * math.cos(f) + u * math.sin(f), along, (56, 15, 36), (da if t < 0.46 else db) if 0.04 < abs(t - 0.46) else W.BLUE)
    if gap:                                                                  # it has snapped, and there are two new ends, and each of them is another one
        for e, dom in ((-1, db), (1, da)):
            t = gap + e * 0.062
            c = a + (b - a) * (0.10 + 0.80 * t) + out * math.sin(math.pi * t)
            c = c * max(1, 560 / np.linalg.norm(c))
            ball(w, c, 52, dom, "new ends", 16, 14)
            for k in range(7):
                q = W.fibonacci(7)[k]
                w.part = "snap"
                w.plate(c - d * e * 70 + q * 50, W.tangent_pair(q)[0], q, (10, 9, 40), W.BLUE)


def three(w):
    for k, (c, dom) in enumerate(zip(HOMES, W.TEAMS)):
        ball(w, c, 205, dom, "the three", 84, 22, 9)
        for i in range(3):                                                   # three hoops, so that you can see it is spinning
            a, b = W.tangent_pair(W.unit(c + UP * 200 * (i - 1)))
            for j in range(26):
                f = math.tau * j / 26
                if (j + 3 * i) % 13 < 3:
                    continue
                o = a * math.cos(f) + b * math.sin(f)
                w.part = "spin"
                w.plate(c + o * (256 + 26 * i), np.cross(a, b), b * math.cos(f) - a * math.sin(f), (19, 12, 54 + 6 * i), dom if j % 4 else W.BLUE)


def crowd(w):
    """And the ones that come and go: a pair, for no reason, and then not a pair."""
    for i, d in enumerate(W.fibonacci(46)):
        r = 520 + 560 * ((i * 0.7549) % 1)
        c = d * r
        if min(np.linalg.norm(c - h) for h in HOMES) < 340 or c[2] < -560:
            continue
        a, b = W.tangent_pair(d)
        o = a * math.cos(i * 2.2) + b * math.sin(i * 2.2)
        s = 21 + 14 * ((i * 0.5698) % 1)
        dom = W.TEAMS[i % 3]
        for e in (-1, 1):
            w.part = "pairs"
            for q in ((o, d), (d, np.cross(o, d))):
                w.plate(c + o * e * s * 1.9, q[0], q[1], (s * 1.5, s * 0.8, s * 1.5), dom if e > 0 else W.BLUE)
        w.plate(c, d, o, (7, 7, s * 1.4), W.BLUE)


def build(w):
    three(w)
    a, b, c = HOMES
    string(w, a, b, ONE, TWO, 150)
    string(w, b, c, TWO, THREE, 190)
    string(w, c, a, THREE, ONE, 230, 0.52)
    crowd(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "new ends", "the three", "string", "snap", "spin", "pairs")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 100, -1150], [0, 40, 0], 110),
    "snapped": eye([-160, 1010, -640], [-20, 560, 40], 100),
    "one of them": eye([-1060, 150, -420], [-300, 120, 0], 104),
    "side": eye([1010, -330, -480], [0, 0, 0], 106),
}
PARTS = {"nucleus": "Boxingring", "membrane": "Stringsattached", "cytoplasm": ("Solution", "layers"), "sky": "Cellos"}
FLORA = [
    {"species": "Coccolith", "element": "Charge", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.7},
    {"species": "Micrasterias", "element": "Space", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Firefly", "Charge", 6), ("Moth", "Space", 4), ("Hedgehog", "Mass", 3), ("Koi", "Time", 3))]
HIVES = []
