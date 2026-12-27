"""A lamprey from the front, with the core going down.

A round mouth with rings and rings of teeth in it, and no jaw at all. It was here before jaws were.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "lamprey"
SEED = 907
NAME = "Never Needed a Jaw"
DESCRIPTION = "A lamprey has a round mouth, a lot of teeth in circles, and no jaw. It has managed without one since before there were any. The core has got as far as the middle. Fly straight in at the front past ring after ring of teeth, round the core, out through one of the seven holes in its neck, and away along its back."
PARTS = {"nucleus": "Snakecharmer", "membrane": "Alwaysabigger", "cytoplasm": ("Feeding", "even"), "sky": "Highplace"}
ORIGIN = {
    "maker": "a living lamprey",
    "today": "a creature takes hold of a prism, eats it and lets go",
    "needs": "a creature that holds on: it fastens to something bigger by its mouth, rides along with it, and thins it out from there",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LIP, TOOTH, HIDE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


G = W.unit(at(0.30, 0.08, 0.95))
UP = W.unit(Y - G * (Y @ G))
SIDE = np.cross(UP, G)


def spoke(f):
    return UP * math.cos(f) + SIDE * math.sin(f)


def mouth(w):
    """A funnel. The rings of teeth get bigger towards the middle."""
    for k, (e, n, L, wd) in enumerate(((0.62, 12, 190, 62), (0.84, 18, 160, 54), (1.04, 24, 130, 46), (1.22, 30, 100, 38), (1.38, 34, 74, 32))):
        R = 500 + 118 * k
        for i in range(n):
            f = math.tau * (i + 0.5 * (k % 2)) / n
            d = G * math.cos(e) + spoke(f) * math.sin(e)
            tip = W.unit(-spoke(f) * 0.62 + G * 0.78)
            c = d * R
            s_ = np.cross(tip, spoke(f))
            for j in range(4):                                             # one tooth, four plates to a point
                p = c + tip * L * (j + 0.5) / 4
                if np.linalg.norm(p) < 470 or np.linalg.norm(p) > 1125:
                    continue
                w.part = "tooth"
                w.plate(p, W.unit(np.cross(s_, tip)), tip, (wd * (1.25 - 0.30 * j), 42 - 7 * j, L / 4 * 0.92), TOOTH)
            w.part = "gum"
            w.plate(d * (R + 0) - tip * 26, W.unit(np.cross(s_, tip)), s_, (34, 20, math.tau * R * math.sin(e) / n * 0.72), W.BLUE if (i + k) % 5 == 0 else LIP)
    R0 = 1040
    for i in range(46):                                                    # the lip, and its fringe
        f = math.tau * i / 46
        d = G * math.cos(1.50) + spoke(f) * math.sin(1.50)
        w.part = "lip"
        for t in (0, 1):
            w.plate(d * R0 - G * 60 * t + d * 14 * t, W.unit(d + G * (0.6 - t)), W.unit(np.cross(G, d)), (58, 34, math.tau * R0 / 46 * 0.88), LIP)
        w.part = "fringe"
        w.plate(d * (R0 + 4) + G * 74, W.unit(np.cross(d, G)), W.unit(G + d * 0.1), (18, 22, 62), LIP if i % 3 else W.BLUE)


def back(w):
    """Behind the mouth: the sides of the head, then the rest of it, going round."""
    for i in range(38):                                                    # the head, in long slats you can fly between
        f = math.tau * i / 38
        P = np.array([(-G * math.cos(e) + spoke(f) * math.sin(e)) * (1010 - 270 * t) for t, e in ((t, 1.50 - 0.98 * t) for t in np.linspace(0, 1, 30))])
        R = W.resample(P, 62)
        for j in range(1, len(R) - 1):
            a = R[j]
            hole = abs(math.sin(f)) > 0.86 and j % 3 == 1                   # the holes it breathes by
            if hole:
                continue
            g = W.unit(R[j + 1] - R[j - 1])
            o = W.unit(a - g * (a @ g))
            r = np.linalg.norm(a - G * (a @ G))
            w.part = "hide"
            w.plate(a, o, g, (math.tau * r / 38 * 0.66, 11, 54), W.BLUE if (i + j) % 6 == 0 else HIDE)
    for m in (-1, 1):
        d = W.unit(-G * 0.28 + UP * 0.62 + SIDE * m * 0.74)
        w.part = "eye"
        a, b = W.tangent_pair(d)
        for r, n, z, dom in ((78, 14, 0, TOOTH), (44, 8, 14, LIP), (10, 3, 26, TOOTH)):
            for i in range(n):
                f = math.tau * i / n
                q = a * math.cos(f) + b * math.sin(f)
                w.plate(d * (1010 + z) + q * r, d, q, (math.tau * r / n * 0.86 + 6, 18, 28), dom)
    w.part = "nostril"
    w.ring(W.unit(-G * 0.45 + UP * 0.9) * 985, W.unit(-G * 0.45 + UP * 0.9), 34, 26, 26, 8, TOOTH, face="axis")
    def way(t):
        a = 0.5 + 4.1 * t
        d = -G * math.cos(a) + W.unit(SIDE * 0.55 - UP * 0.83) * math.sin(a)
        return hold(d * (820 + 190 * t) + W.unit(SIDE * 0.83 + UP * 0.55) * (300 * math.sin(2.6 * t)), 700, 1040)
    P = [way(t) for t in np.linspace(0, 0.50, 40)]
    b = tube(w, P, [(0, 170), (0.35, 112), (0.8, 62), (1, 18)], [(0, 190), (0.35, 124), (0.8, 72), (1, 24)], 36, 46,
             lambda s, f, i, q: ("body", W.BLUE if (2 * i + q) % 9 == 0 else HIDE), lo=600, hi=1130, thick=11)
    for i in range(20):                                                    # one long low fin
        s = 0.40 + 0.029 * i
        q, o = b.at(s, 0.0, 12), b.out(s, 0.0)
        w.part = "fin"
        w.plate(hold(q + o * 34, 600, 1100), W.unit(np.cross(o, b.path(min(1, s + 0.02)) - b.path(s - 0.02))), W.unit(o), (38, 12, 60), LIP)


def build(w):
    mouth(w)
    back(w)
    B.first(w, "tooth", "eye", "nostril", "lip", "fringe", "gum", "hide", "body", "fin")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (G * 1165).tolist(), "target": at(0, 0, 0).tolist(), "fov": 122},
    "side": {"pos": at(-620, 330, 900).tolist(), "target": at(0, 20, 0).tolist(), "fov": 110},
    "behind": {"pos": at(-420, 560, -920).tolist(), "target": at(0, 0, 0).tolist(), "fov": 110},
    "teeth": {"pos": (G * 820 + SIDE * 380 - UP * 300).tolist(), "target": (UP * 160 - SIDE * 200).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "WaterHyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Horsetail", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tadpole", "Time"), ("Backswimmer", "Space"), ("Isopod", "Mass"), ("Mayfly", "Charge"))]
HIVES = []
