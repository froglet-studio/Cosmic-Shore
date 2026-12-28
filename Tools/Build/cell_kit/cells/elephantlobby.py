"""An elephant walking through the front hall of a hotel, over the core, with her calf behind her and somebody at the desk not moving at all.

There's a mango tree on the other side. The hotel is in the way.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "elephantlobby"
SEED = 1581
NAME = "They Built It in the Way"
DESCRIPTION = "There was a tree. It's a wild mango, and they come for it every November when they drop. Her mother came. Her grandmother came. And then one year somebody had put a hotel there. Well, that's not going to stop anybody. She had a look at it. And there's a front door, and there's a back door, so. She ducks. She comes up the two steps and she goes past the desk, and there's a visitors' book. She puts her feet down as if she's in church. There's nine of them, there's little ones, and one always stops and has a look at the leaflets. And the girl on the desk just goes on writing. She doesn't look up. She's got good at it. They go out the other side, and there's the mangoes. They'll have an hour of that, and they'll come back the same way. They've never broken a thing. There's a couple from Leicester with their key out."
SUBJECT = "Elephants walking through the lobby of Mfuwe Lodge in Zambia to reach a wild mango tree, reception desk."
PARTS = {"nucleus": "Itusedtobecolder", "membrane": "Grandhotel", "cytoplasm": ("Cleanandjerk", "even"), "sky": "Readyornotthen"}
ORIGIN = {
    "maker": "living elephants, and a hotel",
    "today": "somebody whose grandmother came this way",
    "needs": "the front desk of a lodge at Mfuwe, in November",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HALL, PERSON, ELEPHANT = W.TEAMS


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


def elephant(w):
    P = curve([at(-600, 330, 0), at(-460, 600, 0), at(-80, 690, 0), at(280, 640, 0), at(470, 560, 60)], 610, 780, 22); tube_(w, P, [(0, 120), (0.25, 190), (0.6, 215), (0.88, 176), (1, 140)], "elephant", 40, 3.6, lambda t, f, i, q: W.BLUE if i % 6 == 5 else ELEPHANT, Y)
    c = at(590, 520, 250); f = W.unit(at(0.62, -0.22, 0.75)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (166, 178, 160), 330, (33, 7, 33), lambda i, d: W.BLUE if i % 14 == 0 else ELEPHANT)
    T = curve([c + f * 150 - u * 30, at(850, 330, 420), at(890, 40, 440), at(850, -230, 440), at(900, -400, 460)], 640, 1090, 22); L = len(T); tube_(w, T, [(0, 86), (0.4, 60), (1, 34)], "trunk", 24, 5, lambda t, f1, i, q: W.BLUE if i % 4 == 3 else ELEPHANT, Z)
    for m in (-1, 1):
        o = W.unit(s * m * 0.86 + u * 0.20 + f * 0.46); eye_(w, c + o * 176, o, u, 42, PERSON); w.part = "tusk"; V = [c + f * (140 + 27 * i) + s * m * (84 + 5 * i) - u * (92 + 16 * i - 1.9 * i * i) for i in range(8)]; rd(w, V, 34, 34, 27, lambda i, *_: W.BLUE if i > 5 else PERSON, taper=lambda t: 1.2 - 0.6 * t)
        for i in range(6):                                                 # an ear, out flat
            for j in range(6):
                x = 26 + 44 * i; y = 130 - 52 * j; p = c - f * 40 + s * m * (140 + x * 0.92) + u * y * (1 - 0.05 * i) - f * 0.10 * x; w.part = "ear"
                if (i / 5.6) ** 2 + ((y + 10) / 160) ** 2 < 1.15 and 484 < np.linalg.norm(p) < 1130:
                    w.plate(p, W.unit(f + s * m * 0.15), u, (40, 9, 48), W.BLUE if i == 5 or (i + j) % 6 == 0 else ELEPHANT)
        for x0, x1 in ((330, 500), (-430, -590)):
            step = 90 * m if x0 > 0 else -90 * m; A = curve([at(x0, 430, 110 * m), at(x1, 180, 170 * m), at(x1 + step * 0.6, -160, 180 * m), at(x1 + step, -600, 180 * m)], 510, 960, 23); tube_(w, A, [(0, 130), (0.4, 92), (0.9, 84), (1, 100)], "leg", 33, 3.6, lambda t, f1, i, q: W.BLUE if t > 0.95 or i % 6 == 5 else ELEPHANT, X)
    w.part = "tail"; rd(w, [at(-660 - 7 * i, 300 - 32 * i, 0) for i in range(11)], 26, 26, 31, lambda i, *_: W.BLUE if i > 8 else ELEPHANT)


def calf(w):
    P = curve([at(-960, -440, 160), at(-850, -340, 190), at(-690, -350, 220), at(-600, -390, 250)], 660, 1040, 19); tube_(w, P, [(0, 56), (0.4, 110), (0.8, 96), (1, 70)], "calf", 27, 6, lambda t, f, i, q: W.BLUE if i % 4 == 3 else ELEPHANT, Y); c = at(-520, -330, 310); f = W.unit(at(0.45, -0.1, 0.88)); s = W.unit(np.cross(Y, f)); w.part = "calfhead"; ball(w, c, (s, Y, f), (84, 88, 82), 120, (26, 8, 26), lambda i, d: W.BLUE if i % 11 == 0 else ELEPHANT)
    w.part = "calftrunk"; rd(w, [c + f * (80 + 22 * i) - Y * (24 + 30 * i - 3.4 * i * i) for i in range(8)], 38, 34, 28, lambda i, *_: W.BLUE if i % 3 == 2 else ELEPHANT, taper=lambda t: 1.3 - 0.7 * t)
    for m in (-1, 1):
        eye_(w, c + W.unit(s * m + f * 0.5) * 92, W.unit(s * m + f * 0.5), Y, 28, PERSON, "calfeye"); w.part = "calfear"; w.plate(c + s * m * 122 - f * 20, W.unit(f + s * m * 0.2), Y, (84, 16, 120), W.BLUE); w.part = "calfleg"
        for x in (-890, -680):
            rd(w, [at(x, -430 - 31 * i, 200 + 62 * m) for i in range(7)], 52, 24, 30, lambda i, *_: W.BLUE if i == 6 else ELEPHANT)


def hall(w):
    for i in range(-11, 12):
        for j in range(-11, 12):
            p = at(88 * i, -700, 88 * j); w.part = "hall"
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y, X, (80, 9, 80), W.BLUE if (i % 4 == 0) != (j % 4 == 0) else HALL)
    for i in range(9):                                                     # and there's a visitors' book
        for j in range(4):
            a = math.radians(48 + 6.6 * i); w.part = "desk"; w.plate(at(-60 + 45 * i, -670 + 52 * j, 650 + 40 * math.sin(math.pi * i / 8)), Z, Y, (41, 28, 48), W.BLUE if j == 3 or (i + j) % 5 == 0 else PERSON)
    w.part = "book"; w.plate(at(230, -470, 690), W.unit(Y + Z * 0.3), X, (80, 18, 110), W.BLUE); w.plate(at(60, -470, 690), Y, X, (44, 24, 44), HALL); w.plate(at(60, -440, 690), Y, X, (22, 24, 22), W.BLUE)
    b = at(150, -560, 560)                                                 # the girl on the desk goes on writing
    for j in range(5):
        r = 62 - 5 * j
        for i in range(10):
            a = i / 10 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "clerk"; w.plate(b + Y * 30 * j + o * r, o, Y, (math.tau * r / 10 * 0.86, 24, 27), W.BLUE if j == 4 else PERSON)
    w.part = "clerkface"; ball(w, b + Y * 196 + Z * 16, (X, Y, Z), (42, 46, 42), 44, (22, 17, 22), lambda i, d: PERSON if d[1] > 0.2 or d[2] < -0.2 else W.BLUE)
    for q in range(9):                                                     # there's the mangoes
        a = 2.4 * q; w.part = "mango"; ball(w, at(770 + 50 * math.cos(a), -560 - 40 * (q % 3), 330 + 24 * q - 90), (X, Y, Z), (27, 33, 27), 14, (24, 16, 24), lambda i, d: W.BLUE if i % 5 == 0 else PERSON)


def build(w):
    elephant(w)
    calf(w)
    hall(w)
    B.first(w, "eye", "tusk", "trunk", "head", "ear", "leg", "elephant", "tail", "calfeye", "calftrunk", "calfear", "calfhead", "calfleg", "calf", "book", "clerkface", "clerk", "desk", "mango", "hall")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(560, 460, 1140).tolist(), "target": at(620, 380, 300).tolist(), "fov": 86},
    "desk": {"pos": at(-160, -360, 1100).tolist(), "target": at(-40, -500, 560).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Butterfly", "Time"), ("Egret", "Charge"), ("Gecko", "Space"))]
HIVES = []
