"""A goat with a bottle in its mouth and a mayor's chain on, and the core's the big bit in the middle of the chain.

He got in fair and square. He was the only one who turned up to things.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goatmayor"
SEED = 1700
NAME = "He Ran on a Platform of Cans"
DESCRIPTION = "It's a very small town, it's in Texas, it's mostly a shop. And there's a man wants to be mayor, and he's not from there. And they've said, well, if he can be mayor, the goat can be mayor. So they've had a vote. It's Clay Henry. He lives outside the shop in a pen, and people bring him a beer. He doesn't need a glass. He gets hold of it by the neck and he tips it up, glug glug glug, and he puts the empty down with the other empties. And he's got in. He got in by miles. And he's done all right. He's not put anything up. He's not shut anything. You go and see him about your drains, and he looks at you, sideways, and he has a think, and you feel better. The other man's still in the shop, most days, going on about it. And after him his lad was mayor. And after him, his lad. You can say what you like about it but they've never had a scandal. They had one. It was over a cabbage."
SUBJECT = "A goat that was elected mayor of a town, a beer-drinking billy goat wearing a mayor's chain with a medal, horns and beard, bottles and cans round it"
PARTS = {"nucleus": "Kusudama", "membrane": "Onemorespoonful", "cytoplasm": ("Star", "even"), "sky": "Hearth"}
ORIGIN = {
    "maker": "a living goat, and a man who was only making a point",
    "today": "the man who came second",
    "needs": "a very small town in Texas, near the river",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BOTTLE, CHAIN, GOAT = W.TEAMS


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


def goat(w):
    P = curve([at(0, -330, -470), at(0, 60, -560), at(0, 420, -430), at(0, 640, -120), at(20, 730, 80)], 510, 900, 22); tube_(w, P, [(0, 330), (0.4, 290), (0.8, 190), (1, 150)], "goat", 46, 15, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 23 == 0 else GOAT, X)
    c = at(20, 740, 220); f = W.unit(at(0.44, -0.10, 0.89)); s, u = hd(w, c, f, (146, 150, 168), 280, (37, 20, 37), lambda i, d: W.BLUE if i % 17 == 0 else GOAT)
    w.part = "muzzle"; w.rod([hold(c + f * (150 + 22 * k) - u * (26 + 8 * k), 500, 1112) for k in range(6)], 124, 106, 22, lambda k, *_: W.BLUE if k in (1, 4) else GOAT, taper=lambda t: 1.1 - 0.35 * t); w.part = "beard"
    for g in (-1, 0, 1):
        rd(w, [c + f * (170 - 6 * k) - u * (140 + 27 * k) + s * g * (32 - 3 * k) for k in range(7 - abs(g))], 32, 32, 26, lambda k, *_: W.BLUE if k % 3 == 2 else GOAT)
    for m in (-1, 1):
        eye_(w, c + s * m * 126 + u * 44 + f * 84, W.unit(s * m + f * 0.55), u, 56, BOTTLE); w.part = "ear"; rd(w, [c + s * m * (138 + 25 * k) + u * (28 - 7 * k) for k in range(8)], 72, 30, 25, lambda k, *_: W.BLUE if k in (3, 4) else GOAT, normal=f, taper=lambda t: 0.75 + 0.6 * math.sin(3 * t))
        w.part = "horn"; rd(w, [hold(c + s * m * (56 + 13 * k + 1.8 * k * k) + u * (126 + 34 * k - 2.2 * k * k) - f * (10 + 9 * k), 500, 1120) for k in range(10)], 96, 84, 30, lambda k, *_: W.BLUE if k % 3 == 2 else BOTTLE, taper=lambda t: 1.2 - 0.7 * t)
    b = c + f * 262 - u * 104; d = W.unit(f * 0.35 + s * 0.80 + u * 0.50); w.part = "bottle"          # he tips it up, glug glug glug
    for k in range(16):
        r = 26 if k < 5 else 26 + 13 * (k - 4) if k < 8 else 66; v = W.unit(np.cross(d, u)); n = max(8, int(math.tau * r / 26))
        for i in range(n):
            a = i / n * math.tau; o = v * math.cos(a) + np.cross(d, v) * math.sin(a); p = b + d * (26 * k - 10) + o * r
            if np.linalg.norm(p) < 1112:
                w.plate(p, o, d, (math.tau * r / n * 0.86, 26, 24), CHAIN if 10 <= k <= 13 else W.BLUE if k == 0 else BOTTLE)


def chain(w):                                                              # and he's got in
    for m in (-1, 1):
        for k in range(13):
            t = k / 12; p = at(m * (230 + 420 * math.sin(math.pi * 0.62 * t)), 560 - 1130 * t + 80 * math.sin(math.pi * t), 330 + 260 * math.sin(math.pi * 0.5 * t) - 130 * (t < 0.2)); p = hold(p, 640, 1040); n = W.unit(p); w.part = "link"
            disc_(w, p, n, 52 if k % 2 == 0 else 34, W.BLUE if k % 4 == 1 else CHAIN, "link", 14 if k % 2 == 0 else 7, 30)
    for r, n, k, C in ((468, 46, 44, CHAIN), (520, 50, 46, W.BLUE), (574, 54, 46, CHAIN)):
        for i in range(n):
            a = i / n * math.tau; w.part = "medal"; w.plate(ring(a, r, 300 - 0.9 * (r - 468)), W.unit(Z + ring(a, 0.5)), ring(a, 1), (math.tau * r / n * 0.88, 32, k), C)
    for i in range(16):
        a = i / 16 * math.tau; w.part = "ray"; rd(w, [ring(a, 624 + 24 * k, 180 - 8 * k) for k in range(3 + i % 2)], 58, 28, 24, lambda k, *_: W.BLUE if k == 3 else CHAIN, normal=Z, taper=lambda t: 1.1 - 0.6 * t)


def town(w):
    for i in range(-13, 14):
        for j in range(-13, 14):
            p = at(80 * i, -790, 80 * j); w.part = "dust"
            if np.linalg.norm(p) < 1100:
                w.plate(p, Y, X, (75, 10, 75), W.BLUE if (3 * i + 5 * j) % 13 == 0 else BOTTLE)
    for q in range(24):                                                    # the other empties
        a = math.radians(-20 + 220 * q / 23); r = 560 + 200 * ((q * 0.7549) % 1); b = at(r * math.cos(a), -770, r * math.sin(a)); w.part = "empty"
        if np.linalg.norm(b) < 1060:
            rd(w, [b + Y * 27 * k for k in range(6)], 58, 40, 27, lambda k, *_: W.BLUE if k == 5 else BOTTLE, taper=lambda t: 1.0 if t < 0.55 else 0.5)
    man_(w, at(840, -640, 200), 400, W.unit(at(-0.75, 0.55, 0.35)), CHAIN, GOAT, "man")


def build(w):
    goat(w)
    chain(w)
    town(w)
    B.first(w, "eye", "bottle", "horn", "muzzle", "beard", "ear", "head", "medal", "ray", "link", "goat", "manface", "man", "empty", "dust")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(460, 760, 1160).tolist(), "target": at(80, 640, 220).tolist(), "fov": 80},
    "chain": {"pos": at(-560, 120, 1220).tolist(), "target": at(-80, 60, 240).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "BarrelCactus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Hare", "Time"), ("Moth", "Charge"), ("Swallow", "Space"))]
HIVES = []
