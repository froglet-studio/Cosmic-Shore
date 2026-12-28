"""Looking straight down on nine caterpillars going round the rim of a flowerpot, nose to tail, with the core for the plant.

Each of them is following somebody.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "processionary"
SEED = 1438
NAME = "It Was Seven Days"
DESCRIPTION = "They follow the one in front. It's a good rule, the one in front puts a silk thread down and you walk on it and everybody gets to supper. A man in France who liked insects waited until they were going round the edge of a flowerpot and then he joined up the ends. That's all he did. So everybody was following somebody, and nobody was in front. They went round for seven days. It was quite cold at night. They did three hundred and thirty-five times round, he counted, and he put their supper just there, nine inches off, and they could smell it. On the eighth day one of them got so tired that it fell off the wrong side, and looked up, and it was the leader."
SUBJECT = "Pine processionary caterpillars walking nose to tail in a circle round a flowerpot (Fabre's experiment)."
PARTS = {"nucleus": "Wheresthelastone", "membrane": "Rungs", "cytoplasm": ("Foragers", "even"), "sky": "Whoareyou"}
ORIGIN = {
    "maker": "living caterpillars that walk on each other's thread",
    "today": "nine animals, all of them following",
    "needs": "a flowerpot with a road round it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PINE, POT, CATERPILLAR = W.TEAMS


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


R0 = 735


def caterpillar(w, a0, span, q):
    n = 15
    for i in range(n):                                                     # head at the front, which is to the left
        t = i / (n - 1); a = a0 - span * t; rr = R0 + 34 * math.sin(math.tau * t + 0.9 * q); c = ring(a, rr, 92 + 12 * abs(math.sin(5 * t + 1.7 * q))); o = ring(a, 1); g = ring(a + math.pi / 2, 1); h = (58 + 12 * math.sin(math.pi * t)) if i else 74; w.part = "head" if i == 0 else "caterpillar"
        m = 9
        for k in range(m):
            b = k / m * math.tau; d = o * math.cos(b) + Z * math.sin(b); w.plate(hold(c + d * h, 474, 1130), d, g, (math.tau * h / m * 0.86, 10, 22), PINE if i == 0 else W.BLUE if i % 3 == 0 and math.sin(b) > 0.3 else CATERPILLAR)
        if i:
            for m1 in (-1, 0, 1):                                          # hair that you mustn't touch
                for s1 in (1,):
                    d = W.unit(o * s1 * 0.9 + Z * (0.35 + 0.25 * m1) + g * 0.35 * m1); w.part = "hair"; w.rod([hold(c + d * (h + 14 + 17 * j), 474, 1135) for j in range(3)], 9, 9, 17, lambda j, *_: W.BLUE if j == 2 else CATERPILLAR)
    c = ring(a0 + 0.055, R0, 118)
    for m1 in (-1, 1):
        w.part = "eye"; w.plate(hold(ring(a0 + 0.02, R0 + 30 * m1 + 34 * math.sin(0.9 * q), 176), 474, 1140), W.unit(Z + ring(a0 + math.pi / 2, 0.8)), ring(a0, 1), (28, 22, 28), W.BLUE)


def pot(w):
    for i in range(110):                                                   # the rim, and the outside of the pot going away
        a = i / 110 * math.tau; o = ring(a, 1)
        for j in range(5):
            r = 640 + 48 * j; w.part = "rim"; w.plate(ring(a + 0.014 * (j % 2), r, 6), Z, o, (math.tau * r / 110 * 0.9, 2.6, 42), PINE if j == 2 else W.BLUE if (i + 3 * j) % 17 == 0 else POT)
        for j in range(8):
            r = 868 - 26 * j - (0 if j < 2 else 40); w.part = "pot"; w.plate(ring(a + 0.014 * (j % 2), r, -44 - 82 * j), W.unit(o + Z * -0.25), Z, (math.tau * r / 110 * 0.9, 2.6, 74), W.BLUE if j == 1 or (i + 5 * j) % 23 == 0 else POT)
    for i in range(150):                                                   # earth, underneath the plant
        a = i * W.GOLDEN; r = 600 * math.sqrt((i + 0.5) / 150); c = ring(a, r, -470 - 14 * math.sin(3 * i)); w.part = "earth"
        if np.linalg.norm(c) > 480:
            w.plate(c, W.unit(Z + ring(2 * i, 0.3)), ring(1.7 * i, 1), (70, 3, 62), W.BLUE if i % 9 == 0 else POT)


def supper(w):
    for q in range(3):                                                     # nine inches off
        a = 0.62 + q * 0.17 + (0.02 if q == 1 else 0); K = [ring(a + 0.012 * i, 960 + 9 * i, 150 - 6 * i) for i in range(5)]
        for i in range(9):
            for m in (-1, 0, 1):
                d = W.unit(ring(a + 0.5 * m + 0.28 * (i - 4), 1) + Z * (0.5 * m + 0.2)); b = ring(a + 0.012 * i, 945 + 6 * i, 130); w.part = "needle"; V = [v for v in [b + d * (12 + 22 * j) for j in range(6)] if np.linalg.norm(v) < 1130]; w.rod(V, 11, 11, 22, lambda j, *_: W.BLUE if j == 5 else PINE)


def build(w):
    for q in range(9):
        caterpillar(w, q / 9 * math.tau + 0.3, math.tau / 9 * 0.80, q)
    supper(w)
    pot(w)
    B.first(w, "eye", "head", "hair", "caterpillar", "needle", "rim", "pot", "earth")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "one": {"pos": at(640, 420, 860).tolist(), "target": at(620, 360, 90).tolist(), "fov": 74},
    "supper": {"pos": at(760, 760, 560).tolist(), "target": at(780, 560, 120).tolist(), "fov": 74},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Crocus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Ichneumon", "Space"))]
HIVES = []
