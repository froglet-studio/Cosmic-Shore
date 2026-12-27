"""A horseshoe crab a wave has turned over, with all its legs going, and the core where its lunch would be.

It has been the right way up for four hundred and forty million years, and then this.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "horseshoecrab"
SEED = 641
NAME = "Four Hundred Million Years and Then This"
DESCRIPTION = "A wave has turned a horseshoe crab over, and all ten legs are going. You are looking into the bowl of its shell with the core in the middle. Fly round the inside of the shell, weave through the legs, run along the leaves of the gills, and go out down the tail, which it is using as a lever."
PARTS = {"nucleus": "Hermitcrab", "membrane": "Horseshoes", "cytoplasm": ("Seabed", "streams"), "sky": "Fancorals"}
ORIGIN = {
    "maker": "a living horseshoe crab, and one wave",
    "today": "a creature that is turned over is no different from one that is not",
    "needs": "a right way up: an armoured creature that is safe from above and all soft legs from below, and that somebody could be kind enough to flip",
}
Y = W.unit(np.array([0.10, 0.97, 0.22]))
Z = W.unit(np.array([-0.97, 0.0, 0.24]) - Y * (np.array([-0.97, 0.0, 0.24]) @ Y))
X = np.cross(Y, Z)
GILL, SHELL, LEG = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def bowl(u, f):
    """The inside of the front shell. `u` 0 in the middle to 1 at the rim, `f` round it from the top."""
    wide = 900 * u
    p = X * math.sin(f) * wide * 1.02 + Y * (math.cos(f) * wide * 0.92 + 40)
    return p + Z * (-760 + 700 * u ** 3.0)


def shell(w):
    rows = 15
    for i in range(rows):
        u = 0.10 + 0.88 * (i + 0.5) / rows
        n = max(8, int(2 * math.pi * 880 * u / 56))
        for j in range(n):
            f = 2 * math.pi * (j + 0.5 * (i % 2)) / n
            if abs(abs(f - math.pi)) < 0.62 and u > 0.40:                 # the hind part is hinged on here
                continue
            p = bowl(u, f)
            if not 470 < np.linalg.norm(p) < 1140:
                continue
            du = bowl(min(1, u + 0.01), f) - bowl(u - 0.01, f)
            df = bowl(u, f + 0.01) - bowl(u, f - 0.01)
            w.part = "shell"
            w.plate(p, W.unit(np.cross(du, df)), du, (2 * math.pi * 880 * u / n * 0.88, 18, 0.88 * 900 / rows * 1.10), W.BLUE if i % 5 == 2 else SHELL)
    w.part = "rim"
    n = 78
    for j in range(n):
        f = 2 * math.pi * (j + 0.5) / n
        if abs(f - math.pi) < 0.56:
            continue
        p = bowl(1.0, f)
        w.plate(hold(p, 480, 1125), W.unit(Z * 0.7 + p), bowl(1, f + 0.01) - bowl(1, f - 0.01), (52, 40, 58), W.BLUE if j % 6 == 0 else SHELL)


def hind(w):
    """The second shell, with spines down both edges, and the book of gills laid open in it."""
    for i in range(9):
        t = (i + 0.5) / 9
        half = 400 - 210 * t
        y = -470 - 400 * t
        k = max(3, int(2 * half / 54))
        for q in range(k):
            u = (q + 0.5) / k * 2 - 1
            p = X * u * half + Y * y + Z * (-560 + 230 * u * u + 120 * t)
            if 470 < np.linalg.norm(p) < 1140:
                w.part = "hind"
                w.plate(p, W.unit(Z - X * u * 0.7), Y, (2 * half / k * 0.88, 18, 40), SHELL)
        if i % 1 == 0 and i < 8:
            for m in (-1, 1):
                r = X * m * (half + 16) + Y * y + Z * (-330 + 120 * t)
                w.part = "spine"
                w.rod([hold(r + (X * m * 0.85 - Y * 0.5 + Z * 0.15) * e, 480, 1130) for e in (6, 48, 90, 126)], 26, 22, 40, W.BLUE, normal=Z, taper=lambda v: 1.3 - 0.9 * v)
    for i in range(6):                                                     # five pages and a cover
        y = -500 - 52 * i
        half = 285 - 26 * i
        for m in (-1, 1):
            for q in range(5):
                for r in range(2):
                    u = (q + 0.5) / 5
                    p = X * m * (16 + half * u) + Y * (y - 24 * u * u) + Z * (-300 + 60 * r + 14 * i - 60 * u * u)
                    if 470 < np.linalg.norm(p) < 1130:
                        w.part = "gill"
                        w.plate(p, W.unit(Y + Z * 0.35), X, (54, 13, half / 5 * 0.88), W.BLUE if i == 0 else GILL)


def tail(w):
    """Long and three-sided. It digs in the point and heaves."""
    P = W.resample(np.array(B.bezier([at(0, -880, -330), at(30, -1010, -60), at(-60, -960, 330), at(-330, -760, 640)], 40)), 42)
    P = [hold(p, 480, 1130) for p in P]
    n = len(P)
    for i in range(n - 1):
        t = i / n
        g = W.unit(P[i + 1] - P[i])
        a, b = W.tangent_pair(g)
        w.part = "tail"
        w.ring(P[i], g, 34 * (1 - 0.75 * t) + 4, 42, 17, 5 if t < 0.6 else 3, W.BLUE if i % 5 == 4 else LEG)


def legs(w):
    """Five on each side, none of them agreeing about what to do."""
    for m in (-1, 1):
        for j in range(5):
            f = 0.42 + 0.50 * j                                            # from the top, round to the hinge
            d = X * m * math.sin(f) + Y * math.cos(f)
            t = np.cross(Z, d) * m
            wave = 0.9 * math.sin(j * 2.1 + (0 if m > 0 else 1.7))
            L = 1.0 + 0.10 * j
            P = [d * 500 - Z * 190, d * 640 * L ** 0.4 + Z * 40, d * (760 + 24 * j) + Z * 260 + t * 60 * wave, d * (640 + 40 * wave) + Z * 500 + t * 150 * wave, d * (520 + 60 * wave) + Z * 640 + t * 190 * wave]
            P = [hold(p, 520, 1080) for p in P]
            body = B.Body(B.path(B.bezier(P, 36), 28), [(0, 50), (0.5, 44), (0.85, 28), (1, 20)], [(0, 56), (0.5, 46), (0.85, 28), (1, 20)], back=Z)
            skin(w, body, 17, 40, 17, lambda s, f_, i, q: ("leg", W.BLUE if i % 5 == 4 else LEG))
            tip, g, u_, b_ = body.frame(1.0)
            for s_ in (-1, 1):
                w.part = "pincer"
                w.rod([tip + g * 8 + b_ * s_ * 14, tip + g * 48 + b_ * s_ * 30, tip + g * 92 + b_ * s_ * 12], 22, 18, 42, LEG, normal=u_)
    for m in (-1, 1):                                                      # the two small ones by the mouth
        P = [at(m * 70, 480, 130), at(m * 100, 570, 260), at(m * 40, 520, 380)]
        w.part = "leg"
        w.rod(W.resample(np.array(B.bezier(P, 14)), 34), 30, 26, 34, LEG, normal=X)
    for j in range(22):                                                    # bristles round the mouth
        f = 2 * math.pi * j / 22
        d = X * math.sin(f) + Y * math.cos(f)
        w.part = "bristle"
        w.rod([d * 500 - Z * (60 - e * 0.3) + d * e * 0.5 for e in (0, 34, 68)], 20, 15, 32, GILL, normal=Z)


def wave(w):
    """The wave that did it, on its way out again."""
    for i in range(5):
        r = 1010 + 18 * i
        n = 34
        for j in range(n):
            f = -1.15 + 2.3 * (j + 0.5) / n
            d = X * math.sin(f) + Y * math.cos(f)
            z = 60 + 95 * i + 26 * math.sin(j * 0.55 + i)
            p = d * math.sqrt(max(1, 1085 ** 2 - z * z)) * (0.985 - 0.012 * i)
            if (i * 3 + j) % 11 == 0:
                continue
            w.part = "wave"
            w.plate(p, d, np.cross(Z, d), (70, 15, 58), W.BLUE if i == 4 else GILL)


def build(w):
    shell(w)
    legs(w)
    hind(w)
    tail(w)
    wave(w)
    B.first(w, "pincer", "bristle", "leg", "gill", "tail", "spine", "rim", "shell", "hind", "wave")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 0, 1165).tolist(), "target": at(0, -20, 0).tolist(), "fov": 110},
    "legs": {"pos": at(-420, 560, 900).tolist(), "target": at(240, 200, 60).tolist(), "fov": 98},
    "gills": {"pos": at(0, -420, 1000).tolist(), "target": at(0, -560, -200).tolist(), "fov": 90},
    "inside": {"pos": at(860, 300, 160).tolist(), "target": at(-200, 460, -400).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.0},
    {"species": "Halimeda", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Diatom", "element": "Space", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("HorseshoeCrab", "Mass"), ("HorseshoeCrab", "Time"), ("Trilobite", "Space"), ("Tern", "Charge"))]
HIVES = []
