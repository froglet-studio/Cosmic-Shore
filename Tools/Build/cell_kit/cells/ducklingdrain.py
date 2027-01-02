"""Straight down a drain, with the core at the bottom, and seven ducklings going round it, and somebody's arm.

He's got six. He's counting them again.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "ducklingdrain"
SEED = 1654
NAME = "She Says There Were Eight"
DESCRIPTION = "She'd got them over the road. She'd done it very well, she'd waited for the bus. And she stepped up on the kerb and they all came after her, and there's a drain. So it's her, and then it's plip, plip, plip, plip. She's gone back. She's walking round and round it and she's shouting. And a lady's put her shopping down and stopped the traffic, and somebody's rung the fire brigade, and they came, they came with the light on. There's six big men lying on their fronts in the road in their helmets. He's got his arm down it up to here. And they won't come. They've gone up the pipe. So he's got his phone out, he's found a duck, he's got it to go quack. And they come round the corner, look, all in a line. One. He puts it in his helmet. Two. She's got her foot on his neck. And he's sat back, he's soaked, he says, seven, that's the lot. And she's stood there looking down the hole."
SUBJECT = "Living mallard ducklings down a street drain being rescued by firemen."
PARTS = {"nucleus": "Kickfromthehip", "membrane": "Sewers", "cytoplasm": ("Duckling", "even"), "sky": "Well"}
ORIGIN = {
    "maker": "living mallard ducklings, and a kerb",
    "today": "six men lying on their fronts",
    "needs": "under the corner of Station Road, just gone four",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DRAIN, FIREMAN, DUCK = W.TEAMS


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


def eye_(w, c, o, u, k, dark, tag="eye"):
    w.part = tag; w.plate(c, o, u, (k, 22, k), dark); w.plate(c + o * 22, o, u, (k * 0.5, 17, k * 0.5), W.BLUE)


def disc_(w, c, n, r, col, tag, m=10, th=14):
    """a flat round of two rows"""
    g = W.unit(np.cross(n, Y + X * 0.013)); h = np.cross(g, n); w.part = tag
    for rr, k in ((0.72, m), (0.28, max(4, m // 3))):
        for i in range(k):
            e = i / k * math.tau; o = g * math.cos(e) + h * math.sin(e); p = c + o * r * rr
            if 484 < np.linalg.norm(p) < 1135:
                w.plate(p, n, o, (math.tau * r * rr / k * 0.88, th, r * 0.42), col)


def man_(w, b, k, f, coat, skin, tag):
    """somebody standing: b the hem of the coat, k how tall the coat is, f where they look"""
    s = W.unit(np.cross(Y, f)); n = max(3, int(k / 34))
    for j in range(n):
        t = j / (n - 1); r = k * (0.33 - 0.13 * t)
        m = max(8, int(math.tau * r / 38))
        for i in range(m):
            a = i / m * math.tau; o = s * math.cos(a) + f * math.sin(a); p = b + Y * k * t + o * r; w.part = tag
            if 484 < np.linalg.norm(p) < 1130:
                w.plate(p, o, Y, (math.tau * r / m * 0.86, 20, k / (n - 1) * 0.84), W.BLUE if j == n - 2 and i % 3 == 0 else coat)
    h = b + Y * k * 1.26; w.part = tag + "face"; ball(w, h, (s, Y, f), (k * 0.15, k * 0.18, k * 0.16), 46, (k * 0.09, 17, k * 0.09), lambda i, d: coat if d[1] > 0.35 or d[2] < -0.3 else skin); return h, s


def hd(w, c, f, R, n, k, look, part="head"):
    """a round head that looks along f; gives back its side and its up"""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part; ball(w, c, (s, u, f), R, n, k, look); return s, u


def duckling(w, a, r, z, k, q):
    o = ring(a, 1); f = ring(a + math.pi / 2, 1); c = o * r + Z * z; n = Z
    P = curve([c - f * k * 1.05 + n * k * 0.22, c - f * k * 0.45, c + f * k * 0.25, c + f * k * 0.72 + n * k * 0.20], 520, 1080, k * 0.17); tube_(w, P, [(0, k * 0.12), (0.3, k * 0.50), (0.65, k * 0.54), (1, k * 0.30)], "duckling", k * 0.24, 17, lambda t, g, i, q1: W.BLUE if i % 5 == 4 else DUCK, n)
    h = hold(c + f * k * 0.92 + n * k * 0.42 - o * k * 0.10, 500, 1085); g = W.unit(f * 0.9 - o * 0.35 + n * 0.25); s = W.unit(np.cross(n, g)); u = np.cross(g, s); w.part = "head"; ball(w, h, (s, u, g), (k * 0.36, k * 0.35, k * 0.40), 60, (k * 0.17, 16, k * 0.17), lambda i, d: W.BLUE if i % 9 == 0 else DUCK); w.part = "bill"; w.rod([h + g * k * (0.44 + 0.13 * i) - u * k * 0.05 for i in range(3)], k * 0.30, k * 0.13, k * 0.13, FIREMAN, normal=u)
    for m in (-1, 1):
        eye_(w, h + s * m * k * 0.31 + u * k * 0.12 + g * k * 0.12, W.unit(s * m + u * 0.5), g, k * 0.17, FIREMAN); w.part = "stub"; rd(w, [c + np.cross(n, f) * m * k * (0.50 + 0.07 * i) - f * k * (0.05 + 0.18 * i) + n * k * 0.14 for i in range(3)], k * 0.36, 20, k * 0.18, lambda i, *_: W.BLUE if i == 2 else DUCK, normal=n, taper=lambda t: 1.2 - 0.6 * t)


def arm(w):
    A = curve([at(-640, 640, 640), at(-600, 420, 560), at(-560, 180, 440), at(-600, -40, 330)], 640, 1110, 23); tube_(w, A, [(0, 120), (0.6, 92), (1, 70)], "arm", 38, 16, lambda t, f, i, q: W.BLUE if i % 6 in (4, 5) else FIREMAN, Z); e = A[-1]; w.part = "finger"
    for q in range(4):
        a = -0.9 + 0.5 * q; rd(w, [e + at(-26 + 36 * q + 9 * (q - 1.5) * k * 0.4, -60 - 27 * k, 20 - 2.0 * k * k) for k in range(5)], 32, 32, 28, FIREMAN)
    c = at(700, 660, 330); w.part = "helmet"                               # he puts it in his helmet
    for j in range(5):
        r = 172 * math.cos(math.radians(16 * j)); z = -150 * math.sin(math.radians(16 * j))
        n = int(math.tau * r / 44)
        for i in range(n):
            a = i / n * math.tau; o = ring(a, 1); p = c + o * r + Z * z
            if 500 < np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(o - Z * 0.3 * j), Z, (math.tau * r / n * 0.86, 20, 42), W.BLUE if j == 0 else FIREMAN)


def drain(w):
    for j in range(9):                                                     # straight down
        z = 540 - 110 * j; R = math.sqrt(max(0, 1085 ** 2 - z * z)); r = min(1010, R); n = 46
        for i in range(n):
            a = (i + 0.5 * (j % 2)) / n * math.tau; p = ring(a, r, z); w.part = "brick"
            if j % 2 == 0 or i % 3:
                w.plate(p, W.unit(ring(a, -1)), Z, (math.tau * r / n * 0.90, 7, 98), W.BLUE if (i + 2 * j) % 7 == 0 else DRAIN)
    for i in range(330):                                                   # and there's a bit of water
        a = i * W.GOLDEN; r = math.sqrt(500 ** 2 + (960 ** 2 - 500 ** 2) * (i + 0.5) / 330); p = ring(a, r, -120 + 18 * math.sin(r / 34)); w.part = "water"; w.plate(p, W.unit(Z + ring(a, 0.35 * math.cos(r / 34))), ring(a + math.pi / 2, 1), (40, 8, 64), W.BLUE if int(r / 60) % 3 == 0 else DRAIN)
    c = at(0, -930, -60); w.part = "pipe"                                  # they've gone up the pipe
    for i in range(20):
        a = i / 20 * math.tau; p = c + ring(a, 140)
        if np.linalg.norm(p) < 1112:
            w.plate(p, Z, ring(a, 1), (38, 60, 50), W.BLUE if i % 2 else FIREMAN)
    for q in range(9):                                                     # there's a ladder, nobody's thought of the ladder
        z = 520 - 92 * q; R = min(930, math.sqrt(1040 ** 2 - z * z)); a0 = math.radians(48); w.part = "rung"; rd(w, [ring(a0, R, z) + ring(a0 + math.pi / 2, 1) * 40 * k for k in range(-3, 4)], 34, 34, 39, W.BLUE if q % 3 == 2 else FIREMAN)
        for m in (-1, 1):
            rd(w, [ring(a0, R, z + 30 * k) + ring(a0 + math.pi / 2, 1) * 150 * m for k in (-1, 0, 1)], 34, 40, 30, FIREMAN)


def build(w):
    for q in range(6):
        a = math.radians(-78 + 51 * q); duckling(w, a, 770 + 24 * math.sin(2 * q), 90, 225, q) if q != 5 else None
    duckling(w, math.radians(176), 760, 150, 205, 6)
    arm(w)
    drain(w)
    B.first(w, "eye", "bill", "head", "stub", "duckling", "finger", "helmet", "arm", "rung", "pipe", "brick", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "duck": {"pos": at(760, -200, 1120).tolist(), "target": at(620, -120, 60).tolist(), "fov": 80},
    "arm": {"pos": at(-560, 520, 1160).tolist(), "target": at(-560, 120, 280).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Crayfish", "Time"), ("Mouse", "Charge"), ("Moth", "Space"))]
HIVES = []
