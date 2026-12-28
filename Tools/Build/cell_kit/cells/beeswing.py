"""The wing of an aeroplane, and the core under the end of it, and bees all the way round with their heads in.

The flight's been delayed. She's having a rest.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "beeswing"
SEED = 1656
NAME = "She Is Only Having a Rest"
DESCRIPTION = "They're all on. They've done the belts, they've done the exits. And he's come on, he says, ladies and gentlemen, there'll be a short delay, there's some bees on the wing. And there's a laugh. And then everybody that side looks out, and there isn't any wing. It's brown. It's about eleven thousand of them, they've come over the fence in a big ball and she got tired, the queen, she's not used to it, she'd sat down on the first flat thing. So they've all sat down on her. The fire engine's come and he's had a look at the hose. And somebody's said, well, no. They've rung a man. He's on a tractor, he's got to change. And he comes across the tarmac in the hat, he's got a box. He doesn't hurry. He's put it underneath and he gives it a bit of a knock, and they go plop. And there's three hundred people with their faces against the windows, going aah. It was two hours. Nobody minded. The pilot had a pot of honey sent him."
SUBJECT = "A living swarm of honeybees settled on the wing of an airliner, delaying the flight."
PARTS = {"nucleus": "Buzzhesaid", "membrane": "Therightwayup", "cytoplasm": ("Bee", "ladder"), "sky": "Allintogether"}
ORIGIN = {
    "maker": "a living swarm of honeybees, and something flat",
    "today": "a man with a box",
    "needs": "stand fourteen, at Durban, in May",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WING, KEEPER, BEE = W.TEAMS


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


def bee(w, c, f, n, k, q):
    """a honeybee: f where its head is, n its back"""
    s = np.cross(f, n)
    for j in range(8):                                                     # stripes, all the way down
        t = j / 7; r = k * 0.30 * math.sin(math.pi * (0.10 + 0.80 * t)) ** 0.7; p = c - f * k * (0.12 + 0.66 * t); m = 9; w.part = "bee"
        for i in range(m):
            a = i / m * math.tau; o = s * math.cos(a) + n * math.sin(a); v = p + o * r
            if 488 < np.linalg.norm(v) < 1112:
                w.plate(v, W.unit(o - f * 0.6 * (t - 0.4)), f, (math.tau * r / m * 0.86, 15, k * 0.082), W.BLUE if j % 2 else BEE)
    w.part = "fur"; ball(w, hold(c + f * k * 0.12, 500, 1090), (s, n, f), (k * 0.25, k * 0.24, k * 0.22), 38, (k * 0.13, 17, k * 0.13), lambda i, d: BEE); h = hold(c + f * k * 0.44, 496, 1090); w.part = "head"; ball(w, h, (s, n, f), (k * 0.17, k * 0.15, k * 0.12), 20, (k * 0.12, 14, k * 0.12), lambda i, d: BEE)
    for m in (-1, 1):
        w.part = "eye"; w.plate(h + s * m * k * 0.17 + f * 4, W.unit(s * m + n * 0.4), f, (k * 0.12, 18, k * 0.19), KEEPER); w.part = "feeler"; rd(w, [h + f * k * (0.13 + 0.07 * i) + s * m * k * (0.06 + 0.07 * i) for i in range(3)], 10, 10, k * 0.09, BEE)
        w.part = "wing"; rd(w, [c + n * k * 0.30 + s * m * k * (0.14 + 0.13 * i) - f * k * (0.02 + 0.17 * i) for i in range(4)], k * 0.22, 13, k * 0.19, W.BLUE, normal=n, taper=lambda t: 0.6 + 0.6 * math.sin(math.pi * (0.2 + 0.7 * t))); w.part = "leg"
        for g in range(3):
            rd(w, [hold(c + f * k * (0.22 - 0.20 * g) + s * m * k * (0.24 + 0.10 * i) - n * k * (0.05 + 0.03 * i * i) + f * k * 0.05 * (1 - g) * i, 488, 1112) for i in range(4)], 13, 13, k * 0.11, BEE)


def swarm(w):
    N = 11
    for q in range(N):                                                     # with their heads in
        a = math.radians(98 + 360 * (q + 0.5) / N); bee(w, ring(a, 700, 200 if q % 2 else 290), ring(a, -1), W.unit(Z + ring(a, 0.12)), 300, q)
    for q in range(9):                                                     # and there's always some still coming
        a = math.radians(20 + 40 * q); p = ring(a, 960 + 30 * (q % 2), 380 - 60 * (q % 3) - 60 * (q % 2)); d = W.unit(ring(a + 1.9, 1) + Z * 0.2)
        if p @ Y < 640:
            bee(w, hold(p, 600, 1000), d, W.unit(Z - d * (Z @ d)), 130, q)


def plane(w):
    for i in range(-14, 15):                                               # there isn't any wing
        for k in range(8):
            x = 74 * i; y = 800 + 0.07 * x + 20 * math.sin(math.pi * k / 7); p = at(x, y, 190 - 88 * k + 0.10 * x); w.part = "wing top"
            if np.linalg.norm(p) < 1106:
                w.plate(p, W.unit(at(-0.07, 1, 0.22 * (3.5 - k) / 3.5)), X, (69, 14, 82), W.BLUE if k in (0, 5) or i % 7 == 0 else WING)
        p = at(74 * i, 760 + 0.07 * 74 * i, 214 + 7.4 * i); w.part = "slat"
        if np.linalg.norm(p) < 1108:
            w.plate(p, W.unit(Z + Y * 0.2), X, (69, 34, 56), W.BLUE if i % 3 == 0 else WING)
    for i in range(-13, 14):
        for j in range(-4, 10):
            p = at(80 * i, -800, 80 * j); w.part = "tarmac"
            if np.linalg.norm(p) < 1104:
                w.plate(p, Y, X, (74, 7, 74), KEEPER if abs(i - j // 2) == 1 else W.BLUE if (i + j) % 6 == 0 else WING)
    for m, k in ((-1, 240),):                                              # he's put it underneath
        b = at(-480, -790, 520); h, s = man_(w, b, k, W.unit(at(0.6, 0.7, 0.1)), KEEPER, BEE, "man"); disc_(w, h + Y * 44, Y, 128, KEEPER, "hat", 15, 20); w.part = "veil"
        for i in range(12):
            a = i / 12 * math.tau; w.plate(h + at(92 * math.cos(a), -14, 92 * math.sin(a)), at(math.cos(a), 0, math.sin(a)), Y, (20, 12, 92), W.BLUE)
    c = at(60, -720, 470); w.part = "box"
    for i in range(-2, 3):
        for j in range(3):
            for n1, o in ((Z, at(66 * i, 60 * j, 170)), (Z, at(66 * i, 60 * j, -170)), (X, at(170, 60 * j, 66 * i)), (X, at(-170, 60 * j, 66 * i))):
                p = c + o
                if 490 < np.linalg.norm(p) < 1106:
                    w.plate(p, n1, Y, (61, 24, 55), W.BLUE if j == 2 else KEEPER)
    for q in range(6):                                                     # with their faces against the windows
        p = at(900, -330 + 0 * q, 330 - 130 * q); w.part = "window"
        if np.linalg.norm(p) < 1090:
            w.plate(p, -X, Y, (70, 30, 100), W.BLUE); w.plate(p + at(-24, -6, 0), -X, Y, (40, 16, 48), KEEPER)
        for k in range(-2, 3):
            p1 = at(925 - 14 * k * k, -330 + 96 * k, 330 - 130 * q); w.part = "hull"
            if np.linalg.norm(p1) < 1106 and k:
                w.plate(p1, W.unit(-X + Y * 0.3 * k * 0.5), Z, (90, 40, 122), KEEPER)


def build(w):
    swarm(w)
    plane(w)
    B.first(w, "eye", "head", "wing", "fur", "bee", "leg", "feeler", "veil", "hat", "manface", "man", "box", "window", "slat", "wing top", "hull", "tarmac")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "bee": {"pos": at(-760, -60, 1140).tolist(), "target": at(-640, 0, 220).tolist(), "fov": 78},
    "keeper": {"pos": at(-420, -440, 1200).tolist(), "target": at(-240, -640, 480).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Swallow", "Time"), ("Butterfly", "Charge"), ("Beetle", "Space"))]
HIVES = []
