"""Looking straight at a wall with a gecko going round the core on it, and its tail, which isn't on it any more.

The tail's the one that's dancing.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "geckotail"
SEED = 1466
NAME = "It Can Have That"
DESCRIPTION = "Somebody grabbed it. It was only sitting on the wall. So it's left them the tail, it just undid it, there's a place where it comes off, and it's gone round the corner without looking back. And the tail's still at it. It's jumping about on its own like a fish, it flips right over, it goes on for half an hour, and whoever it was is standing there looking at that. That's the idea. It's got its supper for a month in there, it keeps all its fat in it, so it isn't nothing. It'll grow another. It's never quite as good, it's got no bones in and the pattern's wrong. Sometimes it goes back later, when everybody's gone home, and has a look about, and if it's there it eats it."
SUBJECT = "A gecko that has shed its tail (autotomy)."
PARTS = {"nucleus": "Thereisonepieceover", "membrane": "Geckos", "cytoplasm": ("Suntrap", "even"), "sky": "Tiles"}
ORIGIN = {
    "maker": "living geckos, and a warm wall at night",
    "today": "an animal that comes in two parts",
    "needs": "a wall with something still going on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TAIL, WALL, GECKO = W.TEAMS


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


def box(a, r, z=0.0, k=0.34):
    """Round a corner that's nearly square."""
    c, s = math.cos(a), math.sin(a); q = (abs(c) ** (2 / k) + abs(s) ** (2 / k)) ** (-k / 2)
    return at(r * q * c, r * q * s, z)


def gecko(w):
    A = [2.55 - 0.045 * i for i in range(62)]; P = [ring(a, 720 + 26 * math.sin(3.2 * a), 40) for a in A]; n = len(P)
    tube_(w, P, [(0, 58), (0.12, 86), (0.4, 134), (0.62, 118), (0.78, 74), (0.88, 128), (1, 58)], "gecko", 32, 14, lambda t, f, i, q: W.BLUE if i % 7 == 6 else TAIL if i % 7 in (2, 3) and q % 5 in (0, 1) else GECKO, Z)
    for m in (-1, 1):
        p = P[int(0.90 * n)]; e = p + ring(A[int(0.90 * n)], 92 * m) + Z * 92; w.part = "eye"; ball(w, e, (X, Y, Z), (44, 44, 44), 40, (27, 15, 27), lambda i, d: TAIL); w.plate(e + Z * 62, Z, P[-1] - P[-4], (16, 18, 52), W.BLUE)
        for t, back in ((0.70, False), (0.20, True)):
            i = int(t * n); a = A[i]; g = -ring(a + math.pi / 2, 1); o = ring(a, m); K = [P[i] + o * 90, P[i] + o * 190 + g * (90 if not back else -110) + Z * 40, P[i] + o * (250 if m > 0 else 205) + g * (210 if not back else 30) - Z * 10]
            Q = [K[0] * (1 - s) ** 2 + K[1] * 2 * s * (1 - s) + K[2] * s * s for s in np.linspace(0, 1, 12)]; Q = [hold(q, 500, 1070) for q in Q]; w.part = "leg"; w.rod(Q, 84, 60, 24, lambda i, *_: W.BLUE if i % 5 == 4 else GECKO, normal=Z)
            d0 = W.unit(Q[-1] - Q[-3])
            for j in range(5):                                             # it's the toes that do it
                d = W.unit(d0 * math.cos(0.62 * (j - 2)) + np.cross(Z, d0) * math.sin(0.62 * (j - 2))); w.part = "toe"; w.rod([hold(Q[-1] + d * (30 + 21 * i), 480, 1120) for i in range(6)], 32, 22, 21, lambda i, *_: W.BLUE if i == 3 else TAIL, normal=Z, taper=lambda t: 0.75 + 0.9 * t)
    s = P[0]; w.part = "stump"; w.plate(s + ring(A[0] + math.pi / 2, 22), ring(A[0] + math.pi / 2, 1), Z, (96, 20, 86), TAIL)


def tail(w):
    P = curve([at(-560, -330, 90), at(-640, -520, 220), at(-430, -640, 330), at(-330, -500, 280), at(-120, -560, 170), at(60, -720, 240), at(270, -760, 330), at(330, -640, 390)], 560, 900, 21); tube_(w, P, [(0, 66), (0.25, 104), (0.6, 72), (1, 18)], "tail", 27, 15, lambda t, f, i, q: W.BLUE if i % 5 == 4 else TAIL, Z)
    for q in range(12):                                                    # going like anything
        i = 4 + q * (len(P) - 8) // 12; o = W.unit(np.cross(P[i + 1] - P[i - 1], Z)) * (-1) ** q
        for k in range(3):
            w.part = "jump"; w.rod([hold(P[i] + o * (150 + 34 * k) + W.unit(P[i + 1] - P[i - 1]) * 23 * (j - 2) - o * 5 * (j - 2) ** 2, 480, 1120) for j in range(5 - k)], 13, 13, 22, W.BLUE if k == 1 else TAIL)


def wall(w):
    for j in range(-14, 15):
        for i in range(-10, 11):
            x, y = 112 * i + 56 * (j % 2), 72 * j; d = math.hypot(x, y); p = at(x, y, -130 - 14 * ((3 * i + 5 * j) % 3)); w.part = "wall"
            if d > 480 and np.linalg.norm(p) < 1098:
                w.plate(p, Z, X, (102, 24, 62), W.BLUE if (i * 2 + j) % 9 == 0 else WALL)
    for q in range(5):                                                     # who it was after, before all this
        a = 0.5 + 0.62 * q; c = ring(a - 2.5, 960, 60); w.part = "moth"
        for m in (-1, 1):
            for i in range(3):
                w.plate(hold(c + at(m * (22 + 22 * i), 6 * i, 14 * i), 480, 1125), W.unit(Z - X * m * 0.5), Y, (21, 13, 62 - 12 * i), W.BLUE if i == 1 else TAIL)


def build(w):
    gecko(w)
    tail(w)
    wall(w)
    B.first(w, "eye", "toe", "stump", "leg", "tail", "gecko", "jump", "moth", "wall")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(620, 440, 960).tolist(), "target": at(660, 160, 60).tolist(), "fov": 80},
    "tail": {"pos": at(-260, -560, 1130).tolist(), "target": at(-200, -600, 240).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Butterfly", "Space"))]
HIVES = []
