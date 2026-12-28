"""Six vultures going round and round over a pipe, seen from underneath, with the core where the smell is.

There isn't anything dead. They've been told that.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "vulturegas"
SEED = 1698
NAME = "There Is Nothing There, but It Smells Lovely"
DESCRIPTION = "There's a pipe, and it goes for forty miles, and it's full of gas. And it's got a hole in it. And you can't see gas. You can't smell it, either, so what they do is they put a stink in it. They put in a thing that smells of cabbage. And it smells of dead things as well, a bit. And there's a man in a truck, and he's got to find the hole. He's got a machine. He's got a map. He's been at it nine days. And he's got out for his sandwich, and he's looked up, and there's six vultures going round. And he's thought, oh, something's died. And they've come down, and they've gone up. They've come down again. They can't find it. They can smell it, it's the best thing they've ever smelled. It's enormous. And there's no body. And he's looked at them, and he's looked at where they're looking. And he's got his spanner. They wouldn't leave. They were there while Thursday, going round, with their napkins on."
SUBJECT = "Turkey vultures, Cathartes aura, circling over a gas pipeline leak because of the ethyl mercaptan odorant, which smells of carrion, helping engineers find the hole."
PARTS = {"nucleus": "Andopenwide", "membrane": "Geese", "cytoplasm": ("Ash", "streams"), "sky": "Theyallwenthome"}
ORIGIN = {
    "maker": "six living turkey vultures, and a pipe with a hole in it",
    "today": "a man with a map and a sandwich",
    "needs": "the desert in California, about forty miles from anywhere",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DESERT, PIPELINE, VULTURE = W.TEAMS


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


def vulture(w, a, q):
    """one of them from underneath, going round to the left, with its wings out"""
    c = ring(a, 770 + 16 * (q % 2), 190 + 80 * (q % 2)); d = ring(a + math.pi / 2, 1); o = ring(a, 1); u = Z; w.part = "vulture"
    rd(w, [c + d * (-100 + 24 * k) + u * 4 for k in range(9)], 92, 80, 24, lambda k, *_: W.BLUE if k % 4 == 1 else VULTURE, taper=lambda t: 0.6 + 0.6 * math.sin(2.7 * t)); w.part = "head"; ball(w, c + d * 142 + u * 14, (o, u, d), (34, 32, 42), 26, (26, 24, 26), lambda i, e: W.BLUE if i % 9 == 0 else PIPELINE); w.part = "bill"; rd(w, [hold(c + d * (186 + 18 * k) + u * (10 - 6 * k), 500, 1116) for k in range(3)], 34, 30, 20, DESERT, taper=lambda t: 1.1 - 0.6 * t)
    for m in (-1, 1):
        n = 9 if m > 0 else 8
        for k in range(n):                                                 # with their napkins on
            t = k / 8; b = c + o * m * (62 + 31 * k) + d * (52 - 46 * t * t) + u * (12 + 60 * t * t); w.part = "wing"
            for j in range(4 if k < 7 else 3):
                p = b - d * 38 * j; w.plate(p, W.unit(u - o * m * 0.25), d, (28, 28, 35), W.BLUE if j == 0 or j == 3 and k % 2 else VULTURE) if 490 < np.linalg.norm(p) < 1108 else None
        for g in range(4):
            v = W.unit(o * m * (1 - 0.22 * g) - d * (0.15 + 0.30 * g) + u * 0.2); w.part = "finger"; rd(w, [c + o * m * (62 + 31 * n) + d * (22 - 32 * g) + u * 74 + v * 24 * (k + 1) for k in range(4)], 26, 24, 24, VULTURE)
    for g in range(-2, 3):
        w.part = "tail"; rd(w, [c - d * (126 + 23 * k) + o * g * (20 + 5 * k) for k in range(5)], 26, 26, 23, lambda k, *_: W.BLUE if k == 4 else VULTURE, normal=u)


def pipeline(w):
    for q in range(6):
        vulture(w, math.radians(20 + 60 * q), q)
    P = curve([at(-960, -420, -520), at(-420, -470, -480), at(60, -440, -500), at(520, -420, -520), at(960, -380, -480)], 620, 1100, 34); tube_(w, P, [(0, 116), (1, 116)], "pipe", 48, 26, lambda t, f, i, q: W.BLUE if i % 8 == 0 else PIPELINE, Z)   # it goes for forty miles
    for k in range(5):
        x = -760 + 380 * k; w.part = "stand"
        for m in (-1, 1):
            rd(w, [at(x + 70 * m + 6 * m * j, -560 - 40 * j, -500) for j in range(7)], 46, 46, 40, lambda j, *_: W.BLUE if j == 0 else PIPELINE)
    for q in range(130):                                                   # it's got a hole in it
        t = (q + 0.5) / 130; a = q * W.GOLDEN; r = 60 + 330 * t ** 1.4; p = at(40 + r * math.cos(a), -340 + 1330 * t, -500 + 70 * t + 0.35 * r * math.sin(a)); w.part = "smell"
        if 520 < np.linalg.norm(p) < 1104:
            w.plate(p, Z, W.unit(at(math.sin(5 * t + a) * 0.6, 1, 0)), (34 + 20 * t, 26, 54 + 30 * t), W.BLUE if q % 4 == 0 else PIPELINE)
    for i in range(560):
        a = i * W.GOLDEN; r = 940 * math.sqrt((i + 0.5) / 560); v = math.sin(r / 60 + 1.4 * math.sin(2 * a)); p = at(r * math.cos(a), -830 + 26 * v, r * math.sin(a)); w.part = "desert"
        if np.linalg.norm(p) < 1104:
            w.plate(p, Y, X, (66, 26, 66), W.BLUE if v > 0.86 else DESERT)
    man_(w, at(520, -790, 560), 420, W.unit(at(-0.3, 0.85, -0.4)), DESERT, VULTURE, "man")                            # he's got out for his sandwich
    for q, (x, z, h) in enumerate(((-620, 520, 7), (-840, 60, 9), (820, -60, 8), (-330, 760, 5))):
        w.part = "cactus"; rd(w, [at(x, -780 + 44 * k, z) for k in range(h)], 74, 74, 44, lambda k, *_: W.BLUE if k % 3 == 2 else DESERT); rd(w, [at(x + 70 + 12 * min(k, 2), -660 + 38 * k, z) for k in range(h - 3)], 50, 50, 38, DESERT)


def build(w):
    pipeline(w)
    B.first(w, "bill", "head", "vulture", "wing", "finger", "tail", "manface", "man", "cactus", "stand", "pipe", "smell", "desert")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "birds": {"pos": at(560, 560, 1080).tolist(), "target": at(400, 400, 120).tolist(), "fov": 82},
    "pipe": {"pos": at(-620, -260, 1000).tolist(), "target": at(-80, -160, -300).tolist(), "fov": 90},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "BarrelCactus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kestrel", "Mass"), ("Hare", "Time"), ("Beetle", "Charge"), ("Gecko", "Space"))]
HIVES = []
