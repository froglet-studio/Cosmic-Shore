"""A sheep sat up in the back of a rowing boat with the core for its middle, being rowed across.

It's not helping.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sheepboat"
SEED = 1740
NAME = "It Has Only Got a Single"
DESCRIPTION = "There's a loch, and there's an island in it, and there's grass on the island. And there's a man with a boat, and he's got sheep. And they can swim, but they don't like to be told. So he takes them over, he takes them two at a time, and it's come to the last one. So it's got the boat to itself. And it's got in and it's gone straight to the back and sat down, like it's a wedding. And he's rowing. He's facing it. It's all the way across, it's forty minutes, and it's just looked at him. It's not looked at the hills. It's looked at him like there's something on his face. And he's started telling it things. He's told it about his knee. And they've got there and it's got out and it's not looked round. And he's thought, well, I feel better for that."
SUBJECT = "A single sheep being ferried across a Scottish loch in a rowing boat by a crofter to island grazing"
PARTS = {"nucleus": "Dontletgo", "membrane": "Roots", "cytoplasm": ("Drop", "even"), "sky": "Hundredandfour"}
ORIGIN = {
    "maker": "a living sheep who has got the boat to itself",
    "today": "a man telling it about his knee",
    "needs": "a loch, on the last trip over",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LOCH, BOAT, SHEEP = W.TEAMS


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

def wool(w, c, r, tag, C, n=60, seed=0):
    """one lump of it"""
    w.part = tag; ball(w, c, (X, Y, Z), (r, r, r), n, (r * 0.42, 22, r * 0.42), lambda i, d: W.BLUE if (i + seed) % 13 == 0 else C)


def sheep(w):
    for i in range(15):                                                    # all of it wool
        a = (i + 0.5) / 15 * math.tau; wool(w, ring(a, 590, -20 + 30 * math.sin(3 * i)), 118, "wool", SHEEP, 64, i)
    for i in range(9):
        a = math.pi * (0.12 + 0.76 * i / 8); wool(w, ring(a, 700 + 10 * (i % 2), -150), 98, "wool", SHEEP, 44, i)
    c = at(0, 720, 230); f = W.unit(at(0, -0.12, 1)); s, u = hd(w, c, f, (116, 142, 124), 200, (31, 26, 31), lambda i, d: LOCH); w.part = "snout"; w.rod([c + f * (104 + 21 * k) - u * (44 + 4 * k) for k in range(5)], 96, 88, 21, lambda k, *_: SHEEP if k == 4 else W.BLUE if k == 1 else LOCH, taper=lambda t: 1.15 - 0.3 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 76 + u * 30 + f * 86, W.unit(f + s * m * 0.7), u, 46, SHEEP); w.part = "ear"; rd(w, [c + s * m * (112 + 24 * k) + u * (40 - 7 * k) + f * 10 for k in range(6)], 62, 28, 24, lambda k, *_: W.BLUE if k == 5 else LOCH, normal=f, taper=lambda t: 0.8 + 0.6 * math.sin(2.6 * t))
        w.part = "leg"; rd(w, [at(210 * m, -500 + 0 * k, 250 + 22 * k) for k in range(8)], 60, 56, 22, lambda k, *_: W.BLUE if k == 7 else LOCH)
    for i in range(5):
        wool(w, c + u * 128 + s * (i - 2) * 48 - f * 10 + u * (18 - 7 * (i - 2) ** 2), 46, "fringe", SHEEP, 20, i)


def boat(w):
    for j in range(6):                                                     # she's got it to herself
        hh = 860 - 50 * j - 9 * j * j; b = 420 - 34 * j - 6 * j * j; n = 60
        for i in range(n):
            a = i / n * math.tau; x = hh * math.copysign(abs(math.cos(a)) ** 0.9, math.cos(a)); z = 120 + b * math.sin(a) * (1 - 0.45 * (x / hh) ** 2); p = at(x, -480 - 54 * j + 0.00016 * x * x, z); w.part = "hull"
            if 520 < np.linalg.norm(p) < 1104:
                w.plate(p, W.unit(at(math.cos(a) * 0.4, -0.25, math.sin(a))), Y, (66, 30, 51), W.BLUE if j == 0 or i % 30 == 0 else BOAT)
    for x in (-560, 560):
        slab(w, "seat", at(x, -500, 120), X * 120, Z * 440, 2, 8, ANY, lambda i, j: W.BLUE if j % 7 == 0 else BOAT, 34)
    h, s = man_(w, at(-660, -470, 250), 380, W.unit(at(0.6, 0.1, 0.8)), LOCH, SHEEP, "man")
    for m in (-1, 1):
        K = [at(-590 + 26 * k, -250 - 17 * k, 330 + 16 * m * k) for k in range(18)] if m > 0 else [at(-560 - 12 * k, -250 - 17 * k, 300 - 26 * k) for k in range(24)]; w.part = "oar"; rd(w, K, 34, 34, 29, lambda k, *_: W.BLUE if k % 6 == 5 else BOAT, taper=lambda t: 1.0 if t < 0.75 else 2.4)


def loch(w):
    for i in range(760):
        a = i * W.GOLDEN; r = 860 * math.sqrt((i + 0.5) / 760); x, z = r * math.cos(a), r * math.sin(a); p = at(x, -740 + 16 * math.sin(x / 70 + z / 160), z); w.part = "water"
        if np.linalg.norm(p) < 1104:
            w.plate(p, W.unit(Y - X * 0.2 * math.cos(x / 70 + z / 160)), X, (52, 12, 52), W.BLUE if math.sin(x / 70 + z / 160) > 0.88 else LOCH)


def build(w):
    sheep(w)
    boat(w)
    loch(w)
    B.first(w, "eye", "snout", "ear", "head", "leg", "fringe", "oar", "manface", "man", "wool", "seat", "hull", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(260, 840, 1160).tolist(), "target": at(0, 680, 200).tolist(), "fov": 78},
    "rowing": {"pos": at(-560, -120, 1160).tolist(), "target": at(-420, -360, 240).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Gull", "Time"), ("Egret", "Charge"), ("Dragonfly", "Space"))]
HIVES = []
