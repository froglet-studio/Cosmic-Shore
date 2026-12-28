"""A seal pup on somebody's sofa, with the core for a cushion, and the cat stood looking at it.

It came through the cat flap. The cat had gone out to tell it not to.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sealsofa"
SEED = 1704
NAME = "The Cat Is Not Speaking to Anybody"
DESCRIPTION = "It's a house in New Zealand, and it's near the sea but it's not that near. And there's been a noise. And she's come down, and there's a seal. It's a small one. It's been across a road, and up the drive, and it's had words with the cat, and the cat's come in through the cat flap, and it's come in through the cat flap as well. And it's had a look round. It's been in the hall. It's been up the stairs and it's been in the spare room. And then it's come down and it's got on the sofa. And her two have come down in their pyjamas and they've gone, mum. And she's gone, don't touch it. And he's rung up, he's only a man who does whales, her husband, and he's away. He's the one person it should have happened to. He's missed it. He's been to Antarctica to see one of them. And it's got the good cushion. It was there an hour. And it's gone out the front like a person."
SUBJECT = "A young fur seal that came into a house through the cat flap and lay on the sofa, a cat staring at it"
PARTS = {"nucleus": "Homedelivery", "membrane": "Foam", "cytoplasm": ("Drop", "even"), "sky": "Mindthebannister"}
ORIGIN = {
    "maker": "a living fur seal pup, and a cat flap",
    "today": "a man who does whales, and was away",
    "needs": "a front room in Mount Maunganui, in August",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SOFA, CAT, SEAL = W.TEAMS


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
    P = curve([at(-660, 470, 130), at(-440, 610, 120), at(-120, 690, 130), at(200, 700, 170), at(360, 790, 230)], 620, 960, 21); tube_(w, P, [(0, 56), (0.25, 124), (0.65, 166), (1, 118)], "seal", 42, 21, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else SEAL, Z)
    c = at(400, 850, 310); f = W.unit(at(0.36, -0.12, 0.92)); s, u = hd(w, c, f, (124, 114, 124), 230, (34, 26, 34), lambda i, d: W.BLUE if i % 17 == 0 else SEAL); w.part = "nose"; ball(w, c + f * 126 - u * 28, (s, u, f), (62, 44, 44), 44, (26, 26, 26), lambda i, d: CAT if d @ f > 0.7 and d @ u > 0 else W.BLUE if i % 5 == 0 else SEAL)
    for m in (-1, 1):
        eye_(w, c + s * m * 66 + u * 36 + f * 92, W.unit(f + s * m * 0.6), u, 56, CAT); w.part = "ear"; rd(w, [c + s * m * (118 + 14 * k) + u * (30 - 14 * k) for k in range(4)], 32, 28, 20, SEAL)
        for g in (-1, 0, 1):
            w.part = "whisker"; rd(w, [hold(c + f * (146 - 5 * k) - u * (34 + (8 - 9 * g) * k * 0.6) + s * m * (62 + 24 * k), 500, 1122) for k in range(6)], 20, 20, 24, W.BLUE)
        w.part = "flipper"; b = at(180 + 150 * m, 620, 300); d = W.unit(at(0.5 * m - 0.1, -0.86, 0.18)); rd(w, [b + d * 27 * k for k in range(9)], 104, 36, 27, lambda k, *_: W.BLUE if k in (4, 8) else SEAL, normal=Z, taper=lambda t: 1.1 - 0.45 * t)
        w.part = "tail"; rd(w, [at(-690 - 24 * k, 440 - 20 * k + 26 * m, 140 + 40 * m) for k in range(6)], 58, 32, 25, lambda k, *_: W.BLUE if k == 5 else SEAL, normal=Z)


def sofa(w):                                                               # it's got the good cushion
    for i in range(-11, 12):
        for j in range(12):
            x, y = 70 * i, 520 - 66 * j + 30 * math.cos(i * 0.24); b = (i % 4 == 0 and j % 3 == 1); p = at(x, y, -480 - 0.00010 * x * x + 24 * math.sin(i * 0.79) * math.sin(j * 1.05)); w.part = "back"
            if 500 < np.linalg.norm(p) < 1100:
                w.plate(p, Z, Y, (65, 8, 61), W.BLUE if b or j == 0 else SOFA)
        for j in range(12):
            p = at(70 * i, -560 + 16 * math.sin(i * 0.9), -420 + 70 * j); w.part = "seat"
            if 520 < np.linalg.norm(p) < 1100 and abs(i) < 10:
                w.plate(p, Y, X, (65, 8, 65), W.BLUE if i % 7 == 0 else SOFA)
        for j in range(4):
            p = at(70 * i, -620 - 62 * j, 420); w.part = "front"; w.plate(p, Z, Y, (65, 8, 57), W.BLUE if j == 0 else SOFA) if np.linalg.norm(p) < 1102 else None
    for m in (-1, 1):
        A = [at(770 * m, -180, -420 + 24 * k) for k in range(34)]; w.part = "arm"; tube_(w, A, [(0, 128), (1, 128)], "arm", 40, 8, lambda t, f, i, q: W.BLUE if i in (0, 33) or i % 11 == 0 else SOFA, Y)
        for j in range(5):
            for k in range(11):
                p = at(820 * m, -350 - 66 * j, -360 + 74 * k); w.part = "side"; w.plate(p, X, Y, (69, 8, 61), SOFA) if np.linalg.norm(p) < 1100 else None


def cat(w):                                                                # and it's had words with the cat
    b = at(330, -800, 640); w.part = "cat"; rd(w, [b + at(0, 26 * k, -3 * k) for k in range(10)], 150, 130, 26, lambda k, *_: W.BLUE if k % 3 == 1 else CAT, taper=lambda t: 1.15 - 0.4 * t); c = b + at(0, 350, -30); f = W.unit(at(0.1, 0.75, 0.62)); s, u = hd(w, c, f, (108, 98, 100), 120, (31, 30, 31), lambda i, d: W.BLUE if i % 11 == 0 else CAT, part="cathead")
    for m in (-1, 1):
        eye_(w, c + s * m * 46 + u * 16 + f * 96, f, u, 42, SEAL, "cateye"); w.part = "catear"; rd(w, [c + s * m * (66 + 4 * k) + u * (82 + 21 * k) for k in range(4)], 56, 30, 21, CAT, normal=f, taper=lambda t: 1.1 - 0.85 * t)
    w.part = "cattail"; rd(w, [b + at(-80 - 24 * k, 20 + 4.5 * k * k, 40) for k in range(11)], 40, 40, 30, lambda k, *_: W.BLUE if k % 4 == 3 else CAT)
    for i in range(-12, 13):
        for j in range(-2, 13):
            p = at(80 * i, -850, 80 * j); r = math.hypot(80 * i, 80 * j - 420); w.part = "rug"
            if np.linalg.norm(p) < 1100 and r < 640:
                w.plate(p, Y, X, (75, 44, 75), W.BLUE if int(r / 90) % 3 == 1 else CAT)


def build(w):
    seal(w)
    cat(w)
    sofa(w)
    B.first(w, "eye", "nose", "whisker", "ear", "head", "seal", "flipper", "tail", "cateye", "catear", "cathead", "cat", "cattail", "arm", "back", "seat", "side", "front", "rug")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(640, 820, 1140).tolist(), "target": at(300, 660, 240).tolist(), "fov": 78},
    "cat": {"pos": at(620, -160, 1260).tolist(), "target": at(260, -360, 320).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Moth", "Time"), ("Mouse", "Charge"), ("Crab", "Space"))]
HIVES = []
