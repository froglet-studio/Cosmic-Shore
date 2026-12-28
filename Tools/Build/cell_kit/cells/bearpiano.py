"""A bear sat behind the core playing the piano, with the keys going round in front of it.

It did it twice and then it went home.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bearpiano"
SEED = 1862
NAME = "You Can Tell Nobody Taught It"
DESCRIPTION = "There's a woman in Colorado, she's got back to her house and there's all flour on the floor. And there's a window out. So she's rung them up. And they've had a look at the camera. And it's come in at four in the morning. It's a bear. It's had what's in the fridge. It's had a bag of icing sugar. And then it's gone in the front room, and there's a piano. And it's stood there. And it's put one foot on it. And it's gone, bong. And it's had a look round. And it's put the other one on. And you can hear it on the film, it goes on for a bit. It's not bad. It's not anything. But you can tell it's thinking about it. And then it's stopped, and it's waited. Like you would. And there's nobody. So it's gone back out the same window. And she's had it tuned, and the man said, what have you been doing to this. And she said there'd been a bear. He said it's the bottom end, mostly."
SUBJECT = "bear that broke into a house in Colorado at night and played the piano, caught on camera"
PARTS = {"nucleus": "Fromthetop", "membrane": "Onemorechapter", "cytoplasm": ("Spark", "even"), "sky": "Everyothersunday"}
ORIGIN = {
    "maker": "a living bear who put one foot on it",
    "today": "a woman who has had to have it tuned",
    "needs": "a front room in Colorado, at four in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PIANO, ROOM, BEAR = W.TEAMS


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


def slab(w, tag, c, a, b, na, nb, ph, look, th=22):
    """a flat piece, na by nb plates, a and b its two edges"""
    A, C = W.unit(a), W.unit(b); la, lb = np.linalg.norm(a) / na, np.linalg.norm(b) / nb; n = np.cross(A, C)
    for i in range(na):
        for j in range(nb):
            p = c + A * la * (i + 0.5 - na / 2) + C * lb * (j + 0.5 - nb / 2); w.part = tag
            if ph(p) and 500 < np.linalg.norm(p) < 1104:
                w.plate(p, n, C, (la * 0.92, th, lb * 0.92), look(i, j))


ANY = lambda p: True

def lump(w, c, s, u, f, R, n, k, look, tag, th=24):
    w.part = tag; ball(w, c, (s, u, f), R, n, (k, th, k), look)



def bear(w):
    lump(w, at(0, 250, -470), X, Y, Z, (420, 440, 230), 460, 50, lambda i, d: W.BLUE if i % 10 == 0 else BEAR, "body", 24)
    c = at(20, 720, -10); f = W.unit(at(0.16, -0.44, 0.88)); s, u = hd(w, c, f, (214, 196, 196), 380, (36, 25, 36), lambda i, d: BEAR)
    for g in range(4):
        R = 92 - 8 * g
        for i in range(11):
            a = i / 11 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "muzzle"; w.plate(c + f * (186 + 29 * g) - u * (44 + 4 * g) + o * R, o, f, (math.tau * R / 11 * 0.88, 28, 27), W.BLUE)
    lump(w, c + f * 312 - u * 30, s, u, f, (50, 36, 32), 14, 28, lambda i, d: PIANO, "nose", 30)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 34 + f * 176, W.unit(f + s * m * 0.4), u, 50, PIANO)
        o = c + s * m * 168 + u * 140 - f * 10
        for i in range(14):
            a = i / 14 * math.tau; w.part = "ear"; w.plate(o + s * 62 * math.cos(a) + u * 62 * math.sin(a), f, s * math.cos(a) + u * math.sin(a), (26, 44, 44), BEAR)
        w.part = "ear"; w.plate(o + f * 4, f, u, (62, 34, 62), W.BLUE)
        A = curve([at(380 * m, 430, -260), at(600 * m, 330, 40), at(620 * m, 20, 320), at(440 * m, -190, 560)], 520, 1000, 19); tube_(w, A, [(0, 152), (0.5, 122), (1, 104)], "arm", 37, 10, lambda t, a, i, q: W.BLUE if i % 7 == 6 else BEAR, Z)
        for g in range(5):
            v = W.unit(at(-0.16 * m + 0.20 * (g - 2), -0.72, 0.66)); w.part = "claw"; rd(w, [A[-1] + X * 38 * (g - 2) + v * (92 + 28 * k) for k in range(3)], 28, 42, 27, W.BLUE)


def piano(w):
    n = 43                                                                 # the keys go round in front
    for i in range(n):
        a = math.radians(12 + 156 * i / (n - 1)); o = X * math.cos(a) + Z * math.sin(a); t = W.unit(np.cross(Y, o))
        w.part = "key"; dip = 34 if i in (10, 11, 12, 30, 31, 32) else 0; w.plate(o * 660 - Y * (440 + dip), Y, o, (math.tau * 660 * 156 / 360 / n * 0.72, 34, 256), W.BLUE)
        if i % 7 not in (2, 6):
            b = math.radians(12 + 156 * (i + 0.5) / (n - 1)); q = X * math.cos(b) + Z * math.sin(b); w.part = "sharp"
            for k in range(3):
                w.plate(q * (560 + 60 * k) - Y * 380, Y, q, (36, 56, 58), PIANO)
        for j in range(5):                                                 # and the front of it
            w.part = "front"; w.plate(o * (800 - 8 * j) - Y * (500 + 68 * j), o, Y, (math.tau * 800 * 156 / 360 / n * 0.9, 30, 62), PIANO)
    for m in (-1, 1):
        for j in range(11):
            for k in range(6):
                w.part = "cheek"; p = at((770 + 6 * k) * m, -700 + 68 * j, -180 + 68 * k)
                if 500 < np.linalg.norm(p) < 1090:
                    w.plate(p, X * m, Y, (62, 40, 62), W.BLUE if j == 10 else PIANO)


def house(w):
    for i in range(-6, 7):                                                 # there's a window out
        for j in range(-3, 9):
            p = at(150 * i, 120 * j, -760 + 0.0002 * (150 * i) ** 2); w.part = "wall"
            if 520 < np.linalg.norm(p) < 1085 and not (2 <= i <= 4 and 2 <= j <= 5):
                w.plate(p, Z, Y, (140, 24, 112), W.BLUE if (i * 3 + j) % 7 == 0 else ROOM)
    for q in range(4):
        a = q / 4 * math.tau; w.part = "frame"; o = X * math.cos(a) + Y * math.sin(a); t = X * math.sin(a) - Y * math.cos(a); c = at(450, 420, -690); rd(w, [p for p in (c + o * 240 + t * 60 * k for k in range(-4, 5)) if np.linalg.norm(p) < 1090], 44, 44, 56, W.BLUE)
    for j in range(5):
        r = 330 + 150 * j; n = int(math.tau * r / 130)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r - Y * 840; w.part = "floor"
            if np.linalg.norm(p) < 1090:
                w.plate(p, Y, o, (math.tau * r / n * 0.9, 24, 140), W.BLUE if (i + j) % 4 == 0 else ROOM)
    for q in range(3):                                                     # it's had a bag of icing sugar
        c = at(-880 + 60 * q, -330 + 30 * q, 380 - 200 * q); lump(w, c, X, Y, Z, (70, 84, 60), 40, 34, lambda i, d: W.BLUE if i % 3 == 0 else ROOM, "bag", 30)


def build(w):
    bear(w)
    piano(w)
    house(w)
    B.first(w, "nose", "eye", "muzzle", "ear", "head", "claw", "arm", "body", "sharp", "key", "front", "cheek", "bag", "frame", "wall", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(260, 760, 1300).tolist(), "target": at(40, 560, 60).tolist(), "fov": 74},
    "keys": {"pos": at(-360, 180, 1300).tolist(), "target": at(-120, -380, 460).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Mouse", "Time"), ("Moth", "Charge"), ("Raccoon", "Space"))]
HIVES = []
