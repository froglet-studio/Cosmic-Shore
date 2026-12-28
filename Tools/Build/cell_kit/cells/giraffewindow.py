"""Two giraffes with their heads in at the breakfast room windows, one from each side, and the core on the table.

They have the toast. You can have the egg.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "giraffewindow"
SEED = 1615
NAME = "Somebody Has Had the Toast"
DESCRIPTION = "It's a big old house with ivy on. You've come down, you've got your cardigan on, there's marmalade. And the window's open. And there's a head comes in. It isn't like a head on television, it's as long as your arm, it's got eyelashes. It comes straight past you. It's got a tongue about a foot and a half long and it's blue and it goes round the toast rack. And then there's one comes in the other window, on the other side. So they're both of them there over the marmalade, they're looking at each other. Nobody's saying anything. There's a lady from Norwich and she's still got hold of her spoon. They've got twelve of them live here, they only come for breakfast, they're off by nine. They're very polite, really. They don't touch the bacon. And then they go, they go backwards, one of them knocks its horns on the top of the window. It does that every morning. And there's a bit of dribble on the butter, and you've got something to tell people."
SUBJECT = "Two living Rothschild's giraffes putting their heads through the breakfast room windows of a manor hotel in Nairobi."
PARTS = {"nucleus": "Shehasawarmheart", "membrane": "Setittofour", "cytoplasm": ("Grain", "even"), "sky": "Loweryet"}
ORIGIN = {
    "maker": "living giraffes, and a toast rack",
    "today": "a lady from Norwich",
    "needs": "a breakfast room in Nairobi, at ten to eight",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HOUSE, TABLE, GIRAFFE = W.TEAMS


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


def giraffe(w, m, dy):
    look = lambda t, f, i, q: W.BLUE if i % 4 == 3 or q % 4 == (i // 4) % 4 else GIRAFFE
    P = curve([at(1010 * m, -160 + dy, -40), at(930 * m, 220 + dy, 0), at(790 * m, 530 + dy, 60), at(560 * m, 710 + dy, 130)], 700, 1060, 24); tube_(w, P, [(0, 150), (0.5, 112), (1, 92)], "neck", 44, 14, look, Z)
    c = at(490 * m, 710 + dy, 190); f = W.unit(at(-0.78 * m, -0.52, 0.36)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"
    for i in range(15):                                                    # as long as your arm
        t = i / 14; R = 106 - 56 * min(1, t * 1.3) + 22 * max(0, t - 0.75) * 4
        for j in range(13):
            b = j / 13 * math.tau; o = u * math.cos(b) + s * math.sin(b) * 0.86; p = c + f * (25 * i - 60) + o * R
            if 480 < np.linalg.norm(p) < 1122:
                w.plate(p, o, f, (math.tau * R / 13 * 0.84, 12, 22), W.BLUE if (i > 11 or (i + 2 * j) % 9 == 0) else GIRAFFE)
    for g in (-1, 1):
        eye_(w, c + f * 30 + s * g * 92 + u * 34, W.unit(s * g + u * 0.35), f, 50, TABLE); w.part = "horn"; rd(w, [hold(c - f * (40 + 6 * i) + s * g * 34 + u * (98 + 24 * i), 500, 1118) for i in range(4)], 28, 28, 24, lambda i, *_: TABLE if i == 3 else GIRAFFE); w.part = "ear"; rd(w, [c - f * (56 + 9 * i) + s * g * (86 + 27 * i) + u * (52 + 6 * i) for i in range(5)], 56, 18, 27, lambda i, *_: W.BLUE if i == 2 else GIRAFFE, normal=u, taper=lambda t: 0.8 + 0.7 * math.sin(math.pi * t) - 0.2 * t); w.part = "nostril"; w.plate(c + f * 282 + s * g * 34 + u * 50, W.unit(u + s * g * 0.6), f, (20, 16, 30), TABLE)
    w.part = "tongue"; rd(w, [c + f * (300 + 20 * i) - u * (18 + 3 * i * i) for i in range(6)], 34, 16, 25, TABLE)


def room_(w):
    for m in (-1, 1):                                                      # and the window's open
        for x, y0, y1 in ((730, -330, -330), (730, 0, 0)):
            pass
        for z in (-210, 270):
            w.part = "frame"; rd(w, [at(m * 800, -420 + 60 * i, z) for i in range(9)], 48, 60, 56, lambda i, *_: W.BLUE if i % 4 == 0 else HOUSE)
        for k in range(9):
            w.part = "frame"; p = at(m * 800, -440, -210 + 60 * k); w.plate(p, Y, Z, (100, 26, 56), W.BLUE if k % 3 == 0 else HOUSE)
        for i in range(5):
            for k in range(9):
                p = at(m * 830, -500 - 62 * i, -210 + 60 * k); w.part = "wall"
                if np.linalg.norm(p) < 1112:
                    w.plate(p, X * m, Y, (55, 16, 57), W.BLUE if (i + k) % 5 == 0 else HOUSE)
    for i in range(-14, 15):
        x = 62 * i; y = 900 - 0.00022 * x * x; p = at(x, y, -60); w.part = "beam"
        if np.linalg.norm(p) < 1116:
            w.plate(p, W.unit(Y + X * 0.00044 * x), Z, (58, 13, 190), W.BLUE if i % 5 == 0 else HOUSE)
    for j, r in enumerate((90, 165, 240, 315, 390, 465, 540, 615)):        # the table, and there's marmalade
        n = int(math.tau * r / 66)
        for i in range(n):
            a = i / n * math.tau; w.part = "table"; w.plate(at(r * math.cos(a), -500, 90 + r * math.sin(a) * 0.86), Y, at(math.cos(a), 0, math.sin(a)), (math.tau * r / n * 0.9, 26, 66), W.BLUE if (i + j) % 2 else TABLE)
    for i in range(52):
        a = i / 52 * math.tau; w.part = "cloth"; w.plate(at(655 * math.cos(a), -560, 90 + 565 * math.sin(a)), W.unit(at(math.cos(a), 0.1, math.sin(a))), Y, (66, 26, 104), W.BLUE if i % 3 == 0 else TABLE)
    for q in range(5):                                                     # a toast rack
        w.part = "toast"; w.plate(at(250 + 0 * q, -420, 330 + 40 * q), W.unit(Z + Y * 0.1), Y, (110, 22, 110), GIRAFFE)
    for q, (x, z) in enumerate(((-230, 440), (-20, 520), (-420, 260), (440, 180))):
        w.part = "cup"
        for j in range(3):
            for i in range(10):
                a = i / 10 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.plate(at(x, -466 + 28 * j, z) + o * (38 + 6 * j), o, Y, (24, 14, 25), W.BLUE if j == 2 else HOUSE)
        disc_(w, at(x, -486, z), Y, 74, W.BLUE, "plate", 11, 10)
    b = at(-120, -930, 690) if False else at(-560, -760, 520); h, s = man_(w, b, 300, W.unit(at(0.6, 0.5, 0.6)), HOUSE, GIRAFFE, "lady"); w.part = "spoon"; w.rod([h + at(90 + 14 * i, -30 + 14 * i, 50) for i in range(6)], 14, 14, 19, W.BLUE); w.plate(h + at(180, 64, 50), Z, X, (40, 16, 30), W.BLUE)


def build(w):
    giraffe(w, 1, 0)
    giraffe(w, -1, 60)
    room_(w)
    B.first(w, "eye", "nostril", "tongue", "horn", "ear", "head", "toast", "cup", "plate", "neck", "ladyface", "spoon", "lady", "frame", "beam", "table", "cloth", "wall")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(420, 560, 1120).tolist(), "target": at(420, 560, 200).tolist(), "fov": 80},
    "table": {"pos": at(0, -60, 1140).tolist(), "target": at(0, -440, 240).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Butterfly", "Time"), ("Mouse", "Charge"), ("Swallow", "Space"))]
HIVES = []
