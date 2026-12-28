"""A rook leaning over a litter bin with a crisp packet in its bill, and the core for the inside of the bin.

It gets a peanut for that.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "rookbin"
SEED = 1755
NAME = "It Is Mostly to Make You Feel Bad About It"
DESCRIPTION = "There's a park in France, with a big show in it, there's knights, there's a boat. And they've got six rooks on the staff. And it's not that it's dirty, they've got people. But you see a rook come down off the roof and walk up to a chip paper, and pick it up, and walk it to the box and post it. And it's looked at you. There's a little drawer and it gives it a bit of food for every one. Well, you'd not drop anything after that, would you. You'd put it in your pocket. And there's one of them, he's called Boubou, and they've had words with him. Because he worked out that nobody'd said how big. So he's been tearing them in half. He's got a crisp packet and he's had five peanuts off it. And they've had a meeting. And the thing is, he's not broken any rules."
SUBJECT = "a rook trained to pick up litter at the Puy du Fou park and post it in a bin for food"
PARTS = {"nucleus": "Itcanwait", "membrane": "Ithasmymoney", "cytoplasm": ("Leaf", "even"), "sky": "Dawn"}
ORIGIN = {
    "maker": "a living rook with a job",
    "today": "a drawer that gives it a peanut",
    "needs": "a big park in the west of France, in the holidays",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PARK, BIN, ROOK = W.TEAMS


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


def rook(w):
    P = curve([at(-900, 90, 160), at(-720, 280, 150), at(-560, 490, 150), at(-400, 660, 180)], 560, 1050, 20); tube_(w, P, [(0, 80), (0.35, 178), (0.7, 180), (1, 120)], "body", 40, 26, lambda t, f, i, q: W.BLUE if (3 * i + 4 * q) % 21 == 0 else ROOK, Z)
    c = at(-285, 800, 240); f = W.unit(at(0.93, -0.30, 0.25)); s, u = hd(w, c, f, (128, 124, 140), 190, (33, 25, 33), lambda i, d: W.BLUE if d[2] > 0.72 else ROOK)
    for m in (-1, 1):
        e = c + s * m * 124 + u * 34 + f * 42; eye_(w, e, W.unit(s * m + f * 0.2), u, 46, PARK)
    for m in (0, 1):                                                       # a great pale bill
        w.part = "bill"; rd(w, [c + f * (150 + 31 * k) - u * (10 + 38 * m + 1.6 * k * k * (1 - 0.6 * m)) for k in range(9 - m)], 62, 42, 29, lambda k, *_: W.BLUE if k % 4 == 3 else BIN, taper=lambda t: 1.25 - 0.95 * t)
    for r in range(4):                                                     # one wing, folded
        w.part = "wing"; rd(w, [at(-520 - 36 * k + 38 * r, 580 - 42 * k - 32 * r, 372 - 10 * abs(r - 1.5)) for k in range(12 - (r % 2))], 48, 24, 52, lambda k, *_, r=r: W.BLUE if (k + r) % 5 == 4 else ROOK, normal=Z)
    for r in range(5):
        w.part = "tail"; rd(w, [at(-900 - 22 * k, 60 - 38 * k - 20 * r, 120 + 32 * r) for k in range(6)], 44, 22, 40, lambda k, *_: ROOK, normal=Z)
    for m in (-1, 1):
        w.part = "leg"; rd(w, [at(-640 + 3 * k, 150 - 30 * k, 160 + 80 * m) for k in range(14)], 44, 44, 29, lambda k, *_: W.BLUE if k % 5 == 4 else ROOK)
        for g in (-1, 0, 1):
            w.part = "toe"; rd(w, [at(-600 + 26 * k, -275, 160 + 80 * m + 22 * g * k) for k in range(5)], 30, 26, 27, ROOK)


def packet(w):                                                             # ready salted
    c = at(200, 560, 330)
    slab(w, "packet", c, X * 230 + Y * 40, Y * 300 - X * 50, 6, 7, ANY, lambda i, j: W.BLUE if j in (0, 6) else PARK, 34)


def bin_(w):
    for j in range(12):
        y = 330 - 92 * j; R = 580 - 9 * j; n = 34
        for i in range(n):
            a = (i + 0.5) / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = at(0, y) + o * R; w.part = "rim" if j == 0 else "slat"
            if 500 < np.linalg.norm(p) < 1108 and (j == 0 or i % 3 or j in (4, 8)) and not (j and o @ Z > 0.45 and j < 7):
                w.plate(p, o, Y, (math.tau * R / n * (0.98 if j == 0 else 0.84), 40 if j == 0 else 20, 80), W.BLUE if j in (4, 8) else BIN)
    for q, (x, y, t) in enumerate(((330, 430, 0.5), (-60, 470, -0.3), (440, 380, 1.1))):   # what he's done so far
        slab(w, "litter", at(x, y, 220 - 200 * q), (X * math.cos(t) + Y * math.sin(t)) * 130, (Y * math.cos(t) - X * math.sin(t)) * 130, 3, 3, ANY, lambda i, j: PARK if (i + j) % 2 else W.BLUE, 24)
    for j in range(4):                                                     # and the little drawer
        slab(w, "drawer", at(-560, -330 - 50 * j, 150), X * 300, Z * 330, 6, 7, ANY, lambda i, k, j=j: W.BLUE if j == 0 and (i + k) % 3 == 0 else BIN, 40)


def park(w):                                                               # there's knights, there's a boat
    for m, x, z in ((1, 760, -210), (1, 930, 60)):
        for j in range(17):
            R = 132 if j < 14 else 152; n = 16; y = -520 + 62 * j
            for i in range(n):
                a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = at(x, y, z) + o * R; w.part = "tower"
                if 520 < np.linalg.norm(p) < 1106 and (j < 16 or i % 2):
                    w.plate(p, o, Y, (math.tau * R / n * 0.88, 26, 56), W.BLUE if j in (6, 7) and i % 4 == 0 else PARK)
    slab(w, "ground", at(0, -860, 40), X * 1300, Z * 900, 17, 12, ANY, lambda i, j: W.BLUE if (i * 5 + j * 3) % 7 == 0 else PARK, 18)


def build(w):
    rook(w)
    packet(w)
    bin_(w)
    park(w)
    B.first(w, "eye", "bill", "packet", "head", "wing", "toe", "leg", "tail", "body", "litter", "rim", "drawer", "slat", "tower", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "rook": {"pos": at(160, 760, 1200).tolist(), "target": at(-300, 600, 220).tolist(), "fov": 82},
    "tower": {"pos": at(900, 320, 1080).tolist(), "target": at(500, 60, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Hedgehog", "Time"), ("Beetle", "Charge"), ("Moth", "Space"))]
HIVES = []
