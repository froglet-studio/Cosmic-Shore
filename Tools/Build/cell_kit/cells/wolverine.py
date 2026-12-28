"""A wolverine lying on top of the core, which is its dinner and is frozen solid, with a wolf on each side.

It's about the size of a spaniel.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "wolverine"
SEED = 1385
NAME = "There Are Only Two of Them"
DESCRIPTION = "It found this. It was a caribou, it's been dead since Christmas and it's as hard as a piano. It can bite through that, it has got a tooth at the back that goes sideways. It smells of something nobody has a word for. And along come some wolves, and wolves can count, and they look at it and see a small wide angry bath mat. There are two of them, and they've got friends. They come a bit closer. It gets up on top. It puts its ears back and makes a noise like a chain saw being started in a church. It's been known to do this to bears. It hasn't thought about how it's going to end, it never does. One of the wolves remembers something that he'd left on the other side of the hill."
SUBJECT = "A wolverine defending a frozen carcass from two wolves."
PARTS = {"nucleus": "Somebodysin", "membrane": "Sleddogs", "cytoplasm": ("Snowmen", "even"), "sky": "Snowfirs"}
ORIGIN = {
    "maker": "living wolverines, and wolves with good manners",
    "today": "a small creature that can't be told",
    "needs": "a cold place where dinner keeps",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SNOW, WOLF, WOLVERINE = W.TEAMS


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


def hide_(w, P, V, part, pane, thick, look, back=Y):
    b = B.Body(B.path(P), V, V, back=back); skin(w, b, len(P), pane, thick, lambda t, f, i, q: (part, look(t, f, i, q))); return b


def wolverine(w):
    """Flat out over the top of it, face on, with everything it's got showing."""
    P = curve([at(520, 330, -330), at(330, 620, -200), at(60, 700, 0), at(-40, 650, 200)], 600, 900, 26); n = len(P); hide_(w, P, [(0, 128), (0.35, 214), (0.75, 208), (1, 150)], "body", 44, 12, lambda t, f, i, q: W.BLUE if i % 7 == 6 else SNOW if 1.0 < abs(f) < 1.5 else WOLVERINE)
    c = at(-40, 690, 330); f = W.unit(at(-0.06, -0.12, 0.99)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"
    ball(w, c, (s, u, f), (178, 142, 130), 150, (36, 18, 36), lambda i, d: SNOW if d[1] > 0.55 and abs(d[0]) > 0.25 else W.BLUE if i % 12 == 0 else WOLVERINE)
    for i in range(5):                                                     # a snarl
        r = 104 - 9 * i; k = int(math.tau * r / 31)
        for q in range(k):
            t = q / k * math.tau; o = s * math.cos(t) * 1.1 + u * math.sin(t) * 0.86; w.part = "mouth"; w.plate(hold(c + f * (116 + 21 * i) - u * 26 + o * r, 474, 1140), W.unit(o + f * 0.2), f, (math.tau * r / k * 0.88, 16, 22), W.BLUE if i == 1 else WOLVERINE)
    for j in range(-3, 4):
        for up in (-1, 1):
            L = 4 if abs(j) == 2 else 2; w.part = "tooth"; w.rod([hold(c + f * 214 - u * 26 + s * 24 * j + u * up * (66 - 5 * abs(j) - 16 * i), 474, 1145) for i in range(L)], 21, 24, 21, SNOW)
    for i in range(3):
        w.part = "nose"; w.plate(hold(c + f * 206 + u * 74 + s * 25 * (i - 1), 474, 1145), f, s, (26, 28, 23), W.BLUE if i == 1 else WOLF)
    for m in (-1, 1):
        e = c + s * m * 70 + u * 72 + f * 118; w.part = "eye"; w.plate(hold(e, 474, 1145), W.unit(f + u * 0.3), W.unit(s + u * 0.4 * m), (32, 24, 46), SNOW); w.plate(hold(e + f * 22, 474, 1145), f, s, (17, 18, 17), W.BLUE)
        for r in (0, 30, 56):
            k = max(1, int(math.tau * r / 31))
            for q in range(k):
                t = q / k * math.tau; w.part = "ear"; w.plate(hold(c + s * m * (176 + r * math.cos(t)) + u * (104 + r * math.sin(t)), 474, 1140), W.unit(f + u * 0.4), s, (28, 17, 28), W.BLUE if r == 30 and q % 2 else WOLVERINE)
        Q = curve([at(m * 150, 640, 220), at(m * 360, 520, 330), at(m * 470, 290, 390), at(m * 420, 90, 440)], 560, 1020, 24); hide_(w, Q, [(0, 116), (0.5, 86), (1, 82)], "arm", 32, 14, lambda t, f_, i, q: W.BLUE if i % 6 == 5 else WOLVERINE, Z)
        for j in range(-2, 3):                                             # it's got hold of it
            g = W.unit(at(-m * 0.25 + 0.27 * j, -0.92, 0.10)); w.part = "claw"; w.rod([hold(Q[-1] + g * (62 + 23 * i) + Z * 18, 478, 1130) for i in range(5)], 21, 26, 22, lambda i, *_: W.BLUE if i == 4 else SNOW, taper=lambda t: 1.2 - 0.6 * t)
    for j in range(9):                                                     # a tail like a bottle brush
        g = W.unit(at(0.62, 0.55 - 0.08 * (j % 3), 0.35 * math.sin(2.1 * j) - 0.15)); w.part = "tail"; w.rod([hold(P[0] + at(90, 70, -40) + g * 25 * (i + 1) + at(0, 14 * (j - 4), 17 * (j % 3 - 1)), 480, 1115) for i in range(11 - j % 3)], 26, 18, 24, lambda i, *_: W.BLUE if i % 5 == 4 else WOLVERINE)


def wolf(w, m):
    P = curve([at(m * 960, -220, -420), at(m * 960, -120, -190), at(m * 900, -60, 40)], 700, 1060, 27); n = len(P); hide_(w, P, [(0, 100), (0.5, 122), (1, 128)], "wolf", 36, 15, lambda t, f, i, q: W.BLUE if i % 6 == 5 else WOLF)
    N = curve([P[-1], at(m * 830, 60, 160), at(m * 760, 90, 260)], 600, 1060, 25); hide_(w, N, [(0, 124), (1, 82)], "wolf", 34, 15, lambda t, f, i, q: W.BLUE if i % 5 == 4 else WOLF)
    c = at(m * 735, 110, 320); f = W.unit(at(-m * 0.80, 0.05, 0.60)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "wolf head"; ball(w, c, (s, u, f), (92, 92, 104), 80, (31, 20, 31), lambda i, d: W.BLUE if i % 9 == 0 else WOLF)
    w.part = "wolf nose"; w.rod([hold(c + f * (108 + 23 * i) - u * 14, 474, 1140) for i in range(6)], 60, 52, 22, lambda i, *_: SNOW if i == 5 else WOLF, taper=lambda t: 1.15 - 0.5 * t)
    for j in (-1, 1):
        w.part = "wolf eye"; e = c + W.unit(s * j * 0.7 + u * 0.4 + f * 0.6) * 100; w.plate(hold(e, 474, 1145), W.unit(e - c), u, (32, 26, 32), SNOW); w.plate(hold(e + W.unit(e - c) * 22, 474, 1145), W.unit(e - c), u, (15, 17, 15), W.BLUE)
        for h in range(4):
            w.part = "wolf ear"; w.plate(hold(c + s * j * 58 + u * (92 + 23 * h) - f * (12 + 6 * h), 474, 1145), W.unit(f + s * j * 0.3), u, (54 - 13 * h, 16, 22), W.BLUE if h == 1 else WOLF)
        for z0 in (60, -380):
            K = W.resample(np.array([at(m * 900 + 50 * j, -130, z0), at(m * 860 + 50 * j, -370, z0 + 30), at(m * 830 + 50 * j, -590, z0 + 20)]), 25); w.part = "wolf leg"; w.rod([hold(v, 540, 1112) for v in K], 46, 44, 24, lambda i, *_: W.BLUE if i % 6 == 5 else WOLF, taper=lambda t: 1.3 - 0.5 * t)
    T = [P[0] + at(m * 6 * i, -26 * i, -8 * i) for i in range(11)]; w.part = "wolf tail"; w.rod([hold(v, 540, 1112) for v in T], 58, 50, 25, lambda i, *_: W.BLUE if i % 4 == 3 else WOLF, taper=lambda t: 0.7 + 0.9 * math.sin(math.pi * t))


def snow(w):
    for i in range(-15, 16):
        for j in range(-12, 13):
            x, z = 72 * i + 36 * (j % 2), 74 * j; p = at(x, -700 - 0.00016 * (x * x + z * z) + 30 * math.sin(0.5 * i + 0.3 * j), z); w.part = "snow"
            if 560 < np.linalg.norm(p) < 1118:
                w.plate(p, W.unit(at(-0.2 * math.cos(0.5 * i), 1, 0)), X, (66, 18, 68), W.BLUE if (i + 2 * j) % 7 == 0 else SNOW)
    for m in (-1, 1):                                                      # antlers, sticking up out of it
        A = curve([at(m * 190, -590, 330), at(m * 420, -470, 400), at(m * 560, -270, 400), at(m * 540, -110, 400)], 560, 1080, 24); w.part = "antler"; w.rod(A, 34, 34, 23, lambda i, *_: W.BLUE if i % 5 == 4 else SNOW)
        for i in (5, 10, 15):
            if i < len(A):
                w.rod([hold(A[i] + at(m * 0.62, 0.72, 0.2) * (24 + 23 * h), 500, 1115) for h in range(5)], 25, 25, 22, lambda h, *_: W.BLUE if h == 4 else SNOW)


def build(w):
    wolverine(w)
    for m in (-1, 1):
        wolf(w, m)
    snow(w)
    B.first(w, "eye", "tooth", "nose", "mouth", "claw", "ear", "head", "arm", "body", "tail", "wolf eye", "wolf nose", "wolf ear", "wolf head", "wolf", "wolf leg", "wolf tail", "antler", "snow")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-60, 800, 1130).tolist(), "target": at(-40, 680, 350).tolist(), "fov": 80},
    "wolf": {"pos": at(-420, 360, 1040).tolist(), "target": at(-780, 60, 220).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Tern", "Time"), ("Skua", "Charge"), ("Mouse", "Space"))]
HIVES = []
