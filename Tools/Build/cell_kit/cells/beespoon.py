"""A bee having a drink out of a teaspoon, with the core for the drop of sugar water.

The bus is late. Nobody on it minds.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "beespoon"
SEED = 1900
NAME = "This Bus Is Being Held to Even Out the Bees"
DESCRIPTION = "There's a man drives a bus, it's the forty-three. And he's at the stop, and there's a bee on the step. And it's not moving. It's sort of rowing. And he's put his handbrake on. He's got a flask, he has two sugars, he's got them in a twist of paper. And he's done it in the spoon with a drop of water, and he's got down on his knees, on the step. And he's held it. And everybody's come down the bus to have a look. And it's done nothing. And it's put its tongue out. It's got a long one. And you could see its back end going, like that. And there's a lady said, I've got a hospital appointment. And she said, no, leave it, let it finish. And it's had a wipe of its face. And it's gone up, and it's gone round the bus once, and it's gone out of the skylight. And they all clapped. And he wrote on the sheet, delayed, bee."
SUBJECT = "tired bumblebee drinking sugar water from a teaspoon held by a bus driver"
PARTS = {"nucleus": "Splash", "membrane": "Itisquitesafe", "cytoplasm": ("Bee", "even"), "sky": "Notinservice"}
ORIGIN = {
    "maker": "a living bee who was sort of rowing",
    "today": "a man who has two sugars",
    "needs": "the step of a bus, at the stop by the library",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DRIVER, SPOON, BEE = W.TEAMS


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



def snout_(w, c, s, u, f, R0, dR, n, a0, step, drop, look, tag="muzzle", k=12):
    for g in range(n):
        R = R0 - dR * g
        for i in range(k):
            a = i / k * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = tag; w.plate(c + f * (a0 + step * g) - u * (drop + 3 * g) + o * R, o, f, (math.tau * R / k * 0.88, 27, step * 0.92), look(g, i))


def floor_(w, y, C, tag="floor", rmax=1000, th=14, stripe=5):
    r = 330
    while r < rmax:
        n = int(math.tau * r / 116)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r + Y * y; w.part = tag
            if 520 < np.linalg.norm(p) < 1085:
                w.plate(p, Y, o, (math.tau * r / n * 0.88, th, 110), W.BLUE if (i * 3 + int(r / 118)) % (2 * stripe + 1) == 0 else C)
        r += 118

def hoop_(w, c, a, b, R, tag, wide, th, look, lo=484, hi=1090, face=None):
    """a hoop round c, in the plane of a and b"""
    n = max(8, int(math.tau * R / 62)); x = np.cross(a, b)
    for i in range(n):
        t = i / n * math.tau; o = a * math.cos(t) + b * math.sin(t); p = c + o * R; w.part = tag
        if lo < np.linalg.norm(p) < hi:
            w.plate(p, o if face is None else face, x if face is None else o, (math.tau * R / n * 0.9, th, wide), look(i))


def beast_(w, y, x0, x1, V, C, tag="body", z=0, every=17, pane=46, th=13):
    """a body standing over the core, along X"""
    P = [at(x, y + 26 * math.cos(x * 0.006), z) for x in range(x0, x1 + 1, 20)]; tube_(w, W.resample(np.array(P), 18), V, tag, pane, th, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % every == 0 else C, Z)


def post_(w, x, z, y0, y1, r0, r1, C, foot, tag="leg"):
    n = int((y0 - y1) / 30); tube_(w, W.resample(np.array([at(x, y0 - 30 * k, z) for k in range(n)]), 18), [(0, r0), (0.4, r1), (1, r1 * 1.1)], tag, 32, 15, lambda t, a, i, q: foot if t > 0.88 else W.BLUE if i % 9 == 8 else C, Z)

def patch_(w, c, a, b, n, na, nb, ph, tag, look, th=24, lo=500, hi=1088):
    """a flat of plates: c its middle, a and b along it, n out of it"""
    for i in range(na):
        for j in range(nb):
            p = c + a * (i - (na - 1) / 2) * ph + b * (j - (nb - 1) / 2) * ph; w.part = tag
            if lo < np.linalg.norm(p) < hi:
                w.plate(p, n, b, (ph * 0.92, th, ph * 0.92), look(i, j))

def bee(w):
    P = curve([at(-900, 60, 0), at(-820, 330, 0), at(-620, 560, 0), at(-330, 690, 0), at(-150, 720, 0)], 620, 1000, 18); tube_(w, P, [(0, 40), (0.3, 190), (0.7, 226), (1, 130)], "abdomen", 44, 12, lambda t, a, i, q: W.BLUE if i % 10 < 4 else BEE, Z)
    lump(w, at(60, 730, 20), X, Y, Z, (214, 196, 206), 330, 36, lambda i, d: W.BLUE if i % 9 == 0 else BEE, "thorax", 26)
    c = at(400, 640, 150); f = W.unit(at(0.50, -0.42, 0.76)); s, u = hd(w, c, f, (150, 158, 118), 240, (32, 28, 32), lambda i, d: BEE)
    for m in (-1, 1):
        lump(w, c + s * m * 122 + u * 14 + f * 44, s, u, f, (52, 104, 70), 38, 30, lambda i, d: DRIVER if i % 5 else W.BLUE, "eye", 34)
        E = [c + s * m * (36 + 20 * k) + u * (150 + 26 * k - 6 * k * k) + f * (60 + 30 * k) for k in range(6)]; w.part = "feeler"; rd(w, E, 28, 36, 36, lambda k, *_: W.BLUE if k == 2 else DRIVER)
        for g in range(2):                                                 # a wing, and the little one behind it
            v = W.unit(at(-0.80 - 0.18 * g, 0.42 - 0.30 * g, 0.46 * m)); b = at(20 - 60 * g, 860 - 60 * g, 90 * m + 20); e = W.unit(np.cross(v, Z)); L = (15, 11)[g]
            for k in range(1, L):
                wd = (2, 2)[g] if 2 < k < L - 1 else 1
                for j in range(-wd, wd + 1):
                    p = b + v * 58 * k + e * 52 * j * (0.6 + 0.5 * math.sin(math.pi * k / L)); w.part = "wing"
                    if 560 < np.linalg.norm(p) < 1092:
                        w.plate(p, W.unit(Z + Y * 0.3 * m), v, (50, 22, 54), W.BLUE if (k + abs(j)) % 3 else SPOON)
        for q, K in enumerate((([200, 600, 130], [430, 420, 330], [560, 180, 330], [590, 40, 240]), ([40, 560, 170], [110, 440, 420], [60, 160, 590], [40, 30, 580]), ([-90, 600, 150], [-300, 470, 420], [-500, 160, 420], [-480, 30, 380]))):
            L = curve([at(k[0], k[1], k[2] * m) for k in K], 520, 1040, 18); tube_(w, L, [(0, 40), (0.5, 30), (0.7, 40), (1, 22)], "leg", 26, 18, lambda t, a, i, q: W.BLUE if i % 8 == 7 else DRIVER, Z)
    T = curve([c + f * 124 - u * 90, at(440, 380, 300), at(330, 330, 280)], 480, 1000, 20); w.part = "tongue"; rd(w, T, 40, 44, 19, W.BLUE)   # it's got a long one


def spoon(w):
    for g in range(10):                                                    # he's got it in the spoon
        e = math.radians(-88 + 9.2 * g); R = 570; r = R * math.cos(e); y = R * math.sin(e) - 10; n = max(5, int(math.tau * r / 84))
        for i in range(n):
            a = (i + 0.5 * (g % 2)) / n * math.tau; o = X * math.cos(a) * 1.10 + Z * math.sin(a); p = o * r + Y * y; w.part = "bowl"; nn = W.unit(p + Y * 10)
            w.plate(p, nn, W.unit(np.cross(np.cross(nn, Y), nn)) if abs(nn @ Y) < 0.98 else X, (math.tau * r / n * 0.9, 16, 84), W.BLUE if g == 9 or (i + 2 * g) % 9 == 0 else SPOON)
    H = [at(-650 - 30 * k, -20 + 34 * math.sin(k * 0.22) - 13 * k, 120 + 34 * k) for k in range(12)]
    for j in (-1, 0, 1):
        w.part = "stalk"; rd(w, [p + Z * 40 * j for p in H], 40, 40, 44, W.BLUE if j == 0 else SPOON, normal=Y)


def bus(w):
    c = at(-820, -320, 420)                                                 # he's held it
    lump(w, c, X, Y, Z, (120, 98, 110), 74, 34, lambda i, d: DRIVER if d[1] > -0.5 else W.BLUE, "hand", 26)
    for g in range(4):
        w.part = "finger"; rd(w, [c + at(60 - 6 * k + 14 * g, 60 + 32 * k - 6 * k * k, 100 - 56 * g) for k in range(5)], 44, 42, 33, lambda k, *_: W.BLUE if k == 4 else DRIVER)
    S = curve([c - Y * 60, at(-860, -500, 330), at(-700, -760, 200)], 640, 1050, 18); tube_(w, S, [(0, 74), (1, 120)], "cuff", 38, 28, lambda t, a, i, q: W.BLUE if i in (2, 3) else DRIVER, Z)
    for g in range(3):                                                     # the step of a bus
        for i in range(-8, 9):
            for j in range(2):
                p = at(112 * i, -640 - 110 * g, -420 + 230 * g + 108 * j); w.part = "step"
                if 640 < np.linalg.norm(p) < 1085:
                    w.plate(p, Y, X, (106, 32, 100), W.BLUE if j == 1 and i % 2 else SPOON)
    for q, x in enumerate((-560, -280, 280, 560)):                          # everybody's come down the bus
        h, s = man_(w, at(x, -420, -760 + 0.0003 * x * x), 420, W.unit(at(-0.2 * np.sign(x), 0.3, 0.9)), DRIVER, BEE, "rider")


def build(w):
    bee(w)
    spoon(w)
    bus(w)
    B.first(w, "eye", "tongue", "feeler", "head", "leg", "thorax", "wing", "abdomen", "finger", "hand", "stalk", "bowl", "cuff", "riderface", "rider", "step")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 780, 1300).tolist(), "target": at(140, 600, 120).tolist(), "fov": 72},
    "hand": {"pos": at(-820, 120, 1200).tolist(), "target": at(-560, -160, 300).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Butterfly", "Time"), ("Swallow", "Charge"), ("Moth", "Space"))]
HIVES = []
