"""A polar bear cub sat round the core with both arms on a bottle, and a man in wellingtons with a guitar.

It's an Elvis one. It likes Elvis.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bearbottle"
SEED = 1801
NAME = "He Was Up Every Two Hours With It"
DESCRIPTION = "There was a little polar bear born at a zoo in Berlin and his mum didn't want him. She'd put him on a rock. He was no bigger than a guinea pig. And there was a keeper, he was a big feller with a beard, and he got him out with a net. And he's put a bed up next to the crate, and he's stopped there. He didn't go home for months. He's had to feed him every two hours, right through the night, with a bottle, and rub him with oil. And he played him the guitar. It was Elvis, mostly. And he got big, and there were people coming from Japan. There was a queue. And every day at two o'clock the pair of them came out and had a wrestle. Four million people went to see that. And he'd be looking over his shoulder the whole time, the bear, to see if he was still there."
SUBJECT = "Knut, a polar bear cub at Berlin zoo raised by its keeper with a bottle and a guitar"
PARTS = {"nucleus": "Mindthetusks", "membrane": "Onemorespoonful", "cytoplasm": ("Snowflake", "even"), "sky": "Halfwayisfar"}
ORIGIN = {
    "maker": "a living polar bear cub nobody else was going to feed",
    "today": "a keeper who put a bed up next to the crate",
    "needs": "a zoo in Berlin, at two in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
KEEPER, BOTTLE, CUB = W.TEAMS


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


def cub(w):
    for m in (-1, 1):                                                      # a great deal of tummy
        S = curve([at(120 * m, -690, -30), at(480 * m, -600, 0), at(690 * m, -200, 10), at(660 * m, 230, 30), at(400 * m, 590, 50), at(120 * m, 690, 40)], 590, 900, 20); tube_(w, S, [(0, 160), (0.4, 176), (0.85, 150), (1, 120)], "body", 40, 11, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 23 == 0 else CUB, Z)
        A = curve([at(620 * m, 330, 190), at(700 * m, 150, 360), at(560 * m, 130, 500), at(430 * m, 250, 560)] if m > 0 else [at(-620, 330, 190), at(-690, 220, 380), at(-470, 260, 500), at(-240, 380, 560)], 560, 900, 20); tube_(w, A, [(0, 104), (1, 74)], "arm", 33, 13, lambda t, f, i, q: CUB, Z)
        lump(w, at(385, 285, 590) if m > 0 else at(-170, 420, 575), X, Y, Z, (84, 72, 60), 34, 30, lambda i, d: W.BLUE if d[1] < -0.4 else CUB, "paw")
        L = curve([at(400 * m, -620, 160), at(600 * m, -600, 330), at(610 * m, -520, 480)], 590, 1000, 20); tube_(w, L, [(0, 120), (1, 100)], "leg", 36, 13, lambda t, f, i, q: CUB, Z)
        disc_(w, at(615 * m, -505, 540), W.unit(at(0.1 * m, 0.2, 1)), 66, W.BLUE, "sole", 10, 40)
        for g in range(4):
            a = math.radians(35 + 37 * g); w.part = "sole"; w.plate(at(615 * m + 100 * math.cos(a), -500 + 100 * math.sin(a), 530), Z, Y, (38, 40, 38), W.BLUE)
    c = at(0, 710, 300); f = W.unit(at(-0.10, -0.40, 0.91)); s, u = hd(w, c, f, (180, 168, 160), 300, (34, 26, 34), lambda i, d: CUB)
    for m in (-1, 1):
        eye_(w, c + s * m * 70 + u * 40 + f * 146, W.unit(f + s * m * 0.35), u, 44, KEEPER)
        for r, n, C in ((52, 11, CUB), (20, 5, W.BLUE)):
            for i in range(n):
                a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "ear"; w.plate(c + s * m * 158 + u * 160 + o * r, f, o, (math.tau * r / n * 0.86, 36, 30), C)
    lump(w, c - u * 34 + f * 168, s, u, f, (78, 62, 58), 44, 28, lambda i, d: W.BLUE if d[2] < 0.2 else CUB, "muzzle"); w.part = "nose"; w.plate(c - u * 4 + f * 236, f, u, (58, 34, 34), KEEPER)


def bottle(w):                                                             # every two hours
    e = at(20, 560, 540); d = W.unit(at(0.72, -0.62, 0.28)); g1 = W.unit(np.cross(d, X)); g2 = np.cross(g1, d)
    for j in range(11):
        R = 22 if j == 0 else 34 if j == 1 else 66 if j == 2 else 74; m = max(6, int(math.tau * R / 34))
        for i in range(m):
            a = i / m * math.tau; o = g1 * math.cos(a) + g2 * math.sin(a); p = e + d * (44 * j) + o * R
            w.part = "bottle"; w.plate(p, o, d, (math.tau * R / m * 0.9, 46, 40), W.BLUE if j in (2, 5, 8) or j == 0 else BOTTLE)


def keeper(w):                                                             # it was Elvis, mostly
    h, s = man_(w, at(-830, -520, 330), 460, W.unit(at(0.75, 0.25, 0.6)), KEEPER, KEEPER, "man")
    q = at(-690, -270, 560); r1 = W.unit(at(0.85, 0.5, 0.0)); r2 = W.unit(np.cross(Z, r1))
    for x, R in ((-60, 104), (74, 80)):
        for r, C in ((R, BOTTLE), (R * 0.62, W.BLUE if x < 0 else BOTTLE)):
            n = int(math.tau * r / 36)
            for i in range(n):
                a = i / n * math.tau; o = r1 * math.cos(a) + r2 * math.sin(a); w.part = "guitar"; w.plate(q + r1 * x + o * r, Z, o, (math.tau * r / n * 0.88, 76, 38), C)
    w.part = "guitar"; rd(w, [q + r1 * (160 + 33 * k) for k in range(9)], 40, 40, 32, lambda k, *_: W.BLUE if k % 2 else BOTTLE)
    slab(w, "ground", at(0, -850, 60), X * 1200, Z * 880, 18, 12, ANY, lambda i, j: W.BLUE if (i + 2 * j) % 6 == 0 else KEEPER, 20)
    for q1 in range(7):                                                    # and a bed up next to the crate
        w.part = "crate"; rd(w, [at(660 + 62 * (q1 % 4), -760 + 45 * k, -330 - 200 * (q1 // 4)) for k in range(9)], 52, 52, 42, lambda k, *_: W.BLUE if k == 8 else BOTTLE)
    for q1 in range(3):
        w.part = "crate"; rd(w, [at(640 + 50 * k, -700 + 160 * q1, -290) for k in range(6)], 44, 30, 46, BOTTLE)


def build(w):
    cub(w)
    bottle(w)
    keeper(w)
    B.first(w, "bottle", "eye", "nose", "muzzle", "ear", "head", "sole", "paw", "arm", "leg", "guitar", "manface", "man", "body", "crate", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, 700, 1240).tolist(), "target": at(-20, 480, 300).tolist(), "fov": 80},
    "song": {"pos": at(-740, -60, 1160).tolist(), "target": at(-520, -200, 300).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Hare", "Time"), ("Gull", "Charge"), ("Tern", "Space"))]
HIVES = []
