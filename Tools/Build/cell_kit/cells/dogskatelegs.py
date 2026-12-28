"""A bulldog on a skateboard going under everybody's legs, and the core's under it.

He's got his tongue out. It's all in the front end.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dogskatelegs"
SEED = 1827
NAME = "He Does His Own Steering"
DESCRIPTION = "There's a bulldog in Peru and they've got him a skateboard. And bulldogs don't go far, as a rule, they do the end of the road and have a sit down. But he's got on it, and he's pushed off with his back foot, and he's away. He leans. And they wanted to put him in the record book, so they've got thirty people stood in a line with their legs apart. And he's looked at it. And he's gone through the lot. And he's steering. You want to see his face, he's got his cheeks blowing back. And the thirtieth one was a policeman. And he's come out the other end and he's not stopped, he's gone on down to the front and had a look at the sea. And he had a paddle. And he came back the same way, and some of them were still stood there. He did them again."
SUBJECT = "Otto, a skateboarding bulldog going through a human tunnel of legs in Lima"
PARTS = {"nucleus": "Andtheyreoff", "membrane": "Justtheonebiscuit", "cytoplasm": ("Spark", "even"), "sky": "Weleftonmonday"}
ORIGIN = {
    "maker": "a living bulldog who leans",
    "today": "thirty people with their legs apart",
    "needs": "a square in Lima, near the sea",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CROWD, BOARD, BULLDOG = W.TEAMS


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


def bulldog(w):
    P = curve([at(-560, 360, 40), at(-430, 560, 40), at(-110, 640, 40), at(210, 640, 50), at(440, 560, 70)], 560, 950, 18); tube_(w, P, [(0, 128), (0.3, 176), (0.6, 172), (1, 220)], "body", 40, 17, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % 17 < 1 else BULLDOG, Z)
    c = at(560, 590, 290); f = W.unit(at(0.46, -0.14, 0.88)); s, u = hd(w, c, f, (214, 176, 158), 330, (38, 26, 38), lambda i, d: W.BLUE if abs(d[0]) < 0.16 and d[1] > 0.1 else BULLDOG)
    for m in (-1, 1):
        eye_(w, c + s * m * 104 + u * 62 + f * 122, W.unit(f + s * m * 0.4), u, 56, CROWD)
        lump(w, c + s * m * 96 - u * 74 + f * 140, s, u, f, (96, 82, 66), 56, 34, lambda i, d: W.BLUE if i % 9 == 0 else BULLDOG, "jowl", 28)       # his cheeks blowing back
        w.part = "ear"; rd(w, [c + s * m * (150 + 26 * k) + u * (134 + 5 * k) - f * (20 + 18 * k) for k in range(5)], 62, 34, 28, lambda k, *_: W.BLUE if k == 4 else BULLDOG, normal=f, taper=lambda t: 1.1 - 0.6 * t)
    lump(w, c + u * 6 + f * 176, s, u, f, (50, 34, 30), 18, 28, lambda i, d: CROWD, "nose", 34)
    for k in range(6):
        w.part = "tongue"; w.plate(c + f * (206 - 3 * k) - u * (96 + 30 * k) + s * 7 * k, W.unit(f + u * 0.1), u, (62 - 4 * k, 46, 28), BOARD)
    for i in (-1, 1):
        w.part = "tooth"; w.plate(c + f * 208 - u * 50 + s * 62 * i, f, u, (26, 40, 36), W.BLUE)
    for x, z, V in ((380, 180, (430, 420)), (330, -110, (380, 400)), (-470, -120, (-520, 420))):
        L = curve([at(x, 420, z), at(V[0] + 40, 80, z), at(V[1] + 10, -260, z), at(V[1], -520, z)] if x > 0 else [at(x, 330, z), at(-640, 80, z), at(-560, -200, z), at(-440, -520, z)], 480, 960, 20); tube_(w, L, [(0, 110), (0.5, 76), (1, 64)], "leg", 33, 21, lambda t, a, i, q: BULLDOG, Z); lump(w, L[-1] + at(26, -26, 6), X, Y, Z, (92, 42, 64), 34, 32, lambda i, d: W.BLUE if d[0] > 0.65 else BULLDOG, "paw", 26)
    L = curve([at(-500, 330, 180), at(-720, 120, 220), at(-800, -200, 230), at(-880, -500, 230)], 480, 1090, 20); tube_(w, L, [(0, 124), (0.5, 72), (1, 56)], "leg", 33, 21, lambda t, a, i, q: BULLDOG, Z); lump(w, L[-1] + at(-6, -30, 6), X, Y, Z, (80, 42, 60), 28, 32, lambda i, d: W.BLUE if d[0] > 0.65 else BULLDOG, "paw", 26)


def board(w):
    for i in range(23):
        t = -1 + i / 11; x = 40 + 640 * t; y = -640 + 120 * max(0, abs(t) - 0.72) ** 1.1 * 3
        for j in range(5):
            wd = 1 - 0.35 * max(0, abs(t) - 0.75) * 3; w.part = "deck"; w.plate(at(x, y, 40 + 74 * (j - 2) * wd), W.unit(at(-0.9 * math.copysign(max(0, abs(t) - 0.72) * 3, t), 1, 0)), X, (70 * wd, 40, 54), W.BLUE if (i + j) % 7 == 0 else BOARD)
    for x in (-380, 460):
        for z in (-130, 210):
            for j in range(2):
                for i in range(12):
                    a = i / 12 * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "wheel"; w.plate(at(x, -756, z + 40 * j) + o * 66, W.unit(o), Z, (31, 40, 37), W.BLUE if i % 4 == 0 else BOARD)


def crowd(w):                                                              # everybody's legs
    for q, (x, z) in enumerate(((-760, -330), (-330, -480), (120, -520), (560, -430), (900, -200))):
        k = 1.0; w.part = "legs"
        for m in (-1, 1):
            V = curve([at(x + 30 * m, 420, z), at(x + 90 * m, 0, z), at(x + 130 * m, -700, z)], 500, 1090, 46); rd(w, V, 82, 40, 43, lambda i, *_, q=q: W.BLUE if i % 6 == 5 else CROWD, normal=Z)
        for j in range(6):
            for i in range(4):
                p = at(x + 62 * (i - 1.5), 450 + 62 * j, z)
                if 560 < np.linalg.norm(p) < 1090:
                    w.part = "coat"; w.plate(p, Z, Y, (58, 36, 58), W.BLUE if j == 5 else CROWD)
    for j in range(5):
        r = 560 + 116 * j; n = int(math.tau * r / 110)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r - Y * 850; w.part = "ground"
            if np.linalg.norm(p) < 1112:
                w.plate(p, Y, o, (math.tau * r / n * 0.88, 16, 102), W.BLUE if i % 5 == 0 else CROWD)
    for q in range(9):                                                     # he's away
        w.part = "whoosh"; rd(w, [at(-900 - 0 * k + 46 * k, 760 - 150 * q - 0 * k, 420 - 20 * abs(q - 4)) for k in range(5 + q % 3)], 17, 34, 44, BOARD, normal=Z)


def build(w):
    bulldog(w)
    board(w)
    crowd(w)
    B.first(w, "tongue", "tooth", "eye", "nose", "jowl", "ear", "head", "paw", "leg", "body", "wheel", "deck", "whoosh", "legs", "coat", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(560, 640, 1260).tolist(), "target": at(360, 420, 180).tolist(), "fov": 78},
    "wheels": {"pos": at(-420, -560, 1080).tolist(), "target": at(-100, -480, 60).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BarrelCactus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Swallow", "Time"), ("Macaw", "Charge"), ("Mouse", "Space"))]
HIVES = []
