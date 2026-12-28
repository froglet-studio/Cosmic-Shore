"""A pterosaur as tall as a giraffe, walking over the core on the knuckles of its wings.

It could fly as well. It did not see why that should be anybody's first question.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pterosaur"
SEED = 1039
NAME = "It Could Also Fly"
DESCRIPTION = "The largest thing that ever flew spent a good deal of its time walking about. It folded its wings up behind it like two umbrellas and went on all fours, looking for something small enough to swallow. The core is just under it. Fly between its legs, round the core, up between the folded wings, and along the bill to the very end."
PARTS = {"nucleus": "Pterosaurs", "membrane": "Dinosaurs", "cytoplasm": ("Longago", "layers"), "sky": "Longnecks"}
ORIGIN = {
    "maker": "a living pterosaur, and ferns from the same week",
    "today": "what flies does not walk, and what walks does not fly",
    "needs": "a second way to go: a creature that folds its wings and walks when the ground is worth looking at, and has to stop and unfold before it can leave",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HIDE, WING, HORN = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def limb(w, part, pts, w0, w1, dom, pane=38):
    P = [hold(p, 500, 1130) for p in pts]
    L = sum(np.linalg.norm(b - a) for a, b in zip(P[:-1], P[1:]))
    return tube(w, P, [(0, w0), (1, w1)], [(0, w0), (1, w1)], max(4, int(L / 42)), pane, lambda s, f, i, q: (part, W.BLUE if (3 * i + q) % 11 == 0 else dom), back=Z, lo=500, hi=1130, thick=9)


def beast(w):
    sh, hip = at(190, 700, 130), at(-330, 620, 60)
    b = tube(w, (at(-430, 570, 50), at(-250, 680, 70), at(20, 740, 100), at(230, 760, 140)), [(0, 46), (0.4, 108), (0.8, 124), (1, 72)], [(0, 46), (0.4, 112), (0.8, 132), (1, 76)], 15, 42,
             lambda s, f, i, q: ("body", W.BLUE if (3 * i + q) % 12 == 0 else HIDE), lo=560, hi=1125, thick=16)
    # a very long neck, and more head than anybody needs
    N = (at(230, 760, 140), at(400, 900, 200), at(560, 900, 270), at(590, 780, 340))
    tube(w, N, [(0, 72), (0.5, 48), (1, 46)], [(0, 76), (0.5, 50), (1, 48)], 14, 34, lambda s, f, i, q: ("neck", W.BLUE if i % 4 == 0 else HIDE), back=Y, lo=520, hi=1130, thick=16)
    h = at(610, 730, 390)
    g = W.unit(at(0.42, -0.82, 0.40))
    o = W.unit(at(0.85, 0.55, 0.0) - g * (at(0.85, 0.55, 0.0) @ g))
    s_ = np.cross(o, g)
    w.part = "head"
    ball(w, h, (s_, o, g), (84, 92, 112), 90, (33, 18, 33), HIDE)
    for m, dn in ((1, 0.0), (-1, 0.05)):                                   # the bill
        w.part = "bill"
        for x in (-1, 0, 1):
            w.rod([hold(h + g * L + o * m * (36 - 0.055 * (L - 90)) - o * dn * (L - 90) + s_ * x * (38 - 0.060 * (L - 90)), 470, 1130) for L in range(96, 600, 42)], 38, 32, 39, HORN, normal=s_, taper=lambda t: 1.2 - 0.75 * t)
    for i in range(8):                                                     # the crest
        for j in range(3):
            w.part = "crest"
            d = W.unit(o * 0.75 - g * (0.15 + 0.12 * j))
            w.plate(hold(h + o * 112 + g * (110 - 44 * i) + d * (24 + 50 * j), 500, 1130), s_, d, (39, 34, 45), HORN if (i + j) % 4 else W.BLUE)
    for m in (-1, 1):
        w.part = "eye"
        e = h + s_ * m * 88 + g * 16 + o * 14
        w.ring(e, s_ * m, 40, 26, 40, 10, HORN, face="axis")
        w.plate(e + s_ * m * 5, s_ * m, g, (26, 24, 26), W.BLUE)
    for m, foot, knee, wr in ((1, at(420, -560, 560), at(330, 330, 480), at(400, -480, 540)), (-1, at(80, -760, -330), at(250, 330, -330), at(110, -640, -330))):
        r = sh + Z * m * 110
        limb(w, "arm", (r, (r + knee) / 2 + Z * m * 40, knee), 66, 50, HIDE)
        limb(w, "arm", (knee, (knee + wr) / 2 + X * 40, wr), 46, 38, HIDE)
        for i in range(3):                                                 # three small fingers on the ground
            d = W.unit(at(0.5 - 0.45 * i, -0.55, 0.35 * m))
            w.part = "claw"
            w.rod([hold(wr + d * L, 500, 1130) for L in (40, 76, 112, 140)], 25, 22, 32, HORN, normal=Z, taper=lambda t: 1.2 - 0.6 * t)
        # and one enormous one, folded up behind: the wing
        tip = at(-300 if m > 0 else -480, 815 if m > 0 else 740, 330 * m)
        F = [hold(p, 520, 1130) for p in (wr, wr * 0.55 + tip * 0.45 + at(120, 150, 120 * m), tip)]
        R = W.resample(np.array(B.bezier(F, 40)), 46)
        n = len(R)
        w.part = "spar"
        w.rod(R, 50, 50, 42, WING, normal=Z, taper=lambda t: 1.25 - 0.8 * t)
        el = [knee * (1 - t) + (sh * 0.4 + hip * 0.6 + Z * m * 120) * t for t in np.linspace(0, 1, n)]
        for i in range(1, n - 1):                                          # the skin between it and the arm, in folds
            for j in range(1, 6):
                t = j / 6.0
                p = R[i] * (1 - t) + el[i] * t + Z * m * 26 * math.sin(math.pi * t) * (-1) ** j
                e = el[i] - R[i]
                L = np.linalg.norm(e)
                if L < 110 or not 560 < np.linalg.norm(p) < 1125:
                    continue
                g_ = W.unit(R[i + 1] - R[i - 1])
                e = W.unit(e)
                w.part = "skin"
                w.plate(p, W.unit(np.cross(g_, e) + g_ * 0.2 * (-1) ** j), e, (40, 20, L / 6 * 0.80), WING if j % 5 else W.BLUE)
    for m, knee, ank in ((1, at(-330, 330, 500), at(-560, -400, 470)), (-1, at(-560, 300, -240), at(-430, -640, -330))):
        r = hip + Z * m * 80
        limb(w, "leg", (r, (r + knee) / 2 + X * 30, knee), 74, 46, HIDE)
        limb(w, "leg", (knee, (knee + ank) / 2 - X * 40, ank), 44, 32, HIDE)
        for i in range(4):
            d = W.unit(at(0.75, -0.42, 0.28 * (i - 1.5)))
            w.part = "claw"
            w.rod([hold(ank + d * L, 500, 1130) for L in (30, 66, 102, 134)], 24, 21, 32, HORN, normal=Y, taper=lambda t: 1.2 - 0.6 * t)


def ground(w):
    """Its own tracks, and the ground they are in."""
    tracks = [at(-300, -900, 300), at(150, -940, 200), at(-620, -720, 60), at(560, -760, 60), at(-60, -930, -250), at(330, -860, -330)]
    for q, d in enumerate(W.fibonacci(560)):
        if d @ Y > -0.52:
            continue
        p = d * (985 + 16 * math.sin(9 * (d @ X)) * math.sin(8 * (d @ Z)))
        if min(np.linalg.norm(p - W.unit(t) * 985) for t in tracks) < 66:
            continue
        w.part = "ground"
        w.plate(p, -d, W.unit(np.cross(d, X)), (84, 14, 66), W.BLUE if q % 6 == 0 else HORN if q % 6 == 3 else WING)


def build(w):
    beast(w)
    ground(w)
    B.first(w, "eye", "bill", "crest", "head", "claw", "neck", "arm", "leg", "spar", "body", "skin", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 80, 1165).tolist(), "target": at(0, 60, 0).tolist(), "fov": 120},
    "face": {"pos": at(360, 620, 1000).tolist(), "target": at(420, 520, 260).tolist(), "fov": 98},
    "under": {"pos": at(-160, -420, 860).tolist(), "target": at(20, 240, 0).tolist(), "fov": 108},
    "behind": {"pos": at(-880, 420, -460).tolist(), "target": at(40, 160, 40).tolist(), "fov": 108},
}
FLORA = [
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Horsetail", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Cycad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Pterosaur", "Space"), ("Dragonfly", "Charge"), ("Lantern", "Time"), ("Triceratops", "Mass"))]
HIVES = []
