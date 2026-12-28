"""A sugar glider with its arms and legs out, coming down round the core like a blown handkerchief.

It has no wings. It has a great deal of spare skin.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sugarglider"
SEED = 1053
NAME = "Falling Very Nicely Indeed"
DESCRIPTION = "It jumped, and then it put its arms and legs out, and it turned out that it was mostly blanket. The core is under its chin. Fly across the blanket from hand to foot, up past the ears, and down the long tail that does the steering. It has never once called this flying, and it has never once hit the ground."
PARTS = {"nucleus": "Skijumper", "membrane": "Longspoon", "cytoplasm": ("Offthecliff", "layers"), "sky": "Overhang"}
ORIGIN = {
    "maker": "a living sugar glider and the wattles that it comes down to",
    "today": "a creature either flies or it does not",
    "needs": "a way to fall well: a creature with no engine at all that spreads itself out, and trades every bit of height for distance",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FUR, TRIM, BLANKET = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def bowl(x, y):
    """The blanket is blown out behind it like a sail."""
    r2 = x * x + y * y
    return at(x, y, -640 + 0.00062 * r2)


HAND = [(m * 830, 690) for m in (1, -1)]
FOOT = [(m * 720, -660) for m in (1, -1)]


def edge(m, t):
    """The free edge from hand to foot, pulled in at the waist."""
    a, b = np.array(HAND[0 if m > 0 else 1], float), np.array(FOOT[0 if m > 0 else 1], float)
    p = a * (1 - t) + b * t
    p[0] -= m * 130 * math.sin(math.pi * t)
    return p


def blanket(w):
    n, k = 26, 13
    for m in (-1, 1):
        for i in range(n):
            t = (i + 0.5) / n
            e = edge(m, t)
            lo = 118
            root = np.array([m * lo, 470 - 900 * t])
            for q in range(k):
                u = (q + 0.5) / k
                xy = root * (1 - u) + e * u
                p = bowl(*xy)
                e2, r2 = edge(m, min(1, t + 0.02)), np.array([m * lo, 470 - 900 * min(1, t + 0.02)])
                g = W.unit(bowl(*(r2 * (1 - u) + e2 * u)) - p)
                a = W.unit(bowl(*(root * (1 - u - 0.02) + e * (u + 0.02))) - p)
                nn = W.unit(np.cross(a, g))
                if nn @ Z < 0:
                    nn = -nn
                long = (900 * (1 - u) + 1280 * u) / n * 0.88
                rim = q == k - 1
                w.part = "hem" if rim else "blanket"
                w.plate(p + nn * 14 * math.sin(6.0 * math.pi * t) * u, nn, g, (np.linalg.norm(e - root) / k * 0.88, 34 if rim else 16, long), TRIM if rim else W.BLUE if q % 4 == 3 else BLANKET)


def beast(w):
    top, low = bowl(0, 560) + Z * 40, bowl(0, -470) + Z * 30
    b = tube(w, (low, bowl(0, -200) + Z * 10, bowl(0, 200) + Z * 10, top), [(0, 92), (0.35, 140), (0.8, 124), (1, 82)], [(0, 70), (0.35, 96), (0.8, 90), (1, 72)], 20, 42,
             lambda s, f, i, q: ("body", W.BLUE if (3 * i + q) % 12 == 0 else FUR), back=-Z, lo=560, hi=1100, thick=9)
    for m in (-1, 1):                                                      # four thin limbs along the hem
        for root, tip in ((np.array([m * 90, 520]), np.array(HAND[0 if m > 0 else 1])), (np.array([m * 80, -440]), np.array(FOOT[0 if m > 0 else 1]))):
            P = [bowl(*(root * (1 - t) + tip * t + np.array([0, (46 if tip[1] > 0 else -46) * math.sin(math.pi * t)]))) + Z * 46 for t in np.linspace(0, 1, 5)]
            tube(w, P, [(0, 54), (0.6, 36), (1, 30)], [(0, 54), (0.6, 36), (1, 30)], 16, 34, lambda s, f, i, q: ("limb", W.BLUE if i % 5 == 0 else FUR), back=-Z, lo=520, hi=1125, thick=9)
            c = P[-1]
            d0 = W.unit(P[-1] - P[-2])
            for j in range(5):                                             # small hands, open
                a = -0.9 + 0.45 * j
                up = np.cross(Z, d0)
                d = W.unit(d0 * math.cos(a) + up * math.sin(a))
                w.part = "hand"
                w.rod([hold(c + d * L, 520, 1130) for L in (34, 66, 98)], 21, 20, 29, TRIM, normal=Z)
    # a face that is nearly all eye
    g = W.unit(at(0, -0.10, 1.0))
    o = W.unit(Y - g * (Y @ g))
    s_ = np.cross(o, g)
    h = bowl(0, 745) + Z * 150
    w.part = "head"
    ball(w, h, (s_, o, g), (186, 156, 140), 210, (47, 20, 47), lambda q, d: TRIM if abs(d[0]) < 0.10 and d[1] > -0.15 else W.BLUE if q % 13 == 0 else FUR, keep=lambda d: d[2] > -0.75)
    for m in (-1, 1):
        w.part = "eye"
        n_ = W.unit(g + s_ * m * 0.52 + o * 0.06)
        e = h + s_ * m * 112 + g * 128 + o * 14
        w.ring(e, n_, 66, 32, 30, 13, BLANKET, face="axis")
        for a in range(6):
            w.plate(e + n_ * 8 + (s_ * math.cos(a * math.pi / 3) + o * math.sin(a * math.pi / 3)) * 30, n_, o, (28, 26, 28), TRIM)
        w.part = "ear"
        base = h + s_ * m * 150 + o * 118
        for i in range(4):
            for q in range(4 - i // 2):
                u = q - (3 - i // 2) / 2
                w.plate(hold(base + W.unit(o + s_ * m * 0.75) * (18 + 44 * i) + W.unit(s_ - o * m * 0.75) * u * 42, 500, 1132), g, W.unit(o + s_ * m * 0.75), (37, 18, 40), TRIM if i == 3 else BLANKET)
    w.part = "nose"
    ball(w, h + g * 146 - o * 44, (s_, o, g), (36, 28, 34), 14, (24, 20, 24), TRIM)
    # a tail as long as the rest of it, doing the steering
    T = (low, bowl(20, -760), at(-60, -930, 60), at(-420, -960, 330), at(-760, -700, 420))
    tb = tube(w, T, [(0, 58), (0.3, 84), (0.75, 92), (1, 40)], [(0, 58), (0.3, 84), (0.75, 92), (1, 40)], 26, 42, lambda s, f, i, q: ("tail", TRIM if s > 0.72 else W.BLUE if (2 * i + q) % 9 == 0 else FUR), back=-Z, lo=560, hi=1040, thick=11)


def build(w):
    beast(w)
    blanket(w)
    B.first(w, "eye", "nose", "ear", "head", "hand", "limb", "body", "tail", "hem", "blanket")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-230, 560, 800).tolist(), "target": at(0, 640, -150).tolist(), "fov": 100},
    "under": {"pos": at(760, -300, 760).tolist(), "target": at(80, 60, -420).tolist(), "fov": 112},
    "tail": {"pos": at(-560, -420, 960).tolist(), "target": at(-220, -640, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Banksia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "NestFern", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("SugarGlider", "Time"), ("Moth", "Charge"), ("Beetle", "Mass"), ("Owl", "Space"))]
HIVES = []
