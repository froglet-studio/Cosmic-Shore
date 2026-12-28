"""A moose with its antlers right across the top, and its tongue down, licking the salt off a car.

The core's sat on the bonnet. It's getting done as well.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "moosesalt"
SEED = 1713
NAME = "He Has Only Done the One Side"
DESCRIPTION = "There's a sign. It's in Canada, in the mountains, and it lights up, and it says do not let moose lick your car. And you think, well, who'd let it. But it's the salt. They put it on the road, and it gets on your car, and they can't get it anywhere else in the winter, it's like crisps. And he'd only stopped to look at the map. And there's a tongue come down the window. It's as long as your arm. It's gone all the way up and all the way across, and there's this eye. And he's sat there. He daren't put the wipers on. And it's done the bonnet and it's done the lamps, it's very thorough, it's done behind the mirrors. And there's another one waiting. And he's got home, and his wife's come out, and she's said, oh, you've had it cleaned. And he's said, I've had half of it cleaned."
SUBJECT = "A bull moose licking road salt off a car in winter, tongue out over the bonnet, antlers wide"
PARTS = {"nucleus": "Hemeanttodothat", "membrane": "Veins", "cytoplasm": ("Snowflake", "even"), "sky": "Aboutthirtythousand"}
ORIGIN = {
    "maker": "a living moose that is short of salt",
    "today": "a man who only stopped to look at the map",
    "needs": "a road in the Rockies, in the middle of the winter",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CAR, SNOW, MOOSE = W.TEAMS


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


def moose(w):
    c = at(0, 790, 60); f = W.unit(at(0, -0.62, 0.78)); s = X; u = W.unit(np.cross(f, s)); u = u if u[1] > 0 else -u; M = curve([at(0, 900, 110), at(0, 800, 250), at(0, 650, 350), at(0, 510, 410)], 560, 1000, 21); tube_(w, M, [(0, 150), (0.4, 112), (0.75, 128), (1, 112)], "face", 38, 24, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else MOOSE, X); w.part = "nose"; ball(w, at(0, 480, 440), (X, Y, Z), (124, 84, 84), 110, (34, 30, 32), lambda i, d: MOOSE)
    for m in (-1, 1):
        w.part = "nostril"; disc_(w, at(56 * m, 490, 538), W.unit(at(0.3 * m, 0.1, 1)), 20, W.BLUE, "nostril", 4, 24); eye_(w, at(134 * m, 835, 330), W.unit(at(0.5 * m, 0.15, 0.85)), Y, 54, CAR); w.part = "ear"; rd(w, [at((160 + 24 * k) * m, 790 - 12 * k, 130) for k in range(8)], 74, 32, 26, lambda k, *_: SNOW if k in (3, 4) else MOOSE, normal=Z, taper=lambda t: 0.75 + 0.6 * math.sin(3 * t))
        for i in range(11):                                                # you'd want to give him some room
            for j in range(6):
                x = 250 + 52 * i; y0 = 830 - 0.00050 * (x - 250) ** 2; h = 46 * j; p = at(x * m, y0 + h - 60, -10)
                if j < 1.8 + 3.2 * math.sin(math.pi * (i + 1.5) / 12.5) and np.linalg.norm(p) < 1104:
                    w.part = "antler"; w.plate(p, Z, X, (43, 44, 48), W.BLUE if j == 0 or (i + j) % 6 == 0 else MOOSE)
        for k in range(5):
            x = 330 + 116 * k; y0 = 830 - 0.00050 * (x - 250) ** 2 + 90 + 46 * (3.0 * math.sin(math.pi * (k * 2.2 + 3) / 12.5)) - 40; w.part = "tine"; rd(w, [at((x + 6 * g) * m, y0 + 26 * g, 0) for g in range(4)], 40, 38, 25, SNOW, taper=lambda t: 1.2 - 0.6 * t)
        w.part = "beam"; rd(w, [at((110 + 25 * k) * m, 850 - 6 * k, 0) for k in range(7)], 60, 56, 24, MOOSE)
        L = curve([at(300 * m, 520, -190), at(450 * m, 250, -170), at(520 * m, -120, -150), at(520 * m, -700, -130)], 510, 1000, 23); w.part = "leg"; w.rod(list(L), 84, 80, 23, lambda k, *_: W.BLUE if k % 8 == 7 else SNOW if k > len(L) - 9 else MOOSE, taper=lambda t: 1.35 - 0.6 * math.sqrt(t))
    P = curve([at(0, 700, -120), at(0, 600, -330), at(0, 400, -620), at(0, 260, -820)], 560, 1000, 23); tube_(w, P, [(0, 170), (0.4, 230), (1, 200)], "moose", 50, 18, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else MOOSE, X); w.part = "tongue"; rd(w, list(curve([at(0, 390, 540), at(20, 290, 540), at(60, 180, 510), at(150, 90, 500)], 500, 800, 21)), 92, 60, 21, lambda k, *_: W.BLUE if k % 6 == 5 else SNOW, normal=Z)
    w.part = "bell"; rd(w, [at(0, 560 - 0 * k, 330) + at(0, -26 * k, 20 * k) for k in range(2)], 60, 50, 25, MOOSE)


def car(w):                                                                # he'd only stopped to look at the map
    for i in range(-8, 9):
        for j in range(5):
            p = at(76 * i, -500 - 60 * j, 520 - 0.00014 * (76 * i) ** 2); w.part = "front"; w.plate(p, Z, Y, (71, 26, 55), W.BLUE if j == 0 or (j in (2, 3) and abs(i) < 4 and i % 2) else CAR) if np.linalg.norm(p) < 1104 else None
        for j in range(9):
            p = at(76 * i, -455 - 0.00008 * (76 * i) ** 2, 470 - 76 * j); w.part = "bonnet"; w.plate(p, Y, X, (71, 34, 71), W.BLUE if abs(i) == 5 else CAR) if 512 < np.linalg.norm(p) < 1104 else None
        for j in range(6):
            p = at((76 - 4 * j) * i, -400 + 62 * j, -470 - 30 * j); w.part = "screen"; w.plate(p, W.unit(Z + Y * 0.5), Y, (60, 22, 58), W.BLUE if j == 5 or abs(i) == 8 else CAR) if 540 < np.linalg.norm(p) < 1104 and (abs(i) == 8 or j == 5 or (i + 8) % 5 == 2) else None
    for m in (-1, 1):
        for r, n, k, C in ((82, 15, 40, W.BLUE), (42, 8, 38, SNOW), (12, 3, 26, SNOW)):
            for i in range(n):
                a = i / n * math.tau; w.part = "lamp"; w.plate(at(480 * m, -600, 560) + ring(a, r), Z, ring(a, 1), (math.tau * r / n * 0.86, 38, k), C)
        w.part = "mirror"; ball(w, at(720 * m, -330, 60), (X, Y, Z), (62, 44, 34), 26, (30, 28, 30), lambda i, d: W.BLUE if i % 4 == 0 else CAR)
    for i in range(520):
        a = i * W.GOLDEN; r = 740 * math.sqrt((i + 0.5) / 520); p = at(r * math.cos(a), -835 + 20 * math.sin(r / 60 + 2 * a), r * math.sin(a)); w.part = "snow"
        if np.linalg.norm(p) < 1104:
            w.plate(p, Y, X, (56, 40, 56), W.BLUE if i % 8 == 0 else SNOW)


def build(w):
    moose(w)
    car(w)
    B.first(w, "nostril", "eye", "tongue", "nose", "ear", "beam", "tine", "antler", "face", "bell", "leg", "moose", "lamp", "mirror", "front", "bonnet", "screen", "snow")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 620, 1200).tolist(), "target": at(0, 480, 240).tolist(), "fov": 80},
    "car": {"pos": at(-620, -160, 1060).tolist(), "target": at(-60, -240, 120).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Swallow", "Time"), ("Moth", "Charge"), ("Fox", "Space"))]
HIVES = []
