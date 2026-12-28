"""A dog going right over the core with its front end down a hole and the soil coming out the back.

There's tulips in it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dogtulips"
SEED = 1821
NAME = "She Had Watched Him Bury Every One"
DESCRIPTION = "He'd put sixty tulips in. He was out there all of a Saturday on his knees, and the dog's sat on the path and she's watched him. She's watched him dig every hole and she's watched him put something in it and cover it up. And she's seen where. And he's gone in for his tea and he's said, that's them done till April. And in the morning he's come down and there's a tulip on the mat. And there's one on the stairs. And there's fifty-eight of them on the kitchen floor in a row and she's sat behind them. She's got a face like a coal man. And she's that pleased. Because she thought he'd forgot where they were. And his wife said, well you can't be cross with her. And he wasn't. He went and put them all in again. And she's gone and sat on the path."
SUBJECT = "a dog digging tulip bulbs up out of a flower bed"
PARTS = {"nucleus": "Itsabottletop", "membrane": "Itwasbyatree", "cytoplasm": ("Petal", "even"), "sky": "Nothingbutcoppers"}
ORIGIN = {
    "maker": "a living dog who thought he'd forgot",
    "today": "a man who did it all on his knees",
    "needs": "a flower bed, on a Sunday morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SOIL, TULIPS, DOG = W.TEAMS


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


def dog_(w, c, f, k, DOG, DARK, long=5, ear=1):
    """a dog's head: c its middle, f where it looks, k how big, ear 1 hangs down and -1 stands up"""
    s, u = hd(w, c, f, (140 * k, 134 * k, 134 * k), int(230 * k), (31 * max(k, 0.8), 26, 31 * max(k, 0.8)), lambda i, d: W.BLUE if abs(d[0]) < 0.2 and d[1] > 0 else DOG)
    for m in (-1, 1):
        eye_(w, c + s * m * 66 * k + u * 32 * k + f * 114 * k, W.unit(f + s * m * 0.4), u, 52 * k, DARK); w.part = "ear"
        rd(w, [c + s * m * (128 + 14 * j) * k + u * (70 - 30 * j) * k for j in range(7)] if ear > 0 else [c + s * m * (76 + 5 * j) * k + u * (138 + 27 * j) * k for j in range(5)], 72 * k, 32, 29 * k, lambda j, *_: W.BLUE if j % 3 == 2 else DOG, taper=(lambda t: 0.8 + 0.4 * t) if ear > 0 else (lambda t: 1.2 - 0.9 * t), normal=f)
    for g in range(long):
        R = (68 - 4 * g) * k
        for i in range(10):
            a = i / 10 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "muzzle"; w.plate(c + f * (122 + 27 * g) * k - u * 34 * k + o * R, o, f, (math.tau * R / 10 * 0.88, 26, 26 * k), W.BLUE)
    lump(w, c + f * (112 + 27 * long) * k - u * 14 * k, s, u, f, (40 * k, 30 * k, 26 * k), 13, 25, lambda i, d: DARK, "nose"); return s, u

def dog(w):
    P = curve([at(-560, 440, 0), at(-430, 640, 0), at(-110, 650, 0), at(240, 590, 0), at(520, 380, 20), at(640, 180, 40)], 560, 900, 18); tube_(w, P, [(0, 150), (0.25, 186), (0.6, 150), (0.85, 178), (1, 130)], "body", 38, 15, lambda t, a, i, q: W.BLUE if (5 * i + 3 * q) % 21 == 0 else DOG, Z)
    dog_(w, at(700, -10, 190), W.unit(at(0.10, -0.80, 0.58)), 1.45, DOG, SOIL, long=4, ear=1)
    for x, z in ((-560, 150), (-480, -130)):                               # the back end's staying up here
        L = curve([at(x, 480, z), at(x - 130, 160, z), at(x - 30, -160, z), at(x - 80, -520, z)], 520, 1000, 20); tube_(w, L, [(0, 146), (0.4, 72), (1, 46)], "leg", 33, 20, lambda t, a, i, q: DOG, Z)
        lump(w, at(x - 40, -560, z), X, Y, Z, (92, 38, 58), 30, 30, lambda i, d: W.BLUE if d[0] > 0.7 else DOG, "paw", 26)
    for z, V in ((260, [at(600, 180, 170), at(500, -110, 300), at(380, -380, 330)]), (-60, [at(620, 160, -80), at(590, -180, -110), at(460, -430, -110)])):
        L = curve(V, 500, 1000, 20); tube_(w, L, [(0, 84), (1, 50)], "leg", 30, 22, lambda t, a, i, q: DOG, Z); lump(w, L[-1] - Y * 40, X, Y, Z, (62, 46, 58), 24, 28, lambda i, d: W.BLUE if d[1] < -0.4 else DOG, "paw", 26)
    T = curve([at(-600, 560, 0), at(-740, 700, 0), at(-720, 860, 0), at(-590, 900, 0)], 700, 1080, 25); w.part = "tail"; rd(w, T, 58, 48, 24, lambda k, *_: W.BLUE if k > 16 else DOG, taper=lambda t: 1.15 - 0.5 * t)


