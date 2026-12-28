"""A ladybird at the moment of making up its mind, wing cases thrown open and the core where its body is.

There was a rhyme about its house. It has thought about it, and it is going to check.
"""
import math

import numpy as np

import bodies as B
from hides import ball, skin
import room
import world as W

KEY = "ladybird"
SEED = 647
NAME = "Fly Away Home"
DESCRIPTION = "A ladybird has thrown its wing cases open and is about to go. It has seven spots, and the core is where its body should be. Fly up between the cases, round behind the wings while they are still unfolding, and over its head between the feelers. The greenfly on the stem are very pleased."
PARTS = {"nucleus": "Itwentineasilyenough", "membrane": "Flowerbed", "cytoplasm": ("Lawn", "even"), "sky": "Longgrass"}
ORIGIN = {
    "maker": "a living ladybird and somebody who told it a rhyme",
    "today": "a creature's armour is always shut",
    "needs": "a lid: a creature that is a smooth hard dome until it opens, and for as long as it is open can fly and can be hurt",
}
Y = W.unit(np.array([0.04, 0.95, 0.30]))
Z = W.unit(np.array([0.10, 0.0, -0.99]) - Y * (np.array([0.10, 0.0, -0.99]) @ Y))
X = np.cross(Y, Z)
GAUZE, BODY, CASE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def cases(w):
    """Two halves of a dome, thrown up and out. The seventh spot is shared, half on each."""
    L, H = 860.0, 215.0
    spots = ((0.06, -0.95, 0.12), (0.33, 0.30, 0.115), (0.52, -0.52, 0.12), (0.76, 0.20, 0.10))
    for m in (-1, 1):
        a = math.radians(14)
        g = W.unit(X * m * math.cos(a) - Y * math.sin(a) + Z * 0.06)
        n = W.unit(Z - g * (Z @ g) + Y * 0.10)
        s_ = W.unit(np.cross(n, g)) * m                                    # toward the head
        s_ = s_ if s_ @ Y > 0 else -s_
        root = X * m * 95 + Y * 640 + Z * 170
        rows = 21
        for i in range(rows):
            t = (i + 0.5) / rows
            wd = H * math.sin(math.pi * min(1, 0.10 + 0.90 * t)) ** 0.55 * (1.10 - 0.10 * t)
            k = max(3, int(2 * wd / 38))
            for q in range(k):
                u = (q + 0.5) / k * 2 - 1
                dome = 150 * math.sqrt(max(0, 1 - u * u * 0.96)) * math.sin(math.pi * min(1, 0.12 + 0.88 * t)) ** 0.5
                p = root + g * L * t + s_ * u * wd + n * dome
                out = W.unit(n * (0.45 + dome / 150) + s_ * u * 0.9 + g * (t - 0.45) * 0.9)
                if not 470 < np.linalg.norm(p) < 1140:
                    continue
                spot = any(math.hypot((t - a_) * L / 1000, (u - b_) * wd / 1000) < c_ * 0.72 for a_, b_, c_ in spots)
                w.part = "spot" if spot else "case"
                w.plate(p, out, g, (2 * wd / k * 0.90, 20, L / rows * 0.91), W.BLUE if spot else CASE)
            for u in (-1, 1):                                              # a turned edge
                p = root + g * L * t + s_ * u * (wd + 14) + n * 8
                if 470 < np.linalg.norm(p) < 1140:
                    w.part = "edge"
                    w.plate(p, W.unit(n + s_ * u), g, (22, 24, L / rows * 0.90), CASE)


def wings(w):
    """The real ones, folded up under there until a moment ago. You can still see the creases."""
    for m in (-1, 1):
        root = X * m * 90 + Y * 540 - Z * 150
        ends = []
        for j in range(8):
            a = math.radians(9 + 5.0 * j)
            R = 1120 - 34 * j - 5 * (j - 3) ** 2
            P = [root + (X * m * math.cos(a + 0.10 * math.sin(3 * t)) - Y * math.sin(a + 0.10 * math.sin(3 * t))) * R * t - Z * (150 * math.sin(math.pi * 0.55 * t) + 40 * (1 if 0.52 < t < 0.6 else 0)) for t in np.linspace(0.06, 1, 26)]
            ends.append(P)
            Q = [p for p in P if 480 < np.linalg.norm(p) < 1130]
            if len(Q) > 1:
                w.part = "vein"
                w.rod(W.resample(np.array(Q), 44), 21, 19, 42, W.BLUE if j % 7 == 0 else GAUZE, normal=Z, taper=lambda u: 1.25 - 0.6 * u)
        for j in range(7):
            for i in range(4, 26, 2):
                a, b = ends[j][i], ends[j + 1][i]
                d = b - a
                c = (a + b) / 2
                if 490 < np.linalg.norm(c) < 1120 and np.linalg.norm(d) > 60:
                    w.part = "gauze"
                    k = max(1, int((np.linalg.norm(d) - 30) / 48))
                    for q in range(k):
                        p = a + d * ((q + 0.5) / k * 0.76 + 0.12)
                        w.plate(p, W.unit(np.cross(d, ends[j][i] - ends[j][i - 1])), d, (30, 9, np.linalg.norm(d) * 0.76 / k * 0.88), GAUZE)


