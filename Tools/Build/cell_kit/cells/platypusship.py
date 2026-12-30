"""A platypus in a tank on a ship, going over the core, and it's got a hat on. It's the captain's.

It's a secret, is this. There's four hundred people know about it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "platypusship"
SEED = 1684
NAME = "He Was Supposed to Be a Surprise"
DESCRIPTION = "It's 1943, there's a war on, he's got a lot to do. And he's sent a telegram to Australia, he'd like a platypus. He'd like six. And they've gone, does he know about the worms. They eat twice what they weigh in worms. So they've got him one. They've called him Winston. They've built him a house, it's got a burrow in it with hay, it's got a little swimming bath, and there's a man goes with him. He's got fifty thousand worms. He's got a teaspoon for the egg custard. And they've put him on a ship, behind a door, and nobody's to say. And he's got all the way across, he's got through Panama, he's four days off Liverpool. And there's a submarine. So they've had to drop some things over the side to see to it. And he's got that nose, he can feel a shrimp's leg move with it. It was very loud, for him. They wrote him a letter, the Prime Minister did. He said he'd been so looking forward to it."
SUBJECT = "Winston the platypus sent by ship from Australia to Churchill in 1943, a secret wartime gift, killed by depth charges four days from Liverpool, a platypusary with a keeper and fifty thousand worms."
PARTS = {"nucleus": "Shields", "membrane": "Cilia", "cytoplasm": ("Bubbles", "streams"), "sky": "Hornsforeverything"}
ORIGIN = {
    "maker": "a living platypus, and a Prime Minister",
    "today": "a man with fifty thousand worms",
    "needs": "the Atlantic, four days off Liverpool, in 1943",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WATER, SHIP, PLATYPUS = W.TEAMS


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


def platypus(w):
    P = curve([at(560, 430, 130), at(360, 620, 140), at(40, 700, 170), at(-260, 640, 220), at(-420, 540, 270)], 600, 860, 22); tube_(w, P, [(0, 112), (0.3, 168), (0.75, 162), (1, 118)], "platypus", 42, 19, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else PLATYPUS, Z)
    c = at(-500, 500, 320); f = W.unit(at(-0.74, -0.34, 0.58)); s, u = hd(w, c, f, (116, 100, 124), 210, (33, 18, 33), lambda i, d: W.BLUE if i % 15 == 0 else PLATYPUS)
    for k in range(9):                                                     # he can feel a shrimp's leg move with it
        for j in range(-3, 4):
            wd = 30 * (0.75 + 0.55 * math.sin(0.34 * k + 0.3)); p = c + f * (112 + 25 * k) + s * j * wd - u * (20 + 4 * k); w.part = "bill"
            if np.linalg.norm(p) < 1118 and not (k == 8 and abs(j) == 3):
                w.plate(p, u, f, (wd * 0.88, 40, 23), W.BLUE if abs(j) == 3 or k == 0 else SHIP)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 46 + f * 46, W.unit(s * m + u * 0.4 + f * 0.4), u, 44, SHIP)
        for x0, V, n in ((-270, (-0.55, -0.62, 0.35 * m), 5), (400, (0.62, -0.62, 0.35 * m), 5)):
            b = at(x0, 540, 190 + 140 * m); d = W.unit(at(*V)); w.part = "leg"; rd(w, [b + d * 26 * k for k in range(4)], 74, 62, 26, PLATYPUS); e = b + d * 110; v = W.unit(np.cross(d, Z))
            for g in range(-2, 3):
                w.part = "web"; rd(w, [e + W.unit(d + v * 0.34 * g) * (22 + 25 * k) for k in range(5)], 30, 26, 25, lambda k, *_: W.BLUE if k == 4 else SHIP)
    for k in range(11):                                                    # and that's his tail
        for j in range(-3, 4):
            wd = 36 * math.sin(0.5 + 0.22 * k); p = at(600 + 31 * k, 380 - 38 * k + 0.4 * k * k, 130) + Z * 0 + W.unit(at(0.75, 0.62, 0)) * wd * j; w.part = "tail"
            if 500 < np.linalg.norm(p) < 1114:
                w.plate(p, Z, W.unit(at(0.62, -0.75, 0)), (wd * 0.9, 40, 44), W.BLUE if (k + j) % 4 == 0 else PLATYPUS)
    w.part = "hat"; h = c + u * 104 - f * 6
    for r, n, y, C in ((104, 18, 40, W.BLUE), (62, 11, 48, SHIP), (22, 4, 50, SHIP), (92, 16, 4, SHIP)):
        for i in range(n):
            a = i / n * math.tau; o = s * math.cos(a) + f * math.sin(a); p = h + o * r + u * (y + 22); w.plate(p, u if y > 5 else o, o if y > 5 else u, (math.tau * r / n * 0.86, 24, 38), C) if np.linalg.norm(p) < 1118 else None


def ship(w):
    for r, k, C in ((560, 58, SHIP), (628, 66, W.BLUE), (700, 66, SHIP)):  # behind a door
        n = int(math.tau * r / 70)
        for i in range(n):
            a = i / n * math.tau; w.part = "porthole"; w.plate(ring(a, r, -260), Z, ring(a, 1), (math.tau * r / n * 0.88, 60, k), C)
    for q in range(12):
        a = q / 12 * math.tau + 0.13; w.part = "rivet"; ball(w, ring(a, 628, -200), (X, Y, Z), (34, 34, 24), 10, (26, 24, 26), lambda i, d: SHIP)
    for i in range(-13, 14):
        for j in range(12):
            p = at(80 * i, 900 - 80 * j - 60, -330 - 0.00022 * (80 * i) ** 2); w.part = "bulkhead"
            if math.hypot(p @ X, p @ Y) > 760 and np.linalg.norm(p) < 1104:
                w.plate(p, Z, Y, (75, 28, 75), W.BLUE if i % 5 == 0 else SHIP)
    for i in range(700):
        a = i * W.GOLDEN; r = 1010 * math.sqrt((i + 0.5) / 700); x, z = r * math.cos(a), r * math.sin(a); v = math.sin(x / 90 + math.sin(z / 130)); p = at(x, -540 + 34 * v, z); w.part = "water"
        if 505 < np.linalg.norm(p) < 1104:
            w.plate(p, W.unit(Y - X * 0.36 * math.cos(x / 90)), X, (58, 26, 58), W.BLUE if v > 0.82 else WATER)
    b = at(790, -480, 420); h, s = man_(w, b, 380, W.unit(at(-0.75, 0.3, 0.6)), WATER, PLATYPUS, "man")   # he's got fifty thousand worms
    w.part = "bucket"; c = at(560, -330, 620)
    for j in range(4):
        r = 74 + 9 * j
        for i in range(15):
            a = i / 15 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.plate(c + o * r + Y * 40 * j, o, Y, (math.tau * r / 15 * 0.86, 26, 36), W.BLUE if j == 3 else SHIP)
    for q in range(9):
        a = q * 2.4; w.part = "worm"; rd(w, [c + at(46 * math.cos(a) + 20 * math.sin(k + q), 130 + 24 * k, 46 * math.sin(a)) for k in range(4 + q % 3)], 24, 24, 26, PLATYPUS)


def build(w):
    platypus(w)
    ship(w)
    B.first(w, "hat", "eye", "bill", "head", "web", "leg", "platypus", "tail", "worm", "bucket", "manface", "man", "rivet", "porthole", "bulkhead", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-780, 560, 1200).tolist(), "target": at(-420, 480, 260).tolist(), "fov": 80},
    "worms": {"pos": at(560, 40, 1240).tolist(), "target": at(560, -280, 400).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Crayfish", "Time"), ("Krill", "Charge"), ("Squid", "Space"))]
HIVES = []
