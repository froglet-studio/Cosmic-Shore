"""A dog stood on the box in front of an orchestra, over the core, and it's his tail they're following.

They've not played it that fast before.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dogconductor"
SEED = 1706
NAME = "They Are All Watching the Wrong End"
DESCRIPTION = "It's the interval, and the conductor's gone for a sandwich, and he's left the dog. It's a good dog. It sits under the box, usually, all through the Brahms. And they've all come back and sat down, and he's not there. And the dog's got up on the box. It's having a look for him. And it's seen a lady it knows, she's third cello, she gives it a biscuit. And its tail's gone. It's gone one two three four. And there's a man on the drums, he's not got his glasses on. He's come in. So they've all had to come in. And the dog's thought, oh, this is nice. And the more they play, the more it goes, and the more it goes. They did that whole slow movement in fifty eight seconds. And he's come back, the conductor, he's got a bit of cress on him. And they've all stood up. They weren't standing up for him. It said in the paper, a reading of great warmth."
SUBJECT = "A dog standing on the podium conducting an orchestra by wagging its tail, cellos and players watching"
PARTS = {"nucleus": "Lowerthanthat", "membrane": "Fronds", "cytoplasm": ("Ring", "streams"), "sky": "Heisverygoodreally"}
ORIGIN = {
    "maker": "a living dog, and a third cello with a biscuit",
    "today": "a conductor with a bit of cress on him",
    "needs": "a concert hall, just after the interval",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HALL, BRASS, DOG = W.TEAMS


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
    P = curve([at(-420, 560, 60), at(-200, 640, 90), at(140, 660, 110), at(370, 640, 170)], 560, 780, 21); tube_(w, P, [(0, 118), (0.35, 128), (0.8, 156), (1, 118)], "dog", 40, 20, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else DOG, Z)
    c = at(500, 790, 270); f = W.unit(at(0.50, -0.10, 0.86)); s, u = hd(w, c, f, (130, 122, 128), 230, (35, 24, 35), lambda i, d: W.BLUE if i % 17 == 0 else DOG); w.part = "snout"; w.rod([hold(c + f * (118 + 21 * k) - u * (28 + 3 * k), 500, 1114) for k in range(5)], 88, 76, 21, lambda k, *_: HALL if k == 4 else W.BLUE if k == 2 else DOG, taper=lambda t: 1.1 - 0.35 * t); w.part = "tongue"; rd(w, [c + f * 186 - u * (92 + 22 * k) for k in range(4)], 48, 26, 21, BRASS, normal=f)
    for m in (-1, 1):
        eye_(w, c + s * m * 70 + u * 42 + f * 88, W.unit(f + s * m * 0.6), u, 46, HALL); w.part = "ear"; rd(w, [c + s * m * (118 + 9 * k) + u * (84 - 26 * k) for k in range(8)], 78, 34, 26, lambda k, *_: W.BLUE if k == 7 else DOG, normal=W.unit(f + s * m * 0.6), taper=lambda t: 0.8 + 0.4 * math.sin(3 * t))
        for x0, x1 in ((-400, -470), (380, 450)):
            L = curve([at(x0, 540, 70 + 70 * m), at(x1, 280, 90 + 90 * m), at(x1 + 10, -60, 100 + 94 * m), at(x1, -400, 110 + 94 * m)], 500, 860, 22); w.part = "leg"; w.rod(list(L), 72, 68, 22, lambda k, *_: W.BLUE if k % 8 == 7 else DOG, taper=lambda t: 1.3 - 0.4 * t)
    for g in range(5):                                                     # it's gone one two three four
        a = math.radians(74 + 24 * g); o = at(math.cos(a), math.sin(a), 0.04); full = g == 1; w.part = "tail" if full else "wag"; b = at(-500, 600, 60 - 30 * g)
        rd(w, [b + o * (40 + 28 * k) for k in range(15 if full else 13) if np.linalg.norm(b + o * (40 + 28 * k)) < 1106], 74 if full else 30, 60 if full else 34, 26, lambda k, *_: W.BLUE if k % 4 == 3 else DOG if full else BRASS, taper=lambda t: 1.15 - 0.6 * t)


def orchestra(w):                                                          # so they've all had to come in
    for r, y, n in ((640, -640, 7), (850, -520, 9)):
        for i in range(n):
            a = math.radians(192 + 156 * i / (n - 1)); b = at(r * math.cos(a) * 1.02, y, -r * math.sin(a) * 0.98)
            if 520 < np.linalg.norm(b) and np.linalg.norm(b + Y * 150) < 1060:
                man_(w, b, 190, W.unit(at(-math.cos(a), 0.9, math.sin(a))), BRASS, DOG, "man")
                v = W.unit(at(-math.sin(a), 0, -math.cos(a))); d = W.unit(b * -1); c = b + d * 84 + v * 60; w.part = "cello"
                for yy, rr in ((0, 46), (62, 34)):
                    disc_(w, c + Y * yy, W.unit(d * 0.4 + Y * 0.4 + v * 0.3), rr, BRASS, "cello", 6, 44)
                w.part = "neck"; rd(w, [c + Y * (110 + 26 * k) for k in range(5)], 26, 38, 26, lambda k, *_: W.BLUE if k == 4 else BRASS)
    for i in range(-3, 4):
        for j in range(-2, 5):
            w.part = "box"; w.plate(at(154 * i, -470, 80 * j + 40), Y, X, (142, 34, 72), W.BLUE if j == 4 else HALL) if 500 < np.linalg.norm(at(154 * i, -470, 80 * j + 40)) < 1000 else None
    for k in range(4):
        for i in range(44):
            a = math.radians(-6 + 192 * i / 43); r = 1020 - 34 * k; p = at(r * math.cos(a) * 0.98, r * math.sin(a) * 0.86 - 60, -260 - 90 * k); w.part = "shell"
            if 500 < np.linalg.norm(p) < 1106:
                w.plate(p, W.unit(at(-math.cos(a), -math.sin(a), 0.5)), Z, (66, 12, 82), W.BLUE if i % 7 == 0 else HALL)
    for i in range(480):
        a = i * W.GOLDEN; r = 900 * math.sqrt((i + 0.5) / 480); p = at(r * math.cos(a), -800, r * math.sin(a)); w.part = "floor"
        if np.linalg.norm(p) < 1100:
            w.plate(p, Y, X, (64, 7, 64), W.BLUE if int(r / 110) % 3 == 0 and i % 2 else HALL)


def build(w):
    dog(w)
    orchestra(w)
    B.first(w, "eye", "tongue", "snout", "ear", "head", "dog", "leg", "tail", "wag", "box", "manface", "cello", "neck", "man", "shell", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(760, 740, 1120).tolist(), "target": at(380, 620, 220).tolist(), "fov": 80},
    "tail": {"pos": at(-820, 560, 980).tolist(), "target": at(-420, 480, 60).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Mouse", "Time"), ("Beetle", "Charge"), ("Swallow", "Space"))]
HIVES = []
