"""A humpback whale all the way out of the water, coming over backwards round the core, with half of the sea coming after it.

It weighs as much as five elephants. It did this on purpose.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "whalebreach"
SEED = 1468
NAME = "Nobody Knows Why It Does That"
DESCRIPTION = "There's the sea, and it's flat, and you're in a small boat looking the wrong way. Then there's a whale in the sky. It's got both arms out. It hangs there, you've got time to think about it, there's water running off it and it's got barnacles on its chin, and it goes over on its back like somebody getting on to a bed. You hear it a second later. It's thirty tons. It takes most of its breakfast to do that once, and it's just done it eleven times. It might be getting something off. It might be shouting. It might be that there's another one, four miles away, and the letters are very large. The small ones do it as well, badly, next to their mothers. Nobody's ever done it who looked as if they were at work."
SUBJECT = "A humpback whale breaching out of the sea."
PARTS = {"nucleus": "Whalewatch", "membrane": "Whales", "cytoplasm": ("Overboard", "even"), "sky": "Backintheday"}
ORIGIN = {
    "maker": "living whales, and enough sea to land in",
    "today": "something enormous having a nice time",
    "needs": "a hole in the sea with a whale over it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, BELLY, WHALE = W.TEAMS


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


def whale(w):
    P = curve([at(-560, -640, -30), at(-740, -330, -20), at(-760, 40, 0), at(-600, 420, 10), at(-260, 680, 20), at(160, 730, 40), at(520, 600, 60), at(780, 380, 80)], 640, 900, 23); n = len(P)
    tube_(w, P, [(0, 74), (0.2, 128), (0.45, 186), (0.65, 204), (0.85, 158), (1, 62)], "whale", 38, 13.6, lambda t, f, i, q: W.BLUE if i % 8 == 7 else WHALE, Z)
    for i in range(int(0.40 * n), n - 1):                                  # pleats, on the inside
        o = -W.unit(P[i]); t = i / n; r = np.interp(t, [0, 0.2, 0.45, 0.65, 0.85, 1], [74, 128, 186, 204, 158, 62]); g = W.unit(P[i + 1] - P[i - 1])
        for j in range(-5, 6):
            th = 0.21 * j + 0.25; d = o * math.cos(th) + Z * math.sin(th); w.part = "pleat"; w.plate(hold(P[i] + d * (r + 21), 474, 1130), d, g, (r * 0.13, 20, 20), W.BLUE if (j % 2 and i % 4 == 0) else BELLY)
    for m, K in ((1, [at(-330, 600, 190), at(-560, 780, 300), at(-760, 760, 380), at(-930, 560, 330)]), (-1, [at(-180, 620, -150), at(20, 900, -240), at(260, 1010, -300), at(420, 960, -260)])):
        F = curve(K, 560, 1085, 23); w.part = "fin"                        # arms. they're a third of it
        for i, p in enumerate(F):
            g = W.unit(F[min(i + 1, len(F) - 1)] - F[max(i - 1, 0)]); s = W.unit(np.cross(g, Z)); t = i / (len(F) - 1); wd = 185 * (1 - 0.62 * t) * (1 + 0.10 * math.sin(2.4 * i))
            for j in range(-2, 3):
                v = p + s * j * wd / 5
                if np.linalg.norm(v) < 1125:
                    w.plate(v, Z, g, (wd / 5 * 0.88, 24 - 3 * abs(j), 20), BELLY if abs(j) == 2 else W.BLUE if i % 6 == 5 else WHALE)
    c = P[int(0.87 * n)]; g = W.unit(P[int(0.9 * n)] - P[int(0.84 * n)]); e = c + Z * 160 - W.unit(c) * 40; w.part = "eye"; w.rod([hold(e + g * 15 * i, 474, 1130) for i in range(-1, 2)], 34, 26, 15, BELLY, normal=Z); w.plate(hold(e + Z * 21, 474, 1130), Z, g, (18, 17, 20), W.BLUE)
    for q in range(20):                                                    # lumps, and people who live on it
        i = int((0.80 + 0.17 * ((q * 0.7549) % 1)) * n); o = W.unit(P[i]); th = 2.0 * ((q * 0.5698) % 1) - 0.6; d = o * math.cos(th) + Z * math.sin(th); r = np.interp(i / n, [0.65, 0.85, 1], [204, 158, 62]); w.part = "lump"; w.rod([hold(P[i] + d * (r + 14 + 16 * j), 474, 1130) for j in range(2)], 32, 32, 16, lambda j, *_: BELLY if j else WHALE)
    for m in (-1, 1):                                                      # and the tail, only just out
        w.part = "fluke"; w.rod([hold(P[0] + at(-30 - 6 * i, -30 - 8 * i, 0) + W.unit(at(0.55 * m, 0.10, 0.9 * m)) * 26 * i, 474, 1120) for i in range(1, 9)], 96, 22, 26, lambda i, *_: W.BLUE if i == 6 else WHALE, normal=Y, taper=lambda t: 1.15 - 0.75 * t)


def sea(w):
    h = at(-560, -760, 0)
    for i in range(-14, 15):
        for j in range(-13, 14):
            x, z = 76 * i + 38 * (j % 2), 76 * j; d = math.hypot(x - h[0] * 0 - (at(-560, 0, 0) @ X), z); p = at(0, 0, 0) + X * x + Y * (-770 + 60 * math.exp(-((d - 260) / 90) ** 2) + 16 * math.sin(0.03 * d)) + Z * z; w.part = "sea"
            if d > 210 and np.linalg.norm(p) < 1106:
                w.plate(p, W.unit(Y + X * 0.2 * math.cos(0.03 * d)), X, (68, 13, 70), W.BLUE if int(d / 60) % 3 == 0 else SEA)
    for q in range(64):                                                    # half of the sea
        a = q * 2.399; b = at(-560, -760, 0) + X * 230 * math.cos(a) + Z * 230 * math.sin(a); d = W.unit(X * 0.42 * math.cos(a) + Z * 0.42 * math.sin(a) + Y); L = 9 + (q * 5) % 12; V = [v for v in [b + d * 29 * i - Y * 0.75 * i * i + X * 0.3 * i * i * math.cos(a) for i in range(L)] if 500 < np.linalg.norm(v) < 1108]; w.part = "splash"
        if len(V) > 2:
            w.rod(V, 34, 18, 29, lambda i, *_, N=len(V): W.BLUE if i == N - 1 or i % 6 == 5 else SEA, taper=lambda t: 1.35 - 0.8 * t)
    for q in range(110):                                                   # and what's running off it
        a = q * W.GOLDEN; t = (q * 0.7549) % 1; p = at(-700 + 1300 * t, 500 - 700 * ((q * 0.5698) % 1), 240 * math.cos(a)); w.part = "drip"; L = 2 + q % 3
        if 520 < np.linalg.norm(p) < 1060:
            w.rod([hold(p - Y * 24 * i, 484, 1110) for i in range(L)], 17, 17, 24, lambda i, *_: SEA)


def boat(w):
    c = at(760, -610, 340); w.part = "boat"
    for i in range(-4, 5):
        k = math.sqrt(1 - (i / 5) ** 2)
        for m in (-1, 1):
            w.plate(c + X * 27 * i + Z * m * 52 * k, W.unit(Z * m - Y * 0.5), X, (25, 14, 50), W.BLUE if i == 0 else BELLY)
    for i in (-2, 0, 2):                                                   # you, looking the wrong way
        w.part = "boat"; w.rod([c + X * 27 * i + Y * (34 + 22 * j) for j in range(3)], 30, 30, 22, lambda j, *_: W.BLUE if j == 2 else BELLY)


def build(w):
    whale(w)
    boat(w)
    sea(w)
    B.first(w, "eye", "lump", "boat", "fin", "pleat", "fluke", "whale", "sea", "splash", "drip")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(760, 560, 960).tolist(), "target": at(560, 500, 80).tolist(), "fov": 80},
    "splash": {"pos": at(-880, -320, 900).tolist(), "target": at(-600, -560, 0).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Coral", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Shark", "Mass"), ("Gull", "Time"), ("Tern", "Charge"), ("Krill", "Space"))]
HIVES = []
