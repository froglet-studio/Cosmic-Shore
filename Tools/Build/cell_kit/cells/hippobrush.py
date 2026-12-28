"""A hippo with its mouth wide open and the core in it, and a man on a stool with a yard brush doing the back ones.

It can hold it like that for ages. He can't.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hippobrush"
SEED = 1808
NAME = "He Uses a Whole Tube"
DESCRIPTION = "There's a keeper at a zoo in Japan and he does the hippo's teeth. Every morning, half past ten. He comes out with a bucket and a yard brush, and he says, open. And it opens. And it's like a garage. It's got these two at the front the length of your arm. And he gets right in there, he does the back ones, he does the tongue. And it's got its eyes shut. It loves it. And there's people watching with their children, and they're saying look, he's doing his teeth, look, he's not making a fuss. And he's finished, and he says, close. And it doesn't. It's stopped there. It wants the brush again. So he gives it another go round. And he told me it's got a better set than he has. He said he only ever does his own the once. And there was a cabbage in there, the one time, that he'd given it on the Tuesday."
SUBJECT = "a hippo having its teeth brushed by a zoo keeper"
PARTS = {"nucleus": "Mindthetusks", "membrane": "Thiswonthurt", "cytoplasm": ("Bubbles", "even"), "sky": "Dontreaditout"}
ORIGIN = {
    "maker": "a living hippo who shuts its eyes for it",
    "today": "a keeper with a yard brush",
    "needs": "a zoo in Japan, at half past ten",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
KEEPER, GUM, HIPPO = W.TEAMS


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


def hippo(w):
    for top in (1, -1):                                                    # it's like a garage
        for j in range(8):
            z = -300 + 88 * j; g = (z + 300) / 620; rx = 690 + 20 * math.sin(math.pi * g); ry = (600 + 120 * g) * (1 if top > 0 else 1.0)
            n = 26
            for i in range(n):
                a = math.radians(12 + 156 * (i + 0.5) / n); o = at(rx * math.cos(a), top * ry * math.sin(a), z)
                if top * ry * math.sin(a) > (90 + 110 * g):
                    nrm = W.unit(at(math.cos(a) / rx, top * math.sin(a) / ry, 0)); w.part = "jaw" if j else "throat"
                    w.plate(o + nrm * 60, nrm, Z, (math.radians(156) * 660 / n * 0.92, 24, 82), W.BLUE if (3 * i + 5 * j) % 17 == 0 else HIPPO); w.part = "gum"
                    if j < 7:
                        w.plate(o, nrm, Z, (math.radians(156) * 620 / n * 0.86, 30, 78), W.BLUE if (i + j) % 7 == 0 else GUM)
        LP = [at(735 * math.cos(a), top * 770 * math.sin(a), 390) for a in np.linspace(math.radians(17), math.radians(163), 40)]      # lips
        tube_(w, W.resample(np.array(LP), 21), [(0, 52), (0.2, 80), (0.5, 92), (0.8, 80), (1, 52)], "lip", 38, 24, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else HIPPO, Z)
    for m in (-1, 1):
        C = curve([at(690 * m, 330, -260), at(760 * m, 140, -180), at(770 * m, -120, -180), at(690 * m, -330, -240)], 660, 900, 22); tube_(w, C, [(0, 90), (1, 90)], "cheek", 38, 24, lambda t, f, i, q: HIPPO, Z)
        for x, y0, L, R, up in ((400, -590, 8, 50, 1), (200, -640, 5, 34, 1), (330, 620, 4, 38, -1), (170, 670, 3, 30, -1)):   # these two at the front
            for j in range(L):
                r = R * (1 - 0.55 * (j / L) ** 1.5)
                for i in range(7):
                    a = i / 7 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "tooth"; w.plate(at((x + (6 * j if up > 0 else 0)) * m, y0 + up * 34 * j, 330) + o * r, o, Y, (math.tau * r / 7 * 0.86, 26, 32), W.BLUE)
        for j in range(5):
            w.part = "tooth"; rd(w, [at(540 * m, -400 + 30 * k, 190 - 90 * j) for k in range(2)], 56, 60, 30, W.BLUE)
        lump(w, at(170 * m, 850, 470), X, Y, Z, (74, 60, 50), 26, 32, lambda i, d: GUM if d[2] > 0.7 else HIPPO, "nostril")
        b = at(400 * m, 830, 60); lump(w, b, X, Y, Z, (84, 88, 84), 44, 31, lambda i, d: HIPPO, "brow"); w.part = "lid"      # it's got its eyes shut
        rd(w, [b + at(66 * math.sin(t), -10 - 26 * math.cos(t), 84) for t in np.linspace(-1.2, 1.2, 8)], 20, 26, 20, GUM)
        for r, n, Cc in ((56, 10, HIPPO), (22, 5, GUM)):
            for i in range(n):
                a = i / n * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "ear"; w.plate(at(610 * m, 790, -80) + o * r, Z, o, (math.tau * r / n * 0.86, 40, 32), Cc)
    for j in range(8):                                                     # he does the tongue
        for i in range(9):
            w.part = "tongue"; x = 66 * (i - 4); w.plate(at(x, -510 - 0.0004 * x * x + 10 * math.sin(j), -230 + 74 * j), W.unit(Y + X * x * 0.0006), Z, (60, 34, 68), W.BLUE if i == 4 else GUM)


def keeper(w):
    h, s = man_(w, at(-900, -560, 430), 430, W.unit(at(0.85, 0.35, -0.2)), KEEPER, KEEPER, "man")
    w.part = "brush"; a, b = at(-900, -260, 560), at(-440, 330, 430); rd(w, [a + (b - a) * k / 17 for k in range(18)], 34, 40, 42, lambda k, *_: W.BLUE if k % 4 == 3 else KEEPER)
    d = W.unit(b - a); o = W.unit(np.cross(Z, d))
    for i in range(7):
        w.part = "brush"; w.plate(b + d * 34 + o * 38 * (i - 3), Z, d, (35, 60, 44), KEEPER)
        for k in range(3):
            w.part = "bristle"; w.plate(b + d * (72 + 26 * k) + o * 38 * (i - 3), Z, d, (22, 40, 25), W.BLUE)
    for q in range(20):
        a1 = q * W.GOLDEN; lump(w, at(-430 + 110 * math.cos(a1), 480 + 80 * math.sin(a1 * 1.7), 420 + 60 * math.sin(a1)), X, Y, Z, (24, 24, 24), 8, 20, lambda i, d1: W.BLUE if i % 2 else KEEPER, "froth", 26)
    for j in range(5):                                                     # he comes out with a bucket
        for i in range(12):
            a1 = i / 12 * math.tau; o1 = X * math.cos(a1) + Z * math.sin(a1); w.part = "bucket"; w.plate(at(750, -640 + 42 * j, 330) + o1 * (78 + 7 * j), o1, Y, (42, 34, 39), W.BLUE if j == 4 else KEEPER)
    slab(w, "ground", at(0, -960, 100), X * 900, Z * 800, 13, 11, ANY, lambda i, j: W.BLUE if (i + 2 * j) % 5 == 0 else KEEPER, 24)


def build(w):
    hippo(w)
    keeper(w)
    B.first(w, "tooth", "bristle", "brush", "lid", "nostril", "brow", "ear", "lip", "tongue", "gum", "jaw", "throat", "cheek", "manface", "man", "froth", "bucket", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(0, 520, 1260).tolist(), "target": at(0, 420, 300).tolist(), "fov": 84},
    "back": {"pos": at(-420, 120, 1080).tolist(), "target": at(120, -160, -100).tolist(), "fov": 90},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Dragonfly", "Time"), ("Egret", "Charge"), ("Butterfly", "Space"))]
HIVES = []
