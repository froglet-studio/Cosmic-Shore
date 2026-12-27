"""A jumping spider that has turned round to look at you, holding the core.

It has eight eyes and two of them are enormous. It is as curious about you as you are about it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "jumpingspider"
SEED = 941
NAME = "It Saw You First"
DESCRIPTION = "A jumping spider has eight eyes, and the two in front are bigger than anything that size has a right to. It has got hold of the core and then it noticed you. Fly straight up to its face and look back, go in under its chin and round the core between its front legs, and follow the thread it has tied on behind in case it falls."
PARTS = {"nucleus": "Clawmachine", "membrane": "Webweaver", "cytoplasm": ("Cobweb", "even"), "sky": "Overgrown"}
ORIGIN = {
    "maker": "a living jumping spider and one thread",
    "today": "a creature turns towards what it wants to eat and nothing else",
    "needs": "a look: a creature that stops what it is doing and turns its face to whichever pilot is nearest, and follows with its eyes",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
EYE, FUR, BAND = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


FACE = at(0, 640, 420)
G = W.unit(at(0, -0.10, 1.0))
UP = W.unit(Y - G * (Y @ G))


def eye(w, c, look, r):
    """A dark lens with a bright rim and one spark in it."""
    a, b = W.tangent_pair(look)
    w.part = "eye"
    for e, dom, k in ((1.42, BAND, 0.34), (1.08, BAND, 0.34), (0.74, EYE, 0.36), (0.36, EYE, 0.36), (0.0, EYE, 0.40)):
        n = max(1, int(math.tau * math.sin(e) / k * 0.94))
        for i in range(n):
            f = math.tau * i / n
            d = look * math.cos(e) + (a * math.cos(f) + b * math.sin(f)) * math.sin(e)
            w.plate(c + d * r, d, W.unit(np.cross(d, a * math.sin(f) - b * math.cos(f)) if e else a), (r * k * 0.86, 46, r * k * 0.86), dom)
    w.part = "spark"
    w.plate(c + W.unit(look + UP * 0.45 - X * 0.35) * (r + 24), look, UP, (r * 0.20, 14, r * 0.20), BAND)


def head(w):
    s_ = np.cross(UP, G)
    w.part = "head"
    ball(w, FACE - G * 190, (s_, UP, G), (300, 210, 250), 300, (58, 11, 58), lambda q, d: W.BLUE if q % 13 == 0 else BAND if 0.25 < d @ UP < 0.42 and d @ G > -0.2 else FUR)
    for m in (-1, 1):
        eye(w, FACE + s_ * m * 116 + G * 50 - UP * 10, W.unit(G + s_ * m * 0.06), 106)
        eye(w, FACE + s_ * m * 262 - G * 20 + UP * 34, W.unit(G * 0.86 + s_ * m * 0.5), 58)
        eye(w, FACE + s_ * m * 276 - G * 250 + UP * 110, W.unit(s_ * m + UP * 0.4), 42)
        w.part = "brow"                                                    # a fringe over each, and a beard
        for i in range(15):
            x = -250 + 36 * i
            if m > 0:
                g = W.unit(G * 0.75 + UP * 0.55 + s_ * x * 0.0011)
                p = FACE + s_ * x + UP * (128 - 0.0010 * x * x) + G * (40 - 0.0012 * x * x)
                w.rod([hold(p + g * L, 500, 1110) for L in (10, 46, 82)], 20, 18, 34, BAND if i % 2 else FUR, normal=s_, taper=lambda t: 1.2 - 0.7 * t)
        w.part = "palp"                                                    # two short fluffy arms it drums with
        P = [FACE + s_ * m * 120 - UP * 140, FACE + s_ * m * 170 - UP * 210 + G * 130, FACE + s_ * m * 90 - UP * 330 + G * 170]
        b = tube(w, P, [(0, 40), (0.6, 60), (1, 34)], [(0, 40), (0.6, 60), (1, 34)], 8, 34, lambda s, f, i, q: ("palp", BAND if i > 2 else FUR), hi=1120)
        w.part = "fang"
        w.rod([FACE + s_ * m * 48 - UP * (150 + L) + G * (46 - 0.0014 * L * L) for L in (0, 38, 76, 114)], 74, 70, 36, EYE, normal=G, taper=lambda t: 1.1 - 0.5 * t)


def body(w):
    s_ = X
    w.part = "back"
    ball(w, at(0, 700, -90), (X, Y, Z), (250, 170, 220), 170, (58, 9, 58), lambda q, d: BAND if abs(d @ X) < 0.16 else W.BLUE if q % 11 == 0 else FUR)
    c = at(0, 560, -560)
    ball(w, c, (X, W.unit(at(0, 0.8, -0.6)), W.unit(at(0, 0.6, 0.8))), (250, 220, 300), 240, (60, 9, 60),
         lambda q, d: BAND if abs(math.sin(5.5 * (d @ Z) + 2.2 * abs(d @ X))) > 0.86 else W.BLUE if q % 11 == 0 else FUR)
    w.part = "thread"                                                      # tied on, in case
    P = [hold(p, 560, 1118) for p in B.bezier([at(0, 420, -830), at(-200, 160, -960), at(-700, -200, -760), at(-1000, -330, -240), at(-930, -480, 300)], 60)]
    w.rod(W.resample(np.array(P), 40), 34, 34, 38, EYE, normal=lambda q: q)
    # the front pair have the core. The other six stand on the wall
    for m in (-1, 1):
        L = [([at(m * 230, 640, 220), at(m * 520, 720, 330), at(m * 700, 330, 420), at(m * 590, -60, 440), at(m * 330, -350, 460), at(m * 150, -470, 480)], 84),
             ([at(m * 250, 640, 60), at(m * 560, 900, 160), at(m * 860, 640, 230), at(m * 1000, 240, 240), at(m * 1010, -60, 330)], 62),
             ([at(m * 240, 640, -80), at(m * 600, 880, -160), at(m * 930, 520, -160), at(m * 1050, 90, -120), at(m * 1010, -260, -60)], 56),
             ([at(m * 210, 620, -200), at(m * 520, 800, -420), at(m * 810, 420, -560), at(m * 880, -20, -560), at(m * 800, -420, -480)], 60)]
        for n, (P, r) in enumerate(L):
            tube(w, [hold(p, 545, 1085) for p in P], [(0, r), (0.35, r * 0.95), (0.7, r * 0.66), (1, r * 0.36)], [(0, r), (0.35, r * 0.95), (0.7, r * 0.66), (1, r * 0.36)], (27, 23, 24, 25)[n], 40,
                 lambda s, f, i, q: ("paw", EYE) if s > 0.90 else ("leg", BAND if i % 6 in (4, 5) else W.BLUE if (i * 5 + q) % 23 == 0 else FUR), lo=495, hi=1125, thick=9)


def build(w):
    head(w)
    body(w)
    B.first(w, "spark", "eye", "fang", "palp", "brow", "paw", "leg", "head", "back", "thread")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-40, 160, 1160).tolist(), "target": at(0, 130, 0).tolist(), "fov": 118},
    "face": {"pos": at(-230, 640, 1090).tolist(), "target": at(-20, 600, 380).tolist(), "fov": 88},
    "under": {"pos": at(380, -900, 620).tolist(), "target": at(0, 120, 60).tolist(), "fov": 108},
    "back": {"pos": at(-560, 760, -720).tolist(), "target": at(0, 360, -100).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Foxglove", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("PeacockSpider", "Space"), ("PeacockSpider", "Time"), ("Hopper", "Mass"), ("Ladybird", "Charge"))]
HIVES = []
