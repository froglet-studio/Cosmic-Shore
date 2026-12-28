"""Looking down on a cat's bed with a badger asleep in it, round the core, and the cat looking over the side.

It's still got the cat's name on.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "badgerbed"
SEED = 1779
NAME = "The Cat Has Come to Fetch Somebody"
DESCRIPTION = "There's a lady in Scotland come down in the morning to put the kettle on and there's something in the cat's bed. And she's thought, he's put some weight on. And it's rolled over, and it's got a stripe. It's a badger. It's come in through the cat flap, in the night, and it's had all of the cat's dinner, and it's had a drink of water, and it's got in, and it's pulled the blanket up. And the cat's sat on the stairs. The cat's not said anything. He's just looking at her. She's rung a man, and he's come, and he's never seen it before, and he's moved the back door a bit so there's a draught. It's opened one eye. It's looked at him, it's gone back under. It was another half an hour. The cat's got a lock on it now that knows who he is."
SUBJECT = "a badger asleep in a cat's bed after coming in through the cat flap"
PARTS = {"nucleus": "Itcanwait", "membrane": "Heneedstogo", "cytoplasm": ("Paw", "even"), "sky": "Hehashadthecake"}
ORIGIN = {
    "maker": "a living badger that had pulled the blanket up",
    "today": "a cat who'd been sat on the stairs",
    "needs": "a kitchen in Scotland, first thing",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BASKET, CAT, BADGER = W.TEAMS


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


def badger(w):
    P = curve([at(660 * math.cos(a), 660 * math.sin(a), 60 + 30 * math.sin(a)) for a in np.linspace(math.radians(-62), math.radians(196), 9)][::-1], 640, 760, 20); tube_(w, P, [(0, 108), (0.25, 142), (0.7, 158), (1, 100)], "body", 40, 15, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 9 == 0 else BADGER, Z)
    c = at(-560, -400, 270); f = W.unit(at(0.50, -0.30, 0.81)); s, u = hd(w, c, f, (172, 158, 176), 420, (28, 26, 28), lambda i, d: BADGER if 0.22 < abs(d[0]) < 0.62 and d[1] > -0.35 else W.BLUE)
    w.part = "snout"
    for g in range(6):
        R = 92 - 10 * g
        for i in range(10):
            a = i / 10 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "snout"; w.plate(c + f * (164 + 28 * g) - u * 18 + o * R, o, f, (math.tau * R / 10 * 0.88, 25, 27), BADGER if 0.35 < abs(math.cos(a)) < 0.95 and math.sin(a) > 0 and g < 3 else W.BLUE)
    lump(w, c + f * 336 - u * 18, s, u, f, (42, 34, 26), 20, 24, lambda i, d: BASKET, "nose")
    for m in (-1, 1):
        w.part = "eye"; rd(w, [c + s * m * (60 + 19 * k) + u * (74 - 12 * math.sin(k / 3 * math.pi)) + f * (166 - 9 * k) for k in range(4)], 28, 40, 20, BASKET)
        lump(w, c + s * m * 146 + u * 112 - f * 40, s, u, f, (54, 52, 28), 20, 26, lambda i, d: W.BLUE if d[1] > 0.4 else BADGER, "ear")
    for K in ((at(430, -500, 200), at(260, -570, 260), at(110, -600, 270)),):
        A = curve(list(K), 590, 900, 20); tube_(w, A, [(0, 74), (1, 52)], "leg", 32, 20, lambda t, f1, i, q: BADGER, Z)
        e = K[-1]; d = W.unit(K[-1] - K[-2])
        for g in range(4):
            w.part = "claw"; rd(w, [e + d * (34 + 24 * k) + W.unit(np.cross(d, Z)) * 28 * (g - 1.5) for k in range(3)], 18, 26, 22, W.BLUE)
    w.part = "tail"; rd(w, [at(410 - 30 * k, -640 - 14 * k + 3 * k * k, 170 + 10 * k) for k in range(6)], 76, 50, 31, W.BLUE, taper=lambda t: 1.1 - 0.6 * t)


def basket(w):                                                             # wicker, with a cushion
    n = 72
    for j in range(5):
        r = 860 + 26 * j; z = -120 + 62 * j
        for i in range(n):
            a = (i + 0.5 * (j % 2)) / n * math.tau
            if j > 1 and math.cos(a - math.radians(270)) > 0.93:           # there's a low bit, to get in
                continue
            o = X * math.cos(a) + Y * math.sin(a); w.part = "rim" if j == 4 else "wicker"; w.plate(o * r + Z * z, o if j < 4 else Z, o if j == 4 else Z, (math.tau * r / n * 0.90, 18, 54), W.BLUE if (i // 2 + j) % 9 == 0 else BASKET)
    for j in range(6):
        r = 500 + 66 * j; m = int(math.tau * r / 66)
        for i in range(m):
            a = i / m * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "cushion"; w.plate(o * r - Z * 190, Z, o, (math.tau * r / m * 0.88, 20, 58), W.BLUE)


def cat(w):                                                                # he's not said anything
    c = at(620, 640, 370); f = W.unit(at(-0.32, -0.44, 0.84)); s, u = hd(w, c, f, (168, 154, 142), 260, (31, 26, 31), lambda i, d: W.BLUE if d[1] > 0.4 and int((d[0] + 1) * 9) % 3 == 0 else CAT)
    for m in (-1, 1):
        eye_(w, c + s * m * 56 + u * 26 + f * 138, W.unit(f + s * m * 0.3), u, 66, BASKET)
        for g in range(4):
            w.part = "catear"; rd(w, [c + s * m * (84 + 26 * i) + u * (140 + 25 * g) for i in range(3) if g + abs(i - 1) < 4], 25, 44, 25, CAT, normal=f)
        for g in range(3):
            d = W.unit(s * m + u * (0.15 - 0.2 * g)); w.part = "whisker"; rd(w, [c + s * m * 60 - u * 40 + f * 158 + d * (12 + 24 * k) for k in range(6)], 13, 13, 24, W.BLUE)
        w.part = "paw"; lump(w, at(560 + 110 * m, 560 - 110 * m, 260), X, Y, Z, (54, 54, 40), 26, 30, lambda i, d: W.BLUE if d[1] < -0.6 else CAT, "paw")
    lump(w, c - u * 48 + f * 140, s, u, f, (62, 42, 36), 24, 25, lambda i, d: W.BLUE, "muzzle"); w.part = "nose"; w.plate(c - u * 22 + f * 186, f, u, (26, 24, 20), BASKET)
    N = curve([at(700, 700, 230), at(760, 760, 60), at(740, 740, -140), at(640, 760, -330)], 800, 1090, 20); tube_(w, N, [(0, 100), (0.5, 128), (1, 100)], "catbody", 36, 40, lambda t, f1, i, q: W.BLUE if i % 4 == 3 else CAT, X - Y)
    T = curve([at(560, 800, -330), at(300, 960, -300), at(60, 1010, -240), at(-120, 960, -200)], 800, 1090, 22); tube_(w, T, [(0, 42), (1, 30)], "cattail", 26, 34, lambda t, f1, i, q: W.BLUE if i % 4 > 1 else CAT, Z)


def build(w):
    badger(w)
    cat(w)
    basket(w)
    B.first(w, "eye", "nose", "whisker", "snout", "muzzle", "ear", "catear", "claw", "head", "paw", "tail", "leg", "body", "catbody", "cattail", "rim", "cushion", "wicker")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-215, -610, 1000).tolist(), "target": at(-540, -420, 270).tolist(), "fov": 78},
    "cat": {"pos": at(560, 420, 1180).tolist(), "target": at(460, 440, 240).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Hedgehog", "Time"), ("Moth", "Charge"), ("Beetle", "Space"))]
HIVES = []
