"""A mountain goat in a bag on the end of a rope, going over the mountains with a scarf on its eyes and the core under its feet.

It can't see it but it knows.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goatsling"
SEED = 1780
NAME = "It Is Better if You Do Not Look Down"
DESCRIPTION = "There's a national park in America and there's mountain goats in it that shouldn't be. Somebody brought them for a present. And they've got the taste for salt, there's none up there, so they follow people. They want your socks. They want the handle of your stick. They've been stood outside of the toilet. So they've got to go and live at some other mountains where it's allowed. And they've sent a helicopter. There's a man gets down, he's called a mugger, that's his job, and he puts a scarf on its eyes and a bit of hosepipe on its horns, and it goes in a bag with its feet out. And up it goes. And it's gone all quiet. It's a goat. It's never once been anywhere it couldn't stand on. It's got its feet going, a bit, just in case. And there's another mountain coming. It'll be fine. There's a lick there, it's been put out specially."
SUBJECT = "a blindfolded mountain goat carried in a sling under a helicopter to new mountains"
PARTS = {"nucleus": "Notthroughthedoor", "membrane": "Hehasgotthebottom", "cytoplasm": ("Pappus", "propeller"), "sky": "Hedoeswave"}
ORIGIN = {
    "maker": "a living mountain goat with a scarf on",
    "today": "a man whose job is called mugger",
    "needs": "two lots of mountains in the west of America, and the air in between",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BAG, MOUNTAIN, GOAT = W.TEAMS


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


def goat(w):
    P = curve([at(-560, 470, 60), at(-400, 590, 80), at(0, 640, 100), at(380, 590, 130)], 590, 900, 20); tube_(w, P, [(0, 130), (0.3, 178), (0.75, 186), (1, 140)], "body", 40, 26, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else BAG if 0.24 < t < 0.80 and i % 14 != 0 else GOAT if not 0.24 < t < 0.80 else W.BLUE, Z)
    c = at(560, 620, 260); f = W.unit(at(0.52, -0.42, 0.74)); s, u = hd(w, c, f, (128, 128, 152), 230, (31, 26, 31), lambda i, d: BAG if -0.02 < d[1] < 0.52 and d[2] > -0.45 else W.BLUE if i % 17 == 0 else GOAT)
    w.part = "muzzle"
    for g in range(5):
        R = 84 - 6 * g
        for i in range(11):
            a = i / 11 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "muzzle"; w.plate(c + f * (126 + 29 * g) - u * (34 + 5 * g) + o * R, o, f, (math.tau * R / 11 * 0.88, 25, 28), W.BLUE if g == 4 else GOAT)
    lump(w, c + f * 268 - u * 56, s, u, f, (46, 34, 24), 20, 25, lambda i, d: MOUNTAIN, "nose")
    for g in range(7):                                                     # and a beard
        w.part = "beard"; rd(w, [c + f * (60 + 20 * g) - u * (142 + 28 * k) for k in range(5 - abs(g - 3))], 19, 34, 28, W.BLUE)
    for m in (-1, 1):
        H = curve([c + s * m * 52 + u * 120 - f * 10, c + s * m * 66 + u * 250 - f * 60, c + s * m * 80 + u * 330 - f * 190], 600, 1105, 24); w.part = "horn"; rd(w, H, 46, 46, 25, lambda k, *_: W.BLUE if k < 9 else BAG, taper=lambda t: 1.15 - 0.3 * t)
        w.part = "ear"; rd(w, [c + s * m * (124 + 24 * k) + u * (70 - 10 * k) - f * 60 for k in range(5)], 48, 28, 26, GOAT, normal=f, taper=lambda t: 1.1 - 0.6 * t)
        w.part = "knot"; rd(w, [c - f * 120 + s * m * (20 + 24 * k) + u * (30 - 26 * k) for k in range(5)], 44, 28, 32, lambda k, *_: W.BLUE if k == 4 else BAG)
    for x, z, sw in ((-600, 170, -60), (-510, -110, 50), (520, -90, -70), (580, 210, 60)):       # just in case
        L = curve([at(x, 370, z), at(x * 1.04 + sw * 0.3, 90, z), at(x * 1.0 + sw, -190, z), at(x * 1.02 + sw * 2.2, -420, z)], 500, 1000, 22); tube_(w, L, [(0, 112), (0.4, 92), (0.62, 50), (1, 44)], "leg", 31, 25, lambda t, f1, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else GOAT, Z)
        lump(w, at(x * 1.02 + sw * 2.3, -462, z), X, Y, Z, (58, 36, 58), 24, 30, lambda i, d: MOUNTAIN, "hoof")


def sling(w):
    top = at(-20, 1070, 60)
    for x, z in ((-420, 220), (-400, -80), (320, 240), (320, -60)):
        A = at(x, 735, z); n = int(np.linalg.norm(top - A) / 27); w.part = "strap"; rd(w, [A + (top - A) * (k + 1) / (n + 2) for k in range(n)], 46, 30, 25, lambda k, *_: W.BLUE if k % 5 == 0 else BAG, normal=Z)
    for i in range(10):
        a = i / 10 * math.tau; w.part = "hook"; w.plate(top + X * 44 * math.cos(a) + Y * 44 * math.sin(a) - Y * 24, X * math.cos(a) + Y * math.sin(a), Z, (26, 28, 40), W.BLUE)


def mountains(w):
    for x, z, h, r in ((0, 40, 360, 380), (-520, -260, 420, 300), (540, -280, 460, 300), (-680, 250, 300, 230), (700, 230, 290, 220), (120, 470, 230, 200)):
        n = int(h / 40)
        for j in range(n):
            t = j / (n - 1); R = r * (1 - 0.94 * t); m = max(4, int(math.tau * R / 56))
            for i in range(m):
                a = (i + 0.5 * (j % 2)) / m * math.tau; o = X * math.cos(a) + Z * math.sin(a); jag = 1 + 0.12 * math.sin(3 * a + x); p = at(x, -960, z) + o * R * jag + Y * h * t; w.part = "peak"
                if 500 < np.linalg.norm(p) < 1110:
                    w.plate(p, W.unit(o * h + Y * r), Y, (math.tau * R / m * 0.88, 26, 44), W.BLUE if t + 0.12 * math.sin(4 * a) > 0.60 else MOUNTAIN)
    for q in range(5):                                                     # and a bit of a breeze
        w.part = "wind"; rd(w, [at(-980 + 44 * k, 300 - 150 * q + 26 * math.sin(k * 0.6 + q), -470) for k in range(12 + 4 * (q % 2))], 26, 24, 38, lambda k, *_: W.BLUE if k % 4 == 0 else BAG)


def build(w):
    goat(w)
    sling(w)
    mountains(w)
    B.first(w, "nose", "horn", "muzzle", "beard", "ear", "knot", "head", "hook", "strap", "hoof", "leg", "body", "peak", "wind")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(640, 560, 1220).tolist(), "target": at(360, 520, 240).tolist(), "fov": 78},
    "feet": {"pos": at(-420, -120, 1120).tolist(), "target": at(-160, -160, 120).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Kestrel", "Time"), ("Butterfly", "Charge"), ("Bee", "Space"))]
HIVES = []
