"""A goat stood on a railway bank over the core with a mouthful, and three more doing the steep bit.

They said it'd be a week. It was the first bit they did that went on time.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goatsmowing"
SEED = 1845
NAME = "They Do Not Stop for Leaves on the Line"
DESCRIPTION = "The railway had a bank and nobody could cut it. It was too steep, and a lad had gone down it with his mower. So they've got some goats. You can hire them. There's a man comes with a trailer and you have thirty for a week. And they've let them out. And they've gone straight up it like it was a carpet, they've ate the brambles, they've ate the nettles, they've had a sign. And there's people on the seven fifteen all looking out of the window. And there's one of them looking back. And it's got a bit of something hung out of its mouth, and it's a glove. And they'd done it in four days. And the man's come back with the trailer, and there was thirty when he left them, and there's thirty one. And they've put in for overtime. And there's a new sign up, it says keep off the bank, and it's got a corner gone."
SUBJECT = "goats hired to graze a steep railway embankment beside a passing train"
PARTS = {"nucleus": "Ithadoneowner", "membrane": "Heiscomingdown", "cytoplasm": ("Leaf", "even"), "sky": "Betteruphere"}
ORIGIN = {
    "maker": "four living goats who have had a sign",
    "today": "a man with a trailer, and the seven fifteen",
    "needs": "a railway bank, that a lad went down with his mower",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BANK, TRAIN, GOATS = W.TEAMS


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



TILT = 0.42


def bank_y(x):
    return -610 + TILT * x * 0.62


def goat(w, c, k, m, f):
    """one of them: c the middle of its back, k how big, m which way it's facing, f where it's looking"""
    P = curve([c + at(-300 * m, -40, 0) * k, c + at(-180 * m, 30, 0) * k, c + at(60 * m, 30, 0) * k, c + at(260 * m, 50, 10) * k], 430, 1090, 17); tube_(w, P, [(0, 92 * k), (0.4, 130 * k), (1, 100 * k)], "body", 34 if k > 0.7 else 28, 12, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % 13 == 0 else GOATS, Z)
    h = c + at(390 * m, 170, 90) * k; s, u = hd(w, h, f, (84 * k, 88 * k, 96 * k), int(150 * k * k), (28, 22, 28), lambda i, d: GOATS)
    tube_(w, curve([c + at(250 * m, 60, 10) * k, c + at(330 * m, 120, 50) * k, h - f * 30 * k], 430, 1095, 18), [(0, 88 * k), (1, 66 * k)], "neck", 28, 16, lambda t, a, i, q: GOATS, Z)
    for g in range(4):
        R = (54 - 5 * g) * k
        for i in range(8):
            a = i / 8 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "muzzle"; w.plate(h + f * (88 * k + 24 * g) - u * 22 * k + o * R, o, f, (math.tau * R / 8 * 0.9, 24, 23), W.BLUE if g == 3 else GOATS)
    for e in (-1, 1):
        eye_(w, h + s * e * 66 * k + u * 22 * k + f * 44 * k, W.unit(s * e + f * 0.8), u, 42 * max(k, 0.7), BANK)
        H = [h + s * e * (40 + 17 * j) * k + u * (86 + 33 * j - 1.2 * j * j) * k - f * (4 * j + 1.4 * j * j) * k for j in range(8)]; w.part = "horn"; rd(w, [p for p in H if np.linalg.norm(p) < 1110], 48 * k, 38, 32 * k, lambda j, *_: W.BLUE if j % 2 else BANK, taper=lambda t: 1.15 - 0.6 * t)
        w.part = "ear"; rd(w, [h + s * e * (84 + 24 * j) * k + u * (24 - 8 * j) * k for j in range(3)], 34 * k, 32, 24 * k, GOATS, normal=f)
    w.part = "beard"; rd(w, [h + f * (110 - 8 * j) * k - u * (84 + 27 * j) * k for j in range(4)], 40 * k, 38, 26 * k, W.BLUE, taper=lambda t: 1.1 - 0.7 * t, normal=f)
    w.part = "tail"; rd(w, [c + at(-330 * m - 16 * j * m, 40 + 28 * j, 0) * k for j in range(3)], 44 * k, 36, 28 * k, GOATS)
    return h, s, u


def goats(w):
    f = W.unit(at(0.62, -0.18, 0.76)); c = at(60, 600, 0); h, s, u = goat(w, c, 1.02, 1, f)
    for x, z in ((330, 120), (270, -120), (-270, 120), (-330, -120)):
        fx = x * 1.42; L = curve([at(x + 40, 600, z), at(fx, 300, z * 1.1), at(fx, -100, z * 1.2), at(fx, max(-560, bank_y(fx) + 60), z * 1.2)], 480, 960, 19); tube_(w, L, [(0, 90), (0.3, 54), (1, 36)], "leg", 30, 14, lambda t, a, i, q: TRAIN if t > 0.95 else GOATS, Z)
    b = h + f * 200 - u * 40                                               # it's a glove
    for i in range(3):
        for j in range(3):
            w.part = "glove"; w.plate(b + s * 28 * (i - 1) - u * (30 * j), f, u, (26, 40, 28), TRAIN)
    for i in range(4):
        w.part = "glove"; w.plate(b + s * 21 * (i - 1.5) - u * 112, f, u, (17, 38, 56), W.BLUE)
    for x, y, z, k, m in ((-700, -330, 430, 0.62, 1), (640, -140, 480, 0.62, -1), (-40, -420, 690, 0.56, 1)):
        goat(w, at(x, y, z), k, m, W.unit(at(0.5 * m, 0.1, 0.8)))
        for q in (-0.75, 0.75):
            for e in (-1, 1):
                w.part = "leg"; rd(w, [at(x + 300 * k * q, y - 100 * k - 30 * j, z + 60 * k * e) for j in range(6)], 42 * k + 6, 36, 28, GOATS)


def bank(w):
    for j in range(9):
        z = -720 + 180 * j
        for i in range(18):
            x = -1000 + 118 * i; p = at(x, bank_y(x), z); w.part = "bank"
            if 500 < np.linalg.norm(p) < 1108:
                w.plate(p, W.unit(at(-TILT * 0.62, 1, 0)), Z, (172, 12, 118), W.BLUE if (2 * i + 3 * j) % 9 == 0 else BANK)
    for q in range(46):
        x = -900 + 1800 * ((q * 0.7549) % 1); z = -200 + 900 * ((q * 0.5698) % 1); p = at(x, bank_y(x) + 44, z); w.part = "grass"
        if 560 < np.linalg.norm(p) < 1060:
            w.plate(p, Z, W.unit(at(0.3 * math.sin(q), 1, 0)), (24, 34, 74), W.BLUE if q % 4 == 0 else BANK)


def train(w):                                                              # there's people on the seven fifteen
    for i in range(15):
        for j in range(4):
            x = -840 + 114 * i; p = at(x, 120 + 86 * j, -690); w.part = "train"
            if 540 < np.linalg.norm(p) < 1105:
                win = j == 2 and i % 2; w.plate(p, Z, Y, (109, 50, 82), W.BLUE if win else TRAIN)
    w.part = "train"; rd(w, [at(-880 + 96 * i, 470, -640) for i in range(19) if np.linalg.norm(at(-880 + 96 * i, 470, -640)) < 1100], 60, 40, 90, W.BLUE, normal=Y)


def build(w):
    goats(w)
    bank(w)
    train(w)
    B.first(w, "eye", "glove", "beard", "muzzle", "horn", "ear", "head", "neck", "tail", "leg", "body", "train", "grass", "bank")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(660, 860, 1160).tolist(), "target": at(480, 620, 140).tolist(), "fov": 78},
    "bank": {"pos": at(-480, -160, 1220).tolist(), "target": at(-300, -260, 240).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Thistle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Bee", "Time"), ("Swallow", "Charge"), ("Mouse", "Space"))]
HIVES = []
