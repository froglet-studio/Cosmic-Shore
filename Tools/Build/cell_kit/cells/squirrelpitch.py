"""A squirrel going round the core as fast as it can, seen from high up over a baseball pitch, with everybody after it.

It had only come for a nut.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "squirrelpitch"
SEED = 1616
NAME = "It Has Got to Second"
DESCRIPTION = "It's the bottom of the eighth, it's four all, there's forty thousand people. There's a man on the mound with his leg up. And there's a noise goes round, and it isn't for him. It's a squirrel. It's come out of the seats with its tail up, and it's gone past first. It's not looking at anybody. Well, they've stopped. There's a man come out with a bucket, there's a man with a towel, and they're running along behind it with their arms out like they're trying to hug it. It goes left. They both go right. It goes straight between the umpire's feet. It's at second, and they're cheering, there's people standing up that didn't stand up for the anthem. The man on the radio's doing it properly, he says, he's rounding third, he's got a real chance here. And it's home! It went over home plate and it went up the net and it sat on the top and it had a look at them all. It's the only one anybody can remember. It finished five four, in the end, to somebody."
SUBJECT = "A living squirrel running round a baseball field during a game, chased by ground staff."
PARTS = {"nucleus": "Windings", "membrane": "Vikinghall", "cytoplasm": ("Flatout", "even"), "sky": "Edge"}
ORIGIN = {
    "maker": "a living squirrel, and forty thousand people",
    "today": "a man with a bucket",
    "needs": "a baseball ground, at the bottom of the eighth",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, PEOPLE, SQUIRREL = W.TEAMS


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


def squirrel(w):
    P = curve([ring(math.radians(150 - 100 * t), 700, 190 + 60 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 12)], 660, 800, 21); tube_(w, P, [(0, 100), (0.25, 158), (0.6, 142), (1, 96)], "squirrel", 34, 9, lambda t, f, i, q: W.BLUE if i % 9 == 8 else SQUIRREL, Z)
    a = math.radians(37); c = ring(a, 700, 230); f = W.unit(ring(a - math.pi / 2, 1) + Z * 0.05); s = W.unit(np.cross(Z, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (112, 108, 140), 220, (33, 15, 33), lambda i, d: W.BLUE if i % 12 == 0 else SQUIRREL); w.part = "snout"; w.rod([c + f * (128 + 20 * i) - u * 10 for i in range(4)], 88, 70, 20, lambda i, *_: SQUIRREL, normal=u, taper=lambda t: 1.1 - 0.4 * t); w.part = "nose"; w.plate(c + f * 206, f, s, (34, 24, 30), PEOPLE)
    for m in (-1, 1):
        eye_(w, c + s * m * 84 + u * 66 + f * 30, W.unit(s * m * 0.7 + u), f, 46, PEOPLE); w.part = "ear"; rd(w, [c - f * (40 + 24 * i) + s * m * (76 + 15 * i) + u * (70 + 10 * i) for i in range(6)], 60, 20, 27, lambda i, *_: W.BLUE if i == 5 else SQUIRREL, normal=u, taper=lambda t: 1.15 - 0.8 * t)
    for a0, r0, r1, da in ((60, 600, 500, -34), (60, 800, 960, -30), (138, 600, 505, 26), (138, 810, 985, 28)):   # all four feet, it's not looking at anybody
        L = curve([ring(math.radians(a0), r0, 170), ring(math.radians(a0 + da * 0.5), (r0 + r1) / 2, 130), ring(math.radians(a0 + da), r1, 90)], 490, 1050, 20); w.part = "leg"; w.rod(list(L), 62, 46, 20, lambda i, *_: W.BLUE if i > len(L) - 3 else SQUIRREL, taper=lambda t: 1.25 - 0.5 * t)
    T = curve([ring(math.radians(152 + 128 * t), 700 + 90 * math.sin(math.pi * 1.6 * t), 200 + 50 * t) for t in np.linspace(0, 1, 14)], 620, 900, 24)
    for i, p in enumerate(T):                                              # with its tail up
        t = i / (len(T) - 1); d = W.unit(T[min(i + 1, len(T) - 1)] - T[max(i - 1, 0)]); g = np.cross(Z, d); K = 60 + 170 * math.sin(math.pi * min(1, 0.12 + 0.86 * t)) ** 0.8
        for m in (-1, 1):
            for j in range(4):
                q = p + g * m * K * (0.14 + 0.25 * j) + d * 30 * j; w.part = "tail"
                if 484 < np.linalg.norm(q) < 1118:
                    w.plate(q, W.unit(Z + g * m * 0.25 * j), W.unit(g * m + d * 0.9), (22, 12, K * 0.27), W.BLUE if j == 3 else SQUIRREL)


def pitch(w):
    for i in range(980):
        a = i * W.GOLDEN; r = math.sqrt(440 ** 2 + (1085 ** 2 - 440 ** 2) * (i + 0.5) / 980); p = ring(a, r, -60); w.part = "grass"
        x, y = r * math.cos(a), r * math.sin(a); d = abs(abs(x) + abs(y) - 760)
        if 484 < np.linalg.norm(p) < 1115 and d > 62:
            w.plate(p, Z, W.unit(X + Y), (58, 12, 58), W.BLUE if int((x + y + 4000) / 150) % 2 else GRASS)
    for q in range(4):                                                     # first, and second, and third
        a = q * math.pi / 2; b = a + math.pi / 2
        for i in range(17):
            t = (i + 0.5) / 17; p = ring(a, 1) * 760 * (1 - t) + ring(b, 1) * 760 * t - Z * 50; w.part = "path"
            w.plate(p, Z, W.unit(ring(b, 1) - ring(a, 1)), (84, 34, 58), PEOPLE if i % 2 else W.BLUE)
        w.part = "base"; w.plate(ring(a, 800, -20), Z, ring(a + math.pi / 4, 1), (110, 26, 110), W.BLUE)


def after(w):
    for q, (a, r) in enumerate(((228, 880), (252, 640), (282, 900), (306, 660), (332, 900), (356, 700), (15, 930))):   # with their arms out
        a = math.radians(a); c = ring(a, r, 64); f = ring(a - math.pi / 2, 1); s = ring(a, 1); w.part = "runner"; ball(w, c, (s, f, Z), (80, 52, 60), 30, (40, 26, 40), lambda i, d: W.BLUE if i % 5 == 0 else PEOPLE); w.part = "cap"; ball(w, c + f * 14 + Z * 74, (s, f, Z), (42, 46, 38), 28, (28, 24, 28), lambda i, d: W.BLUE if q % 2 else PEOPLE); w.plate(c + f * 70 + Z * 78, Z, s, (56, 16, 36), PEOPLE)
        for m in (-1, 1):
            w.part = "arm"; rd(w, [c + s * m * (66 - 3 * i) + f * (30 + 25 * i) + Z * 26 for i in range(6)], 28, 28, 25, lambda i, *_: W.BLUE if i == 5 else PEOPLE); rd(w, [c + s * m * 30 - f * m * (22 + 25 * i) - Z * 40 for i in range(4)], 32, 28, 25, W.BLUE)
        if q in (1, 4):
            w.part = "bucket"
            for i in range(12):
                g = i / 12 * math.tau; w.plate(c + f * 210 + Z * 30 + (s * math.cos(g) + f * math.sin(g)) * 50, W.unit(s * math.cos(g) + f * math.sin(g)), Z, (24, 18, 80), GRASS if i % 2 else W.BLUE)


def build(w):
    squirrel(w)
    after(w)
    pitch(w)
    B.first(w, "nose", "eye", "ear", "snout", "head", "leg", "tail", "squirrel", "cap", "arm", "runner", "bucket", "base", "path", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(700, 560, 860).tolist(), "target": at(560, 420, 220).tolist(), "fov": 84},
    "bucket": {"pos": at(-60, -820, 760).tolist(), "target": at(0, -700, 20).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Butterfly", "Time"), ("Swallow", "Charge"), ("Mouse", "Space"))]
HIVES = []
