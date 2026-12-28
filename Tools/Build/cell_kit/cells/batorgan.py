"""Looking down the inside of an organ pipe, the biggest one, with a bat asleep in it and the core at the end.

It's Tuesday. The organist's in on Wednesday.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "batorgan"
SEED = 1696
NAME = "It Is the Low Note That Gets It"
DESCRIPTION = "It's a church, and there's something the matter with bottom C. It's gone woolly. And they've had a man to it. He's been with a torch and he's been with a stick, and he's put his ear to it. And then somebody said, have you looked in. So he's got the ladder. And it's a pipe, it's sixteen foot, you could get a boy down it, they did use to. And there's a bat. It's got hold of the top edge with its feet and it's hanging down inside, with its nose all in folds like a horseshoe. It's fast asleep. And you think about it. It'll have been there for Sunday. It'll have been there for the Hallelujah Chorus. It'll have had that go up it. And the man said, shall I shift it. And the vicar's thought about it, and he said, no, no. We'll just not have anything in C. They'd a wedding in that week. They came in to it in B flat, and nobody could tell."
SUBJECT = "A greater horseshoe bat, Rhinolophus, asleep hanging inside the largest pipe of a church organ, bottom C, seen down the pipe."
PARTS = {"nucleus": "Dontwakehim", "membrane": "Blowintothisend", "cytoplasm": ("Ring", "streams"), "sky": "Justacheckup"}
ORIGIN = {
    "maker": "a living horseshoe bat, and an organ with one very big pipe",
    "today": "an organist who comes on Wednesdays",
    "needs": "a church with something the matter with bottom C",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PIPE, WOOD, BAT = W.TEAMS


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


def pipe(w):                                                               # it's sixteen foot, you could get a boy down it
    for j in range(15):
        z = -720 + 86 * j; r = 830 - 6 * abs(j - 7); n = 58
        for i in range(n):
            a = (i + 0.5 * (j % 2)) / n * math.tau; p = ring(a, r, z); g = math.degrees(a) % 360
            if np.linalg.norm(p) > 1108 or (j in (9, 10, 11) and 232 < g < 308):   # the mouth of it
                continue
            w.part = "pipe"; w.plate(p, ring(a, 1), Z, (math.tau * r / n * 0.90, 7, 80), W.BLUE if j in (0, 14) or i % 29 == 0 else PIPE)
    for q in range(9):
        w.part = "lip"; w.plate(ring(math.radians(238 + 8 * q), 800, 372), W.unit(ring(math.radians(238 + 8 * q), 1) + Z * 0.6), Z, (100, 34, 60), W.BLUE if q % 2 else WOOD)
    for q in range(16):                                                    # all the other pipes, looking in
        a = math.radians(22.5 * q + 11); w.part = "rank"; R = 92 - 4 * (q % 5)
        if 232 < math.degrees(a) < 308:
            continue
        for k in range(11):
            b = k / 11 * math.tau; p = ring(a, 640, -470) + ring(b, R * 0.82)
            for t in range(2 + q % 3):
                w.plate(p - Z * 76 * t, ring(b, 1), Z, (R * 0.82 * math.tau / 11 * 0.86, 34, 70), W.BLUE if t == 0 else WOOD) if np.linalg.norm(p - Z * 76 * t) < 1106 else None


def bat(w):                                                                # with its nose all in folds like a horseshoe
    P = curve([at(0, 740, 60), at(0, 640, 150), at(0, 560, 230)], 540, 1000, 19); tube_(w, P, [(0, 100), (0.6, 150), (1, 128)], "bat", 34, 32, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else BAT, X)
    c = at(0, 500, 350); f = W.unit(at(0.05, -0.12, 0.99)); s, u = hd(w, c, f, (124, 116, 112), 200, (33, 28, 33), lambda i, d: W.BLUE if i % 17 == 0 else BAT)
    for r, n, k, C in ((66, 15, 34, WOOD), (34, 9, 30, W.BLUE)):
        for i in range(n):
            a = math.radians(200 + 320 * i / (n - 1) - 90 + 180); o = s * math.cos(a) + u * math.sin(a); w.part = "horseshoe"; w.plate(c + f * (122 + 0.2 * (66 - r)) + o * r + u * 6, f, o, (math.radians(320) * r / n * 0.9, 34, k * 0.8), C)
    w.part = "horseshoe"; rd(w, [c + f * (128 + 5 * k) - u * (22 + 19 * k) for k in range(4)], 44, 30, 19, WOOD, normal=f, taper=lambda t: 1.1 - 0.7 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 82 - u * 26 + f * 78, W.unit(f + s * m * 0.6), u, 34, PIPE); w.part = "ear"; rd(w, [c + s * m * (92 + 11 * k) - u * (84 + 22 * k) + f * 12 for k in range(7)], 88, 30, 23, lambda k, *_: W.BLUE if k == 6 else BAT, normal=f, taper=lambda t: 1.15 - 0.8 * t)
        w.part = "foot"; rd(w, [at(50 * m, 700 + 22 * k, 60 - 4 * k) for k in range(5)], 40, 38, 22, WOOD)
        A = [ring(math.radians(90 - m * (14 + 5.0 * k)), 690 + 26 * math.sin(0.35 * k), 210) for k in range(22)]; w.part = "arm"; rd(w, A, 52, 50, 60, lambda k, *_: W.BLUE if k % 7 == 6 else BAT)
        for k in range(20):                                                # a wing round each side of it
            a = math.radians(90 - m * (16 + 5.4 * k))
            for j in range(6):
                p = ring(a, 655 - 33 * j * (1 - 0.018 * k) - (18 if k % 5 == 2 and j == 5 else 0), 196 - 9 * j); w.part = "wing"
                if np.linalg.norm(p) > 494:
                    w.plate(p, Z, ring(a, 1), (56 - 4.4 * j, 32, 30), W.BLUE if k % 5 == 4 else BAT)


def build(w):
    bat(w)
    pipe(w)
    B.first(w, "horseshoe", "eye", "foot", "ear", "head", "arm", "bat", "wing", "lip", "rank", "pipe")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(180, 420, 1220).tolist(), "target": at(20, 460, 240).tolist(), "fov": 78},
    "down": {"pos": at(-460, -420, 900).tolist(), "target": at(-60, 120, -100).tolist(), "fov": 96},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Mass"), ("Moth", "Time"), ("Mouse", "Charge"), ("Beetle", "Space"))]
HIVES = []
