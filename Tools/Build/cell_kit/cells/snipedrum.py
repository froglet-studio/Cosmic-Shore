"""A snipe diving round the core at dusk with two tail feathers stuck out, humming with them.

The rings are the noise.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "snipedrum"
SEED = 1456
NAME = "It Does It With Its Tail"
DESCRIPTION = "There's a goat in the sky. That's what they thought it was, for hundreds of years, they named it that in about six languages. You're in a bog, it's nearly dark, there's a bleating noise going past overhead and there isn't anybody there. It's a brown bird about as big as a sandwich. It goes up very high and then it falls over sideways, and it sticks out one feather each side of its tail, just the one, and the wind gets hold of them and they hum. A man in Sweden worked it out. He pushed the feathers into a cork and he whirled it round his head at a dinner. Nobody'd believed him till then. It'll do it all night. She's sitting in the wet with her eyes shut, and she's got a favourite."
SUBJECT = "A snipe drumming (winnowing) with its tail feathers."
PARTS = {"nucleus": "Theysaidwhen", "membrane": "Firebird", "cytoplasm": ("Birdsong", "even"), "sky": "Rushes"}
ORIGIN = {
    "maker": "living snipe, and a bog at bedtime",
    "today": "a song that somebody sits on",
    "needs": "a noise you can fly through the rings of",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SNIPE, HUM, STRAW = W.TEAMS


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


def snipe(w):
    P = curve([ring(2.05, 640, 40), ring(1.62, 690, 50), ring(1.18, 690, 60), ring(0.80, 660, 70), ring(0.50, 650, 80)], 620, 760, 20); tube_(w, P, [(0, 62), (0.25, 128), (0.6, 142), (0.88, 88), (1, 82)], "snipe", 30, 14, lambda t, f, i, q: STRAW if q % 4 == 0 and i % 5 != 4 else W.BLUE if i % 5 == 4 else SNIPE, Z)
    c = ring(0.33, 665, 90); f = W.unit(ring(0.33 - math.pi / 2, 1)); s = Z; u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (92, 92, 112), 130, (27, 15, 27), lambda i, d: STRAW if abs(d[0]) < 0.25 else SNIPE)
    N = curve([c + f * 105, ring(-0.02, 660, 95), ring(-0.36, 640, 95), ring(-0.70, 610, 95)], 590, 680, 22); w.part = "bill"; w.rod(list(N), 40, 40, 22, lambda i, *_: W.BLUE if i % 6 == 5 else STRAW, taper=lambda t: 1.2 - 0.55 * t)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.85 + u * 0.1 * m) * 98; w.part = "eye"; w.plate(e, W.unit(e - c), f, (32, 24, 32), HUM); w.plate(e + W.unit(e - c) * 18, W.unit(e - c), f, (15, 16, 15), W.BLUE)
    for m in (-1, 1):                                                      # one wing up, one wing under, flat to you
        for q in range(15):
            a0 = 1.02 + 0.05 * q; r0 = 790 if m > 0 else 575; root = ring(a0, r0, 60 + 90 * (m < 0)); sweep = 0.35 + 0.085 * q; d = W.unit(ring(a0, 1) * math.cos(sweep) + ring(a0 + math.pi / 2, 1) * math.sin(sweep) + Z * (0.05 if m > 0 else 0.0)) if m > 0 else W.unit(ring(a0 + math.pi / 2, 1) * 0.72 + Z * 0.75 + ring(a0, 0.12 - 0.05 * q))
            L = 8 + (14 - abs(q - 8)); V = [v for v in [root + d * 23 * i - ring(a0, 1) * 0.35 * i * i * (m > 0) for i in range(L)] if 500 < np.linalg.norm(v) < 1118]; w.part = "wing"
            if len(V) > 3:
                w.rod(V, 38, 13, 23, lambda i, *_, N=len(V): W.BLUE if i in (4, 9) else STRAW if i == N - 1 else SNIPE, normal=Z)
    b = ring(2.12, 640, 40); g = ring(2.12 + math.pi / 2, 1)
    for q in range(-4, 5):                                                 # just the end two do it
        out = abs(q) == 4; d = W.unit(g + ring(2.12, 1) * (0.13 * q + (0.55 * math.copysign(1, q) if out else 0))); w.part = "tail"; w.rod([hold(b + d * (50 + 22 * i), 484, 1120) for i in range(17 if out else 10)], 46 if out else 34, 18, 22, lambda i, *_, out=out: W.BLUE if i % 5 == 4 else HUM if out else SNIPE, normal=Z)


def hum(w):
    b = ring(2.75, 700, 30); g = W.unit(ring(2.95 + math.pi / 2, 1))
    for k in range(9):                                                     # round and round behind it, getting bigger
        a = 2.72 + 0.27 * k; c = ring(a, 740 - 4 * k, 20); d = ring(a + math.pi / 2, 1); o = ring(a, 1); r = 95 + 17 * k; n = 20 + 3 * k
        for i in range(n):
            t = i / n * math.tau; v = W.unit(Z - d * 0.75); p = c + (o * math.cos(t) + v * math.sin(t)) * r * (1 + 0.05 * math.sin(6 * t)); w.part = "hum"
            if 490 < np.linalg.norm(p) < 1115:
                w.plate(p, W.unit(np.cross(o, v)), o * math.cos(t) + v * math.sin(t), (math.tau * r / n * 0.84, 30, 34), W.BLUE if i % 7 == 0 else HUM)


def bog(w):
    for q in range(150):                                                   # rushes
        a = q * W.GOLDEN; r = 700 * math.sqrt((q + 0.5) / 150); b = at(r * math.cos(a), -860, r * math.sin(a)); d = W.unit(at(0.25 * math.sin(3 * q), 1, 0.25 * math.cos(2 * q))); V = [v for v in [b + d * 27 * i + at(1.2 * i * i * math.sin(q), -0.6 * i * i, 0) * 0.3 for i in range(7 + q % 7)] if 520 < np.linalg.norm(v) < 1110]; w.part = "rush"
        if len(V) > 3:
            w.rod(V, 21, 15, 27, lambda i, *_, N=len(V): W.BLUE if i == N - 2 else STRAW, taper=lambda t: 1.3 - 0.8 * t)
    for i in range(210):
        a = i * W.GOLDEN; r = 660 * math.sqrt((i + 0.5) / 210); w.part = "pool"; w.plate(at(r * math.cos(a), -885, r * math.sin(a)), Y, at(math.cos(a), 0, math.sin(a)), (66, 12, 60), W.BLUE if i % 5 == 0 else HUM if i % 3 == 0 else STRAW)


def build(w):
    snipe(w)
    hum(w)
    bog(w)
    B.first(w, "eye", "bill", "head", "tail", "snipe", "wing", "hum", "rush", "pool")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(760, 160, 900).tolist(), "target": at(620, 120, 90).tolist(), "fov": 80},
    "tail": {"pos": at(-560, 660, 940).tolist(), "target": at(-420, 560, 40).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Egret", "Mass"), ("Moth", "Time"), ("Swallow", "Charge"), ("TreeFrog", "Space"))]
HIVES = []
