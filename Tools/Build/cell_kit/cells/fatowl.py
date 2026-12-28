"""A little owl that is too fat to fly, sat on the core in a ditch full of voles.

It was a very good winter for voles.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "fatowl"
SEED = 1859
NAME = "There Was Nothing Wrong With Its Wings"
DESCRIPTION = "There was a feller out walking in Suffolk and there's an owl in a ditch. It's a little owl. That's what they're called. And it's wet through and it's not flying. So he's took it to the owl people, and they've had a look at it, and they can't find anything the matter with it. They've done its wings and they've done its legs. So they've put it on the scales. And she's looked at it, and she's took it off, and she's put it on again. It's a third too big. It's not poorly. It's just that it's been a mild winter and that field's full of voles, and it's been having them. It's been having them one after the other. And it's got so it can't get off the ground. So they've put it on a diet. It had two weeks. It was not happy about it. And they've took it back to the same field and it's gone off lovely. And there's a vole sat there watching it go."
SUBJECT = "little owl found in a ditch too fat to fly, an obese owl put on a diet after eating too many voles"
PARTS = {"nucleus": "Eyesopenplease", "membrane": "Shewentupherself", "cytoplasm": ("Snowflake", "even"), "sky": "Twittwoisfour"}
ORIGIN = {
    "maker": "a living little owl who has been having them one after the other",
    "today": "a lady who put it on the scales twice",
    "needs": "a ditch in Suffolk, after a mild winter",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DITCH, VOLES, OWL = W.TEAMS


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



def owl(w):
    c = at(0, 700, 220)
    lump(w, at(0, 625, 50), X, Y, Z, (330, 190, 190), 330, 52, lambda i, d: W.BLUE if d[2] > 0.4 and i % 3 == 0 else OWL, "body", 22)
    f = W.unit(at(0.0, -0.34, 0.94)); s, u = hd(w, c + Y * 60, f, (242, 196, 180), 400, (38, 34, 38), lambda i, d: OWL); h = c + Y * 60
    for m in (-1, 1):
        o = h + s * m * 104 + u * 18 + f * 160
        for g, (r, n, col) in enumerate(((112, 20, None), (76, 14, W.BLUE), (42, 8, VOLES))):   # great big eyes
            for i in range(n):
                a = i / n * math.tau; v = s * math.cos(a) + u * math.sin(a); w.part = "ring" if g == 0 else "eye"; w.plate(o + v * r + f * (12 * g), f, v, (math.tau * r / n * 0.88, 44, 34), (OWL if i % 2 else W.BLUE) if col is None else col)
        w.part = "eye"; w.plate(o + f * 40, f, u, (40, 50, 40), DITCH)
        for k in range(5):
            w.part = "brow"; w.plate(h + s * m * (22 + 34 * k) + u * (70 + 26 * k - 1.0 * k * k) + f * (196 - 12 * k), W.unit(f + u * 0.4), W.unit(u + s * m * 0.5), (30, 44, 44), W.BLUE)
        for g in range(4):
            w.part = "wing"; rd(w, [at((300 + 16 * g) * m, 660 - 44 * k, 110 - 44 * g + 6 * k) for k in range(5)], 48, 34, 42, lambda k, *_, g=g: W.BLUE if (k + g) % 3 == 0 else OWL, normal=W.unit(X * m + Z * 0.5))
        for g in (-1, 0, 1):
            w.part = "claw"; rd(w, [at((100 + 30 * g) * m, 452 - 16 * abs(k - 1), 170 + 34 * k) for k in range(3)], 26, 40, 32, W.BLUE)
    for k in range(4):
        w.part = "bill"; w.plate(h - u * (18 + 24 * k) + f * (202 - 6 * k), f, u, (40 - 9 * k, 50, 23), DITCH)


def ditch(w):
    for t in range(9):                                                     # all grown over
        y = -790 + 200 * t; R0 = 1040 - 96 * t
        n = 26 - 2 * t
        for q in range(n):
            a = (q + 0.5 * (t % 2)) / n * math.tau; o = X * math.cos(a) + Z * math.sin(a)
            if y > 300 and o @ Z > 0.1 or -300 < y < 300 and o @ Z > 0.86:
                continue
            Q = [o * r + Y * (y - 0.16 * r - 0.00012 * r * r + 60) for r in range(150, R0, 46)]; Q = [p for p in Q if 490 < np.linalg.norm(p) < 1100]
            if len(Q) > 2:
                w.part = "bough"; rd(w, Q, 74, 13, 43, lambda k, *_, n=len(Q), t=t: W.BLUE if k == n - 1 else DITCH, taper=lambda t: 1.15 - 0.7 * t, normal=W.unit(Y + o * 0.4))
    w.part = "trunk"; rd(w, [at(0, -480 - 48 * k, 0) for k in range(11)], 120, 50, 45, DITCH)


def voles(w):
    n = 46                                                                 # that field is full of them
    for i in range(n):
        t = i / n; a = t * math.tau * 4.2 + 0.6; y = -700 + 1380 * t; R = min(930 - 640 * t, math.sqrt(max(0, 1040 ** 2 - y * y))); p = at(R * math.cos(a), y, R * math.sin(a))
        if np.linalg.norm(p) > 540 and not (y > 340 and p @ Z > 0):
            d = W.unit(X * -math.sin(a) + Z * math.cos(a)); o = W.unit(p); lump(w, p, d, o, np.cross(d, o), (62, 42, 44), 24, 30, lambda k, d, i=i: W.BLUE if k % 6 == 0 else VOLES, "vole", 44); w.part = "voletail"; rd(w, [p - d * (78 + 24 * k) + o * 5 * k * k for k in range(4)], 16, 34, 23, VOLES)
            for m in (-1, 1):
                w.part = "voleear"; w.plate(p + d * 34 + o * 50 + np.cross(d, o) * 24 * m, d, o, (28, 28, 28), W.BLUE)
    h, s = man_(w, at(690, -240, 500), 300, W.unit(at(-0.55, 0.65, 0.4)), VOLES, DITCH, "man")


def build(w):
    owl(w)
    voles(w)
    ditch(w)
    B.first(w, "bill", "eye", "brow", "ring", "claw", "wing", "head", "body", "manface", "man", "voleear", "vole", "voletail", "trunk", "bough")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(180, 680, 1300).tolist(), "target": at(60, 520, 200).tolist(), "fov": 74},
    "man": {"pos": at(620, -120, 1200).tolist(), "target": at(420, -200, 240).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Swallow", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
