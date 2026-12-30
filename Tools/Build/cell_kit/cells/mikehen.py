"""A cockerel stood up with a big tail and no head on, and the core where the head would be, and a man on a ladder giving it its dinner.

It's feeling very well.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mikehen"
SEED = 1743
NAME = "It Has Not Made Any Difference to Him"
DESCRIPTION = "There's a farmer, it's Colorado, and it's chicken for tea, because her mother's coming. And he's gone out and he's done it. And the chicken's got up. It's had a shake, and it's gone off across the yard, and it's having a peck at the ground. Well, it's having a go. And he's thought, it'll stop in a minute. And in the morning it's asleep with its neck under its wing. So he's not got the heart. He's given it a drink with a little dropper. And it's put weight on. It's been on tour. It's been to New York, it's been in all the magazines, it was a quarter to have a look. And it went on eighteen months, he was called Mike. And they've a day for him, every May, in the town. There's a run. And her mother had a sandwich."
SUBJECT = "Mike the headless chicken, a Wyandotte rooster in Fruita, Colorado who lived eighteen months and was shown at fairs"
PARTS = {"nucleus": "Foramortgage", "membrane": "Foam", "cytoplasm": ("Feather", "even"), "sky": "Thelastoneup"}
ORIGIN = {
    "maker": "a living cockerel called Mike",
    "today": "a farmer with a dropper",
    "needs": "a farm in Colorado, from September 1945",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHOW, FARMER, COCKEREL = W.TEAMS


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

def cockerel(w):
    P = curve([at(-330, -560, 60), at(-130, -690, 90), at(140, -690, 110), at(300, -560, 110)], 545, 860, 20); tube_(w, P, [(0, 100), (0.35, 168), (0.7, 172), (1, 130)], "cockerel", 40, 26, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else COCKEREL, Z)
    for j in range(5):                                                     # his neck, and then not
        r = 200 - 6 * j; n = 24
        for i in range(n):
            a = i / n * math.tau; p = at(210 - 22 * j + r * math.cos(a), -470 + 26 * j, 90 + r * 0.8 * math.sin(a)); w.part = "ruff"; w.plate(p, W.unit(at(math.cos(a), 0.35, math.sin(a))), W.unit(Y - at(math.cos(a), 0, math.sin(a)) * 0.35), (math.tau * r / n * 0.84, 24, 62), W.BLUE if (i + j) % 6 == 0 else COCKEREL) if np.linalg.norm(p) > 500 else None
    for r in range(10):                                                    # but look at his tail
        R = 545 + 47 * r; a0 = math.radians(232 - 1.5 * r); a1 = math.radians(92 + 9.5 * r + 8 * (r % 2)); n = int((a0 - a1) * R / 27); w.part = "plume"
        rd(w, [ring(a0 + (a1 - a0) * k / n, R + 26 * max(0, k / n - 0.8) * 5, 50 - 5 * r) for k in range(n)], 40, 24, 26, lambda k, *_: SHOW if r % 3 == 1 and k > 6 else W.BLUE if k % 9 == 8 or k == n - 1 else COCKEREL, normal=Z, taper=lambda t: 0.75 + 0.3 * math.sin(math.pi * t))
    for m in (-1, 1):
        for r in range(6):
            w.part = "wing"; rd(w, [at(170 - 33 * k - 8 * r, -590 - 30 * r - 3 * k, 90 + (205 - 5 * r) * m) for k in range(11 - r)], 34, 26, 31, lambda k, *_: SHOW if k > 7 - r else W.BLUE if k == 0 else COCKEREL, normal=Z)
        w.part = "leg"; rd(w, [at(60 * m + 10, -850 - 20 * k, 110 + 60 * m) for k in range(6)], 40, 40, 20, FARMER)
        for g in (-1, 0, 1):
            w.part = "toe"; rd(w, [at(60 * m + 10 + 18 * k, -965, 110 + 60 * m + 13 * g * k) for k in range(5)], 28, 28, 21, FARMER)


def farmer(w):                                                             # with a little dropper
    h, s = man_(w, at(680, -190, 260), 420, W.unit(at(-0.55, 0.2, 0.8)), FARMER, COCKEREL, "man"); f = W.unit(at(-0.55, 0, 0.8)); w.part = "hat"
    for r, y, n in ((112, 44, 17), (72, 54, 11), (58, 86, 10)):
        for i in range(n):
            a = i / n * math.tau; o = s * math.cos(a) + f * math.sin(a); p = h + Y * y + o * r; w.plate(p, Y if y < 80 else o, o if y < 80 else Y, (math.tau * r / n * 0.88, 28, 38), W.BLUE if y == 54 else SHOW) if np.linalg.norm(p) < 1110 else None
    w.part = "arm"; rd(w, list(curve([at(600, 150, 330), at(480, 330, 430), at(300, 520, 420)], 540, 1000, 22)), 62, 58, 22, lambda k, *_: W.BLUE if k % 6 == 5 else FARMER)
    w.part = "dropper"; rd(w, [at(262 - 15 * k, 556 - 4 * k, 400 - 14 * k) for k in range(8)], 40, 40, 20, lambda k, *_: SHOW if k < 3 else W.BLUE, taper=lambda t: 1.4 - 0.9 * t)
    for m in (-1, 1):
        w.part = "ladder"; rd(w, [at(700 + 90 * m + 4 * k, -210 - 28 * k, 270 + 2 * k) for k in range(24)], 34, 34, 28, lambda k, *_: W.BLUE if k % 8 == 7 else FARMER)
    for q in range(6):
        w.part = "rung"; rd(w, [at(640 + 26 * k + 14 * q, -270 - 98 * q, 275 + 7 * q) for k in range(6)], 28, 28, 26, FARMER)


def show(w):
    slab(w, "stage", at(0, -1000, 90), X * 800, Z * 800, 11, 11, ANY, lambda i, j: W.BLUE if (i + j) % 2 else SHOW, 20)
    for q in range(17):                                                    # it was a quarter to have a look
        a = math.radians(24 + 118 * q / 16); w.part = "bunting"; p = at(1010 * math.cos(a), 1010 * math.sin(a) * 0.98, -190); d = W.unit(at(-math.cos(a), -math.sin(a), 0))
        for k in range(3):
            w.plate(p + d * 32 * k, Z, d, (68 - 22 * k, 30, 30), (SHOW, W.BLUE, FARMER)[q % 3])
    for q, (x, z, k) in enumerate(((-820, 330, 250), (-640, 560, 240), (330, 760, 220), (-420, 760, 220))):
        man_(w, at(x, -700 if abs(x) > 600 else -760, z), k, W.unit(at(-0.6 * x / 800, 0.6, 0.4)), SHOW if q % 2 else FARMER, COCKEREL, "crowd")


def build(w):
    cockerel(w)
    farmer(w)
    show(w)
    B.first(w, "dropper", "arm", "ruff", "wing", "cockerel", "plume", "toe", "leg", "manface", "hat", "man", "ladder", "rung", "crowdface", "crowd", "bunting", "stage")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "dinner": {"pos": at(640, 560, 1100).tolist(), "target": at(400, 260, 300).tolist(), "fov": 80},
    "tail": {"pos": at(-560, -260, 1180).tolist(), "target": at(-360, -240, 60).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Swallow", "Time"), ("Beetle", "Charge"), ("Moth", "Space"))]
HIVES = []
