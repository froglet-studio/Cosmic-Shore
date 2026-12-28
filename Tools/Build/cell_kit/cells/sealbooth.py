"""A sea lion pup sat in the best booth of a restaurant, with the core for a table and nobody else in yet.

It's looked at the menu.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sealbooth"
SEED = 1756
NAME = "It Had Not Booked but They Found It Something"
DESCRIPTION = "There's a restaurant in California, it's a nice one, it's right on the sea, and they've come in to open up. They've put the lights on. And there's somebody in the corner booth. It's a sea lion, it's about eight months, it's no bigger than a cushion. And it's walked in the back, in the night, up through the kitchen, and it's gone past forty tables. And it's got itself up on the seat by the window, with the view. You can wait three weeks for that one. And it's looking out. They've not liked to ask it. The chef's come through, and he's said, well, it's a bit early, but he'll see what there is. And a man's come from the zoo with a towel. And they looked it over, and it wanted feeding. And it's had a fortnight, and it's gone back. It left a bit of sand."
SUBJECT = "a starving sea lion pup found in a booth at a restaurant in La Jolla, California"
PARTS = {"nucleus": "Shutthatdoor", "membrane": "Cilia", "cytoplasm": ("Bubbles", "even"), "sky": "Shallows"}
ORIGIN = {
    "maker": "a living sea lion pup, too small for the time of year",
    "today": "a chef with not much in yet",
    "needs": "a restaurant by the sea in California, before opening",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WINDOW, BOOTH, PUP = W.TEAMS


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


def pup(w):
    c = at(60, 640, 300); f = W.unit(at(0.18, -0.38, 0.9)); s, u = hd(w, c, f, (176, 166, 172), 300, (35, 26, 35), lambda i, d: W.BLUE if i % 29 == 0 else PUP)
    for m in (-1, 1):
        for r, n, k, C in ((50, 11, 40, W.BLUE), (16, 4, 40, WINDOW)):
            for i in range(n):
                a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "eye"; w.plate(c + s * m * 92 + u * 44 + f * 164 + o * r, W.unit(f + s * m * 0.4), W.unit(o), (math.tau * r / n * 0.88, 28, k), C)
        lump(w, c + s * m * 42 - u * 52 + f * 176, s, u, f, (58, 48, 48), 32, 28, lambda i, d: PUP, "cheek")
        w.part = "ear"; rd(w, [c + s * m * (172 + 8 * k) - u * (4 + 20 * k) - f * 10 for k in range(5)], 34, 30, 21, PUP)
        for g in range(4):
            e = c + s * m * 82 - u * (46 + 12 * g) + f * 208; d = W.unit(s * m - u * (0.05 + 0.2 * g) + f * 0.2); w.part = "whisker"; rd(w, [e + d * (18 + 25 * k) for k in range(8)], 13, 13, 25, W.BLUE)
    lump(w, c - u * 14 + f * 214, s, u, f, (36, 26, 26), 16, 24, lambda i, d: WINDOW, "nose")
    P = curve([at(-360, -540, -120), at(-600, -260, -60), at(-600, 160, 20), at(-400, 480, 110), at(-120, 590, 200)], 570, 900, 21); tube_(w, P, [(0, 70), (0.2, 150), (0.6, 178), (1, 142)], "body", 42, 26, lambda t, f1, i, q: W.BLUE if (3 * i + 4 * q) % 23 == 0 else PUP, Z)
    for q, (A, Bq) in enumerate(((at(-520, 300, 240), at(-270, -20, 560)), (at(190, 520, 380), at(330, 250, 480)))):   # both elbows on the table
        w.part = "flipper"; rd(w, list(curve([A, (A + Bq) / 2 + Z * 90, Bq], 540, 900, 24)), 120, 40, 23, lambda k, *_: W.BLUE if k % 6 == 5 else PUP, taper=lambda t: 1.2 - 0.6 * t)
    for g in (-1, 1):
        w.part = "flipper"; rd(w, [at(-350 + 26 * k, -560 - 24 * k + 16 * g * k, -90 + 26 * k) for k in range(8)], 70, 30, 32, PUP)


def table(w):                                                              # it's got the view
    for r, n, y in ((560, 60, -40), (640, 66, -40)):
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = at(0, y) + o * r; w.part = "table"; w.plate(p, Y, o, (math.tau * r / n * 0.9, 62, 74), W.BLUE if r == 640 else WINDOW)
    slab(w, "menu", at(560, 130, 330), X * 200 - Z * 90, Y * 260, 5, 7, ANY, lambda i, j: W.BLUE if j % 2 and 0 < i < 4 else BOOTH, 26)
    slab(w, "menu", at(740, 130, 330), X * 160 + Z * 120, Y * 260, 5, 7, ANY, lambda i, j: W.BLUE if j % 2 and 0 < i < 4 else BOOTH, 26)
    for x, z in ((-560, 330), (-640, 240)):
        for j in range(4):
            for i in range(9):
                a = i / 9 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "pot"; w.plate(at(x, 10 + 40 * j, z) + o * (40 - 3 * j), o, Y, (25, 22, 35), W.BLUE if j == 3 else BOOTH)


def booth(w):
    for j in range(13):                                                    # buttoned, with a high back
        for i in range(31):
            a = math.radians(-14 + 208 * i / 30); y = -560 + 78 * j; R = 830; p = at(R * math.cos(a), y, -R * math.sin(a) * 0.72 - 40); w.part = "back"
            if 560 < np.linalg.norm(p) < 1106:
                w.plate(p, W.unit(at(-math.cos(a), 0, math.sin(a))), Y, (84, 20, 70), W.BLUE if (i + 2 * j) % 5 == 0 else BOOTH)
    for j in range(3):
        for i in range(31):
            a = math.radians(-14 + 208 * i / 30); R = 760 - 82 * j; p = at(R * math.cos(a), -600, -R * math.sin(a) * 0.72 + 30); w.part = "seat"
            if 540 < np.linalg.norm(p) < 1106:
                w.plate(p, Y, W.unit(at(math.cos(a), 0, -math.sin(a))), (76 - 7 * j, 24, 74), W.BLUE if i % 6 == 0 else BOOTH)
    for q in range(5):                                                     # the sea, doing its best
        w.part = "wave"; rd(w, [at(-700 + 50 * k, 560 + 58 * q + 26 * math.sin(k * 0.8 + q), -560) for k in range(29)], 38, 44, 48, lambda k, *_, q=q: W.BLUE if (k + q) % 4 == 0 else WINDOW)
    for m in (-1, 0, 1):
        w.part = "bar"; rd(w, [at(520 * m, 480 + 45 * k, -500) for k in range(13)], 40, 40, 42, W.BLUE)


def build(w):
    pup(w)
    table(w)
    booth(w)
    B.first(w, "eye", "nose", "cheek", "whisker", "ear", "head", "flipper", "menu", "pot", "body", "table", "bar", "wave", "seat", "back")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(180, 640, 1240).tolist(), "target": at(40, 600, 280).tolist(), "fov": 76},
    "menu": {"pos": at(760, 240, 1160).tolist(), "target": at(420, 160, 240).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Anemone", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Krill", "Time"), ("Gull", "Charge"), ("Crab", "Space"))]
HIVES = []
