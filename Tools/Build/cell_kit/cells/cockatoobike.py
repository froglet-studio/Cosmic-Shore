"""A cockatoo on a very small bicycle, on a wire, with the core between the wheels.

He's got his own helmet. He won't wear it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cockatoobike"
SEED = 1689
NAME = "He Would Like It Known That He Can Do It Backwards"
DESCRIPTION = "It's the two o'clock show. There's a macaw does roller skates, and there's one does the flags of all nations. And then they put the lights down, and there's a drum. And it's him. He's got a bicycle, it's ever so small, somebody's made it, it's got a bell. And there's a wire, and it goes from there to there. And he's got on, and he's looked at everybody. He makes sure they're all looking. And he sets off. He's got his feet going round and he's got his wings out and his hat's up, his own one, the yellow one, on his head. And there's a lady with her hand over her eyes. And he's got to the middle, and he's stopped. He's not wobbling. He's just stopped. He's ringing his bell. And the man's saying, come on, Frankie. He's not coming on. They've not clapped yet. He'll stop there till they do. He stopped there for forty minutes once, for a coach party from Hull."
SUBJECT = "A sulphur-crested cockatoo riding a miniature bicycle along a high wire in a performing parrot show."
PARTS = {"nucleus": "Parksanywhere", "membrane": "Nobodysneeze", "cytoplasm": ("Star", "even"), "sky": "Notrealatall"}
ORIGIN = {
    "maker": "a living cockatoo, and somebody who can make a small bicycle",
    "today": "a coach party who haven't clapped yet",
    "needs": "the parrot theatre, at the two o'clock show",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CROWD, BICYCLE, COCKATOO = W.TEAMS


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


def cockatoo(w):
    P = curve([at(-330, 560, 120), at(-200, 680, 130), at(0, 790, 150), at(60, 850, 170)], 640, 960, 20); tube_(w, P, [(0, 96), (0.4, 142), (0.8, 122), (1, 92)], "cockatoo", 36, 24, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else COCKATOO, Z)
    c = at(170, 860, 290); f = W.unit(at(0.66, -0.10, 0.74)); s, u = hd(w, c, f, (122, 120, 122), 220, (35, 26, 35), lambda i, d: W.BLUE if i % 17 == 0 else COCKATOO); w.part = "beak"; rd(w, [c + f * (124 + 18 * k) - u * (2 + 5.5 * k * k) for k in range(5)], 58, 52, 23, lambda k, *_: W.BLUE if k == 0 else BICYCLE, taper=lambda t: 1.15 - 0.6 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 94 + u * 26 + f * 60, W.unit(s * m + f * 0.6), u, 44, CROWD)
        for q in range(9):                                                 # he's got his wings out
            a = math.radians(38 - 13 * q); o = at(m * math.cos(a), math.sin(a), 0.10); w.part = "wing"; n = 13 - abs(q - 3); rd(w, [at(-90 + 110 * m, 740 - 13 * q, 130) + o * (60 + 27 * k) for k in range(n)], 52, 28, 27, lambda k, *_: W.BLUE if k == n - 1 or k == 3 else COCKATOO, normal=Z, taper=lambda t: 0.8 + 0.5 * t)
        L = curve([at(-140 + 60 * m, 600, 210), at(-60 + 120 * m, 520, 300), at(-60 + 60 * m, 440, 380)], 530, 900, 20); w.part = "leg"; rd(w, list(L), 48, 44, 20, lambda k, *_: W.BLUE if k % 4 == 3 else BICYCLE)
    for q in range(7):                                                     # and his hat's up, his own one
        a = math.radians(70 + 13 * q); o = f * math.cos(a) * 0.9 + u * math.sin(a) - f * 0.2; w.part = "crest"; rd(w, [c + u * 70 - f * 14 * (q - 2) + o * (40 + 24 * k) for k in range(8)], 42, 28, 24, lambda k, *_: W.BLUE if k == 7 else CROWD, normal=s)
    w.part = "tail"
    for g in range(-3, 4):
        rd(w, [at(-420 - 25 * k, 520 - 14 * k + g * (14 + 3 * k), 120) for k in range(9)], 34, 26, 27, lambda k, *_: W.BLUE if k == 8 else COCKATOO, normal=Z)


def bicycle(w):
    for m in (-1, 1):                                                      # it's ever so small, somebody's made it
        c = at(700 * m, -180, 210)
        for r, n, k, C in ((262, 44, 44, BICYCLE), (218, 34, 30, W.BLUE), (44, 9, 36, BICYCLE)):
            for i in range(n):
                a = i / n * math.tau; w.part = "tyre"; p = c + ring(a, r); w.plate(p, ring(a, 1), Z, (math.tau * r / n * 0.86, k, 54 if r > 250 else 34), C) if 484 < np.linalg.norm(p) < 1112 else None
        for q in range(12):
            a = q / 12 * math.tau; w.part = "spoke"; rd(w, [c + ring(a, 78 + 26 * k) for k in range(5)], 24, 24, 26, W.BLUE if q % 3 == 0 else BICYCLE)
    for pts in ([(-700, -180), (-560, 180), (-330, 480)], [(-330, 480), (0, 540), (420, 480)], [(700, -180), (590, 140), (450, 470), (400, 620)], [(-700, -180), (-500, -330), (-250, -520), (0, -580)], [(0, -580), (300, -500), (520, -260), (560, 60), (470, 420)]):
        L = curve([at(x, y, 210) for x, y in pts], 545, 900, 22); w.part = "frame"; rd(w, list(L), 42, 42, 22, lambda k, *_: W.BLUE if k % 9 == 4 else BICYCLE)
    w.part = "bars"; rd(w, [at(400, 640, 50 + 24 * k) for k in range(14)], 36, 36, 24, lambda k, *_: W.BLUE if k in (0, 13) else BICYCLE); w.part = "bell"; ball(w, at(420, 690, 320), (X, Y, Z), (40, 34, 40), 16, (28, 26, 28), lambda i, d: CROWD)
    w.part = "saddle"; rd(w, [at(-290 + 26 * k, 520 + 2 * k, 210) for k in range(7)], 86, 34, 26, BICYCLE, normal=Y, taper=lambda t: 1.2 - 0.7 * t)
    w.part = "wire"; rd(w, [at(-1080 + 30 * k, -466, 210) for k in range(73)], 34, 30, 30, lambda k, *_: W.BLUE if k % 6 == 0 else CROWD)


def crowd(w):                                                              # they've not clapped yet
    for j in range(4):
        for i in range(-9 + j, 10 - j):
            a = math.radians(90 + 9.5 * i + 4 * (j % 2)); r = 1010 - 95 * j; p = at(r * math.cos(a), -560 - 82 * j, r * math.sin(a) * 0.86)
            if 540 < np.linalg.norm(p) < 1060:
                w.part = "crowd"; ball(w, p + Y * 74, (X, Y, Z), (36, 40, 36), 20, (26, 24, 26), lambda q, d: W.BLUE if q % 7 == 0 else COCKATOO if (i + j) % 5 == 0 else CROWD); rd(w, [p + Y * 24 * (1 - k) for k in range(3)], 76, 48, 24, CROWD, normal=Z)
    for m in (-1, 1):
        for i in range(8):
            for j in range(15):
                x = m * (720 + 44 * i); y = 640 - 80 * j; p = at(x, y, -480 + 40 * math.sin(1.5 * i)); w.part = "curtain"
                if 560 < np.linalg.norm(p) < 1100:
                    w.plate(p, W.unit(Z + X * 0.5 * math.cos(1.5 * i)), Y, (42, 22, 75), W.BLUE if i == 0 or j == 0 else CROWD)


def build(w):
    cockatoo(w)
    bicycle(w)
    crowd(w)
    B.first(w, "eye", "beak", "crest", "head", "bell", "bars", "leg", "wing", "cockatoo", "tail", "saddle", "wire", "tyre", "spoke", "frame", "crowd", "curtain")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 860, 1160).tolist(), "target": at(60, 740, 200).tolist(), "fov": 80},
    "wheel": {"pos": at(-860, -60, 1160).tolist(), "target": at(-420, -60, 180).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Moth", "Time"), ("Butterfly", "Charge"), ("Swallow", "Space"))]
HIVES = []
