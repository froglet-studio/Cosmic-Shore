"""A mandarin duck on the water calling, and nine ducklings coming down past the core one after another out of a hole in a tree.

They're a day old. They can't fly. Nobody's told them that's a problem.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "ducklingsjump"
SEED = 1572
NAME = "Do Not Look, Just Step Off"
DESCRIPTION = "They were born yesterday. It's a hole in a tree, it's as high as a house, and it's all right in there, it's got fluff in. And there's their mother at the bottom, and she's saying something. She says it again. So the first one climbs up to the edge and puts its feet over. It weighs the same as two sugar lumps. It's got wings, they're about as long as your fingernail, and it holds them out. And it steps off. And it comes down like a sock, and it hits the ground and it bounces, and it gets up. It says, it's all right, it's fine. And there's a queue behind, and they all come out, one, and one, and one, with their arms out. There's one who's stopped. It's having a look. She's counted eight. She says it again, she's got all day, and she'll say it in exactly the same voice until it does."
SUBJECT = "Mandarin ducklings, day old, jumping from a nest hole high in a tree while the mother duck calls below."
PARTS = {"nucleus": "Mindthestep", "membrane": "Riceterraces", "cytoplasm": ("Noneofthese", "stairs"), "sky": "Dawn"}
ORIGIN = {
    "maker": "living mandarin ducks, and a hole in a tree",
    "today": "somebody who was born yesterday",
    "needs": "a wood by the water at Virginia Water, in May",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WATER, TREE, DUCK = W.TEAMS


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


def tree(w):
    P = curve([at(840, -640, -60), at(800, -300, -60), at(790, 60, -60), at(700, 420, -60), at(560, 700, -80)], 780, 980, 24); L = len(P)
    tube_(w, P, [(0, 200), (0.2, 150), (0.6, 130), (1, 104)], "bark", 56, 13, lambda t, f, i, q: W.BLUE if (q * 3 + i // 4) % 11 == 0 else TREE, Z)
    b = P[int(L * 0.72)]; o = W.unit(at(-0.55, 0.05, 0.84)); g = W.unit(np.cross(Y, o)); h = np.cross(o, g); c = b + o * 128
    for r in (62, 92):                                                     # it's got fluff in
        for i in range(16):
            e = i / 16 * math.tau; d = g * math.cos(e) + h * math.sin(e) * 1.25; w.part = "hole"; w.plate(c + d * r + o * (20 if r < 80 else 8), W.unit(o + d * (0.5 if r > 80 else -0.5)), d, (math.tau * r / 16 * 0.9, 20, 28), W.BLUE if r < 80 else TREE)
    for q in range(5):
        a = b * 0.0 + P[int(L * (0.78 + 0.05 * q))]; d = W.unit(at(-0.8 + 0.5 * q, 0.7, -0.5 + 0.35 * (q % 3))); V = [a + d * 40 * i + Y * 1.6 * i * i for i in range(2, 11)]; w.part = "bough"; rd(w, V, 44, 40, 41, lambda i, *_: W.BLUE if i % 5 == 4 else TREE, taper=lambda t: 1.3 - 0.8 * t)
        for i, v in enumerate(V):
            for m in (-1, 1):
                p = v + W.unit(np.cross(d, Z)) * m * 52 + Z * 20 * math.sin(3 * i); w.part = "leaf"
                if 500 < np.linalg.norm(p) < 1110:
                    w.plate(p, W.unit(Z + d * 0.4), W.unit(np.cross(d, Z) * m + d * 0.5), (32, 12, 62), W.BLUE if i % 4 == 0 else WATER)
    return c + o * 60


def duckling(w, c, f, u, k, out, q):
    s = np.cross(u, f); w.part = "duckling"; ball(w, c, (s, u, f), (k * 0.33, k * 0.32, k * 0.42), 74, (k * 0.17, 14, k * 0.17), lambda i, d: W.BLUE if i % 8 == 0 else DUCK); h = c + f * k * 0.46 + u * k * 0.34; w.part = "ducklinghead"; ball(w, h, (s, u, f), (k * 0.23, k * 0.22, k * 0.24), 50, (k * 0.14, 14, k * 0.14), lambda i, d: W.BLUE if abs(d[1]) < 0.12 and d[2] > 0 else DUCK)
    w.part = "ducklingbill"; rd(w, [h + f * k * (0.27 + 0.10 * i) - u * k * 0.05 for i in range(2)], k * 0.20, k * 0.08, k * 0.10, TREE, normal=u)
    for m in (-1, 1):                                                      # with their arms out
        w.part = "ducklingwing"; rd(w, [c + s * m * k * (0.36 + 0.13 * i) + u * k * (0.08 + 0.10 * i * out) for i in range(3)], k * 0.24, 14, k * 0.13, lambda i, *_: W.BLUE if i == 2 else DUCK, normal=W.unit(f * 0.4 + u)); e = h + W.unit(s * m + u * 0.3 + f * 0.3) * k * 0.24; w.part = "ducklingeye"; w.plate(e, s * m, f, (k * 0.10, 18, k * 0.10), W.BLUE)
        w.part = "foot"; rd(w, [c + s * m * k * 0.17 - u * k * (0.34 + 0.08 * i) + f * k * 0.10 * i for i in range(3)], k * 0.17, 13, k * 0.12, TREE, normal=f)


def fall(w, c0):
    K = curve([c0, at(420, 640, 250), at(120, 700, 260), at(-240, 640, 260), at(-520, 420, 260), at(-660, 90, 260), at(-660, -260, 280), at(-560, -520, 300)], 560, 900, 24); L = len(K)
    for q in range(8):                                                     # one, and one, and one
        i = int(L * (0.10 + 0.118 * q)); p = K[min(i, L - 1)]; e = 0.5 * math.sin(2.3 * q); f = W.unit(at(-0.75 * math.cos(e), 0.2 + 0.4 * math.sin(e), 0.66)); u = W.unit(Y * math.cos(e) + X * math.sin(e) * 0.6); u = W.unit(u - f * (u @ f)); duckling(w, p, f, u, 165, 1, q)
    f = W.unit(at(-0.5, -0.1, 0.86)); u = W.unit(Y - f * (Y @ f)); duckling(w, c0 + at(10, 40, 24), f, u, 120, 0, 8)      # there's one who's stopped


def mother(w):
    P = curve([at(-20, -590, 420), at(-150, -620, 460), at(-330, -610, 500), at(-440, -540, 510)], 640, 860, 19); tube_(w, P, [(0, 40), (0.3, 118), (0.75, 116), (1, 60)], "mother", 30, 14, lambda t, f, i, q: W.BLUE if i % 4 == 3 else DUCK, Y); c = at(-480, -430, 520); f = W.unit(at(-0.35, 0.62, 0.55)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "motherhead"; ball(w, c, (s, u, f), (68, 64, 76), 110, (23, 14, 23), lambda i, d: W.BLUE if i % 9 == 0 else DUCK)
    for q in (-1, 1):
        w.part = "motherbill"; rd(w, [c + f * (74 + 16 * i) + u * q * (8 + 6 * i) for i in range(4)], 44, 14, 16, lambda i, *_: W.BLUE if i == 3 else TREE, normal=u); w.part = "mothereye"; o = W.unit(s * q + u * 0.3 + f * 0.4); w.plate(c + o * 80, o, u, (30, 20, 30), TREE); w.plate(c + o * 100, o, u, (14, 16, 14), W.BLUE)
    for k in range(9):
        r = 130 + 90 * k; n = 14 + 8 * k
        for i in range(n):
            a = i / n * math.tau; p = at(-200 + r * math.cos(a), -720 + 7 * math.sin(5 * a), 300 + r * math.sin(a)); w.part = "water"
            if np.linalg.norm(p) < 1100:
                w.plate(p, W.unit(Y + at(math.cos(a), 0, math.sin(a)) * 0.25), at(-math.sin(a), 0, math.cos(a)), (46, 13, math.tau * r / n * 0.86), W.BLUE if i % 6 == 0 else WATER)


def build(w):
    fall(w, tree(w))
    mother(w)
    B.first(w, "ducklingeye", "ducklingbill", "ducklinghead", "ducklingwing", "duckling", "foot", "mothereye", "motherbill", "motherhead", "mother", "hole", "bough", "leaf", "bark", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "hole": {"pos": at(420, 560, 1020).tolist(), "target": at(620, 360, 40).tolist(), "fov": 82},
    "fall": {"pos": at(-860, 200, 800).tolist(), "target": at(-560, 60, 260).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Dragonfly", "Time"), ("Heron", "Charge"), ("Moth", "Space"))]
HIVES = []
