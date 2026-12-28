"""A walrus sat on top of the scales, and the core's the dial.

It's gone round twice. She's breathing in.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "walrusweigh"
SEED = 1856
NAME = "She Would Like It Done Before Lunch"
DESCRIPTION = "Once a year at the zoo they weigh everybody. They do the lot. They do the stick insects in a jam jar. And the owls get on, they're used to it. And they've to do the penguins one at a time because they all want a go. And there's the walrus. She's a big girl and she knows what day it is. She's seen the scales come out. And there's a man there with a bucket, and he's put a herring on the scales, and she's looked at it. And she's put one flipper on. And he said, all of you. And she's got on. And it's gone round. And it's gone round again. And he's writing it down, and she's got her chin on his arm and she's having a look at what he's putting. And she's took the pencil. And he said, it's a kilo less than last year. And she's gone off with the whole bucket. She'd had one foot on the floor."
SUBJECT = "walrus weighed on a big spring scale at the zoo on the annual weigh-in day, keeper with a bucket of herring"
PARTS = {"nucleus": "Orrery", "membrane": "Foam", "cytoplasm": ("Bubbles", "even"), "sky": "Donotletgo"}
ORIGIN = {
    "maker": "a living walrus who knows what day it is",
    "today": "a man with a bucket and a pencil",
    "needs": "a zoo, on the day they do everybody",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SCALES, KEEPER, WALRUS = W.TEAMS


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



def walrus(w):
    P = curve([at(-800, 560, -40), at(-600, 650, -20), at(-300, 740, 0), at(20, 790, 0), at(290, 800, 60), at(410, 850, 130)], 640, 1000, 17); tube_(w, P, [(0, 60), (0.2, 118), (0.6, 176), (0.85, 158), (1, 122)], "body", 40, 9, lambda t, a, i, q: W.BLUE if i % 7 == 0 and q % 2 else WALRUS, Z)
    c = at(440, 800, 240); f = W.unit(at(0.42, -0.40, 0.82)); s, u = hd(w, c, f, (142, 126, 132), 220, (34, 22, 34), lambda i, d: WALRUS)
    for m in (-1, 1):
        lump(w, c + s * m * 62 - u * 38 + f * 116, s, u, f, (72, 60, 56), 34, 28, lambda i, d: W.BLUE if i % 3 == 0 else WALRUS, "pad", 26)
        eye_(w, c + s * m * 88 + u * 52 + f * 92, W.unit(f + s * m * 0.7), u, 44, SCALES)
        T = [c + s * m * (54 + 5 * k) - u * (92 + 34 * k) + f * (132 + 3 * k - 1.2 * k * k) for k in range(8)]; w.part = "tusk"; rd(w, [p for p in T if np.linalg.norm(p) > 478], 44, 50, 33, W.BLUE, taper=lambda t: 1.15 - 0.6 * t)
        for k in range(4):                                                 # whiskers like a yard brush
            w.part = "whisker"; o = c + s * m * (96 + 14 * k) - u * (44 + 12 * k) + f * (150 - 14 * k); rd(w, [o + (s * m * 0.8 - u * 0.5 + f * 0.4) * 30 * j for j in range(3)], 12, 36, 29, KEEPER)
        F = curve([at(260 + 40 * m, 700, 150 * m), at(330 + 90 * m, 590, 210 * m), at(420 + 120 * m, 520, 230 * m)], 500, 900, 24); w.part = "flipper"; rd(w, F, 96, 40, 23, lambda k, *_: W.BLUE if k % 4 == 3 else WALRUS, normal=W.unit(Y + Z * 0.5 * m))
    w.part = "nose"; w.plate(c + f * 166 - u * 2, f, u, (58, 40, 30), SCALES)
    for m in (-1, 1):
        w.part = "tail"; rd(w, [at(-820 - 28 * k, 540 + 10 * k, 60 * m + 26 * m * k) for k in range(5)], 66, 40, 30, lambda k, *_: W.BLUE if k == 4 else WALRUS, normal=Y)


def scales(w):
    for i in range(15):                                                    # she's sat on this
        for j in range(5):
            x = -560 + 80 * i; p = at(x, 510, -160 + 84 * j); w.part = "pan"
            if np.linalg.norm(p) > 480:
                w.plate(p, Y, X, (80, 20, 76), W.BLUE if j in (0, 4) or i in (0, 14) else SCALES)
    for g, (r, z, n) in enumerate(((500, 60, 44), (572, 90, 50), (640, 60, 56))):   # and it's gone round twice
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "dial"; p = o * r + Z * z
            if p[1] < 455:
                w.plate(p, W.unit(Z + o * (g - 1) * 0.8), o, (math.tau * r / n * 0.9, 22, 66), W.BLUE if g == 1 and i % 5 == 0 else SCALES)
    for q in range(20):
        a = q / 20 * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "mark"; L = 3 if q % 5 == 0 else 2
        if (o * 540)[1] < 420:
            rd(w, [o * (536 + 30 * k) + Z * 140 for k in range(L)], 24, 40, 29, KEEPER, normal=Z)
    a = math.radians(212); o = X * math.cos(a) + Y * math.sin(a); w.part = "needle"; rd(w, [o * r + Z * 200 for r in range(470, 640, 30)], 40, 44, 29, WALRUS, normal=Z, taper=lambda t: 1.4 - 0.9 * t)
    for j in range(4):
        r = 260 + 90 * j; n = int(math.tau * r / 84)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r - Y * (690 + 26 * j); w.part = "foot"; w.plate(p, W.unit(Y + o * 0.3), o, (math.tau * r / n * 0.88, 16, 84), W.BLUE if j == 3 else SCALES)


def keeper(w):
    h, s = man_(w, at(-790, -640, 380), 520, W.unit(at(0.55, 0.5, 0.6)), KEEPER, SCALES, "keeper"); b = at(-560, -230, 560)
    for i in range(4):
        for j in range(5):
            w.part = "board"; w.plate(b + X * 40 * (i - 1.5) + Y * 40 * (j - 2), W.unit(at(0.2, 0.3, 1)), Y, (38, 40, 38), W.BLUE if j % 2 else KEEPER)
    c = at(760, -640, 420)                                                 # the whole bucket
    for j in range(5):
        R = 96 + 9 * j
        for i in range(16):
            a = i / 16 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "bucket"; w.plate(c + o * R + Y * 46 * j, o, Y, (math.tau * R / 16 * 0.9, 34, 44), W.BLUE if j in (1, 4) else KEEPER)
    for q in range(6):
        a = q * 1.05; b0 = c + X * 52 * math.cos(a) + Z * 52 * math.sin(a) + Y * 190; v = W.unit(at(0.3 * math.cos(a), 1, 0.3 * math.sin(a))); w.part = "herring"; rd(w, [b0 + v * 30 * k for k in range(5)], 40, 38, 29, lambda k, *_: W.BLUE if k == 3 else KEEPER, taper=lambda t: 0.7 + 0.7 * math.sin(math.pi * t))


def build(w):
    walrus(w)
    scales(w)
    keeper(w)
    B.first(w, "eye", "nose", "tusk", "pad", "whisker", "head", "flipper", "tail", "body", "needle", "mark", "pan", "dial", "herring", "board", "keeperface", "keeper", "bucket", "foot")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 860, 1260).tolist(), "target": at(300, 620, 160).tolist(), "fov": 76},
    "keeper": {"pos": at(-460, -120, 1240).tolist(), "target": at(-320, -220, 240).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Tern", "Time"), ("Gull", "Charge"), ("Crab", "Space"))]
HIVES = []
