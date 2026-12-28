"""Four hundred dunlin going round the core over the mud in one twisting band, and half of them have turned white.

They've all turned. It just hasn't got to the back yet.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dunlinflock"
SEED = 1543
NAME = "Nobody Said Left"
DESCRIPTION = "They were on the mud. There were four hundred of them, all with their heads down, going like sewing machines, and then they're not on the mud. They're a thing. It goes along low over the water, and it's brown, and it leans, and it goes white, the whole of it, like somebody turning over a tablecloth, and then it's brown again and it's round behind you. Nobody's in charge. They've filmed it, and they've slowed it right down, and there isn't one that goes first, or there is, and it's a different one every time, and it doesn't know. Each of them's only watching about seven of the others. They've never bumped. And then they come down, and every one of them puts its head down where it left off, and one of them says, what was that? And the one next to it says, what was what?"
SUBJECT = "A flock of dunlin waders turning together over the mud of an estuary."
PARTS = {"nucleus": "Hippopotamus", "membrane": "Mangrove", "cytoplasm": ("Feather", "streams"), "sky": "Waders"}
ORIGIN = {
    "maker": "living dunlin, and a falcon somewhere about",
    "today": "nobody in particular",
    "needs": "the mud of an estuary, in January",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MUD, BACK, WHITE = W.TEAMS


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


def dunlin(w, c, f, n, k, col, wet):
    s = np.cross(n, f); w.part = "dunlin"
    w.rod([c + f * k * (0.16 * i - 0.40) for i in range(6)], k * 0.40, k * 0.34, k * 0.16, lambda i, *_: W.BLUE if i == 2 else col, normal=n, taper=lambda t: 0.45 + 0.95 * math.sin(math.pi * min(1, 0.12 + 0.72 * t)))
    w.part = "bill"; w.rod([c + f * k * (0.56 + 0.13 * i) - n * k * 0.02 * i * i for i in range(3)], k * 0.12, k * 0.12, k * 0.13, W.BLUE)
    for m in (-1, 1):
        for i in range(4):
            p = c + s * m * k * (0.26 + 0.24 * i) + n * k * wet * 0.15 * i - f * k * (0.02 + 0.07 * i * i * 0.5); w.part = "wing"
            if 470 < np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(n - s * m * wet * 0.5), W.unit(f + s * m * 0.35), (k * 0.23, 13, k * (0.42 - 0.075 * i)), W.BLUE if i == 1 else col)


def flock(w):
    N = 31; rows = 4
    for i in range(N):                                                     # like somebody turning over a tablecloth
        a = i / N * math.tau; tw = a * 1.0 + 0.6 * math.sin(a); f = W.unit(ring(a + math.pi / 2, 1)); o = ring(a, 1) * math.cos(tw) + Z * math.sin(tw); n = np.cross(o, f); col = WHITE if (n @ Z) > 0 else BACK; n = n if (n @ Z) > 0 else -n
        for j in range(rows):
            off = (j - (rows - 1) / 2 + 0.25 * math.sin(3.1 * i)) * 112; b = a + 0.10 * (j % 2) + 0.012 * math.sin(5 * j + i); c = ring(b, 750 + 34 * math.sin(2 * a)) + (ring(b, 1) * math.cos(tw) + Z * math.sin(tw)) * off
            if 560 < np.linalg.norm(c) < 1040:
                dunlin(w, c, W.unit(f + ring(a, 0.10 * math.sin(i + 2 * j))), n, 118, col, 1 if (i + j) % 2 else -1)


def mud(w):
    for k in range(10):                                                    # all with their heads down
        z = -660 + 34 * k * 0; r = 420 + 70 * k; n = int(math.tau * r / 92)
        for i in range(n):
            a = (i + 0.4 * k) / n * math.tau; p = ring(a, r + 14 * math.sin(3 * a), -620 - 14 * math.sin(4 * a + k)); w.part = "mud"
            if np.linalg.norm(p) < 1096 and (i + 2 * k) % 5:
                w.plate(p, W.unit(Z + ring(a + k, 0.16)), ring(a + math.pi / 2, 1), (56, 11, 80), W.BLUE if (i + k) % 6 == 0 else MUD)
    a0 = math.radians(62); c = ring(a0, 955, 330); f = ring(a0 + 2.0, 1); w.part = "falcon"   # a falcon somewhere about
    w.rod([c + f * 24 * i for i in range(-4, 4)], 58, 46, 24, lambda i, *_: W.BLUE if i % 3 == 2 else MUD, normal=Z, taper=lambda t: 0.5 + 0.9 * math.sin(math.pi * min(1, t + 0.1)))
    s = np.cross(Z, f)
    for m in (-1, 1):
        V = [c + s * m * (30 + 25 * i) + f * (40 - 3.6 * i * i * 0.6) for i in range(8)]; w.part = "falcon"; w.rod([v for v in V if np.linalg.norm(v) < 1120], 50, 14, 27, lambda i, *_: W.BLUE if i == 5 else MUD, normal=Z, taper=lambda t: 1.2 - 0.7 * t)


def build(w):
    flock(w)
    mud(w)
    B.first(w, "falcon", "dunlin", "bill", "wing", "mud")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "turn": {"pos": at(-820, 240, 820).tolist(), "target": at(-640, 120, 60).tolist(), "fov": 84},
    "low": {"pos": at(420, -900, 560).tolist(), "target": at(240, -560, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Krill", "Time"), ("Hobby", "Charge"), ("Egret", "Space"))]
HIVES = []
