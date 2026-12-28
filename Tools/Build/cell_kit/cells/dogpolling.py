"""Three dogs round a ballot box with the core in it, all watching the same door.

They've been told to wait.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dogpolling"
SEED = 1819
NAME = "They Would Have All Voted for Him"
DESCRIPTION = "It's the church hall, and it's a polling station for the day, and you can't take your dog in. So they're outside. There's a rail, and they've all been tied to it. There's a big one and a stout one and one that's mostly hair. And they've none of them been introduced. And they're all looking at the door. And somebody comes out, and they all stand up. And it isn't theirs, it's just a man, and they all sit down again. And then it's hers. And she's gone mad. You'd think the woman had been to sea. She'd been four minutes, she'd put a cross on a bit of paper. And the other two are pleased for her. But you can see them thinking. And there's a feller up for the council, he's stood there with his rosette on, and every one of them dogs has had a sniff of him. And he said, it's going well, this."
SUBJECT = "dogs tied up outside a polling station on election day"
PARTS = {"nucleus": "Onceroundtheblock", "membrane": "Foam", "cytoplasm": ("Paw", "even"), "sky": "Alwaysasurprise"}
ORIGIN = {
    "maker": "three living dogs who have been told to wait",
    "today": "somebody with a very short pencil",
    "needs": "a church hall, on a Thursday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HALL, ROSETTE, DOGS = W.TEAMS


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


def dog_(w, c, f, k, DOG, DARK, long=5, ear=1):
    """a dog's head: c its middle, f where it looks, k how big, ear 1 hangs down and -1 stands up"""
    s, u = hd(w, c, f, (140 * k, 134 * k, 134 * k), int(230 * k), (31 * max(k, 0.8), 26, 31 * max(k, 0.8)), lambda i, d: W.BLUE if abs(d[0]) < 0.2 and d[1] > 0 else DOG)
    for m in (-1, 1):
        eye_(w, c + s * m * 66 * k + u * 32 * k + f * 114 * k, W.unit(f + s * m * 0.4), u, 52 * k, DARK); w.part = "ear"
        rd(w, [c + s * m * (128 + 14 * j) * k + u * (70 - 30 * j) * k for j in range(7)] if ear > 0 else [c + s * m * (76 + 5 * j) * k + u * (138 + 27 * j) * k for j in range(5)], 72 * k, 32, 29 * k, lambda j, *_: W.BLUE if j % 3 == 2 else DOG, taper=(lambda t: 0.8 + 0.4 * t) if ear > 0 else (lambda t: 1.2 - 0.9 * t), normal=f)
    for g in range(long):
        R = (68 - 4 * g) * k
        for i in range(10):
            a = i / 10 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "muzzle"; w.plate(c + f * (122 + 27 * g) * k - u * 34 * k + o * R, o, f, (math.tau * R / 10 * 0.88, 26, 26 * k), W.BLUE)
    lump(w, c + f * (112 + 27 * long) * k - u * 14 * k, s, u, f, (40 * k, 30 * k, 26 * k), 13, 25, lambda i, d: DARK, "nose"); return s, u

def sitter(w, m, x, k, y0, ear):
    """one of them, sat down side-on and looking at the door"""
    B0 = curve([at(m * (x + 40 * k), y0 - 560 * k, 60), at(m * (x + 90 * k), y0 - 330 * k, 60), at(m * (x + 40 * k), y0 - 90 * k, 90), at(m * x, y0, 110)], 560, 1080, 20); tube_(w, B0, [(0, 190 * k), (0.4, 156 * k), (1, 92 * k)], "body", 36, 22, lambda t, a, i, q: W.BLUE if (2 * i + 3 * q) % 13 == 0 else DOGS, Z)
    for z in (-60, 150):
        F = curve([at(m * (x - 60 * k), y0 - 250 * k, z + 30), at(m * (x - 110 * k), y0 - 470 * k, z + 30), at(m * (x - 110 * k), y0 - 700 * k, z + 30)], 520, 1090, 20); tube_(w, F, [(0, 56 * k), (1, 42 * k)], "leg", 29, 25, lambda t, a, i, q: DOGS, Z); w.part = "leg"
        lump(w, at(m * (x - 140 * k), y0 - 725 * k, z + 30), X, Y, Z, (62 * k, 32, 48 * k), 20, 28, lambda i, d: W.BLUE, "paw")
    lump(w, at(m * (x + 40 * k), y0 - 590 * k, 190), X, Y, Z, (150 * k, 110 * k, 60), 46, 34, lambda i, d: DOGS, "haunch", 26)
    w.part = "tail"; rd(w, [at(m * (x + (190 + 30 * j) * k), y0 - (660 - 6 * j * j) * k, 40) for j in range(8)], 44 * k, 36, 32, DOGS, taper=lambda t: 1.1 - 0.5 * t)
    w.part = "collar"
    for i in range(12):
        a = i / 12 * math.tau; v = X * math.cos(a) + Z * math.sin(a); w.plate(at(m * (x + 6), y0 - 46 * k, 100) + v * 116 * k, v, Y, (math.tau * 116 * k / 12 * 0.9, 60, 44), ROSETTE)
    dog_(w, at(m * (x - 14 * k), y0 + 130 * k, 170), W.unit(at(-m * 0.80, -0.06, 0.60)), 1.5 * k, DOGS, HALL, long=4, ear=ear)


