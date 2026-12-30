"""Three otters at a keyboard, and the core's where the music goes.

They only know the one.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "otterpiano"
SEED = 1665
NAME = "The Little One Does the High Bit"
DESCRIPTION = "There's a zoo, it was wet, there was nobody in. And the lady that does the otters, she's had an idea, she's got a keyboard off her nephew. It's got a drum on it, it's got a samba. And she's put it down and she's thought, they'll chew it. And they've had a look at it. And the big one's put a hand on it, and it goes bong. They've got proper hands, they're like little gloves. And he's looked at his hand. And then he's gone bong again. Well, that's it, they're all on it. They're stood up at it, there's three of them, going like that, like typists. The old one does the low end, he just does the one note, he's happy with that. Mum does the middle. And the little one does the high bit. She's no idea when to stop. They've had people from the television. And there was a proper musician came and he listened to the whole of it, and he said, well, it's not in any key. And the old one looked at him, and went, bong."
SUBJECT = "Asian small-clawed otters playing a keyboard at the zoo, animal enrichment"
PARTS = {"nucleus": "Pleasedonotgetup", "membrane": "Fronds", "cytoplasm": ("Drop", "even"), "sky": "Mindthebannister"}
ORIGIN = {
    "maker": "three living otters, and somebody's nephew",
    "today": "the lady that does the otters",
    "needs": "a zoo, on a wet Tuesday, with nobody in",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POOL, KEYBOARD, OTTER = W.TEAMS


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


def otter(w, S, c, f, k, hands, tag):
    """one of them: where it stands, its head, which way it looks, how big, and where its hands have got to"""
    P = curve(S, 500, 1100, 21); tube_(w, P, [(0, 128 * k), (0.4, 140 * k), (1, 96 * k)], "otter", 36, 16, lambda t, f1, i, q: W.BLUE if i % 8 == 7 else OTTER, Z); s, u = hd(w, c, f, (124 * k, 104 * k, 112 * k), int(190 * k), (34, 17, 34), lambda i, d: W.BLUE if i % 14 == 0 else OTTER); w.part = "muzzle"; ball(w, c + f * 96 * k - u * 28 * k, (s, u, f), (74 * k, 48 * k, 46 * k), 36, (29, 15, 29), lambda i, d: W.BLUE); w.part = "nose"; w.plate(c + f * 154 * k - u * 6 * k, f, s, (48 * k, 26, 34 * k), KEYBOARD)
    for m in (-1, 1):
        eye_(w, c + s * m * 58 * k + u * 32 * k + f * 92 * k, W.unit(f + s * m * 0.4), u, 38, KEYBOARD); w.part = "ear"; w.plate(c + s * m * 122 * k + u * 56 * k, f, u, (42 * k, 30, 42 * k), W.BLUE); w.part = "whisker"
        for g in (-1, 0, 1):
            rd(w, [c + f * 110 * k - u * (30 + 14 * g) * k + s * m * (74 + 26 * i) * k - u * g * 6 * i for i in range(1, 4)], 12, 12, 26, W.BLUE)
    for i, h in enumerate(hands):
        m = 1 if i else -1; b = P[int(len(P) * 0.78)]; A = curve([b + s * m * 104 * k, (b + h) / 2 + s * m * 60 * k + Z * 70, h + Y * 40], 500, 1100, 20); w.part = "arm"; w.rod(list(A), 60 * k, 54 * k, 20, lambda i, *_: W.BLUE if i % 5 == 4 else OTTER)
        for g in (-1, 0, 1):                                               # they're like little gloves
            w.part = "hand"; rd(w, [A[-1] + X * 25 * g + Z * 22 * q - Y * 12 * q for q in range(1, 4)], 22, 24, 23, OTTER)


def otters(w):
    otter(w, [at(790, -640, 230), at(800, -300, 200), at(760, 40, 190), at(700, 300, 220)], at(670, 430, 280), W.unit(at(-0.25, -0.2, 0.95)), 1.15, [at(640, -330, 560), at(480, -330, 590)], "old")
    otter(w, [at(520, 600, -60), at(260, 640, 30), at(-20, 650, 130), at(-150, 640, 230)], at(-120, 730, 380), W.unit(at(0.05, -0.3, 0.95)), 1.1, [at(-440, 500, 330), at(300, 470, 330)], "mum")
    otter(w, [at(-800, -560, 260), at(-790, -330, 240), at(-740, -100, 250), at(-700, 60, 280)], at(-690, 170, 330), W.unit(at(0.3, -0.15, 0.95)), 0.85, [at(-660, -330, 600), at(-500, -330, 600)], "little")
    T = curve([at(520, 600, -60), at(700, 560, -160), at(820, 660, -190), at(860, 800, -160)], 640, 1100, 21); w.part = "tail"; w.rod(list(T), 90, 78, 21, lambda i, *_: W.BLUE if i % 5 == 4 else OTTER, taper=lambda t: 1.2 - 0.8 * t)


def keyboard(w):
    for i in range(-14, 15):                                               # it's got a samba
        x = 60 * i; z = 600 - 0.00022 * x * x; w.part = "key"
        for j in range(3):
            p = at(x, -430 - 5 * j, z - 20 + 66 * j); w.plate(p, Y, X, (54, 28, 62), W.BLUE) if 505 < np.linalg.norm(p) < 1108 else None
        if i % 7 not in (2, 6):
            w.part = "black"; rd(w, [at(x + 30, -396, z - 30 + 34 * j) for j in range(3)], 32, 34, 34, KEYBOARD)
        for j in range(4):
            p = at(x, -500 - 52 * j, z + 156 - 14 * j); w.part = "case"; w.plate(p, Z, Y, (56, 24, 48), W.BLUE if j == 0 and i % 2 else KEYBOARD) if np.linalg.norm(p) < 1110 else None
        for j in range(3):
            p = at(x, -370 + 4 * j, z - 100 - 58 * j); w.part = "top"; w.plate(p, Y, X, (56, 26, 54), W.BLUE if (i + j) % 6 == 0 else KEYBOARD) if 505 < np.linalg.norm(p) < 1108 else None
    for i in range(560):
        a = i * W.GOLDEN; r = 1000 * math.sqrt((i + 0.5) / 560); x, z = r * math.cos(a), r * math.sin(a); p = at(x, -740 + 22 * math.sin(r / 48), z); w.part = "pool"
        if np.linalg.norm(p) < 1104:
            w.plate(p, W.unit(Y - at(math.cos(a), 0, math.sin(a)) * 0.35 * math.cos(r / 48)), X, (62, 18, 62), W.BLUE if math.sin(r / 48) > 0.6 else POOL)
    for q in range(6):                                                     # and it goes bong
        c = at(-840 + 66 * q, 560 + 60 * math.sin(1.4 * q) + 40 * q, 330 - 40 * q); w.part = "note"
        if np.linalg.norm(c) < 1040:
            ball(w, c, (X, Y, Z), (38, 30, 26), 12, (30, 22, 30), lambda i, d: POOL); rd(w, [c + at(-38, 26 * k, 0) for k in range(1, 6)], 18, 18, 26, POOL)


def build(w):
    otters(w)
    keyboard(w)
    B.first(w, "nose", "eye", "whisker", "ear", "muzzle", "hand", "head", "arm", "otter", "tail", "black", "key", "note", "case", "top", "pool")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(60, 820, 1200).tolist(), "target": at(-60, 640, 240).tolist(), "fov": 82},
    "little": {"pos": at(-560, 60, 1230).tolist(), "target": at(-660, 20, 300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Dragonfly", "Time"), ("Crayfish", "Charge"), ("Heron", "Space"))]
HIVES = []
