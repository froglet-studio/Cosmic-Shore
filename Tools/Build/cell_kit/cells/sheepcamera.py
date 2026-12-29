"""A sheep on a hill with a camera on its back, and the core underneath, looking at the sea.

It isn't on the map. It's making the map.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sheepcamera"
SEED = 1671
NAME = "They Said They Would Send a Car"
DESCRIPTION = "There's some islands, they've got seventy thousand sheep and fifty thousand people. And there's a lady, she's gone on the computer to look at her house, and it's not there. It's just green. The car hadn't been. They'd done everywhere else, they'd done the moon. So she's got a sheep. She's gone and asked the farmer which one's sensible, and he's had to have a think. And she's got one of those cameras that looks all ways at once and she's put it on his back with a strap. And off he goes. So you can go on there now and it's a bit of a hill. And it's a gate. And then it's quite a long time looking at some grass. You go round, and there's the sea, and there's a sheep. And if you look straight down you can see his ears. And they rang up after that, the people with the car, and they said, all right, all right. And they came. And he'd already done the best bits."
SUBJECT = "Sheep View, a sheep with a panoramic camera on its back mapping the Faroe Islands"
PARTS = {"nucleus": "Onemorerow", "membrane": "Geese", "cytoplasm": ("Pappus", "even"), "sky": "Hundredandfour"}
ORIGIN = {
    "maker": "a living sheep, and a lady who can't find her house",
    "today": "a farmer who knows which one's sensible",
    "needs": "the Faroe Islands, on a clear day",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HILL, CAMERA, SHEEP = W.TEAMS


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


def sheep(w):
    for q, (x, y, z, r) in enumerate(((330, 690, 60, 236), (60, 740, 80, 246), (-200, 710, 110, 232), (170, 640, 190, 200), (-60, 650, 230, 196))):    # which one's sensible
        n = int(12.57 * r * r / 1500); w.part = "wool"
        for i, d in enumerate(W.fibonacci(n)):
            p = at(x, y, z) + d * r * (1 + 0.06 * (i % 3 == 0))
            if 496 < np.linalg.norm(p) < 1104 and all(np.linalg.norm(p - at(*o[:3])) > o[3] - 8 for o in ((330, 690, 60, 236), (60, 740, 80, 246), (-200, 710, 110, 232), (170, 640, 190, 200), (-60, 650, 230, 196)) if o[:2] != (x, y)):
                w.plate(p, d, W.unit(np.cross(d, Z) + X * 0.01), (33, 20, 33), W.BLUE if i % 8 == 0 else SHEEP)
    c = at(-520, 700, 340); f = W.unit(at(-0.70, -0.42, 0.62)); s, u = hd(w, c, f, (100, 104, 116), 180, (32, 18, 32), lambda i, d: W.BLUE if i % 13 == 0 else CAMERA); w.part = "muzzle"; ball(w, c + f * 126 - u * 10, (s, u, f), (68, 62, 92), 84, (28, 17, 28), lambda i, d: W.BLUE if d @ f > 0.5 else CAMERA)
    for m in (-1, 1):
        eye_(w, c + s * m * 84 + u * 34 + f * 50, W.unit(s * m + f * 0.5), u, 48, SHEEP); w.part = "ear"; rd(w, [c + s * m * (106 + 25 * i) + u * (30 - 13 * i) - f * 16 for i in range(6)], 62, 26, 27, lambda i, *_: W.BLUE if i == 2 else CAMERA, normal=u, taper=lambda t: 0.8 + 0.5 * math.sin(3 * t)); w.part = "horn"
        rd(w, [hold(c + s * m * (70 + 66 * math.sin(0.42 * i)) + u * (104 + 58 * math.sin(0.42 * i + 0.4)) - f * (20 + 62 * (1 - math.cos(0.42 * i))), 500, 1115) for i in range(9)], 44, 40, 26, lambda i, *_: W.BLUE if i % 2 else SHEEP, taper=lambda t: 1.3 - 0.7 * t)
        for x, z in ((-330, 160), (430, 110)):
            w.part = "leg"; L = curve([at(x, 520, z + 90 * m), at(x * 1.55, 260, z + 100 * m), at(x * 1.65, -40, z + 104 * m), at(x * 1.55, -400, z + 104 * m)], 560, 900, 23); w.rod(list(L), 62, 56, 23, lambda i, *_: W.BLUE if i % 6 == 5 or i > len(L) - 3 else CAMERA, taper=lambda t: 1.25 - 0.4 * t)
    i0 = c + u * 118 + f * 10; w.part = "fringe"; ball(w, i0 - f * 26, (s, u, f), (92, 50, 72), 46, (30, 20, 30), lambda i, d: SHEEP)


def camera(w):
    b = at(70, 960, 80); w.part = "ball"                                   # that looks all ways at once
    ball(w, b + Y * 62, (X, Y, Z), (76, 66, 76), 60, (28, 18, 28), lambda i, d: W.BLUE if d @ Y > 0.55 or i % 3 == 0 else CAMERA); w.part = "lens"
    for q in range(8):
        a = q / 8 * math.tau; o = at(math.cos(a), 0.2, math.sin(a)); w.plate(b + Y * 62 + o * 92, W.unit(o), Y, (34, 34, 34), W.BLUE)
    for x in (-60, 60):                                                    # and she's put it on his back with a strap
        for m in (-1, 1):
            w.part = "strap"; rd(w, [at(70 + x, 740 + 266 * math.cos(math.radians(a)), 90 + 268 * m * math.sin(math.radians(a)) + (60 if m > 0 else 0) * math.sin(math.radians(a))) for a in range(14, 124, 7)], 44, 24, 32, lambda i, *_: W.BLUE if i % 4 == 0 else CAMERA, normal=None)


def island(w):
    for i in range(760):
        a = i * W.GOLDEN; r = 1020 * math.sqrt((i + 0.5) / 760); x, z = r * math.cos(a), r * math.sin(a); y = -500 + 0.00012 * x * z - 0.00016 * r * r + 34 * math.sin(x / 150) * math.cos(z / 170); p = at(x, y, z); w.part = "hill"
        if 505 < np.linalg.norm(p) < 1104:
            w.plate(p, W.unit(Y + X * 0.25 * math.cos(x / 150)), X, (60, 24, 60), W.BLUE if i % 11 == 0 else HILL)
        if i % 9 == 0 and 560 < np.linalg.norm(p) < 1020:
            for g in (-1, 0, 1):
                w.part = "grass"; w.plate(p + at(24 * g, 56, 0), Z, W.unit(Y + X * 0.35 * g), (15, 18, 62), HILL)
    for q, (x, z, k) in enumerate(((760, 260, 1), (-800, -120, -1), (640, 620, 1))):   # with grass on
        b = at(x, -560 - 60 * (q == 2), z); w.part = "cottage"
        for i in range(4):
            for j in range(3):
                p = b + at(48 * i - 72, 44 * j + 20, 74); w.plate(p, Z, Y, (44, 22, 40), W.BLUE if (i, j) in ((1, 0), (3, 1)) else CAMERA) if np.linalg.norm(p) < 1106 else None
            for m in (-1, 1):
                for j in range(2):
                    p = b + at(48 * i - 72, 166 + 36 * (1 - j), m * (24 + 44 * j)); w.part = "turf"; w.plate(p, W.unit(at(0, 1, m * 0.8)), X, (44, 26, 50), HILL) if np.linalg.norm(p) < 1106 else None; w.part = "cottage"


def build(w):
    sheep(w)
    camera(w)
    island(w)
    B.first(w, "eye", "lens", "ball", "strap", "horn", "ear", "muzzle", "fringe", "head", "wool", "leg", "cottage", "turf", "grass", "hill")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-760, 760, 1200).tolist(), "target": at(-380, 680, 240).tolist(), "fov": 80},
    "back": {"pos": at(620, 900, 900).tolist(), "target": at(80, 760, 80).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Tern", "Time"), ("Beetle", "Charge"), ("Butterfly", "Space"))]
HIVES = []