def third(w):                                                              # and one that's mostly hair
    c = at(0, 780, 110); s, u = dog_(w, c, W.unit(at(0.10, -0.42, 0.90)), 1.45, DOGS, HALL, long=3, ear=1)
    for q in range(13):
        a = math.radians(-30 + 20 * q); o = s * math.cos(a) + u * math.sin(a); w.part = "hair"; rd(w, [c + o * (222 + 30 * k) - Y * 4 * k * k for k in range(4 + q % 2)], 56, 44, 29, lambda k, *_: W.BLUE if k == 3 else DOGS, normal=Z)
    for m in (-1, 1):
        w.part = "paw"; lump(w, at(240 * m, 560, 230), X, Y, Z, (84, 52, 70), 34, 30, lambda i, d: W.BLUE if d[2] > 0.7 else DOGS, "paw")


def box(w):                                                                # a cross on a bit of paper
    A = 860
    for sx in (-1, 1):
        for sz in (-1, 1):
            w.part = "post"; rd(w, [at(sx * 390, -470 + 48 * k, sz * 390) for k in range(20)], 50, 34, 46, lambda k, *_: W.BLUE if k % 5 == 0 else HALL)
    for y in (-490, 470):
        for t in range(15):
            q = -350 + 50 * t
            for p, d in ((at(q, y, 400), X), (at(q, y, -400), X), (at(400, y, q), Z), (at(-400, y, q), Z)):
                w.part = "post"; w.plate(p, Y, d, (56, 24, 46), HALL)
    for j in range(5):
        for i in range(13):
            for z in (-1, 1):
                w.part = "base"; w.plate(at(-330 + 55 * i, -540 - 46 * j, 420 * z), Z, Y, (52, 22, 43), W.BLUE if j == 2 and i % 2 else HALL)
    c = at(0, -640, 470)
    for m in (-1, 1):
        w.part = "cross"; rd(w, [c + X * m * 26 * k + Y * 26 * k for k in np.arange(-4, 5)], 44, 60, 34, ROSETTE, normal=Z)


def hall(w):
    slab(w, "step", at(0, -900, 80), X * 1050, Z * 860, 15, 10, ANY, lambda i, j: W.BLUE if (i + 3 * j) % 8 == 0 else HALL, 10)
    for m in (-1, 1):                                                      # he's stood there with his rosette on
        c = at(960 * m, 60, -330)
        for g in range(3):
            r = 44 + 44 * g; n = max(7, int(math.tau * r / 40))
            for i in range(n):
                a = i / n * math.tau; v = X * math.cos(a) + Y * math.sin(a); w.part = "rosette"
                if np.linalg.norm(c + v * r) < 1110:
                    w.plate(c + v * r - Z * 10 * g, Z, v, (math.tau * r / n * 0.86, 56, 40), W.BLUE if g == 1 else ROSETTE)
        for t in (-1, 1):
            w.part = "rosette"; rd(w, [c + at(26 * t + 10 * t * k, -150 - 38 * k, -20) for k in range(6)], 44, 30, 35, lambda k, *_: W.BLUE if k == 5 else ROSETTE, normal=Z)
    for m, x, k, y in ((1, 760, 1.0, 420), (-1, 720, 0.72, 60)):           # there's a rail, and they've all been tied to it
        L = curve([at(m * (x - 20), y - 60, 220), at(m * 560, y - 420, 480), at(m * 300, -470, 560), at(0, -520, 580)], 500, 1090, 34); w.part = "lead"; rd(w, L, 44, 50, 31, lambda q, *_: W.BLUE if q % 4 == 0 else ROSETTE)


def build(w):
    sitter(w, 1, 760, 1.0, 420, -1)
    sitter(w, -1, 720, 0.86, 180, 1)
    third(w)
    box(w)
    hall(w)
    B.first(w, "eye", "nose", "muzzle", "ear", "head", "collar", "hair", "paw", "leg", "haunch", "body", "tail", "cross", "lead", "post", "base", "rosette", "step")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "faces": {"pos": at(120, 680, 1260).tolist(), "target": at(40, 480, 120).tolist(), "fov": 84},
    "box": {"pos": at(-420, -420, 1140).tolist(), "target": at(-60, -380, 160).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Fox", "Time"), ("Moth", "Charge"), ("Beetle", "Space"))]
HIVES = []
