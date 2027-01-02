"""A lioness going over the core with a cub in her mouth, and two more that she'll have to come back for.

It has gone quite limp.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "lionesscub"
SEED = 1401
NAME = "You Just Have to Go Limp"
DESCRIPTION = "They're moving house. They do it every few days, before the old one starts to smell of lions. She's got three, and one mouth. So it's one at a time, two hundred yards through the grass in the dark, and then back, and she can't count, so when she's fetched the last one she goes back once more to see. This is the second trip. She's got it by the loose bit at the back of the neck, in teeth that can go through a buffalo. It has stopped being anybody. All its legs have gone soft, and it's swinging, and it's got an expression. You could hang it on a hook. The other two are under a bush with their eyes shut, which is how you hide. One of them's got the hiccups."
SUBJECT = "A lioness carrying her cub in her mouth."
PARTS = {"nucleus": "Headdown", "membrane": "Plains", "cytoplasm": ("Tracks", "even"), "sky": "Backbackhesaid"}
ORIGIN = {
    "maker": "living lions, and long grass to be put down in",
    "today": "something terrible being very careful",
    "needs": "a plain with a warm hollow in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CUB, GRASS, LION = W.TEAMS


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


def lioness(w):
    P = curve([at(-590, 470, -80), at(-380, 640, -50), at(-20, 650, 0), at(320, 700, 40), at(560, 600, 90)], 620, 900, 27); tube_(w, P, [(0, 124), (0.22, 156), (0.5, 140), (0.8, 172), (1, 126)], "lioness", 38, 13, lambda t, f, i, q: CUB if abs(f) > 2.3 else W.BLUE if i % 7 == 6 else LION)
    N = curve([P[-1], at(700, 590, 200), at(790, 560, 290)], 680, 1010, 25); tube_(w, N, [(0, 126), (1, 98)], "neck", 33, 15, lambda t, f, i, q: CUB if abs(f) > 2.3 else W.BLUE if i % 5 == 4 else LION)
    c = at(800, 540, 350); f = W.unit(at(-0.15, -0.22, 0.96)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (128, 116, 118), 112, (33, 18, 33), lambda i, d: W.BLUE if i % 10 == 0 else CUB if d[1] < -0.35 else LION)
    w.part = "muzzle"; w.rod([hold(c + f * (110 + 22 * i) - u * 4, 474, 1145) for i in range(5)], 88, 62, 21, lambda i, *_: CUB if i > 2 else LION, taper=lambda t: 1.1 - 0.25 * t); w.part = "nose"; w.plate(hold(c + f * 224 + u * 22, 474, 1145), f, s, (22, 20, 40), GRASS)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.52 + u * 0.44 + f * 0.70) * 122; o = W.unit(e - c); w.part = "eye"; w.plate(hold(e, 474, 1145), o, u, (28, 22, 46), CUB); w.plate(hold(e + o * 21, 474, 1145), o, u, (17, 17, 17), W.BLUE)
        for r in (0, 28):
            for q in range(1 if r == 0 else 6):
                a = q / 6 * math.tau; w.part = "ear"; w.plate(hold(c + s * m * (98 + r * math.cos(a)) + u * (116 + r * math.sin(a)) - f * 20, 474, 1145), W.unit(f), s, (27, 18, 27), GRASS if r == 0 else LION)
        w.part = "tooth"; w.rod([hold(c + f * 196 + s * m * 34 - u * (42 + 19 * i), 474, 1140) for i in range(2)], 15, 17, 18, CUB)
    for K in ([P[-3] + Z * 80, at(570, 380, 200), at(640, 100, 230), at(560, -190, 260), at(620, -470, 290)], [P[-4] - Z * 90, at(590, 360, -130), at(540, 60, -170), at(500, -220, -190), at(430, -470, -180)],
              [P[2] + Z * 80, at(-590, 260, 160), at(-520, -20, 180), at(-640, -250, 170), at(-560, -480, 200)], [P[2] - Z * 90, at(-640, 270, -170), at(-660, 0, -200), at(-790, -180, -220), at(-780, -430, -220)]):
        Q = leg_(w, K, [(0, 108), (0.35, 66), (0.8, 48), (1, 66)], "leg", LION, CUB, 29, 15)
    T = curve([P[0] + at(-60, 30, 0), at(-780, 420, -90), at(-880, 200, -110), at(-930, 60, -110), at(-1010, 60, -110)], 640, 1080, 24); w.part = "tail"; w.rod(T, 34, 34, 22, lambda i, *_: W.BLUE if i % 5 == 4 else LION); w.rod([hold(T[-1] + at(-18 * i, 14 * i, 0), 500, 1112) for i in range(1, 4)], 56, 46, 21, GRASS)
    return c, f, s, u


def cub(w, c, f, u, k, limp, n0):
    """One that's being carried has a curved back and four feet with nobody in them."""
    s = np.cross(u, f)
    if limp:
        P = curve([c + u * 10, c + f * 30 - u * 70 * k, c + f * 16 - u * 190 * k, c - f * 60 * k - u * 280 * k], 480, 1100, 22); tube_(w, P, [(0, 46 * k), (0.4, 72 * k), (0.8, 78 * k), (1, 52 * k)], "cub", 25, 19, lambda t, x, i, q: W.BLUE if i % 4 == 3 else GRASS if (i + q) % 6 == 0 else CUB, f); h = c + f * 74 * k - u * 44 * k; hf = W.unit(f * 0.8 - u * 0.6)
        for m in (-1, 1):
            for q0 in (P[int(0.34 * len(P))], P[-2]):
                w.part = "cub leg"; w.rod([hold(q0 + s * m * (52 + 5 * i) * k + f * (40 - 4 * i) * k - u * 22 * i, 474, 1120) for i in range(6)], 32 * k, 32 * k, 20, lambda i, *_: LION if i == 5 else CUB, taper=lambda t: 1.1 - 0.3 * t)
        w.part = "cub tail"; w.rod([hold(P[-1] - u * (40 + 20 * i) - f * 8 * i, 474, 1120) for i in range(5)], 17, 17, 19, CUB)
    else:
        w.part = "cub"; ball(w, c, (s, u, f), (66 * k, 60 * k, 92 * k), 66, (28, 17, 28), lambda i, d: W.BLUE if i % 9 == 0 else GRASS if i % 7 == 0 else CUB); h = c + f * 104 * k + u * 40 * k; hf = f
        for m in (-1, 1):
            w.part = "cub leg"; w.rod([hold(c + f * (60 + 20 * i) * k + s * m * 44 * k - u * 56 * k, 474, 1120) for i in range(4)], 30 * k, 26 * k, 19, CUB)
    hs = W.unit(np.cross(u, hf)); hu = np.cross(hf, hs); w.part = "cub head"; ball(w, h, (hs, hu, hf), (54 * k, 50 * k, 52 * k), 38, (25, 16, 25), lambda i, d: W.BLUE if i % 11 == 5 else CUB); w.part = "cub nose"; w.plate(hold(h + hf * 62 * k - hu * 10, 474, 1130), hf, hs, (24, 20, 30), CUB); w.plate(hold(h + hf * 80 * k - hu * 4, 474, 1130), hf, hs, (12, 14, 16), GRASS)
    for m in (-1, 1):
        w.part = "cub ear"; w.plate(hold(h + hs * m * 46 * k + hu * 52 * k, 474, 1130), hf, hs, (32 * k, 17, 32 * k), LION); w.part = "cub eye"; w.plate(hold(h + W.unit(hs * m * 0.55 + hu * 0.3 + hf * 0.8) * 62 * k, 474, 1130), W.unit(hs * m * 0.55 + hu * 0.3 + hf * 0.8), hs, (22, 16, 8 if n0 else 16), W.BLUE)


