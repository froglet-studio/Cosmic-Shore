"""An old coat on a nail, with the core in the pocket and a robin sitting on it.

It's his best gardening one. It's got the good string in it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "robinpocket"
SEED = 1688
NAME = "He Will Have to Wear the Other One"
DESCRIPTION = "He hangs it up in the shed. He's had it thirty years, it's more string than coat. He's been in for his tea, he's been in for the weekend, it's rained. And he's gone to put it on, and he's got one arm in, and the pocket's looked at him. It's a robin. She's had some moss in and she's had some leaves and a bit off the dog, and it's all gone round in a ring, and she's sat in it. She's got five eggs under her. And he's stood there. He's still got the one arm in. And she's not moving. She's looking at him like it's him that's in the wrong place. So he's had to take it off, a bit at a time, like you do with a baby. And he's hung it back up. It's three weeks. He's had to go in sideways for his spade. He's done all the potatoes in his wedding jacket. And one morning there's five of them stood along the collar. And his sandwich is gone. It was in the other pocket."
SUBJECT = "A European robin, Erithacus rubecula, nesting in the pocket of an old gardening coat hanging on a nail in a potting shed, with eggs and fledglings."
PARTS = {"nucleus": "Thismaysting", "membrane": "Veins", "cytoplasm": ("Feather", "even"), "sky": "Lanterns"}
ORIGIN = {
    "maker": "a living robin, and a gardener with only two coats",
    "today": "a man in his wedding jacket",
    "needs": "a shed at the bottom of a garden, in April",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
COAT, SHED, ROBIN = W.TEAMS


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


def coat(w):
    H = lambda x, y: -150 - 0.00042 * x * x + 46 * math.sin(x / 105 + 0.6 * math.sin(y / 240))
    for i in range(-11, 12):                                               # he's had it thirty years
        for j in range(26):
            y = 700 - 62 * j; wd = 30 + 0.0125 * (700 - y); x = i * wd * 1.62; z = H(x, y); p = at(x, y, z)
            if y > 560 and abs(i) < 3 or not 500 < np.linalg.norm(p) < 1092:
                continue
            w.part = "coat"; w.plate(p, W.unit(Z + X * 0.0009 * x - X * 0.36 * math.cos(x / 105)), Y, (wd * 1.42, 8, 58), W.BLUE if i in (-11, 11) or j == 24 or (i == 0 and j % 3 == 0) else COAT)
    for m in (-1, 1):
        S = curve([at(470 * m, 640, -130), at(700 * m, 380, -40), at(800 * m, -40, 60), at(770 * m, -440, 150)], 700, 960, 24); tube_(w, S, [(0, 118), (1, 104)], "sleeve", 42, 6, lambda t, f, i, q: W.BLUE if i > len(S) - 3 or i == int(0.45 * len(S)) else COAT, Z)
        w.part = "collar"
        for j in range(5):
            for k in range(3):
                w.plate(at(m * (110 + 52 * j + 26 * k), 760 - 44 * j - 46 * k, -60 + 20 * k), W.unit(at(0.3 * m, 0.4, 1)), W.unit(at(m, -0.8, 0)), (56, 26, 58), W.BLUE if k == 2 else COAT)
    for a in range(-6, 7):                                                 # and the pocket's looked at him
        for j in range(7):
            t = math.radians(90 + 15 * a); r = 505 + 16 * j; p = at(r * math.cos(t), -60 - 72 * j, r * math.sin(t) * 0.99)
            if np.linalg.norm(p) > 500:
                w.part = "pocket"; w.plate(p, at(math.cos(t), 0, math.sin(t)), Y, (math.radians(15) * r * 0.9, 12, 66), W.BLUE if j == 0 or abs(a) == 6 else COAT)
    for q in range(5):
        w.part = "button"; ball(w, at(66, -560 - 88 * q, 30), (X, Y, Z), (38, 38, 26), 14, (28, 28, 28), lambda i, d: SHED)


def robin(w):
    c = at(40, 640, 210)                                                   # she's sat in it
    for i, d in enumerate(W.fibonacci(330)):
        g = np.array([d @ X, d @ Y, d @ Z]); p = c + at(*(g * np.array([250, 170, 190])))
        if np.linalg.norm(p) > 506:
            w.part = "robin"; w.plate(p, W.unit(at(*(g / np.array([250, 170, 190])))), W.unit(Y + X * 0.2), (37, 34, 37), W.BLUE if i % 13 == 0 else SHED if g[0] < -0.35 and g[2] < 0.55 else ROBIN)
    h = c + at(210, 170, 90); f = W.unit(at(0.62, 0.02, 0.78)); s, u = hd(w, h, f, (138, 130, 134), 230, (33, 36, 33), lambda i, d: SHED if d @ (Y - Z * 0.55) > 0.62 else W.BLUE if i % 17 == 0 else ROBIN)
    w.part = "beak"; rd(w, [h + f * (134 + 20 * k) - u * 8 for k in range(5)], 48, 40, 20, lambda k, *_: W.BLUE if k == 0 else SHED, taper=lambda t: 1.1 - 0.8 * t)
    for m in (-1, 1):
        eye_(w, h + s * m * 86 + u * 34 + f * 82, W.unit(s * m * 0.8 + f + u * 0.1), u, 50, COAT)
    w.part = "tail"
    for g in range(-2, 3):
        rd(w, [c + at(-250 - 27 * k, 60 + 11 * k, g * (22 + 4 * k)) for k in range(9)], 36, 24, 27, lambda k, *_: W.BLUE if k == 8 else SHED)
    for q in range(150):                                                   # it's all gone round in a ring
        a = q * W.GOLDEN; r = 455 + 90 * ((q * 0.7549) % 1); p = at(r * math.cos(a), 150 + 190 * ((q * 0.5698) % 1), r * math.sin(a)); w.part = "moss"
        if 500 < np.linalg.norm(p) < 760:
            w.plate(p, W.unit(at(math.cos(a), 0.5, math.sin(a))), W.unit(at(-math.sin(a), 0.4 * math.sin(3 * q), math.cos(a))), (28, 20, 96), W.BLUE if q % 6 == 0 else SHED)


def chicks(w):                                                             # five of them stood along the collar
    for q in range(5):
        c = at((-430, -290, 480, 610, 735)[q], (690, 790, 720, 640, 500)[q], 60 + 12 * q); w.part = "chick"; ball(w, c, (X, Y, Z), (62, 66, 62), 46, (30, 34, 30), lambda i, d: W.BLUE if i % 11 == 0 else ROBIN)
        ball(w, c + at(14, 92, 24), (X, Y, Z), (44, 40, 42), 24, (27, 32, 27), lambda i, d: ROBIN); w.part = "gape"; rd(w, [c + at(24 + 8 * k, 96 + 3 * k, 74 + 20 * k) for k in range(3)], 40, 34, 20, lambda k, *_: W.BLUE if k == 0 else SHED)


def shed(w):
    for i in range(-8, 9):
        for j in range(-9, 11):
            p = at(118 * i, 100 * j, -620)
            if 560 < np.linalg.norm(p) < 1100:
                w.part = "plank"; w.plate(p, Z, Y, (108, 6, 96), W.BLUE if (3 * i + j) % 11 == 0 else SHED)
    w.part = "nail"; rd(w, [at(0, 880, -300 + 28 * k) for k in range(8)], 36, 36, 28, lambda k, *_: W.BLUE if k == 7 else SHED)
    b = at(-880, -560, 330); rd(w, [b + at(0, 30 * k, -3 * k) for k in range(22)], 36, 36, 30, SHED); w.part = "spade"
    for i in range(-2, 3):
        for j in range(4):
            p = b + at(36 * i, -40 - 38 * j, 12); w.plate(p, Z, Y, (33, 26, 35), W.BLUE if j == 0 else SHED) if np.linalg.norm(p) < 1104 else None


def build(w):
    robin(w)
    chicks(w)
    coat(w)
    shed(w)
    B.first(w, "eye", "beak", "head", "robin", "tail", "gape", "chick", "button", "collar", "moss", "pocket", "sleeve", "coat", "nail", "spade", "plank")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "robin": {"pos": at(420, 700, 1220).tolist(), "target": at(140, 620, 200).tolist(), "fov": 76},
    "pocket": {"pos": at(-560, 120, 1240).tolist(), "target": at(-60, 60, 240).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Beetle", "Time"), ("Mouse", "Charge"), ("Bee", "Space"))]
HIVES = []
