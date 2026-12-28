"""A gorilla stood up to her middle in a pool over the core, with a stick in one hand, feeling for the bottom.

She's not going in any further than that.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "gorillastick"
SEED = 1748
NAME = "She Would Rather Know Before Than After"
DESCRIPTION = "There's a pool. It wasn't there last year, it's the elephants, they've dug it. And there's a gorilla and she wants to be over there. And she's gone in, and it's come up to here, and she's stopped. And she's gone back out. And you'd think, that's that, then. And she's had a look round and she's pulled a stick up. It was a little tree. And she's stood up on her back legs, and she's gone in again, and she's put the stick in front of her, and she's leaned on it. And she's gone a bit further and she's put it in again. She's feeling for the bottom. And there's a lady in a hut up on legs, she's been sat there ten years with a pencil, and nobody's ever seen one do that. And it's a baby on the bank crying, it wants her back. So she's gone back. But she knows now."
SUBJECT = "Leah the gorilla using a branch as a walking stick to test the depth of a pool, tool use at Mbeli Bai"
PARTS = {"nucleus": "Shelovesme", "membrane": "Doublewindsor", "cytoplasm": ("Leaf", "even"), "sky": "Ifyouwouldntmind"}
ORIGIN = {
    "maker": "a living gorilla called Leah",
    "today": "a lady in a hut, with a pencil",
    "needs": "a clearing in the Congo, in October 2004",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POOL, STICK, GORILLA = W.TEAMS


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

def gorilla(w):
    c = at(0, 690, 210); f = W.unit(at(0.12, -0.16, 1)); s, u = hd(w, c, f, (170, 186, 150), 300, (33, 26, 33), lambda i, d: GORILLA)
    for i in range(46):                                                    # her face
        a = i * W.GOLDEN; r = 104 * math.sqrt((i + 0.5) / 46); w.part = "face"; p = c + s * r * 1.05 * math.cos(a) + u * (r * 0.95 * math.sin(a) - 22) + f * (156 - 0.0022 * r * r); w.plate(p, f, u, (25, 28, 25), STICK)
    w.part = "brow"; rd(w, [c + s * (k - 4) * 26 + u * (66 - 1.6 * (k - 4) ** 2) + f * 160 for k in range(9)], 40, 44, 25, GORILLA)
    w.part = "mouth"; rd(w, [c + s * (k - 3) * 24 - u * (92 - 1.2 * (k - 3) ** 2) + f * 168 for k in range(7)], 20, 30, 23, W.BLUE)
    for m in (-1, 1):
        eye_(w, c + s * m * 50 + u * 24 + f * 176, f, u, 38, POOL); w.part = "nostril"; w.plate(c + s * m * 24 - u * 36 + f * 184, f, u, (34, 34, 30), W.BLUE); w.part = "ear"; rd(w, [c + s * m * 176 + u * (30 - 24 * k) for k in range(3)], 34, 30, 23, STICK)
    for r, z, n in ((480, 130, 48), (520, 50, 52), (560, -40, 56), (580, -130, 58)):
        for i in range(n):
            a = i / n * math.tau
            if math.sin(a) > -0.80:
                w.part = "chest"; w.plate(ring(a, r, z), W.unit(ring(a, 1) + Z * 0.004 * z), Z, (math.tau * r / n * 0.9, 28, 80), W.BLUE if i % 8 == 0 else GORILLA)
    A = curve([at(230, 560, 60), at(600, 470, 100), at(730, 160, 230), at(660, 20, 420)], 540, 1000, 22); B1 = curve([at(-230, 560, 60), at(-620, 460, 60), at(-760, 120, 90), at(-740, -240, 170)], 540, 1000, 22)
    for K, tag in ((A, "arm"), (B1, "arm")):
        tube_(w, K, [(0, 138), (0.35, 118), (0.7, 100), (1, 74)], tag, 38, 26, lambda t, f1, i, q: W.BLUE if i % 8 == 7 else GORILLA, Z)
    for g in range(4):
        w.part = "finger"; rd(w, [at(690 - 24 * k, 60 - 42 * g, 480 + 8 * k) for k in range(5)], 32, 34, 24, GORILLA)
        rd(w, [at(-790 + 34 * g, -280 - 24 * k, 180) for k in range(4)], 28, 32, 24, GORILLA)


def stick(w):                                                              # it was a little tree
    K = curve([at(560, 620, 420), at(620, 200, 470), at(640, -240, 500), at(690, -700, 460)], 560, 1090, 24); w.part = "stick"; rd(w, list(K), 58, 54, 24, lambda k, *_: W.BLUE if k % 9 == 8 else STICK, taper=lambda t: 0.8 + 0.5 * t)
    for q in range(6):
        d = W.unit(at(-0.5 + 0.3 * q, 0.9 - 0.06 * q * q, 0.15 * (-1) ** q)); o = K[1 + q % 3]; w.part = "twig"; rd(w, [o + d * (30 + 24 * k) for k in range(4 + q % 3)], 22, 22, 24, STICK); w.part = "leaf"
        p = o + d * (30 + 24 * (5 + q % 3)); w.plate(p, Z, d, (52, 16, 66), POOL) if np.linalg.norm(p) < 1090 else None


def pool(w):
    for q in range(15):
        r = 60 + 66 * q; n = max(8, int(math.tau * r / 58))
        for i in range(n):
            a = i / n * math.tau; p = at(r * math.cos(a), -430 - 6 * math.cos(q * 2.1), r * math.sin(a)); w.part = "pool"
            if 520 < np.linalg.norm(p) < 1104:
                w.plate(p, W.unit(Y + W.unit(at(math.cos(a), 0, math.sin(a))) * 0.2 * math.sin(q * 2.1)), W.unit(at(math.cos(a), 0, math.sin(a))), (50, 12, 46), W.BLUE if q % 4 == 1 else POOL)
    for i in range(360):                                                   # feeling for the bottom
        a = i * W.GOLDEN; r = 780 * math.sqrt((i + 0.5) / 360); p = at(r * math.cos(a), -770 + 24 * math.sin(i), r * math.sin(a)); w.part = "mud"; w.plate(p, W.unit(Y + X * 0.2 * math.sin(2 * i)), X, (58, 34, 58), W.BLUE if i % 12 == 0 else STICK) if np.linalg.norm(p) < 1104 else None
    for j in range(5):                                                     # a hut up on legs
        for i in range(-2, 3):
            p = at(-830 + 46 * i, 330 + 42 * j, -330); w.part = "hut"; w.plate(p, Z, X, (42, 34, 37), POOL if j in (2, 3) and abs(i) < 2 else W.BLUE if j == 4 else STICK) if np.linalg.norm(p) < 1104 else None
    for m in (-1, 1):
        w.part = "hut"; rd(w, [at(-830 + 80 * m, 290 - 30 * k, -330) for k in range(23)], 34, 34, 30, STICK)
    h, s = man_(w, at(840, -400, -230), 150, W.unit(at(-0.5, 0, 0.8)), GORILLA, STICK, "baby")


def build(w):
    gorilla(w)
    stick(w)
    pool(w)
    B.first(w, "eye", "nostril", "mouth", "brow", "face", "ear", "head", "finger", "arm", "stick", "twig", "leaf", "chest", "babyface", "baby", "hut", "pool", "mud")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-260, 800, 1180).tolist(), "target": at(0, 680, 200).tolist(), "fov": 78},
    "stick": {"pos": at(680, -60, 1130).tolist(), "target": at(420, -160, 360).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Mass"), ("Butterfly", "Time"), ("Egret", "Charge"), ("Crayfish", "Space"))]
HIVES = []
