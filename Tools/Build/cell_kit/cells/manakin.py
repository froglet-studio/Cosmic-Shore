"""A manakin sliding backwards along a branch over the core, three times, and one more bird who has seen it done before.

It takes about eight years to get it right.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "manakin"
SEED = 1235
NAME = "Backwards, and in Yellow Trousers"
DESCRIPTION = "He has a black coat and a red head and bright yellow trousers, and he has cleared the leaves off this branch himself so that nothing gets in the way. When she lands at the end of it he turns his back, and leans over, and slides towards her as though somebody were pulling him on a string. His feet are taking tiny steps too quick to see. She has been to look at several of these today. Come in along the branch behind him, once through each of the three, turn round in front of her, and go back underneath with the core."
PARTS = {"nucleus": "Ballelephant", "membrane": "Familytree", "cytoplasm": ("Longstare", "even"), "sky": "Backwards"}
ORIGIN = {
    "maker": "a living manakin on its own branch in a wet forest",
    "today": "a bird dances by jumping about",
    "needs": "a bird who has made its feet into a secret",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
COAT, LEAF, CAP = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


from birds import Bird


class Dancer(Bird):
    """The same bird as anywhere, in a coat, with a head of another colour."""

    coat, cap = 0, 0

    def fur(self, part, body, rows, pane, **kw):
        self.dom = self.cap if part in ("bird head", "bird neck") else self.coat
        super().fur(part, body, rows, pane, **kw)
        self.dom = self.coat


def bough(a):
    """The branch, over the top of the core. `a` runs from his end to hers."""
    return at(-math.sin(a) * 720, 190 + 300 * math.cos(a), 350 + 60 * math.cos(2 * a))


def branch(w):
    P = curve([bough(a) for a in np.linspace(-1.62, 1.62, 40)], 540, 1112, 34)
    skin(w, B.Body(B.path(P), [(0, 62), (0.5, 46), (1, 38)], [(0, 62), (0.5, 46), (1, 38)], back=Y), len(P), 37, 6, lambda s, f, i, q: ("branch", W.BLUE if i % 6 == 5 else LEAF))


def bird(w, a, k, lean, coat, cap, look, seed):
    o = bough(a); g = W.unit(bough(a + 0.02) - bough(a - 0.02)); y = W.unit(at(0, 1, 0.10) - g * (at(0, 1, 0.10) @ g))
    f = -g if look < 0 else g
    y2 = W.unit(y + f * lean); foot = o + y * 44
    b = Dancer(w, foot - y2 * 60 * k, y2, f, k, coat, cap, seed); b.coat, b.cap = coat, cap
    b.draw(W.unit(f + Z * 0.35), False)
    for m in (-1, 1):                                                      # the trousers
        w.part = "trousers"
        T = [b.p(m * 58, 236, -40), b.p(m * 60, 170, 10), b.p(m * 52, 110, -10), foot + b.x * m * 44 * k + f * 12]
        w.rod(curve(T, 480, 1125, 24), 44 * k + 10, 40 * k + 8, 23, LEAF, taper=lambda s: 1.25 - 0.6 * s)


def dance(w):
    for i in range(3):
        bird(w, -1.02 + 0.70 * i, 0.50, 0.36 + 0.06 * (i % 2), COAT, CAP, -1, 40 + i)
    for i in range(24):                                                    # the way he came
        a = -1.22 + 1.86 * i / 23; g = W.unit(bough(a + 0.02) - bough(a - 0.02)); w.part = "slide"
        w.plate(bough(a) - Y * 84 + Z * 22, Z, g, (18, 18, 40 if i % 2 else 22), W.BLUE if i % 2 else CAP)


def her(w):
    """She is green, and she is not going to say anything."""
    bird(w, 1.12, 0.50, -0.02, LEAF, LEAF, -1, 60)


def leaves(w):
    """The forest it belongs to. None of it on the branch: he saw to that."""
    for q in range(150):
        a = q * W.GOLDEN; h = 1 - 2 * ((q * 0.7549) % 1); r = math.sqrt(1 - h * h); d = at(math.cos(a) * r, h, math.sin(a) * r)
        if d @ Z > 0.30 and abs(d @ X) < 0.86 or d @ Y > -0.1 and (d @ Z > 0.0 or abs(d @ X) < 0.70) or d @ Z < -0.93:
            continue
        c = d * 1040; g = W.unit(at(0.5 * math.sin(2 * q), -1, 0.5 * math.cos(3 * q)) - d * (at(0.5 * math.sin(2 * q), -1, 0.5 * math.cos(3 * q)) @ d)); s = np.cross(d, g); n = 6
        for j in range(n):
            wd = 96 * math.sin(math.pi * (j + 0.7) / (n + 0.6)) ** 0.8
            for m in (-1, 1):
                w.part = "leaf"
                w.plate(hold(c + g * (j - 2.5) * 37 + s * m * (wd / 2 + 6) - d * 14 * abs(j - 2.5), 560, 1128), W.unit(-d + s * m * 0.45), W.unit(g + s * m * 0.3), (wd * 0.86, 8, 34), W.BLUE if j in (2, n - 1) else LEAF)
        if q % 4 == 0:
            for j in range(13):                                            # and what he eats
                e = W.unit(at(math.sin(2.4 * j), math.cos(1.7 * j), math.sin(4.1 * j))); w.part = "berry"
                w.plate(hold(c - d * 74 - Y * 20 + e * 50, 540, 1128), e, W.unit(np.cross(e, X + 0.2 * Y)), (42, 40, 42), W.BLUE if j == 0 else CAP)


def floor(w):
    """What he swept off."""
    for q, d in enumerate(W.fibonacci(2300)):
        if d @ Y > -0.62 + 0.08 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "floor"
        w.plate(d * (1116 + 8 * math.sin(q)), W.unit(-d + 0.25 * at(math.sin(2 * q), 0, math.cos(3 * q))), W.unit(np.cross(d, at(math.cos(q), 0.1, math.sin(q)))), (50, 24, 62), W.BLUE if q % 8 == 0 else CAP if q % 5 == 0 else COAT)


def build(w):
    dance(w)
    her(w)
    branch(w)
    leaves(w)
    floor(w)
    B.first(w, "bird eye", "berry", "bill", "bird head", "trousers", "wing", "bird neck", "bird body", "bird tail", "slide", "branch", "leaf", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "him": {"pos": at(420, 760, 1080).tolist(), "target": at(220, 640, 330).tolist(), "fov": 96},
    "her": {"pos": at(-560, 420, 1040).tolist(), "target": at(-560, 470, 300).tolist(), "fov": 84},
    "below": {"pos": at(160, -800, 760).tolist(), "target": at(0, 360, 200).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Liverwort", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bromeliad", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Mass"), ("Starling", "Charge"), ("TreeFrog", "Time"), ("Gecko", "Space"))]
HIVES = []
