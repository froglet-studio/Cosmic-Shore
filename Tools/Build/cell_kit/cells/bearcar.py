"""A small car with a bear at the wheel, both its paws up on it, and the core on the passenger seat.

It only wanted the sandwich. The door shut. It's on the horn.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bearcar"
SEED = 1598
NAME = "He Is Trying All the Buttons"
DESCRIPTION = "They can do a handle. People don't know that, they think, it's a bear. It just hooks it, and it's in. There was half a sandwich down by the gearstick. So it got in and it had that, and it had the mints, and it had a thing that smelled of strawberries off the mirror. And then the wind blew the door to. Well, now. The handle's a different way round inside. So it tried the window. It tried the seat, it's got the inside out of that, it's like a snowstorm in there. And it leaned on the middle of the wheel to have a think, and it went off. It's the loudest thing it's ever heard. So it jumped, and it landed on it again. That's three in the morning. There's lights going on all up the hill. And there's a policeman with a bit of rope round the door handle, and he's going to stand behind that tree and pull. It's put the wipers on. It's found the radio. It's sitting there with both hands on the wheel like somebody's dad."
SUBJECT = "Black bear locked inside a parked car sounding the horn, steering wheel, wrecked seats, Colorado."
PARTS = {"nucleus": "Ithadoneowner", "membrane": "Shutitquickly", "cytoplasm": ("Spark", "even"), "sky": "Bambootime"}
ORIGIN = {
    "maker": "a living black bear, and half a sandwich",
    "today": "somebody whose door blew shut",
    "needs": "a drive in Colorado, at three in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CAR, ROAD, BEAR = W.TEAMS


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


def bear(w):
    P = curve([at(-560, -430, 100), at(-650, -170, 130), at(-620, 90, 170), at(-530, 260, 220)], 620, 820, 21); tube_(w, P, [(0, 180), (0.35, 208), (0.8, 170), (1, 118)], "bear", 36, 9, lambda t, f, i, q: W.BLUE if i % 7 == 6 else BEAR, X)
    c = at(-480, 400, 330); f = W.unit(at(0.34, -0.06, 0.94)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (188, 170, 164), 370, (34, 14, 34), lambda i, d: W.BLUE if i % 15 == 0 else BEAR); w.part = "muzzle"; w.rod([c + f * (156 + 21 * i) - u * (46 + 2 * i) for i in range(5)], 106, 84, 21, lambda i, *_: W.BLUE if i < 2 else BEAR, taper=lambda t: 1.1 - 0.25 * t); w.part = "nose"; w.plate(c + f * 266 - u * 34, f, s, (40, 24, 56), ROAD)
    for m in (-1, 1):
        o = W.unit(s * m * 0.46 + u * 0.28 + f * 0.86); eye_(w, c + o * 178, o, u, 46, ROAD); k = c + s * m * 146 + u * 138 - f * 24; disc_(w, hold(k, 500, 1090), f, 62, W.BLUE, "earin", 9, 26); w.part = "ear"
        for i in range(9):
            e = math.pi * (-0.1 + 1.2 * i / 8); w.plate(hold(k + (s * math.cos(e) + u * math.sin(e)) * 76, 484, 1120), W.unit(f + u * 0.1), s * -math.sin(e) + u * math.cos(e), (30, 34, 26), BEAR)
        A = curve([at(-560 + 60 * m, 110, 260 + 40 * m), at(-420 + 60 * m, -60, 430 + 20 * m), at(-300 + 110 * m, 30, 560)], 580, 900, 21); tube_(w, A, [(0, 88), (0.6, 66), (1, 62)], "arm", 27, 12, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else BEAR, Y); d = W.unit(A[-1] - A[-3]); g = W.unit(np.cross(d, Z))
        for j in range(4):
            w.part = "claw"; rd(w, [A[-1] + d * (28 + 17 * i) + g * (j - 1.5) * 28 for i in range(3)], 17, 17, 18, W.BLUE)


def car(w):
    n = W.unit(at(0.30, 0.46, 0.84)); c = at(-300, -10, 640); g = W.unit(np.cross(Y, n)); h = np.cross(n, g); w.part = "wheel"
    for i in range(28):
        a = i / 28 * math.tau; o = g * math.cos(a) + h * math.sin(a); w.plate(c + o * 176, W.unit(o + n * 0.4), g * -math.sin(a) + h * math.cos(a), (32, 32, 36), W.BLUE if i % 7 == 0 else CAR)
    for q in range(3):
        d = g * math.cos(q * 2.09 + 1.57) + h * math.sin(q * 2.09 + 1.57); w.rod([c + d * (60 + 34 * i) for i in range(3)], 30, 18, 32, CAR, normal=n)
    disc_(w, c + n * 6, n, 52, W.BLUE, "horn", 8, 24)
    S = [at(-960, -300, 0), at(-930, -120, 0), at(-760, -60, 0), at(-620, 470, 0), at(-420, 730, 0), at(60, 790, 0), at(440, 700, 0), at(690, 130, 0), at(930, 60, 0), at(980, -250, 0)]; V = curve(S, 560, 1010, 46)
    for zz in (-360, 360):                                                 # the shape of it, both sides
        z = zz if zz < 0 else 330; w.part = "body"; rd(w, [v + Z * z for v in V], 60, 40, 43, lambda i, *_: W.BLUE if i % 9 == 0 else CAR, normal=Z)
    for i, v in enumerate(V):
        if 13 < i < len(V) - 8 or i < 6 or i > len(V) - 5:
            for j in range(8):
                p = v + Z * (-310 + 76 * j) + W.unit(v) * 14; d = W.unit(V[min(i + 1, len(V) - 1)] - V[max(i - 1, 0)]); w.part = "roof"
                if np.linalg.norm(p) < 1120:
                    w.plate(p, W.unit(np.cross(d, Z)), d, (70, 15, 41), W.BLUE if (i + 3 * j) % 11 == 0 else CAR)
    for x in range(-9, 11):
        for k in range(5):
            p = at(96 * x, -290 - 62 * k, 400 + 8 * k); w.part = "door"
            if 500 < np.linalg.norm(p) < 1110 and not any(abs(96 * x - q) < 200 and k > 1 for q in (-620, 640)):
                w.plate(p, Z, Y, (90, 18, 56), W.BLUE if k == 0 and x % 2 else CAR)
    for q in (-620, 640):
        for i in range(22):
            a = i / 22 * math.tau; o = X * math.cos(a) + Y * math.sin(a)
            for z in (380, 430):
                w.part = "tyre"; w.plate(at(q, -520, z) + o * 150, o, Z, (42, 34, 46), W.BLUE if i % 5 == 0 else ROAD)
        disc_(w, at(q, -520, 446), Z, 100, W.BLUE, "hub", 11, 20)
    for m in (-1, 1):                                                      # it's found the lights
        p = at(-985, -210, 240 * m); w.part = "lamp"; ball(w, p, (X, Y, Z), (34, 40, 34), 14, (30, 18, 30), lambda i, d: W.BLUE)
    for q in range(16):                                                    # like a snowstorm in there
        a = q * W.GOLDEN; p = at(300 + 170 * math.cos(a), 220 + 240 * math.sin(a), 420 + 70 * math.sin(2 * a)); w.part = "stuffing"
        if np.linalg.norm(p) > 500:
            w.plate(p, W.unit(ring(a, 1) + Z), X, (30, 26, 30), W.BLUE)
    for i in range(-11, 12):
        for j in range(-11, 12):
            p = at(90 * i, -760, 90 * j); w.part = "road"
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y, X, (82, 13, 82), W.BLUE if (7 * i + 3 * j) % 17 == 0 else ROAD)


def build(w):
    bear(w)
    car(w)
    B.first(w, "nose", "eye", "earin", "ear", "muzzle", "head", "claw", "horn", "wheel", "arm", "bear", "tyre", "hub", "lamp", "body", "roof", "door", "stuffing", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-300, 420, 1160).tolist(), "target": at(-440, 280, 380).tolist(), "fov": 84},
    "side": {"pos": at(760, 80, 920).tolist(), "target": at(100, -60, 0).tolist(), "fov": 100},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Willow", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Flittermouse", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
