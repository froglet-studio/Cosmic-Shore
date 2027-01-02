"""A sloth in the middle of a motorway, holding on to a post, and the core's the top of the post.

It's nearly across. It's been nearly across since Tuesday.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "slothroad"
SEED = 1723
NAME = "It Got as Far as the Middle"
DESCRIPTION = "It's Ecuador, and it's a new road, it's a big one. And there's a sloth on the one side and there's a tree on the other. So it's set off. Well, you can imagine. It's going one arm, and then the other arm. And there's lorries. And it's got to the middle, there's a metal rail down the middle with posts, and it's got hold of a post, because it's a bit like a tree. And it's thought, I'll have five minutes. And the police have come. They've stopped everything. They've stood there with their hands on their belts looking at it, and it's looked round. It's got that face on, like you've come to its birthday. And they've unpeeled it. One hand, and then the other hand, and then it's put the first one back. And they've carried it over and shown it the tree. And they waved."
SUBJECT = "A three-toed sloth clinging to a crash barrier post in the middle of a highway, rescued by traffic police"
PARTS = {"nucleus": "Goodboy", "membrane": "Fronds", "cytoplasm": ("Leaf", "even"), "sky": "Horizon"}
ORIGIN = {
    "maker": "a living sloth who has started, so it will finish",
    "today": "two policemen with their hands on their belts",
    "needs": "a new road in Ecuador, in January 2016",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROAD, POLICE, SLOTH = W.TEAMS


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

def sloth(w):
    c = at(150, 740, 150); f = W.unit(at(0.22, 0.04, 0.97)); s, u = hd(w, c, f, (152, 142, 128), 250, (31, 26, 31), lambda i, d: W.BLUE if d[2] > 0.62 else SLOTH); w.part = "nose"; ball(w, c + f * 138 - u * 14, (s, u, f), (46, 34, 30), 18, (28, 28, 26), lambda i, d: ROAD); w.part = "smile"; rd(w, [c + f * (122 - 1.4 * (k - 3.5) ** 2) + s * (k - 3.5) * 25 - u * (70 - 3.0 * (k - 3.5) ** 2) for k in range(8)], 22, 28, 24, POLICE)
    for m in (-1, 1):
        eye_(w, c + s * m * 62 + u * 28 + f * 112, W.unit(f + s * m * 0.3), u, 38, ROAD); w.part = "patch"; rd(w, [c + s * m * (94 + 14 * k) + u * (18 - 14 * k) + f * (98 - 16 * k) for k in range(3)], 34, 28, 20, SLOTH)
    for A, tag in (([at(330, 560, -20), at(570, 330, 120), at(560, -30, 310), at(270, -170, 500), at(-60, -130, 530)], "armone"), ([at(-130, 610, -10), at(-500, 400, 120), at(-590, 70, 280), at(-330, 60, 510), at(-20, 60, 560)], "armtwo")):      # one arm, and then the other arm
        K = curve(A, 520, 800, 21); tube_(w, K, [(0, 104), (0.6, 80), (1, 64)], tag, 36, 26, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else SLOTH, Z); d = W.unit(K[-1] - K[-4]); v = W.unit(np.cross(d, K[-1]))
        for g in (-1, 0, 1):
            w.part = "claw"; rd(w, [K[-1] + d * (40 + 22 * k) + v * 38 * g - W.unit(K[-1]) * (1.5 * k * k) for k in range(5)], 26, 28, 22, POLICE, taper=lambda t: 1.2 - 0.5 * t)
    P = curve([at(80, 620, -110), at(60, 470, -390), at(20, 60, -560), at(0, -360, -480)], 520, 820, 21); tube_(w, P, [(0, 150), (0.5, 230), (1, 190)], "sloth", 44, 20, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else SLOTH, X)
    for m in (-1, 1):
        L = curve([at(160 * m, -430, -380), at(480 * m, -430, -120), at(480 * m, -420, 230), at(190 * m, -470, 420)], 510, 850, 21); tube_(w, L, [(0, 96), (1, 66)], "leg", 36, 24, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else SLOTH, Y)


def road(w):
    for j in range(8):                                                     # it's a bit like a tree
        for i in range(12):
            a = i / 12 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "post"; w.plate(at(0, -520 - 44 * j, 0) + o * 96, o, Y, (44, 34, 41), W.BLUE if j % 3 == 1 else POLICE)
    for m in (-1, 1):
        for j, y in enumerate((-250, -200, -150)):
            rd_ = [at((640 + 46 * i) * m, y, -60 + (24 if j == 1 else 0)) for i in range(9)]; w.part = "rail"; rd(w, rd_, 45, 30, 46, lambda k, *_: W.BLUE if j == 1 or k % 4 == 3 else POLICE, normal=Z)
        for j in range(8):
            w.part = "rail"; p = at(880 * m, -290 - 46 * j, -60); w.plate(p, Z, Y, (60, 60, 43), W.BLUE if j % 3 == 2 else POLICE) if np.linalg.norm(p) < 1104 else None
        man_(w, at(610 * m, -820, 430), 400, W.unit(at(-0.55 * m, 0.3, 0.5)), POLICE, SLOTH, "man")
    slab(w, "road", at(0, -870, 0), X * 1400, Z * 1500, 14, 15, ANY, lambda i, j: W.BLUE if i in (3, 10) and j % 3 else ROAD, 26)
    for q, (x, z) in enumerate(((820, -430), (-820, -430))):               # they've stopped everything
        for i in range(5):
            for j in range(6):
                p = at(x + 58 * (i - 2) * 0.9, -760 + 58 * j, z); w.part = "lorry"; w.plate(p, Z, Y, (48, 60, 54), W.BLUE if j == 3 or (j == 0 and i in (0, 4)) else ROAD) if np.linalg.norm(p) < 1104 else None


def build(w):
    sloth(w)
    road(w)
    B.first(w, "eye", "nose", "smile", "patch", "head", "claw", "armtwo", "armone", "leg", "sloth", "post", "rail", "manface", "man", "lorry", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-60, 800, 1160).tolist(), "target": at(130, 620, 140).tolist(), "fov": 76},
    "police": {"pos": at(520, -420, 1140).tolist(), "target": at(120, -420, 200).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Moth", "Space"))]
HIVES = []
