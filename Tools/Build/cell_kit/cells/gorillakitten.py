"""A very big gorilla with her arms round the core and a very small kitten, and a sink that's come off the wall.

She picked it out herself. It hadn't got a tail either.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "gorillakitten"
SEED = 1686
NAME = "She Said the Cat Did It"
DESCRIPTION = "She can talk, with her hands. She's got about a thousand words. And it's her birthday, and they've said what do you want, and she's said, cat. So they've got her a toy one. Well. She didn't speak to them. So they've brought three kittens round in a box, and she's had a look at all of them, and blown in their faces, and she's picked that one, and she's called it All Ball. She carries it about. She puts it on her back like it's a baby gorilla and it falls off. She'd never hurt it. It bites her. She says it's a bad cat, it bites, and then she has it back. And one day they've been out, and they've come in, and the sink's off the wall. It's a steel one. It's been bolted. And there's her, and there's the kitten. And they've said, who did that. And she's looked at them, and she's looked at the kitten, and she's gone, cat did it. With her hands. She'd got the tap in one of them."
SUBJECT = "Koko the western lowland gorilla who learned sign language, her pet kitten All Ball, and the sink she tore off the wall and blamed on the cat."
PARTS = {"nucleus": "Bud", "membrane": "Itwaslikethat", "cytoplasm": ("Petal", "even"), "sky": "Afteryounow"}
ORIGIN = {
    "maker": "a living gorilla, a kitten, and somebody who taught her to sign",
    "today": "somebody asking who did that",
    "needs": "a caravan in the hills near San Francisco, in 1984",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
KITTEN, SINK, GORILLA = W.TEAMS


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


def gorilla(w):
    P = curve([at(0, -420, -330), at(0, -60, -480), at(0, 330, -400), at(0, 560, -190)], 480, 900, 24); tube_(w, P, [(0, 330), (0.5, 390), (0.85, 330), (1, 220)], "gorilla", 54, 13, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 29 == 0 else GORILLA, X)
    c = at(30, 745, 30); f = W.unit(at(0.10, -0.12, 0.99)); s, u = hd(w, c, f, (236, 238, 200), 430, (46, 15, 46), lambda i, d: W.BLUE if i % 23 == 0 else GORILLA)
    w.part = "brow"; rd(w, [c + s * (-148 + 37 * k) + u * (80 + 14 * math.cos((k - 4) * 0.5)) + f * (216 - 2.2 * (k - 4) ** 2) for k in range(9)], 62, 48, 36, GORILLA); w.part = "mouthpiece"; ball(w, c + f * 180 - u * 92, (s, u, f), (136, 100, 104), 120, (32, 30, 32), lambda i, d: W.BLUE if abs(d @ u + 0.25) < 0.10 else SINK); w.part = "nose"
    for m in (-1, 1):
        ball(w, c + f * 282 + s * m * 44 - u * 40, (s, u, f), (32, 24, 24), 9, (24, 24, 24), lambda i, d: GORILLA); eye_(w, c + s * m * 80 + u * 26 + f * 206, W.unit(f + s * m * 0.15), u, 42, KITTEN); w.part = "ear"; rd(w, [c + s * m * 246 + u * (50 - 24 * i) for i in range(4)], 34, 46, 24, lambda i, *_: W.BLUE if i == 0 else SINK)
        A = curve([at(330 * m, 470, -170), at(620 * m, 260, 60), at(640 * m, -60, 330), at(390 * m, -330, 520), at(130 * m, -400, 590)], 560, 900, 23); w.part = "arm"; tube_(w, A, [(0, 142), (0.5, 104), (1, 82)], "arm", 42, 13, lambda t, f1, i, q: W.BLUE if i % 8 == 7 else GORILLA, Z)
        for g in range(4):
            w.part = "finger"; rd(w, [at((104 - 22 * k) * m, -340 - 40 * g, 652 + 6 * k) for k in range(5)], 34, 34, 23, lambda k, *_: W.BLUE if k == 4 else SINK)
        L = curve([at(300 * m, -500, -150), at(620 * m, -560, 160), at(520 * m, -720, 440)], 600, 1000, 24); w.part = "leg"; tube_(w, L, [(0, 130), (1, 84)], "leg", 42, 12, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else GORILLA, Z)


def kitten(w):
    c = at(-400, 640, 380); f = W.unit(at(-0.25, 0.05, 1)); s, u = hd(w, c, f, (112, 98, 98), 160, (32, 34, 32), lambda i, d: W.BLUE if i % 13 == 0 else KITTEN)   # she puts it on her back and it falls off
    w.part = "kitten"; rd(w, [c + at(-10 - 9 * k, -112 - 26 * k, -40 - 6 * k) for k in range(7)], 128, 112, 26, lambda k, *_: W.BLUE if k % 3 == 1 else KITTEN, taper=lambda t: 0.85 + 0.35 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 46 + u * 14 + f * 94, f, u, 44, GORILLA); w.part = "ear"; rd(w, [c + s * m * (66 + 6 * i) + u * (86 + 23 * i) for i in range(4)], 66, 32, 23, KITTEN, normal=f, taper=lambda t: 1.1 - 0.8 * t); w.part = "paw"; rd(w, [c + s * m * 60 - u * (100 + 24 * i) + f * (40 + 10 * i) for i in range(5)], 36, 36, 24, lambda i, *_: W.BLUE if i == 4 else KITTEN)


def sink(w):
    c = at(700, -330, 560); n = W.unit(at(0.25, 0.55, 0.8)); s = W.unit(np.cross(Y, n)); u = np.cross(n, s)   # it's a steel one, it's been bolted
    for i in range(-5, 6):
        for j in range(-4, 5):
            e = abs(i) == 5 or abs(j) == 4; p = c + s * i * 40 + u * j * 40 + n * (46 if e else 1.3 * (i * i + j * j) - 24); w.part = "sink"
            if np.linalg.norm(p) < 1110:
                w.plate(p, n, s, (36, 28, 36), W.BLUE if e and (i + j) % 3 == 0 else SINK)
    w.part = "tap"; rd(w, [c + u * (190 + 60 * math.sin(0.45 * k)) + n * (60 + 26 * k) - u * 5 * k for k in range(7)], 34, 34, 25, lambda k, *_: W.BLUE if k == 6 else SINK)
    for i in range(-13, 14):
        for j in range(-13, 14):
            p = at(82 * i, -860, 82 * j)
            if np.linalg.norm(p) < 1100:
                w.part = "floor"; w.plate(p, Y, X, (77, 26, 77), W.BLUE if (i + 2 * j) % 7 == 0 else SINK if (i + j) % 2 else KITTEN)
    for q in range(7):                                                     # the bolts
        a = q * 0.9; w.part = "bolt"; ball(w, at(700 + 110 * math.cos(a), -30 + 34 * q, 480 + 60 * math.sin(a)), (X, Y, Z), (30, 30, 30), 8, (24, 24, 24), lambda i, d: SINK)
    w.part = "wool"
    for x, y, z in ((-740, -600, 380), (-580, -700, 480), (-800, -520, 120)):   # she'd got it some wool
        ball(w, at(x, y, z), (X, Y, Z), (86, 86, 86), 90, (30, 32, 30), lambda i, d: W.BLUE if abs(d @ Y) < 0.13 else KITTEN)


def build(w):
    gorilla(w)
    kitten(w)
    sink(w)
    B.first(w, "nose", "eye", "brow", "mouthpiece", "ear", "head", "paw", "kitten", "finger", "tap", "sink", "bolt", "arm", "leg", "wool", "gorilla", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-200, 720, 1240).tolist(), "target": at(-90, 600, 200).tolist(), "fov": 76},
    "sink": {"pos": at(640, -120, 1260).tolist(), "target": at(480, -260, 300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Mouse", "Time"), ("Beetle", "Charge"), ("Moth", "Space"))]
HIVES = []
