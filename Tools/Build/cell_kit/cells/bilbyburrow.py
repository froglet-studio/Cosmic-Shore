"""A bilby standing over the core with its nose on the ground, listening, and its front door going round and round underneath.

It's nearly all ears.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bilbyburrow"
SEED = 1454
NAME = "All Ears and No Eyes to Speak Of"
DESCRIPTION = "It's got a rabbit's ears and a mouse's nose and somebody else's tail. It's the size of a cat. It can't see you, it isn't bothered, it can hear a grub thinking. It stops, and puts one ear down flat to the sand, and then it digs, with its feet going like a dog on a beach, and it's got it. The house goes down in a corkscrew, so that when a snake looks in it only sees a wall, and there are a dozen of them, and it can't always remember which one it's living in, and people move into the others. There are mice in one and a lizard. It never drinks. It holds its tail straight up when it runs, black and then white at the end, like somebody leading a tour. At Easter they make them in chocolate."
SUBJECT = "A bilby over its spiral burrow."
PARTS = {"nucleus": "Thisisnottheallotment", "membrane": "Upperiscope", "cytoplasm": ("Tracks", "even"), "sky": "Burrow"}
ORIGIN = {
    "maker": "living bilbies, and a desert with grubs in it",
    "today": "a small thing that's borrowed everybody's best bits",
    "needs": "a spiral burrow under a night desert",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
EAR, SAND, BILBY = W.TEAMS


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


def bilby(w):
    P = curve([at(-660, 150, 0), at(-560, 480, 0), at(-260, 700, 10), at(100, 700, 20), at(400, 540, 40), at(570, 340, 70)], 650, 860, 21); tube_(w, P, [(0, 118), (0.25, 178), (0.6, 158), (1, 112)], "bilby", 30, 12, lambda t, f, i, q: W.BLUE if i % 6 == 5 else BILBY, Z)
    c = at(650, 210, 110); f = W.unit(at(0.10, -0.98, 0.16)); s = W.unit(np.cross(at(1, 0.1, 0), f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (116, 112, 146), 190, (29, 15, 29), lambda i, d: W.BLUE if i % 13 == 0 else BILBY)
    N = curve([c + f * 130, at(660, -90, 130), at(630, -260, 140), at(560, -390, 140)], 560, 960, 20); w.part = "nose"; w.rod(list(N), 92, 92, 20, lambda i, *_: W.BLUE if i % 5 == 4 else EAR if i > len(N) - 4 else BILBY, taper=lambda t: 1.15 - 0.80 * t)
    for m in (-1, 1):                                                      # flat to you, so you can see how much ear
        base = c + at(-10 + 60 * (m > 0), 90, 60 * m); d = W.unit(at(0.10 + 0.42 * (m > 0), 1, 0.12 * m)); sd = W.unit(np.cross(d, Z)); w.part = "ear"
        for i in range(21):
            t = i / 20; wd = 178 * math.sin(math.pi * min(1, 0.16 + 0.80 * t)) ** 0.75
            for j in range(5):
                p = base + d * 27 * i + sd * wd * (j - 2) / 5 + Z * (60 * m + 8 * (j - 2) ** 2)
                if np.linalg.norm(p) < 1120:
                    w.plate(p, Z, d, (wd / 5 * 0.88, 26, 24), W.BLUE if j == 2 and i % 3 else EAR)
        e = c + W.unit(s * m * 0.75 + f * 0.45 + u * 0.35) * 128; w.part = "eye"; w.plate(hold(e, 474, 1140), W.unit(e - c), f, (26, 22, 26), EAR)
        for q in range(4):
            w.part = "whisker"; w.rod([hold(N[-6] + Z * m * (46 + 20 * i) + at(0.1 * i, (q - 1.5) * 9 * i * 0.4 + 0.4 * i * i, 0), 474, 1130) for i in range(6)], 9, 9, 20, EAR)
        leg_(w, [at(500, 400, 90 * m), at(500, 190, 120 * m), at(480, -40, 130 * m), at(500, -270, 130 * m)], [(0, 74), (0.5, 46), (1, 40)], "leg", BILBY, EAR, 26, 13)
        leg_(w, [at(-590, 260, 120 * m), at(-520, 20, 150 * m), at(-690, -150, 150 * m), at(-540, -320, 150 * m)], [(0, 116), (0.4, 74), (0.8, 42), (1, 50)], "leg", BILBY, EAR, 27, 13)
    T = curve([P[0] + at(-40, 40, 0), at(-840, 330, 0), at(-850, 560, 0), at(-760, 780, 0)], 760, 1110, 21); w.part = "tail"
    for i, p in enumerate(T):
        g = W.unit(T[min(i + 1, len(T) - 1)] - T[max(i - 1, 0)]); sd = W.unit(np.cross(g, Z)); t = i / len(T)
        for j in range(3):
            w.plate(hold(p + sd * (j - 1) * 34 * (1 if t > 0.35 else 0.55), 474, 1125), Z, g, (30 if t > 0.35 else 17, 30, 19), W.BLUE if t > 0.72 else EAR if t > 0.35 else BILBY)


def burrow(w):
    for i in range(620):                                                   # down, and round, and round again
        t = i / 619; a = -0.6 + 4.6 * math.pi * t; r = 640 - 210 * t; y = -430 - 560 * t; c = at(r * math.cos(a), y, r * math.sin(a)); q = (i * 5) % 9; b = q / 9 * math.tau; o = at(math.cos(a), 0, math.sin(a)); d = o * math.cos(b) + Y * math.sin(b); p = c + d * 92; w.part = "burrow"
        if q in (1, 2) or np.linalg.norm(p) > 1112 or np.linalg.norm(p) < 490:                                               # no roof, so you can see in
            continue
        w.plate(p, d, at(-math.sin(a), 0, math.cos(a)), (56, 9, 64), W.BLUE if i % 14 == 0 else SAND)
    for i in range(-13, 14):
        for j in range(-12, 13):
            x, z = 78 * i + 39 * (j % 2), 78 * j; p = at(x, -400 + 34 * math.sin(0.011 * x + 0.017 * z) - 0.00022 * (x * x + z * z), z); w.part = "sand"; r = math.hypot(x, z)
            if 660 < r and np.linalg.norm(p) < 1105:
                w.plate(p, W.unit(Y + at(x, 0, z) * 0.0004), X, (70, 7, 70), W.BLUE if (i + 2 * j) % 9 == 0 else SAND)


def build(w):
    bilby(w)
    burrow(w)
    B.first(w, "eye", "whisker", "nose", "ear", "head", "leg", "tail", "bilby", "burrow", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(860, 240, 980).tolist(), "target": at(660, 300, 110).tolist(), "fov": 84},
    "burrow": {"pos": at(60, -260, 1130).tolist(), "target": at(0, -640, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BarrelCactus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Jerboa", "Mass"), ("Beetle", "Time"), ("Gecko", "Charge"), ("Moth", "Space"))]
HIVES = []
