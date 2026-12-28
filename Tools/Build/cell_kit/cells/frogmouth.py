"""A family of frogmouths pretending to be a branch, with the core sitting in the middle, pretending as well.

One of them has an eye open.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "frogmouth"
SEED = 1207
NAME = "Nobody Here but Us Branches"
DESCRIPTION = "In the daytime a frogmouth shuts its eyes, points its beak at the sky and goes stiff, and after that it is a broken branch and nobody can prove otherwise. There are two of them here and a small one, and somebody round who has just joined and is doing its best. Do not laugh. Come in along the bough, go under the core and up between the round one and the bird on the left, over the tip of its beak, and down past the little one, who is peeping."
PARTS = {"nucleus": "Saysonesize", "membrane": "Nearlyhadit", "cytoplasm": ("Lilypond", "even"), "sky": "Lastcollection"}
ORIGIN = {
    "maker": "a living bough with a family of frogmouths on it",
    "today": "a creature hides behind things",
    "needs": "a creature that is safe only while it keeps perfectly still",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MOSS, BIRD, BARK = W.TEAMS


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


def bird(w, b, k, m, peep):
    """Stiff as a post. `b` is where it stands, `k` its size, `m` its side."""
    A = W.unit(at(-0.20 * m, 1, 0.10)); S = W.unit(np.cross(A, Z)); F = W.unit(np.cross(S, A)) * 1.0
    P = [hold(b + A * (y * k) + F * (z * k), 480, 1125) for y, z in ((-300, -70), (-150, -40), (20, 0), (200, 10), (380, 0), (540, -10))]
    P = W.resample(P, 40)
    r = [(0, 62 * k), (0.25, 130 * k), (0.55, 178 * k), (0.8, 160 * k), (1, 128 * k)]

    def coat(s, f, i, q):
        if s < 0.24:
            return "tail", W.BLUE if i % 3 == 2 else BIRD
        streak = math.sin(9 * f + 0.5 * math.sin(6 * s)) > 0.80
        return "body", BARK if streak and s < 0.92 else W.BLUE if i % 6 == 5 else BIRD
    skin(w, B.Body(B.path(P), r, r, back=-F), len(P), 40 * k + 6, 20, coat)
    h = b + A * 600 * k + F * 20 * k
    G = W.unit(A * 0.80 + F * 0.60)                                        # where the beak points
    V = W.unit(np.cross(G, S)); V = V if V @ A > 0 else -V
    ok = lambda rad, o: lambda d: 480 < np.linalg.norm(o + S * d[0] * rad[0] + V * d[1] * rad[1] + G * d[2] * rad[2]) < 1128
    rad = (182 * k, 142 * k, 165 * k)
    w.part = "head"
    ball(w, h, (S, V, G), rad, int(210 * k), (42 * k, 22, 42 * k), lambda q, d: W.BLUE if q % 9 == 0 else BIRD, keep=ok(rad, h))
    for j in range(6):                                                     # a very wide beak, with a hook
        wd = (300, 288, 252, 200, 130, 58)[j] * k
        for v in (1, -1):
            n = max(1, int(wd / 64))
            for q in range(n):
                x = (q + 0.5) / n - 0.5
                w.part = "beak"
                w.plate(hold(h + G * (150 + 36 * j) * k + S * x * wd + V * v * (30 - 3 * j) * k, 480, 1134), V * v, G, (wd / n * 0.9, 24, 33 * k), W.BLUE if v > 0 and j == 0 else BARK)
    for q in range(-3, 4):                                                 # whiskers over the beak
        g = W.unit(G * 0.8 + V * 0.75 + S * 0.22 * q)
        w.part = "bristle"
        w.rod([hold(h + G * 130 * k + V * 80 * k + S * q * 34 * k + g * 34 * i * k, 480, 1134) for i in range(1, 6)], 16, 16, 32, BIRD)
    for t in (-1, 1):
        n_ = W.unit(S * t * 0.62 + F * 0.80); e = h + S * t * 118 * k + F * 122 * k + A * 6 * k
        w.part = "eye"
        if peep == t:                                                      # the one that is looking
            for q in range(10):
                a = q / 10 * math.tau; o = W.unit(np.cross(n_, A)) * math.cos(a) + A * math.sin(a)
                w.plate(hold(e + n_ * 34 * k + o * 62 * k, 480, 1134), n_, o, (34 * k, 30, 34 * k), BARK)
            w.plate(hold(e + n_ * 44 * k, 480, 1134), n_, A, (66 * k, 30, 66 * k), W.BLUE)
        else:
            u = W.unit(np.cross(n_, A))
            for q in range(-2, 3):
                w.plate(hold(e + n_ * 38 * k + u * q * 32 * k - A * (12 - 5 * q * q) * k, 480, 1134), n_, u, (24, 28, 30 * k), BARK)
    for t in (-1, 1):                                                      # toes over the bough
        for e in range(3):
            w.part = "toe"
            w.rod([hold(b + S * (t * 74 + (e - 1) * 34) * k + F * (150 + 26 * math.sin(j * 0.8)) * k + A * (6 - 34 * j) * k, 480, 1130) for j in range(4)], 25, 24, 30, W.BLUE)


def bough(w):
    P = curve([at(-1080, -300, 60), at(-740, -470, 30), at(-280, -600, 40), at(200, -610, 60), at(660, -500, 20), at(1060, -250, -60)], 560, 1130, 40)
    r = [(0, 112), (0.5, 92), (1, 66)]
    skin(w, B.Body(B.path(P), r, r, back=Y), len(P), 48, 26, lambda s, f, i, q: ("bough", W.BLUE if i % 7 == 6 else MOSS if abs(f) < 0.7 and (i * 5 + q * 3) % 7 < 3 else BARK))
    for q, (s, g, n) in enumerate(((0.16, at(-0.3, -1, 0.5), 7), (0.63, at(0.02, 0.04, 1), 13), (0.44, at(0.35, -1, -0.5), 8), (0.70, at(0.1, -1, 0.7), 7), (0.93, at(0.5, 0.7, -0.4), 9), (0.05, at(-0.1, 0.9, -0.6), 11))):
        p = P[int(s * (len(P) - 1))]; g = W.unit(g); Q = []                # broken stubs, which is the whole idea
        for i in range(n):
            Q.append(hold(p + g * (90 + 40 * i), 480, 1125))
        w.part = "stub"
        skin(w, B.Body(B.path(W.resample(Q, 38)), [(0, 50), (1, 34)], [(0, 50), (1, 34)], back=W.unit(at(0.3, 0.2, 1))), max(3, n - 1), 40, 22, lambda s, f, i, q_: ("stub", W.BLUE if i == 1 else BARK))
        t = Q[-1]
        for j in range(5):
            a = j / 5 * math.tau; u = W.unit(np.cross(g, Z)); v = np.cross(g, u); o = u * math.cos(a) + v * math.sin(a)
            w.part = "splinter"
            w.plate(hold(t + o * 30 + g * (34 + 12 * (j % 3)), 480, 1132), o, g, (22, 22, 60), BARK)


def leaves(w):
    """Long gum leaves hanging down behind, so that the light comes through."""
    for q in range(120):
        a = q * W.GOLDEN; r = 0.86 * math.sqrt((q * 0.7549) % 1)
        d = at(math.cos(a) * r, math.sqrt(1 - r * r), math.sin(a) * r)
        if d @ Z > 0.45:
            continue
        g = W.unit(at(0.35 * math.sin(q * 1.9), -1, 0.35 * math.cos(q * 2.3))); n = W.unit(np.cross(g, at(math.cos(q), 0, math.sin(q)))); p = d * 1095
        for j in range(5):
            w.part = "leaf"
            w.plate(p + g * 44 * j, n, g, ((24, 44, 52, 42, 24)[j], 24, 40), W.BLUE if j == 0 else MOSS)
    for q, d in enumerate(W.fibonacci(1900)):
        if d @ Y > -0.80 + 0.04 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "floor"
        w.plate(d * (1106 + 11 * math.sin(9 * (d @ X))), -d, W.unit(np.cross(d, X)), (62, 36, 62), W.BLUE if q % 6 == 0 else MOSS)


def build(w):
    bird(w, at(-690, -330, 60), 1.0, -1, 0)
    bird(w, at(690, -330, 30), 0.94, 1, 0)
    bird(w, at(300, -560, 560), 0.56, 1, -1)
    bough(w)
    leaves(w)
    B.first(w, "eye", "bristle", "beak", "toe", "head", "body", "tail", "bough", "stub", "splinter", "leaf", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-330, 560, 960).tolist(), "target": at(-640, 360, 60).tolist(), "fov": 100},
    "little": {"pos": at(60, -330, 1100).tolist(), "target": at(300, -330, 540).tolist(), "fov": 92},
    "behind": {"pos": at(560, 360, -960).tolist(), "target": at(0, 0, 0).tolist(), "fov": 114},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Ladybird", "Charge"), ("Nightjar", "Time"), ("Flittermouse", "Space"))]
HIVES = []