def plain(w):
    for i in range(-14, 15):
        for j in range(-13, 14):
            x, z = 74 * i + 37 * (j % 2), 74 * j; p = at(x, -570 - 0.00022 * (x * x + z * z) + 14 * math.sin(0.6 * i), z); w.part = "plain"
            if 560 < np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(at(0.0004 * x, 1, 0.0004 * z)), X, (66, 18, 66), W.BLUE if (i * 2 + j) % 8 == 0 else CUB if (i * i + 3 * j) % 5 == 0 else GRASS)
    for q in range(130):
        a = q * W.GOLDEN; r = 420 + 480 * math.sqrt((q * 0.7549) % 1); x, z = r * math.cos(a), r * math.sin(a); L = 3 + (q * 3) % 7; L = 3 if z > 150 else L; w.part = "grass"; K = [v for v in [at(x + 1.0 * i * i * math.sin(q), -548 - 0.00022 * r * r + 24 * i, z + 0.8 * i * i * math.cos(q)) for i in range(L)] if 520 < np.linalg.norm(v) < 1110]
        if len(K) > 1:
            w.rod(K, 20, 13, 23, lambda i, *_, q=q: W.BLUE if i % 6 == 5 else CUB if q % 5 == 0 else GRASS, taper=lambda t: 1.3 - 0.7 * t)
    for q in range(9):                                                     # a bush, with somebody in it
        a = -0.4 + 0.42 * q; w.part = "bush"; K = curve([at(-250 - 40 * q, -640, 640), at(-300 - 50 * q, -470 + 40 * math.sin(a), 600), at(-400 - 40 * q, -420, 560)], 600, 1080, 24); w.rod(K, 24, 16, 22, lambda i, *_: W.BLUE if i % 4 == 3 else GRASS)


def build(w):
    c, f, s, u = lioness(w)
    cub(w, c + f * 214 - u * 52, W.unit(-s * 0.8 + f * 0.6), Y, 1.0, True, 0)
    cub(w, at(-330, -590, 560), W.unit(at(0.45, 0.05, 0.89)), Y, 1.0, False, 1)
    cub(w, at(-560, -600, 470), W.unit(at(0.75, 0.05, 0.66)), Y, 0.95, False, 1)
    plain(w)
    B.first(w, "eye", "nose", "tooth", "muzzle", "ear", "cub nose", "cub eye", "cub ear", "cub head", "cub leg", "cub", "cub tail", "head", "neck", "leg", "lioness", "tail", "plain", "grass", "bush")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 420, 1140).tolist(), "target": at(780, 400, 420).tolist(), "fov": 78},
    "two": {"pos": at(-300, -300, 1100).tolist(), "target": at(-440, -590, 500).tolist(), "fov": 76},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Mouse", "Space"))]
HIVES = []
