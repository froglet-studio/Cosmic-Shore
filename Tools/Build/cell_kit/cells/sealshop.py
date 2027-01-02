"""A grey seal at the door of the fish shop, going up round the core, and a man with a mackerel.

It's five to eleven. It's early.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sealshop"
SEED = 1647
NAME = "It Is the Usual for Him"
DESCRIPTION = "There's a road, and it's got a bit of traffic, and there's a harbour one side and there's the fish shop on the other. And at five to eleven everything stops. There's a lorry, there's a bus. And he comes up the slip, and he looks right, and he goes across, on his front, whump, whump, whump, he's twenty-five stone. Nobody sounds their horn. There was a man did once and he was spoken to. And he's at the door. He leans on it. He's got the biggest eyes you ever saw and he's never been fed in his life. So the man comes out in his apron. He says, morning, Sammy. It's a mackerel, and it's another mackerel, and there's the head of a cod. There's a queue. There's a lady with a basket and she's before him, and she says, no, no, you see to him. And he has them, and he has a look round behind the man, to see. And then he goes home across the road, and he stops in the middle, and he has a scratch."
SUBJECT = "A living grey seal calling at a fishmonger's shop every day for a mackerel in Wicklow."
PARTS = {"nucleus": "Hecandoverbs", "membrane": "Fishingvillage", "cytoplasm": ("Hauledout", "even"), "sky": "Anglers"}
ORIGIN = {
    "maker": "a living grey seal, and a fishmonger",
    "today": "a man in an apron",
    "needs": "the quay at Wicklow, at five to eleven",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHOP, FISH, SEAL = W.TEAMS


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


def seal(w):
    P = curve([at(-560, -700, 60), at(-200, -790, 140), at(260, -760, 170), at(640, -520, 190), at(790, -130, 210), at(700, 260, 230), at(500, 520, 250)], 600, 960, 23); tube_(w, P, [(0, 60), (0.2, 130), (0.5, 205), (0.8, 165), (1, 112)], "seal", 44, 14, lambda t, f, i, q: W.BLUE if math.sin(13 * t + 2.2 * f) + math.cos(4 * f - 9 * t) > 1.05 else SEAL, Z)
    c = at(390, 660, 300); f = W.unit(at(-0.72, 0.16, 0.66)); s, u = hd(w, c, f, (142, 134, 146), 270, (36, 16, 36), lambda i, d: W.BLUE if i % 13 == 0 else SEAL); w.part = "muzzle"
    for m in (-1, 1):
        ball(w, c + f * 138 + s * m * 44 - u * 34, (s, u, f), (58, 48, 58), 60, (28, 14, 28), lambda i, d: W.BLUE if i % 4 == 0 else SEAL); eye_(w, c + s * m * 82 + u * 34 + f * 108, W.unit(f + s * m * 0.7 + u * 0.2), u, 74, FISH); w.part = "whisker"
        for q in range(4):
            rd(w, [hold(c + f * (150 - 10 * i) + s * m * (92 + 25 * i) + u * (-14 - 18 * q + 5 * i * (1.5 - q)), 500, 1130) for i in range(6)], 9, 9, 25, W.BLUE)
        K = curve([at(740 + 40 * m, -120, 260 + 90 * m), at(620, -240, 400 + 60 * m), at(500 - 40 * m, -390, 470)], 580, 960, 24); w.part = "flipper"; w.rod(list(K), 150, 34, 24, lambda i, *_: W.BLUE if i % 4 == 3 else SEAL, normal=Z, taper=lambda t: 0.7 + 0.5 * t); d = W.unit(K[-1] - K[-3])
        for q in range(-2, 3):
            w.part = "nail"; w.plate(K[-1] + d * 34 + W.unit(np.cross(Z, d)) * 34 * q, d, Z, (20, 18, 44), FISH)
        w.part = "hind"; rd(w, [at(-600 - 40 * i, -690 + m * (18 + 22 * i), 60) for i in range(6)], 66, 26, 40, lambda i, *_: W.BLUE if i % 3 == 2 else SEAL, normal=Z, taper=lambda t: 0.7 + 0.8 * t)
    w.part = "nose"; w.plate(c + f * 190 - u * 4, f, s, (54, 24, 38), FISH)


def shop(w):
    b = at(-610, -330, 300); h, s = man_(w, b, 400, W.unit(at(0.7, 0.25, 0.65)), SHOP, SEAL, "man")
    for j in range(7):                                                     # in his apron
        for i in range(-1, 2):
            p = b + at(60 + 50 * i, 10 + 48 * j, 100 - 20 * abs(i) - 5 * j); w.part = "apron"; w.plate(p, W.unit(at(0.35, 0, 1)), Y, (46, 18, 44), W.BLUE if (i + j) % 2 else SHOP)
    A = curve([h + at(60, -110, 50), h + at(150, 0, 100), h + at(230, 120, 110), h + at(300, 220, 110)], 520, 960, 24); w.part = "arm"; w.rod(list(A), 58, 58, 24, lambda i, *_: SEAL if i > len(A) - 4 else SHOP); e = A[-1]
    g = W.unit(at(0.55, 0.80, 0.10))
    for i in range(12):                                                    # it's a mackerel
        t = i / 11; k = 60 * math.sin(math.pi * (0.08 + 0.80 * t)) ** 0.7; q = hold(e + g * (-40 + 24 * i), 500, 1118); w.part = "mackerel"; n = W.unit(np.cross(g, Z))
        for m in (-1, 1):
            w.plate(q + n * m * k * 0.5, W.unit(Z + n * m * 0.5), g, (k * 0.92, 30, 21), W.BLUE if (i % 2 and m > 0) else FISH)
    for m in (-1, 1):
        w.part = "fin"; rd(w, [hold(e - g * (64 + 20 * i) + W.unit(np.cross(g, Z)) * m * (14 + 20 * i), 500, 1118) for i in range(3)], 30, 18, 22, FISH)
    for i in range(-13, 14):                                               # a stripy blind
        for j in range(4):
            p = at(76 * i, 860 - 46 * j, -330 + 66 * j); w.part = "awning"
            if 700 < np.linalg.norm(p) < 1108:
                w.plate(p, W.unit(at(0, 0.82, 0.57)), X, (71, 20, 74), W.BLUE if i % 2 else FISH)
        for j in range(9):
            p = at(76 * i, -560 + 150 * j, -640)
            if 700 < np.linalg.norm(p) < 1106 and (abs(i) in (0, 4, 8, 12) or j in (0, 8)):
                w.part = "front"; w.plate(p, Z, Y, (66, 22, 144), FISH)
        for j in range(7):
            p = at(76 * i, -860 + 20 * (j < 2), -300 + 76 * j * 1.4); w.part = "road"
            if np.linalg.norm(p) < 1104:
                w.plate(p, Y, X, (70, 34, 100), W.BLUE if (i + j) % 4 == 0 else SHOP)
    for q in range(9):                                                     # on ice
        for r0 in range(2):
            p = at(-560 + 140 * q, 60 + 230 * r0, -560); g1 = W.unit(at(0.35, 1, 0)); w.part = "slab"
            if 560 < np.linalg.norm(p) < 1040:
                w.rod([p + g1 * 26 * i for i in range(-3, 4)], 62, 28, 25, lambda i, *_: W.BLUE if i in (0, 5) else FISH, normal=Z, taper=lambda t: 0.5 + 0.8 * math.sin(math.pi * (0.1 + 0.85 * t)))
    c = at(-250, -700, 640); w.part = "bucket"
    for j in range(4):
        for i in range(13):
            a = i / 13 * math.tau; r = 84 + 9 * j; w.plate(c + at(r * math.cos(a), 44 * j, r * math.sin(a)), at(math.cos(a), 0, math.sin(a)), Y, (math.tau * r / 13 * 0.84, 22, 38), W.BLUE if j == 3 else FISH)


def build(w):
    seal(w)
    shop(w)
    B.first(w, "eye", "nose", "muzzle", "whisker", "nail", "flipper", "head", "seal", "hind", "mackerel", "fin", "manface", "arm", "apron", "man", "bucket", "slab", "awning", "front", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(60, 700, 1200).tolist(), "target": at(300, 620, 260).tolist(), "fov": 80},
    "man": {"pos": at(-680, 120, 1180).tolist(), "target": at(-560, 60, 300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Minnow", "Time"), ("Crab", "Charge"), ("Tern", "Space"))]
HIVES = []
