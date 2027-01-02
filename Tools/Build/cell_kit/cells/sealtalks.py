"""A seal sat up straight with the core in its middle, telling everybody to get out of it.

It's a very deep voice. You'd think there was a man in there.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sealtalks"
SEED = 1813
NAME = "It Has Got His Exact Voice"
DESCRIPTION = "There was a fisherman in Maine and he'd got a baby seal in the bath. It'd been on its own. And he fed it fish, and it had that much fish they called it Hoover. And it went about in the car with him. And it got too big, so it's gone to the aquarium in Boston. And a few years on, somebody's walking past, and there's a voice says, hey. Hey, you. Get over here. And he's looked round. And there's nobody there. There's a seal. And it's said it again. And it said hello there, and it said how are you, and it'd laugh, it had this great big dirty laugh. And they'd got the professors in. And somebody rang up the fisherman, he was getting on by then, and they've held the phone up to it. And he's gone quiet. He said, that's me. That's what I used to say to him."
SUBJECT = "Hoover, the harbour seal at the Boston aquarium who talked like a man"
PARTS = {"nucleus": "Secondverse", "membrane": "Veins", "cytoplasm": ("Drop", "even"), "sky": "Shallows"}
ORIGIN = {
    "maker": "a living seal who went about in the car",
    "today": "a fisherman with a very deep voice",
    "needs": "a pool in Boston, with people going past it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POOL, VOICE, SEAL = W.TEAMS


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


def seal(w):
    for m in (-1, 1):
        S = curve([at(110 * m, 660, 10), at(430 * m, 560, 20), at(650 * m, 240, 30), at(690 * m, -140, 30), at(520 * m, -520, 30), at(160 * m, -730, 40)], 600, 900, 20); tube_(w, S, [(0, 128), (0.35, 158), (0.7, 170), (1, 110)], "body", 40, 15, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else SEAL, Z)
        F = curve([at(600 * m, 140, 200), at(740 * m, -80, 330), at(890 * m, -250, 340)], 600, 1090, 24); w.part = "flipper"; rd(w, F, 140, 44, 23, lambda k, *_: W.BLUE if k % 6 == 5 else SEAL, taper=lambda t: 1.1 - 0.35 * t, normal=Z)
        for g in range(4):
            d = W.unit(at((0.30 + 0.28 * g) * m, -0.75 + 0.1 * g, 0.35)); w.part = "fluke"; rd(w, [at(60 * m, -760, 110) + d * (20 + 31 * k) for k in range(8)], 44, 38, 30, lambda k, *_: W.BLUE if k > 5 else SEAL, taper=lambda t: 0.8 + 0.4 * t, normal=Z)
    c = at(0, 760, 310); f = W.unit(at(0.10, -0.50, 0.86)); s, u = hd(w, c, f, (176, 166, 160), 300, (34, 26, 34), lambda i, d: W.BLUE if i % 23 == 0 else SEAL)
    for m in (-1, 1):
        for r, n, k, C in ((50, 11, 42, W.BLUE), (16, 4, 44, POOL)):
            for i in range(n):
                a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "eye"; w.plate(c + s * m * 86 + u * 66 + f * 122 + o * r, W.unit(f + s * m * 0.5 + u * 0.3), W.unit(o), (math.tau * r / n * 0.88, 38, k), C)
        lump(w, c + s * m * 44 + u * 0 + f * 166, s, u, f, (52, 34, 40), 20, 28, lambda i, d: W.BLUE, "cheek")
        for g in range(3):
            d = W.unit(s * m + u * (0.16 - 0.2 * g)); w.part = "whisker"; rd(w, [c + s * m * 88 + u * (22 - 12 * g) + f * 184 + d * (12 + 25 * k) for k in range(6)], 13, 13, 25, W.BLUE)
    lump(w, c + u * 34 + f * 196, s, u, f, (34, 26, 24), 12, 24, lambda i, d: POOL, "nose")
    for j in range(3):                                                     # you'd think there was a man in there
        R = (94, 82, 62)[j]
        for i in range(15):
            a = i / 15 * math.tau; o = s * math.cos(a) * 0.95 + u * math.sin(a) * 1.0; w.part = "mouth"; w.plate(c - u * 100 + f * (170 - 30 * j) + o * R, W.unit(f * 0.7 - o * 0.5 * j + o * (j == 0)), W.unit(o), (math.tau * R / 15 * 0.88, 30, 30), SEAL if j == 0 else POOL)


def voice(w):                                                              # hey, you, get over here
    for g in range(5):
        r = 330 + 96 * g; n = int(math.radians(150) * r / 58)
        for m in (-1, 1):
            Q = [at(m * (r * math.cos(a) + 40), 640 + r * math.sin(a) * 0.92, 420 - 34 * g) for a in np.linspace(math.radians(-38), math.radians(28 - 3 * g), max(5, int(1.15 * r / 50)))]; w.part = "voice"; rd(w, Q, 54, 60, 47, lambda k, *_, g=g: W.BLUE if (k + g) % 4 == 0 else VOICE, normal=Z)


def pool(w):
    for j in range(6):
        r = 560 + 82 * j; y = -800 + (0 if j < 4 else 62 * (j - 3)); n = int(math.tau * r / 82)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r + Y * (y + (10 * math.sin(5 * a + j) if j < 4 else 0))
            if np.linalg.norm(p) < 1120:
                w.part = "pool"; w.plate(p, W.unit(Y - o * (0.8 if j > 3 else 0)), o, (math.tau * r / n * 0.88, 28, 74), W.BLUE if (i + 2 * j) % 7 == 0 else POOL)
    for q, a in enumerate((205, 232, 259, 286, 313, 340)):                 # and he's looked round
        t = math.radians(a); p = at(940 * math.cos(t), -500, 900 * math.sin(t) * 0.62); h, s = man_(w, p, 230, W.unit(at(-math.cos(t), 0.3, -math.sin(t) * 0.6 + 0.5)), VOICE if q % 2 else POOL, POOL, "folk")


def build(w):
    seal(w)
    voice(w)
    pool(w)
    B.first(w, "eye", "nose", "mouth", "cheek", "whisker", "head", "voice", "fluke", "flipper", "body", "folkface", "folk", "pool")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(140, 760, 1260).tolist(), "target": at(20, 620, 200).tolist(), "fov": 78},
    "pool": {"pos": at(-560, -240, 1080).tolist(), "target": at(-120, -420, 120).tolist(), "fov": 90},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Crab", "Time"), ("Tern", "Charge"), ("Squid", "Space"))]
HIVES = []
