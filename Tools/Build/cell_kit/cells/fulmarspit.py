"""A fulmar chick on its ledge with its beak open round the core, about to bring something up.

It's only a baby. Don't go any nearer.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "fulmarspit"
SEED = 1525
NAME = "It Has Got Something for You"
DESCRIPTION = "You've got up on the ledge and there's a powder puff. It's enormous. It's a big round white ball of fluff with two little black eyes in it, and it's all on its own, and it's looking at you. You say hello. You say it in a special voice. It opens its beak and goes ack, ack, ack, and you think, oh, it wants its dinner. No. It's had its dinner. It had it on Tuesday, it was fish, and it's been keeping it for you. It comes out orange. It can do it at six feet, and it can do it again, it's got four more in there, and it could do it before it was properly out of the egg. You'll have to burn that coat. They'll put you in the back of the van with the window down. And it closes its beak, and settles itself, and there it is, a powder puff. Its mum'll be back on Friday."
SUBJECT = "A fulmar chick spitting stomach oil at an intruder."
PARTS = {"nucleus": "Skijumper", "membrane": "Seacliff", "cytoplasm": ("Feather", "even"), "sky": "Waders"}
ORIGIN = {
    "maker": "living fulmars, and somebody who climbs things",
    "today": "a baby, on its own till Friday",
    "needs": "a ledge a long way up a sea cliff",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BEAK, CLIFF, FLUFF = W.TEAMS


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


def chick(w):
    for k in range(13):                                                    # a powder puff
        r0 = 500 + 40 * math.sin(math.pi * k / 24) * 9 / 3; z = 120 - 58 * k; r0 = 470 + 330 * math.sin(math.pi * min(1, (k + 1) / 16)); n = int(math.tau * r0 / 60)
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; p = ring(a, r0, z); w.part = "fluff"
            if 500 < np.linalg.norm(p) < 1040:
                o = W.unit(ring(a, 1) + Z * (0.7 - 0.11 * k)); w.plate(p, o, ring(a + 1.57, 1), (50, 5, 50), W.BLUE if (3 * i + k) % 12 == 0 else FLUFF)
                if (i + k) % 2 == 0:
                    V = [p + W.unit(o + ring(a, 0.3) - Y * 0.12) * (24 + 25 * j) for j in range(3)]; w.part = "down"
                    if all(np.linalg.norm(v) < 1120 for v in V):
                        w.rod(V, 15, 9, 25, lambda j, *_: W.BLUE if j == 2 and i % 4 == 0 else FLUFF, taper=lambda t: 1.3 - 0.8 * t)
    for m in (-1, 1):
        c = at(405 * m, 440, 190); o = W.unit(at(0.45 * m, 0.35, 1)); w.part = "eye"; a1 = W.unit(np.cross(Y, o)); b1 = np.cross(o, a1)
        for k in range(0, 4):
            for i in range(max(1, 6 * k)):
                a = i / max(1, 6 * k) * math.tau; d = a1 * math.cos(a) + b1 * math.sin(a); w.plate(c + d * 24 * k + o * (70 - 9 * k), o, d if k else b1, (23, 22, 21), W.BLUE if k < 3 else BEAK)
    for q in (1, -1):                                                      # ack, ack, ack
        for i in range(15):
            t = i / 14; yy = q * (470 - 60 * t + (60 * t ** 3 if q > 0 else 0)) - (150 * max(0, t - 0.72) / 0.28 if q > 0 else 0); zz = 230 + 330 * t - (30 if q < 0 else 0) - (150 * t if q < 0 else 0); wd = 250 * (1 - t) ** 0.75 + 34; n = max(2, int(2 * wd / 48))
            for j in range(n):
                x = -wd + (j + 0.5) * 2 * wd / n; p = at(x, yy - q * 0.0016 * x * x, zz); w.part = "beak"
                if 474 < np.linalg.norm(p) < 1120:
                    w.plate(p, W.unit(Y * q + X * 0.0032 * x), Z, (2 * wd / n * 0.88, 17, 21), W.BLUE if i in (4, 9) else BEAK)
    for m in (-1, 1):                                                      # a tube on the top of it
        w.part = "tube"; w.rod([at(30 * m, 520 - 5 * i, 260 + 24 * i) for i in range(9)], 40, 40, 24, lambda i, *_: W.BLUE if i == 8 else BEAK)


def oil(w):
    for q in range(34):                                                    # it can do it at six feet
        t = q / 33; a = 2.6 * t * math.tau; p = at((60 + 190 * t) * math.cos(a), 20 - 330 * t * t + 0.5 * (60 + 190 * t) * math.sin(a), 520 + 520 * t); k = 16 + 11 * ((q * 0.7549) % 1); w.part = "oil"
        if 500 < np.linalg.norm(p) < 1085:
            for d in (X, -X, Y, -Y, Z, -Z):
                w.plate(p + d * k * 0.6, d, Y if abs(d @ Y) < 0.5 else X, (k, 13, k), W.BLUE if d @ Y > 0.5 else BEAK)


def ledge(w):
    for k in range(6):
        for i in range(44):
            a = math.radians(150 + 240 * (i + 0.5) / 44); y = -560 - 74 * k; r = min(900 - 24 * k + 40 * math.sin(5 * a + k), math.sqrt(max(0, 1070 ** 2 - y * y))); o = at(math.cos(a), 0, -math.sin(a) * -1); p = o * r + Y * y; w.part = "cliff"
            if 500 < np.linalg.norm(p) < 1096:
                w.plate(p, W.unit(o + Y * 0.3 * math.sin(3 * i + k)), Y, (math.tau * r * 240 / 360 / 44 * 0.92, 8, 68), W.BLUE if (i * 3 + k * 5) % 13 == 0 else CLIFF)
    for i in range(300):
        a = i * W.GOLDEN; r = 48 * math.sqrt(i + 1); p = at(r * math.cos(a), -590 - 0.00022 * r * r, r * math.sin(a)); w.part = "ledge"
        if np.linalg.norm(p) < 1060:
            w.plate(p, W.unit(Y + at(math.sin(3 * i), 0, math.cos(2 * i)) * 0.15), at(math.cos(2 * i), 0, math.sin(2 * i)), (70, 7, 60), W.BLUE if i % 10 == 0 else CLIFF)


def build(w):
    chick(w)
    oil(w)
    ledge(w)
    B.first(w, "eye", "tube", "beak", "oil", "fluff", "down", "ledge", "cliff")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "side": {"pos": at(980, 360, 760).tolist(), "target": at(0, 60, 220).tolist(), "fov": 92},
    "face": {"pos": at(-420, 560, 1060).tolist(), "target": at(0, 220, 200).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Tern", "Time"), ("Minnow", "Charge"), ("Beetle", "Space"))]
HIVES = []
