"""A barnacle gosling one day old, on its way down a cliff, with the core falling beside it and its parents at the top and the bottom.

There is nothing to eat up there. It has been explained.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "gosling"
SEED = 1219
NAME = "The First Step Is a Hundred Metres"
DESCRIPTION = "They nest at the top of a cliff because of the foxes, and geese eat grass, and all the grass is at the bottom. So on the second morning the mother flies down and calls, and they come. They cannot fly. They are about as heavy as an egg and mostly fluff, and they spread their feet and stick out their two silly wings, and they bounce. Come over the edge past the one who has not made up its mind, fall with the others round the core, go under the big feet, and pull out just above the grass."
PARTS = {"nucleus": "Smallbucket", "membrane": "Seacliff", "cytoplasm": ("Rockpool", "even"), "sky": "Lighthouses"}
ORIGIN = {
    "maker": "living geese on a sea cliff",
    "today": "a creature learns to fly before it leaves the nest",
    "needs": "a creature that jumps first and learns to fly a good deal later",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, ROCK, DOWN = W.TEAMS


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


def chick(w, c, k, F, U, open_, look=0.0):
    """A ball of down with feet. `open_` is how far out the wings are."""
    F = W.unit(F); U = W.unit(U - F * (U @ F)); S = np.cross(U, F); part = "chick" if k > 0.6 else "small chick"
    ok = lambda o, rad: lambda d: 480 < np.linalg.norm(o + S * d[0] * rad[0] + U * d[1] * rad[1] + F * d[2] * rad[2]) < 1130
    pane = max(26, 40 * k ** 0.5)

    def lump(o, rad, dom, name):
        n = int(4 * math.pi * ((rad[0] * rad[1] + rad[1] * rad[2] + rad[0] * rad[2]) / 3) / (pane * pane * 1.25)); w.part = name
        ball(w, o, (S, U, F), rad, max(8, n), (pane, max(20, 24 * k), pane), dom, keep=ok(o, rad))
    lump(c, (190 * k, 176 * k, 232 * k), lambda q, d: W.BLUE if q % 9 == 0 else ROCK if d[1] > 0.80 else DOWN, part)
    h = c + F * 236 * k + U * 150 * k; G = W.unit(F + S * look); T = np.cross(U, G)
    lump(h, (122 * k, 118 * k, 128 * k), lambda q, d: W.BLUE if q % 9 == 0 else ROCK if d[1] > 0.84 else DOWN, part + " head")
    for j in range(3):
        w.part = "bill"
        w.plate(hold(h + G * (136 + 30 * j) * k - U * (14 + 5 * j) * k, 480, 1134), U, G, ((92 - 22 * j) * k, 42 * k, 30 * k), ROCK)
    for m in (-1, 1):
        n_ = W.unit(T * m * 0.80 + G * 0.60 + U * 0.15); w.part = "eye"
        w.plate(hold(h + n_ * 142 * k + U * 18 * k, 480, 1134), n_, U, (76 * k, 26, 76 * k), ROCK)
        w.plate(hold(h + n_ * (142 * k + 28) + U * 18 * k, 480, 1134), n_, U, (36 * k, 24, 36 * k), W.BLUE)
        g = W.unit(S * m + U * 0.35 * open_ - F * 0.25)                     # two silly wings
        for j in range(4):
            w.part = "stub"
            w.plate(hold(c + S * m * 170 * k + U * 44 * k + F * 40 * k + g * (24 + 46 * j) * k * (0.35 + 0.65 * open_), 480, 1130), W.unit(np.cross(g, F)), g, ((130, 150, 118, 66)[j] * k, 26, 42 * k), W.BLUE if j == 0 else DOWN)
        a = c - U * 150 * k - F * 40 * k + F * 90 * k + S * m * 100 * k; g = W.unit(-U * 0.45 + S * m * 0.75 + F * 0.65)     # and two enormous feet
        w.part = "leg"
        w.rod([hold(a + g * (24 + 30 * j) * k, 480, 1130) for j in range(3)], 34 * k, 32 * k, 28 * k, ROCK)
        f = a + g * 110 * k
        for e in (-1, 0, 1):
            d = W.unit(-U * 0.55 + S * (m * 0.55 + e * 0.85) + F * 0.45 + U * abs(e) * 0.2)
            for j in range(3):
                w.part = "foot"
                w.plate(hold(f + d * (46 + 36 * j) * k, 480, 1130), W.unit(F + U * 0.3), d, ((34 + 20 * j) * k, 24, 32 * k), W.BLUE if j == 2 else ROCK)


def cliff(w):
    """A wall of rock down one side, in ledges, with the edge of the world at the top."""
    for i in range(50):
        y = 900 - 38 * i
        for q in range(34):
            a = -2.55 + 1.75 * q / 33; k = math.sin(0.55 * i + 2.0 * math.sin(3 * a)) ; R = 900 + 60 * k + 36 * math.sin(7 * a)
            p = at(R * math.sin(a), y, R * math.cos(a) * 0.9)
            if not 560 < np.linalg.norm(p) < 1124 or (i + 2 * (q // 3)) % 9 == 0:
                continue
            o = W.unit(at(math.sin(a), 0, math.cos(a))); w.part = "cliff"
            w.plate(p, W.unit(-o + Y * 0.4 * k), Y, (46, 22, 35), W.BLUE if k > 0.90 else GRASS if k > 0.70 and i % 2 else ROCK)


def goose(w, c, F, k):
    """A parent, neck out, calling."""
    F = W.unit(F); S = W.unit(np.cross(Y, F)); w.part = "goose"
    rad = (110 * k, 105 * k, 190 * k)
    ball(w, c, (S, Y, F), rad, int(120 * k), (44, 22, 44), lambda q, d: W.BLUE if q % 5 == 0 else ROCK if d[1] > -0.1 else DOWN, keep=lambda d: np.linalg.norm(c + S * d[0] * rad[0] + Y * d[1] * rad[1] + F * d[2] * rad[2]) < 1126)
    P = [hold(c + F * (140 + 34 * j) * k + Y * (60 + 46 * j - 3 * j * j) * k, 480, 1120) for j in range(6)]
    skin(w, B.Body(B.path(P), [(0, 62 * k), (1, 38 * k)], [(0, 62 * k), (1, 38 * k)], back=Y), 7, 34, 22, lambda s, f, i, q: ("neck", W.BLUE if i == 3 else ROCK))
    h = P[-1] + F * 40 * k; w.part = "goose head"
    ball(w, h, (S, Y, F), (48 * k, 46 * k, 62 * k), 30, (30, 22, 30), lambda q, d: DOWN if abs(d[0]) > 0.5 else ROCK, keep=lambda d: np.linalg.norm(h + S * d[0] * 48 * k + Y * d[1] * 46 * k + F * d[2] * 62 * k) < 1130)
    for v in (-1, 1):
        for j in range(2):
            w.part = "goose bill"
            w.plate(hold(h + F * (74 + 26 * j) * k + Y * v * (12 + 9 * j) * k, 480, 1134), Y * v, F, (30 - 8 * j, 22, 25), ROCK)


def ground(w):
    for q, d in enumerate(W.fibonacci(2500)):
        if d @ Y > -0.76 + 0.03 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "grass"
        w.plate(d * (1104 + 11 * math.sin(9 * (d @ X))), -d, W.unit(np.cross(d, X)), (58, 36, 58), W.BLUE if q % 6 == 0 else GRASS)
    for q in range(60):
        a = q * W.GOLDEN; r = 0.56 * math.sqrt((q * 0.7549) % 1); d = at(math.cos(a) * r, -math.sqrt(1 - r * r), math.sin(a) * r)
        w.part = "tuft"
        for e in (-1, 1):
            w.rod([hold(d * 1062 + W.unit(at(0.35 * e, 1, 0.2 * math.sin(q))) * 32 * j, 600, 1130) for j in range(3)], 22, 20, 30, lambda j, *_: W.BLUE if j == 0 else GRASS)


def build(w):
    chick(w, at(170, 610, 190), 1.28, at(-0.20, -0.30, 0.93), at(-0.10, 0.90, 0.36), 1.0, 0.0)
    chick(w, at(560, -260, 380), 0.55, at(-0.30, -0.62, 0.65), at(0.3, 0.7, 0.5), 1.0)
    chick(w, at(120, -640, -60), 0.50, at(0.5, -0.35, 0.8), at(0.1, 0.95, 0.35), 0.9)
    chick(w, at(-560, 720, 10), 0.50, at(0.75, -0.35, 0.55), Y, 0.1)
    goose(w, at(-420, -790, 300), at(0.75, 0.0, 0.50), 0.95)
    cliff(w)
    ground(w)
    B.first(w, "eye", "bill", "foot", "leg", "stub", "chick head", "small chick head", "goose bill", "goose head", "neck", "chick", "small chick", "goose", "tuft", "grass", "cliff")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "chick": {"pos": at(-60, 340, 1080).tolist(), "target": at(300, 560, 260).tolist(), "fov": 96},
    "edge": {"pos": at(60, 560, 980).tolist(), "target": at(-520, 640, 0).tolist(), "fov": 104},
    "below": {"pos": at(260, -300, 1000).tolist(), "target": at(200, 240, 60).tolist(), "fov": 112},
}
FLORA = [
    {"species": "CottonGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Goose", "Mass"), ("Ladybird", "Charge"), ("Gull", "Time"), ("Fox", "Space"))]
HIVES = []
