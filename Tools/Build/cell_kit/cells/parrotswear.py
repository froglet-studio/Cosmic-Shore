"""Five grey parrots on a hoop round the core, and every one of them's saying it.

The core's not saying anything. It's gone a bit pink.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "parrotswear"
SEED = 1711
NAME = "They Had Been Told Not to Say That One"
DESCRIPTION = "It's a wildlife park, it's in Lincolnshire. And they've been given five parrots, they're grey ones, they've come from five different houses. And they put them in together so they'd have a bit of company. And there's one of them knew a word. Well, there was one of them knew two. And by the Thursday they all knew all of them. And they liked it, you see, because one'd say it, and the others'd laugh. They could do a laugh. And then there's a lady come along with a pushchair, and she's said, hello, who's a pretty boy. And they told her. All five of them, one after another. And she wasn't cross. She'd gone and fetched her husband. And there's a queue. They've had to split them up, they've put them in with the others, so they'd learn something nice. There's two hundred of them in there. So now it's two hundred."
SUBJECT = "Five African grey parrots in a wildlife park taught each other to swear at visitors and were separated, on a hoop perch"
PARTS = {"nucleus": "PuzzleBall", "membrane": "Foam", "cytoplasm": ("Feather", "even"), "sky": "Hush"}
ORIGIN = {
    "maker": "five living grey parrots, from five different houses",
    "today": "a lady with a pushchair",
    "needs": "a wildlife park in Lincolnshire, in August 2020",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HOOP, WORDS, PARROT = W.TEAMS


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


def parrot(w, a, m):
    """one of them, stood on the hoop with its head out, looking at the next one"""
    o, t = ring(a, 1), ring(a + m * math.pi / 2, 1); P = curve([o * 560 + Z * 70 - t * 30, o * 680 + Z * 120 - t * 10, o * 820 + Z * 130 + t * 20], 540, 960, 21); tube_(w, P, [(0, 92), (0.45, 152), (1, 100)], "parrot", 38, 22, lambda t1, f1, i, q: W.BLUE if (3 * i + 4 * q) % 13 == 0 else PARROT, Z)
    c = o * 900 + Z * 160 + t * 50; f = W.unit(t * 0.80 + Z * 0.60); s = W.unit(np.cross(o, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (122, 112, 126), 210, (33, 26, 33), lambda i, d: W.BLUE if i % 13 == 0 else PARROT)
    w.part = "beak"; rd(w, [c + f * (112 + 27 * k) + u * (18 - 6 * k * k) for k in range(5)], 88, 74, 26, HOOP, taper=lambda t1: 1.2 - 0.5 * t1); w.part = "jaw"; rd(w, [c + f * (112 + 24 * k) - u * (72 + 6 * k) for k in range(3)], 46, 30, 24, HOOP)
    for q in (-1, 1):
        eye_(w, c + s * q * 94 + u * 32 + f * 66, W.unit(s * q + f * 0.5), u, 54, WORDS)
        for k in range(3):
            w.part = "wing"; b = o * (820 - 14 * k) + Z * 292 + t * (-66 + 56 * k); rd(w, [b - o * 27 * g - t * 5 * g for g in range(10)], 52, 28, 27, lambda g, *_: W.BLUE if g in (2, 9) else PARROT, normal=Z) if q > 0 else None
    w.part = "tail"
    for k in (-1, 0, 1):
        rd(w, [o * (600 + 8 * g) - t * (110 + 26 * g) + Z * (60 - 20 * g) + o * 38 * k for g in range(7)], 36, 44, 28, WORDS)
    b = c + f * 262 - u * 14                                               # and they told her
    for k in range(7):
        g = -1.1 + 0.37 * k; d = f * math.cos(g) + u * math.sin(g); w.part = "word"; rd(w, [b + d * (30 + 24 * j) for j in range(5 if k % 2 else 3)], 34, 44, 23, lambda j, *_: W.BLUE if j == 4 else WORDS, taper=lambda t1: 1.3 - 0.9 * t1)


def build(w):
    for q in range(5):
        parrot(w, math.radians(90 + 72 * q), 1)
        for m in (-1, 1):
            w.part = "foot"; a = math.radians(90 + 72 * q); o, t = ring(a, 1), ring(a + 1.5708, 1); rd(w, [o * 520 + Z * (60 + 26 * k) + t * 40 * m for k in range(4)], 30, 34, 25, HOOP)
    for r, z, n, C in ((486, 0, 52, HOOP), (486, -54, 52, W.BLUE), (486, 54, 52, HOOP)):
        for i in range(n):
            a = i / n * math.tau; w.part = "hoop"; w.plate(ring(a, r + 4, z), ring(a, 1), Z, (math.tau * r / n * 0.88, 18, 49), W.BLUE if i % 13 == 0 else C)
    for k in range(20):                                                    # so they'd have a bit of company
        for i in range(8):
            a = k / 20 * math.tau; p = ring(a, 560 + 66 * i, -330 + 10 * i); w.part = "wire"; w.plate(p, Z, ring(a, 1), (20, 12, 61), W.BLUE if i == 7 else HOOP) if 500 < np.linalg.norm(p) < 1106 else None
    for q, x in enumerate((-430, -150, 150, 430)):
        man_(w, at(x, -820, 520), 250, W.unit(at(-x / 1400, 0.9, 0.1)), WORDS if q % 2 else HOOP, PARROT, "man")
    B.first(w, "eye", "beak", "jaw", "word", "head", "foot", "hoop", "wing", "parrot", "tail", "manface", "man", "wire")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "one": {"pos": at(-240, 780, 1120).tolist(), "target": at(40, 720, 120).tolist(), "fov": 78},
    "two": {"pos": at(880, -120, 900).tolist(), "target": at(560, -60, 100).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Beetle", "Time"), ("Moth", "Charge"), ("Bee", "Space"))]
HIVES = []
