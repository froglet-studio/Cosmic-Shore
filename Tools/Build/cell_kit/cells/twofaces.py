"""A small cuttlefish bent round the core with stripes down one side of him and blotches down the other.

It depends which side you're on.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "twofaces"
SEED = 1427
NAME = "Keep Him on Your Left"
DESCRIPTION = "On this side he's a boy. He's got his best stripes on, they're moving, and he's telling her about himself. On that side he's a girl. There's a much bigger one over there, who'd bite him, and all that one can see is two ladies having a chat. He's doing it straight down the middle. He's done it so well that the big one's thinking of coming over to introduce himself. If she goes round him he'll have to swap sides while she's doing it, and he can, he can change the whole of himself in less time than it takes to blink. He can't see colours. Nobody's told him. He only does it when there's one boy watching. If there are two, one on each side, he doesn't bother, somebody would be bound to notice."
SUBJECT = "A male mourning cuttlefish showing courtship stripes on one side and female camouflage on the other."
PARTS = {"nucleus": "Nestingdolls", "membrane": "Suits", "cytoplasm": ("Sweethearts", "streams"), "sky": "Curtainup"}
ORIGIN = {
    "maker": "living cuttlefish, and somebody for one of them to be two people at",
    "today": "an animal that tells two stories at once",
    "needs": "a shallow sea with a lot of looking in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PALE, DARK, COAT = W.TEAMS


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


def cuttle(w, K, wide, k, look, inner):
    """Lying flat to you: a back like a shield, a frill down each side, and a face with arms on."""
    P = curve(K, 560, 960, 25); n = len(P); g = lambda i: W.unit(P[min(n - 1, i + 1)] - P[max(0, i - 1)])
    for i in range(n):
        t = i / (n - 1); W2 = wide * (0.35 + 0.72 * math.sin(math.pi * min(1, 0.12 + 0.72 * t))) ; s = W.unit(np.cross(Z, g(i))); s = s if s @ P[i] > 0 else -s; m0 = max(2, int(2 * W2 / 34))
        for j in range(m0):
            v = -1 + 2 * (j + 0.5) / m0; z = 86 * k * math.sqrt(max(0, 1 - v * v * 0.92)); nrm = W.unit(Z + s * v * 0.9)
            for top in (1, -1):
                w.part = "back" if top > 0 else "belly"; w.plate(hold(P[i] + s * v * W2 + Z * z * top, 474, 1115), nrm if top > 0 else W.unit(-Z + s * v * 0.9), g(i), (2 * W2 / m0 * 0.92, 15, 24), look(v if inner else -v, t, i, j) if top > 0 else PALE if (i + j) % 7 else W.BLUE)
        for m in (-1, 1):
            if t > 0.03:
                ph = 17 * math.sin(0.9 * i); w.part = "frill"; w.rod([hold(P[i] + s * m * (W2 + 14 + 19 * q) + Z * ph * (q + 1) * 0.8, 474, 1120) for q in range(3)], 23, 13, 19, lambda q, *_: W.BLUE if q == 2 else PALE, normal=Z)
    c = P[-1] + g(n - 1) * 96 * k; f = g(n - 1); s = W.unit(np.cross(Z, f)); w.part = "head"; ball(w, c, (s, Z, f), (112 * k, 82 * k, 100 * k), int(96 * k), (30, 17, 30), lambda i, d: W.BLUE if i % 9 == 0 else COAT)
    for m in (-1, 1):                                                      # eyes with a W in them
        e = c + s * m * 100 * k + Z * 46 * k; o = W.unit(s * m * 0.55 + Z * 0.83); t = W.unit(np.cross(o, f)); w.part = "eye"
        for q in range(8):
            a = q / 8 * math.tau; w.plate(hold(e + (t * math.cos(a) + f * math.sin(a)) * 35 * k, 474, 1130), o, f, (25 * k, 20, 25 * k), PALE)
        w.rod([hold(e + f * (q * 11) * k + t * (9 if q % 2 else -9) * k + o * 6, 474, 1132) for q in range(-2, 3)], 13, 20, 13, W.BLUE)
    for q in range(8):
        a = (q - 3.5) * 0.17; L = 11 if q in (0, 7) else 9; w.part = "arm"; w.rod([hold(c + f * (100 + 22 * i) * k + s * math.sin(a) * (96 + 26 * i + (-1.9 if q not in (0, 7) else 1.2) * i * i) * k + Z * (24 * math.cos(1.6 * q) + 4 * i), 474, 1120) for i in range(L)], 27 * k, 25 * k, 22 * k, lambda i, *_, L=L: W.BLUE if i == L - 1 else PALE if i % 3 == 2 else COAT, taper=lambda t: 1.25 - 0.8 * t)


def him(v, t, i, j):
    if v < 0.0:                                                            # the side that's towards the core, who is a lady
        return COAT if (i // 2) % 2 else PALE
    return DARK if math.sin(2.1 * i + 1.3 * j) * math.cos(1.1 * i - 2.3 * j) > -0.12 else COAT


def big(v, t, i, j):
    return COAT if (i // 2) % 2 else DARK


def ring(a, r, z=0.0):
    a = math.radians(a); return at(r * math.cos(a), r * math.sin(a), z)


def floor(w):
    for i in range(210):
        a = i * W.GOLDEN; r = 1000 * math.sqrt((i + 0.5) / 210); c = at(r * math.cos(a), r * math.sin(a), -690 - 0.00022 * r * r + 30 * math.sin(0.01 * r + 3 * a)); w.part = "sand"
        if np.linalg.norm(c) < 1105:
            w.plate(c, W.unit(Z + at(0.16 * math.sin(3 * i), 0.16 * math.cos(2 * i), 0)), W.unit(at(math.cos(i), math.sin(i), 0)), (104, 20, 92), W.BLUE if i % 9 == 0 else DARK)
    for q in range(15):                                                    # weed, for standing behind
        a = 0.2 + q * 0.419; r = 860 + 40 * (q % 2); b0 = ring(math.degrees(a), r, -560); w.part = "weed"
        for h in range(3):
            K = [b0 + at(28 * (h - 1) + 16 * math.sin(0.6 * i + q), 16 * math.cos(0.5 * i + q + h), 27 * i) for i in range(12 + 3 * h)]; K = [v for v in K if 520 < np.linalg.norm(v) < 1105]
            if len(K) > 2:
                w.rod(K, 34, 13, 27, lambda i, *_: W.BLUE if i % 5 == 4 else DARK, taper=lambda t: 1.2 - 0.6 * t)


def build(w):
    cuttle(w, [ring(250, 735, 60), ring(205, 720, 80), ring(155, 710, 90), ring(105, 705, 90), ring(58, 710, 100), ring(22, 725, 110)], 165, 1.0, him, True)
    cuttle(w, [at(600, -760, -160), at(380, -830, -60), at(120, -850, 40), at(-90, -830, 110)], 150, 0.92, big, False)
    floor(w)
    B.first(w, "eye", "head", "arm", "back", "frill", "belly", "weed", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "sides": {"pos": at(-420, 560, 960).tolist(), "target": at(-460, 500, 60).tolist(), "fov": 80},
    "face": {"pos": at(760, 60, 1000).tolist(), "target": at(740, 120, 100).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Coral", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Squid", "Mass"), ("Minnow", "Time"), ("Crab", "Charge"), ("Krill", "Space"))]
HIVES = []
