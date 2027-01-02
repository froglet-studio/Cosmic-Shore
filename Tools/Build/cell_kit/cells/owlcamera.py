"""A speed camera at the side of the motorway, with the core for the lens, and an owl looking in at the top.

It was doing nothing. It was doing nought.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "owlcamera"
SEED = 1694
NAME = "It Would Like to Pay by Post"
DESCRIPTION = "There's a man and it's his job. He watches the motorway, all night, there's forty screens. And it's four in the morning, and there's a lorry, and there's a lorry. And then number twelve's gone funny. And he's looked, and it's a face. It's a great big white face like a plate, and it's got two black eyes, and it's upside down. Well, he's had his flask over. And it goes away. And then it comes back from the other side. It's an owl. It's landed on the camera for a sit down, and it's thought, there's something in here. And it's had its beak on the glass. It's tapping. And the camera's an automatic one, so it's took its picture. It's took its picture eleven times. It's got its wings out in one of them. And they've sent it a letter, for a joke, at the office. It says you were observed at the junction with the A14, at nought miles an hour, without a seat belt. It's still up on the wall."
SUBJECT = "A barn owl, Tyto alba, perched on a motorway traffic camera looking upside down into the lens and photographed by it."
PARTS = {"nucleus": "Andtheyreoff", "membrane": "Signforhim", "cytoplasm": ("Feather", "even"), "sky": "Twittwoisfour"}
ORIGIN = {
    "maker": "a living barn owl, and a motorway with cameras on it",
    "today": "a man with forty screens",
    "needs": "the side of a motorway near Huntingdon, at four in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROAD, CAMERA, OWL = W.TEAMS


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


def owl(w):
    P = curve([at(0, 990, -210), at(0, 900, -40), at(0, 800, 110)], 600, 1080, 21); tube_(w, P, [(0, 110), (0.6, 158), (1, 136)], "owl", 40, 24, lambda t, f, i, q: W.BLUE if (2 * i + 3 * q) % 11 == 0 else OWL, X)
    c = at(20, 690, 300); f = W.unit(at(0.04, -0.18, 0.98)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s)       # a great big white face like a plate, and it's upside down
    for i in range(300):
        a = i * W.GOLDEN; r = 196 * math.sqrt((i + 0.5) / 300); x, y = r * math.cos(a), r * math.sin(a); lobe = 1.0 + 0.20 * abs(math.cos(a)) - 0.22 * (math.sin(a) < -0.80); p = c + s * x * lobe + u * y + f * (96 - 0.0021 * r * r); w.part = "face"; edge = r > 178
        w.plate(p, W.unit(f + (s * x + u * y) * 0.0016), W.unit(s * x + u * y + s * 0.1), (24, 28, 24), W.BLUE if abs(x) < 9 and y > -60 else CAMERA if edge else OWL)
    for m in (-1, 1):
        eye_(w, c + s * m * 82 + u * -14 + f * 104, f, u, 74, CAMERA)
        w.part = "leg"; rd(w, [at(70 * m, 800 - 24 * k, -60 + 6 * k) for k in range(8)], 50, 46, 24, OWL)
        for q in range(12):                                                # it's got its wings out in one of them
            a = math.radians(52 - 9 * q); o = at(m * math.cos(a), math.sin(a), 0.04); n = 25 - abs(q - 4); w.part = "wing"; b = at(150 * m, 830 - 12 * q, 20 - 7 * q); rd(w, [hold(b + o * (30 + 30 * k), 500, 1118) for k in range(n) if np.linalg.norm(b + o * (30 + 30 * k)) < 1100], 46, 24, 30, lambda k, *_: W.BLUE if k % 6 == 5 else OWL, normal=Z, taper=lambda t: 0.85 + 0.55 * t)
    w.part = "beak"; rd(w, [c + u * (-6 + 19 * k) + f * (122 + 9 * k) for k in range(4)], 44, 40, 20, CAMERA, taper=lambda t: 1.15 - 0.7 * t)


def camera(w):
    for r, n, z, k, C in ((470, 54, 330, 44, CAMERA), (520, 58, 230, 48, W.BLUE), (520, 58, 130, 48, CAMERA)):   # there's something in here
        for i in range(n):
            a = i / n * math.tau; w.part = "lens"; w.plate(ring(a, r, z), ring(a, 1), Z, (math.tau * r / n * 0.86, 30, 84), C)
    for i in range(-10, 11):
        for j in range(-10, 11):
            if max(abs(i), abs(j)) > 8 or math.hypot(i, j) > 9.2:
                p = at(60 * i, 60 * j, 70); w.part = "case"
                if np.linalg.norm(p) > 500 and np.linalg.norm(p) < 1100:
                    w.plate(p, Z, X, (56, 28, 56), W.BLUE if max(abs(i), abs(j)) == 10 and (i + j) % 4 == 0 else CAMERA)
        for j in range(8):
            for m in (-1, 1):
                p = at(620 * m, 60 * i, 30 - 60 * j); w.part = "case"; w.plate(p, X, Y, (56, 24, 56), W.BLUE if j == 7 or i % 5 == 0 else CAMERA) if np.linalg.norm(p) < 1100 else None
    w.part = "pole"; rd(w, [at(0, -660 - 30 * k, -60) for k in range(14)], 110, 110, 30, lambda k, *_: W.BLUE if k % 4 == 1 else ROAD)


def road(w):                                                               # there's a lorry, and there's a lorry
    for i in range(-13, 14):
        for j in range(-13, 14):
            p = at(80 * i, -760 - 0.00006 * (80 * i) ** 2, 80 * j); w.part = "road"
            if np.linalg.norm(p) < 1104:
                w.plate(p, Y, X, (75, 16, 75), W.BLUE if i in (-9, 9) or (abs(i) in (3, 6) and j % 3) else ROAD)
    for q, (x, z, L) in enumerate(((-600, 420, 5), (-360, 700, 3), (360, 690, 3), (610, 420, 5), (0, 760, 3))):
        for g in range(L):
            for v in range(3 if L > 3 else 2):
                for e in (-1, 1):
                    p = at(x + 34 * e, -700 + 58 * v, z + 58 * (g - L / 2)); w.part = "lorry"
                    if np.linalg.norm(p) < 1106:
                        w.plate(p, Z, Y, (62, 52, 52), W.BLUE if g == L - 1 and v == 0 else OWL if g == L - 1 else ROAD)


def build(w):
    owl(w)
    camera(w)
    road(w)
    B.first(w, "eye", "beak", "face", "lens", "leg", "owl", "wing", "case", "pole", "lorry", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, 640, 1260).tolist(), "target": at(0, 560, 240).tolist(), "fov": 76},
    "low": {"pos": at(-560, -240, 1200).tolist(), "target": at(-140, 60, 100).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Mouse", "Time"), ("Hare", "Charge"), ("Fox", "Space"))]
HIVES = []
