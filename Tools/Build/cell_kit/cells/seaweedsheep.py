"""Looking down on an island with a wall round it and the core in the middle, and all of the sheep on the outside of the wall.

It's not to keep them in. It's the grass that's in.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "seaweedsheep"
SEED = 1587
NAME = "They Are on the Wrong Side of the Wall"
DESCRIPTION = "It goes all the way round. It's thirteen miles, it's as high as your chest, there's no cement in it, it's only stones. And you'd look at that and you'd think, that's to keep the sheep in. It's to keep them out. They wanted the grass for the cows, so two hundred years ago they put the sheep on the beach and built a wall and went in for their tea. And there's nothing on a beach. Well, there's seaweed. So they had some of that. It turns out it's all right. They have it when the tide's out, and when it comes in they stand up by the wall and wait, so they've got their own clock, they sleep when it's high and they get up when it's low, middle of the night, it doesn't matter. They've been doing it so long they can't eat grass now, not much, it's bad for them. One of them's got up on the wall and had a look over. It's very green. It didn't know what it was looking at."
SUBJECT = "North Ronaldsay sheep eating seaweed on the shore outside the sheep dyke, a dry stone wall round the island, Orkney."
PARTS = {"nucleus": "Sixgoesforapenny", "membrane": "Viaduct", "cytoplasm": ("Drop", "even"), "sky": "Onlybit"}
ORIGIN = {
    "maker": "living sheep, and a very long wall",
    "today": "somebody who went in for their tea",
    "needs": "the top of North Ronaldsay, at low tide",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHORE, WALL, SHEEP = W.TEAMS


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


def tube_(w, P, V, part, pane, thick, look, back=Y):
    b = B.Body(B.path(P), V, V, back=back); skin(w, b, len(P), pane, thick, lambda t, f, i, q: (part, look(t, f, i, q))); return b


def leg_(w, K, V, part, C, foot=None, pane=30, thick=15):
    Q = curve(K, 500, 1090, 25); tube_(w, Q, V, part, pane, thick, lambda t, f, i, q: foot if foot is not None and t > 0.86 else W.BLUE if i % 6 == 5 else C, Z); return Q


def face_(w, c, f, k, part, C, NOSE, long=5, wide=1.0):
    """A head: a ball, a muzzle, two eyes that can be found. Gives back its own three directions."""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part + " head"; ball(w, c, (s, u, f), (100 * k * wide, 98 * k, 112 * k), int(100 * k ** 1.3), (32 * k ** 0.4, 18, 32 * k ** 0.4), lambda i, d: W.BLUE if i % 9 == 0 else C)
    w.part = part + " nose"; w.rod([hold(c + f * (112 * k + 6 + 23 * i) - u * (10 + 4 * i) * k, 474, 1140) for i in range(long)], 66 * k * wide + 6, 56 * k + 6, 22, lambda i, *_: NOSE if i == long - 1 else W.BLUE if i % 3 == 2 else C, taper=lambda t: 1.15 - 0.45 * t)
    for m in (-1, 1):
        e = c + (W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * [106 * wide, 106, 116] if False else W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * 110) * k; o = W.unit(e - c); w.part = part + " eye"; w.plate(hold(e, 474, 1145), o, u, (38 * k + 6, 22, 38 * k + 6), NOSE); w.plate(hold(e + o * 22, 474, 1145), o, u, (17, 17, 17), W.BLUE)
    return s, u


def ring(a, r, z=0.0):
    return at(r * math.cos(a), r * math.sin(a), z)


def rd(w, V, *a, **k):
    """a rod through the points that are inside the world"""
    V = [v for v in V if 484 < np.linalg.norm(v) < 1125]
    if len(V) > 1:
        w.rod(V, *a, **k)


def flier(w, c, f, n, k, col, tip, tag, flap=0.0):
    """a bird on the wing, seen flat: c its middle, f where it goes, n the side that faces you"""
    s = np.cross(n, f); P = curve([c - f * k * 0.50, c - f * k * 0.1, c + f * k * 0.35, c + f * k * 0.62], 500, 1100, max(13, k * 0.13)); tube_(w, P, [(0, k * 0.07), (0.4, k * 0.19), (0.75, k * 0.13), (1, k * 0.07)], tag, k * 0.13, 13, lambda t, g, i, q: W.BLUE if i % 4 == 3 else col, n)
    h = c + f * k * 0.74; w.part = tag + "head"; ball(w, h, (s, n, f), (k * 0.10, k * 0.10, k * 0.13), 22, (k * 0.09, 13, k * 0.09), lambda i, d: tip); w.part = tag + "bill"; rd(w, [h + f * k * (0.15 + 0.08 * i) for i in range(2)], k * 0.07, k * 0.06, k * 0.08, W.BLUE)
    for m in (-1, 1):
        for i in range(1, 8):
            t = i / 7; b = c + s * m * k * (0.12 + 0.95 * t) + f * k * (0.22 + 0.10 * math.sin(math.pi * t) - 0.26 * t * t) + n * flap * k * t; L = 3 if t < 0.8 else 2
            for j in range(L):
                p = b - f * k * 0.17 * j; w.part = tag + "wing"
                if 484 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(n - s * m * flap), f, (k * 0.125, 13, k * 0.15), W.BLUE if j == L - 1 and i % 2 else tip if t > 0.8 else col)
    for j in (-1, 0, 1):
        w.part = tag + "tail"; rd(w, [c - f * k * (0.55 + 0.11 * i) + s * j * k * (0.05 + 0.04 * i) for i in range(3)], k * 0.09, 13, k * 0.10, lambda i, *_: W.BLUE if i == 2 else col, normal=n)


def eye_(w, c, o, u, k, dark, tag="eye"):
    w.part = tag; w.plate(c, o, u, (k, 22, k), dark); w.plate(c + o * 22, o, u, (k * 0.5, 17, k * 0.5), W.BLUE)


def disc_(w, c, n, r, col, tag, m=10, th=14):
    """a flat round of two rows"""
    g = W.unit(np.cross(n, Y + X * 0.013)); h = np.cross(g, n); w.part = tag
    for rr, k in ((0.72, m), (0.28, max(4, m // 3))):
        for i in range(k):
            e = i / k * math.tau; o = g * math.cos(e) + h * math.sin(e); p = c + o * r * rr
            if 484 < np.linalg.norm(p) < 1135:
                w.plate(p, n, o, (math.tau * r * rr / k * 0.88, th, r * 0.42), col)


def sheep(w, a, r, k, way, z=40, down=True):
    f = W.unit(ring(a + math.pi / 2 * way, 1) + ring(a, 0.25)); c = ring(a, r, z); s = np.cross(Z, f); w.part = "sheep"
    P = curve([c - f * k * 0.42, c, c + f * k * 0.36], 500, 1080, k * 0.10); tube_(w, P, [(0, k * 0.20), (0.5, k * 0.29), (1, k * 0.21)], "sheep", k * 0.13, 14, lambda t, g, i, q: W.BLUE if (i + q) % 6 == 0 else SHEEP, Z)
    h = c + f * k * 0.58 + Z * k * 0.12; w.part = "head"; w.rod([h + f * k * (0.085 * i) - Z * k * 0.03 * i for i in range(5)], k * 0.20, k * 0.17, k * 0.085, lambda i, *_: W.BLUE if i == 4 else WALL, taper=lambda t: 1.15 - 0.4 * t)
    for m in (-1, 1):
        w.part = "horn"
        for i in range(8):
            e = 0.55 * i; p = h - f * k * 0.02 + s * m * k * (0.12 + 0.05 * i * 0.6) + (f * -math.cos(e) + Z * 0.6 * math.sin(e)) * k * 0.11; w.plate(p, W.unit(Z + s * m * 0.4), W.unit(f * math.sin(e) + Z * 0.6 * math.cos(e) + s * m * 0.3), (k * 0.07, 24, k * 0.065), W.BLUE if i % 3 == 2 else WALL)
        w.part = "leg"
        for x in (-0.30, 0.24):
            rd(w, [c + f * k * x + s * m * k * (0.27 + 0.055 * i) - Z * k * 0.05 * i for i in range(4)], k * 0.08, k * 0.07, k * 0.075, lambda i, *_: W.BLUE if i == 3 else WALL)
    for i in range(6):                                                     # so they had some of that
        w.part = "weed"; d = ring(1.1 * i + a, 1); rd(w, [h + f * k * 0.44 + d * k * 0.055 * (j + 1) - Z * 26 for j in range(4)], 18, 14, k * 0.055, lambda i, *_: W.BLUE if i == 3 else SHORE, normal=Z)


def island(w):
    for i in range(330):                                                   # it's the grass that's in
        a = i * W.GOLDEN; r = 440 + 150 * ((i * 0.7549) % 1); b = 2.1 * i; w.part = "grass"; p = ring(a, r, -70 + 60 * ((i * 0.5698) % 1)); w.plate(p, W.unit(ring(b, 1) + Z * 0.2), Z, (24, 11, 74), W.BLUE if i % 6 == 0 else SHORE)
    for k in range(4):                                                     # it's thirteen miles
        n = 74
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; w.part = "wall"
            for j in (-1, 1):
                w.plate(ring(a, 650 + 26 * j, -110 + 46 * k + 5 * math.sin(3.7 * i + k)), W.unit(ring(a, j)), Z, (50, 22, 42), W.BLUE if (3 * i + 5 * k) % 13 == 0 else WALL)
            if k == 3:
                w.plate(ring(a, 650, 58), Z, ring(a, 1), (44, 26, 74), W.BLUE if i % 4 == 0 else WALL)
    for k in range(5):
        r = 730 + 82 * k; n = int(math.tau * r / 104)
        for i in range(n):
            a = (i + 0.37 * k) / n * math.tau; p = ring(a, r + 14 * math.sin(5 * i), -130 - 14 * k); w.part = "shore"
            if np.linalg.norm(p) < 1106:
                w.plate(p, W.unit(Z + ring(2.3 * i, 0.25)), ring(a + 0.4 * math.sin(i), 1), (66, 16, 78), W.BLUE if (i + 2 * k) % 7 == 0 else SHORE)


def build(w):
    for q in range(6):
        sheep(w, math.radians(20 + 60 * q + 6 * math.sin(2.2 * q)), 880 + 16 * (q % 2), 420 if q % 3 else 380, 1 if q % 3 else -1)
    island(w)
    c = ring(math.radians(112), 655, 90); f = ring(math.radians(112), -1); s = np.cross(Z, f)     # one of them's got up on the wall
    P = curve([c - f * 90 + Z * 40, c + Z * 96, c + f * 70 + Z * 130], 500, 900, 24); tube_(w, P, [(0, 52), (0.5, 76), (1, 54)], "climber", 32, 15, lambda t, g, i, q: W.BLUE if (i + q) % 6 == 0 else SHEEP, Z); w.part = "climberhead"; w.rod([c + f * (108 + 22 * i) + Z * (180 - 8 * i) for i in range(5)], 56, 48, 22, lambda i, *_: W.BLUE if i == 4 else WALL, taper=lambda t: 1.1 - 0.35 * t)
    B.first(w, "climberhead", "climber", "head", "horn", "leg", "sheep", "weed", "wall", "grass", "shore")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "sheep": {"pos": at(900, 300, 720).tolist(), "target": at(760, 280, 40).tolist(), "fov": 84},
    "wall": {"pos": at(-560, -860, 520).tolist(), "target": at(-300, -500, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Tern", "Time"), ("Gull", "Charge"), ("Hare", "Space"))]
HIVES = []
