"""Looking straight down on a hawk with its wings out round the core, over a tennis court with the net up.

The pigeons have gone to watch it somewhere else.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hawkcourt"
SEED = 1732
NAME = "He Has Got a Pass with His Photo On"
DESCRIPTION = "It's the tennis, it's the posh one, and it's five in the morning. There's nobody there. There's just the grass. And the pigeons love it, because there's seed in it. And they'll walk on when there's a man serving, they're not bothered who he is. So they've got a hawk. He's called Rufus. He comes to work at five, before the people. And he goes round the top of the roof, and then he comes down the middle, over the net. He doesn't get one. He's just got to be seen. And they've gone, they've all gone up at once. He's got a pass, for the gate. It's got his picture on it, and it says his job, it says bird scarer. And somebody pinched him once, out of a car. And he was in the papers, and they brought him back."
SUBJECT = "Rufus the Harris hawk on patrol over the grass courts at Wimbledon, scaring pigeons off the tennis"
PARTS = {"nucleus": "Moire", "membrane": "Foam", "cytoplasm": ("Feather", "even"), "sky": "Thelastoneup"}
ORIGIN = {
    "maker": "a living hawk, on his way to work",
    "today": "a man in a green jumper with a glove on",
    "needs": "a tennis club in London, at five in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PIGEON, COURT, HAWK = W.TEAMS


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


def hawk(w):
    f = Y
    c = at(0, 670, 180); w.part = "head"; ball(w, c, (X, Y, Z), (136, 164, 100), 230, (30, 30, 26), lambda i, d: W.BLUE if d[1] < -0.55 else HAWK); w.part = "beak"; rd(w, [c + Y * (160 + 21 * k) - Z * (4 * k * k) for k in range(5)], 72, 54, 21, lambda k, *_: PIGEON if k < 2 else COURT, taper=lambda t: 1.25 - 0.8 * t)
    for m in (-1, 1):
        eye_(w, c + at(80 * m, 56, 70), W.unit(at(0.6 * m, 0.1, 0.8)), Y, 50, PIGEON)
        for r in range(9):                                                 # shoulders to the ends of the fingers
            t = r / 8.0
            for j in range(3):
                q = at((190 + 88 * r) * m, 520 + 230 * math.sin(math.pi * 0.62 * t) - 330 * t * t - 48 * j, 150 - 40 * t); w.part = "shoulder"; w.plate(q, Z + X * 0.15 * m, Y, (80, 22, 45), W.BLUE if j == 2 and r % 2 else HAWK) if 505 < np.linalg.norm(q) < 1104 else None
        for r in range(17):                                                # the long ones
            t = r / 16.0; b = at((230 + 46 * r) * m, 375 + 230 * math.sin(math.pi * 0.62 * t) - 330 * t * t, 120 - 40 * t); g = -math.pi / 2 + m * (0.04 + 0.42 * t ** 1.6); d = at(math.cos(g), math.sin(g), 0); L = int(5 + 34 * min(t, 0.5) + 3 * t); w.part = "feather"
            rd(w, [b + d * 28 * k for k in range(L)], 41, 13, 29, lambda k, *_: PIGEON if k % 5 == 4 and k < L - 1 else W.BLUE if k == L - 1 else HAWK, normal=Z)
    for r in range(9):                                                     # his tail
        g = -math.pi / 2 + (r - 4) * 0.115; d = at(math.cos(g), math.sin(g), 0); w.part = "tail"; rd(w, [d * (500 + 29 * k) + Z * (90 + 6 * (r % 2)) for k in range(16)], 58, 14, 29, lambda k, *_: W.BLUE if k == 15 else PIGEON if k in (10, 11, 12) else HAWK, normal=Z, taper=lambda t: 0.8 + 0.4 * t)
    for r, z, n in ((478, 190, 46), (510, 120, 50)):
        for i in range(n):
            a = i / n * math.tau; w.part = "breast"; w.plate(ring(a, r, z), W.unit(ring(a, 0.5) + Z * 0.8), ring(a, 1), (math.tau * r / n * 0.9, 18, 40), W.BLUE if i % 6 == 0 else HAWK)


def court(w):                                                              # there's just the grass
    for i in range(-12, 13):
        for j in range(-12, 13):
            p = at(84 * i, 84 * j, -330)
            if np.linalg.norm(p) < 1104 and math.hypot(p @ X, p @ Y) > 430:
                line = abs(i) in (7, 5) and abs(j) < 12 or (abs(j) == 6 and abs(i) < 5) or (i == 0 and abs(j) < 6)
                w.part = "court"; w.plate(p, Z, X, (78, 7, 78), W.BLUE if line else COURT)
    for i in range(-15, 16):
        for k in range(3):
            p = at(58 * i, 0, -290 + 42 * k)
            if 560 < np.linalg.norm(p) < 1104:
                w.part = "net"; w.plate(p, Y, X, (50, 22, 34), W.BLUE if k == 2 else PIGEON)


def pigeons(w):
    for q, (x, y, a) in enumerate(((720, -600, -0.8), (430, -860, -1.2), (-740, -580, 3.9), (-430, -870, 4.3))):
        flier(w, at(x, y, 90 + 60 * (q % 3)), W.unit(at(math.cos(a), math.sin(a), 0)), Z, 220, PIGEON, W.BLUE, "pigeon")


def build(w):
    hawk(w)
    pigeons(w)
    court(w)
    B.first(w, "eye", "beak", "head", "feather", "shoulder", "tail", "breast", "pigeonhead", "pigeon", "pigeonwing", "pigeontail", "net", "court")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-260, 820, 1080).tolist(), "target": at(0, 600, 140).tolist(), "fov": 82},
    "pigeons": {"pos": at(560, -560, 1120).tolist(), "target": at(420, -420, 60).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Kestrel", "Time"), ("Butterfly", "Charge"), ("Beetle", "Space"))]
HIVES = []
