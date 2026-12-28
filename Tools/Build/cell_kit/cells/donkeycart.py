"""A cart with too much on it, tipped back, and a donkey up in the air on the front with its legs hanging down.

The core's in the wheel. It's the only thing that's not surprised.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "donkeycart"
SEED = 1720
NAME = "He Can See Right Over the Wall"
DESCRIPTION = "They're loading a cart, and it's bricks. And there's room for a few more. There's always room for a few more. And the donkey's stood there, he's got his ears down, he's thinking about something else. And there's one more gone on, it was only a half one. And the back's gone down. And the front's gone up. And he's gone up with it, he's still got his straps on. He's up there with his four feet hanging. He didn't shout. He's had a look round. He's never seen over the wall before. There's a garden. There's a lady in it having her breakfast, and she's looked at him, and he's looked at her. And they're all underneath, they're shouting, get a brick off, get a brick off. And they've all gone to the back to get one, and they've climbed on it to reach. So he's gone up a bit more."
SUBJECT = "A donkey lifted into the air in its harness by an overloaded cart that tipped backwards, load of bricks"
PARTS = {"nucleus": "Holdstillsir", "membrane": "Nobodysawathing", "cytoplasm": ("Splinter", "even"), "sky": "Hehasntgotalicence"}
ORIGIN = {
    "maker": "a living donkey, still in his straps",
    "today": "a lady having her breakfast",
    "needs": "a yard with a wall round it, before it got hot",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CART, LOAD, DONKEY = W.TEAMS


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

TH = math.radians(19); D0 = lambda: at(math.cos(TH), math.sin(TH), 0); N0 = lambda: at(-math.sin(TH), math.cos(TH), 0)
Q = lambda s, h, z=0.0: N0() * (668 + h) + D0() * s + Z * z


def donkey(w):                                                             # he's still got his straps on
    P = curve([Q(330, 30, 40), Q(470, 10, 50), Q(640, 20, 60), Q(740, 50, 70)], 560, 1000, 20); tube_(w, P, [(0, 92), (0.4, 130), (0.8, 122), (1, 86)], "donkey", 38, 50, lambda t, f, i, q: W.BLUE if i in (7, 8) or (3 * i + 5 * q) % 19 == 0 else DONKEY, Z)
    N = curve([Q(740, 60, 80), Q(790, 120, 100), Q(800, 170, 130)], 600, 1060, 20); tube_(w, N, [(0, 82), (1, 64)], "neck", 34, 50, lambda t, f, i, q: W.BLUE if i % 5 == 4 else DONKEY, Z); c = Q(770, 190, 190); c = c * min(1, 985 / np.linalg.norm(c)); f = W.unit(at(0.30, -0.42, 0.85)); s, u = hd(w, c, f, (80, 82, 96), 130, (28, 40, 28), lambda i, d: DONKEY); w.part = "snout"; w.rod([hold(c + f * (78 + 21 * k) - u * (8 + 3 * k), 500, 1110) for k in range(7)], 88, 80, 21, lambda k, *_: LOAD if k > 4 else W.BLUE if k == 2 else DONKEY)
    for m in (-1, 1):
        eye_(w, c + s * m * 68 + u * 22 + f * 40, W.unit(s * m + f * 0.7), u, 38, CART); w.part = "ear"; rd(w, [c + s * m * (40 + 15 * k) + u * (70 + 19 * k) - f * (6 * k) for k in range(8)], 46, 30, 22, lambda k, *_: W.BLUE if k == 4 else DONKEY, normal=f, taper=lambda t: 0.8 + 0.5 * math.sin(3 * t))
        for x, z in ((390, 0), (680, 20)):                                 # his four feet hanging
            b = Q(x, -70, 50 + 62 * m); w.part = "leg"; rd(w, [b + at(-4 * k + 18 * math.sin(0.4 * k + m), -23 * k, 4 * k) for k in range(12)], 56, 56, 22, lambda k, *_: LOAD if k > 10 else W.BLUE if k == 6 else DONKEY, taper=lambda t: 1.35 - 0.6 * t)
    w.part = "tail"; rd(w, [Q(322 - 4 * k, 10 - 22 * k, 60) for k in range(8)], 30, 30, 22, lambda k, *_: LOAD if k > 5 else DONKEY)


def cart(w):
    for z in (-190, 190):
        for r, n, k, C in ((506, 56, 44, CART), (550, 60, 44, CART), (594, 62, 44, CART)):
            if r == 550:
                for i in range(20):
                    a = i / 20 * math.tau; w.part = "spoke"; w.plate(ring(a, r, z), Z, ring(a, 1), (48, 18, 40), W.BLUE if i % 5 == 0 else LOAD)
                continue
            for i in range(n):
                a = i / n * math.tau; w.part = "wheel"; w.plate(ring(a, r, z), Z, ring(a, 1), (math.tau * r / n * 0.9, 20, k), W.BLUE if i % 14 == 0 else C)
    slab(w, "bed", Q(-250, 40, 0), D0() * 860, Z * 330, 15, 5, ANY, lambda i, j: W.BLUE if i % 7 == 0 else CART, 14)
    for z in (-150, 150):
        w.part = "shaft"; rd(w, [Q(200 + 25 * k, 40 + (20 if z else 0), z) for k in range(24)], 36, 36, 25, lambda k, *_: W.BLUE if k % 8 == 7 else CART)
    for i in range(13):                                                    # there's always room for a few more
        for j in range(7):
            for k in range(3):
                p = Q(-640 + 62 * i + 31 * (j % 2), 88 + 47 * j, -90 + 90 * k)
                if j < 1.5 + 5.5 * math.sin(math.pi * (i + 1) / 15) and np.linalg.norm(p) < 1104 and not (k == 1 and j < 3 and 0 < i < 11):
                    w.part = "brick"; w.plate(p, N0(), D0(), (76, 20, 50), W.BLUE if (i + 2 * j + k) % 9 == 0 else LOAD)


def yard(w):
    slab(w, "yard", at(0, -800, 0), X * 1500, Z * 1500, 14, 14, ANY, lambda i, j: W.BLUE if (3 * i + 5 * j) % 13 == 0 else CART, 6)
    for x, y, z, k in ((700, -760, 220, 330), (470, -770, 420, 300), (-690, -760, 260, 330), (-820, -560, -120, 260)):
        man_(w, at(x, y, z), k, W.unit(at(-0.2 * x / 700, 0.7, 0.6)), LOAD, DONKEY, "man")
    for q in range(5):
        w.part = "fallen"; w.plate(at(-420 - 70 * q, -745 + 10 * (q % 2), 330 - 90 * q), W.unit(Y + X * 0.3 * math.sin(q)), W.unit(X + Z * math.sin(2.0 * q)), (82, 40, 56), LOAD)


def build(w):
    donkey(w)
    cart(w)
    yard(w)
    B.first(w, "eye", "snout", "ear", "head", "neck", "donkey", "leg", "tail", "shaft", "wheel", "spoke", "bed", "brick", "manface", "man", "fallen", "yard")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(520, 880, 1080).tolist(), "target": at(460, 760, 140).tolist(), "fov": 76},
    "load": {"pos": at(-640, 560, 1060).tolist(), "target": at(-260, 620, 60).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Swallow", "Time"), ("Butterfly", "Charge"), ("Mouse", "Space"))]
HIVES = []
