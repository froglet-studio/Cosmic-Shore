"""A serval in the middle of a jump over the core, coming down on something with both front feet.

It has done this with its ears.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "servaljump"
SEED = 1435
NAME = "She Heard It Turn Over"
DESCRIPTION = "She hasn't seen it. She's been standing in the long grass with her eyes shut, with those ears, listening to a mouse decide something. Then she went straight up. She can go up nine feet. And she's coming down on a place that's only a noise, with both front feet together, and it's going to be the right place about half the time, which is better than a lion does. She's got the longest legs of any cat for the size of her and the biggest ears, and no money left over for a tail. The mouse has just heard the grass stop. It doesn't know what that means. There's a hole eight inches to its left. It's thinking it might go and see if there are any seeds over there."
SUBJECT = "A serval pouncing on a mouse in long grass."
PARTS = {"nucleus": "Doingthehall", "membrane": "Lidwasloose", "cytoplasm": ("Crumbs", "even"), "sky": "Comingdown"}
ORIGIN = {
    "maker": "living servals, and living mice in long grass",
    "today": "a jump that lands on a sound",
    "needs": "tall grass with somebody above it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SPOT, GRASS, SERVAL = W.TEAMS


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


def serval(w):
    P = curve([at(-660, 420, 0), at(-460, 620, 0), at(-100, 740, 10), at(270, 700, 20), at(520, 540, 30)], 620, 900, 23); tube_(w, P, [(0, 112), (0.2, 142), (0.5, 118), (0.8, 142), (1, 108)], "serval", 33, 5, lambda t, f, i, q: SPOT if (i % 4 == 1 and q % 3 == (i // 4) % 3) else W.BLUE if i % 8 == 7 else SERVAL, Z)
    N = curve([P[-1], at(620, 480, 60), at(690, 440, 90)], 640, 1000, 22); tube_(w, N, [(0, 104), (1, 78)], "neck", 30, 9, lambda t, f, i, q: SPOT if i % 3 == 1 and q % 2 else SERVAL, Z)
    c = at(735, 420, 260); f = W.unit(at(0.18, -0.50, 0.85)); s = W.unit(np.cross(at(0.30, 0.9, 0.2), f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (122, 112, 118), 150, (30, 16, 28), lambda i, d: SPOT if d[1] > 0.5 and abs(d[0]) > 0.25 and i % 2 else W.BLUE if i % 12 == 0 else SERVAL)
    w.part = "muzzle"; w.rod([hold(c + f * (112 + 18 * i) - u * 26, 474, 1145) for i in range(3)], 78, 58, 18, lambda i, *_: W.BLUE if i == 2 else SPOT, normal=u, taper=lambda t: 1.15 - 0.4 * t)
    for m in (-1, 1):                                                      # the ears are most of it
        g = W.unit(u * 0.80 + s * m * 0.60); fr = f; w.part = "ear"
        w.rod([hold(c + g * (108 + 22 * i) + s * m * 10, 474, 1145) for i in range(10)], 124, 17, 21, lambda i, *_: SPOT if i in (3, 4, 8, 9) else W.BLUE if i == 5 else SERVAL, normal=fr, taper=lambda t: 1.15 * math.sqrt(max(0.05, 1 - (max(0, t - 0.1) / 0.95) ** 2)))
        e = c + W.unit(s * m * 0.48 + u * 0.20 + f * 0.85) * 126; w.part = "eye"; w.rod([hold(e + s * m * 17 * i + u * 6 * i, 474, 1145) for i in range(-1, 2)], 27, 24, 17, W.BLUE)
        leg_(w, [P[-3] + at(40, -40, 70 * m), at(690, 190, 60 + 70 * m), at(760, -60, 130 + 50 * m), at(700, -330, 210 + 45 * m)], [(0, 78), (0.35, 50), (0.75, 36), (1, 44)], "leg", SERVAL, SPOT, 27, 8)
        leg_(w, [P[2] + at(-20, -50, 80 * m), at(-790, 220, 90 * m), at(-900, 20, 95 * m), at(-880, -250, 90 * m), at(-960, -420, 85 * m)], [(0, 96), (0.3, 64), (0.65, 36), (1, 40)], "leg", SERVAL, SPOT, 27, 8)
    w.part = "tail"; w.rod([hold(P[0] + at(-34 - 20 * i, 60 + 15 * i - 0.9 * i * i, 0), 474, 1120) for i in range(12)], 44, 44, 23, lambda i, *_: SPOT if i % 3 == 2 or i > 9 else SERVAL)


def mouse(w):
    c = at(640, -470, 330); f = W.unit(at(-0.85, 0.1, 0.5)); s = W.unit(np.cross(Y, f)); w.part = "mouse"; ball(w, c, (s, Y, f), (38, 38, 58), 44, (21, 13, 21), lambda i, d: W.BLUE if i % 9 == 0 else SPOT)
    for m in (-1, 1):
        w.part = "mouse"; w.rod([hold(c + f * 44 + Y * (38 + 12 * i) + s * m * (20 + 6 * i), 474, 1130) for i in range(3)], 24, 11, 12, SPOT, normal=f)
    w.rod([hold(c - f * (66 + 17 * i) + Y * (-20 + 2 * i), 474, 1130) for i in range(6)], 10, 10, 17, SPOT)


def grass(w):
    for i in range(-14, 15):
        for j in range(-13, 14):
            x, z = 74 * i + 37 * (j % 2), 76 * j; p = at(x, -590 + 22 * math.sin(0.5 * i) * math.cos(0.45 * j) - 0.00020 * (x * x + z * z), z); w.part = "ground"
            if np.linalg.norm(p) < 1105:
                w.plate(p, Y, X, (66, 4, 66), W.BLUE if (2 * i + j) % 9 == 0 else GRASS)
    for q in range(190):
        a = q * W.GOLDEN; r = 330 + 640 * ((q * 0.7549) % 1); b = at(r * math.cos(a), -575 - 0.0002 * r * r, r * math.sin(a)); lean = at(0.22 * math.sin(3 * q), 1, 0.22 * math.cos(2 * q)); n = 7 + q % 6
        if math.hypot(b @ X - 640, b @ Z - 330) < 130 or (b @ Z > 250 and abs(b @ X) < 300):
            continue
        V = [b + W.unit(lean) * 27 * i + at(0.7 * i * i * math.sin(q), 0, 0) for i in range(n)]; V = [v for v in V if 490 < np.linalg.norm(v) < 1105]; w.part = "grass"
        if len(V) > 3:
            w.rod(V, 15, 12, 27, lambda i, *_, n=len(V): (W.BLUE if q % 5 == 0 else SPOT) if i >= n - 2 else GRASS, taper=lambda t: 1.3 - 0.6 * t)


def build(w):
    serval(w)
    mouse(w)
    grass(w)
    B.first(w, "eye", "muzzle", "ear", "mouse", "head", "neck", "leg", "tail", "serval", "grass", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(720, 260, 1000).tolist(), "target": at(730, 460, 120).tolist(), "fov": 78},
    "mouse": {"pos": at(560, -280, 900).tolist(), "target": at(640, -470, 330).tolist(), "fov": 68},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rootvole", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Hare", "Space"))]
HIVES = []
