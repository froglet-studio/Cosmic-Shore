"""An alpaca standing over the core with its neck up and its ears up, and nine hens going about underneath it.

There's a fox. It's seen the fox. The fox knows.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "alpacahens"
SEED = 1560
NAME = "It Thinks They Are Its Sisters"
DESCRIPTION = "There was a fox getting the hens, every week, there was one gone. So somebody lent them an alpaca. It was on its own, it'd fallen out with somebody. And it stood in the yard and looked at the hens, and the hens looked at it, and by teatime it had counted them. It goes in with them at night. It doesn't sleep, it sits by the door. It's got a face like somebody's aunt on a coach trip and it hums. And if there's anything comes under that fence, it goes up on its toes and makes a noise like a car alarm, and it runs straight at it and stamps. There's not been one gone since March. They sit on it when it's wet. It's very soft, they've noticed that. It can't lay an egg, but it does sit down with them in the morning, and it's got a look on its face as if it's trying."
SUBJECT = "alpaca guarding a flock of hens from a fox, livestock guardian camelid on a poultry farm"
PARTS = {"nucleus": "Neutralexpression", "membrane": "Shelaiditherself", "cytoplasm": ("Feather", "even"), "sky": "Shehasbeenreadysincesix"}
ORIGIN = {
    "maker": "living alpacas, and somebody else's hens",
    "today": "somebody on nights",
    "needs": "a hen run in Shropshire, just before it's light",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
YARD, HEN, WOOL = W.TEAMS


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


def beast(w, c, f, u, k, col, tag, legs, ears=True, wool=False):
    """a small four-legged one: c its middle, f its front, u its up, k its size"""
    s = np.cross(u, f)
    ok = lambda v: 484 < np.linalg.norm(v) < 1132
    w.part = tag; ball(w, c, (s, u, f), (k * 0.36, k * 0.38, k * 0.62), int(70 + k * 0.4), (k * 0.17, 14, k * 0.17), lambda i, d: W.BLUE if i % 11 == 0 else col)
    h = c + f * k * 0.86 + u * k * 0.42; w.part = tag + "head"; ball(w, h, (s, u, f), (k * 0.22, k * 0.22, k * 0.28), 44, (k * 0.13, 13, k * 0.13), lambda i, d: legs)
    w.part = tag + "head"; V = [h + f * k * (0.32 + 0.10 * i) - u * k * 0.05 for i in range(3)]
    if ok(V[-1]):
        w.rod(V, k * 0.24, k * 0.20, k * 0.10, legs)
    for m in (-1, 1):
        V = [h + s * m * k * (0.22 + 0.10 * i) + u * k * (0.12 - 0.03 * i) for i in range(3)]; w.part = tag + "ear"
        if ears and ok(V[-1]):
            w.rod(V, k * 0.16, 13, k * 0.11, legs, normal=f)
        e = h + s * m * k * 0.21 + u * k * 0.09 + f * k * 0.14; w.part = tag + "eye"; w.plate(e, s * m, u, (k * 0.10, 15, k * 0.10), W.BLUE)


def alpaca(w):
    P = curve([at(-560, 480, 0), at(-300, 690, 0), at(60, 740, 0), at(360, 660, 20), at(470, 590, 40)], 640, 800, 21); tube_(w, P, [(0, 120), (0.2, 206), (0.6, 214), (0.9, 170), (1, 120)], "alpaca", 40, 5, lambda t, f, i, q: W.BLUE if i % 6 == 5 else WOOL, Y)
    for q in range(110):                                                   # it's very soft, they've noticed that
        t = 0.04 + 0.9 * ((q * 0.7549) % 1); a = q * W.GOLDEN; i = int(t * (len(P) - 1)); o = Y * math.cos(a) + Z * math.sin(a); r = 110 + 116 * math.sin(math.pi * min(1, 0.2 + 0.7 * t)); w.part = "curl"; V = [v for v in [P[i] + o * (r + 14 * k) + X * 9 * math.sin(2 * k + q) for k in range(3)] if 500 < np.linalg.norm(v) < 1110]
        if len(V) > 2:
            w.rod(V, 44, 34, 15, W.BLUE if q % 5 == 0 else WOOL, normal=o)
    N = curve([at(440, 620, 40), at(640, 600, 110), at(710, 610, 210), at(680, 670, 270)], 720, 1080, 20); tube_(w, N, [(0, 120), (0.5, 88), (1, 78)], "neck", 30, 14, lambda t, f, i, q: W.BLUE if i % 5 == 4 else WOOL, Z)
    c = at(650, 680, 330); f = W.unit(at(0.42, -0.10, 0.90)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (104, 96, 112), 190, (28, 15, 28), lambda i, d: W.BLUE if i % 13 == 0 else WOOL)
    for q in range(17):                                                    # like somebody's aunt
        a = q * W.GOLDEN; r = 74 * math.sqrt((q + 0.5) / 17); w.part = "fringe"; b = c + u * 84 + s * r * math.cos(a) + f * r * math.sin(a); w.rod([hold(b + u * 17 * k + s * 0.16 * r * math.cos(a) * k, 484, 1150) for k in range(3)], 34, 30, 17, lambda i, *_: W.BLUE if i == 2 else WOOL)
    w.part = "muzzle"; w.rod([hold(c + f * (106 + 19 * i) - u * (16 + 4 * i), 484, 1150) for i in range(5)], 88, 72, 19, lambda i, *_: W.BLUE if i == 4 else HEN, taper=lambda t: 1.15 - 0.4 * t)
    for m in (-1, 1):
        o = W.unit(s * m * 0.76 + u * 0.24 + f * 0.58); w.part = "eye"; w.plate(c + o * 116, o, u, (46, 22, 40), HEN); w.plate(c + o * 138, o, u, (22, 17, 20), W.BLUE)
        w.part = "ear"; w.rod([v for v in [c + s * m * (66 + 8 * i - 1.6 * i * i) + u * (94 + 20 * i) - f * 44 for i in range(6)] if np.linalg.norm(v) < 1155], 44, 18, 24, lambda i, *_: W.BLUE if i in (2, 5) else HEN, normal=f, taper=lambda t: 0.7 + 0.8 * math.sin(math.pi * t))
        for x0, x1 in ((330, 520), (-430, -590)):
            A = curve([at(x0, 520, 110 * m), at(x1, 260, 150 * m), at(x1 + 20, -80, 160 * m), at(x1, -420, 170 * m), at(x1 + 20, -640, 180 * m)], 520, 900, 21); tube_(w, A, [(0, 118), (0.25, 84), (0.5, 60), (0.8, 50), (1, 58)], "leg", 28, 5, lambda t, f1, i, q: HEN if t > 0.93 else W.BLUE if i % 6 == 5 else WOOL, X)


def hen(w, c, f, k, col):
    s = np.cross(Y, f); K = [c - f * k * 0.55 + Y * k * 0.35, c - f * k * 0.2, c + f * k * 0.25 + Y * k * 0.02, c + f * k * 0.5 + Y * k * 0.4]
    P = curve(K, 500, 1070, 17); tube_(w, P, [(0, k * 0.10), (0.35, k * 0.36), (0.7, k * 0.32), (1, k * 0.15)], "hen", k * 0.17, 20, lambda t, g, i, q: W.BLUE if i % 4 == 3 else col, Y)
    h = c + f * k * 0.58 + Y * k * 0.62; w.part = "henhead"; ball(w, h, (s, Y, f), (k * 0.15, k * 0.16, k * 0.17), 22, (k * 0.13, 13, k * 0.13), lambda i, d: col); w.part = "comb"
    w.rod([h + f * k * (0.10 - 0.09 * i) + Y * k * 0.24 for i in range(3)], 16, k * 0.14, k * 0.09, WOOL); w.rod([h + f * k * (0.22 + 0.08 * i) for i in range(2)], k * 0.09, k * 0.08, k * 0.08, WOOL)
    for j in range(-2, 3):
        w.part = "hentail"; w.rod([c - f * k * (0.55 + 0.10 * i) + Y * k * (0.42 + 0.13 * i) + s * k * 0.09 * j for i in range(4)], k * 0.13, 13, k * 0.14, lambda i, *_: W.BLUE if i == 3 else col)
    for m in (-1, 1):
        w.part = "henleg"; w.rod([c + s * m * k * 0.14 - Y * k * (0.40 + 0.12 * i) for i in range(3)], 14, 14, k * 0.12, WOOL)


def yard(w):
    for q in range(9):
        a = q / 9 * math.tau + 0.2; r = 640 + 90 * math.sin(2.3 * q); b = a + 1.6 + 0.7 * math.sin(3 * q); hen(w, at(r * math.cos(a), -640, r * math.sin(a)), at(math.cos(b), 0, math.sin(b)), 128, HEN)
    for i in range(330):
        a = i * W.GOLDEN; r = 790 * math.sqrt((i + 0.5) / 330); p = at(r * math.cos(a), -752 - 0.02 * r, r * math.sin(a)); b = 2.1 * a; w.part = "yard"
        if np.linalg.norm(p) < 1098:
            w.plate(p, W.unit(at(0.15 * math.cos(b), 1, 0.15 * math.sin(b))), at(math.cos(b), 0, math.sin(b)), (54, 10, 58), W.BLUE if i % 12 == 0 else YARD)
    for i in range(30):                                                    # under that fence
        a = math.radians(188 + 164 * i / 29); p = at(1000 * math.cos(a), -330, 1000 * math.sin(a) * 0.98); w.part = "fence"; w.rod([v for v in [p + Y * 46 * j for j in range(-3, 4)] if np.linalg.norm(v) < 1108], 40, 16, 46, lambda j, *_: W.BLUE if j == 6 else YARD)


def build(w):
    alpaca(w)
    yard(w)
    B.first(w, "eye", "ear", "fringe", "muzzle", "head", "neck", "curl", "leg", "alpaca", "comb", "henhead", "hentail", "hen", "henleg", "fence", "yard")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(760, 860, 1010).tolist(), "target": at(600, 760, 200).tolist(), "fov": 82},
    "hens": {"pos": at(-420, -420, 1040).tolist(), "target": at(0, -620, 240).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Mouse", "Time"), ("Beetle", "Charge"), ("Moth", "Space"))]
HIVES = []
