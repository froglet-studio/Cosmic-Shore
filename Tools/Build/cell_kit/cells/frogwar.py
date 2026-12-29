"""Looking down on four bullfrogs round the last bit of water, and the core's the water.

There's men with guns come out in their nightshirts. They thought it was the French.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "frogwar"
SEED = 1848
NAME = "It Was About a Puddle"
DESCRIPTION = "It was in Connecticut, in 1754, and they were all in bed. And there's a noise started. And it was like nothing on earth, it was like hundreds of people shouting. And they thought, it's the French. And one of them could hear his name. There was two lawyers in the town and it was shouting for the both of them. So they've all got up. They've got their guns and a drum and they've gone up the hill in their nightshirts, and they've had a fire at it in the dark. And it's not stopped. It's gone on all night. And there's been praying. And in the morning they've gone down to look and it was the pond. It had been that dry there was hardly any left. And the frogs had been having it out over it. And they walked home. And nobody said anything at breakfast. And they've put them on the bridge now, there's four great big ones. They're very proud of it."
SUBJECT = "Battle of the Frogs, Windham Connecticut 1754, bullfrogs fighting over a drying pond"
PARTS = {"nucleus": "Onlylooking", "membrane": "Nearlyhadit", "cytoplasm": ("Drop", "even"), "sky": "Moonrise"}
ORIGIN = {
    "maker": "four living bullfrogs having it out",
    "today": "men in nightshirts, with a drum",
    "needs": "a pond on a hill in Connecticut, in a dry June",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MUD, NIGHTSHIRTS, FROGS = W.TEAMS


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



def ring_(a, r, z=0.0):
    return at(r * math.cos(a), r * math.sin(a), z)


def frog(w, a, r, k, turn):
    """one of them: a where it's sat, turn how far it's turned round to shout at next door"""
    o = ring_(a, 1); t = ring_(a + math.pi / 2, 1); d = W.unit(-o * math.cos(turn) + t * math.sin(turn)); s = np.cross(Z, d); b = ring_(a, r, -90)
    lump(w, b - d * 70 * k, s, Z, d, (118 * k, 96 * k, 150 * k), int(150 * k * k), 30, lambda i, e: W.BLUE if i % 9 == 0 else FROGS, "body", 14)
    h = b + d * 96 * k + Z * 26 * k; lump(w, h, s, Z, d, (116 * k, 70 * k, 86 * k), int(90 * k * k), 32, lambda i, e: FROGS, "head", 16)
    for i in range(-5, 6):                                                 # and it's not stopped
        q = i / 5 * 1.25; v = d * math.cos(q) * 98 + s * math.sin(q) * 128
        for z in (0, 1):
            w.part = "mouth"; w.plate(h + v * k * 1.06 + Z * (22 - 46 * z) * k, W.unit(d * math.cos(q) + s * math.sin(q)), Z, (32 * k, 34, 26 * k), W.BLUE if z else MUD)
    for m in (-1, 1):
        lump(w, h + s * m * 70 * k + Z * 72 * k - d * 14 * k, s, Z, d, (42 * k, 42 * k, 42 * k), 14, 30, lambda i, e: FROGS, "brow", 28); w.part = "eye"; w.plate(h + s * m * 74 * k + Z * 128 * k - d * 8 * k, W.unit(Z + s * m * 0.3), d, (56 * k, 44, 40 * k), MUD)
        L = [b - d * 150 * k + s * m * 90 * k, b + d * 30 * k + s * m * 240 * k + Z * 10, b - d * 170 * k + s * m * 250 * k - Z * 30, b - d * 60 * k + s * m * 330 * k - Z * 60]; L = [p for p in W.resample(np.array(L), 22) if 470 < np.linalg.norm(p) < 1100]
        if len(L) > 4:
            tube_(w, np.array(L), [(0, 50 * k), (0.4, 40 * k), (1, 24 * k)], "leg", 28, 9, lambda t, a, i, q: W.BLUE if i % 6 == 3 else FROGS, Z)
        w.part = "arm"; rd(w, [b + d * (30 + 24 * j) * k + s * m * (124 + 16 * j) * k - Z * (20 + 14 * j) for j in range(4)], 40 * k, 38, 28 * k, FROGS)


def frogs(w):
    for q in range(4):
        frog(w, math.radians(90 + 90 * q), 800, 1.32, 0.10 * (-1) ** q)


def pond(w):
    for j in range(5):
        r = 440 + 128 * j; n = int(math.tau * r / 116)
        for i in range(n):
            b = (i + 0.5 * (j % 2)) / n * math.tau; w.part = "mud"; w.plate(ring_(b, r, -300 + 10 * math.sin(5 * b)), Z, ring_(b, 1), (math.tau * r / n * 0.90, 8, 118), W.BLUE if j == 0 else MUD)
    for i in range(30):                                                    # hardly any left
        b = i / 30 * math.tau; w.part = "crack"; w.plate(ring_(b, 510 + 22 * (i % 2), -240), Z, ring_(b, 1), (18, 34, 90), MUD)


def nightshirts(w):
    for q in range(4):
        a = math.radians(135 + 90 * q); p = ring_(a, 800, -290); f = W.unit(Z * 0.9 - ring_(a, 1)); h, s = man_(w, p, 230, f, NIGHTSHIRTS, NIGHTSHIRTS, "man")
        w.part = "cap"; rd(w, [h + Z * (54 + 27 * j) + s * 10 * j * j * 0.5 for j in range(4)], 62, 66, 27, lambda j, *_: W.BLUE if j == 3 else NIGHTSHIRTS, taper=lambda t: 1.1 - 0.6 * t)
        w.part = "gun"; rd(w, [h - ring_(a, 1) * (60 + 38 * j) + s * 76 - Z * 60 for j in range(6)], 40, 62, 36, lambda j, *_: W.BLUE if j == 5 else NIGHTSHIRTS)


def build(w):
    frogs(w)
    nightshirts(w)
    pond(w)
    B.first(w, "eye", "mouth", "brow", "head", "arm", "leg", "body", "cap", "gun", "manface", "man", "crack", "mud")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "frog": {"pos": at(160, 820, 1060).tolist(), "target": at(60, 560, 0).tolist(), "fov": 78},
    "men": {"pos": at(-660, -480, 1020).tolist(), "target": at(-440, -360, 0).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Mass"), ("Minnow", "Time"), ("Moth", "Charge"), ("Egret", "Space"))]
HIVES = []
