"""A horse in a lift, facing the front like everybody does, with its head over the core.

It's going to the ninth.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "horselift"
SEED = 1633
NAME = "It Pressed the Button with Its Nose"
DESCRIPTION = "The doors open and there's a horse. There's two people got in at the fourth floor and nobody's said anything. It's a lift, you don't. You look at the numbers. It's got a very clean mane. There's a man holding it, he's in a hat, he's looking at the numbers too. And there's a lady at the side with her handbag up like this, and she's a bit against it, it's very warm, and it breathes. It goes, ground, going down. No, up. It turns out there's a do on at the top, there's a photograph, and there's no other way of getting a horse up nine floors. They'd measured it. They'd measured it with a stick. And at the sixth the doors open, and there's a man there with a tea trolley, and he looked at it, and he said, I'll get the next one. And it shuts. And somebody did a very small cough. And the horse sighed. Well, they all did, then, they were all right after that. They got off at nine. It let the lady go first."
SUBJECT = "A living horse standing in a hotel lift with two people."
PARTS = {"nucleus": "Movealongplease", "membrane": "Grandhotel", "cytoplasm": ("Eightseconds", "even"), "sky": "Downabitleftabit"}
ORIGIN = {
    "maker": "a living horse, and nine floors",
    "today": "a lady with a handbag",
    "needs": "the lift at the Savoy, going up",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LIFT, PEOPLE, HORSE = W.TEAMS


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


def horse(w):
    c = at(40, 620, 340); f = W.unit(at(-0.52, -0.40, 0.76)); s, u = hd(w, c, f, (130, 146, 150), 230, (38, 13, 38), lambda i, d: W.BLUE if i % 12 == 0 else HORSE)
    w.part = "face"; w.rod([hold(c + f * (140 + 26 * i) - u * (16 + 7 * i), 500, 1130) for i in range(9)], 142, 124, 26, lambda i, *_: W.BLUE if i in (0, 1, 2) else HORSE, normal=u, taper=lambda t: 1.10 - 0.38 * t + 0.14 * max(0, t - 0.7)); e = c + f * 360 - u * 78; w.part = "nose"
    for m in (-1, 1):
        w.plate(hold(e + s * m * 40 + f * 22 + u * 16, 500, 1140), W.unit(f + s * m * 0.5), u, (32, 20, 36), PEOPLE); eye_(w, c + s * m * 118 + u * 46 + f * 74, W.unit(s * m + f * 0.4 + u * 0.2), u, 54, PEOPLE); w.part = "ear"; rd(w, [hold(c + s * m * (64 + 8 * i) + u * (134 + 27 * i) - f * (14 - 6 * i), 500, 1125) for i in range(6)], 60, 26, 28, lambda i, *_: W.BLUE if 0 < i < 4 else HORSE, normal=f, taper=lambda t: 1.15 - 0.85 * t)
    N = curve([at(110, 640, 220), at(230, 660, 60), at(300, 560, -120), at(260, 480, -260)], 560, 840, 22); tube_(w, N, [(0, 130), (0.5, 170), (1, 220)], "neck", 42, 11, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else HORSE, Y); w.part = "mane"
    for i, p in enumerate(N[::1]):
        w.rod([hold(p + Y * (150 + 40 * i / len(N)) + X * (30 - 26 * j) + Y * (10 - 26 * j), 500, 1120) for j in range(4)], 24, 18, 30, PEOPLE)
    for m in (-1, 1):
        S = curve([at(m * 470, 420, -40), at(m * 600, 200, 60), at(m * 610, -40, 110), at(m * 590, -340, 130), at(m * 590, -610, 150)], 580, 940, 24); tube_(w, S, [(0, 176), (0.3, 128), (0.6, 70), (0.85, 58), (1, 76)], "leg", 36, 7, lambda t, f1, i, q: W.BLUE if i % 7 == 6 or 0.72 < t < 0.9 else HORSE, Z); w.part = "hoof"
        for j in range(2):
            w.plate(S[-1] + at(0, -14 - 36 * j, 24), Y, X, (150 + 20 * j, 32, 150 + 20 * j), PEOPLE)
        Q = curve([at(m * 470, 260, -360), at(m * 520, 0, -390), at(m * 480, -330, -380), at(m * 480, -590, -370)], 600, 940, 25); w.part = "back leg"; w.rod(list(Q), 120, 80, 25, lambda i, *_: W.BLUE if i % 7 == 6 else HORSE, taper=lambda t: 1.6 - 0.9 * t)


def lift(w):
    for m in (-1, 1):
        for i in range(24):                                                # the doors, open
            for k in range(2):
                p = at(m * (800 + 74 * k), -700 + 62 * i, 330 - 40 * k); w.part = "door"
                if 484 < np.linalg.norm(p) < 1112:
                    w.plate(p, Z, Y, (68, 24, 58), W.BLUE if k == 0 and i % 4 == 0 else LIFT)
        for i in range(20):
            for k in range(6):
                p = at(m * 790, -640 + 72 * i, 210 - 96 * k); w.part = "wall"
                if 484 < np.linalg.norm(p) < 1108:
                    w.plate(p, X, Y, (90, 13, 68), W.BLUE if i % 5 == 0 or k % 3 == 2 else LIFT)
    for i in range(-9, 10):
        for k in range(9):
            p = at(80 * i, -720, 330 - 80 * k); w.part = "floor"
            if np.linalg.norm(p) < 1108:
                w.plate(p, Y, X, (74, 18, 74), PEOPLE if (i + k) % 2 else LIFT)
    for i in range(19):                                                    # you look at the numbers
        a = math.radians(24 + 132 * i / 18); w.part = "dial"; w.plate(at(470 * math.cos(a), 780 + 250 * math.sin(a) - 0, 380), Z, at(math.cos(a), math.sin(a), 0), (52, 24, 40), PEOPLE if i % 2 else W.BLUE)
    for x, k, g in ((-690, 330, 1), (690, 300, 0)):
        h, s = man_(w, at(x, -690, 400), k, W.unit(at(-0.2 if x > 0 else 0.2, 0.3, 0.9)), PEOPLE, HORSE, "person")
        w.part = "hat"; disc_(w, hold(h + Y * k * 0.17, 500, 1110), Y, k * 0.27, PEOPLE, "hat", 11, 18); w.plate(h + Y * k * 0.27, Y, X, (k * 0.28, 60, k * 0.28), W.BLUE if g else PEOPLE)
    w.part = "bag"; w.plate(at(-620, -470, 540), Z, X, (100, 34, 80), LIFT); w.rod([at(-660 + 27 * i, -410 + 22 * math.sin(math.pi * i / 3), 540) for i in range(4)], 14, 14, 26, W.BLUE)
    w.part = "rein"; rd(w, [at(-160 + 80 * i, 330 - 90 * i, 560 - 10 * i) for i in range(9)], 14, 14, 110, W.BLUE)


def build(w):
    horse(w)
    lift(w)
    B.first(w, "nose", "eye", "ear", "face", "head", "mane", "neck", "hoof", "leg", "back leg", "personface", "hat", "bag", "rein", "person", "dial", "door", "wall", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-300, 700, 1160).tolist(), "target": at(-40, 560, 340).tolist(), "fov": 78},
    "lady": {"pos": at(-520, -320, 1080).tolist(), "target": at(-560, -460, 360).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Equus", "Mass"), ("Butterfly", "Time"), ("Mouse", "Charge"), ("Swallow", "Space"))]
HIVES = []
