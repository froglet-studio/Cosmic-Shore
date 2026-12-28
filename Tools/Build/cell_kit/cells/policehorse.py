"""A police horse standing over the core in the rain with a policewoman on it, and a very small child holding up a carrot.

He's on duty. He's looking at the carrot.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "policehorse"
SEED = 1576
NAME = "He Is Not Allowed, He Is at Work"
DESCRIPTION = "He's called Gerald and he's a constable. He's got a number. He went to school for it, they rode him past a brass band, they shook a bin bag at him, they threw tennis balls, and he had to stand there. He's very good at that. He's stood outside the football since one o'clock and it's come on to rain, it's going down his neck, and there's four thousand people going home cross, and they come round the corner and there's Gerald. They go round him. They can't help it, they get to about there and they stop shouting and somebody says, hello, mate. He's seventeen hands. And there's one who's only up to his knee, she's got a carrot. She's had it in her pocket all day. He's not allowed, he's at work. He's looking straight ahead, like it says in the book. And his bottom lip's gone. It's going out by itself."
SUBJECT = "Police horse on duty in the rain outside a football ground with a mounted policewoman, a child offering a carrot."
PARTS = {"nucleus": "Halfhorse", "membrane": "Courthouse", "cytoplasm": ("Onceuponatime", "even"), "sky": "Listening"}
ORIGIN = {
    "maker": "a living horse, and somebody with a carrot",
    "today": "somebody who's got a number",
    "needs": "outside the ground in Leeds, at ten to five",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STREET, PERSON, HORSE = W.TEAMS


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


def horse(w):
    P = curve([at(-560, 460, 0), at(-370, 560, 0), at(-40, 560, 0), at(270, 570, 0), at(430, 560, 20)], 555, 740, 20); tube_(w, P, [(0, 110), (0.2, 146), (0.55, 136), (0.85, 146), (1, 118)], "horse", 34, 8, lambda t, f, i, q: W.BLUE if i % 7 == 6 else HORSE, Y)
    N = curve([at(420, 560, 40), at(560, 660, 100), at(620, 740, 170), at(650, 750, 230)], 690, 1060, 20); tube_(w, N, [(0, 138), (0.5, 104), (1, 84)], "neck", 30, 9, lambda t, f, i, q: W.BLUE if i % 7 == 6 else HORSE, Z)
    c = at(660, 700, 320); f = W.unit(at(0.24, -0.72, 0.64)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; L = 14
    for i in range(L):
        t = i / (L - 1); rr = 118 - 46 * min(1, t * 1.4) + 14 * max(0, t - 0.75) * 4; p0 = c + f * (25 * i - 80)
        for j in range(12):
            b = j / 12 * math.tau; o = u * math.cos(b) * 0.95 + s * math.sin(b) * 0.82; p = p0 + o * rr
            if 480 < np.linalg.norm(p) < 1140:
                w.plate(p, o, f, (math.tau * rr / 12 * 0.84, 14, 20), W.BLUE if (j == 0 or i in (4, 9)) else HORSE)
    w.part = "lip"; rd(w, [c + f * (258 + 17 * i) - u * (44 + 9 * i) for i in range(4)], 62, 24, 17, lambda i, *_: W.BLUE if i == 3 else HORSE, normal=u)   # going out by itself
    for m in (-1, 1):
        o = W.unit(s * m * 0.90 + u * 0.42); w.part = "eye"; w.plate(c + f * 18 + o * 118, o, f, (36, 22, 42), PERSON); w.plate(c + f * 18 + o * 140, o, f, (18, 17, 22), W.BLUE); w.part = "ear"; rd(w, [c - f * (66 + 20 * i) + s * m * (52 + 4 * i) + u * (68 + 10 * i) for i in range(5)], 46, 18, 22, lambda i, *_: W.BLUE if i == 4 else HORSE, normal=u, taper=lambda t: 0.8 + 0.6 * math.sin(math.pi * t))
        for x0, x1 in ((360, 540), (-450, -600)):
            A = curve([at(x0, 480, 90 * m), at(x1, 230, 140 * m), at(x1 + 20, -110, 150 * m), at(x1 + 10, -430, 155 * m), at(x1 + 10, -650, 160 * m)], 510, 900, 21); tube_(w, A, [(0, 112), (0.28, 74), (0.5, 50), (0.55, 56), (0.88, 40), (1, 66)], "leg", 27, 8, lambda t, f1, i, q: STREET if t > 0.95 else W.BLUE if 0.72 < t < 0.94 and m > 0 or i % 8 == 7 else HORSE, X)
    for i in range(4, len(N) - 1):
        w.part = "mane"; d = W.unit(N[i + 1] - N[i - 1]); o = W.unit(np.cross(Z, d)); o = o if o @ Y > 0 else -o; rd(w, [N[i] + o * (106 - 1.2 * i + 18 * j) for j in range(3)], 18, 40, 18, W.BLUE if i % 2 else HORSE)
    w.part = "tail"; rd(w, [at(-610 - 11 * i + 1.1 * i * i, 480 - 36 * i, 0) for i in range(13)], 62, 48, 36, lambda i, *_: W.BLUE if i % 4 == 3 else HORSE, taper=lambda t: 0.8 + 0.6 * math.sin(math.pi * t))


def rider(w):
    b = at(-40, 700, 0)
    for j in range(8):                                                     # a big coat for the rain
        r = 138 - 9.5 * j
        for i in range(16):
            a = i / 16 * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = b + Y * 32 * j + o * r; w.part = "coat"
            if np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(o + Y * 0.15), Y, (math.tau * r / 16 * 0.86, 22, 28), W.BLUE if j in (2, 6) else PERSON)
    h = b + Y * 292; w.part = "face"; ball(w, h, (X, Y, Z), (56, 54, 56), 62, (24, 18, 24), lambda i, d: HORSE if d[1] < 0.1 else PERSON)
    for i in range(14):
        a = i / 14 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "helmet"; w.plate(h + Y * 10 + o * 76, W.unit(o + Y * 0.6), Y, (31, 16, 22), W.BLUE)
    for m in (-1, 1):
        w.part = "arm"; rd(w, [b + Y * (190 - 17 * i) + X * (26 + 30 * i) + Z * m * (70 - 4 * i) for i in range(6)], 40, 36, 30, lambda i, *_: W.BLUE if i == 5 else PERSON); w.part = "boot"; rd(w, [at(10 + 9 * i, 640 - 34 * i, m * 168) for i in range(8)], 58, 46, 34, lambda i, *_: W.BLUE if i > 5 else PERSON)


def child(w):
    b = at(620, -640, 560)                                                 # only up to his knee
    for j in range(6):
        r = 78 - 8 * j
        for i in range(12):
            a = i / 12 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "child"; w.plate(b + Y * 30 * j + o * r, o, Y, (math.tau * r / 12 * 0.86, 24, 27), W.BLUE if j == 3 else PERSON)
    h = b + Y * 224; w.part = "childface"; ball(w, h, (X, Y, Z), (42, 44, 42), 46, (22, 17, 22), lambda i, d: PERSON if d[1] > 0.2 else HORSE); w.part = "childarm"; rd(w, [b + Y * (150 + 34 * i) + X * (34 + 5 * i) - Z * 8 * i for i in range(6)], 28, 26, 32, PERSON)
    for i in range(7):
        w.part = "carrot"; w.plate(b + Y * (340 + 21 * i) + X * 66 - Z * 48, Z, Y, (34 - 3.2 * (6 - i), 26, 20), W.BLUE if i == 6 else HORSE)


def street(w):
    for i in range(-11, 12):
        for j in range(-11, 12):
            p = at(88 * i + 44 * (j % 2), -745, 88 * j); w.part = "street"
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y, X, (80, 12, 80), W.BLUE if (5 * i + 3 * j) % 11 == 0 else STREET)


def build(w):
    horse(w)
    rider(w)
    child(w)
    street(w)
    B.first(w, "eye", "ear", "lip", "head", "mane", "neck", "helmet", "face", "arm", "boot", "coat", "leg", "horse", "tail", "carrot", "childface", "childarm", "child", "street")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(760, 300, 1100).tolist(), "target": at(660, 560, 360).tolist(), "fov": 84},
    "child": {"pos": at(300, -360, 1080).tolist(), "target": at(620, -480, 520).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Gull", "Charge"), ("Flittermouse", "Space"))]
HIVES = []
