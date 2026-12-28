"""A bear cub with a plastic jar on its head, and the core's in there with it.

There's three men and a boat. He got away from the first two.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cubjar"
SEED = 1699
NAME = "It Was for the Cheese Puffs"
DESCRIPTION = "It was a big jar. It was one of them you get for a party, and it was on somebody's step, and there was one left at the bottom. You can see how it happened. You'd have gone in after it. And now he's got a jar on. He can see out of it. He can see everything, only it's all a bit round. And he can't eat, and he can't drink, and he's walked into a tree. And his mum's looking at him. She's got two other ones and they've not got jars on. And he's been like that for a fortnight, and there's people ringing up saying there's a bear in a space helmet. So there's three men come with a boat. And he's gone off across the lake, he's swimming, and it floats, does a jar. And they've got hold of him. And one's got his bottom and one's got his front, and one's got the jar, and it goes, pop. And he's looked at them. And he's got a puff stuck on his nose. And he's had it."
SUBJECT = "A black bear cub, Ursus americanus, with a plastic cheese puff jar stuck on its head, rescued by a family in a boat on a Wisconsin lake."
PARTS = {"nucleus": "Suds", "membrane": "Fronds", "cytoplasm": ("Bubbles", "even"), "sky": "Murk"}
ORIGIN = {
    "maker": "a living bear cub, and one cheese puff",
    "today": "three men and a boat",
    "needs": "a lake in Wisconsin, in the second week",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WATER, JAR, BEAR = W.TEAMS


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


def cub(w):
    R = 640
    for i, d in enumerate(W.fibonacci(620)):                               # he can see everything, only it's all a bit round
        g = np.array([d @ X, d @ Y, d @ Z]); p = d * R
        if g[2] > 0.10:
            continue
        w.part = "scalp"; w.plate(p, d, W.unit(np.cross(d, X) + Y * 0.01), (72, 24, 72), W.BLUE if i % 17 == 0 else BEAR)
    for a in range(0, 360, 6):
        w.part = "ruff"; o = ring(math.radians(a), 1); rd(w, [o * (668 + 23 * k) + Z * (60 - 14 * k) for k in range(3 + (a // 6) % 2)], 52, 34, 24, lambda k, *_: W.BLUE if k == 3 else BEAR, normal=Z)
    for m in (-1, 1):
        c = at(520 * m, 660, -60); w.part = "ear"
        for r, n, k, C in ((128, 21, 56, BEAR), (76, 13, 46, W.BLUE), (30, 5, 40, JAR)):
            for i in range(n):
                a = i / n * math.tau; w.plate(c + ring(a, r), Z, ring(a, 1), (math.tau * r / n * 0.88, 60, k * 0.88), C) if np.linalg.norm(c + ring(a, r)) < 1106 else None
        A = curve([at(700 * m, -560, -60), at(860 * m, -330, 180), at(740 * m, -120, 380), at(600 * m, 30, 430)], 620, 1000, 23); w.part = "arm"; tube_(w, A, [(0, 120), (0.6, 108), (1, 118)], "arm", 40, 23, lambda t, f, i, q: W.BLUE if i % 7 == 6 else BEAR, Z)
        w.part = "claw"
        for g in range(5):
            rd(w, [at((556 - 17 * k) * m, -70 + 44 * g, 490 + 5 * k) for k in range(4)], 32, 30, 20, JAR)
        for q in range(3):
            w.part = "foot"; ball(w, at(360 * m + 60 * (q - 1), -790 + 30 * (q == 1), 420), (X, Y, Z), (52, 52, 40), 30, (28, 28, 28), lambda i, d: W.BLUE if i % 9 == 0 else BEAR)


def jar(w):                                                                # and now he's got a jar on
    for z, r, n, k, C in ((90, 560, 62, 64, JAR), (160, 540, 60, 46, W.BLUE), (225, 520, 58, 60, JAR), (300, 500, 56, 60, JAR), (375, 470, 52, 60, W.BLUE), (445, 420, 46, 60, JAR), (510, 350, 38, 56, JAR)):
        for i in range(n):
            a = i / n * math.tau; w.part = "jar"
            if n < 60 and i % 4 == 1 and z not in (375,):
                continue
            w.plate(ring(a, r, z), W.unit(ring(a, 1) + Z * max(0, (z - 300) / 330)), Z, (math.tau * r / n * 0.88, 32, k), C)
    w.part = "puff"; ball(w, at(60, -300, 440), (X, Y, Z), (52, 40, 40), 22, (28, 26, 28), lambda i, d: W.BLUE if i % 6 == 0 else BEAR)   # there was one left at the bottom


def lake(w):
    for i in range(660):
        a = i * W.GOLDEN; r = 960 * math.sqrt((i + 0.5) / 660); v = math.sin(r / 58); p = at(r * math.cos(a), -800 + 24 * v, r * math.sin(a)); w.part = "water"
        if np.linalg.norm(p) < 1104:
            w.plate(p, Y, X, (62, 28, 62), W.BLUE if v > 0.8 else WATER)
    b = at(-640, -690, 560); w.part = "boat"                               # three men come with a boat
    for m in (-1, 1):
        for j in range(3):
            rd(w, [b + at(-190 + 38 * k, 40 * j, m * (30 + 14 * j) * math.sqrt(max(0.05, 1 - ((k - 5) / 5.6) ** 2)) * 1.7) for k in range(11)], 28, 30, 37, lambda k, *_: W.BLUE if j == 2 else JAR)
    for q in range(3):
        man_(w, b + at(-110 + 110 * q, 50, 0), 230, W.unit(at(0.75, 0.6, -0.2)), WATER, BEAR, "man")
    c = at(800, -330, -330); f = W.unit(at(-0.3, 0.1, 0.95)); s, u = hd(w, c, f, (132, 124, 120), 200, (35, 28, 35), lambda i, d: W.BLUE if i % 13 == 0 else BEAR, part="mum"); w.part = "mumnose"; rd(w, [c + f * (116 + 20 * k) - u * 26 for k in range(4)], 70, 60, 20, lambda k, *_: WATER if k == 3 else BEAR)   # his mum's looking at him
    for m in (-1, 1):
        eye_(w, c + s * m * 58 + u * 34 + f * 104, f, u, 40, WATER, "mumeye"); w.part = "mumear"; disc_(w, c + s * m * 104 + u * 108, f, 48, BEAR, "mumear", 14, 28)
    w.part = "mumbody"; rd(w, [c + at(-30, -160 - 30 * k, 60) for k in range(6)], 230, 190, 30, lambda k, *_: W.BLUE if k % 4 == 3 else BEAR, taper=lambda t: 0.8 + 0.3 * t)


def build(w):
    cub(w)
    jar(w)
    lake(w)
    B.first(w, "claw", "puff", "jar", "ear", "arm", "foot", "ruff", "scalp", "mumeye", "mumnose", "mumear", "mum", "mumbody", "manface", "man", "boat", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "jar": {"pos": at(420, 420, 1220).tolist(), "target": at(120, 120, 140).tolist(), "fov": 84},
    "boat": {"pos": at(-760, -240, 1240).tolist(), "target": at(-440, -340, 300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Crayfish", "Time"), ("Dragonfly", "Charge"), ("Heron", "Space"))]
HIVES = []
