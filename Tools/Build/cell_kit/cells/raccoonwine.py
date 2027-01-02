"""A raccoon on its back on the floor of an off-licence with its arms round the core, seen from above.

It's had one off every shelf.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "raccoonwine"
SEED = 1722
NAME = "He Had Started on the Bottom Shelf"
DESCRIPTION = "He's come in to open up, he's got his keys. And there's glass everywhere. There's bottles all over the floor. And he's thought, we've been robbed. And there's nothing gone. The till's all right. It's just the one shelf, it's the bottom one, and it goes along, there's whisky, and there's rum, and there's the one that's like peanut butter. And he's followed it. It goes round the corner, it's all wet, there's little hands. And there's a raccoon. It's flat out on the floor by the toilet, face up. It's got its arms out. It'd come in through the ceiling. And he's rung the lady and she's come with a box, and she's said, is it breathing, and it's snored. And they've let it sleep it off. It had a bit of a head. They let it go on the Sunday, and it wouldn't look at anybody."
SUBJECT = "A drunk raccoon asleep on its back on the floor of a liquor store after drinking the bottles"
PARTS = {"nucleus": "Overdue", "membrane": "Justtheonebiscuit", "cytoplasm": ("Drop", "even"), "sky": "Trench"}
ORIGIN = {
    "maker": "a living raccoon who is not well",
    "today": "a man with his keys",
    "needs": "a shop in Virginia, on a Saturday in November",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FLOOR, BOTTLE, RACCOON = W.TEAMS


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


def raccoon(w):
    c = at(20, 730, 150); f = W.unit(at(0.10, 0.14, 0.98)); s, u = hd(w, c, f, (168, 136, 126), 270, (31, 26, 31), lambda i, d: W.BLUE if -0.15 < d[1] < 0.30 and abs(d[0]) > 0.22 else RACCOON); w.part = "muzzle"; w.rod([hold(c + f * (112 + 20 * k) - u * 36, 500, 1100) for k in range(5)], 84, 70, 20, lambda k, *_: FLOOR if k == 4 else RACCOON, taper=lambda t: 1.15 - 0.5 * t)
    for m in (-1, 1):
        e = c + s * m * 72 + u * 26 + f * 116; w.part = "shut"; rd(w, [e + s * (k - 1.5) * 22 - u * (10 - 6 * (k - 1.5) ** 2) for k in range(4)], 26, 30, 21, FLOOR); w.part = "ear"; b = c + s * m * 136 + u * 112
        for r, n, k, C in ((50, 10, 38, RACCOON), (16, 4, 30, BOTTLE)):
            for i in range(n):
                a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a); w.plate(b + o * r, f, o, (math.tau * r / n * 0.86, 40, k), C)
        A = curve([at(190 * m, 600, 60), at(520 * m, 420, 130), at(620 * m, 60, 200), at(430 * m, -220, 360), at(150 * m, -290, 440)], 520, 800, 21); tube_(w, A, [(0, 92), (0.6, 74), (1, 58)], "arm", 35, 24, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else RACCOON, Z)
        for g in range(4):                                                 # there's little hands
            w.part = "finger"; rd(w, [at((130 - 22 * k) * m, -240 - 34 * g, 470 + 3 * k) for k in range(4)], 24, 28, 21, BOTTLE)
        L = curve([at(230 * m, -470, 0), at(400 * m, -640, 60), at(560 * m, -790, 130)], 510, 1050, 21); tube_(w, L, [(0, 118), (1, 72)], "leg", 36, 24, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else RACCOON, Z); w.part = "sole"; h = at(585 * m, -800, 210)
        for r, n, k in ((54, 10, 38), (18, 4, 30)):
            for i in range(n):
                a = i / n * math.tau; w.plate(h + ring(a, r), Z, ring(a, 1), (math.tau * r / n * 0.86, 36, k), BOTTLE)
    for r, z, n in ((470, -230, 50), (520, -150, 54), (545, -70, 56)):
        for i in range(n):
            a = i / n * math.tau; w.part = "side"; w.plate(ring(a, r, z), W.unit(ring(a, 1) + Z * 0.002 * z), Z, (math.tau * r / n * 0.9, 34, 70), W.BLUE if i % 9 == 0 else RACCOON)
    T = curve([at(60, -540, -60), at(40, -760, -40), at(-190, -960, 20), at(-420, -930, 60)], 520, 1040, 21); tube_(w, T, [(0, 70), (0.5, 96), (1, 60)], "tail", 36, 26, lambda t, f1, i, q: BOTTLE if i % 7 > 3 else RACCOON, Z)


def bottle(w, p, d, k, C):
    d = W.unit(d); s = W.unit(np.cross(d, Z)); w.part = "bottle"
    for j in range(9):
        r = (44 if j < 5 else 34 if j == 5 else 18) * k; n = max(6, int(math.tau * r / 30)); b = p + d * 34 * k * (j - 4)
        for i in range(n):
            a = i / n * math.tau; o = s * math.cos(a) + Z * math.sin(a); w.plate(b + o * r, o, d, (math.tau * r / n * 0.86, 34, 32 * k), W.BLUE if j == 8 or j in (2, 3) and i % 2 else C) if 500 < np.linalg.norm(b + o * r) < 1106 else None


def shop(w):                                                               # it's had one off every shelf
    for q in range(11):
        g = math.radians((8, 28, 44, 62, 118, 136, 152, 172, 198, 342, 214)[q]); r = 890 + 50 * math.sin(3 * q); bottle(w, ring(g, r, -30), ring(g + 0.9 * math.sin(2.1 * q), 1), 1.0, BOTTLE if q % 3 else FLOOR)
    for i in range(-11, 12):
        for j in range(-11, 12):
            p = at(96 * i, 96 * j, -300); w.part = "floor"
            if 540 < np.linalg.norm(p) < 1104:
                w.plate(p, Z, X, (89, 8, 89), W.BLUE if (i + j) % 6 == 0 else FLOOR)
    for i in range(46):
        a = i * W.GOLDEN; r = 640 + 420 * ((i * 0.7549) % 1); w.part = "glass"; p = ring(a, r, -262); w.plate(p, W.unit(Z + X * 0.5 * math.sin(i)), W.unit(X + Y * math.cos(3 * i)), (26, 24, 40), BOTTLE) if np.linalg.norm(p) < 1104 else None


def build(w):
    raccoon(w)
    shop(w)
    B.first(w, "shut", "muzzle", "ear", "head", "finger", "sole", "arm", "leg", "tail", "side", "bottle", "glass", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-200, 860, 1120).tolist(), "target": at(20, 640, 140).tolist(), "fov": 78},
    "feet": {"pos": at(420, -620, 1100).tolist(), "target": at(60, -560, 120).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Crayfish", "Space"))]
HIVES = []
