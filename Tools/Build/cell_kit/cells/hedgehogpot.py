"""A hedgehog standing over the core with a yoghurt pot on its head.

It was strawberry.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hedgehogpot"
SEED = 1471
NAME = "It Can Hear You Laughing"
DESCRIPTION = "There was a bit left in the bottom. It went in after it, and it went in very well, and it's got prickles, and they all point backwards. So that's that. It's walked into a flowerpot and then it's walked into the shed. It's very quiet in there and it smells of strawberry, and it can hear itself breathing. It isn't upset. It thinks it's got dark early. If you come across one you've got to hold on to it with a towel and turn the pot, not pull it, and there's a pop, and there it is with pink on its nose, blinking, and it'll look at you, and then it'll look at the pot. You have to take that away with you. They changed the lids on some ice creams for this, somebody wrote in. It took them years."
SUBJECT = "A hedgehog with its head stuck in a yoghurt pot."
PARTS = {"nucleus": "Onlyalittlescratch", "membrane": "Ithasbeenfed", "cytoplasm": ("Harvest", "even"), "sky": "Howmuchisthebigone"}
ORIGIN = {
    "maker": "living hedgehogs, and people who rinse things out",
    "today": "an animal having a private evening",
    "needs": "a garden at night with somebody bumping about in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POT, LAWN, PRICKLE = W.TEAMS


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


def hedgehog(w):
    P = curve([at(-700, -60, 0), at(-660, 280, 0), at(-420, 570, 0), at(-40, 690, 10), at(330, 610, 20), at(580, 390, 40), at(690, 160, 60)], 620, 820, 22); n = len(P); V = [(0, 96), (0.25, 172), (0.55, 196), (0.85, 146), (1, 100)]
    tube_(w, P, V, "hide", 40, 8, lambda t, f, i, q: LAWN if i % 2 else W.BLUE, Z)
    for q in range(620):                                                   # five thousand really
        t = 0.03 + 0.86 * ((q + 0.5) / 620); i = min(n - 2, int(t * n)); o = W.unit(P[i]); th = 2.9 * ((q * 0.7549) % 1) - 1.45; d = o * math.cos(th) + Z * math.sin(th); g = W.unit(P[i + 1] - P[max(0, i - 1)]); r = np.interp(t, [v[0] for v in V], [v[1] for v in V]); v = W.unit(d - g * 0.42 + Z * 0.12 * math.sin(3 * q)); w.part = "prickle"; w.rod([hold(P[i] + d * (r + 12) + v * 24 * j, 480, 1128) for j in range(4 + q % 2)], 17, 17, 24, lambda j, *_, L=4 + q % 2: W.BLUE if j == L - 1 else PRICKLE, taper=lambda t: 1.35 - 0.85 * t)
    for x, z in ((520, 130), (500, -120), (-560, 130), (-600, -120)):
        w.part = "leg"; L = curve([at(x, 330 if x > 0 else 160, z), at(x * 1.08, 60 if x > 0 else -120, z * 1.2), at(x * 1.02, -330, z * 1.25)], 500, 900, 21); w.rod(list(L), 66, 60, 21, lambda i, *_: W.BLUE if i % 5 == 4 else PRICKLE)
        for j in range(4):
            w.part = "toe"; w.rod([hold(L[-1] + at((j - 1.5) * 24, -12, 30 + 20 * i), 480, 1100) for i in range(3)], 18, 18, 20, lambda i, *_: W.BLUE if i == 2 else POT)
    for m in (-1, 1):
        w.part = "ear"; w.rod([hold(at(640 + 20 * i, 330 + 16 * i, 60 + m * (120 + 6 * i)), 480, 1120) for i in range(4)], 62, 20, 22, lambda i, *_: W.BLUE if i == 2 else PRICKLE, normal=X)


def pot(w):
    a = at(690, 180, 70); d = W.unit(at(0.20, -0.93, 0.30)); s = W.unit(np.cross(d, X)); u = np.cross(s, d)
    for k in range(12):                                                    # widest at its ears
        r = 196 - 6.5 * k; c = a + d * (32 * k - 20); n = 26
        for i in range(n):
            t = (i + 0.5 * (k % 2)) / n * math.tau; o = s * math.cos(t) + u * math.sin(t); p = c + o * r; w.part = "pot"; w.plate(hold(p, 480, 1130), o, d, (math.tau * r / n * 0.90, 16, 28), W.BLUE if k in (3, 8) else PRICKLE if 3 < k < 8 and (i // 3) % 3 == 0 else POT)
    for i in range(30):
        t = i / 30 * math.tau; o = s * math.cos(t) + u * math.sin(t); w.part = "rim"; w.plate(hold(a + d * -46 + o * 214, 480, 1130), d, o, (43, 24, 32), W.BLUE if i % 6 == 0 else POT)
    for k in range(4):
        r = 24 + 32 * k; n = max(5, int(math.tau * r / 30)); c = a + d * (32 * 12)
        for i in range(n):
            t = i / n * math.tau; o = s * math.cos(t) + u * math.sin(t); w.part = "base"; w.plate(hold(c + o * r, 480, 1130), d, o, (27, 16, 27), W.BLUE if k == 2 else POT)


def lawn(w):
    for i in range(-14, 15):
        for j in range(-12, 13):
            x, z = 74 * i + 37 * (j % 2), 78 * j; p = at(x, -560 - 0.0002 * (x * x + z * z), z); w.part = "lawn"
            if 480 < np.linalg.norm(p) < 1104:
                w.plate(p, Y, X, (68, 9, 72), W.BLUE if (i + 2 * j) % 9 == 0 else LAWN)
                if (3 * i + 5 * j) % 3 == 0:
                    w.part = "blade"; g = W.unit(Y + X * 0.35 * math.sin(3 * i + j) + Z * 0.3 * math.cos(2 * i - j)); w.rod([p + g * (20 + 23 * q) for q in range(5)], 24, 12, 23, lambda q, *_: W.BLUE if q == 4 else LAWN, taper=lambda t: 1.25 - 0.85 * t)
    c = at(-700, -500, 420); w.part = "lid"                                # and here's the lid
    for k in range(4):
        r = 24 + 32 * k; n = max(5, int(math.tau * r / 30))
        for i in range(n):
            t = i / n * math.tau; w.plate(c + at(r * math.cos(t), 0.25 * r * math.cos(t), r * math.sin(t)), W.unit(at(-0.25, 1, 0)), at(math.cos(t), 0.25, math.sin(t)), (27, 14, 27), W.BLUE if k == 3 and i % 3 == 0 else POT)


def build(w):
    pot(w)
    hedgehog(w)
    lawn(w)
    B.first(w, "rim", "pot", "base", "lid", "toe", "ear", "leg", "prickle", "hide", "blade", "lawn")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "pot": {"pos": at(880, 40, 1020).tolist(), "target": at(690, 0, 120).tolist(), "fov": 76},
    "lid": {"pos": at(-560, -240, 1060).tolist(), "target": at(-640, -460, 360).tolist(), "fov": 76},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hedgehog", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Mouse", "Space"))]
HIVES = []
