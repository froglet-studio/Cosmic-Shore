"""Looking down on a big dog asleep on the floor of an underground train, all the way round the core, with everybody's shoes round the outside.

It gets off at the same stop every day. It goes to work.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "metrodog"
SEED = 1595
NAME = "It Knows Which Stop"
DESCRIPTION = "There's about five hundred of them live down there, and there's twenty or so have worked out the trains. They live out at the end where it's quiet, and there's factories, and in the morning they come in with everybody else. They wait on the platform. They let people off. They like the front carriage or the back one, there's fewer feet. And it gets on, and it has a look round, and it lies down in the middle of the floor, and that's a full train, it's ten past eight, and everybody just stands round it. They read their paper over the top of it. It's fast asleep. It's got one ear up. And there's a lady says the name of the station, it's a lady going into town and a man coming home, they've got that sorted out, and it doesn't move, and it doesn't move, and then it gets up. That's the one. That's the one with the kebabs. It'll do the crowds till five. It looks sad at people. And then it goes home, and if it's nodded off and missed its stop, it gets out, and it crosses over."
SUBJECT = "Moscow metro stray dog commuting by underground train, asleep on the carriage floor among passengers' shoes."
PARTS = {"nucleus": "Kennel", "membrane": "Grandhotel", "cytoplasm": ("Spark", "streams"), "sky": "Lanterns"}
ORIGIN = {
    "maker": "a living dog, and a lot of commuters",
    "today": "somebody who lets people off first",
    "needs": "the front carriage at Novoslobodskaya, at ten past eight",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FLOOR, SHOE, DOG = W.TEAMS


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


def dog(w):
    P = curve([ring(math.radians(60 - 268 * t), 640 + 20 * math.sin(math.pi * t), 60) for t in np.linspace(0, 1, 18)], 590, 720, 21); tube_(w, P, [(0, 120), (0.15, 150), (0.45, 158), (0.8, 146), (1, 90)], "dog", 34, 9, lambda t, f, i, q: W.BLUE if i % 7 == 6 else DOG, Z)
    a = math.radians(92); c = ring(a, 670, 190); f = W.unit(ring(math.radians(92 + 84), 1)); u = W.unit(Z); u = W.unit(u - f * (u @ f)); s = np.cross(u, f); w.part = "head"; ball(w, c, (s, u, f), (146, 122, 176), 320, (31, 14, 31), lambda i, d: W.BLUE if i % 14 == 0 else DOG)
    w.part = "muzzle"; w.rod([c + f * (156 + 26 * i) - u * (10 + 3 * i) for i in range(8)], 176, 110, 26, lambda i, *_: DOG, normal=u, taper=lambda t: 1.12 - 0.42 * t); w.part = "nose"; w.plate(c + f * 366 - u * 16, W.unit(f + u * 0.5), s, (70, 60, 96), SHOE)
    for m in (-1, 1):
        o = W.unit(s * m * 0.50 + u * 0.72 + f * 0.48); w.part = "eye"; w.rod([c + o * 168 + f * 19 * k - o * 3 * k * k for k in (-1, 0, 1)], 30, 26, 24, SHOE, normal=o)
        V = [c + s * m * (128 + 27 * i) + u * (70 - 5 * i) - f * (50 + (22 * i if m > 0 else 4 * i)) for i in range(7)]; w.part = "ear"; rd(w, V, 118, 20, 28, lambda i, *_: W.BLUE if i > 4 else DOG, normal=u, taper=lambda t: 1.2 - 0.8 * t)      # it's got one ear up
    T = [ring(math.radians(-210 - 3.4 * i), 740 + 26 * i, 90) for i in range(11)]; w.part = "tail"; w.rod(T, 78, 74, 58, lambda i, *_: W.BLUE if i > 8 or i % 4 == 3 else DOG, taper=lambda t: 0.8 + 0.5 * math.sin(math.pi * t))
    for K in ([ring(math.radians(50), 760, 20), ring(math.radians(38), 860, 0), ring(math.radians(22), 850, 10)], [ring(math.radians(64), 560, 120), ring(math.radians(80), 520, 160), ring(math.radians(97), 505, 190)], [ring(math.radians(-172), 780, 20), ring(math.radians(-160), 870, 0), ring(math.radians(-145), 850, 10)]):
        A = curve(K, 500, 1000, 22); w.part = "leg"; w.rod(list(A), 76, 66, 22, lambda i, *_: W.BLUE if i > len(A) - 3 or i % 6 == 5 else DOG)


def shoes(w):
    for q in range(15):                                                    # everybody just stands round it
        a = math.radians(8 + 24 * q); r = 985; o = ring(a, 1); g = ring(a + math.pi / 2, 1); k = q % 3
        for m in (-1, 1):
            b = ring(a, r, -40) + g * m * (46 if k else 38); toe = W.unit(-o + g * m * 0.22); sd = np.cross(Z, toe)
            for i in range(6):
                t = i / 5; hw = (36, 44, 46, 40, 44, 30)[i] if k else (22, 28, 24, 32, 36, 20)[i]; h = 44 - 26 * t; p = b + toe * (30 * i - 60)
                if np.linalg.norm(p) < 1130:
                    w.part = "shoe"; w.plate(p + Z * h, W.unit(Z + toe * 0.25), toe, (hw * 1.5, 26, 29), W.BLUE if i == 5 or (k == 2 and i % 2) else SHOE)
            w.part = "trouser"
            for j in range(3):
                for i in range(8):
                    e = i / 8 * math.tau; d = o * math.cos(e) + g * math.sin(e); p = b - toe * 44 + Z * (96 + 48 * j) + o * 10 * j + d * 40
                    if np.linalg.norm(p) < 1120:
                        w.plate(p, d, Z, (27, 16, 44), W.BLUE if (q + j) % 4 == 0 else FLOOR if k == 1 else SHOE)
    c = ring(math.radians(92), 930, 60)                                    # somebody's let go of a kebab
    w.part = "kebab"; w.rod([c + ring(math.radians(182), 1) * 26 * i for i in range(-3, 4)], 44, 36, 25, lambda i, *_: W.BLUE if i % 2 else SHOE)


def floor_(w):
    for i in range(-12, 13):
        for j in range(-12, 13):
            p = at(84 * i, 84 * j, -130); w.part = "floor"
            if 470 < np.linalg.norm(p) < 1100:
                w.plate(p, Z, Y, (77, 14, 78), W.BLUE if i % 4 == 0 and j % 2 == 0 else FLOOR)
    for m in (-1, 1):
        w.part = "seat"; rd(w, [at(1010 * m, 70 * i, 100) for i in range(-6, 7)], 90, 40, 66, lambda i, *_: W.BLUE if i % 3 == 0 else FLOOR, normal=Z)


def build(w):
    dog(w)
    shoes(w)
    floor_(w)
    B.first(w, "nose", "eye", "ear", "muzzle", "head", "leg", "tail", "dog", "shoe", "trouser", "kebab", "seat", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, 560, 1080).tolist(), "target": at(-60, 620, 180).tolist(), "fov": 82},
    "shoes": {"pos": at(760, -560, 640).tolist(), "target": at(560, -560, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Gecko", "Space"))]
HIVES = []
