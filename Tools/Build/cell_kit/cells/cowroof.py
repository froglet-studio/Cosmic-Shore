"""A house with only the roof left showing, and the core's in the attic window, and there's a cow on it.

It was in the bottom field. It isn't now, and nor's the house.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cowroof"
SEED = 1641
NAME = "It Has Got as Far as the Church"
DESCRIPTION = "The river came up in the night. There was a man rang everybody up and he said get upstairs, and they all got upstairs. And in the morning it's very quiet. It's all brown, it's right up to the gutters, and there's a shed goes by, and there's a lot of apples. And there's a cow. It's on a roof. It's stood on the top with two feet down each side, and it's looking straight in front of it. And the roof's going along. There's a lady at her window with her tea, and it goes past, and it looks at her. She said it was more embarrassed than anything. She said good morning to it. It went by the school. It turned right round, quite slowly, so it could see where it had been. It mooed once, by the post office, and there was another one answered, from up the hill. They got it off at the church. They'd to take it down the stairs. It wouldn't look at the stairs. It kept its eyes shut and it held somebody's sleeve."
SUBJECT = "A living cow standing on the roof of a floating house in a flood."
PARTS = {"nucleus": "Itisgreener", "membrane": "Itisthatway", "cytoplasm": ("Crowsdontmind", "streams"), "sky": "Shecomesdowneventually"}
ORIGIN = {
    "maker": "a living cow, and a lot of rain",
    "today": "a lady at her window with her tea",
    "needs": "what was the High Street, at ten past seven in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FLOOD, ROOF, COW = W.TEAMS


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


def cow(w):
    P = curve([at(520, 760, 60), at(300, 800, 70), at(-20, 800, 80), at(-330, 810, 100)], 700, 960, 21); tube_(w, P, [(0, 150), (0.25, 190), (0.7, 186), (1, 138)], "cow", 42, 20, lambda t, f, i, q: W.BLUE if math.sin(9 * t + 2 * f) + math.cos(3 * f - 5 * t) > 0.75 else COW, Y)
    N = curve([at(-330, 800, 150), at(-470, 800, 240), at(-560, 770, 330)], 700, 1000, 22); tube_(w, N, [(0, 116), (1, 92)], "neck", 36, 11, lambda t, f, i, q: COW, Y)
    c = at(-590, 700, 380); f = W.unit(at(-0.86, -0.34, 0.40)); s, u = hd(w, c, f, (112, 116, 128), 190, (34, 14, 34), lambda i, d: W.BLUE if abs(d[0]) < 0.34 and d[2] > 0 else COW); w.part = "muzzle"; w.rod([hold(c + f * (112 + 23 * i) - u * (26 + 7 * i), 500, 1125) for i in range(6)], 120, 92, 23, lambda i, *_: ROOF if i == 5 else W.BLUE if i == 4 else COW, normal=u, taper=lambda t: 1.0 - 0.10 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 32 + f * 74, W.unit(s * m + f * 0.8), u, 46, ROOF); w.part = "ear"; rd(w, [c + s * m * (122 + 27 * i) + u * (44 - 7 * i) - f * 10 for i in range(5)], 62, 20, 26, lambda i, *_: W.BLUE if i == 2 else COW, normal=f, taper=lambda t: 0.8 + 0.7 * math.sin(math.pi * t)); w.part = "horn"; rd(w, [hold(c + s * m * (64 + 20 * i) + u * (104 + 8 * i + 5 * i * i), 500, 1105) for i in range(5)], 32, 30, 24, W.BLUE, taper=lambda t: 1.25 - 0.8 * t)
        for x0, z0 in ((-300, 100), (430, 60)):                            # two feet down each side
            L = curve([at(x0, 700, z0 + 60 * m), at(x0 - 20, 600, z0 + 150 * m), at(x0 + 10, 520, z0 + 190 * m)], 560, 800, 22); w.part = "leg"; w.rod(list(L), 88, 80, 22, lambda i, *_: W.BLUE if i > len(L) - 3 else COW, taper=lambda t: 1.3 - 0.5 * t)
    T = curve([at(660, 800, 40), at(760, 700, 60), at(770, 540, 90), at(740, 420, 110)], 700, 1080, 24); w.part = "tail"; w.rod(list(T), 30, 30, 24, lambda i, *_: W.BLUE if i > len(T) - 5 else COW, taper=lambda t: 0.8 + 1.1 * max(0, t - 0.7) * 3)


def house(w):
    up = 0.62
    for m in (-1, 1):                                                      # the slates, going back
        for j in range(12):
            x = 60 + 78 * j; y = 560 - up * x
            for k in range(8):
                p = at(m * x, y, 250 - 92 * k); w.part = "slate"
                if 488 < np.linalg.norm(p) < 1108:
                    w.plate(p, W.unit(at(m * up, 1, 0)), Z, (84, 20, 86), W.BLUE if (j + k) % 6 == 0 else ROOF)
            w.part = "gable"; p = at(m * x, y - 34, 330); w.plate(p, Z, W.unit(at(m, -up, 0)), (62, 40, 84), W.BLUE if j % 2 else ROOF) if np.linalg.norm(p) < 1112 else None
    for i in range(-11, 12):                                               # it's got a round window
        for j in range(13):
            x, y = 76 * i, -330 + 60 * j; p = at(x, y, 260)
            if y < 500 - up * abs(x) and 505 < math.hypot(x, y) and np.linalg.norm(p) < 1108:
                w.part = "board"; w.plate(p, Z, Y, (71, 18, 55), W.BLUE if i % 3 == 0 else ROOF)
    for i in range(48):
        a = i / 48 * math.tau; p = ring(a, 484, 270); w.part = "window"; w.plate(p, Z, ring(a, 1), (56, 40, 40), W.BLUE if i % 2 else FLOOD) if p @ Y > -330 else None
    c = at(520, 400, -260); w.part = "chimney"
    for j in range(8):
        for i in range(10):
            a = i / 10 * math.tau; w.plate(c + at(74 * math.cos(a), 52 * j, 74 * math.sin(a)), W.unit(at(math.cos(a), 0, math.sin(a))), Y, (42, 24, 44), W.BLUE if j == 7 or (i + j) % 4 == 0 else FLOOD) if np.linalg.norm(c + Y * 52 * j) < 1000 else None


def flood(w):
    for i in range(640):                                                   # it's right up to the gutters
        a = i * W.GOLDEN; r = 1040 * math.sqrt((i + 0.5) / 640); x, z = r * math.cos(a), r * math.sin(a); y = -420 + 34 * math.sin(x / 120 + z / 170) + 22 * math.cos(z / 80); p = at(x, y, z); w.part = "water"
        if 488 < np.linalg.norm(p) < 1108:
            w.plate(p, W.unit(Y + X * 0.28 * math.cos(x / 120 + z / 170) - Z * 0.25 * math.sin(z / 80)), X, (74, 13, 46), W.BLUE if i % 5 == 0 else FLOOD)
    for q in range(12):                                                    # and there's a lot of apples
        a = 2.39996 * q; p = at(820 * math.cos(a), -372 + 20 * math.sin(3 * q), 330 + 420 * abs(math.sin(a))); w.part = "apple"
        if 520 < np.linalg.norm(p) < 1060:
            ball(w, p, (X, Y, Z), (36, 34, 36), 24, (24, 16, 24), lambda i, d: W.BLUE if d[1] > 0.75 else COW)
    for r, n in ((110, 20), (190, 30), (270, 40)):
        for i in range(n):
            a = i / n * math.tau; p = at(-560, -620, 300) + at(r * math.cos(a), 0, r * math.sin(a)); w.part = "swirl"
            if 488 < np.linalg.norm(p) < 1108:
                w.plate(p, Y, W.unit(at(math.cos(a), 0, math.sin(a))), (math.tau * r / n * 0.8, 20, 34), FLOOD)


def build(w):
    cow(w)
    house(w)
    flood(w)
    B.first(w, "eye", "horn", "ear", "muzzle", "head", "neck", "leg", "cow", "tail", "window", "chimney", "apple", "gable", "slate", "board", "water", "swirl")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-820, 700, 1160).tolist(), "target": at(-560, 700, 300).tolist(), "fov": 80},
    "side": {"pos": at(900, 420, 900).tolist(), "target": at(100, 420, 100).tolist(), "fov": 100},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Willow", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Minnow", "Time"), ("Crayfish", "Charge"), ("Swallow", "Space"))]
HIVES = []
