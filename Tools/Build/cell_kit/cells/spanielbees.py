"""The front of a spaniel with its nose on the core, and its ears down both sides, and bees coming out.

It's found them. It's not going to touch them. It's just telling you.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "spanielbees"
SEED = 1649
NAME = "He Has Found Them and He Has Stopped"
DESCRIPTION = "There's a lady wants to know how many bumblebees there are. You can't count them, they go in a hole. You can sit in a field all day with a sandwich and find one. So she's borrowed a dog. He's from a rescue, he'd been sent back twice for being too much. He's got two ears and he's got a nose, and the rest of him's just to carry it. And she gives him a bit of old nest in a pot to have a sniff at, and he goes. He goes up and down like somebody doing a lawn, he's got his whole back end going. And then he stops. You've never seen him stop. He's put his chin right down and he's gone flat, and he's looking at her out of the tops of his eyes. And there's nothing there, it's a bit of moss. And there's a hum. So she gets down in the wet with him and they both have a listen. She writes it on her hand. A hundred and fourteen. And he gets his tennis ball. It's all he ever wanted out of it."
SUBJECT = "A living spaniel detection dog sniffing out a bumblebee nest for a survey."
PARTS = {"nucleus": "Itsabottletop", "membrane": "Itisallhers", "cytoplasm": ("Bee", "even"), "sky": "Countingonit"}
ORIGIN = {
    "maker": "a living spaniel, and a tennis ball",
    "today": "a lady who wants to know how many",
    "needs": "some rough grass on the Isle of Tiree, in July",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MOSS, BEE, SPANIEL = W.TEAMS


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


def spaniel(w):
    c = at(0, 700, 260); f = W.unit(at(0, -0.40, 0.92)); s, u = hd(w, c, f, (236, 196, 170), 420, (40, 16, 40), lambda i, d: W.BLUE if abs(d[0]) < 0.17 and d[1] > -0.35 else SPANIEL); w.part = "muzzle"
    for m in (-1, 1):
        ball(w, c + f * 176 + s * m * 52 - u * 78, (s, u, f), (78, 60, 80), 90, (32, 14, 32), lambda i, d: W.BLUE if i % 6 else SPANIEL)
        w.part = "lid"; rd(w, [c + s * (m * 116 + 20 * k) + u * (84 - 3 * k * k) + f * 142 for k in range(-2, 3)], 20, 26, 19, SPANIEL); eye_(w, c + s * m * 116 + u * 46 + f * 146, W.unit(f + s * m * 0.35 + u * 0.35), u, 74, BEE)
        E = curve([at(m * 270, 770, 200), at(m * 460, 660, 230), at(m * 600, 440, 280), at(m * 690, 120, 290), at(m * 700, -180, 290)], 600, 960, 26)   # and he's got two ears
        for i, p in enumerate(E):
            t = i / (len(E) - 1); d = W.unit(E[min(i + 1, len(E) - 1)] - E[max(i - 1, 0)]); g = W.unit(np.cross(Z, d)); K = 112 + 74 * math.sin(math.pi * min(1, 0.12 + 0.80 * t))
            for q in range(-2, 3):
                p1 = p + g * K * 0.42 * q + Z * 14 * math.cos(1.5 * q + i * 0.5); w.part = "earflap"
                if 488 < np.linalg.norm(p1) < 1115:
                    w.plate(p1, W.unit(Z + g * 0.25 * math.sin(1.4 * i + q)), d, (K * 0.38, 13, 23), W.BLUE if i % 5 == 4 else SPANIEL)
        for q in range(-2, 3):                                             # they're all curls at the bottom
            w.part = "curl"; b = E[-1] + X * 32 * q; rd(w, [b + at(16 * math.sin(1.1 * k + q), -24 * k, 12 * math.cos(1.1 * k)) for k in range(1, 6)], 26, 24, 26, W.BLUE if q % 2 else SPANIEL)
        A = curve([at(m * 330, -660, 40), at(m * 390, -600, 200), at(m * 340, -500, 360), at(m * 240, -440, 470)], 560, 900, 24); w.part = "paw"; w.rod(list(A), 130, 112, 24, lambda i, *_: W.BLUE if i > len(A) - 5 else SPANIEL, taper=lambda t: 0.9 + 0.3 * t)
        for q in range(-1, 2):
            w.part = "toe"; w.plate(A[-1] + at(40 * q, 0, 40), W.unit(Z - Y * 0.2), Y, (34, 32, 62), W.BLUE if q else SPANIEL)
    n = c + f * 270 - u * 40; w.part = "nose"; w.plate(n, f, s, (92, 40, 62), BEE); w.plate(n + f * 26 + u * 12, f, s, (44, 12, 16), W.BLUE)
    P = curve([at(0, 760, 80), at(0, 800, -160), at(0, 700, -420), at(0, 480, -640)], 640, 1000, 24); tube_(w, P, [(0, 170), (0.5, 230), (1, 170)], "spaniel", 46, 14, lambda t, f1, i, q: W.BLUE if 0.35 < t < 0.6 else SPANIEL, X)
    w.part = "tail"; rd(w, [at(40 * math.sin(0.8 * i), 620 + 46 * i, -760 - 6 * i) for i in range(7)], 56, 50, 45, lambda i, *_: W.BLUE if i > 4 else SPANIEL)


def bees(w):
    for q in range(11):                                                    # a hundred and fourteen
        a = math.radians(200 + 14 * q) if q < 11 else 0; r = (700, 880, 790)[q % 3]; p = ring(a, r, 330 - 40 * (q % 2)); f = W.unit(ring(a + math.pi / 2, 1) * (1 if q % 2 else -1) + Z * 0.2); s = W.unit(np.cross(Z, f)); w.part = "bee"
        if abs(p @ X) < 460 and p @ Y > -820:
            p = p * 1.12
        p = hold(p, 560, 1000)
        for j in range(5):
            k = 84 * math.sin(math.pi * (0.16 + 0.17 * j)) ** 0.7
            for i in range(9):
                b = i / 9 * math.tau; o = s * math.cos(b) + np.cross(f, s) * math.sin(b); w.plate(p + f * 34 * (j - 2) + o * k, W.unit(o + f * 0.4 * (j - 2) * 0.5), f, (math.tau * k / 9 * 0.86, 34, 30), W.BLUE if j in (0, 3) else BEE)
        for m in (-1, 1):
            w.part = "wing"; rd(w, [p + Z * 84 + s * m * (30 + 34 * i) - f * (4 + 9 * i) for i in range(4)], 68, 18, 34, W.BLUE if q % 2 else BEE, normal=Z, taper=lambda t: 0.7 + 0.5 * t)
    for i in range(520):                                                   # it's a bit of moss
        a = i * W.GOLDEN; r = 1000 * math.sqrt((i + 0.5) / 520); x, z = r * math.cos(a), r * math.sin(a); p = at(x, -720 + 40 * math.sin(x / 130) * math.cos(z / 110) - 0.00008 * r * r, z); w.part = "moss"
        if 490 < np.linalg.norm(p) < 1104:
            w.plate(p, W.unit(Y + ring(2.7 * i, 0.35)), ring(1.3 * i, 1) if False else X, (66, 20, 60), W.BLUE if i % 6 == 0 else MOSS)
    for i in range(70):
        a = i * W.GOLDEN; r = 560 + 400 * ((i * 0.7549) % 1); b = at(r * math.cos(a), -700, r * math.sin(a)); w.part = "blade"
        if np.linalg.norm(b) < 1040 and not (abs(b @ X) < 460 and b @ Z > 0):
            L = [b + Y * 34 * k + ring(a, 1) * 2.6 * k * k for k in range(7)]; rd(w, L, 30, 24, 34, lambda k, *_: BEE if k > 2 else MOSS, taper=lambda t: 1.2 - 0.8 * t)
    p = at(560, -600, 560); w.part = "ball"; ball(w, p, (X, Y, Z), (66, 66, 66), 60, (28, 16, 28), lambda i, d: W.BLUE if abs(d[0] - 0.4 * math.sin(3 * d[1])) < 0.2 else BEE)


def build(w):
    spaniel(w)
    bees(w)
    B.first(w, "nose", "lid", "eye", "muzzle", "earflap", "curl", "toe", "paw", "head", "spaniel", "tail", "wing", "bee", "ball", "blade", "moss")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(0, 820, 1240).tolist(), "target": at(0, 640, 240).tolist(), "fov": 80},
    "bees": {"pos": at(-420, -420, 1120).tolist(), "target": at(-380, -660, 300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Hare", "Space"))]
HIVES = []
