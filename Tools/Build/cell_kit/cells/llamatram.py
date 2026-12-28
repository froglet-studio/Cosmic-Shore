"""A llama standing up on a tram with the core underneath it, and everybody's got their phone out.

It's looking for its stop.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "llamatram"
SEED = 1835
NAME = "It Got Off at the Right One"
DESCRIPTION = "There was a circus in Bordeaux and it wasn't doing a lot. And there's five lads been out, and it's four in the morning, and they've gone past and there's a llama. And they've said, are you coming? And it's come. And they walked about a bit, and they got tired, so they've got the tram. And it's got on. It's stood in the middle where you stand if you've a pushchair. And nobody's said a word. There's a woman going to work and she's moved her bag. And it's looked out of the window all the way. And the inspector's got on, and he's gone down the tram, tickets please, and he's got to it. And he's looked in his book. And they put them off at the next one, and tied it to a lamp post. And the man from the circus said he'd never known it go out on its own. He said it had been asking."
SUBJECT = "llama riding on a tram in Bordeaux with five lads, a circus llama among the passengers"
PARTS = {"nucleus": "Lastoneleft", "membrane": "Foam", "cytoplasm": ("Splinter", "even"), "sky": "Lanterns"}
ORIGIN = {
    "maker": "a living llama that had been asking",
    "today": "five lads and an inspector with a book",
    "needs": "a tram in Bordeaux, at four in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TRAM, PEOPLE, LLAMA = W.TEAMS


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



def llama(w):
    P = curve([at(-560, 380, 10), at(-430, 550, 10), at(-110, 620, 10), at(200, 600, 20), at(420, 540, 40)], 550, 920, 18); tube_(w, P, [(0, 120)] + [(0.12 + 0.09 * k, 178 - 18 * (k % 2)) for k in range(9)] + [(1, 140)], "body", 38, 16, lambda t, a, i, q: W.BLUE if i % 5 == 0 and q % 3 == 0 else LLAMA, Z)
    N = curve([at(420, 560, 60), at(510, 660, 90), at(545, 770, 120), at(540, 820, 140)], 640, 1070, 18); tube_(w, N, [(0, 134), (0.5, 98), (1, 84)], "neck", 32, 20, lambda t, a, i, q: W.BLUE if i % 5 == 0 else LLAMA, Z)
    c = at(560, 800, 225); f = W.unit(at(0.70, -0.16, 0.68)); s, u = hd(w, c, f, (94, 90, 104), 150, (28, 24, 28), lambda i, d: LLAMA)
    for m in (-1, 1):
        eye_(w, c + s * m * 70 + u * 22 + f * 44, W.unit(s * m + f * 0.6), u, 48, TRAM); w.part = "ear"
        for k in range(4):
            w.plate(c + s * m * (48 + 8 * k - 5 * k * k * 0.5) + u * (96 + 25 * k), f, u, (32 - 4 * k, 34, 24), W.BLUE if k == 1 else LLAMA)
    for g in range(4):
        R = 50 - 3 * g
        for i in range(9):
            a = i / 9 * math.tau; o = s * math.cos(a) * 1.1 + u * math.sin(a) * 0.85; w.part = "nose"; w.plate(c + f * (102 + 25 * g) - u * 20 + o * R, W.unit(o), f, (math.tau * R / 9 * 0.88, 24, 24), W.BLUE if g > 1 else LLAMA)
    lump(w, c + u * 84 + f * 24, s, u, f, (62, 34, 50), 18, 28, lambda i, d: LLAMA, "fringe", 26)
    for x, z, b in ((380, 120, 30), (320, -120, -40), (-420, 120, -30), (-480, -120, 40)):
        L = curve([at(x, 420, z), at(x + b * 0.5, 110, z), at(x + b, -220, z), at(x + b, -570, z)], 460, 960, 20); tube_(w, L, [(0, 108), (0.45, 62), (1, 44)], "leg", 31, 20, lambda t, a, i, q: W.BLUE if t > 0.93 else LLAMA, Z)
    w.part = "tail"; rd(w, [at(-660 - 22 * k, 440 - 34 * k, 10) for k in range(5)], 70, 50, 34, LLAMA)


def tram(w):
    for j in range(6):
        for i in range(17):
            p = at(-980 + 122 * i, -660, -420 + 150 * j); w.part = "floor"
            if 560 < np.linalg.norm(p) < 1105:
                w.plate(p, Y, X, (142, 9, 116), W.BLUE if i in (3, 13) else TRAM)
    for j in range(4):                                                     # the side of it
        for i in range(17):
            p = at(-900 + 112 * i, -590 + 72 * j, -540); w.part = "side"
            if 560 < np.linalg.norm(p) < 1100:
                w.plate(p, Z, Y, (106, 26, 68), W.BLUE if j == 3 else TRAM)
    for q in range(6):
        w.part = "frame"; x = -800 + 320 * q; rd(w, [at(x, -280 + 52 * k, -560) for k in range(int(19 if abs(x) < 700 else 13))], 46, 34, 50, TRAM, normal=Z)
    w.part = "frame"; rd(w, [at(-760 + 60 * k, 740, -560) for k in range(26)], 60, 34, 56, W.BLUE, normal=Z)
    for x in (-700, 720):                                                  # somewhere to hold on
        w.part = "pole"; rd(w, [at(x, -640 + 46 * k, 330) for k in range(26 if x < 0 else 24)], 34, 36, 44, lambda k, *_: W.BLUE if k % 6 == 0 else TRAM)
    w.part = "pole"; rd(w, [at(-640 + 52 * k, 800, 330) for k in range(21)], 32, 36, 49, TRAM)
    for q in range(5):
        c = at(-560 + 190 * q, 660, 330)
        w.part = "strap"; rd(w, [c + Y * (112 - 27 * k) for k in range(3)], 22, 34, 25, PEOPLE)
        for i in range(10):
            a = i / 10 * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "strap"; w.plate(c + o * 44, o, Z, (25, 24, 36), W.BLUE if i % 5 == 0 else PEOPLE)


def people(w):                                                             # nobody's said a word
    for q, (x, z, k) in enumerate(((880, 60, 330), (760, 470, 300), (-880, 100, 340), (-760, 480, 310), (-180, 760, 220), (200, 770, 220))):
        f = W.unit(at(-x, 380, -z * 0.6)); h, s = man_(w, at(x, -620, z), k, f, PEOPLE, TRAM, "folk"); p = h + f * k * 0.36 - Y * k * 0.06; w.part = "phone"
        w.plate(p, f, Y, (k * 0.17, 40, k * 0.26), W.BLUE); A = [h - Y * k * 0.42 + s * k * 0.16 + f * k * 0.12, p - Y * k * 0.18]; w.part = "arm"; rd(w, [A[0] + (A[1] - A[0]) * t for t in (0.0, 0.33, 0.66, 1.0)], k * 0.12, 40, k * 0.12, PEOPLE)


def build(w):
    llama(w)
    tram(w)
    people(w)
    B.first(w, "eye", "ear", "nose", "fringe", "head", "neck", "tail", "leg", "body", "phone", "arm", "folkface", "folk", "strap", "pole", "frame", "side", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(520, 860, 1230).tolist(), "target": at(360, 600, 140).tolist(), "fov": 80},
    "aisle": {"pos": at(-460, -380, 1140).tolist(), "target": at(-120, -340, 60).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Mouse", "Time"), ("Swallow", "Charge"), ("Butterfly", "Space"))]
HIVES = []
