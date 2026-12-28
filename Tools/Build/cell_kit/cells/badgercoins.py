"""A badger dug right in behind the core with both arms round it, and a heap of Roman money coming out.

It was looking for a worm.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "badgercoins"
SEED = 1861
NAME = "It Was Only After a Worm"
DESCRIPTION = "There'd been a lot of snow in Spain and there was nothing to eat. And there's a badger, and it's gone in a crack in a rock, looking for a worm or a berry or anything. And it's dug. And it's come up with a coin. Well you can't eat that. So it's put that behind it. And it's dug a bit more and there's another one. And there's another. It's getting right fed up. It's got ninety of them. And it's left them in a heap outside its door, and it's gone to bed hungry. And there's a feller come past in the morning. And they were from London, some of them. Two thousand year old, and there's an emperor on them. And they've all come, they've come from the university with little brushes. And they've dug it all out proper and there's two hundred and nine. And there's a museum had them in a case with a light on. And it doesn't say on the card about the badger. They never got it a worm."
SUBJECT = "badger that dug up a hoard of Roman coins in a cave in Spain while looking for food in the snow"
PARTS = {"nucleus": "Thatsafoul", "membrane": "Itgoesonlikethat", "cytoplasm": ("Spark", "even"), "sky": "Nearlygotone"}
ORIGIN = {
    "maker": "a living badger who was looking for a worm",
    "today": "a Roman who meant to come back for it",
    "needs": "a crack in a rock in Spain, after a lot of snow",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
EARTH, MONEY, BADGER = W.TEAMS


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
    lump(w, at(0, 300, -420), X, Y, Z, (460, 330, 250), 420, 50, lambda i, d: W.BLUE if i % 9 == 0 else BADGER, "body", 26)
    c = at(0, 660, 60); f = W.unit(at(0.10, -0.40, 0.91)); s, u = hd(w, c, f, (216, 194, 192), 400, (34, 26, 34), lambda i, d: BADGER)
    for g in range(6):                                                     # a face like a road
        R = 104 - 11 * g
        for i in range(12):
            a = i / 12 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "snout"; w.plate(c + f * (176 + 30 * g) - u * (30 + 5 * g) + o * R, o, f, (math.tau * R / 12 * 0.88, 26, 28), W.BLUE if 1 < i < 5 else BADGER)
    lump(w, c + f * 362 - u * 62, s, u, f, (52, 40, 34), 16, 28, lambda i, d: EARTH, "nose", 30)
    for m in (-1, 1):
        for k in range(7):                                                 # a stripe each side and one down the middle
            q = k / 6; w.part = "stripe"; w.plate(c + s * m * (84 + 40 * math.sin(math.pi * q)) + u * (196 - 170 * q) + f * (70 + 146 * q), W.unit(f * (0.3 + q) + u * (1.1 - q) + s * m * 0.4), W.unit(f - u * 0.9), (56, 44, 40), W.BLUE)
        eye_(w, c + s * m * 118 + u * 14 + f * 184, W.unit(f + s * m * 0.5), u, 46, EARTH)
        lump(w, c + s * m * 190 + u * 146 - f * 10, s, u, f, (54, 56, 34), 20, 28, lambda i, d: W.BLUE if d[1] > 0.3 else BADGER, "ear", 28)
        A = curve([at(420 * m, 430, -240), at(600 * m, 250, 20), at(590 * m, -60, 250), at(440 * m, -330, 380)], 520, 1000, 19); tube_(w, A, [(0, 150), (0.5, 112), (1, 84)], "arm", 36, 8, lambda t, a, i, q: W.BLUE if i % 7 == 6 else BADGER, Z)
        for g in range(5):
            v = W.unit(at(-0.30 * m + 0.16 * (g - 2), -0.75, 0.55)); w.part = "claw"; rd(w, [A[-1] + X * 34 * (g - 2) + v * (70 + 30 * k) for k in range(5)], 26, 44, 29, W.BLUE, taper=lambda t: 1.2 - 0.7 * t)


def coin(w, p, n, R, tag="coin"):
    n = W.unit(n); u = W.unit(Y - n * (Y @ n) + X * 0.01); s = W.unit(np.cross(u, n)); k = max(8, int(math.tau * R / 40))
    for i in range(k):
        a = i / k * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = tag; w.plate(p + o * R, n, o, (math.tau * R / k * 0.88, 40, 24), W.BLUE if i % 5 == 0 else MONEY)
    w.part = tag; w.plate(p + n * 8, n, u, (R * 0.9, 34, R * 0.9), MONEY)
    w.part = "emperor"; w.plate(p + n * 46 + u * 6, n, u, (R * 0.42, 26, R * 0.6), W.BLUE)


def money(w):
    for q in range(30):                                                    # it's left them in a heap outside its door
        a = q * W.GOLDEN; r = 470 + 420 * ((q * 0.7549) % 1); x = r * math.cos(a); z = 180 + abs(r * math.sin(a)) * 0.9; y = -470 - 0.28 * math.hypot(x, z) + 90 * ((q * 0.5698) % 1); p = at(x, y, z)
        if 560 < np.linalg.norm(p) < 1030:
            coin(w, p, at(0.6 * math.cos(q), 0.9, 0.6 + 0.4 * math.sin(q * 2)), 88 + 14 * (q % 3))
    for q, (x, y, z) in enumerate(((-780, 60, 420), (-880, -160, 300), (800, 130, 400), (890, -110, 300), (-250, -560, 640), (300, -520, 660))):
        coin(w, at(x, y, z), at(-0.3 * np.sign(x), 0.1, 1), 88)


def earth(w):
    for g in range(3):                                                     # it's gone in a crack in a rock
        R = 1020 - 30 * g; z = -330 - 150 * g
        for i in range(44):
            a = i / 44 * math.tau; o = X * math.cos(a) * 1.0 + Y * math.sin(a); j = 40 * math.sin(i * 2.3 + g); p = o * (math.sqrt(R * R - z * z) - 60 + j) + Z * z; w.part = "rock"
            if np.linalg.norm(p) < 1080:
                w.plate(p, W.unit(o - Z * 0.4), Z, (118, 17, 140), W.BLUE if (i * 5 + g) % 11 == 0 else EARTH)
    for q in range(110):
        a = q * W.GOLDEN; r = 520 + 460 * ((q * 0.7549) % 1); p = at(r * math.cos(a), -700 + 70 * ((q * 0.5698) % 1), r * math.sin(a)); w.part = "soil"
        if np.linalg.norm(p) < 1080:
            w.plate(p, W.unit(at(0.4 * math.sin(q), 1, 0.4 * math.cos(q))), W.unit(at(math.cos(q * 2), 0, math.sin(q * 2))), (92, 15, 84), W.BLUE if q % 9 == 0 else EARTH)


def build(w):
    badger(w)
    money(w)
    earth(w)
    B.first(w, "nose", "eye", "stripe", "snout", "ear", "head", "claw", "arm", "body", "emperor", "coin", "soil", "rock")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(240, 640, 1360).tolist(), "target": at(60, 480, 160).tolist(), "fov": 74},
    "coins": {"pos": at(-420, -100, 1300).tolist(), "target": at(-200, -420, 420).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Thistle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hedgehog", "Mass"), ("Beetle", "Time"), ("Mouse", "Charge"), ("Moth", "Space"))]
HIVES = []
