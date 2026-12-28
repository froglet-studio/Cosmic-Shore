"""A penguin and an old man sitting on a beach one each side of the core, looking at each other.

It's come five thousand miles. It does that every June.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "penguinvisits"
SEED = 1593
NAME = "He Is Back, Put the Sardines Out"
DESCRIPTION = "He found it on the rocks behind his house. It was all over oil, it couldn't stand up. He's a retired bricklayer. He got it clean, it took him a week, and he gave it sardines, and when it was better he rowed it out to the island and put it in the sea. And he rowed home, and it was on the beach. It'd beaten him. So it stopped with him for eleven months, and then it got its new coat and it went. People said, well, that's that. And in June he's sat outside and somebody comes up the beach. It walked straight up to him. It made a noise like a donkey. It's done it every year, it comes in June and it goes in February, and nobody knows where, it might be Argentina. Nobody else can touch it, it has their finger. He's allowed. He's allowed to pick it up. It lies on his lap and he gives it a shower. His wife says it's always been the same, she's only got to turn her back and there's two of them out there not saying anything."
SUBJECT = "Dindim the Magellanic penguin who comes back every year to visit the old man in Brazil who cleaned oil off him."
PARTS = {"nucleus": "Penguinmarch", "membrane": "Fishofthedayagain", "cytoplasm": ("Onthestoop", "even"), "sky": "Billfull"}
ORIGIN = {
    "maker": "a living penguin, and a man called Joao",
    "today": "somebody he rowed home",
    "needs": "a beach on Ilha Grande, in June",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BEACH, MAN, PENGUIN = W.TEAMS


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


def penguin(w):
    P = curve([at(610, -560, 40), at(710, -300, 80), at(680, 60, 120), at(560, 380, 170), at(440, 540, 200)], 600, 830, 20); tube_(w, P, [(0, 150), (0.25, 206), (0.55, 186), (0.85, 118), (1, 104)], "penguin", 33, 10, lambda t, f, i, q: W.BLUE if i % 7 == 6 else PENGUIN, X)
    for k in range(3):                                                     # a white front with a band across it
        for i in range(4, int(len(P) * 0.80)):
            d = W.unit(P[i + 1] - P[i - 1]); o = W.unit(at(-0.45 + 0.42 * k, 0, 0.9)); o = W.unit(o - d * (o @ d)); r = np.interp(i / (len(P) - 1), [0, 0.25, 0.55, 0.85, 1], [150, 206, 186, 118, 104]); w.part = "front"; w.plate(P[i] + o * (r + 30), o, d, (62, 18, 31), PENGUIN if 0.60 < i / len(P) < 0.67 else W.BLUE)
    c = at(330, 640, 250); f = W.unit(at(-0.80, -0.12, 0.58)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (120, 114, 134), 220, (30, 14, 30), lambda i, d: W.BLUE if i % 15 == 0 else PENGUIN); w.part = "bill"; w.rod([c + f * (128 + 24 * i) - u * (8 + 2.2 * i * i) for i in range(5)], 52, 46, 25, lambda i, *_: W.BLUE if i == 3 else BEACH, taper=lambda t: 1.25 - 0.7 * t)
    for m in (-1, 1):
        o = W.unit(s * m * 0.86 + u * 0.22 + f * 0.44); eye_(w, c + o * 130, o, u, 36, BEACH)
        for i in range(9):
            e = -0.4 + 0.42 * i; d = f * math.cos(e) + u * math.sin(e); w.part = "stripe"; w.plate(c + s * m * 104 - f * 14 + d * 78, W.unit(s * m + d * 0.5), W.unit(-f * math.sin(e) + u * math.cos(e)), (24, 26, 32), W.BLUE)
        r0 = at(600, 260, 150) if m > 0 else at(560, 260, 200); V = [at(640 + (20 if m > 0 else -190) + (16 * i if m > 0 else -12 * i), 220 - 44 * i, 190 + 110 * m + 10 * i) for i in range(10)]; w.part = "flipper"; rd(w, V, 96, 24, 42, lambda i, *_: W.BLUE if i == 9 else PENGUIN, normal=W.unit(X * (1 if m > 0 else -0.4) + Z), taper=lambda t: 0.8 + 0.5 * math.sin(math.pi * t))
        for j in (-1, 0, 1):
            w.part = "foot"; rd(w, [at(560 + 90 * m + 26 * j - 10 * i, -650, 190 + 30 * i) for i in range(5)], 24, 24, 29, lambda i, *_: W.BLUE if i == 4 else BEACH)


def joao(w):
    P = curve([at(-660, -520, -40), at(-720, -260, 0), at(-660, 60, 60), at(-560, 300, 120)], 640, 840, 21); tube_(w, P, [(0, 176), (0.3, 168), (0.75, 150), (1, 96)], "man", 34, 13, lambda t, f, i, q: W.BLUE if i % 5 == 4 else MAN, X)
    c = at(-440, 540, 210); f = W.unit(at(0.72, 0.06, 0.66)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "face"; ball(w, c, (s, u, f), (116, 138, 124), 230, (31, 15, 31), lambda i, d: W.BLUE if d[1] < -0.45 and d[2] > 0 or i % 16 == 0 else MAN); w.part = "nose"; w.rod([c + f * (124 + 14 * i) - u * (4 + 8 * i) for i in range(4)], 34, 34, 16, MAN); w.part = "smile"; w.rod([c + f * (128 - 1.6 * k * k) + s * k * 20 - u * (74 - 4 * k * k) for k in range(-2, 3)], 20, 20, 20, BEACH, normal=f)
    for m in (-1, 1):
        o = W.unit(s * m * 0.40 + u * 0.18 + f * 0.88); eye_(w, c + o * 130, o, u, 30, BEACH)
        L = curve([at(-600, -520, 80 + 100 * m), at(-420, -400, 380 + 100 * m), at(-380, -640, 470 + 110 * m)], 600, 960, 22); w.part = "leg"; w.rod(list(L), 104, 92, 22, lambda i, *_: W.BLUE if i > len(L) - 4 or i % 6 == 5 else MAN)
    for y0, r, n in ((104, 196, 24), (112, 146, 18), (156, 122, 15), (196, 96, 12), (214, 44, 6)):      # a straw hat
        for i in range(n):
            a = i / n * math.tau; o = s * math.cos(a) + f * math.sin(a); p = c + u * y0 + o * r; w.part = "hat"
            if np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(u + o * (0.1 if y0 < 120 else 1.2 if y0 < 200 else 0.2)), o, (math.tau * r / n * 0.88, 17, 46), W.BLUE if y0 == 156 else BEACH)
    A = curve([at(-600, 200, 200), at(-430, 40, 400), at(-240, 120, 530), at(-130, 230, 540)], 560, 900, 21); w.part = "arm"; w.rod(list(A), 72, 62, 21, lambda i, *_: W.BLUE if i == len(A) - 5 else MAN)      # a sardine
    q = A[-1] + at(70, 40, 10); w.part = "sardine"; w.rod([q + X * (17 * i - 20) + Y * 5 * math.sin(i) for i in range(8)], 44, 22, 17, lambda i, *_: W.BLUE if i % 2 else BEACH, taper=lambda t: 0.5 + 0.8 * math.sin(math.pi * (0.1 + 0.8 * t)))


def beach(w):
    for i in range(330):
        a = i * W.GOLDEN; r = 800 * math.sqrt((i + 0.5) / 330); p = at(r * math.cos(a), -720 + 9 * math.sin(0.02 * r * math.cos(a)), r * math.sin(a)); w.part = "beach"
        if np.linalg.norm(p) < 1096:
            w.plate(p, Y, X, (76, 14, 62), W.BLUE if i % 11 == 0 else BEACH)
    for i in range(5):                                                     # it walked straight up to him
        for m in (-1, 1):
            w.part = "print"; w.plate(at(360 - 110 * i, -694, 640 - 20 * i + 30 * m), Y, X, (20, 16, 40), W.BLUE)


def build(w):
    penguin(w)
    joao(w)
    beach(w)
    B.first(w, "eye", "bill", "stripe", "head", "front", "flipper", "foot", "penguin", "smile", "nose", "hat", "face", "sardine", "arm", "leg", "man", "print", "beach")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "faces": {"pos": at(-20, 640, 1150).tolist(), "target": at(-40, 520, 220).tolist(), "fov": 84},
    "feet": {"pos": at(460, -360, 1080).tolist(), "target": at(520, -560, 200).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Tern", "Time"), ("Gull", "Charge"), ("Crab", "Space"))]
HIVES = []
