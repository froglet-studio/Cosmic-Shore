"""Looking straight down a toilet, with the core in the bottom of it and a python coming up the side.

The seat's up. That's the only good thing about it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pythonloo"
SEED = 1716
NAME = "Have a Look First"
DESCRIPTION = "It's Australia, and she's got up in the night, and she's not put the light on. Well, you don't. You know where it is. And she's gone in, and she's thought, no, I'll put the light on. She couldn't tell you why. And it's a python. It's a carpet one, it's about as long as the bath. It's come up round the bend. It's got its head over the edge and it's having a look at the mat. And it's been hot, you see, and it's cool in there, and there's a drink. It's nice. And she's put the lid down. She's put the lid down and she's put the scales on it, and the big shampoo. And she's rung the man. And he's come, and he's put his hand down, he didn't even roll his sleeve up. He's said, she's a beauty. He's said, you'll often get two."
SUBJECT = "A carpet python coming up out of a toilet bowl, coiled round the inside, seen from above"
PARTS = {"nucleus": "Androundthechest", "membrane": "Itwasallverynice", "cytoplasm": ("Drop", "even"), "sky": "Slowlyatfirst"}
ORIGIN = {
    "maker": "a living carpet python, somewhere cool",
    "today": "a lady who put the light on",
    "needs": "a bathroom in Brisbane, in a hot January",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BOWL, SEAT, PYTHON = W.TEAMS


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


def python(w):                                                             # it's come up round the bend
    K = []
    for i in range(200):
        t = i / 199; a = math.radians(-60 + 560 * t); r = 520 + 230 * t ** 1.3; z = -400 + 800 * t; K.append(ring(a, r, z))
    P = curve(K[::12], 500, 1090, 22); tube_(w, P, [(0, 46), (0.25, 82), (0.8, 86), (1, 60)], "python", 34, 34, lambda t, f, i, q: SEAT if math.sin(0.55 * i) + 0.7 * math.cos(2 * f + 0.25 * i) > 1.0 else W.BLUE if math.sin(0.55 * i) + 0.7 * math.cos(2 * f + 0.25 * i) > 0.6 else PYTHON, Z)
    e = P[-1]; d = W.unit(P[-1] - P[-4]); f = W.unit(d * 0.75 + Z * 0.66); s = W.unit(np.cross(Z, f)); u = np.cross(f, s); c = e + f * 150; w.part = "head"; ball(w, c, (s, u, f), (100, 74, 132), 150, (32, 22, 32), lambda i, g: W.BLUE if i % 13 == 0 else PYTHON); w.part = "tongue"; rd(w, [c + f * (136 + 21 * k) for k in range(4)], 22, 24, 21, SEAT)
    for m in (-1, 1):
        rd(w, [c + f * (224 + 18 * k) + s * m * (10 + 14 * k) for k in range(3)], 20, 24, 20, SEAT); eye_(w, c + s * m * 72 + u * 30 + f * 44, W.unit(s * m + u * 0.9), f, 40, BOWL)


def loo(w):
    for j in range(12):
        t = j / 11; r = 500 + 360 * math.sin(t * 1.35); z = -560 + 760 * t; n = int(math.tau * r / 60); w.part = "bowl"
        for i in range(n):
            a = i / n * math.tau; p = ring(a, r, z)
            if 530 < np.linalg.norm(p) < 1104:
                w.plate(p, W.unit(ring(a, 1) - Z * (1.0 - 0.6 * t)), Z, (math.tau * r / n * 0.92, 12, 66), W.BLUE if j == 11 or (j % 4 == 2 and i % 3 == 0) else BOWL)
    for r, z, C in ((880, 262, SEAT), (946, 262, SEAT), (1008, 250, W.BLUE)):
        n = int(math.tau * r / 66)
        for i in range(n):
            a = i / n * math.tau
            if abs(math.cos(a)) < 0.16 and math.sin(a) < 0:
                continue
            w.part = "seat"; w.plate(ring(a, r, z), Z, ring(a, 1), (math.tau * r / n * 0.9, 40, 60), W.BLUE if i % 12 == 0 else C)
    for i in range(-11, 12):
        for j in range(-11, 12):
            p = at(94 * i, 94 * j, -330); r = math.hypot(94 * i, 94 * j); w.part = "tile"
            if 900 < r < 1050:
                w.plate(p, Z, X, (86, 18, 86), W.BLUE if (i + j) % 4 == 0 else SEAT if (i + j) % 2 else BOWL)
    for x, y in ((-680, 640), (690, -650)):                                # you'll often get two
        for j in range(4):
            for i in range(15):
                a = i / 15 * math.tau; o = Y * math.cos(a) + Z * math.sin(a); p = at(x, y, 420) + o * 62 + X * 32 * (j - 1.5); w.part = "roll"; w.plate(p, o, X, (24, 26, 29), W.BLUE if i % 5 == 0 else SEAT) if np.linalg.norm(p) < 1106 else None


def build(w):
    python(w)
    loo(w)
    B.first(w, "eye", "tongue", "head", "python", "roll", "seat", "bowl", "tile")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(-420, 640, 1100).tolist(), "target": at(-120, 420, 200).tolist(), "fov": 84},
    "bend": {"pos": at(640, -300, 940).tolist(), "target": at(120, -60, -120).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Mouse", "Space"))]
HIVES = []
