"""An ant lion at the bottom of its pit, with its jaws open round the core and an ant on its way down.

The pit is as steep as dry sand can stand. One step, and it all goes. It throws sand to help.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import Bigger, ball, skin
import room
import world as W

KEY = "antlionpit"
SEED = 829
NAME = "Do Come In"
DESCRIPTION = "An ant lion has dug a pit in dry sand, as steep as sand will stand, and is sitting at the bottom of it with its jaws open round the core. All of it is under the sand but the head. Fly round the rim, down the slope past the ant, who is not going up as fast as it is walking, and in between the jaws. It throws sand."
PARTS = {"nucleus": "Lionrock", "membrane": "Idontknowhowitstaysup", "cytoplasm": ("Foragers", "streams"), "sky": "Theycantseeme"}
ORIGIN = {
    "maker": "a living ant lion, sitting still for as long as it takes",
    "today": "a hunter goes after what it wants",
    "needs": "a pit: a hunter that never moves, and shapes the ground so that whatever crosses it slides to the middle",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SAND, JAW, ANT = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def slope(s, f):
    """The wall of the pit: s from the bottom to the rim, f round it."""
    r = 300 + 720 * s
    slip = 34 * math.sin(3 * f + 9 * s) * s
    y = -770 + 820 * s ** 1.10 + slip + (70 * math.sin(math.pi * (s - 0.9) / 0.2) if s > 0.9 else 0)
    return hold(at(r * math.sin(f), y, r * math.cos(f)), 560, 1112)


def pit(w):
    rows = 13
    for i in range(rows):
        s = (i + 0.5) / rows
        n = int(math.tau * (300 + 720 * s) / 92)
        for q in range(n):
            f = math.tau * (q + 0.5 * (i % 2)) / n
            if math.cos(f) > 0.55 and s > 0.40:
                continue                                                   # broken down on the near side
            p = slope(s, f)
            a = slope(min(1, s + 0.03), f) - slope(max(0, s - 0.03), f)
            b = slope(s, f + 0.03) - slope(s, f - 0.03)
            o = W.unit(np.cross(a, b))
            slide = math.sin(5 * f + 1.3 * math.sin(7 * s)) > 0.72         # where it has just run
            w.part = "slide" if slide else "sand"
            L = np.linalg.norm(slope(s + 0.5 / rows, f) - slope(s - 0.5 / rows, f))
            w.plate(p, o, W.unit(a), (74, 9, L * 0.84), W.BLUE if slide else SAND)
    for k in range(4):                                                     # and what it has thrown
        f0 = 2.5 + 0.55 * k
        for j in range(13):
            t = j / 12
            p = hold(at((330 + 640 * t) * math.sin(f0 + 0.12 * math.sin(j * 2.1)), -480 + 1700 * t - 1080 * t * t, (330 + 640 * t) * math.cos(f0)), 500, 1118)
            w.part = "thrown"
            w.plate(p, W.unit(p), W.unit(np.array([math.sin(j), math.cos(j * 1.7), 0.5])), (24 + 9 * (j % 3), 14, 24 + 7 * (j % 2)), SAND if j % 2 else W.BLUE)


def lion(w):
    c = at(0, -640, 470)
    g = W.unit(Y * 0.62 + Z * 0.78)
    up = W.unit(Z * -0.62 + Y * 0.78)
    w.part = "head"
    ball(w, c, (X, up, g), (236, 104, 178), 210, (42, 20, 42), lambda q, d: W.BLUE if abs(d[0]) < 0.10 or abs(abs(d[0]) - 0.52) < 0.06 else JAW, lambda d: d[2] > -0.55)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, c + X * m * 214 + g * 96, (X, up, g), (48, 48, 48), 32, (28, 14, 28), ANT)
        w.part = "feeler"
        w.rod(W.resample(np.array([hold(p, 500, 1120) for p in B.bezier([c + g * 150 + X * m * 150, c + g * 260 + X * m * 260, c + g * 290 + X * m * 400], 12)]), 34), 20, 18, 33, W.BLUE, normal=up)
        S = [at(m * 150, -500, 600), at(m * 640, -480, 560), at(m * 940, 20, 330), at(m * 720, 500, 240), at(m * 330, 590, 250)]
        b = tube(w, S, [(0, 78), (0.4, 62), (0.8, 40), (1, 9)], [(0, 70), (0.4, 56), (0.8, 36), (1, 8)], 34, 36, lambda s, f, i, q: ("jaw", W.BLUE if i % 9 == 8 else JAW), back=Z, lo=535, hi=1105, thick=18)
        for s, L in ((0.36, 170), (0.53, 210), (0.70, 170)):               # three teeth inside each
            p = b.path(s)
            z_ = b.frame(s)[1]
            d = -W.unit(p - z_ * (p @ z_))
            d = W.unit(d + z_ * 0.45)
            q = [p + d * t for t in np.arange(46, L, 34)]
            q = [x for x in q if np.linalg.norm(x) > 478]
            w.part = "tooth"
            if len(q) > 1:
                w.rod(q, 42, 38, 33, JAW, normal=Z, taper=lambda t: 1.2 - 0.85 * t)


def victim(w):
    """Going up, as far as it can tell."""
    f0, s0 = 4.55, 0.60
    p = slope(s0, f0)
    a = W.unit(slope(s0 + 0.03, f0) - slope(s0 - 0.03, f0))
    b = W.unit(slope(s0, f0 + 0.03) - slope(s0, f0 - 0.03))
    o = np.cross(a, b)
    o = o * (1 if o @ -W.unit(p) > 0 else -1)
    g = W.unit(a * 0.9 + b * 0.3)
    s_ = np.cross(o, g)
    c = p + o * 130
    w = Bigger(w, c, 1.45)
    for part, x, r, L, n in (("ant tail", -160, 74, 108, 84), ("ant waist", -38, 30, 40, 18), ("ant chest", 46, 48, 76, 48), ("ant head", 164, 62, 62, 60)):
        w.part = part
        ball(w, c + g * x, (s_, o, g), (r, r, L), n, (29, 40, 29), lambda q, d: W.BLUE if q % 8 == 0 else ANT)
    for m in (-1, 1):
        for j, x in enumerate((94, 46, -4)):
            r = c + g * x + s_ * m * 40
            e = r + s_ * m * 190 + g * (110 - 120 * j) - o * 88
            w.part = "ant leg"
            w.rod(W.resample(np.array([hold(q, 480, 1130) for q in B.bezier([r, r + s_ * m * 90 + o * 90 + g * (30 - 30 * j), e + o * 70, e], 14)]), 32), 26, 24, 31, ANT, normal=g)
        w.part = "ant feeler"
        r = c + g * 214 + s_ * m * 26
        w.rod(W.resample(np.array([hold(q, 480, 1130) for q in B.bezier([r, r + s_ * m * 70 + o * 60, r + s_ * m * 80 + g * 120 + o * 20], 10)]), 30), 14, 13, 29, W.BLUE, normal=o)


def build(w):
    lion(w)
    victim(w)
    pit(w)
    B.first(w, "eye", "tooth", "jaw", "feeler", "head", "ant head", "ant waist", "ant chest", "ant tail", "ant leg", "ant feeler", "thrown", "slide", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(150, 230, 1130).tolist(), "target": at(0, -90, 0).tolist(), "fov": 114},
    "above": {"pos": at(120, 1130, 220).tolist(), "target": at(0, -200, 0).tolist(), "fov": 112},
    "ant": {"pos": at(-160, 330, 860).tolist(), "target": at(-620, -160, 0).tolist(), "fov": 92},
    "jaws": {"pos": at(-300, -330, 1080).tolist(), "target": at(0, -420, 300).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cholla", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Ocotillo", "element": "Space", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("AntLion", "Charge"), ("Ant", "Mass"), ("Lacewing", "Space"), ("Hopper", "Time"))]
HIVES = []
