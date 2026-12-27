"""A shop with grass growing on its roof, the core in the shop, and four goats having their lunch on top.

It was meant to be a joke.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goatroof"
SEED = 1597
NAME = "It Saves Getting the Mower Up There"
DESCRIPTION = "He came from Norway and he built it like they do at home, with a lawn on. And then it grew. That's lawns. And his son-in-law'd had some wine, and he said, what you want up there is goats. So they borrowed some for the weekend for a laugh. That's fifty years ago. There's lorries stop. There's a coach stops from Japan. They come for the pancakes, they've got two hundred sorts of cheese in there, they've got a clock with a trout in it, and nobody's looking at any of that, they're all out in the car park with their heads back. And there's a goat looks over the edge. It's got a daisy. It's looking at you like you're the one on the roof. They come down at night, there's a little bridge. One doesn't like it when it rains. You're in there trying to choose a jam, and over your head there's somebody walking about in clogs. They've got a rule that there's to be no goats on anybody else's roof, they had it written down."
SUBJECT = "Goats grazing on the turf roof of the Old Country Market at Coombs, Vancouver Island, sod roof shop, cheese."
PARTS = {"nucleus": "Paintedwagon", "membrane": "Cliffmonastery", "cytoplasm": ("Wonkywheel", "even"), "sky": "Onlybit"}
ORIGIN = {
    "maker": "living goats, and a lawn in the wrong place",
    "today": "somebody who'd had some wine",
    "needs": "a market at Coombs, on Vancouver Island",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROOF, SHOP, GOAT = W.TEAMS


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


def goat(w, c, f, k, down, q):
    """c the middle of its body, k its length"""
    u = Y; s = np.cross(u, f); P = curve([c - f * k * 0.42, c, c + f * k * 0.30, c + f * k * (0.50 if not down else 0.54) + u * k * (0.26 if not down else -0.04)], 500, 1110, k * 0.085); tube_(w, P, [(0, k * 0.15), (0.35, k * 0.20), (0.72, k * 0.16), (1, k * 0.10)], "goat", k * 0.105, 30, lambda t, g, i, j: W.BLUE if i % 5 == 4 or (q % 2 and t > 0.6) else GOAT, u)
    h = P[-1] + f * k * 0.10 + u * k * (0.10 if not down else -0.10); d = W.unit(f * 0.86 - u * (0.35 if not down else 0.80)); n = W.unit(u - d * (u @ d)); w.part = "head"; w.rod([h + d * k * (0.075 * i - 0.05) for i in range(6)], k * 0.19, k * 0.19, k * 0.075, lambda i, *_: W.BLUE if i in (4,) else GOAT, taper=lambda t: 1.2 - 0.5 * t); w.part = "beard"; rd(w, [h + d * k * 0.26 - u * k * (0.10 + 0.06 * i) for i in range(3)], k * 0.07, k * 0.05, k * 0.06, W.BLUE)
    for m in (-1, 1):
        w.part = "eye"; w.plate(h + d * k * 0.06 + s * m * k * 0.115 + n * k * 0.05, s * m, d, (k * 0.05, 18, k * 0.07), SHOP); w.part = "horn"; rd(w, [h - d * k * 0.04 + n * k * (0.12 + 0.07 * i) - f * k * 0.022 * i * i + s * m * k * (0.045 + 0.012 * i) for i in range(6)], k * 0.06, k * 0.06, k * 0.075, lambda i, *_: W.BLUE if i % 2 else SHOP, taper=lambda t: 1.3 - 0.7 * t); w.part = "ear"; rd(w, [h - d * k * 0.03 + s * m * k * (0.13 + 0.06 * i) + n * k * 0.02 for i in range(3)], k * 0.08, 15, k * 0.06, GOAT, normal=n)
        for x in (-0.32, 0.26):
            w.part = "leg"; rd(w, [c + f * k * (x + 0.02 * m) + s * m * k * 0.10 - u * k * (0.18 + 0.072 * i) for i in range(6)], k * 0.075, k * 0.07, k * 0.07, lambda i, *_: SHOP if i == 5 else GOAT)
    w.part = "tail"; rd(w, [c - f * k * (0.50 + 0.03 * i) + u * k * (0.10 + 0.055 * i) for i in range(3)], k * 0.07, k * 0.05, k * 0.055, W.BLUE)


def shop(w):
    for i in range(-10, 11):                                               # a lawn, on a slope each side
        x = 88 * i; y = 640 - 0.36 * abs(x)
        for j in range(-4, 5):
            p = at(x, y, 92 * j); w.part = "roof"
            if 505 < np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(Y + X * 0.36 * np.sign(x)), X, (86, 11, 86), W.BLUE if j in (-4, 4) and i % 2 == 0 else ROOF)
                for q in range(4):
                    b = 1.9 * i + 2.7 * j + 1.6 * q; o = at(math.cos(b), 0, math.sin(b)); w.part = "turf"; v = p + o * 28 + Y * 40; w.plate(v, W.unit(o + Y * 0.2), W.unit(Y - o * 0.2), (24, 7, 46), W.BLUE if (i + j + q) % 7 == 0 else ROOF)
    for m in (-1, 1):
        for j in range(5):
            w.part = "post"; rd(w, [at(700 * m, 330 - 60 * i, -340 + 170 * j) for i in range(17)], 48, 48, 56, lambda i, *_: W.BLUE if i % 6 == 0 else SHOP)
        for k in range(4):                                                 # two hundred sorts of cheese
            y = 170 - 180 * k; w.part = "shelf"; rd(w, [at(610 * m, y, -300 + 76 * i) for i in range(9)], 110, 18, 70, lambda i, *_: W.BLUE if i % 4 == 0 else SHOP, normal=Y)
            for i in range(5):
                c = at(610 * m, y + 58, -270 + 140 * i)
                if 500 < np.linalg.norm(c) - 30:
                    w.part = "cheese"
                    for e in range(8):
                        a = e / 8 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.plate(c + o * 40, o, Y, (28, 16, 62 if (i + k) % 2 else 40), W.BLUE if e == i else SHOP)
    for i in range(-10, 11):
        for j in range(-9, 11):
            p = at(92 * i, -735, 92 * j); w.part = "yard"
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y, X, (84, 7, 84), W.BLUE if (3 * i + 5 * j) % 13 == 0 else ROOF)


def build(w):
    for q, (x, z, dx, dz, k, dn) in enumerate(((330, 270, 0.80, 0.60, 380, True), (90, 140, 0.70, 0.71, 380, False), (-300, 250, -0.80, 0.60, 350, False), (-700, 130, 0.55, 0.83, 320, True))):
        f = W.unit(at(dx, 0, dz)); y = 640 - 0.36 * abs(x) + 26 + 0.60 * k; c = at(x, y, z); c = hold(c, 500, 960); goat(w, c, f, k, dn, q)
    shop(w)
    man_(w, at(120, -700, 700), 150, W.unit(at(0, 0.3, -1)), SHOP, GOAT, "man"); man_(w, at(-110, -700, 740), 130, W.unit(at(0, 0.3, -1)), SHOP, GOAT, "lady")
    B.first(w, "eye", "horn", "head", "ear", "beard", "goat", "leg", "tail", "roof", "turf", "manface", "man", "ladyface", "lady", "cheese", "shelf", "post", "yard")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "goats": {"pos": at(120, 860, 1080).tolist(), "target": at(80, 720, 160).tolist(), "fov": 88},
    "shop": {"pos": at(-300, -60, 1040).tolist(), "target": at(-600, 0, 0).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Butterfly", "Time"), ("Swallow", "Charge"), ("Mouse", "Space"))]
HIVES = []
