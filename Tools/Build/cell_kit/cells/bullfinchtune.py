"""A bullfinch over the core with its chest out, giving you a German folk tune, and the man who learnt it him.

He's got a flute. He's not needed it for a month.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bullfinchtune"
SEED = 1838
NAME = "He Has Put in a Bit of His Own"
DESCRIPTION = "In Germany they used to teach a bullfinch a song. And a bullfinch hasn't got one, it only goes, eugh. It's like a gate. But if you get one young, and you sit in the dark with it, and you play it a tune on a flute, it'll get it. And you've to play it the same tune every morning for nine months. And your wife's gone to her sister's. And one day you've stopped in the middle to have a cough, and it's gone on. It's done the end. And they were worth a fortune, the Tsar had one. And there was a cobbler, and he'd learnt his a hymn, and he'd always gone wrong in the same place. So it goes wrong there. And there's a man bought it, and he's played it to his bishop. And the bishop said, that's lovely, what does it say at the end? It was the cobbler. He'd hit his thumb."
SUBJECT = "bullfinch taught to whistle a tune by a cobbler with a flute, a piping bullfinch singing a hymn"
PARTS = {"nucleus": "Itwaspeckish", "membrane": "Roots", "cytoplasm": ("Petal", "even"), "sky": "Ithastolookright"}
ORIGIN = {
    "maker": "a living bullfinch who's got the hymn off by heart",
    "today": "a cobbler with a flute and a sore thumb",
    "needs": "a back room in Germany, in the dark",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROOM, TUNE, BULLFINCH = W.TEAMS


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


def finch(w):
    for m in (-1, 1):                                                      # with its chest out
        S = curve([at(80 * m, 640, 60), at(410 * m, 560, 70), at(630 * m, 230, 80), at(620 * m, -150, 60), at(400 * m, -470, 40), at(110 * m, -610, 20)], 560, 860, 20); tube_(w, S, [(0, 120), (0.4, 156), (0.75, 140), (1, 90)], "breast", 39, 9, lambda t, a, i, q: W.BLUE if i % 4 == 1 and q % 3 == 0 else BULLFINCH, Z)
        for g in range(6):
            w.part = "wing"; rd(w, [at((640 + 46 * g - 10 * k) * m, 400 - 26 * g - 56 * k, -10 - 34 * g) for k in range(17 - g)], 50, 28, 52, lambda k, *_, g=g: W.BLUE if k in (4, 5) or k == 16 - g else ROOM, normal=W.unit(Z + X * 0.4 * m))
        for g in range(4):
            w.part = "claw"; rd(w, [at((180 + 30 * (g - 1.5)) * m, -640 - 20 * abs(k - 1.5), 190 - 40 * k) for k in range(5)], 24, 34, 36, TUNE)
    c = at(0, 760, 170); f = W.unit(at(0.44, -0.20, 0.87)); s, u = hd(w, c, f, (176, 160, 166), 300, (34, 24, 34), lambda i, d: ROOM if d[1] > 0.22 or (d[2] > 0.80 and d[1] > -0.4) else BULLFINCH)
    for m in (-1, 1):
        eye_(w, c + s * m * 122 + u * 34 + f * 104, W.unit(f + s * m), u, 56, TUNE)
    for t in (-1, 1):
        for k in range(4):
            for i in (-1, 0, 1):
                w.part = "bill"; w.plate(c + f * (166 + 25 * k) + u * (t * (30 - 3 * k + (10 + 9 * k if t < 0 else 4 * k)) - 8) + s * i * (36 - 9 * k), W.unit(u * t + s * 0.6 * i + f * 0.2), f, (36 - 8 * k, 36, 26), W.BLUE if i == 0 else TUNE)
    for q in range(5):
        w.part = "tail"; rd(w, [at(50 * (q - 2), -640 - 44 * k, -80 - 26 * k) for k in range(9 - abs(q - 2))], 46, 30, 42, lambda k, *_: W.BLUE if k == 0 else ROOM, normal=Z)


def tune(w):                                                               # it's done the end
    Q = lambda t, j: at(120 + 920 * t, 860 - 340 * t * t - 40 * j + 50 * math.sin(5 * t), 330 - 160 * t)
    for j in range(5):
        P = [Q(t, j) for t in np.linspace(0.16, 1, 18)]; w.part = "stave"; rd(w, [p for p in P if np.linalg.norm(p) < 1105], 13, 40, 44, TUNE, normal=Z)
    for q in range(7):
        t = 0.22 + 0.11 * q; b = Q(t, (3, 1, 2, 0, 2, 4, 1)[q]) + Z * 44; w.part = "note"
        if np.linalg.norm(b + Y * 100) < 1105 or q > 2:
            lump(w, b, X, Y, Z, (32, 25, 22), 9, 26, lambda i, d: W.BLUE, "note", 34); rd(w, [b - X * 26 + Y * 26 * k for k in range(1, 5)], 15, 40, 24, W.BLUE, normal=Z)


def bench(w):
    w.part = "perch"; rd(w, [at(-900 + 58 * k, -700, 100) for k in range(32)], 66, 60, 54, lambda k, *_: W.BLUE if k % 7 == 0 else TUNE)
    h, s = man_(w, at(-800, -560, 470), 440, W.unit(at(0.62, 0.42, 0.66)), TUNE, ROOM, "cobbler")
    F = W.unit(at(0.75, -0.42, 0.5)); p0 = h + W.unit(at(0.62, 0.42, 0.66)) * 74 - Y * 24; w.part = "flute"; rd(w, [p0 + F * 30 * k for k in range(11)], 34, 46, 28, lambda k, *_: W.BLUE if k % 3 == 2 else TUNE)
    w.part = "arm"
    for k0 in (3, 7):
        A = h - Y * 170 + s * 60; E = p0 + F * 30 * k0 - Y * 36; rd(w, [A + (E - A) * t for t in np.linspace(0, 1, 6)], 50, 46, 40, TUNE)
    for q in range(6):                                                     # he does boots
        x = 330 + 130 * q; c = at(x, -770 + 8 * (q % 2), 420 - 60 * q); w.part = "boot"
        if np.linalg.norm(c) < 1040:
            rd(w, [c + Y * 34 * k for k in range(4)], 62, 60, 31, lambda k, *_: W.BLUE if k == 3 else ROOM); rd(w, [c + at(48 + 28 * k, 0, 14) for k in range(3)], 50, 40, 26, ROOM)
    for j in range(4):
        r = 560 + 116 * j; n = int(math.tau * r / 108)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r - Y * 850; w.part = "floor"
            if np.linalg.norm(p) < 1112:
                w.plate(p, Y, X, (100, 16, 100), W.BLUE if (i + j) % 6 == 0 else ROOM)


def build(w):
    finch(w)
    tune(w)
    bench(w)
    B.first(w, "eye", "bill", "head", "note", "stave", "claw", "breast", "wing", "tail", "flute", "cobblerface", "arm", "cobbler", "perch", "boot", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(260, 780, 1260).tolist(), "target": at(120, 600, 160).tolist(), "fov": 78},
    "cobbler": {"pos": at(-560, -160, 1160).tolist(), "target": at(-380, -260, 240).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Moth", "Time"), ("Mouse", "Charge"), ("Swallow", "Space"))]
HIVES = []
