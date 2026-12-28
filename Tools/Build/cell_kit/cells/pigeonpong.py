"""Two pigeons playing ping pong, and the core's the ball.

They've not been told that it's meant to be fun.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pigeonpong"
SEED = 1677
NAME = "Whoever Gets It Past Him Gets a Bean"
DESCRIPTION = "He's at Harvard, he's a professor, and he's got some pigeons. And he thinks you could teach anybody anything if you had enough beans. So he's got a little table, it's about that long, there's no legs to stand behind so they stand on a bar. And there's a ball. And the one pecks it, and it goes, and the other one pecks it, and back it comes. And if it goes off your end then the other one gets a bean. So they're ever so keen. They're leaning right out. They've got their necks out like that, they've got one eye on it and then the other eye. They can keep it going six or seven. Somebody's filmed it. And everybody's laughing, and he's not, he's writing it down. He'd had one that could steer a bomb. He'd had them doing a figure of eight. He taught his daughter to play the piano and there wasn't a bean in it. And there's one pigeon, he's four nil up, and he's looked at the ball, and he's just eaten it."
SUBJECT = "B. F. Skinner's pigeons playing ping pong, operant conditioning"
PARTS = {"nucleus": "Hemeanttodothat", "membrane": "Veins", "cytoplasm": ("Grain", "even"), "sky": "Fifteenlove"}
ORIGIN = {
    "maker": "two living pigeons, and a great many beans",
    "today": "a professor with a pencil",
    "needs": "a room at Harvard, in 1950",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TABLE, BAT, PIGEON = W.TEAMS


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


def pigeon(w, m):
    """one end of it: a pigeon on a bar with its neck right out"""
    P = curve([at(m * 960, -210, 60), at(m * 860, -60, 130), at(m * 760, 120, 190), at(m * 680, 290, 230)], 640, 1040, 21); tube_(w, P, [(0, 86), (0.4, 182), (0.75, 172), (1, 112)], "pigeon", 40, 17, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 23 == 0 else PIGEON, Z)
    N = curve([at(m * 680, 290, 230), at(m * 650, 440, 260), at(m * 590, 540, 290)], 600, 1000, 20); tube_(w, N, [(0, 112), (1, 80)], "neck", 32, 16, lambda t, f, i, q: BAT if i % 3 == 1 else PIGEON, Z)
    c = at(m * 545, 590, 310); f = W.unit(at(-m * 0.86, -0.36, 0.34)); s, u = hd(w, c, f, (106, 104, 116), 180, (32, 18, 32), lambda i, d: W.BLUE if i % 16 == 0 else PIGEON); w.part = "beak"; w.rod([hold(c + f * (108 + 21 * i) - u * 6 * i, 500, 1100) for i in range(5)], 50, 40, 21, lambda i, *_: W.BLUE if i == 0 else BAT, taper=lambda t: 1.3 - 0.8 * t); w.part = "eye"
    for g in (-1, 1):                                                      # they've got one eye on it
        eye_(w, c + s * g * 86 + u * 24 + f * 40, W.unit(s * g + f * 0.45), u, 48, BAT)
        for j in range(5):
            for i in range(9 - j):
                w.part = "wing"; t = i / 8; p = at(m * (690 + 36 * i + 37 * j), 200 - 48 * i + 28 * j, 190 - 20 * i + g * (236 + 8 * j) * (1 - 0.22 * t)); w.plate(p, W.unit(Z * g + X * m * 0.2), W.unit(at(m * 0.6, -0.8, 0)), (38, 24, 56), W.BLUE if j in (1, 3) else PIGEON) if 500 < np.linalg.norm(p) < 1108 else None
        w.part = "leg"; rd(w, [at(m * (770 + 4 * k), -90 - 40 * k, 190 + 60 * g) for k in range(6)], 34, 34, 38, BAT)
        for q in (-1, 0, 1):
            rd(w, [at(m * (780 - 24 * k), -320, 190 + 60 * g + 14 * q * k) for k in range(4)], 24, 24, 26, W.BLUE)
    w.part = "bar"; rd(w, [at(m * 790, -352, -40 + 44 * k) for k in range(12)], 70, 66, 42, lambda k, *_: W.BLUE if k % 4 == 0 else BAT)
    for g in (-1, 1):
        rd(w, [at(m * 790, -390 - 46 * k, 190 + 240 * g) for k in range(9)], 62, 62, 45, BAT)
    for q in range(-2, 3):
        w.part = "tail"; rd(w, [at(m * (960 + 6 * k), -250 - 40 * k, 40 + 26 * q) for k in range(6)], 28, 24, 40, lambda k, *_: W.BLUE if k == 4 else PIGEON)


def table(w):
    for i in range(-8, 9):                                                 # it's about that long
        for j in range(-5, 6):
            p = at(80 * i, -500 - 0.00011 * (80 * i) ** 2, 80 * j + 60); w.part = "table"; w.plate(p, Y, X, (76, 40, 76), W.BLUE if j == 0 or abs(j) == 5 or abs(i) == 8 else TABLE)
    for j in range(-6, 7):
        for k in range(3):
            w.part = "net"; w.plate(at(0, -452 + 0 * k, 80 * j + 60) if k == 0 else at(0, -452, 80 * j + 60 + 26 * k), X, Y, (40, 52, 58), W.BLUE if k == 0 else BAT)
    for x in (-500, 500):
        for z in (-260, 380):
            w.part = "table leg"; rd(w, [at(x, -590 - 50 * k, z) for k in range(8)], 60, 60, 48, lambda k, *_: W.BLUE if k == 7 else TABLE)
    for k in range(-8, 9):                                                 # and it goes, and back it comes
        a = math.radians(90 + 9 * k); p = ring(a, 560, -60); w.part = "track"; w.plate(p, W.unit(ring(a, 1)), Z, (52, 24, 24), W.BLUE if k % 2 else TABLE)
    man_(w, at(60, 560, -430), 300, W.unit(at(-0.1, -0.35, 0.95)), TABLE, BAT, "man"); w.part = "pad"; w.plate(at(-60, 680, -300), W.unit(at(0, 0.5, 1)), Y, (110, 22, 140), W.BLUE); w.part = "bean"
    for q in range(46):
        a = q * W.GOLDEN; r = 300 + 640 * ((q * 0.7549) % 1); p = at(r * math.cos(a), -930 + 0.0 * q, r * math.sin(a) * 0.6)
        ball(w, p, (X, Y, Z), (26, 20, 20), 5, (30, 24, 30), lambda i, d: BAT) if np.linalg.norm(p) < 1070 else None
    for i in range(-10, 11):
        for j in range(-8, 9):
            p = at(84 * i, -985, 84 * j)
            if np.linalg.norm(p) < 1106:
                w.part = "floor"; w.plate(p, Y, X, (79, 24, 79), W.BLUE if (i + j) % 6 == 0 else TABLE)


def build(w):
    pigeon(w, 1)
    pigeon(w, -1)
    table(w)
    B.first(w, "eye", "beak", "head", "neck", "leg", "pigeon", "wing", "tail", "bar", "net", "manface", "pad", "man", "track", "table", "table leg", "bean", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-420, 640, 1240).tolist(), "target": at(-640, 340, 230).tolist(), "fov": 78},
    "table": {"pos": at(240, -300, 1200).tolist(), "target": at(0, -460, 100).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Beetle", "Time"), ("Mouse", "Charge"), ("Swallow", "Space"))]
HIVES = []
