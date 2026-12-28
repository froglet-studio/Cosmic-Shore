"""A bear cub asleep along the top shelf of a supermarket fridge, with the core for whatever was on offer.

It's put its arm down one side.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bearfridge"
SEED = 1771
NAME = "Can You Reach Me One From the Back"
DESCRIPTION = "It's a very hot day and there's a bear cub come in to the supermarket. The doors open on their own, it's not to know. And it's gone past the bread, and it's got to the fridges, and there's a door been left. Well, it's put its face in. And it was lovely. So it's put the rest of it in. And it's gone up a shelf, and it's moved the semi skimmed along, and it's gone to sleep. There's a lady come for a pint of milk. She's got her hand in and she's felt about and she's thought, that's a funny yoghurt. And she's looked. And she's shut the door, ever so gently, and gone and found somebody with a badge. They've let it have its sleep out. They've put a sign on. It says this fridge is not working, but it is."
SUBJECT = "a black bear cub asleep on a shelf in a supermarket refrigerator among milk cartons"
PARTS = {"nucleus": "Shutthatdoor", "membrane": "Justtheonebiscuit", "cytoplasm": ("Snowflake", "even"), "sky": "Halfwayisfar"}
ORIGIN = {
    "maker": "a living bear cub that was too hot",
    "today": "a supermarket with doors that open on their own",
    "needs": "a mountain town in California, in August",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FRIDGE, MILK, BEAR = W.TEAMS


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


def bear(w):
    P = curve([at(-660, 60, 90), at(-600, 380, 90), at(-340, 600, 120), at(40, 670, 170)], 590, 900, 20); tube_(w, P, [(0, 150), (0.35, 188), (0.8, 170), (1, 140)], "body", 40, 26, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 26 == 0 else BEAR, Z)
    c = at(310, 640, 300); f = W.unit(at(0.22, -0.46, 0.86)); s, u = hd(w, c, f, (182, 166, 160), 300, (34, 26, 34), lambda i, d: W.BLUE if i % 37 == 0 else BEAR)
    lump(w, c - u * 40 + f * 150, s, u, f, (84, 66, 80), 60, 29, lambda i, d: W.BLUE, "muzzle", 28)
    lump(w, c - u * 14 + f * 226, s, u, f, (34, 24, 24), 14, 24, lambda i, d: FRIDGE, "nose")
    for m in (-1, 1):                                                      # shut
        w.part = "eye"; rd(w, [c + s * m * (38 + 20 * k) + u * (44 - 13 * math.sin(k / 4 * math.pi)) + f * (160 - 5 * k) for k in range(5)], 24, 40, 21, FRIDGE)
        lump(w, c + s * m * 134 + u * 128 - f * 6, s, u, f, (62, 60, 34), 40, 29, lambda i, d: W.BLUE if d[2] > 0.3 and math.hypot(d[0], d[1]) < 0.6 else BEAR, "ear")
    for K, tag in ((( at(400, 520, 210), at(610, 330, 300), at(660, 60, 370)), "arm"), ((at(-620, 0, 170), at(-690, -230, 250), at(-590, -420, 320)), "leg")):
        A = curve(list(K), 580, 900, 20); tube_(w, A, [(0, 106), (1, 74)], tag, 35, 25, lambda t, f1, i, q: W.BLUE if (3 * i + 5 * q) % 26 == 0 else BEAR, Z)
        e = K[-1]; d = W.unit(K[-1] - K[-2]); o = W.unit(np.cross(d, Z)); lump(w, e + d * 30, o, d, Z, (88, 74, 72), 60, 30, lambda i, q: W.BLUE if q[2] > 0.72 else BEAR, "paw")
        for g in range(4):
            w.part = "claw"; rd(w, [e + d * (100 + 20 * k) + o * 34 * (g - 1.5) + Z * 24 for k in range(3)], 18, 24, 20, W.BLUE)


def carton(w, c, wd, h, look, tag="carton"):
    """a pint of it, with a gable"""
    n = max(2, round(h / 46)); m = max(2, round(wd / 44))
    slab(w, tag, c + Z * wd * 0.42, X * wd, Y * h, m, n, ANY, look, 44)
    for q in (-1, 1):
        slab(w, tag, c + X * q * wd * 0.5, Z * wd * 0.8, Y * h, m, n, ANY, look, 34)
    w.part = tag + "top"; rd(w, [c + Y * (h * 0.5 + 34) + X * (g - (m - 1) / 2) * wd / m for g in range(m)], 60, 34, wd / m * 0.94, W.BLUE)


def shop(w):
    for x, y, h, wd in ((760, 300, 190, 120), (905, 290, 150, 104), (860, -80, 200, 118), (730, -400, 180, 118), (880, -410, 200, 118), (-880, 330, 180, 118), (-880, -80, 190, 118), (-880, -420, 180, 118), (560, -690, 170, 118), (400, -690, 190, 118), (-560, -690, 180, 118), (-400, -690, 170, 118), (-200, -690, 190, 118), (0, -690, 170, 118), (200, -690, 180, 118)):
        carton(w, at(x, y, 170), wd, h, lambda i, j: W.BLUE if j == 1 else MILK)
    for y, x0, x1 in ((-810, -720, 720), (-545, 640, 960), (-545, -960, -800), (-205, 760, 1010), (-205, -1010, -790), (170, 680, 1030), (200, -1010, -800)):
        n = max(3, round((x1 - x0) / 66))
        slab(w, "shelf", at((x0 + x1) / 2, y, 90), X * (x1 - x0), Z * 330, n, 5, ANY, lambda i, j: W.BLUE if j == 4 and i % 2 else FRIDGE, 32)
    for x in (-1010, 1035):                                                # and the sides of it
        for j in range(17):
            for i in range(4):
                p = at(x, -560 + 64 * j, -130 + 84 * i); w.part = "side"
                if 500 < np.linalg.norm(p) < 1112:
                    w.plate(p, X, Y, (76, 30, 58), W.BLUE if j % 6 == 0 else FRIDGE)
    for j in range(9):                                                     # the cold comes out of the back
        w.part = "back"; rd(w, [at(-780 + 62 * k, 560 - 140 * j, -600) for k in range(26)], 44, 26, 56, lambda k, *_: W.BLUE if k % 5 == 0 else FRIDGE)
    w.part = "handle"; rd(w, [at(1000, -140 + 34 * k, 270) for k in range(9)], 40, 40, 32, W.BLUE)


def build(w):
    bear(w)
    shop(w)
    B.first(w, "nose", "eye", "muzzle", "claw", "ear", "head", "paw", "arm", "leg", "body", "cartontop", "carton", "handle", "shelf", "side", "back")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 600, 1260).tolist(), "target": at(180, 560, 260).tolist(), "fov": 78},
    "milk": {"pos": at(620, -520, 1080).tolist(), "target": at(200, -560, 120).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Mouse", "Time"), ("Bee", "Charge"), ("Moth", "Space"))]
HIVES = []
