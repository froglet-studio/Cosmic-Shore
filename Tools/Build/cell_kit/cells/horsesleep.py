"""A horse asleep on its feet over the core, with one hoof tipped up and its lip hanging down.

Its knees lock. It can go on like that till Tuesday.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "horsesleep"
SEED = 1518
NAME = "You Go and Tell It"
DESCRIPTION = "It's a carthorse and it's asleep in the gateway. It hasn't lain down, it's just stopped. Its head's gone down and down, and its bottom lip's hanging, it wobbles when it breathes out, and it's got one back foot on tiptoe like somebody waiting for a bus. It weighs a ton. And they want to get through. There's the farmer, and there's a man with a trailer, and there's a girl with a bucket, and they're all standing there, talking in whispers. It isn't fierce. It's only that nobody wants to be the one. It's got a robin on its back, and that's asleep. Somebody coughs. An ear goes round, and it points at them, only the ear, and it stays there for a bit and goes back. So they've all sat down on the bank and had their sandwiches. They could've gone round by the road."
SUBJECT = "A carthorse asleep standing up."
PARTS = {"nucleus": "Straightdownhesaid", "membrane": "Barn", "cytoplasm": ("Bedtime", "even"), "sky": "Errantry"}
ORIGIN = {
    "maker": "living horses, and a gate for one to be in",
    "today": "somebody who was only shutting his eyes",
    "needs": "a gateway on a warm afternoon",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MANE, FIELD, HORSE = W.TEAMS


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


def horse(w):
    P = curve([at(520, 520, 0), at(330, 650, 0), at(0, 640, 0), at(-330, 680, 0), at(-560, 500, 0)], 610, 850, 21); tube_(w, P, [(0, 158), (0.2, 190), (0.5, 176), (0.8, 204), (1, 120)], "horse", 36, 13, lambda t, f, i, q: W.BLUE if i % 7 == 6 else HORSE, Y)
    N = curve([at(540, 600, 30), at(700, 640, 130), at(800, 470, 250)], 700, 1060, 21); tube_(w, N, [(0, 168), (0.5, 118), (1, 104)], "neck", 34, 15, lambda t, f, i, q: W.BLUE if i % 6 == 5 else HORSE, Z)
    H = [at(800, 440, 300), at(790, 330, 390), at(750, 170, 450), at(700, 20, 480)]; Q = curve(H, 700, 1080, 21); tube_(w, Q, [(0, 122), (0.35, 118), (0.7, 78), (1, 88)], "head", 31, 15, lambda t, f, i, q: W.BLUE if t > 0.96 else MANE if abs(math.atan2(math.sin(f), math.cos(f))) < 0.45 else HORSE, Z)   # down and down
    e = Q[-1]; w.part = "lip"; w.rod([hold(e + at(-14 * i, -44 - 15 * i, -26 + 9 * i), 484, 1140) for i in range(6)], 92, 30, 21, lambda i, *_: W.BLUE if i == 5 else MANE, normal=Z)
    for m in (-1, 1):
        w.part = "nostril"; w.plate(hold(e + at(46 * m, 24, 92), 484, 1150), Z, Y, (30, 20, 38), W.BLUE); v = Q[int(len(Q) * 0.3)] + at(96 * m, 0, 84); w.part = "eye"; w.rod([hold(v + at(-34 * m + 17 * i * m, -9 * math.sin(math.pi * i / 4), 14), 484, 1150) for i in range(5)], 22, 24, 18, W.BLUE, normal=Z)   # shut
        d = W.unit(at(0.5 * m, 0.85, 0.15 if m > 0 else -0.5)); w.part = "ear"; w.rod([hold(Q[0] + at(62 * m, 70, 0) + d * (20 + 21 * i), 484, 1140) for i in range(6)], 48, 24, 21, lambda i, *_: W.BLUE if i == 5 else HORSE, normal=Z, taper=lambda t: 1.25 - 0.8 * t)
    for i in range(3, len(N) - 1):                                         # mane
        for j in range(4):
            v = N[i] + at(-0.35, 0.3, 0.9) * 0 + at(-18 - 6 * j, 118 - 46 * j, 118 + 6 * j); w.part = "mane"; w.plate(hold(v, 484, 1140), W.unit(at(-0.2, 0.35, 1)), Y, (19, 17, 43), W.BLUE if i % 4 == 0 else MANE)
    for K, tip in (([at(530, 460, 110), at(550, 120, 130), at(540, -240, 130), at(550, -590, 130)], 0), ([at(500, 460, -120), at(560, 120, -140), at(550, -240, -140), at(570, -590, -140)], 0), ([at(-540, 460, -120), at(-650, 160, -140), at(-590, -200, -140), at(-600, -590, -140)], 0), ([at(-500, 460, 130), at(-540, 150, 170), at(-690, -150, 170), at(-600, -400, 170), at(-560, -540, 190)], 1)):
        L = curve(K, 500, 1060, 24); tube_(w, L, [(0, 142), (0.35, 92), (0.8, 68), (1, 104)], "leg", 31, 14, lambda t, f, i, q: W.BLUE if i % 7 == 6 else MANE if t > 0.80 else HORSE, Z); e = L[-1]; w.part = "hoof"
        for i in range(12):
            a = i / 12 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.plate(hold(e + o * 90 - Y * (52 if not tip else 40 - 30 * math.cos(a)), 484, 1100), o, Y, (42, 20, 50), W.BLUE)
    for i in range(17):
        for j in range(-2, 3):
            v = at(-650 - 40 * math.sin(0.12 * i), 520 - 34 * i, 30 * j + 10 * math.sin(0.3 * i)); w.part = "tail"
            if np.linalg.norm(v) < 1100:
                w.plate(v, W.unit(at(-1, 0.1, 0.15 * j)), Y, (27, 19, 32), W.BLUE if i % 5 == 4 else MANE)
    c = at(-120, 890, 40); w.part = "robin"; ball(w, c, (X, Y, Z), (54, 48, 42), 50, (24, 15, 24), lambda i, d: MANE if d[0] > 0.3 else W.BLUE if i % 8 == 0 else FIELD); w.rod([c + at(-60 - 17 * i, 8 + 4 * i, 0) for i in range(4)], 26, 14, 17, FIELD)


def field(w):
    for i in range(-13, 14):
        for j in range(-11, 12):
            x, z = 78 * i + 39 * (j % 2), 78 * j; r = math.hypot(x, z); p = at(x, -690 - 0.00014 * r * r, z); w.part = "field"
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y, X, (71, 9, 72), W.BLUE if (2 * i + j) % 9 == 0 else FIELD)
    for x in (-880, 880):
        w.part = "post"; w.rod([v for v in [at(x, -700 + 40 * i, -330) for i in range(17)] if np.linalg.norm(v) < 1100], 70, 66, 40, lambda i, *_: W.BLUE if i == 15 else FIELD)
    for q, (x, z, h) in enumerate(((-420, 640, 1.0), (-250, 720, 1.15), (-590, 540, 0.8), (260, 760, 1.0))):   # nobody wants to be the one
        c = at(x, -600, z); w.part = "man"; k = 62 * h
        if np.linalg.norm(c) < 1040:
            ball(w, c, (X, Y, Z), (k * 0.62, k * 1.1, k * 0.52), 50, (25, 15, 27), lambda i, d: W.BLUE if i % 9 == 0 else MANE); ball(w, c + Y * k * 1.62, (X, Y, Z), (k * 0.4, k * 0.42, k * 0.4), 22, (21, 14, 21), lambda i, d: HORSE)


def build(w):
    horse(w)
    field(w)
    B.first(w, "nostril", "eye", "lip", "ear", "hoof", "mane", "robin", "head", "neck", "leg", "horse", "tail", "man", "post", "field")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(520, 120, 1130).tolist(), "target": at(760, 260, 360).tolist(), "fov": 82},
    "people": {"pos": at(-120, -280, 1150).tolist(), "target": at(-360, -560, 640).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Equus", "Mass"), ("Swallow", "Time"), ("Bee", "Charge"), ("Mouse", "Space"))]
HIVES = []
