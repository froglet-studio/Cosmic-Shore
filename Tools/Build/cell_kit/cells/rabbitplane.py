"""A rabbit the size of a small child in the window seat, and the core's the window.

It's got its belt on.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "rabbitplane"
SEED = 1826
NAME = "It Has Been Offered the Chicken or the Pasta"
DESCRIPTION = "There's a rabbit and it's four foot long. They breed them. And it's a champion and it's got to go to a show, and they've bought it a seat. It's by the window. And they've put the belt on it, they had to go round twice. And the feller next to it's a salesman, and he's got on and he's said good morning, and then he's had another look. And it's sat there with its ears folded over because of the lockers. And they've come round with the trolley. And she's said chicken or pasta, and she's got half way through it and she's stopped. And it had both the salads. And there was a bit of a bump over Belgium and the feller grabbed hold of the arm, and he'd got hold of its foot. And it let him. It's a lucky one. And he's kept hold of it all the way down."
SUBJECT = "a Flemish giant rabbit in a window seat on an aeroplane"
PARTS = {"nucleus": "Turbine", "membrane": "Onemorespoonful", "cytoplasm": ("Splinter", "even"), "sky": "Didntfeelathing"}
ORIGIN = {
    "maker": "a living rabbit who's four foot long",
    "today": "a salesman who had another look",
    "needs": "row fourteen, over Belgium",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PLANE, SEAT, RABBIT = W.TEAMS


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


def rabbit(w):
    for m in (-1, 1):
        S = curve([at(100 * m, 600, 120), at(400 * m, 530, 120), at(640 * m, 250, 120), at(690 * m, -110, 130), at(560 * m, -430, 150), at(330 * m, -590, 180)], 560, 900, 20); tube_(w, S, [(0, 116), (0.4, 158), (0.8, 184), (1, 130)], "body", 40, 16, lambda t, a, i, q: W.BLUE if (5 * i + 3 * q) % 23 == 0 else RABBIT, Z)
        A = curve([at(420 * m, 420, 300), at(400 * m, 240, 440), at(260 * m, 200, 500)], 530, 900, 20); tube_(w, A, [(0, 70), (1, 52)], "arm", 30, 22, lambda t, a, i, q: RABBIT, Z)
        L = curve([at(400 * m, -560, 260), at(330 * m, -540, 460), at(300 * m, -500, 640)], 560, 960, 22); tube_(w, L, [(0, 116), (1, 84)], "foot", 34, 22, lambda t, a, i, q: RABBIT, Y); lump(w, at(295 * m, -470, 690), X, Y, Z, (96, 122, 48), 44, 34, lambda i, d: W.BLUE if d[1] < 0.5 and abs(d[0]) < 0.6 else RABBIT, "foot", 26)
    c = at(0, 700, 270); f = W.unit(at(0.10, -0.34, 0.93)); s, u = hd(w, c, f, (168, 162, 150), 290, (34, 24, 34), lambda i, d: W.BLUE if abs(d[0]) < 0.12 and d[1] > 0 else RABBIT)
    for m in (-1, 1):
        eye_(w, c + s * m * 104 + u * 40 + f * 96, W.unit(f + s * m * 0.8), u, 66, PLANE)
        lump(w, c + s * m * 50 - u * 50 + f * 142, s, u, f, (62, 50, 44), 28, 30, lambda i, d: W.BLUE, "cheek", 26)
        E = [c + u * 150 + s * m * 60 - f * 30, c + u * 270 + s * m * 110 - f * 40, c + u * 300 + s * m * 270 - f * 30, c + u * 190 + s * m * 400 - f * 10, c + u * 20 + s * m * 440 + f * 10]      # because of the lockers
        w.part = "ear"; V = W.resample(np.array(curve(E, 480, 1100, 24)), 28) if False else curve(E, 480, 1100, 28)
        for k in range(1, len(V) - 1):
            d = W.unit(V[k + 1] - V[k - 1]); e = W.unit(np.cross(d, f)); t = k / len(V); wd = 54 * math.sin(math.pi * (0.14 + 0.80 * t)) + 12
            for j in (-1, 0, 1):
                w.plate(V[k] + e * wd * j * 0.86, f, d, (wd * 0.80, 32, 25), W.BLUE if j == 0 and 0.15 < t < 0.9 else RABBIT)
        for g in range(3):
            d = W.unit(s * m + u * (0.2 - 0.2 * g)); w.part = "whisker"; rd(w, [c + s * m * 104 - u * (30 + 14 * g) + f * 160 + d * (12 + 26 * k) for k in range(6)], 13, 20, 26, W.BLUE)
    w.part = "nose"; w.plate(c - u * 8 + f * 176, f, u, (44, 50, 30), PLANE)
    for i in (-1, 1):
        w.part = "tooth"; w.plate(c + s * 13 * i - u * 118 + f * 150, f, u, (22, 40, 48), W.BLUE)


def belt(w):                                                               # they had to go round twice
    for y in (-330, -400):
        P = [at(760 * math.sin(a), y - 40 * math.cos(a), 130 + 470 * math.cos(a)) for a in np.linspace(-1.55, 1.55, 47)]; w.part = "belt"; rd(w, P, 54, 48, 42, lambda k, *_: W.BLUE if k % 6 == 0 else SEAT, normal=Y)
    for i in range(5):
        for j in range(4):
            w.part = "buckle"; w.plate(at(-80 + 40 * i, -425 + 36 * j, 650), Z, Y, (37, 50, 33), W.BLUE if i in (0, 4) or j in (0, 3) else PLANE)


def cabin(w):
    for j in range(9):                                                     # the seat's behind it
        for i in range(13):
            p = at(-540 + 90 * i, -560 + 120 * j, -330 - 14 * j)
            if np.linalg.norm(p) > 500 and np.linalg.norm(p) < 1100 and not (abs(p[0]) < 330 and abs(p[1]) < 330):
                w.part = "seat"; w.plate(p, Z, Y, (84, 26, 112), W.BLUE if i in (0, 12) else SEAT)
    for m in (-1, 1):
        w.part = "armrest"; rd(w, [at(860 * m, -210, -230 + 48 * k) for k in range(15)], 92, 60, 45, lambda k, *_: W.BLUE if k == 14 else PLANE, normal=Y); rd(w, [at(860 * m, -270 - 48 * k, -60) for k in range(9)], 80, 50, 44, PLANE, normal=X)
    for j in range(6):
        for i in range(15):
            p = at(-1000 + 143 * i, -760 - 6 * (j % 2), -480 + 190 * j)
            if np.linalg.norm(p) < 1110:
                w.part = "floor"; w.plate(p, Y, X, (176, 14, 134), W.BLUE if i in (4, 10) else PLANE)
    for m in (-1, 1):                                                      # and the lockers
        for i in range(8):
            for j in range(3):
                w.part = "locker"; p = at(m * (620 + 110 * j), 830 - 140 * j, -420 + 122 * i)
                if np.linalg.norm(p) < 1105:
                    w.plate(p, W.unit(at(m * 0.75, 0.66, 0)), Z, (164, 22, 114), W.BLUE if j == 0 or i % 3 == 0 else PLANE)
    e = at(-880, 0, 0)
    man_(w, at(-830, -700, 430), 330, W.unit(at(0.55, 0.05, 0.75)), PLANE, SEAT, "salesman")


def build(w):
    rabbit(w)
    belt(w)
    cabin(w)
    B.first(w, "eye", "nose", "tooth", "cheek", "whisker", "ear", "head", "buckle", "belt", "foot", "arm", "body", "salesmanface", "salesman", "armrest", "seat", "locker", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(180, 760, 1260).tolist(), "target": at(20, 560, 200).tolist(), "fov": 78},
    "belt": {"pos": at(-420, -260, 1160).tolist(), "target": at(-60, -380, 200).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Swallow", "Time"), ("Mouse", "Charge"), ("Gull", "Space"))]
HIVES = []
