"""Three naked mole rats round one enormous root, which is the core.

They eat the inside and leave the skin on, so the root lives, and grows back.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "molerats"
SEED = 953
NAME = "Leave Some and It Grows Back"
DESCRIPTION = "Naked mole rats look like that because nobody can see them. One root as big as this will feed the whole family for a year, as long as they are careful to eat only the middle and leave it alive. Three of them have dug their way in, teeth first. Fly in past a pair of teeth, round the root under their chins, and out along somebody's very wrinkled back."
PARTS = {"nucleus": "Cheeseboard", "membrane": "Upperiscope", "cytoplasm": ("Foragers", "even"), "sky": "Burrow"}
ORIGIN = {
    "maker": "living naked mole rats and one very big root",
    "today": "a creature eats a plant until it is gone",
    "needs": "minding the garden: creatures that eat a plant only as fast as it grows, and leave it when it needs a rest",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROOT, SKIN, TOOTH = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


SEATS = ((0.10, 0.10, 1.0), (2.20, -0.06, 0.94), (4.28, 0.12, 1.04))


def spot(a, r, z):
    return at(r * math.cos(a), r * math.sin(a), z)


def rat(w, a, z, k):
    """Nose in, tail out, and the back half bent round the way it came."""
    n = Z
    P = [spot(a + 1.52, 900, 60 - 260 * z), spot(a + 1.30, 895, 40), spot(a + 1.00, 880, 40), spot(a + 0.66, 850, 60), spot(a + 0.36, 780, 90), spot(a + 0.20, 720, 100)]
    b = tube(w, P, [(0, 80 * k), (0.2, 160 * k), (0.55, 190 * k), (0.85, 150 * k), (1, 130 * k)], [(0, 80 * k), (0.2, 160 * k), (0.55, 190 * k), (0.85, 150 * k), (1, 130 * k)], 20, 52,
             lambda s, f, i, q: ("wrinkle", TOOTH if q % 3 else W.BLUE) if i % 5 == 2 else ("body", SKIN), back=n, lo=520, hi=1128, thick=8)
    h = spot(a + 0.07, 660, 110)
    g = W.unit(spot(a - 0.62, 430, 60) - h)
    n = W.unit(Z - g * (Z @ g))
    s_ = np.cross(n, g)
    w.part = "head"
    ball(w, h, (s_, n, g), (150 * k, 134 * k, 140 * k), 120, (48, 10, 48), SKIN)
    w.part = "snout"
    ball(w, h + g * 128 * k, (s_, n, g), (92 * k, 78 * k, 44 * k), 36, (36, 34, 36), TOOTH)
    for m in (-1, 1):
        w.part = "tooth"                                                   # outside its lips, so it never eats dirt
        for up in (1, -1):
            w.rod([h + g * (150 + L) * k + s_ * up * (54 - 0.006 * L * L) * k + n * m * 26 * k for L in (0, 34, 68)], 66 * k, 62, 34, TOOTH, normal=s_, taper=lambda t: 1.1 - 0.25 * t)
        w.part = "eye"
        e = h + g * 40 * k + n * m * 146 * k
        ball(w, e, (s_, n, g), (20, 20, 20), 9, (24, 14, 24), ROOT)
        w.part = "whisker"
        for i in range(3):
            q = W.unit(n * m * 0.5 + g * (0.6 - 0.4 * i) + s_ * (0.9 - 0.7 * i))
            w.rod([h + g * 78 * k + q * L * k for L in (112, 148, 184, 220)], 19, 19, 34, TOOTH, normal=n)
        for s, f in ((0.86, 1.35), (0.28, 1.35)):                            # small pink feet
            r = b.at(s, m * f, 0)
            q = W.unit(b.out(s, m * f) * 0.5 - W.unit(r) * np.array([1, 1, 0]) * 1.0 + n * 0.0)
            w.part = "foot"
            w.rod([r + q * L * k for L in (16, 48, 80, 108)], 34 * k, 34 * k, 30, TOOTH, normal=n, taper=lambda t: 1.0 - 0.3 * t)
            for j in (-1, 0, 1):
                v = W.unit(q + g * 0.5 * j)
                w.part = "toe"
                w.rod([r + q * 116 * k + v * L * k for L in (16, 42)], 13, 12, 24, TOOTH, normal=n)
    e = P[0]
    w.part = "tail"
    w.rod(W.resample(np.array([hold(q, 560, 1118) for q in B.bezier([e, spot(a + 1.66, 910, 60), spot(a + 1.78, 880, 130), spot(a + 1.86, 820, 230)], 14)]), 36), 30, 28, 34, SKIN, normal=n, taper=lambda x: 1.3 - 0.9 * x)


def root(w):
    """The skin, where they have left it, and the thin roots at both ends."""
    for q, d in enumerate(W.fibonacci(190)):
        near = max(d @ W.unit(spot(a - 0.25, 1, 0.1)) for a, _z, _k in SEATS)
        if near > 0.78 or d @ Z > 0.42:
            continue
        a, b = W.tangent_pair(d)
        w.part = "rind"
        w.plate(d * 512, d, W.unit(np.cross(d, X)), (72, 22, 100), ROOT if q % 5 else W.BLUE)
    for i in range(16):
        f = math.tau * i / 16
        for s in (-1, 1):
            d = W.unit(at(math.cos(f) * 0.55, math.sin(f) * 0.55, s))
            e = W.unit(at(math.cos(f + 0.5) * 1.1, math.sin(f + 0.5) * 1.1, s))
            if s > 0:
                continue                                                   # nothing in the way of the door
            P = [d * 520, d * 700 + at(0, 30 * math.sin(i), 0), e * 860, e * 1060 + at(40 * math.cos(3 * i), 50 * math.sin(2 * i), 0)]
            w.part = "rootlet"
            w.rod(W.resample(np.array(B.bezier(P, 24)), 40), 30, 26, 38, ROOT, normal=lambda q: q, taper=lambda t: 1.3 - 0.9 * t)


def build(w):
    for a, z, k in SEATS:
        rat(w, a, z, k)
    root(w)
    B.first(w, "tooth", "eye", "snout", "head", "foot", "toe", "body", "wrinkle", "tail", "whisker", "rind", "rootlet")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-40, 60, 1165).tolist(), "target": at(0, 0, 0).tolist(), "fov": 122},
    "teeth": {"pos": at(420, -260, 960).tolist(), "target": at(420, 0, 80).tolist(), "fov": 100},
    "side": {"pos": at(-1020, -300, 460).tolist(), "target": at(0, 0, 0).tolist(), "fov": 110},
    "behind": {"pos": at(300, 420, -1020).tolist(), "target": at(0, 0, 0).tolist(), "fov": 114},
}
FLORA = [
    {"species": "RootCurtain", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Morel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GlowThreads", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("StarMole", "Space"), ("MoleCricket", "Time"), ("Beetle", "Charge"))]
HIVES = []
