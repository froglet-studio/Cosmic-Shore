"""Enzyme: a big folded thing with a dent in it, closing its two halves like a mitten round a small thing, which has come in as one and is going out as two.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onlyonewayround"
SEED = 2663
NAME = "There Is One Key and It Is the Wrong Shape Until It Is Not"
DESCRIPTION = "It does one job. It has a dent, and there is one thing in the world that goes in the dent, near enough. When it goes in, the whole of it shuts, like a mitten, and there is a sort of a wrench, and it opens, and there are two things where there was one. That is it. It does not get used up. It does not get tired. It does it six hundred thousand times a second, and it has done it eleven times while you were wondering whether it could. Without it the same thing would happen anyway, all by itself, in about two thousand years."
ORIGIN = {
    "maker": "three thousand million years of near enough",
    "today": "just after it has shut and just before it opens",
    "needs": "one thing in the world that goes in the dent",
}
LEFT, RIGHT, IT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def lobe(w, s, dom):
    """Half of the mitten: a pale lining that fits, strands laid flat on the back of it, and fat coils packed outside that."""
    out = W.unit([s, 0.10 * s, 0.24])
    a, b = W.tangent_pair(out)
    for i, d in enumerate(W.fibonacci(210)):                                 # the dent
        if d @ out < 0.34:
            continue
        w.part = "lining"
        w.plate(d * 474, d, W.tangent_pair(d)[0], (74, 17, 74), W.BLUE if i % 4 else dom)
    for k in range(5):                                                       # strands, each an arrow, next to one another
        x = -0.60 + 0.30 * k
        way = 1 if k % 2 else -1
        for j in range(9):
            y = way * (-0.62 + 0.155 * j)
            d = W.unit(out * 1.0 + a * x + b * y)
            along = W.unit(b * way - d * (b @ d) * way)
            wide = 74 if j < 6 else (124, 84, 38)[j - 6]
            w.part = "strands"
            w.plate(d * (560 + 14 * math.sin(j)), d, along, (wide, 17, 74), dom)
    for m, (x, y, turn, long) in enumerate(((-0.95, 0.10, 1.4, 2.6), (0.0, 0.95, 0.1, 2.9), (0.95, 0.0, 1.7, 2.6), (0.0, -0.95, -0.2, 2.9), (0.02, 0.05, 0.75, 3.1), (-0.95, -0.95, 0.8, 2.2), (0.95, 0.95, 0.8, 2.2), (-0.95, 0.98, 2.4, 2.0), (0.98, -0.95, 2.4, 2.0))):
        c = W.unit(out + a * x + b * y)
        t1, t2 = W.tangent_pair(c)
        way = t1 * math.cos(turn) + t2 * math.sin(turn)
        across = np.cross(c, way)
        pts, nor = [], []
        for t in np.linspace(-1, 1, int(23 * long)):                         # a coil, lying down
            f = t * long * math.pi
            q = c * 806 + way * 300 * t - c * 0.00028 * (300 * t) ** 2 + (across * math.cos(f) + c * math.sin(f)) * 98
            if 470 < np.linalg.norm(q) < 1130:
                w.part = "coils"
                n = across * math.cos(f) + c * math.sin(f)
                go = W.unit((-across * math.sin(f) + c * math.cos(f)) * 98 * long * math.pi + way * 300)
                w.plate(q, n, go, (72, 16, 31), dom if m != 4 or int(f * 2) % 5 else W.BLUE)


def hinge(w):
    """The loose bits that join the halves, at the back."""
    for k in range(4):
        y = -330 + 220 * k
        pts = [np.array([x, y + 60 * math.sin(x / 90 + k), 0]) for x in np.linspace(-420, 420, 15)]
        w.part = "hinge"
        w.rod([p + np.array([0, 0, 640 + 70 * math.sin(k * 2) + 60 * math.cos(p[0] / 140 + k)]) for p in pts], 26, 26, 48, W.BLUE)


def customers(w):
    """The ones waiting, who are all in twos, and the ones who have been, who are not."""
    for m, (x, y, z) in enumerate(((-250, 830, -560), (60, 960, -300), (-120, 760, -800), (330, 880, -520), (-420, 960, -160))):
        c = np.array([x, y, z], float)
        c *= min(1, 960 / np.linalg.norm(c))
        d = W.unit([math.sin(m * 2.1), 0.5, math.cos(m * 1.7)])
        ball(w, c + d * 58, 56, IT, "waiting", 16, 15)
        ball(w, c - d * 58, 46, IT, "waiting", 13, 15)
    for m, (x, y, z) in enumerate(((-300, -790, -600), (210, -820, -640), (-60, -960, -330), (420, -900, -240), (40, -760, -820), (-440, -960, 60))):
        ball(w, np.array([x, y, z]) * min(1, 1040 / math.hypot(x, y, z)), 56 if m % 2 else 46, IT, "been", 16 if m % 2 else 13, 15)
    for s, r in ((1, 92), (-1, 78)):                                         # the one that is in: it is coming in two
        ball(w, [104 * s, 14 * s, -545], r, IT, "in it now", 26 if s > 0 else 20, 18)


def build(w):
    customers(w)
    lobe(w, -1, LEFT)
    lobe(w, 1, RIGHT)
    hinge(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "in it now", "waiting", "been", "strands", "coils", "lining", "hinge")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([170, 90, -1010], [0, 0, 0], 108),
    "all": eye([-120, 260, -1130], [0, -10, 0], 114),
    "back": eye([-560, 420, 900], [0, 0, 0], 108),
    "after": eye([330, -960, -560], [0, -300, 0], 106),
}
PARTS = {"nucleus": "Hummingtop", "membrane": "Laboratory", "cytoplasm": ("Whelk", "clumps"), "sky": "Tiles"}
FLORA = [
    {"species": "Coccolith", "element": "Space", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.6},
    {"species": "Spirogyra", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Koi", "Time", 4), ("Crab", "Mass", 3), ("Moth", "Space", 3), ("Firefly", "Charge", 4))]
HIVES = []
