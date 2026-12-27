"""A line of people holding one long rope right round the core, high up, with ribbons on, and seven vicunas running round inside it.

They only want a haircut.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "vicunachaccu"
SEED = 1561
NAME = "Everybody Hold On to the Rope"
DESCRIPTION = "You want about two hundred people. You start at the bottom of the mountain before it's light and you get a rope that's a mile long, with ribbons tied on, and everybody takes a bit, and you walk. That's all it is. You walk up, and you keep in line, and you shout a bit, and they go up ahead of you, they're like deer with better coats. And you come round in a ring and it gets smaller, and there's somebody's gran on that side and the schoolteacher on this side, and there they are in the middle. They used to shoot them. There were six thousand left. And now they get one haircut every two years, off the back, and somebody says thank you, and everybody lets go of the rope. They run off up the hill. They look a bit thin. It's the softest thing there is, and it was the king's, nobody else could wear it, and there's enough there for about half a sock."
SUBJECT = "vicuna chaccu, human chain with a rope and ribbons herding wild vicunas for shearing, Andes, Peru"
PARTS = {"nucleus": "Ropebridge", "membrane": "Weddingday", "cytoplasm": ("Raceday", "even"), "sky": "Highwire"}
ORIGIN = {
    "maker": "living vicunas, and a very long rope",
    "today": "everybody in the village, and somebody's gran",
    "needs": "four thousand metres up in Peru, in June",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, PEOPLE, VICUNA = W.TEAMS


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


def vicuna(w, a, r, k, q):
    P = curve([ring(a - 0.17 * k, r, 40), ring(a, r + 6, 60), ring(a + 0.15 * k, r, 60)], 520, 860, 17); g = 24 * math.sin(2 * q); tube_(w, P, [(0, 52 * k), (0.4, 78 * k), (1, 56 * k)], "vicuna", 25, 13, lambda t, f, i, q1: W.BLUE if i % 5 == 4 else VICUNA, Z)
    N = curve([ring(a + 0.15 * k, r, 70), ring(a + 0.21 * k, r - 14, 150 * k), ring(a + 0.25 * k, r - 6, 250 * k)], 520, 900, 17); tube_(w, N, [(0, 46 * k), (1, 34 * k)], "neck", 20, 13, lambda t, f, i, q1: W.BLUE if i % 5 == 4 else VICUNA, X)
    f = ring(a + math.pi / 2, 1); s = ring(a, 1); h = N[-1] + f * 16 + Z * 14; w.part = "head"; ball(w, h, (s, Z, f), (46 * k, 44 * k, 58 * k), 44, (24, 14, 24), lambda i, d: W.BLUE if i % 9 == 0 else VICUNA); w.rod([h + f * (56 + 17 * i) * k - Z * 7 * i for i in range(3)], 40 * k, 34 * k, 17 * k, lambda i, *_: W.BLUE if i == 2 else VICUNA)
    for m in (-1, 1):
        w.part = "ear"; w.rod([h + s * m * (26 + 6 * i) + Z * (44 + 17 * i) - f * 8 * i for i in range(3)], 24, 14, 17, VICUNA, normal=f); w.part = "eye"; w.plate(h + s * m * 54 * k + f * 14, s * m, f, (20, 16, 24), W.BLUE)
        for e, sw in ((0.14, 0.17), (-0.14, -0.17)):                       # they're like deer
            V = [ring(a + e * k + sw * k * (0.5 + 0.5 * m * math.sin(q)) * i / 7, r + m * 38, 30 - 24 * i) for i in range(8)]; w.part = "leg"; w.rod([v for v in V if np.linalg.norm(v) > 500], 30, 28, 26, lambda i, *_: W.BLUE if i > 5 else VICUNA, taper=lambda t: 1.4 - 0.6 * t)
    w.part = "bib"; w.rod([ring(a + 0.17 * k, r, 60 - 22 * i) + f * (44 - 4 * i) for i in range(3)], 52, 20, 22, W.BLUE, normal=f)


def person(w, a, r, q):
    b = ring(a, r, -150); i_ = -ring(a, 1); s = ring(a + math.pi / 2, 1); hat = q % 3
    w.part = "person"
    for j in range(9):                                                     # skirts and a poncho
        z = 24 * j; rr = 70 - 5.0 * j if q % 2 else (40 + 5 * j if j < 7 else 60)
        for i in range(10):
            e = i / 10 * math.tau; o = i_ * math.cos(e) + s * math.sin(e); p = b + Z * z + o * rr
            if 700 < np.linalg.norm(p) < 1112:
                w.plate(p, o, Z, (math.tau * rr / 10 * 0.86, 13, 21), W.BLUE if j in (3, 6) else PEOPLE)
    h = b + Z * 262; w.part = "face"; ball(w, h, (s, Z, i_), (36, 40, 36), 34, (23, 14, 23), lambda i, d: VICUNA)
    for i in range(12):
        e = i / 12 * math.tau; o = i_ * math.cos(e) + s * math.sin(e); w.part = "hat"; p = h + Z * 34 + o * 56
        if np.linalg.norm(p) < 1118:
            w.plate(p, Z, o, (30, 14, 30), PEOPLE if hat else W.BLUE); w.plate(h + Z * 56 + o * 28, W.unit(o + Z * 0.5), Z, (16, 14, 30), PEOPLE if hat else W.BLUE)
    for m in (-1, 1):
        w.part = "arm"; w.rod([b + Z * (190 - 9 * i) + s * m * (52 + 19 * i) + i_ * 7 * i for i in range(5)], 26, 24, 20, PEOPLE)


def rope(w):
    n = 22
    for q in range(n):
        person(w, q / n * math.tau, 930, q)
    m = 150
    w.part = "rope"
    for i in range(m):                                                     # with ribbons tied on
        a = i / m * math.tau; z = 14 + 12 * math.cos(n * a); w.plate(ring(a, 866, z), ring(a, 1), ring(a + math.pi / 2, 1), (18, 18, math.tau * 866 / m * 0.88), W.BLUE if i % 3 == 0 else PEOPLE)
        if i % 3 == 1:
            w.part = "ribbon"; w.rod([ring(a, 866 + 5 * math.sin(2 * j + i), z - 22 - 20 * j) for j in range(4)], 22, 12, 19, VICUNA if i % 2 else W.BLUE, normal=ring(a, 1)); w.part = "rope"


def hill(w):
    for i in range(520):
        a = i * W.GOLDEN; r = 470 + 590 * math.sqrt((i + 0.5) / 520); p = ring(a, r, -215 - 60 * math.sin(2 * a) * (r - 470) / 590 * 0.5 - 0.06 * (r - 470)); b = 2.3 * a; w.part = "grass"
        if np.linalg.norm(p) < 1096:
            w.plate(p, W.unit(Z + ring(b, 0.35)), ring(b, 1), (40, 14, 62), W.BLUE if i % 9 == 0 else GRASS)


def build(w):
    for q in range(7):
        vicuna(w, q / 7 * math.tau + 0.06 * math.sin(3 * q), 630 + 26 * math.sin(2.2 * q), 1.12, q)
    rope(w)
    hill(w)
    B.first(w, "eye", "ear", "head", "neck", "bib", "leg", "vicuna", "face", "hat", "arm", "person", "ribbon", "rope", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "run": {"pos": at(-420, -560, 820).tolist(), "target": at(-440, -460, 60).tolist(), "fov": 88},
    "line": {"pos": at(760, 520, 700).tolist(), "target": at(700, 480, 0).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BarrelCactus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Vulture", "Mass"), ("Butterfly", "Time"), ("Mouse", "Charge"), ("Kestrel", "Space"))]
HIVES = []
