"""A donkey standing right over the core in striped trousers, four legs of them.

They're for the flies.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "donkeytrousers"
SEED = 1765
NAME = "They Were Out of Plain"
DESCRIPTION = "There's an island off France, and they make salt on it, it's all little ponds. And there's donkeys used to carry it. And it's a terrible place for flies, it's a marsh, they'd be bitten to bits round the legs. And somebody's wife had a mattress, it had had its day, it was striped. And she's looked at the mattress and she's looked at the donkey. And she's got her scissors. She's done him a pair for the front and a pair for the back, with braces. And he's stood there while she did the buttons. And he's gone out in them the next morning. And the others have all looked round. Well, by the August they'd all got them. There was one had a check. And they don't carry the salt now, they do the children, but they've kept the trousers. They'd not come out without them."
SUBJECT = "the Poitou donkeys in striped trousers on the Ile de Re salt marshes"
PARTS = {"nucleus": "Onemorerow", "membrane": "Whosearethose", "cytoplasm": ("Fly", "even"), "sky": "Parasols"}
ORIGIN = {
    "maker": "a living donkey, dressed",
    "today": "somebody's wife with the good scissors",
    "needs": "the salt ponds on the Ile de Re, in the summer",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SALT, TROUSERS, DONKEY = W.TEAMS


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


def donkey(w):
    P = curve([at(-520, 520, 60), at(-300, 600, 80), at(60, 590, 90), at(400, 560, 90)], 570, 800, 20); tube_(w, P, [(0, 120), (0.25, 170), (0.75, 165), (1, 140)], "body", 40, 26, lambda t, f, i, q: W.BLUE if (3 * i + 4 * q) % 23 == 0 else DONKEY, Z)
    N = curve([at(420, 590, 100), at(530, 660, 130), at(610, 640, 160)], 600, 1080, 18); tube_(w, N, [(0, 132), (1, 88)], "neck", 34, 25, lambda t, f, i, q: DONKEY, Z)
    c = at(660, 560, 220); f = W.unit(at(0.55, -0.68, 0.48)); s, u = hd(w, c, f, (90, 92, 112), 110, (33, 25, 33), lambda i, d: DONKEY)
    w.part = "muzzle"; rd(w, [c + f * (100 + 24 * k) - u * 12 for k in range(7)], 104, 96, 23, lambda k, *_: W.BLUE if k > 3 else DONKEY, taper=lambda t: 1.0 - 0.15 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 84 + u * 30 + f * 34, W.unit(s * m + f * 0.2), u, 44, TROUSERS); w.part = "ear"
        for g in (0, 1):                                                   # well, look at them
            rd(w, [c + s * m * (44 + 13 * k + 15 * g) + u * (92 + 25 * k) - f * (16 + 9 * k) for k in range(10 - 2 * g)], 40, 24, 26, lambda k, *_, g=g: W.BLUE if g else DONKEY, normal=f, taper=lambda t: 0.6 + 0.8 * math.sin(math.pi * (0.1 + 0.85 * t)))
    for k in range(13):
        t = k / 12; p = N[min(len(N) - 1, int(t * (len(N) - 1)))] + W.unit(at(-0.72, 0.70)) * (150 - 46 * t); w.part = "mane"; w.plate(p, Z, W.unit(at(-0.72, 0.70)), (24, 40, 62), W.BLUE if k % 4 == 0 else DONKEY) if np.linalg.norm(p) < 1108 else None
    w.part = "tail"; rd(w, [at(-660 - 9 * k, 560 - 32 * k, 50) for k in range(9)], 34, 32, 31, lambda k, *_: W.BLUE if k > 6 else DONKEY)


def trousers(w):                                                           # with braces
    for q, (x, z, dx) in enumerate(((500, 230, 50), (430, -50, 130), (-520, 230, -60), (-450, -50, -140))):
        n = 13
        for j in range(17):
            y = 440 - 66 * j; t = j / 16; R = 118 - 22 * t; cx = x + dx * t
            for i in range(n):
                a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = at(cx, y, z) + o * R; w.part = "leg" if j < 16 else "cuff"
                if 500 < np.linalg.norm(p) < 1108:
                    w.plate(p, o, Y, (math.tau * R / n * 0.9, 22, 60), SALT if j % 2 else TROUSERS)
        w.part = "hoof"; rd(w, [at(x + dx, -650 - 26 * k, z + 6 * k) for k in range(5)], 78, 78, 25, lambda k, *_: W.BLUE if k == 4 else DONKEY)
    for z in (240, -60):
        for m in (-1, 1):
            w.part = "braces"; rd(w, list(curve([at(430 * m, 470, z), at(400 * m, 680, z * 0.7), at(330 * m, 800, 90)], 600, 1000, 28)), 40, 24, 26, lambda k, *_: W.BLUE if k == 1 else TROUSERS, normal=Z)


def salt(w):
    for a in range(-2, 3):
        for b in range(-2, 3):
            c = at(330 * a, -830, 330 * b); w.part = "pond"
            for i in range(4):
                for j in range(4):
                    p = c + X * 72 * (i - 1.5) + Z * 72 * (j - 1.5); w.plate(p, Y, X, (66, 18, 66), W.BLUE if (a + b) % 2 else SALT) if np.linalg.norm(p) < 1108 else None
    for x, z in ((0, 520), (0, -420), (-230, 640), (720, -300), (-760, -260)):    # it's all in little heaps
        for j in range(5):
            r = 120 - 25 * j; n = max(3, int(math.tau * r / 46)); w.part = "heap"
            for i in range(n):
                a = (i + 0.5 * (j % 2)) / n * math.tau; p = at(x, -780 + 38 * j, z) + at(math.cos(a), 0, math.sin(a)) * r; w.plate(p, W.unit(at(math.cos(a), 0.7, math.sin(a))), Y, (math.tau * r / n * 0.86, 26, 44), SALT) if np.linalg.norm(p) < 1108 else None


def build(w):
    donkey(w)
    trousers(w)
    salt(w)
    B.first(w, "eye", "muzzle", "ear", "head", "mane", "hoof", "braces", "cuff", "leg", "neck", "tail", "body", "heap", "pond")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "trousers": {"pos": at(420, -120, 1240).tolist(), "target": at(200, -60, 100).tolist(), "fov": 88},
    "head": {"pos": at(880, 460, 1180).tolist(), "target": at(620, 740, 140).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "FanAloe", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Equus", "Mass"), ("Egret", "Time"), ("Crab", "Charge"), ("Dragonfly", "Space"))]
HIVES = []
