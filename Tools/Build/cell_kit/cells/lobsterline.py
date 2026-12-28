"""Looking straight down on nine spiny lobsters walking round the core in a line, each with a feeler on the one in front.

It's autumn and they've had enough of the shallows.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "lobsterline"
SEED = 1459
NAME = "Keep Hold of the One in Front"
DESCRIPTION = "There was a storm on Tuesday and it got cold, and they all came out. They don't discuss it. Somebody sets off and somebody else puts a feeler on her tail, and there's somebody on theirs, until there are sixty of them going across the bottom of the sea in single file, day and night, like a school trip. It's easier, behind. The one in front does the work, and when she's tired she drops back and it's the next one's go. If a triggerfish comes they all turn into a circle, tails in, prickles out, and wait till it's gone away. Then there's the business of who's in front. This lot met their own back end, about an hour ago. They're making very good time."
SUBJECT = "Spiny lobsters migrating in single file, a queue on the sea floor."
PARTS = {"nucleus": "Thereistheboat", "membrane": "Netting", "cytoplasm": ("Seabed", "even"), "sky": "Aboutthemenu"}
ORIGIN = {
    "maker": "living lobsters who can form a queue",
    "today": "a school trip with nobody in charge",
    "needs": "a parade ground at the bottom of the sea",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LOBSTER, SAND, FEELER = W.TEAMS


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


def lobster(w, q, n):
    a0 = q / n * math.tau; A = lambda s: a0 + s / 780                      # s along the road, forwards
    P = [ring(A(s), 780, 30) for s in range(-190, 150, 22)]; tube_(w, P, [(0, 46), (0.30, 74), (0.52, 88), (0.80, 98), (1, 62)], "lobster", 27, 14, lambda t, f, i, k: W.BLUE if (i % 3 == 2 and t < 0.55) else LOBSTER, Z)
    for k in range(-2, 3):                                                 # tail, like a fan
        g = W.unit(-ring(A(-200) + math.pi / 2, 1) + ring(A(-200), 1) * 0.42 * k); w.part = "fan"; w.rod([ring(A(-206), 780, 30) + g * (26 + 23 * i) for i in range(5)], 42, 16, 21, lambda i, *_: W.BLUE if i == 3 else LOBSTER, normal=Z, taper=lambda t: 0.8 + 0.5 * t)
    for m in (-1, 1):
        for k in range(5):                                                 # ten legs, and none of them in step
            s = 100 - 36 * k; r0 = 780 + 66 * m; g = 0.10 * math.sin(2.1 * k + q + m); w.part = "leg"; V = [ring(A(s) + g * i / 5, r0 + m * (22 * i), 34 + 34 * math.sin(math.pi * i / 6.5) - 6 * i) for i in range(1, 7)]; w.rod(V, 19, 17, 23, lambda i, *_: W.BLUE if i == 3 else FEELER, normal=Z)
        c = ring(A(150), 780 + 38 * m, 78); w.part = "eye"; w.rod([c + (Z * 0.7 + ring(A(150), m)) * 13 * i for i in range(3)], 25, 25, 17, lambda i, *_: FEELER if i < 2 else W.BLUE)
        V = [ring(A(170 + 23 * i), 780 + m * (40 + 34 * math.sin(math.pi * i / 13)), 62 + 40 * math.sin(math.pi * i / 13)) for i in range(13)]; w.part = "feeler"; w.rod(V, 21 if True else 0, 18, 23, lambda i, *_: W.BLUE if i % 5 == 4 else FEELER, normal=Z, taper=lambda t: 1.35 - 0.8 * t)
        for k in range(5):
            w.part = "spine"; w.rod([ring(A(140 - 26 * k), 780 + 42 * m, 98 + 15 * i) + ring(A(140) + math.pi / 2, 9 * i) for i in range(2)], 15, 15, 16, lambda i, *_: W.BLUE if i else LOBSTER)


def seabed(w):
    for k in range(13):                                                    # sand, with ripples, and tracks
        r = 470 + 48 * k; n = int(math.tau * r / 66)
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; p = ring(a, r, -120 + 16 * math.sin(0.9 * k + 1.2 * math.sin(3 * a)) - 0.00012 * r * r); track = abs(r - 780) in (108, 109, 107, 60, 61, 84, 85) and i % 2; w.part = "sand"
            if np.linalg.norm(p) < 1108:
                w.plate(p, Z, ring(a, 1), (math.tau * r / n * 0.90, 8.3, 42), W.BLUE if (i + 3 * k) % 9 == 0 else SAND)
    for q in range(11):                                                    # things growing at the edge
        a = q * 2.399; b = ring(a, 990, -150)
        for j in range(5):
            d = W.unit(Z + ring(a + 1.2 * (j - 2), 0.55)); w.part = "weed"; w.rod([v for v in [b + d * 25 * i for i in range(9)] if np.linalg.norm(v) < 1118] or [b, b + Z], 30, 9, 25, lambda i, *_: W.BLUE if i % 4 == 3 else SAND, taper=lambda t: 1.2 - 0.6 * t)


def build(w):
    for q in range(9):
        lobster(w, q, 9)
    seabed(w)
    B.first(w, "eye", "feeler", "spine", "fan", "leg", "lobster", "sand", "weed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "queue": {"pos": at(420, -520, 900).tolist(), "target": at(520, -560, 40).tolist(), "fov": 84},
    "low": {"pos": at(0, -1050, 420).tolist(), "target": at(0, -300, 0).tolist(), "fov": 96},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crayfish", "Mass"), ("Minnow", "Time"), ("Crab", "Charge"), ("Krill", "Space"))]
HIVES = []
