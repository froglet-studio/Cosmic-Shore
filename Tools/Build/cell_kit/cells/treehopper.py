"""A treehopper, which wears a stalk on its head with balls on it, and the core is the biggest ball.

The balls are hollow and hairy. Nobody knows what they are for. It lives on a stem and drinks it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "treehopper"
SEED = 827
NAME = "Nobody Has Liked to Ask"
DESCRIPTION = "A treehopper is sitting on a stem with that on its head. There are four small ones on stalks, and a long one behind, and the big one in the middle is the core. They are hollow. Fly out along each stalk and round the ball at the end, then down the neck to the face, which does not seem to think there is anything to explain."
PARTS = {"nucleus": "Bigmantis", "membrane": "Viewfromuphere", "cytoplasm": ("Rolledup", "even"), "sky": "Overhang"}
ORIGIN = {
    "maker": "a living treehopper, for reasons of its own",
    "today": "every part of a creature is for something",
    "needs": "an ornament: a part that a creature carries, that does nothing at all, and that other creatures cannot stop looking at",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STEM, CROWN, BUG = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


KNOBS = ((-800, 330, 330, 150), (800, 330, 330, 150), (-620, 640, -420, 128), (620, 640, -420, 128))


def crown(w):
    n0 = at(0, -520, 0)
    w.part = "cup"                                                         # what the core sits in
    for i, e in enumerate((2.95, 2.72, 2.48, 2.24, 2.0)):
        r = 500
        n = max(6, int(math.tau * r * math.sin(e) / 58))
        for q in range(n):
            f = math.tau * (q + 0.5 * (i % 2)) / n
            d = Y * math.cos(e) + (X * math.cos(f) + Z * math.sin(f)) * math.sin(e)
            if i == 4 and q % 2:
                continue
            w.plate(d * r, d, W.unit(np.cross(d, np.cross(Y, d))), (50, 20, 100), W.BLUE if i % 2 else CROWN)
    for k, (x, y, z, r) in enumerate(KNOBS):
        c = hold(at(x, y, z), 500, 1118 - r - 60)
        e = W.unit(at(x, 0, z))
        S = B.bezier([n0 + e * 90 - Y * 30, at(0, -470, 0) + e * 420, c - Y * 330 + e * 40, c - Y * r], 40)
        t = tube(w, S, [(0, 42), (0.5, 30), (1, 24)], [(0, 42), (0.5, 30), (1, 24)], 22, 30, lambda s, f, i, q: ("stalk", W.BLUE if i % 5 == 4 else CROWN), back=W.unit(np.cross(e, Y)), lo=505, thick=15)
        w.part = "knob"
        ball(w, c, (X, Y, Z), (r, r, r), 150, (36, 18, 36), lambda q, d: W.BLUE if q % 7 == 0 else CROWN)
        w.part = "hair"
        for d in W.fibonacci(46):
            q = [c + d * (r + g) - Y * 0.004 * g * g for g in (24, 56, 88)]
            if max(np.linalg.norm(p) for p in q) < 1128 and min(np.linalg.norm(p) for p in q) > 482:
                w.rod(q, 11, 10, 32, BUG, normal=np.cross(d, Y) + X * 1e-3)
    # the long one, behind
    T = [at(60, -560, -40), at(420, -640, -160), at(760, -330, -300), at(960, 60, -330), at(930, 330, -330)]
    tube(w, T, [(0, 58), (0.4, 62), (0.75, 34), (1, 10)], [(0, 58), (0.4, 62), (0.75, 34), (1, 10)], 28, 34, lambda s, f, i, q: ("spike", W.BLUE if i % 6 == 5 else CROWN), lo=505)


def bug(w):
    b = tube(w, (at(-420, -640, 40), at(-160, -760, 0), at(200, -800, -20), at(560, -720, -40)), [(0, 150), (0.3, 168), (0.7, 124), (1, 26)], [(0, 128), (0.3, 142), (0.7, 104), (1, 22)], 24, 42,
             lambda s, f, i, q: ("belly", W.BLUE) if abs(f) > 1.9 else ("back", W.BLUE if i % 4 == 3 else BUG), lo=560)
    w.part = "neck"
    ball(w, at(-120, -610, 0), (X, Z, Y), (110, 104, 66), 70, (34, 18, 34), CROWN, lambda d: d[2] > -0.5)
    g = W.unit(-X * 0.72 - Y * 0.28 + Z * 0.62)
    up = W.unit(Y - g * (Y @ g))
    s_ = np.cross(up, g)
    c = hold(at(-540, -590, 120), 560, 1010)
    w.part = "head"
    ball(w, c, (s_, up, g), (152, 118, 104), 130, (36, 18, 36), BUG)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, c + s_ * m * 146 + up * 30 + g * 16, (s_, up, g), (72, 80, 78), 62, (28, 14, 28), STEM)
        w.part = "feeler"
        w.rod(W.resample(np.array([hold(p, 480, 1125) for p in B.bezier([c + g * 100 + s_ * m * 44 + up * 10, c + g * 190 + s_ * m * 90 + up * 60, c + g * 250 + s_ * m * 190 + up * 20], 10)]), 36), 17, 15, 35, CROWN, normal=up)
        # a glass wing down each side
        r = b.at(0.22, m * 0.95, 14)
        e = hold(at(880, -560, m * 330), 480, 1060)
        d = W.unit(e - r)
        n = W.unit(b.out(0.35, m * 0.95))
        v = np.cross(n, d)
        L = np.linalg.norm(e - r)
        def p(x, y):
            return hold(r + d * L * x + v * 128 * y * math.sin(math.pi * min(1, 0.14 + 0.82 * x)) ** 0.6 + n * 70 * math.sin(math.pi * x), 500, 1115)
        w.part = "wing"
        w.rod(W.resample(np.array([p(0.5 - 0.5 * math.cos(t), math.sin(t)) for t in np.linspace(0.05, math.tau - 0.05, 60)]), 44), 30, 16, 44, STEM, normal=n)
        w.part = "vein"
        for y in (-0.5, 0.0, 0.5):
            w.rod(W.resample(np.array([p(x, y) for x in np.linspace(0.06, 0.92, 24)]), 44), 18, 13, 44, W.BLUE, normal=n)
        for j, s in enumerate((0.12, 0.26, 0.42)):                         # and it holds on
            r_ = b.at(s, m * 2.0, 0)
            f = stem(0.36 + 0.13 * j) + Z * m * 96 + Y * 60
            k = (r_ + f) / 2 + Z * m * 170 + Y * 40
            tube(w, (r_, k, hold(f, 500, 1100)), [(0, 34), (0.5, 26), (1, 12)], [(0, 34), (0.5, 26), (1, 12)], 9, 28, lambda u, h, i, q: ("leg", BUG if i % 4 else W.BLUE), lo=500, thick=14)


def stem(t):
    return hold(at(-1000 + 2000 * t, -600 - 440 * math.sin(math.pi * t), 60 * math.sin(4 * t)), 800, 1010)


def plant(w):
    b = B.Body(B.path([stem(t) for t in np.linspace(0, 1, 30)], 50), [(0, 74), (1, 56)], [(0, 74), (1, 56)], back=Y)
    skin(w, b, 42, 42, 20, lambda s, f, i, q: ("stem", W.BLUE if q % 4 == 0 else STEM))
    for k in range(5):                                                     # thorns, and young leaves
        s = 0.08 + 0.21 * k
        for m in (-1, 1):
            p = b.path(s)
            d = W.unit(Z * m * 0.9 + X * 0.35 + W.unit(p) * 0.15)
            n = W.unit(np.cross(d, X) * m)
            for i in range(6):
                wd = (34, 66, 84, 80, 56, 24)[i]
                q = hold(p + d * (90 + 52 * i) - n * 0.0, 500, 1118)
                w.part = "leaf"
                for t in (-1, 1):
                    sd = np.cross(n, d)
                    w.plate(q + sd * t * wd / 4, n + sd * t * 0.3, d, (wd / 2 * 0.86, 13, 46), W.BLUE if i == 0 else STEM)


def build(w):
    crown(w)
    bug(w)
    plant(w)
    B.first(w, "eye", "head", "feeler", "cup", "neck", "knob", "stalk", "hair", "spike", "back", "belly", "leg", "wing", "vein", "stem", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-160, 120, 1160).tolist(), "target": at(0, -10, 0).tolist(), "fov": 114},
    "face": {"pos": at(-900, -420, 720).tolist(), "target": at(-440, -540, 60).tolist(), "fov": 88},
    "knobs": {"pos": at(-420, 900, 640).tolist(), "target": at(-60, 160, 0).tolist(), "fov": 108},
    "side": {"pos": at(640, -560, 860).tolist(), "target": at(100, -200, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Fuchsia", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ladybird", "Mass"), ("Ant", "Time"), ("Lacewing", "Space"), ("LeafInsect", "Charge"))]
HIVES = []
