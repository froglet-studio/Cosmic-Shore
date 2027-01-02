"""Looking down on a wombat asleep on somebody's knee, all the way round the core, with all its feet in the air.

They've wanted a cup of tea since two o'clock.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "wombatlap"
SEED = 1874
NAME = "It Has Gone Off, So Nobody Move"
DESCRIPTION = "There's a woman in Tasmania has the baby wombats when they've lost their mum. And they've to be carried about, in a bag, or they pine. And it's six months. And this one weighs what a bag of potatoes weighs, and it still wants carrying. And it's got on her knee, on its back, and it's gone off. It's got its feet up. It's snoring. And she's sat there. And the phone's ringing. And it's stopped. And she can see the kettle. And her husband's come in and she's gone, shh. And he's stood there on one leg. And he's gone out again backwards. And her foot's gone. And it's getting dark, and nobody can get to the light. And it's opened one eye, and it's looked at her, and it's done a very big sigh, and it's turned round. And it's put its bottom in her face. And it's gone off again. And she's rung the neighbour, whispering, to come and feed the hens."
SUBJECT = "orphan wombat asleep on its back on the lap of the woman who is raising it"
PARTS = {"nucleus": "Teacups", "membrane": "Onemorechapter", "cytoplasm": ("Leaf", "even"), "sky": "Nobodyelsesturn"}
ORIGIN = {
    "maker": "a living wombat who weighs what a bag of potatoes weighs",
    "today": "a woman whose foot has gone to sleep",
    "needs": "an armchair in Tasmania, some time after two",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CHAIR, WOMAN, WOMBAT = W.TEAMS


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

def ring_(a, r, z=0):
    return X * r * math.cos(a) + Y * r * math.sin(a) + Z * z


def wombat(w):
    A = np.linspace(math.radians(118), math.radians(388), 90); P = W.resample(np.array([ring_(a, 640, 60) for a in A]), 18); n = len(P)
    tube_(w, P, [(0, 120), (0.25, 202), (0.7, 208), (1, 150)], "body", 42, 11, lambda t, a, i, q: W.BLUE if (3 * i + 7 * q) % 19 == 0 else WOMBAT, Z)
    a = math.radians(48); c = ring_(a, 650, 150); d = W.unit(ring_(a + math.pi / 2, 1)); o = ring_(a, 1); f = W.unit(d * 0.80 + Z * 0.60)
    s, u = hd(w, c, f, (180, 158, 172), 330, (34, 25, 34), lambda i, e: WOMBAT)
    snout_(w, c, s, u, f, 100, 5, 4, 150, 29, 14, lambda g, i: W.BLUE if g == 2 else WOMBAT); lump(w, c + f * 266 - u * 14, s, u, f, (72, 50, 36), 20, 29, lambda i, e: CHAIR, "nose", 34)
    for m in (-1, 1):
        for k in range(5):                                                 # it's gone off
            w.part = "lid"; w.plate(c + s * m * (56 + 19 * k) + u * (52 - 7 * (k - 2) ** 2 * 0.6) + f * (150 - 9 * k), W.unit(f + u * 0.4 + s * m * 0.3), s, (28, 46, 18), CHAIR)
        lump(w, c + s * m * 128 + u * 118, s, u, f, (46, 54, 32), 16, 27, lambda i, e: W.BLUE if e[2] > 0.2 else WOMBAT, "ear", 30)
    for g, b in enumerate((150, 196, 300, 352)):                           # and all its feet in the air
        e = math.radians(b); r = 640 + (76 if g % 2 else -40); q = ring_(e, r, 60); w.part = "leg"; Q = [q + Z * (210 + 26 * k) + ring_(e, 1) * (10 if g % 2 else -4) * k for k in range(7)]; tube_(w, W.resample(np.array(Q), 18), [(0, 78), (1, 62)], "leg", 30, 14, lambda t, a, i, q: WOMBAT, X)
        T = Q[-1]; lump(w, T + Z * 20, X, Y, Z, (72, 72, 40), 24, 30, lambda i, e: W.BLUE if e[2] > 0.3 else WOMBAT, "paw", 28)
        for j in range(4):
            v = ring_(j * 0.9 + e - 1.3, 1); w.part = "claw"; rd(w, [T + Z * 40 + v * (66 + 24 * k) for k in range(2)], 22, 38, 22, CHAIR)


def woman(w):
    for m in (-1, 1):                                                      # she's sat there
        K = curve([at(330 * m, 300, -330), at(420 * m, -120, -300), at(440 * m, -560, -270), at(430 * m, -860, -330)], 480, 1060, 20); tube_(w, K, [(0, 190), (0.7, 176), (1, 130)], "knee", 48, 26, lambda t, a, i, q: W.BLUE if i % 6 == 0 or q % 5 == 0 else WOMAN, Z)
        H = curve([at(880 * m, 480, -60), at(860 * m, 180, 160), at(740 * m, -40, 340)], 600, 1060, 20); tube_(w, H, [(0, 96), (1, 58)], "sleeve", 36, 26, lambda t, a, i, q: W.BLUE if t > 0.86 else WOMAN, Z)
        for g in range(5):
            v = W.unit(at(-0.85 * m, 0.34 * (g - 2) - 0.2, 0.05)); w.part = "finger"; rd(w, [H[-1] + v * (50 + 30 * k) + Z * 10 for k in range(4 if g else 3)], 30, 40, 29, WOMAN)


def chair(w):
    for j in range(7):
        r = 270 + 112 * j; n = int(math.tau * r / 108)
        for i in range(n):
            a = i / n * math.tau; z = -560 + 0.00016 * r * r; p = ring_(a, r, z); w.part = "seat"
            if 520 < np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(Z - ring_(a, 0.00032 * r)), ring_(a, 1), (math.tau * r / n * 0.88, 15, 100), W.BLUE if (i + j) % 6 == 0 else CHAIR)
    for i in range(52):
        a = i / 52 * math.tau; w.part = "edge"; p = ring_(a, 1000, -270); w.plate(p, ring_(a, 1), Z, (math.tau * 1000 / 52 * 0.9, 24, 130), W.BLUE if i % 4 == 0 else CHAIR)
    c = at(-640, 640, 140)                                                  # she can see the kettle
    for g, (R, n) in enumerate(((104, 18), (62, 11))):
        for i in range(n):
            a = i / n * math.tau; w.part = "cup"; w.plate(c + ring_(a, R), Z, ring_(a, 1), (math.tau * R / n * 0.88, 40, 38), W.BLUE if g == 0 else WOMAN)


def build(w):
    wombat(w)
    woman(w)
    chair(w)
    B.first(w, "nose", "lid", "muzzle", "ear", "head", "claw", "paw", "leg", "body", "finger", "sleeve", "cup", "knee", "edge", "seat")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(520, 620, 1200).tolist(), "target": at(300, 380, 160).tolist(), "fov": 72},
    "feet": {"pos": at(-360, -420, 1240).tolist(), "target": at(-160, -260, 160).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Gecko", "Charge"), ("Swallow", "Space"))]
HIVES = []
