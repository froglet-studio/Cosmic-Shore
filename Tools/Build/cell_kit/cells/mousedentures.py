"""A mouse stood on top of a set of false teeth, and the core's between them.

They're not a good fit. It's had them since Tuesday.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mousedentures"
SEED = 1851
NAME = "It Has Had to Go On to Soup"
DESCRIPTION = "There was a feller and he put his teeth by the bed. And he woke up and there was only the top ones. And he's looked under the bed, he's looked in the bed. He's asked her. And he heard something in the wall. And it's a scraping, it's going along behind the skirting board. And he thought, that's never my teeth. And he's got his crowbar and he's had the board off. And there's a mouse. It's got them all set up, it's got a bit of carpet down. And he's got them back, and he's had them in some hot water. And he's put them in. And they were on the telly, the both of them, him and the teeth. And he said they'd never felt better. And they put them back by the bed that night, and he's put a flower pot on them. And in the morning there's a bit of cheese been left. It was next to the pot. It was a swap."
SUBJECT = "mouse that stole a set of false teeth, dentures, and hid them in the wall, sitting on top of the upper jaw"
PARTS = {"nucleus": "Visitinghours", "membrane": "Isitstillthere", "cytoplasm": ("Tooth", "even"), "sky": "Hush"}
ORIGIN = {
    "maker": "a living mouse who thought it was a fair swap",
    "today": "a feller with a crowbar",
    "needs": "behind a skirting board, since Tuesday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WALL, TEETH, MOUSE = W.TEAMS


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



def jaw(w, m):
    """m 1 the top ones, -1 the bottom ones: a horseshoe with its open end at the back"""
    n = 29; R = 570; y = 436 * m
    for i in range(n):
        a = math.radians(-24 + 228 * i / (n - 1)); o = X * math.cos(a) + Z * math.sin(a) * 0.62
        for g in range(4):                                                 # they're pink
            b = math.radians(-20 + 62 * g); q = o * (R + 66 * math.cos(b)) + Y * (y + m * (42 + 44 * math.sin(b))); w.part = "gum"
            if 470 < np.linalg.norm(q) < 1105:
                w.plate(q, W.unit(W.unit(X * math.cos(a) * 0.62 + Z * math.sin(a)) * math.cos(b) + Y * m * math.sin(b)), W.unit(np.cross(o, Y)), (58, 26, math.tau * R * 228 / 360 / n * 0.92), W.BLUE if i % 7 == 3 and g == 1 else TEETH)
        if i % 2 == 0:
            for g in range(3):
                q = o * (R + 26) + Y * (y - m * (6 + 42 * g)); w.part = "tooth"
                if np.linalg.norm(q) > 480:
                    w.plate(q, W.unit(X * math.cos(a) * 0.62 + Z * math.sin(a)), Y, ((92 - 8 * g) * (0.62 + 0.38 * abs(math.sin(a))), 74, 39), W.BLUE)


def mouse(w):
    P = curve([at(-430, 740, 0), at(-260, 840, 0), at(0, 870, 0), at(240, 830, 30), at(400, 780, 80)], 660, 960, 17); tube_(w, P, [(0, 92), (0.3, 142), (0.7, 116), (1, 92)], "body", 36, 10, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else MOUSE, Z)
    c = at(500, 750, 190); f = W.unit(at(0.66, -0.26, 0.70)); s, u = hd(w, c, f, (118, 112, 124), 190, (31, 22, 31), lambda i, d: MOUSE)
    for g in range(6):
        R = 66 - 9 * g
        for i in range(max(6, 10 - g)):
            n = max(6, 10 - g); a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "snout"; w.plate(c + f * (104 + 24 * g) - u * (18 + 2 * g) + o * R, W.unit(o + f * 0.3), f, (math.tau * R / n * 0.9, 24, 23), W.BLUE if g == 3 else MOUSE)
    lump(w, c + f * 252 - u * 28, s, u, f, (20, 18, 18), 7, 20, lambda i, d: WALL, "nose", 28)
    for m in (-1, 1):
        eye_(w, c + s * m * 82 + u * 28 + f * 70, W.unit(s * m + f), u, 52, WALL)
        for r, n in ((34, 6), (76, 13)):                                   # it's all ears
            for i in range(n):
                a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a); p = c + s * m * 126 + u * 126 - f * 30 + o * r; w.part = "ear"
                if np.linalg.norm(p) < 1120:
                    w.plate(p, f, o, (math.tau * r / n * 0.88, 30, 40), W.BLUE if r < 50 else MOUSE)
        for k in range(3):
            w.part = "whisker"; rd(w, [c + f * 200 - u * 30 + s * m * (50 + 40 * j) + u * (k - 1) * (14 + 16 * j) for j in range(5)], 10, 34, 38, TEETH)
    for x, z in ((300, 130), (240, -120), (-280, 130), (-330, -120)):
        w.part = "paw"; rd(w, [at(x + 12 * k, 740 - 32 * k, z) for k in range(5)], 56, 56, 31, lambda k, *_: W.BLUE if k == 4 else MOUSE)
    T = curve([at(-470, 700, 0), at(-720, 680, 20), at(-900, 420, 60), at(-860, 80, 120), at(-960, -140, 180)], 600, 1060, 24); w.part = "tail"; rd(w, T, 40, 44, 23, lambda k, *_: W.BLUE if k % 5 == 0 else MOUSE, taper=lambda t: 1.3 - 0.8 * t)


def wall(w):
    for j in range(5):                                                     # behind the skirting board
        for i in range(17):
            p = at(-960 + 120 * i, -560 + 108 * j, -760)
            if np.linalg.norm(p) < 1108:
                w.part = "wall"; w.plate(p, Z, Y, (114, 22, 102), W.BLUE if j == 4 else WALL)
    for j in range(7):
        for i in range(15):
            p = at(-980 + 140 * i, -740, -500 + 180 * j); w.part = "floor"
            if np.linalg.norm(p) < 1105:
                w.plate(p, Y, X, (172, 13, 133), W.BLUE if (i + 2 * j) % 7 == 0 else WALL)
    h, s = man_(w, at(760, -680, 420), 420, W.unit(at(-0.5, 0.55, 0.55)), TEETH, WALL, "man"); d = W.unit(at(-0.55, 0.75, 0.2)); b = h - Y * 170 - X * 80
    w.part = "crowbar"; rd(w, [b + d * 38 * k for k in range(9)], 30, 44, 36, lambda k, *_: W.BLUE if k > 6 else TEETH)
    for q in range(5):                                                     # a bit of cheese
        w.part = "cheese"; rd(w, [at(-700 + 34 * k, -640 + 38 * q, 480) for k in range(5 - q)], 36, 70, 33, lambda k, *_, q=q: W.BLUE if (k + q) % 3 == 1 else TEETH)


def build(w):
    mouse(w)
    jaw(w, 1)
    jaw(w, -1)
    wall(w)
    B.first(w, "nose", "eye", "snout", "ear", "whisker", "head", "paw", "body", "tail", "tooth", "gum", "manface", "crowbar", "man", "cheese", "wall", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(560, 900, 1200).tolist(), "target": at(320, 640, 140).tolist(), "fov": 76},
    "cheese": {"pos": at(-440, -260, 1240).tolist(), "target": at(-280, -300, 240).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Bee", "Space"))]
HIVES = []
