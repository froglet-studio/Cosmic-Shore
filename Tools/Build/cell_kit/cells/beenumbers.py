"""Six bees going round the core with their numbers on their backs.

Somebody's glued them on with a cocktail stick.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "beenumbers"
SEED = 1818
NAME = "Forty-Seven Has Been in the Pub"
DESCRIPTION = "There's a professor and he wanted to know what bees do all day. And they all look the same. So he's got some little discs, they've got numbers on, one to ninety-nine, and he's glued one on each bee with a cocktail stick. And he's sat by the hive with a flask and he's wrote it all down. And you think of bees as busy. It turned out most of them were stood about. There's a few doing all the work, and there's one lot just walk round looking at other bees. And forty-seven went out at nine in the morning and never came back till six, and he'd not brought anything. And twelve did fifty trips. And you could see her looking at him. And the thing is, he can't un-know it. He goes past them in the garden and he says, morning, twelve. And she's got enough on, she doesn't stop."
SUBJECT = "honeybees with number tags glued on their backs by a scientist"
PARTS = {"nucleus": "Andtheyreoff", "membrane": "Idontknowhowitstaysup", "cytoplasm": ("Pappus", "even"), "sky": "Dontreaditout"}
ORIGIN = {
    "maker": "living bees who thought nobody was counting",
    "today": "a professor with a flask and some glue",
    "needs": "a hive, from about nine in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
COMB, NUMBERS, BEE = W.TEAMS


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

FONT = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "4": "101101111001001", "7": "111001010010010", "3": "111001111001111", "8": "111101111101111", "9": "111101111001111", "6": "111100111101111", "5": "111100111001111"}
NUMS = ("47", "12", "80", "3", "61", "29")


def lump(w, c, s, u, f, R, n, k, look, tag, th=24):
    w.part = tag; ball(w, c, (s, u, f), R, n, (k, th, k), look)


def bee(w, q, num):
    a = q / len(NUMS) * math.tau + 0.52; o = at(math.cos(a), math.sin(a), 0); d = at(-math.sin(a), math.cos(a), 0); r = 775; c = o * r + Z * (60 + 40 * (-1) ** q)
    busy = num != "47"
    if not busy:
        d = W.unit(d * 0.85 + o * 0.5)                                      # and he'd not brought anything
    s = np.cross(d, Z)
    for j in range(9):                                                     # the back end, in hoops
        t = j / 8; R = 146 * math.sin(math.pi * (0.24 + 0.70 * t)) + 10; n = max(6, int(math.tau * R / 38)); p = c - d * (60 + 35 * j) - Z * 18 * t
        for i in range(n):
            g = i / n * math.tau; v = s * math.cos(g) + Z * math.sin(g); w.part = "tail"; w.plate(p + v * R, v, d, (math.tau * R / n * 0.88, 16, 31), W.BLUE if j % 3 == 1 else BEE)
    w.part = "chest"; ball(w, c + d * 60, (s, Z, d), (122, 104, 112), 110, (38, 18, 38), lambda i, e: BEE)
    w.part = "head"; ball(w, c + d * 236, (s, Z, d), (92, 78, 68), 64, (33, 20, 33), lambda i, e: W.BLUE if abs(e[0]) > 0.72 else BEE)
    for m in (-1, 1):
        w.part = "feeler"; rd(w, [c + d * (296 + 28 * k) + s * m * (28 + 20 * k) + Z * 12 for k in range(4)], 20, 26, 28, BEE, normal=Z)
        for g, (L, sw) in enumerate(((7, -0.45), (5, -1.1))):
            e = W.unit(s * m + d * sw); w.part = "wing"; rd(w, [c + d * (70 - 80 * g) + e * (118 + 34 * k) + Z * 62 for k in range(L)], 104 - 20 * g, 12, 31, lambda k, *_, L=L: W.BLUE if k == L - 1 else COMB, taper=lambda t: 0.6 + 0.7 * math.sin(math.pi * min(1, t * 0.8 + 0.15)), normal=Z)
        for g in range(3):
            e = W.unit(s * m + d * (0.7 - 0.7 * g)); w.part = "leg"; rd(w, [c + d * (96 - 60 * g) + e * (124 + 30 * k) - Z * (40 + 12 * k) for k in range(4)], 24, 24, 28, BEE, normal=Z)
        if busy and q % 3:
            w.part = "load"; lump(w, c - d * 90 + s * m * 176 - Z * 40, s, Z, d, (44, 40, 44), 14, 30, lambda i, e: W.BLUE, "load")
    p = c + d * 50 + Z * 134                                                # one to ninety-nine
    for k in range(18):
        g = k / 18 * math.tau; w.part = "disc"; v = s * math.cos(g) + d * math.sin(g); w.plate(p + v * 134, Z, v, (42, 44, 32), NUMBERS)
    for i in range(-3, 4):
        for j in range(-3, 4):
            if i * i + j * j < 10.5:
                w.part = "disc"; w.plate(p + s * 33 * i + d * 33 * j, Z, d, (31, 34, 31), NUMBERS)
    L = len(num)
    for m, ch in enumerate(num):
        for b, on in enumerate(FONT[ch]):
            if on == "1":
                w.part = "digit"; w.plate(p + Z * 48 - s * ((b % 3 - 1) * 33 + (m - (L - 1) / 2) * 116) + d * (2 - b // 3) * 37, Z, d, (31, 30, 35), BEE)


def comb(w):
    for j in range(-7, 8):                                                 # the hive, behind
        for i in range(-7, 8):
            p = np.array([(i + 0.5 * (j % 2)) * 142.0, j * 123.0, -520.0]); r = np.linalg.norm(p[:2])
            if 300 < r < 940:
                p = at(p[0], p[1], -520 + 0.0002 * r * r)
                for k in range(6):
                    g = k * math.pi / 3; v = X * math.cos(g) + Y * math.sin(g); w.part = "cell"; w.plate(p + v * 60, v, Z, (58, 7, 60), W.BLUE if (i * 2 + j) % 7 == 0 else COMB)
                if (i * 5 + j * 3) % 8 == 0:
                    w.part = "cap"; w.plate(p + Z * 10, Z, Y, (84, 24, 84), NUMBERS)


def tally(w):                                                              # and he's wrote it all down
    for q in range(12):
        a = q / 12 * math.tau; o = at(math.cos(a), math.sin(a), 0); d = at(-math.sin(a), math.cos(a), 0); n = 2 + q % 4
        for k in range(n):
            w.part = "tally"; rd(w, [o * (505 + 27 * j) + d * 27 * (k - n / 2) + Z * 250 for j in range(4)], 15, 28, 25, NUMBERS, normal=Z)


def build(w):
    for q, k in enumerate(NUMS):
        bee(w, q, k)
    comb(w)
    tally(w)
    B.first(w, "digit", "disc", "head", "chest", "feeler", "tail", "load", "wing", "leg", "tally", "cap", "cell")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "number": {"pos": at(560, 420, 1180).tolist(), "target": at(480, 300, 60).tolist(), "fov": 74},
    "low": {"pos": at(-640, -420, 1080).tolist(), "target": at(-380, -240, 40).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
