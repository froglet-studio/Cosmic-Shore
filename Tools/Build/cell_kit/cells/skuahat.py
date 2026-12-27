"""A great skua coming down on you with its wings right open and its feet out, and the core is your hat.

Hold something up. It goes for the highest bit.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "skuahat"
SEED = 1537
NAME = "It Goes for the Highest Bit"
DESCRIPTION = "You're on the hill and there's a brown bird standing on a lump. That's all it's doing. You think you'll go round. It's got an egg somewhere, and it's not going to tell you where, and you're about to tread on it. So it goes up, and it goes a long way off, and you think that's that. And then there's a noise like a sheet being torn, and it's coming straight in at the height of your face with its feet down. It weighs as much as a bag of sugar and it isn't going to stop. It hits you on the hat. It goes for the highest bit. So everybody on that island walks about with a stick held up over their head, with a glove on it, and it hits the glove. The postman's got a very old broom. They're quite good friends now. It's had eleven hats."
SUBJECT = "A great skua diving at a hat to defend its egg."
PARTS = {"nucleus": "Skijumper", "membrane": "Fronds", "cytoplasm": ("Highkicks", "even"), "sky": "Notwhereitwasput"}
ORIGIN = {
    "maker": "living skuas, and a hill with one egg on it",
    "today": "somebody who isn't going to tell you where it is",
    "needs": "the top of a hill in Shetland, in June",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FLASH, MOOR, SKUA = W.TEAMS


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


def skua(w):
    P = curve([at(0, 610, -330), at(0, 650, -150), at(0, 660, 40), at(0, 640, 180)], 640, 760, 20); tube_(w, P, [(0, 70), (0.35, 150), (0.75, 150), (1, 104)], "skua", 31, 14, lambda t, f, i, q: W.BLUE if i % 6 == 5 else SKUA, Y)
    c = at(0, 650, 310); f = W.unit(at(-0.10, -0.30, 0.95)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (124, 112, 128), 220, (30, 15, 30), lambda i, d: W.BLUE if i % 13 == 0 else MOOR if d[1] > 0.5 else SKUA)
    for q in (-1, 1):                                                      # like a sheet being torn
        for i in range(6):
            w.part = "bill"; w.plate(c + f * (120 + 22 * i) + u * (q * (12 + 4 * i) - 12 - (10 * (i - 3) if q > 0 and i > 3 else 0)), u * q, f, (64 - 8 * i, 26, 20), W.BLUE if i == 5 else MOOR)
    for m in (-1, 1):
        o = W.unit(s * m * 0.66 + u * 0.34 + f * 0.68); w.part = "eye"; w.plate(c + o * 130, o, u, (42, 22, 42), FLASH); w.plate(c + o * 152, o, u, (18, 17, 20), W.BLUE); w.part = "brow"; w.rod([c + o * 134 + u * (32 + 5 * i) + s * m * 17 * (i - 1.5) for i in range(5)], 26, 24, 18, SKUA, normal=o)
        J = curve([at(90 * m, 680, 60), at(400 * m, 830, 40), at(640 * m, 780, 60), at(860 * m, 560, 90), at(1000 * m, 250, 120), at(1040 * m, -20, 140)], 640, 1070, 26); w.part = "bone"; w.rod(list(J), 74, 60, 26, lambda i, *_: W.BLUE if i % 7 == 6 else SKUA, taper=lambda t: 1.25 - 0.6 * t)
        L = len(J)
        for i in range(1, L):                                              # right open
            t = i / (L - 1); d = W.unit(J[i] - J[i - 1]); g = np.cross(Z, d) * (-m); g = g if (g @ (-J[i])) > 0 else -g; g = W.unit(g * (1 - 0.35 * t) - Y * 0.55 * t); n = 6 if t < 0.45 else 7
            for k in range(1, n + 1):
                v = J[i] + g * 42 * k - Z * 7 * k; flash = 0.52 < t < 0.88 and k in (2, 3, 4); w.part = "wing"
                if 505 < np.linalg.norm(v) < 1110:
                    w.plate(v, W.unit(Z + g * 0.15), g, (24, 13, 38), FLASH if flash else W.BLUE if k == n else MOOR if k == 1 else SKUA)
        K = curve([at(80 * m, 560, 130), at(130 * m, 500, 260), at(180 * m, 430, 400)], 520, 700, 21); w.part = "leg"; w.rod(list(K), 38, 36, 21, lambda i, *_: W.BLUE if i % 4 == 3 else MOOR)
        for j in (-1, 0, 1):                                               # with its feet down
            w.part = "foot"; e = K[-1]; w.rod([hold(e + at(36 * j * (1 + 0.35 * i) * 0.8, -8 * i, 20 * i), 480, 1000) for i in range(6)], 26, 17, 21, lambda i, *_: W.BLUE if i == 5 else MOOR, normal=Y)
    for j in range(-3, 4):
        w.part = "tail"; w.rod([at(34 * j * (1 + 0.16 * i), 600 + 10 * i, -350 - 34 * i) for i in range(8)], 40, 14, 34, lambda i, *_: W.BLUE if i == 7 else SKUA, normal=Y)


def hat(w):
    for k in range(4):                                                     # it's had eleven
        r = 500 + 58 * k; n = int(math.tau * r / 60)
        for i in range(n):
            a = i / n * math.tau; w.part = "brim"; w.plate(at(r * math.cos(a), -250 - 12 * k + 16 * math.sin(3 * a), r * math.sin(a)), W.unit(at(-0.2 * math.cos(a), 1, -0.2 * math.sin(a))), at(-math.sin(a), 0, math.cos(a)), (52, 15, math.tau * r / n * 0.9), W.BLUE if k == 3 and i % 3 == 0 else FLASH)
    for m in (-1, 1):                                                      # and this is you
        for i in range(8):
            a = math.radians(-90 + m * (14 + 15 * i)); w.part = "scarf"; w.plate(at(330 * math.cos(a), -560 - 12 * i, 360 + 40 * math.sin(a)), W.unit(at(math.cos(a), 0.3, math.sin(a) + 0.8)), Y, (74, 18, 90), W.BLUE if i % 3 == 0 else FLASH)
    for y in range(12):
        n = 17; r = 250 + 7 * y
        for i in range(n):
            a = i / n * math.tau; p = at(r * math.cos(a), -640 - 38 * y, r * math.sin(a) * 0.8); w.part = "coat"
            if np.linalg.norm(p) < 1105:
                w.plate(p, at(math.cos(a), 0, math.sin(a)), Y, (math.tau * r / n * 0.86, 14, 34), W.BLUE if i == 4 else FLASH)


def moor(w):
    for i in range(330):
        a = i * W.GOLDEN; r = 380 + 620 * math.sqrt((i + 0.5) / 330); y = -700 + 60 * math.sin(3 * a) - 0.06 * r; p = at(r * math.cos(a), y, r * math.sin(a)); w.part = "moor"; b = 2.3 * a
        if np.linalg.norm(p) < 1096:
            w.plate(p, W.unit(at(0.3 * math.cos(b), 1, 0.3 * math.sin(b))), at(math.cos(b), 0, math.sin(b)), (44, 12, 78), W.BLUE if i % 9 == 0 else MOOR)
    e = at(-640, -650, 420); w.part = "egg"; ball(w, e, (X, Y, Z), (54, 44, 44), 40, (24, 15, 24), lambda i, d: W.BLUE if i % 4 == 0 else SKUA)   # it's not going to tell you where


def build(w):
    skua(w)
    hat(w)
    moor(w)
    B.first(w, "eye", "bill", "brow", "head", "foot", "leg", "bone", "skua", "tail", "wing", "brim", "scarf", "coat", "egg", "moor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, 640, 1040).tolist(), "target": at(0, 620, 200).tolist(), "fov": 80},
    "under": {"pos": at(420, -420, 1010).tolist(), "target": at(0, 300, 100).tolist(), "fov": 104},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Thistle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Mass"), ("Minnow", "Time"), ("Gull", "Charge"), ("Rootvole", "Space"))]
HIVES = []
