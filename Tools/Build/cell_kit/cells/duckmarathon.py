"""A duck running a marathon, coming straight at you, and the core's its tummy.

It's got somebody on each side of it. They're not going as well as it is.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "duckmarathon"
SEED = 1714
NAME = "It Had Been Saving Itself for the Last Mile"
DESCRIPTION = "It's New York, and it's the marathon, and there's fifty thousand of them. And there's a duck. It's a white one, it's called Wrinkle. And somebody's made it some shoes. They're red. And it's come out on to the road and it's running. It's going like this, it's all from the hips. And there's a man who's trained for a year. He's had his toenails off. And he's heard this noise behind him, slap, slap, slap. And it's gone past. It didn't look at him. And everybody's shouting, go on, duck. They'd not been shouting for him. And there's a woman on the corner with a cup of water, she's held it down, it's had it, it's had the cup. Well, it only did the half a mile. But they gave it a medal. It's got it on in the bath."
SUBJECT = "A white pekin duck in red shoes running the New York marathon among the runners"
PARTS = {"nucleus": "Onlyaminute", "membrane": "Onetoomanyinthelegs", "cytoplasm": ("Petal", "streams"), "sky": "Itisntmine"}
ORIGIN = {
    "maker": "a living duck in red shoes",
    "today": "a man who has trained for a year",
    "needs": "New York, on a Sunday in November",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROAD, RUNNER, DUCK = W.TEAMS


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


def duck(w):
    for z, r, n, k in ((-150, 500, 60, 60), (-80, 540, 64, 64), (-6, 556, 66, 66), (68, 548, 66, 64), (140, 512, 62, 60)):
        for i in range(n):
            a = i / n * math.tau; o = ring(a, 1); p = o * r * (1 + 0.05 * math.sin(a)) + Z * z; w.part = "belly"; w.plate(p, W.unit(o + Z * 0.0042 * z), Z, (math.tau * r / n * 0.9, 34, k), W.BLUE if (i + int(z / 70)) % 8 == 0 else DUCK)
    P = curve([at(0, 590, 0), at(10, 690, 50), at(0, 780, 90)], 560, 860, 20); tube_(w, P, [(0, 124), (1, 88)], "neck", 36, 22, lambda t, f, i, q: W.BLUE if i % 5 == 4 else DUCK, Z); c = at(0, 850, 130); f = W.unit(at(0.42, 0.04, 0.91)); s, u = hd(w, c, f, (134, 126, 134), 260, (33, 28, 33), lambda i, d: W.BLUE if i % 19 == 0 else DUCK); w.part = "bill"
    for k in range(7):
        for g in (-1, 0, 1):
            w.plate(c + f * (130 + 22 * k) - u * (12 + 3 * k - 0.6 * k * k) + s * g * (34 + 3 * k), W.unit(u + f * 0.1), f, (33 + 2 * k, 40, 21), W.BLUE if k == 1 and g == 0 else RUNNER)
    for m in (-1, 1):
        eye_(w, c + s * m * 98 + u * 38 + f * 74, W.unit(s * m + f * 0.8), u, 50, ROAD)
        for k in range(7):                                                 # it's all from the hips
            a = math.radians(34 - 15 * k); d = at(m * math.cos(a), math.sin(a), 0.05); b = at(590 * m, 130 - 34 * k, 0); w.part = "wing"; rd(w, [b + d * (10 + 30 * g) for g in range(13 - k)], 66 - 3 * k, 34, 29, lambda g, *_: W.BLUE if g in (4, 9) else DUCK, normal=Z, taper=lambda t: 1.1 - 0.5 * t)
        up = m > 0; L = curve([at(200 * m, -560, 60), at(250 * m, -640, 180 if up else 40), at(230 * m, -700 if not up else -650, 330 if up else 20)], 560, 900, 21); w.part = "leg"; w.rod(list(L), 62, 60, 21, RUNNER); h = L[-1]; n0 = W.unit(at(0, 0.35, 1)) if up else Y; d0 = W.unit(at(0, 1, -0.3)) if up else Z
        for r in range(7):
            for g in range(-3, 4):
                if abs(g) <= 0.5 + 0.45 * r:
                    p = h + (d0 * (r - (3 if up else 1)) * 32 + X * g * 33) + n0 * 30; w.part = "shoe"; w.plate(p, n0, d0, (30, 44, 29), W.BLUE if r == 6 or (g == 0 and r % 2) else RUNNER) if np.linalg.norm(p) < 1106 else None
    w.part = "tail"
    for g in range(-2, 3):
        rd(w, [at(g * (34 + 12 * k), 380 + 34 * k, -400 - 26 * k) for k in range(8)], 46, 32, 30, lambda k, *_: W.BLUE if k == 7 else DUCK)


def race(w):                                                               # he's had his toenails off
    for q, (x, z, h) in enumerate(((-760, 260, 640), (760, 220, 620), (-520, -640, 560), (520, -650, 560), (0, -860, 460))):
        b = at(x, -690, z); hh, s = man_(w, b, h, W.unit(at(-0.1 * x / 700, 0.05, 1)), RUNNER if q % 2 else ROAD, DUCK, "man"); w.part = "bib"
        for i in (-1, 0, 1):
            for j in (0, 1):
                p = b + at(38 * i, h * 0.72 + 42 * j, h * 0.30); w.plate(p, Z, X, (34, 26, 38), W.BLUE) if np.linalg.norm(p) < 1106 else None
    for i in range(-8, 9):
        for j in range(-8, 9):
            p = at(108 * i, -815, 108 * j); w.part = "road"
            if np.linalg.norm(p) < 1102:
                w.plate(p, Y, X, (101, 20, 101), W.BLUE if i == 0 and j % 2 or abs(i) == 5 else ROAD)
    for m in (-1, 1):
        for k in range(16):
            a = math.radians(98 + 5.4 * k); p = at(math.cos(a) * 1040 * m, math.sin(a) * 1000, -300); w.part = "banner"; w.plate(p, Z, ring(a, 1), (90, 24, 96), W.BLUE if k % 4 == 0 else ROAD) if np.linalg.norm(p) < 1106 else None


def build(w):
    duck(w)
    race(w)
    B.first(w, "eye", "bill", "head", "neck", "shoe", "leg", "belly", "wing", "tail", "bib", "manface", "man", "road", "banner")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(360, 900, 1080).tolist(), "target": at(40, 700, 120).tolist(), "fov": 80},
    "shoes": {"pos": at(-380, -380, 1180).tolist(), "target": at(0, -480, 180).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Bee", "Time"), ("Swallow", "Charge"), ("Mouse", "Space"))]
HIVES = []