def tulip(w, p, d, k):
    s = W.unit(np.cross(d, Z)); w.part = "stem"; rd(w, [p - d * 27 * k * j for j in range(1, 6)], 17 * k, 24, 26 * k, SOIL)
    for i in range(3):
        for j in range(3):
            w.part = "tulip"; w.plate(p + d * (16 + 30 * j) * k + s * (i - 1) * (36 + 5 * j) * k * (1 if j < 2 else 1.1), Z, d, ((33 if j < 2 or i != 1 else 26) * k, 74, 29 * k), W.BLUE if j == 0 else TULIPS)
    lump(w, p - d * 170 * k, s, d, Z, (42 * k, 46 * k, 36 * k), 16, 30, lambda i, e: TULIPS, "bulb", 44)


def flying(w):                                                             # and there's fifty-eight of them on the floor
    for q, (x, y, z, t, k) in enumerate(((-330, 910, 130, 112, 1.5), (30, 960, 120, 88, 1.5), (400, 880, 120, 55, 1.5), (-860, 420, 200, 160, 1.5), (-930, 60, 200, 190, 1.5), (900, 480, 40, 25, 1.3), (-660, -560, 480, 110, 1.3), (-330, -520, 640, 95, 1.3), (20, -500, 680, 88, 1.3), (-860, -260, 330, 150, 1.3))):
        a = math.radians(t); tulip(w, at(x, y, z), at(math.cos(a), math.sin(a), 0), k)
    for q in range(170):                                                    # the soil coming out the back
        t = (q * 0.7549) % 1; u = (q * 0.5698) % 1; p = at(360 - 1240 * t, -470 + 900 * t * (1 - 0.35 * t) * (0.55 + 0.5 * u), -300 + 160 * u); w.part = "clod"
        if 560 < np.linalg.norm(p) < 1090:
            w.plate(p, W.unit(at(math.sin(q), math.cos(q * 1.7), 0.8)), W.unit(at(math.cos(q), math.sin(q), 0)), (50, 48, 46), W.BLUE if q % 7 == 0 else SOIL)


def bed(w):
    for j in range(7):
        r = 330 + 112 * j; n = int(math.tau * r / 92)
        for i in range(n):
            a = i / n * math.tau; p = at(r * math.cos(a), -640 - 40 * math.cos(2 * a) + 24 * math.sin(a * 5 + j), r * math.sin(a)); w.part = "bed"
            if 500 < np.linalg.norm(p) < 1110 and np.linalg.norm(p - at(460, -640, 160)) > 210:
                w.plate(p, W.unit(Y + X * 0.2 * math.sin(3 * a)), X, (90, 12, 90), W.BLUE if (i + 2 * j) % 9 == 0 else SOIL)
    for i in range(18):
        a = i / 18 * math.tau; w.part = "rim"; w.plate(at(460 + 230 * math.cos(a), -610, 160 + 230 * math.sin(a)), Y, X * math.cos(a) + Z * math.sin(a), (76, 70, 56), SOIL)


def build(w):
    dog(w)
    flying(w)
    bed(w)
    B.first(w, "eye", "nose", "muzzle", "ear", "head", "paw", "leg", "tail", "body", "tulip", "bulb", "stem", "rim", "clod", "bed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "hole": {"pos": at(700, 60, 1220).tolist(), "target": at(420, -180, 80).tolist(), "fov": 82},
    "tulips": {"pos": at(-240, 820, 1200).tolist(), "target": at(-60, 520, 60).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hedgehog", "Mass"), ("Bee", "Time"), ("Mouse", "Charge"), ("Beetle", "Space"))]
HIVES = []
