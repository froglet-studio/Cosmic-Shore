"""A very large elephant seal lying right over the core, with what used to be some cars.

He's got a whole beach. He's been shown it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sealcars"
SEED = 1695
NAME = "He Has Had a Lie Down on the Red One"
DESCRIPTION = "He's called Homer. He's two tons. He's come up out of the sea at Gisborne, and they've all said, ah, look. And there's a car park. It's warm, is a car park. And there's a nice red car there, and he's put his chin on it. And then he's put the rest of himself on it. And it's gone down. It's gone down on all four of its tyres, and the horn's going. He likes the horn. So he's had the trailer, and he's had a boat that was on the trailer, and he's had a bit of a tree. And he's been in the electricity, he rubbed on that, and that was the restaurant out. And the man from the insurance has come. And he's got a form, and it says, was the other vehicle moving. And it says, please draw what happened. And he's looked at the seal, and the seal's looked at him, and it's breathed out. He's had to do that suit twice."
SUBJECT = "Homer the southern elephant seal, Mirounga leonina, who crushed parked cars, a trailer and a tree in Gisborne, New Zealand, in 2000."
PARTS = {"nucleus": "Hecandoverbs", "membrane": "Cilia", "cytoplasm": ("Scallop", "even"), "sky": "Shallows"}
ORIGIN = {
    "maker": "a living elephant seal, and a car park near the sea",
    "today": "a man from the insurance",
    "needs": "Gisborne, in New Zealand, in the winter of the year 2000",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TARMAC, CAR, SEAL = W.TEAMS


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


def seal(w):
    P = curve([at(-930, -430, 150), at(-800, -40, 90), at(-560, 400, 60), at(-160, 680, 80), at(260, 690, 130), at(500, 560, 210)], 640, 1010, 23); tube_(w, P, [(0, 60), (0.2, 118), (0.6, 250), (0.85, 246), (1, 190)], "seal", 50, 18, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 31 == 0 or i % 9 == 0 and abs(math.sin(f)) > 0.6 else SEAL, Z)
    c = at(600, 520, 350); f = W.unit(at(0.50, -0.30, 0.81)); s, u = hd(w, c, f, (168, 156, 160), 300, (38, 21, 38), lambda i, d: W.BLUE if i % 17 == 0 else SEAL)
    w.part = "trunk"; w.rod([hold(c + f * (146 + 23 * k - 1.2 * k * k) + u * (10 - 2.2 * k * k), 500, 1116) for k in range(8)], 118, 104, 24, lambda k, *_: W.BLUE if k % 3 == 2 else SEAL, taper=lambda t: 1.0 + 0.22 * math.sin(2.6 * t)); w.part = "grin"; rd(w, [c + s * (-90 + 26 * k) - u * (92 + 18 * math.sin(k * 0.45)) + f * (112 - 1.5 * (k - 3.5) ** 2) for k in range(8)], 44, 36, 25, CAR)
    for m in (-1, 1):
        eye_(w, c + s * m * 104 + u * 62 + f * 90, W.unit(f + s * m * 0.7 + u * 0.2), u, 52, TARMAC); w.part = "flipper"; d = W.unit(at(0.30 * m, -1, 0.16)); b = at(330 + 60 * m, 420, 330 * (1 if m > 0 else -0.4))
        rd(w, [b + at(150, 0, 0) + d * 27 * k for k in range(14)], 124, 44, 27, lambda k, *_: W.BLUE if k in (4, 9, 13) else SEAL, normal=Z, taper=lambda t: 1.1 - 0.35 * t)
        w.part = "tail"; rd(w, [at(-950 - 60 * m, -470 - 25 * k, 170) + at(24 * m * k * 0.7, 0, 5 * k) for k in range(8)], 76, 34, 25, lambda k, *_: W.BLUE if k == 7 else SEAL, normal=Z)


def car(w, c, d, sq, q):
    """one car, with its roof where somebody has been lying on it"""
    d = W.unit(d); v = W.unit(np.cross(Y, d)); w.part = "car"
    for i in range(-4, 5):
        for j in (-1, 0, 1):
            for y in range(4):
                cab = -2 <= i <= 2; h = 44 * y * (sq if y > 1 else 1) - (26 * (1 - sq) * (2 - abs(i)) if y == 3 and cab else 0); p = c + d * 48 * i + v * 62 * j + Y * h
                if y > 1 and not cab or np.linalg.norm(p) > 1106 or y == 1 and j == 0:
                    continue
                w.plate(p, Y if y in (0, 3) or y == 1 else v, d, (57, 34 if y != 2 else 57 * 0.6, 45), W.BLUE if y == 2 or (y == 1 and abs(i) == 4) else CAR)
    for i in (-3, 3):
        for m in (-1, 1):
            w.part = "wheel"; disc_(w, c + d * 48 * i + v * 104 * m - Y * 16, v, 44, TARMAC, "wheel", 9, 28)


def park(w):
    for q, (x, y, z, a, sq) in enumerate(((560, -560, 470, 0.5, 0.45), (-250, -640, 620, -0.35, 0.8), (-640, -640, 480, 1.3, 1.0), (170, -640, -640, 0.2, 0.9), (770, -600, -120, 1.5, 1.0))):
        car(w, at(x, y, z), at(math.cos(a), 0, math.sin(a)), sq, q)
    for i in range(-13, 14):
        for j in range(-13, 14):
            p = at(80 * i, -745, 80 * j); w.part = "tarmac"
            if np.linalg.norm(p) < 1100:
                w.plate(p, Y, X, (75, 13, 75), W.BLUE if i % 4 == 0 and j % 9 > 3 else TARMAC)
    man_(w, at(890, -700, 420) * 0.95, 380, W.unit(at(-0.8, 0.5, 0.2)), TARMAC, SEAL, "man")                          # and the man from the insurance has come
    w.part = "lamp"; rd(w, [at(-560, -700 + 30 * k, -640) for k in range(36)], 34, 34, 30, lambda k, *_: W.BLUE if k % 9 == 0 else TARMAC); rd(w, [at(-540 + 28 * k, 330 - 1.2 * k * k, -640) for k in range(8)], 40, 34, 28, CAR)


def build(w):
    seal(w)
    park(w)
    B.first(w, "eye", "grin", "trunk", "head", "flipper", "tail", "seal", "wheel", "car", "manface", "man", "lamp", "tarmac")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(800, 460, 1160).tolist(), "target": at(420, 380, 240).tolist(), "fov": 80},
    "cars": {"pos": at(-460, -240, 1260).tolist(), "target": at(-240, -380, 300).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Crab", "Time"), ("Tern", "Charge"), ("Beetle", "Space"))]
HIVES = []
