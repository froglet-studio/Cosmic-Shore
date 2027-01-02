"""A killer whale curled round the core with a dead salmon balanced on its nose, like a hat.

It was the thing that summer. Nobody else was wearing them by August.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "orcahat"
SEED = 1573
NAME = "They Were All Wearing Them That Summer"
DESCRIPTION = "It was 1987. There was a young one, she was about ten, and she came up one morning with a salmon on her head. It was dead. She'd put it there. She went about with it all day, very upright, you've got to be with a hat. And by the end of the week there was somebody else in one. And then it was everybody. It went round her whole family, and the next lot across the bay had got it, there were aunties in them, and it lasted about six weeks. And then it stopped. One or two tried it the next year and nobody said anything, and they took it off. That was it. It's not for anything. They'd had their dinner. They're the biggest dolphin there is, they can turn over a boat. And then a few winters ago somebody was out with a camera, off a point, and there was one going by with a salmon on. So they're back."
SUBJECT = "Killer whales, orcas, wearing dead salmon on their heads as hats, a fad in Puget Sound in 1987."
PARTS = {"nucleus": "Bearfishing", "membrane": "Waterpark", "cytoplasm": ("Underice", "even"), "sky": "Upwelling"}
ORIGIN = {
    "maker": "living killer whales, and a salmon",
    "today": "somebody who got there first",
    "needs": "Puget Sound, in the summer of 1987",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, SALMON, WHALE = W.TEAMS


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


def whale(w):
    P = curve([ring(math.radians(118 - 262 * t), 730 + 60 * t * t, 40 - 60 * t) for t in np.linspace(0, 1, 18)], 620, 860, 22); tube_(w, P, [(0, 70), (0.07, 122), (0.22, 176), (0.5, 184), (0.78, 112), (0.95, 46), (1, 40)], "whale", 38, 5.4, lambda t, f, i, q: W.BLUE if (0.02 < t < 0.55 and math.sin(f) * 1 < -0.45) or i % 9 == 8 else WHALE, Z)
    e = P[-1]; d = W.unit(P[-1] - P[-3]); s = W.unit(np.cross(Z, d))
    for m in (-1, 1):
        w.part = "fluke"
        for i in range(7):
            for j in range(3 if i < 5 else 2):
                p = e + d * (30 + 34 * j - 0 + 12 * i - 1.8 * i * i) + s * m * (20 + 32 * i)
                if 484 < np.linalg.norm(p) < 1118:
                    w.plate(p, Z, d, (30, 14, 32), W.BLUE if i == 6 else WHALE)
    i0 = int(len(P) * 0.40); o = W.unit(P[i0]); g = W.unit(P[i0] - P[i0 + 2])
    for i in range(6):                                                     # the fin on its back
        for j in range(4 - i // 2):
            p = P[i0] + o * (196 + 32 * i) - g * (30 * j + 9 * i * i * 0.6 - 40); w.part = "fin"
            if np.linalg.norm(p) < 1118:
                w.plate(p, Z, o, (28, 26, 30), W.BLUE if i == 5 else WHALE)
    i1 = int(len(P) * 0.24); g = W.unit(P[i1] - P[i1 + 2])
    for i in range(7):
        for j in (-1, 0, 1):
            p = P[i1] + Z * (150 + 8 * i) - g * (26 * i) + o * (j * 30 * math.sin(math.pi * (0.25 + 0.7 * i / 7)) - 20 * 0) ; w.part = "flipper"; w.plate(p, W.unit(Z + g * 0.15), g, (27, 16, 25), W.BLUE if i == 6 else WHALE)
    h = P[2]; f = W.unit(P[0] - P[3]); u = W.unit(P[0]); w.part = "patch"
    for k in range(4):                                                     # the white bit is not its eye
        c = P[4 + k] + W.unit(Z * 0.86 + u * 0.50) * (134 + 13 * k); w.plate(c, W.unit(Z * 0.86 + u * 0.5), f, (44 - 7 * abs(k - 1), 18, 20), W.BLUE)
    c = P[3] + W.unit(Z * 0.95 + u * 0.22) * 134; w.part = "eye"; w.plate(c, W.unit(Z + u * 0.2), f, (40, 34, 40), SALMON); w.part = "mouth"; w.rod([P[k] + W.unit(Z * 0.93 - u * 0.36) * (90 + 13 * k + 6) for k in range(0, 5)], 13, 20, 21, SALMON, normal=Z)
    return P, f


def salmon(w, c, f, u, k):
    """c its middle, f along it, u its own up"""
    Q = curve([c - f * k * 1.0 - u * k * 0.14, c + u * k * 0.05, c + f * k * 0.9 - u * k * 0.14], 520, 1100, 18); tube_(w, Q, [(0, k * 0.09), (0.15, k * 0.12), (0.5, k * 0.27), (0.85, k * 0.22), (1, k * 0.10)], "salmon", k * 0.12, 38, lambda t, g, i, q: W.BLUE if i % 5 == 4 else SALMON, u); s = np.cross(u, f)
    for m in (-1, 1):
        w.part = "salmontail"; rd(w, [c - f * k * (1.04 + 0.10 * i) - u * k * 0.14 + u * m * k * 0.10 * i for i in range(1, 5)], k * 0.13, 34, k * 0.12, lambda i, *_: W.BLUE if i == 3 else SALMON, normal=s); w.part = "salmoneye"; w.plate(c + f * k * 0.72 + s * m * k * 0.20 - u * k * 0.02, s * m, f, (18, 16, 18), W.BLUE)
    w.part = "salmonfin"; rd(w, [c - f * k * 0.06 * i + u * k * (0.30 + 0.07 * i) for i in range(3)], k * 0.24, 34, k * 0.09, SALMON, normal=s)


def sea(w):
    for q in range(5):                                                     # by the end of the week
        a = math.radians(-30 - 26 * q); c = ring(a, 1010 - 6 * q, 250 - 30 * q); f = ring(a + math.pi / 2, 1); u = -ring(a, 1) * 0.0 + Z; n = ring(a, 1); V = curve([c - f * 92, c, c + f * 84], 560, 1090, 18); tube_(w, V, [(0, 14), (0.55, 40), (1, 24)], "small", 24, 13, lambda t, g, i, q1: W.BLUE if i % 4 == 3 else WHALE, Z); w.part = "hat"; rd(w, [c + f * (56 + 14 * 0) + n * 0 + Z * 52 + ring(a, 1) * 17 * j for j in range(-3, 4)], 30, 30, 17, lambda i, *_: W.BLUE if i == 0 else SALMON); w.part = "smallfin"; rd(w, [c + Z * (44 + 17 * j) - f * 8 * j for j in range(3)], 34, 14, 17, WHALE, normal=ring(a, 1))
    for k in range(7):
        r = 470 + 92 * k; n = int(math.tau * r / 104)
        for i in range(n):
            a = (i + 0.4 * k) / n * math.tau; p = ring(a, r, -330 + 26 * math.sin(4 * a + 0.9 * k)); w.part = "sea"
            if np.linalg.norm(p) < 1098:
                w.plate(p, W.unit(Z + ring(a + math.pi / 2, 0.3 * math.cos(4 * a + 0.9 * k))), ring(a + math.pi / 2, 1), (62, 6, math.tau * r / n * 0.84), W.BLUE if (i + k) % 7 == 0 else SEA)


def build(w):
    P, f = whale(w)
    u = W.unit(P[1]); salmon(w, P[1] + u * 170 + Z * 30, W.unit(np.cross(u, Z) * 0.35 + Z * 0.9 + f * 0.25), u, 175) if False else salmon(w, P[2] + W.unit(u + Z * 0.55) * 210, W.unit(f * 0.55 + Z * 0.45 - u * 0.36), W.unit(u + Z * 0.5), 225)
    sea(w)
    B.first(w, "eye", "patch", "mouth", "salmoneye", "salmonfin", "salmontail", "salmon", "fin", "flipper", "fluke", "whale", "hat", "smallfin", "small", "sea")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-420, 860, 900).tolist(), "target": at(-360, 660, 120).tolist(), "fov": 82},
    "others": {"pos": at(420, -860, 760).tolist(), "target": at(460, -700, 160).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.45},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Krill", "Time"), ("Gull", "Charge"), ("Squid", "Space"))]
HIVES = []
