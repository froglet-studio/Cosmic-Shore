"""Five hippos in a lake, in a ring round the core, with only their tops showing.

There were four of them. That was in 1981.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hippolake"
SEED = 1729
NAME = "He Had Only Bought the Four"
DESCRIPTION = "There's a man in Colombia, he's got more money than he knows what to do with, and it's best not to ask. And he's bought himself a zoo. He's got giraffes. He's got four hippos, he's put them in the lake at the bottom of the garden. And then there's been some bother, and he's gone, and they've come and taken all the animals to proper places. And they've got to the hippos. And there's one man's gone in with a rope, and he's come out. And they've had a talk, and they've said, we'll leave the hippos. They'll not manage. And it's lovely there, for a hippo. There's no lions. There's no dry season. They've thought they've died and gone to heaven. And there's a hundred and sixty of them now. They go down the high street. There's one got as far as the petrol station."
SUBJECT = "Hippos living wild in a lake in Colombia, descended from four in a private zoo, a pod with only backs and heads showing"
PARTS = {"nucleus": "Dontletgo", "membrane": "Fairsfair", "cytoplasm": ("Bubbles", "even"), "sky": "Dontreaditout"}
ORIGIN = {
    "maker": "five living hippos, who like it here",
    "today": "a man with a rope, who came out again",
    "needs": "a lake at the bottom of somebody's garden in Colombia",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LAKE, WEED, HIPPO = W.TEAMS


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


def hippo(w, a0, k):
    """one of them, with only its top showing"""
    R = 735; o, t = ring(a0, 1), ring(a0 + math.pi / 2, 1); G = lambda x, y, z: ring(a0 + x / R, R + y, z)
    P = curve([G(-300, 0, -30), G(-190, 0, 20), G(-60, 0, 30), G(20, 0, 40)], 560, 900, 21); tube_(w, P, [(0, 70), (0.35, 128), (0.8, 122), (1, 100)], "hippo", 40, 22, lambda x, f, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else HIPPO, Z)
    c = G(96, 0, 74); f = W.unit(ring(a0 + 96 / R + math.pi / 2, 0.92) + Z * 0.38); s = W.unit(np.cross(Z, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (96, 82, 112), 170, (27, 28, 27), lambda i, d: HIPPO); m0 = c + f * 160 - u * 6; w.part = "muzzle"; ball(w, m0, (s, u, f), (112, 78, 84), 150, (27, 28, 27), lambda i, d: W.BLUE if i % 13 == 0 else HIPPO)
    for m in (-1, 1):
        eye_(w, c + s * m * 62 + u * 76 + f * 14, W.unit(u + s * m * 0.5 + f * 0.3), f, 42, WEED); w.part = "ear"; rd(w, [c + s * m * (74 + 14 * g) + u * (66 + 12 * g) - f * (66 + 6 * g) for g in range(4)], 38, 32, 21, lambda g, *_: WEED if g == 1 else HIPPO); w.part = "nostril"; w.plate(m0 + s * m * 48 + u * 76 + f * 24, W.unit(u + f * 0.4), f, (34, 34, 40), LAKE)
        for g in range(2):
            w.part = "tooth"; rd(w, [m0 + s * m * (38 + 34 * g) + f * 88 - u * (22 + 18 * e) for e in range(2)], 24, 26, 18, WEED)
    for r, n in ((190, 26), (240, 30)):                                    # they'll not manage, they said
        for i in range(n):
            b = i / n * math.tau; p = c + f * 60 + s * r * 0.9 * math.cos(b) + f * r * 1.15 * math.sin(b); p = p + Z * (-34 - p @ Z); w.part = "ripple"
            if 505 < np.linalg.norm(p) < 1104:
                w.plate(p, Z, W.unit(s * -math.sin(b) * 0.9 + f * 1.15 * math.cos(b)), (24, 28, 44), W.BLUE if i % 3 == 0 else LAKE)


def lake(w):
    for i in range(900):
        a = i * W.GOLDEN; r = 1080 * math.sqrt((i + 0.5) / 900); v = math.sin(r / 58); p = ring(a, r, -84 + 12 * v); w.part = "water"
        if 505 < np.linalg.norm(p) < 1104:
            w.plate(p, W.unit(Z + ring(a, 0.2 * math.cos(r / 58))), ring(a, 1), (54, 16, 54), W.BLUE if v > 0.8 else LAKE)
    for q in range(16):
        a = math.radians(11 + 22.5 * q); r = 985 + 30 * math.sin(5 * q); w.part = "pad"; disc_(w, ring(a, r, -30), Z, 60, WEED, "pad", 10, 34)
        for g in range(3):
            w.part = "reed"; rd(w, [ring(a + 0.10 + 0.03 * g, 1010 - 10 * g, -40) + Z * 26 * e + ring(a, 1) * -1.6 * e for e in range(9 + 2 * g)], 34, 44, 25, lambda e, *_: W.BLUE if e > 7 else WEED)


def build(w):
    for q in range(5):
        hippo(w, math.radians(60 + 72 * q), 1.0)
    lake(w)
    B.first(w, "eye", "nostril", "tooth", "ear", "muzzle", "head", "hippo", "ripple", "pad", "reed", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "one": {"pos": at(520, 560, 900).tolist(), "target": at(260, 560, 40).tolist(), "fov": 76},
    "low": {"pos": at(-760, -420, 620).tolist(), "target": at(-200, -260, 40).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Lotus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Egret", "Mass"), ("Dragonfly", "Time"), ("Gecko", "Charge"), ("Butterfly", "Space"))]
HIVES = []
