"""The front of a jawfish looking out of its hole, with the core in its mouth, because the core is all its eggs.

It can't say anything.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "jawfish"
SEED = 1433
NAME = "Mmf"
DESCRIPTION = "He's got four hundred eggs in there. He's had them in there for eight days and he hasn't had anything to eat, because how would he. It's the dads who do it. She gave them to him and went out. Every so often he leans out of his front door and spits the whole lot into the air and catches them again, all of them, so that they get turned over, and everybody watching stops breathing. He built the house himself, it's mostly gravel and he's put a good flat stone by for the roof at night. If anybody comes and asks him the way he's just got to look at them. Tonight they're going to hatch, and he'll open his mouth, and it'll be the first thing he's said for a week, and it'll be children."
SUBJECT = "A male jawfish mouthbrooding eggs in its burrow."
PARTS = {"nucleus": "Itisnotintherules", "membrane": "Beads", "cytoplasm": ("Pockets", "even"), "sky": "Lastcollection"}
ORIGIN = {
    "maker": "living jawfish, and eggs that hatch in somebody's mouth",
    "today": "somebody who can't talk because it's full of children",
    "needs": "a front door with a face in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
EYE, GRAVEL, JAWFISH = W.TEAMS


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


def face(w):
    n = 74
    for i in range(n):                                                     # lips, as wide as they go
        a = i / n * math.tau
        for q in range(8):
            b = q / 8 * math.tau; o = ring(a, 1); d = o * math.cos(b) + Z * math.sin(b); w.part = "lip"; w.plate(hold(ring(a, 520 + 16 * abs(math.sin(a)), 170) + d * 52, 474, 1130), d, ring(a + math.pi / 2, 1), (38, 15, 39), W.BLUE if i % 12 == 0 else EYE)
    for k in range(9):                                                     # the rest of his face, going back
        r = 610 + 34 * k; m = 64 + 3 * k; z = 150 - 3.4 * k * k
        for i in range(m):
            a = (i + 0.5 * (k % 2)) / m * math.tau; o = ring(a, 1); up = max(0, math.sin(a)); p = ring(a, r * (1 + 0.05 * up), z); w.part = "face"
            if math.hypot(p @ X - 330 * (1 if p @ X > 0 else -1), p @ Y - 690) < 165 or np.linalg.norm(p) > 1115 or (math.sin(a) < -0.35 and k > 5):
                continue
            w.plate(p, W.unit(Z + o * (0.12 + 0.09 * k)), o, (math.tau * r / m * 0.88, 18, 30), W.BLUE if k == 5 and i % 3 else GRAVEL if (i // 4 + k // 2) % 5 == 0 else JAWFISH)
    for m in (-1, 1):                                                      # eyes with nothing to say
        c = at(330 * m, 690, 150)
        for i, d in enumerate(W.fibonacci(150)):
            d = at(*d)
            if d @ Z > -0.25:
                g = W.unit(at(-0.10 * m, -0.18, 1)); v = d @ g; w.part = "eye"; w.plate(hold(c + d * 132, 474, 1140), d, X if abs(d @ X) < 0.9 else Y, (33, 18, 33), GRAVEL if v > 0.86 else W.BLUE if v > 0.76 else EYE if v > 0.2 else JAWFISH)
        F = at(860 * m, -60, 60)                                           # a fin each side, out flat
        for q in range(9):
            a = (-1.05 + 0.26 * q); d = at(math.cos(a) * m, math.sin(a), 0); w.part = "fin"; V = [v for v in [at(790 * m, -40, 70) + d * (30 + 24 * j) for j in range(13)] if np.linalg.norm(v) < 1120]; w.rod(V, 34, 14, 24, lambda j, *_, q=q: W.BLUE if j % 5 == 4 else EYE if q % 2 else JAWFISH, normal=Z, taper=lambda t: 0.8 + 0.7 * t)
    for i in range(17):                                                    # and a tooth or two, for the gravel
        a = math.pi * (0.12 + 0.76 * i / 16); w.part = "tooth"; w.rod([hold(ring(a, 470 - 13 * j, 230), 474, 1130) for j in range(3)], 20, 20, 15, lambda j, *_: W.BLUE if j == 2 else EYE, taper=lambda t: 1.2 - 0.7 * t)


def eggs(w):
    for q in range(11):                                                    # some of them, right at the front
        a = -math.pi * (0.16 + 0.068 * q); c = ring(a, 440 + 13 * (q % 2), 250); w.part = "egg"
        for i, d in enumerate(W.fibonacci(20)):
            w.plate(hold(c + d * 31, 474, 1130), d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (23, 13, 23), W.BLUE if i % 7 == 0 else EYE)


def door(w):
    for k in range(4):                                                     # the hole, which he's lined with stones
        n = 30 + 2 * k
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; r = 905 + 52 * k; c = ring(a, r, 20 - 95 * k); s = 34 + 13 * ((i * 0.7549 + 0.3 * k) % 1)
            if math.sin(a) > 0.55 and k < 2 or np.linalg.norm(c) > 1060:
                continue
            w.part = "stone"
            for j, d in enumerate(W.fibonacci(16)):
                w.plate(c + d * s, d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (s * 0.95, 15, s * 0.95), W.BLUE if i % 9 == 0 else GRAVEL)
    for i in range(170):
        a = i * W.GOLDEN; r = 960 * math.sqrt((i + 0.5) / 170); c = ring(a, r, -560 - 0.0002 * r * r); w.part = "sand"
        if np.linalg.norm(c) < 1105:
            w.plate(c, W.unit(Z + ring(2.1 * i, 0.15)), ring(1.7 * i, 1), (96, 15, 84), W.BLUE if i % 8 == 0 else GRAVEL)


def build(w):
    face(w)
    eggs(w)
    door(w)
    B.first(w, "eye", "tooth", "egg", "lip", "face", "fin", "stone", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "eye": {"pos": at(420, 740, 900).tolist(), "target": at(330, 680, 120).tolist(), "fov": 72},
    "chin": {"pos": at(120, -520, 980).tolist(), "target": at(0, -420, 180).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Anemone", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Squid", "Time"), ("Crab", "Charge"), ("Krill", "Space"))]
HIVES = []
