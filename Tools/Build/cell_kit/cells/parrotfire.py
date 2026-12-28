"""A parrot with its wings up, shouting, over a house with the core alight in it.

It says that all day, normally.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "parrotfire"
SEED = 1655
NAME = "It Says That All Day, Normally"
DESCRIPTION = "He's called Eric. He's got about nine things he can say, there's hello, there's a rude one, and he can do the microwave. And it's three in the morning. There's a man in bed and there's his little boy down the passage, and he's shouting, Eric is, Anton, Anton, Anton. That's the man. So he says, go to sleep. And he's still going. He's never said it like that before. So he's come down in his pants to put the cloth over him. And he's opened the door and there's an orange light under the kitchen. Well. They all got out. They were stood on the grass in a blanket with the man from next door, watching it go through the roof, and there's him, and there's the boy, and there's Eric on his shoulder, black as anything. And he looks at it for a bit. And he does the microwave. They got a new kitchen. He doesn't go in it. He's got a medal hung up in the cage, and he's had most of the ribbon."
SUBJECT = "A living parrot raising the alarm in a burning house."
PARTS = {"nucleus": "Itisawoodenone", "membrane": "Dollshouse", "cytoplasm": ("Repeatafterme", "even"), "sky": "Doyouneedahand"}
ORIGIN = {
    "maker": "a living parrot, and nobody listening",
    "today": "a man in his pants",
    "needs": "a house in Brisbane, at three in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HOUSE, FLAME, PARROT = W.TEAMS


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


def parrot(w):
    P = curve([at(150, -200 + 700, 330), at(80, 620, 330), at(0, 760, 330)], 560, 900, 19); tube_(w, P, [(0, 86), (0.4, 142), (1, 112)], "parrot", 36, 18, lambda t, f, i, q: W.BLUE if (i + q) % 6 == 0 else PARROT, Z)
    c = at(-70, 880, 350); f = W.unit(at(-0.78, 0.14, 0.60)); s, u = hd(w, c, f, (106, 108, 116), 180, (32, 17, 32), lambda i, d: W.BLUE if d[2] > 0.45 and abs(d[0]) > 0.3 else PARROT)
    for i in range(7):                                                     # Anton, Anton, Anton
        w.part = "beak"; w.rod([hold(c + f * (104 + 0 * i) + f * 17 * k + u * (30 + 6 * k - 3.4 * k * k), 500, 1135) for k in range(7)], 62, 44, 18, FLAME, normal=u, taper=lambda t: 1.15 - 0.75 * t) if i == 0 else None
    w.part = "jaw"; rd(w, [hold(c + f * (92 + 17 * k) - u * (52 + 9 * k), 500, 1130) for k in range(4)], 48, 24, 18, FLAME, normal=u, taper=lambda t: 1.1 - 0.5 * t); w.part = "tongue"; rd(w, [hold(c + f * (106 + 16 * k) - u * 18, 500, 1130) for k in range(3)], 26, 18, 16, W.BLUE)
    for m in (-1, 1):
        eye_(w, c + s * m * 96 + u * 28 + f * 34, W.unit(s * m + f * 0.2), u, 46, FLAME)
        for j in range(4):                                                 # with its wings up
            for i in range(11):
                t = i / 10; b = at(m * (120 + 640 * t), 640 + 250 * math.sin(math.pi * 0.55 * t), 250 - 110 * t); d = W.unit(at(m * (0.25 + 0.85 * t), 0.35 * t - 0.65 + 0.35 * j * 0.0, -0.05)); p = b + d * (20 + 66 * j) * (0.8 + 0.4 * t); w.part = "wing"
                if 500 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(Z + d * 0.08), d, (52, 36, 60 * (0.8 + 0.4 * t)), W.BLUE if j == 1 or (j == 3 and i % 3 == 2) else PARROT)
        w.part = "foot"; b = at(110 * m + 60, 510, 420); rd(w, [b + at(0, 40 - 24 * k, 0) for k in range(3)], 34, 34, 24, FLAME)
        for g in (-1, 0, 1):
            rd(w, [b + at(20 * g * k, -30 - 7 * k, 24 * k) for k in range(1, 4)], 20, 20, 24, W.BLUE)
    for i in range(-2, 3):
        w.part = "tail"; rd(w, [at(300 + 78 * k * 0.9 + 0 * i, 480 - 60 * k + 0 * i, 300 + 30 * i) + at(26 * i, 22 * i, 0) * (1 + 0.2 * k) for k in range(8)], 34, 18, 84, lambda k, *_: W.BLUE if k % 3 == 2 else PARROT, normal=Z)


def house(w):
    for m in (-1, 1):
        for j in range(8):                                                 # through the roof
            for k in range(-4, 4):
                x, y = 560 + 62 * j, 330 - 78 * j; p = at(m * x, y + 0, 84 * k); w.part = "roof"
                if 490 < np.linalg.norm(p) < 1106 and not (j < 2 and k > 1):
                    w.plate(p, W.unit(at(0.78 * m, 0.62, 0)), Z, (92, 11, 79), W.BLUE if (j + k) % 5 == 0 else HOUSE)
        for i in range(6):
            for j in range(9):
                x, y = 545 + 70 * i, -640 + 76 * j; p = at(m * x, y, 300)
                if y < 330 - 1.25 * (x - 560) - 60 and 490 < np.linalg.norm(p) < 1106:
                    win = i in (1, 2) and j in (4, 5); w.part = "pane" if win else "wall"; w.plate(p, Z, X, (65, 10, 70) if not win else (56, 26, 60), FLAME if win else W.BLUE if j % 4 == 3 else HOUSE)
    for i in range(-12, 13):
        for j in range(-3, 11):
            p = at(78 * i, -700, 78 * j)
            if np.linalg.norm(p) < 1104:
                w.part = "grass"; w.plate(p + Y * 10 * math.sin(2 * i + 3 * j), W.unit(Y + ring(3.0 * i + j, 0.25)), X, (70, 7, 70), W.BLUE if (2 * i + 3 * j) % 7 == 0 else HOUSE)
    for q in range(17):                                                    # and the core alight in it
        x = -640 + 80 * q; b = at(x, -650 + 30 * (q % 2), 420 - 150 * (abs(x) / 640) ** 2 + 60 * (q % 2)); L = 150 + 60 * (q % 3) + 620 * (abs(x) / 640) ** 1.6; n = int(L / 30); w.part = "flame"
        rd(w, [b + Y * 30 * k + X * 24 * math.sin(0.7 * k + q) for k in range(n)], 78, 60, 31, lambda k, *_: W.BLUE if k == 0 else FLAME, normal=Z, taper=lambda t: (0.6 + 1.0 * math.sin(math.pi * min(1, 0.25 + 0.5 * t))) * (1.05 - t))
    b = at(-290, -690, 690); h, s = man_(w, b, 230, W.unit(at(0.3, 0.3, -0.9)), HOUSE, PARROT, "man"); b = at(-10, -690, 720); h, s = man_(w, b, 150, W.unit(at(0.2, 0.3, -0.9)), FLAME, PARROT, "boy")


def build(w):
    parrot(w)
    house(w)
    B.first(w, "eye", "beak", "jaw", "tongue", "head", "foot", "wing", "parrot", "tail", "manface", "boyface", "flame", "pane", "man", "boy", "roof", "wall", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, 900, 1240).tolist(), "target": at(-60, 760, 280).tolist(), "fov": 80},
    "lawn": {"pos": at(-260, -380, 1200).tolist(), "target": at(-140, -600, 660).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Flittermouse", "Space"))]
HIVES = []
