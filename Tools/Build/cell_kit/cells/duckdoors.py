"""A duck stood in the doorway of a supermarket with the core behind it, and the doors have come open.

It's stepped back. They've shut. It's stepped forward.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "duckdoors"
SEED = 1836
NAME = "It Only Came In for the Doors"
DESCRIPTION = "There's a duck goes to the big supermarket. And it isn't for bread. It comes across the car park and it stands on the mat, and the doors come open. And it's stood there. And it takes one step back, and they shut. And it's thought, right. And it's gone forward. And it's had them open and shut for twenty minutes, and there's people trying to get out with trolleys. And the manager's come down. And he's had a word with it. And it's walked in past him, and it's gone up the first aisle and down the second, and it's come out the other end through the tills. It hadn't got anything. And the girl said, have you your own bag? And it's gone round the front and it's got on the mat again. They've turned them off on a Tuesday. And it stood there, and it looked up at the little light, and it said something to it."
SUBJECT = "duck standing on the mat of a supermarket's automatic doors, opening and shutting them, with trolleys"
PARTS = {"nucleus": "Couldyougetthat", "membrane": "Geese", "cytoplasm": ("Duckling", "ripples"), "sky": "Itisntmine"}
ORIGIN = {
    "maker": "a living duck who hadn't got anything",
    "today": "a manager who had a word with it",
    "needs": "a big supermarket, on any day but a Tuesday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHOP, TROLLEY, DUCK = W.TEAMS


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


def duck(w):
    P = curve([at(-440, -560, 300), at(-250, -640, 340), at(60, -640, 350), at(300, -540, 330), at(400, -330, 300)], 520, 980, 18); tube_(w, P, [(0, 40), (0.25, 128), (0.6, 164), (1, 104)], "body", 36, 20, lambda t, a, i, q: W.BLUE if i % 5 == 2 and q % 2 else DUCK, Z)
    N = curve([at(400, -330, 300), at(470, -230, 320), at(500, -120, 340)], 520, 980, 18); tube_(w, N, [(0, 100), (0.6, 72), (0.8, 76), (1, 70)], "neck", 30, 24, lambda t, a, i, q: W.BLUE if 0.45 < t < 0.7 else DUCK, Z)
    c = at(510, -30, 380); f = W.unit(at(0.62, 0.22, 0.75)); s, u = hd(w, c, f, (108, 104, 116), 190, (30, 26, 30), lambda i, d: DUCK)
    for m in (-1, 1):
        eye_(w, c + s * m * 84 + u * 24 + f * 48, W.unit(s * m + f * 0.6), u, 50, SHOP)
    for t in (-1, 1):
        for k in range(6):
            for i in (-1, 0, 1):
                w.part = "bill"; w.plate(c + f * (122 + 25 * k) + u * (t * (13 + 1 * k) - 14) + s * i * (28 + 3 * k - (6 if k == 5 else 0)), W.unit(u * t + s * 0.25 * i), f, (28 + 2 * k, 26, 24), TROLLEY if k < 5 else W.BLUE)
    for g in range(5):
        w.part = "wing"; rd(w, [at(210 - 54 * k, -530 - 34 * g + 9 * k, 520 - 8 * g - 9 * k) for k in range(11 - g)], 32, 30, 50, lambda k, *_, g=g: W.BLUE if (k + g) % 3 == 0 else DUCK, normal=Z)
    for q in range(4):
        w.part = "tail"; d = W.unit(at(-0.75, 0.66 - 0.18 * q, 0)); rd(w, [at(-440, -530, 300) + d * 32 * k for k in range(1, 6)], 38, 32, 31, lambda k, *_: W.BLUE if k == 4 else DUCK, normal=Z)
    for x, z in ((30, 420), (190, 330)):
        for t in (-0.55, 0, 0.55):
            d = W.unit(at(math.cos(t), 0, math.sin(t))); w.part = "foot"; rd(w, [at(x, -826, z) + d * 28 * k for k in range(6)], 34, 34, 27, lambda k, *_: W.BLUE if k == 5 else TROLLEY, normal=Y)


def doors(w):                                                              # it's stood on the mat
    for m in (-1, 1):
        for i in range(5):
            for j in range(17):
                p = at(m * (520 + 84 * i), -640 + 78 * j, 0); ed0 = i in (0, 4) or j in (0, 16) or j == 8
                if 500 < np.linalg.norm(p) < 1105 and ed0:
                    w.part = "door"; w.plate(p, Z, Y, (79, 26, 73), W.BLUE if j == 8 else SHOP)
    for i in range(21):
        for j in range(3):
            p = at(-900 + 90 * i, 640 + 86 * j, 40)
            if np.linalg.norm(p) < 1105:
                w.part = "front"; w.plate(p, Z, Y, (85, 34, 81), W.BLUE if j == 0 else SHOP)
    for i in range(12):                                                    # and the little light
        a = i / 12 * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "light"; w.plate(at(0, 560, 130) + o * 46, W.unit(Z - Y * 0.5), o, (24, 60, 44), W.BLUE if i % 2 else TROLLEY)
    for i in range(9):
        for j in range(5):
            p = at(-370 + 92 * i, -880, 60 + 100 * j); w.part = "mat"
            if np.linalg.norm(p) < 1090:
                w.plate(p, Y, X, (94, 26, 86), W.BLUE if (i + j) % 2 else TROLLEY)


def shop(w):
    for m in (-1, 1):                                                      # people trying to get out
        c = at(800 * m, -430, 330)
        for y in range(4):
            r = 1 + 0.10 * y
            for i in range(20):
                t = i / 20 * 4; k = int(t); q = t - k; e = [(-1 + 2 * q, -1), (1, -1 + 2 * q), (1 - 2 * q, 1), (-1, 1 - 2 * q)][k]; n0 = [at(0, 0, -1), at(1, 0, 0), at(0, 0, 1), at(-1, 0, 0)][k]; w.part = "trolley"; w.plate(c + at(e[0] * 118 * r, 52 * y, e[1] * 150 * r), n0, Y, (44 * r, 34, 34 if y < 3 else 48), W.BLUE if y == 3 else TROLLEY)
        for x in (-90, 90):
            for z in (-110, 110):
                w.part = "trolley"; rd(w, [c + at(x, -50 - 40 * k, z) for k in range(5)], 24, 34, 38, lambda k, *_: W.BLUE if k == 4 else TROLLEY)
        man_(w, at(880 * m, -640, -160), 420, W.unit(at(-0.5 * m, 0.1, 0.85)), TROLLEY, SHOP, "folk")
    for j in range(4):
        r = 620 + 116 * j; n = int(math.tau * r / 110)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r - Y * 740; w.part = "floor"
            if np.linalg.norm(p) < 1110 and not (abs(p[0]) < 470 and 0 < p[2] < 560):
                w.plate(p, Y, o, (math.tau * r / n * 0.88, 13, 104), W.BLUE if i % 6 == 0 else SHOP)


def build(w):
    duck(w)
    doors(w)
    shop(w)
    B.first(w, "eye", "bill", "head", "neck", "foot", "wing", "tail", "body", "light", "folkface", "folk", "trolley", "mat", "door", "front", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(520, 140, 1240).tolist(), "target": at(300, -160, 240).tolist(), "fov": 76},
    "mat": {"pos": at(-420, -460, 1160).tolist(), "target": at(0, -480, 260).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Swallow", "Time"), ("Minnow", "Charge"), ("Mouse", "Space"))]
HIVES = []
