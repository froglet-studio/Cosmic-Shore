"""A kangaroo stood up in a multi storey car park with its tail round under the core, looking for the way out.

It's on level three. It hasn't got a ticket.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "kangaroocarpark"
SEED = 1863
NAME = "It Cannot Remember Which Level"
DESCRIPTION = "It's in Melbourne, at the airport, and it's five in the morning. And there's a kangaroo in the car park. It's on the third floor. And nobody knows how it's got up there. It's not come up the stairs. It must have come up the ramp, it must have come round and round. And it's going along the rows. And there's a man with a suitcase, he's looking for his car, and he's looking down the one row and it's looking down the other. And they've met at the end. And he said, are you all right. And it's looked at him. And there's a barrier, and it's stood at the barrier. And a car's come and the barrier's gone up, and it's let the car go first. And they've had to get somebody out with a van. And they took it to a field and it was right as rain. And he never found his car till Thursday. It was on level four."
SUBJECT = "kangaroo loose in a multi storey car park at Melbourne airport, level three, barrier and parked cars"
PARTS = {"nucleus": "Anythingtodeclare", "membrane": "Dontclapyet", "cytoplasm": ("Ring", "even"), "sky": "Betteruphere"}
ORIGIN = {
    "maker": "a living kangaroo on level three",
    "today": "a man who can't find his car either",
    "needs": "the short stay at the airport, at five in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CONCRETE, CARS, KANGAROO = W.TEAMS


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


def slab(w, tag, c, a, b, na, nb, ph, look, th=22):
    """a flat piece, na by nb plates, a and b its two edges"""
    A, C = W.unit(a), W.unit(b); la, lb = np.linalg.norm(a) / na, np.linalg.norm(b) / nb; n = np.cross(A, C)
    for i in range(na):
        for j in range(nb):
            p = c + A * la * (i + 0.5 - na / 2) + C * lb * (j + 0.5 - nb / 2); w.part = tag
            if ph(p) and 500 < np.linalg.norm(p) < 1104:
                w.plate(p, n, C, (la * 0.92, th, lb * 0.92), look(i, j))


ANY = lambda p: True

def lump(w, c, s, u, f, R, n, k, look, tag, th=24):
    w.part = tag; ball(w, c, (s, u, f), R, n, (k, th, k), look)



def kangaroo(w):
    P = curve([at(-560, -330, -60), at(-640, -40, -40), at(-560, 290, -10), at(-380, 560, 30), at(-190, 720, 60)], 600, 1000, 18); tube_(w, P, [(0, 150), (0.25, 214), (0.6, 150), (1, 84)], "body", 40, 11, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else KANGAROO, Z)
    c = at(-90, 830, 130); f = W.unit(at(0.72, -0.26, 0.64)); s, u = hd(w, c, f, (122, 116, 138), 210, (31, 24, 31), lambda i, d: KANGAROO)
    for g in range(6):
        R = 74 - 6 * g
        for i in range(10):
            a = i / 10 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "muzzle"; w.plate(c + f * (124 + 28 * g) - u * (20 + 4 * g) + o * R, o, f, (math.tau * R / 10 * 0.88, 26, 26), W.BLUE if g == 4 else KANGAROO)
    lump(w, c + f * 300 - u * 38, s, u, f, (38, 30, 28), 12, 25, lambda i, d: CONCRETE, "nose", 30)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 32 + f * 62, W.unit(s * m + f * 0.7), u, 52, CONCRETE)
        E = [c + s * m * (54 + 16 * k) + u * (102 + 26 * k) - f * (16 + 8 * k) for k in range(6)]; w.part = "ear"; rd(w, [p for p in E if np.linalg.norm(p) < 1100], 66, 36, 27, lambda k, *_: W.BLUE if k in (1, 2, 3) else KANGAROO, normal=f, taper=lambda t: 0.8 + 0.7 * math.sin(math.pi * t) - 0.3 * t)
        A = curve([at(-400, 440, 60 + 130 * m), at(-430, 230, 180 + 170 * m), at(-370, 130, 300 + 170 * m)], 500, 900, 20); tube_(w, A, [(0, 64), (1, 40)], "arm", 28, 20, lambda t, a, i, q: W.BLUE if t > 0.85 else KANGAROO, Z)
        L = curve([at(-600, -160, 60 + 190 * m), at(-400, -330, 190 + 200 * m), at(-560, -560, 160 + 200 * m)], 480, 1000, 20); tube_(w, L, [(0, 150), (0.5, 96), (1, 50)], "leg", 34, 11, lambda t, a, i, q: W.BLUE if i % 7 == 6 else KANGAROO, Z)
        w.part = "foot"; rd(w, [at(-600 + 44 * k, -650, 170 + 200 * m) for k in range(9)], 74, 46, 41, lambda k, *_: W.BLUE if k > 6 else KANGAROO, normal=Y)
    T = curve([at(-540, -430, -60), at(-380, -560, 0), at(0, -610, 60), at(380, -590, 60), at(720, -480, 40)], 540, 1040, 20); tube_(w, T, [(0, 130), (0.4, 80), (1, 30)], "tail", 32, 11, lambda t, a, i, q: W.BLUE if i % 9 == 8 else KANGAROO, Z)


def car(w, c, d, k):
    """d the way it points"""
    n = W.unit(np.cross(Y, d))
    for i in range(10):
        x = (-190 + 42 * i) * k; roof = 2 < i < 8
        for m in (-1, 1):
            for j in range(4 if roof else 2):
                w.part = "car"; w.plate(c + d * x + Y * (-40 + 46 * j) * k + n * m * (94 - 9 * (j > 1)) * k, n * m, Y, (40 * k, 50, 44 * k), W.BLUE if j == 2 else CARS)
        for q in range(4):
            w.part = "car"; w.plate(c + d * x + Y * (150 if roof else 62) * k + n * 46 * (q - 1.5) * k, Y, d, (44 * k, 46, 40 * k), CARS)
    for m in (-1, 1):
        w.part = "lamp"; w.plate(c + d * 212 * k + n * 56 * m * k + Y * 6, d, Y, (46 * k, 40, 40 * k), W.BLUE)
        for x in (-120, 120):
            for i in range(9):
                a = i / 9 * math.tau; o = d * math.cos(a) + Y * math.sin(a); w.part = "tyre"; w.plate(c + d * x * k - Y * 66 * k + n * m * 110 * k + o * 42 * k, o, n, (30 * k, 34, 38 * k), CONCRETE)


def decks(w):
    for y, t in ((-745, 0),):
        for i in range(-8, 9):
            for j in range(-6, 7):
                p = at(124 * i, y, 124 * j - 40 * t); w.part = "deck"
                if np.linalg.norm(p) < 1085 and not (t and p @ Z > -170):
                    w.plate(p, Y, X, (118, 13, 118), W.BLUE if i % 3 == 0 and j < 0 else CONCRETE)
    for x in (-560, 0, 560):                                               # every one of them looks the same
        w.part = "post"; Q = [at(x, -690 + 74 * k, -560) for k in range(21)]; rd(w, [p for p in Q if 520 < np.linalg.norm(p) < 1085], 96, 60, 70, lambda k, *_: W.BLUE if k in (6, 7) else CONCRETE, normal=Z)
    c = at(560, 330, -480); G = "111001111001111"                                # it's on level three
    for i in range(5):
        for j in range(7):
            w.part = "board"; w.plate(c + X * 44 * (i - 2) + Y * 44 * (j - 3), Z, Y, (42, 36, 42), CARS)
    for k in range(15):
        if G[k] == "1":
            w.part = "three"; w.plate(c - X * (k % 3 - 1) * 44 + Y * (2 - k // 3) * 44 + Z * 48, Z, Y, (42, 40, 42), W.BLUE)
    w.part = "barrier"; b = at(800, -470, 380); rd(w, [b + at(-20 * k, 58 * k, 0) for k in range(9)], 46, 46, 58, lambda k, *_: W.BLUE if k % 2 else CARS)


def build(w):
    kangaroo(w)
    car(w, at(520, -560, 540), W.unit(at(-0.5, 0, 0.86)), 1.05)
    car(w, at(700, -590, -120), W.unit(at(-0.6, 0, 0.8)), 1.0)
    decks(w)
    B.first(w, "nose", "eye", "muzzle", "ear", "head", "arm", "foot", "leg", "body", "tail", "three", "lamp", "car", "tyre", "barrier", "board", "post", "deck")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(300, 820, 1260).tolist(), "target": at(-60, 640, 120).tolist(), "fov": 74},
    "cars": {"pos": at(640, -120, 1240).tolist(), "target": at(420, -420, 240).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Protea", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Swallow", "Charge"), ("Gecko", "Space"))]
HIVES = []
