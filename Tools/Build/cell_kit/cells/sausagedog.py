"""Looking down on a sausage dog going round the core, and he's nearly caught up with himself.

His back end's still in the kitchen.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sausagedog"
SEED = 1663
NAME = "He Gets There Before the Rest of Him"
DESCRIPTION = "He's a sausage dog. He's got a front and he's got a back, and there's a lot of him that's just getting from the one to the other. And the front's heard the biscuit tin. So that's off. And there's a chair leg, and it's gone round that. And you can see it arriving, down the middle of him, it's like the news coming through, and the back legs go, oh, right, and then they set off. And he's got a coat on. She knitted it. She'd done it for a normal dog and she just kept going, it's got eleven stripes in it, she ran out of the blue. And they were for badgers. They'd go down the hole, and you'd have the back end up here with a chap holding on to it. He's never met a badger. He's met a hedgehog, he was very upset. He can't do stairs, he gets half of him on one and there's nowhere to put the rest. And he's come round the chair and there's a tail. It's going away from him. And he thinks, hello, who's this."
SUBJECT = "dachshund in a striped knitted coat curled round a chair leg after its own tail"
PARTS = {"nucleus": "Itsaysitonthemenu", "membrane": "Justtheonebiscuit", "cytoplasm": ("Bone", "shell"), "sky": "Hush"}
ORIGIN = {
    "maker": "a living sausage dog, and a chair leg",
    "today": "somebody with a lot of wool",
    "needs": "a kitchen and part of a hall",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
RUG, COAT, DOG = W.TEAMS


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


def dog(w):
    P = [ring(math.radians(118 + 298 * i / 150), 690 + 14 * math.sin(i / 11), 250 + 20 * math.sin(i / 25)) for i in range(151)]; P = np.array(P[8:]); n = len(P)
    tube_(w, P, [(0, 112), (0.1, 138), (0.5, 122), (0.88, 132), (1, 84)], "dog", 40, 17, lambda t, f, i, q: (W.BLUE if (i // 5) % 2 else COAT) if 0.17 < t < 0.76 else W.BLUE if i % 9 == 8 else DOG, Z)   # it's got eleven stripes in it
    a0 = math.radians(118 + 298 * 8 / 150); t0 = -W.unit(P[2] - P[0]); c = P[0] + t0 * 156 + Z * 60; f = W.unit(t0 + Z * 0.25); s = W.unit(np.cross(Z, f)); u = np.cross(f, s); w.part = "head"
    ball(w, c, (s, u, f), (136, 120, 156), 270, (33, 17, 33), lambda i, d: W.BLUE if i % 14 == 0 else DOG); w.part = "snout"; w.rod([c + f * (138 + 21 * i) - u * 8 + W.unit(at(0, 0, 1)) * 0 for i in range(8)], 106, 88, 21, lambda i, *_: COAT if i == 7 else W.BLUE if i == 3 else DOG, normal=u, taper=lambda t: 1.2 - 0.5 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 74 + u * 96 + f * 76, W.unit(u + s * m * 0.5), f, 40, COAT); w.part = "ear"
        E = [c + s * m * (126 + 25 * i) + u * (66 - 9 * i) - f * (18 + 15 * i) for i in range(7)]; rd(w, E, 104, 22, 28, lambda i, *_: W.BLUE if i % 3 == 2 else COAT if False else DOG, normal=W.unit(u + s * m * 0.3), taper=lambda t: 0.8 + 0.5 * math.sin(3 * t))
    for k, q in ((14, 1), (30, 0), (n - 34, 1), (n - 18, 0)):              # and the back legs go, oh, right
        for m in (-1, 1):
            o = W.unit(P[k]); d = W.unit(P[k + 1] - P[k - 1]); L = [P[k] + o * m * (128 + 25 * i) - d * (18 * i * (1 if q else -0.6)) - Z * 40 for i in range(5)]
            if (m > 0) == bool(q):
                w.part = "leg"; rd(w, L, 74, 62, 26, lambda i, *_: W.BLUE if i == 4 else DOG)
    t1 = W.unit(P[-1] - P[-4]); T = curve([P[-1] + t1 * 30, P[-1] + t1 * 130 + W.unit(P[-1]) * 50, P[-1] + t1 * 210 + W.unit(P[-1]) * 150 + Z * 30], 520, 1100, 20); w.part = "tail"; w.rod(list(T), 56, 50, 20, lambda i, *_: W.BLUE if i % 4 == 3 else DOG, taper=lambda t: 1.3 - 0.9 * t)


def rug(w):
    for r, k in ((500, 60), (566, 60), (632, 60), (698, 60), (764, 60), (830, 60), (896, 60), (962, 60)):
        n = int(math.tau * r / 72)
        for i in range(n):
            p = ring(i / n * math.tau, r, -330); w.part = "rug"
            if np.linalg.norm(p) < 1104:
                w.plate(p, Z, ring(i / n * math.tau, 1), (66, 14, 58), W.BLUE if r in (632, 896) else COAT if r == 764 else RUG)
    for i in range(90):
        a = i / 90 * math.tau; w.part = "fringe"; w.plate(ring(a, 1016, -330), Z, ring(a, 1), (24, 14, 46), RUG if i % 2 else W.BLUE)
    b = at(-870, -430, 60)                                                 # and there's a biscuit tin
    for j in range(4):
        for i in range(16):
            a = i / 16 * math.tau; p = b + ring(a, 128, 44 * j - 200); w.part = "tin"; w.plate(p, ring(a, 1), Z, (43, 24, 40), W.BLUE if j == 2 else RUG) if np.linalg.norm(p) < 1110 else None
    for q in range(5):
        w.part = "biscuit"; p = at(-560 - 60 * (q % 3), -760 + 50 * q, -240); ball(w, p, (X, Y, Z), (40, 40, 16), 12, (34, 18, 34), lambda i, d: DOG)
    c = at(790, 560, -60); w.part = "wool"; ball(w, c, (X, Y, Z), (128, 128, 128), 190, (36, 18, 36), lambda i, d: W.BLUE if i % 5 == 0 else COAT); Q = curve([c - X * 130 - Y * 40, at(560, 420, -230), at(300, 690, -240), at(60, 560, -250), at(-200, 640, -240)], 500, 1100, 24); w.part = "yarn"; w.rod(list(Q), 26, 22, 24, COAT)
    for m in (-1, 1):
        w.part = "needle"; rd(w, [c + at(m * 26 * k, 26 * k, 60) + Z * 80 for k in range(-3, 8)], 22, 22, 34, W.BLUE)


def build(w):
    dog(w)
    rug(w)
    B.first(w, "eye", "snout", "ear", "head", "tail", "leg", "dog", "needle", "wool", "yarn", "biscuit", "tin", "fringe", "rug")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-420, 760, 1120).tolist(), "target": at(-300, 560, 120).tolist(), "fov": 80},
    "tail": {"pos": at(760, -560, 1000).tolist(), "target": at(420, -420, 60).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Beetle", "Time"), ("Moth", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
