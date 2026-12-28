"""Five dholes running round the core with their feet on it, as if it were a very small country.

They're whistling.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dholepack"
SEED = 1436
NAME = "Nobody Is in Charge of This"
DESCRIPTION = "They're red dogs and they don't bark. They whistle. You're in a wood in the rain and you can hear somebody whistling for a dog, and it's the dog. There are five of them and nobody's the boss. If one wants to go this way it goes this way, and they see how many come. The puppies eat first and everybody else stands round and lets them, and there's always one who stays home to mind them and it takes turns. It's all very well run. They've chased a tiger up a tree. The tiger didn't tell anybody. They're only playing now, they've been going round for an hour, and it's got to the point where the one in front is the one who's last."
SUBJECT = "A pack of dholes (Asian wild dogs) running and playing."
PARTS = {"nucleus": "Thisisnottheallotment", "membrane": "Colosseum", "cytoplasm": ("Tracks", "even"), "sky": "Saplings"}
ORIGIN = {
    "maker": "living dholes in a pack that nobody leads",
    "today": "five animals who all think that they're following",
    "needs": "a round wood the size of a playground",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CREAM, WOOD, DHOLE = W.TEAMS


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


def dhole(w, a0, k, q):
    """Side on and flat to the main view, feet to the middle, going round flat out."""
    def P(x, y, z=0.0):                                                    # x along the ground, y up from it, bent round the core
        return hold(ring(a0 - x * k / 700, 535 + y * k * 1.32, 90 + z), 474, 1135)

    def strip(part, pts, wd, th, col, z=0.0):
        """A solid strip through (x, y) points, wd wide at each."""
        Q = []; H = []
        for i in range(len(pts) - 1):
            d = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) * k; n = max(1, round(d / 21))
            for j in range(n):
                t = j / n; Q.append(P(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t, z)); H.append(wd[i] + (wd[i + 1] - wd[i]) * t)
        w.part = part
        for i in range(len(Q)):
            g = Q[min(len(Q) - 1, i + 1)] - Q[max(0, i - 1)]; s = W.unit(np.cross(Z, g)); c0 = max(1, round(H[i] * k / 40))
            for j in range(c0):
                w.plate(Q[i] + s * (-1 + 2 * (j + 0.5) / c0) * H[i] * k / 2, Z, g, (H[i] * k / c0 * 0.9, th, 19), col(i, len(Q)))
    own = lambda i, n: DHOLE
    strip("head", [(118, 118), (140, 128), (160, 124), (176, 117), (196, 112)], [34, 44, 34, 19, 14], 66, lambda i, n: W.BLUE if i >= n - 1 else CREAM if i >= n - 4 else DHOLE, 20)
    for x in (126, 143):
        strip("ear", [(x, 146), (x - 4, 172)], [20, 10], 24, own, 20)
    w.part = "eye"; w.plate(P(158, 129, 60), Z, X, (22, 18, 22), CREAM)
    strip("dhole", [(-92, 92), (-60, 100), (-20, 96), (30, 92), (76, 98), (112, 112)], [34, 50, 42, 50, 56, 38], 50, lambda i, n: W.BLUE if i % 6 == 5 else DHOLE)
    b = 10 * math.sin(2.2 * q)                                             # stretched right out
    for part, pts in (("leg", [(78, 76), (108, 50), (142, 34 + b), (168, 22 + b)]), ("leg", [(66, 74), (82, 42), (112, 18 - b * 0.6), (130, 6)]), ("leg", [(-76, 82), (-102, 60), (-138, 44 - b), (-166, 24 - b)]), ("leg", [(-62, 78), (-76, 46), (-108, 24 + b * 0.6), (-126, 6)])):
        strip(part, pts, [32, 19, 13, 15], 40, lambda i, n: CREAM if i >= n - 3 else DHOLE)
    strip("tail", [(-108, 100), (-140, 108 + b), (-176, 100 + b), (-204, 84 + b)], [16, 26, 30, 12], 44, lambda i, n: WOOD if i > n * 0.45 else DHOLE)


def wood(w):
    for i in range(120):                                                   # the country they're running on
        a = i / 120 * math.tau
        for j in range(-1, 2):
            w.part = "ground"; w.plate(ring(a + 0.026 * (j % 2), 500 - 6 * abs(j), 90 + 50 * j), ring(a, 1), Z, (25, 9, 46), W.BLUE if (i + 2 * j) % 11 == 0 else CREAM if j == 0 and i % 3 else WOOD)
    for q in range(26):                                                    # and the trees behind
        a = q / 26 * math.tau + 0.05 * math.sin(5 * q); r1 = 1010 + 40 * math.sin(3 * q); z = -330 - 130 * (q % 3); V = [v for v in [ring(a + 0.0012 * i * math.sin(q), 530 + 25 * i, z) for i in range(22)] if 480 < np.linalg.norm(v) < r1]; w.part = "trunk"; w.rod(V, 22, 22, 25, lambda i, *_: W.BLUE if i % 7 == 6 else WOOD, taper=lambda t: 1.4 - 0.7 * t)
        for d in W.fibonacci(22):
            p = V[-1] + d * 72; w.part = "leaves"
            if np.linalg.norm(p) < 1115:
                w.plate(p, d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (44, 6, 44), W.BLUE if q % 6 == 0 else WOOD)


def build(w):
    for q in range(5):
        dhole(w, 0.32 + q / 5 * math.tau, 2.05, q)
    wood(w)
    B.first(w, "eye", "ear", "head", "leg", "tail", "dhole", "ground", "trunk", "leaves")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "one": {"pos": at(620, 420, 900).tolist(), "target": at(560, 420, 100).tolist(), "fov": 76},
    "top": {"pos": at(-200, 820, 760).tolist(), "target": at(-140, 700, 90).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Willow", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Beetle", "Time"), ("Macaw", "Charge"), ("Hare", "Space"))]
HIVES = []
