"""A small rhino and a lamb asleep round the core, top to tail.

They each think the other one's the same as them.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "rhinolamb"
SEED = 1657
NAME = "They Each Think the Other One Is the Same as Them"
DESCRIPTION = "He was four months, he was found stood next to her, he wouldn't leave. So they'd got him in a barn with a heat lamp, and he wouldn't have the bottle. He just walked round and round and he cried. It's a squeak. You wouldn't think it, it's like a door. And somebody's got a lamb, it's lost its mum as well, it's called Lammie. So they've put her in. And she went straight up to him and bit him on the ear. And that was that. He had the bottle. They'd both have it at once, there's milk all up the walls. And he does what she does. She jumps, they do, they go straight up in the air off all four feet. So he's had a go. He's twenty-two stone. The whole barn went. And at night she gets on top, because he's warm, and he's got his chin on the straw, and there's a girl sat in the corner with a flask, she's on till six. And one of them has a dream and all eight feet go."
SUBJECT = "A living orphan white rhinoceros calf, Gertjie, asleep with a lamb."
PARTS = {"nucleus": "Wrestlers", "membrane": "Catasleep", "cytoplasm": ("Rightofway", "even"), "sky": "Notinthemood"}
ORIGIN = {
    "maker": "a living white rhino calf, and a lamb",
    "today": "a girl in the corner with a flask",
    "needs": "a barn at Hoedspruit, at about two in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STRAW, LAMB, RHINO = W.TEAMS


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


def rhino(w):
    P = curve([ring(math.radians(a), r, z) for a, r, z in ((118, 760, 60), (150, 770, 90), (185, 790, 110), (225, 790, 120), (262, 770, 130), (296, 760, 150), (322, 760, 180))], 640, 960, 24); tube_(w, P, [(0, 120), (0.15, 196), (0.5, 224), (0.8, 204), (1, 150)], "rhino", 48, 15, lambda t, f, i, q: W.BLUE if i % 11 in (9, 10) else RHINO, Z)
    c = ring(math.radians(342), 790, 250); f = W.unit(ring(math.radians(342 + 78), 1) * 0.94 + Z * 0.30 + ring(math.radians(342), -0.12)); s = W.unit(np.cross(ring(math.radians(342), 0.85) + Z * 0.55, f)); u = np.cross(f, s); w.part = "head"
    ball(w, c, (s, u, f), (150, 134, 170), 300, (38, 15, 38), lambda i, d: W.BLUE if i % 14 == 0 else RHINO); w.part = "muzzle"; M = [hold(c + f * (150 + 26 * i) - u * (12 + 2 * i), 500, 1100) for i in range(7)]; w.rod(M, 206, 150, 26, lambda i, *_: LAMB if i == 6 else W.BLUE if i == 3 else RHINO, normal=u, taper=lambda t: 0.98 + 0.12 * t); w.part = "horn"
    rd(w, [hold(M[4] + u * (84 + 24 * i) + f * 5 * i, 500, 1130) for i in range(4)], 82, 70, 24, W.BLUE, taper=lambda t: 1.15 - 0.75 * t); rd(w, [M[1] + u * (92 + 20 * i) for i in range(2)], 56, 50, 20, W.BLUE)
    for m in (-1, 1):
        w.part = "lid"; w.rod([c + s * m * (122 + 4 * abs(k)) + f * (66 + 18 * k) + u * (56 - 5 * k * k) for k in range(-2, 3)], 22, 26, 18, LAMB); w.part = "ear"; rd(w, [hold(c + s * m * (92 + 14 * i) + u * (112 + 25 * i) - f * (56 + 8 * i), 500, 1125) for i in range(5)], 74, 26, 27, lambda i, *_: W.BLUE if i in (1, 2) else RHINO, normal=f, taper=lambda t: 0.75 + 0.6 * math.sin(math.pi * (0.1 + 0.8 * t)))
        w.part = "nostril"; w.plate(M[6] + s * m * 60 + f * 22 + u * 16, f, u, (40, 16, 30), RHINO)
    for a, r2 in ((172, 1010), (200, 1030), (278, 1010), (302, 1030)):     # all eight feet go
        b = ring(math.radians(a), 860, 200); d = W.unit(ring(math.radians(a), 0.35) + Z * 0.5 + ring(math.radians(a - 80), 0.6)); L = [hold(b + d * 30 * i, 600, 1080) for i in range(8)]; w.part = "leg"; rd(w, L, 124, 112, 31, lambda i, *_: LAMB if i == 7 else W.BLUE if i == 4 else RHINO, taper=lambda t: 1.1 - 0.15 * t)
    w.part = "tail"; rd(w, [ring(math.radians(112 - 3.4 * i), 830 + 12 * i, 90 + 14 * i) for i in range(6)], 30, 28, 44, lambda i, *_: W.BLUE if i > 3 else RHINO)


def lamb(w):
    for q, (a, r, z, k) in enumerate(((86, 700, 150, 150), (66, 720, 170, 172), (45, 735, 180, 165), (27, 740, 200, 128))):
        c = ring(math.radians(a), r, z)
        for i, d in enumerate(W.fibonacci(150)):                           # it's all curls
            p = c + d * k; w.part = "fleece"
            if 490 < np.linalg.norm(p) < 1112:
                w.plate(p, d, np.cross(d, Y + X * 0.3), (34, 40 + 12 * (i % 2), 34), W.BLUE if i % 3 == 0 else LAMB)
    c = ring(math.radians(99), 700, 330); f = W.unit(at(-0.72, -0.10, 0.68)); s, u = hd(w, c, f, (86, 88, 104), 130, (28, 18, 28), lambda i, d: LAMB, "lambhead"); w.part = "nose"; rd(w, [c + f * (98 + 19 * i) - u * 12 for i in range(4)], 78, 62, 19, lambda i, *_: RHINO if i == 3 else W.BLUE, taper=lambda t: 1.1 - 0.4 * t)
    for m in (-1, 1):
        w.part = "lid"; w.rod([c + s * m * 80 + f * (36 + 13 * k) + u * (24 - 5 * k * k) for k in range(-2, 3)], 16, 22, 13, RHINO); w.part = "lambear"; rd(w, [c + s * m * (88 + 25 * i) + u * (34 - 12 * i) - f * 16 for i in range(5)], 48, 20, 25, lambda i, *_: W.BLUE if i == 2 else LAMB, normal=f, taper=lambda t: 1.1 - 0.5 * t)
    for a in (78, 60, 40, 30):
        b = ring(math.radians(a), 860, 260); w.part = "lambleg"; rd(w, [hold(b + ring(math.radians(a), 1) * 25 * i + Z * 6 * i, 600, 1100) for i in range(8)], 46, 42, 26, lambda i, *_: W.BLUE if i > 5 else LAMB)


def barn(w):
    for i in range(620):
        a = i * W.GOLDEN; r = math.sqrt(470 ** 2 + (1060 ** 2 - 470 ** 2) * (i + 0.5) / 620); p = ring(a, r, -210 + 22 * math.sin(5 * i)); w.part = "straw"
        if 488 < np.linalg.norm(p) < 1106:
            w.plate(p, W.unit(Z + ring(2.3 * i, 0.3)), ring(1.9 * i, 1), (20, 22, 104), W.BLUE if i % 6 == 0 else STRAW)
    b = ring(math.radians(232), 1000, 260) * 1.0; b = at(560, -790, 330); w.part = "bottle"; g = W.unit(at(-0.5, 0.3, 0.6)); rd(w, [hold(b + g * 27 * i, 500, 1110) for i in range(9)], 82, 82, 27, lambda i, *_: LAMB if i > 6 else W.BLUE if i in (2, 4) else STRAW, taper=lambda t: 1.0 if t < 0.7 else 0.5)


def build(w):
    rhino(w)
    lamb(w)
    barn(w)
    B.first(w, "lid", "horn", "nostril", "muzzle", "ear", "head", "nose", "lambear", "lambhead", "lambleg", "fleece", "leg", "rhino", "tail", "bottle", "straw")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "rhino": {"pos": at(820, -60, 1180).tolist(), "target": at(700, -140, 240).tolist(), "fov": 78},
    "lamb": {"pos": at(120, 800, 1160).tolist(), "target": at(180, 640, 220).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Egret", "Time"), ("Moth", "Charge"), ("Beetle", "Space"))]
HIVES = []