def body(w):
    w.part = "abdomen"                                                     # behind the core, banded
    ball(w, at(0, -70, -270), (X, Y, Z), (440, 640, 330), 420, (50, 18, 50), lambda q, d: W.BLUE if int((d[1] + 1) * 6.5) % 3 == 0 else BODY, lambda d: d[2] < 0.12)
    w.part = "shield"
    ball(w, at(0, 730, 20), (X, Y, Z), (290, 130, 200), 190, (42, 18, 42), lambda q, d: W.BLUE if abs(d[0]) > 0.62 and d[1] > -0.25 else BODY)
    h = at(0, 905, 120)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, h + X * m * 104 + Y * 6 + Z * 50, (X, Y, Z), (42, 44, 42), 26, (28, 14, 28), GAUZE)
        w.part = "cheek"
        w.plate(h + X * m * 46 + Y * 34 + Z * 98, W.unit(Z + X * m * 0.4 + Y * 0.3), Y, (40, 16, 44), W.BLUE)
        w.part = "feeler"
        P = W.resample(np.array(B.bezier([h + X * m * 60 + Y * 62 + Z * 60, h + X * m * 150 + Y * 110 + Z * 170, hold(h + X * m * 300 + Y * 60 + Z * 260, 480, 1110)], 16)), 36)
        w.rod(P, 17, 16, 34, BODY, normal=Z)
        w.part = "club"
        ball(w, P[-1] + W.unit(P[-1] - P[-3]) * 34, (X, Y, Z), (28, 28, 28), 12, (24, 13, 24), W.BLUE)
    w.part = "head"
    ball(w, h, (X, Y, Z), (118, 74, 100), 74, (34, 16, 34), BODY)
    for m in (-1, 1):
        for j, (r, knee, foot) in enumerate(((at(m * 230, 700, 140), at(m * 440, 860, 330), at(m * 640, 720, 520)),
                                            (at(m * 430, 60, -220), at(m * 700, 10, 60), at(m * 860, -260, 330)),
                                            (at(m * 400, -330, -260), at(m * 640, -480, 0), at(m * 660, -800, 230)))):
            P = W.resample(np.array([hold(p, 480, 1120) for p in B.bezier([r, knee, foot], 24)]), 42)
            w.part = "leg"
            w.rod(P, 42, 38, 41, BODY, normal=Z, taper=lambda u: 1.2 - 0.6 * u)
            g = W.unit(P[-1] - P[-2])
            for s_ in (-1, 1):
                w.part = "hook"
                w.rod([hold(P[-1] + g * e + X * s_ * e * 0.45, 480, 1130) for e in (30, 60)], 15, 14, 30, W.BLUE, normal=Z)


def stem(w):
    """What it was standing on, and the ones who live there."""
    P = W.resample(np.array([hold(p, 640, 1060) for p in B.bezier([at(960, -380, 180), at(560, -900, 300), at(-300, -1080, 330), at(-900, -520, 200)], 80)]), 40)
    body_ = B.Body(B.path(P, 60), [(0, 44), (1, 30)], [(0, 44), (1, 30)], back=Y)
    skin(w, body_, 40, 38, 16, lambda s, f, i, q: ("stem", W.BLUE if i % 8 == 0 else GAUZE))
    for k in range(17):                                                    # greenfly, relaxing
        s = 0.06 + 0.88 * k / 16
        f = 0.9 * math.sin(k * 2.3)
        p, o = body_.at(s, f, 40), body_.out(s, f)
        z = W.unit(body_.path(min(1, s + 0.01)) - body_.path(max(0, s - 0.01))) * (1 if k % 3 else -1)
        x = np.cross(o, z)
        w.part = "greenfly"
        ball(w, p + o * 14, (x, o, z), (30, 27, 44), 24, (22, 12, 24), GAUZE)
        for m in (-1, 1):
            w.part = "feeler"
            w.rod([p + o * 30 + z * 46 + x * m * 10, p + o * 58 + z * 78 + x * m * 26, p + o * 66 + z * 112 + x * m * 46], 9, 9, 36, W.BLUE, normal=o)
    for s, m in ((0.2, 1), (0.47, -1), (0.76, 1)):                         # and a leaf or two
        c, z, up, b = body_.frame(s)
        d = W.unit(b * m * 0.8 + z * 0.5 - up * 0.3)
        x = W.unit(np.cross(up, d))
        for i in range(7):
            t = (i + 0.5) / 7
            for h_ in (-1, 1):
                wd = 74 * math.sin(math.pi * (0.12 + 0.86 * t))
                p = c + d * (60 + 300 * t) + x * h_ * (wd / 2 + 5) - up * 70 * t * t
                if 480 < np.linalg.norm(p) < 1130:
                    w.part = "leaf"
                    w.plate(p, W.unit(up + x * h_ * 0.3), d, (wd, 13, 38), GAUZE)


def build(w):
    cases(w)
    body(w)
    wings(w)
    stem(w)
    B.first(w, "spot", "cheek", "eye", "head", "case", "edge", "shield", "feeler", "club", "hook", "leg", "vein", "greenfly", "stem", "leaf", "abdomen", "gauze")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1160).tolist(), "target": at(0, 30, 0).tolist(), "fov": 110},
    "face": {"pos": at(120, 800, 1000).tolist(), "target": at(0, 800, 120).tolist(), "fov": 88},
    "behind": {"pos": at(860, -60, -740).tolist(), "target": at(-100, 200, 0).tolist(), "fov": 104},
    "stem": {"pos": at(-60, -640, 1000).tolist(), "target": at(100, -860, 300).tolist(), "fov": 98},
}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Foxglove", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ladybird", "Mass"), ("Ladybird", "Charge"), ("Lacewing", "Space"), ("Bee", "Time"))]
HIVES = []
