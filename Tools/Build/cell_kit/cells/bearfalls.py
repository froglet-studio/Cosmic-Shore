"""A brown bear standing at the top of a waterfall, over the core, with its mouth open, and salmon coming up.

It's all in where you stand.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bearfalls"
SEED = 1402
NAME = "You Just Stand There With Your Mouth Open"
DESCRIPTION = "There are twenty bears on this waterfall and one good place. It's his. He got it by being the biggest, and he's stood here every July for eleven years, with his feet in the same four holes. The fish have come from the middle of the Pacific, they've been away three years and they're going home, to the exact bit of gravel where they were an egg, and it's up there, behind him. They jump. They've got about one jump in ten. He doesn't chase them. He opens his mouth. Mostly they miss, and they hit him in the neck, or the eye. Every so often one just comes in, all by itself, like a letter. A young bear has been watching from the rocks for a week, and it still thinks that there's more to it."
SUBJECT = "A brown bear standing on a waterfall catching leaping salmon."
PARTS = {"nucleus": "Twoonasaw", "membrane": "Heisnothim", "cytoplasm": ("Cavern", "fountain"), "sky": "Halfwayisfar"}
ORIGIN = {
    "maker": "living bears, and living salmon that know the way home",
    "today": "a creature that's worked out it needn't run",
    "needs": "a river that everybody has to climb",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FISH, WATER, BEAR = W.TEAMS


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


def bear(w):
    P = curve([at(-600, 440, -60), at(-430, 640, -40), at(-60, 720, 0), at(280, 760, 30), at(540, 660, 60)], 640, 930, 28); tube_(w, P, [(0, 156), (0.25, 196), (0.55, 186), (0.8, 210), (1, 160)], "bear", 42, 9, lambda t, f, i, q: W.BLUE if i % 6 == 5 else BEAR)
    N = curve([P[-1], at(690, 530, 170), at(760, 410, 270)], 680, 1000, 26); tube_(w, N, [(0, 150), (1, 112)], "neck", 36, 15, lambda t, f, i, q: W.BLUE if i % 4 == 3 else BEAR)
    c = at(768, 370, 330); f = W.unit(at(0.30, -0.10, 0.94)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (142, 132, 128), 130, (35, 18, 35), lambda i, d: W.BLUE if i % 10 == 0 else BEAR)
    w.part = "muzzle"; w.rod([hold(c + f * (118 + 24 * i) + u * 26, 474, 1145) for i in range(5)], 96, 48, 23, lambda i, *_: WATER if i == 4 else BEAR, taper=lambda t: 1.1 - 0.35 * t); d = W.unit(f * 0.72 - u * 0.69); w.part = "jaw"; w.rod([hold(c + d * (118 + 24 * i) - u * 10, 474, 1145) for i in range(5)], 80, 24, 23, lambda i, *_: W.BLUE if i == 4 else BEAR, taper=lambda t: 1.05 - 0.3 * t)
    for m in (-1, 1):
        for g, o0, j0 in ((f, -u, 0), (d, W.unit(f * 0.7 + u * 0.7), 1)):
            w.part = "tooth"; w.rod([hold(c + g * 205 + s * m * 30 + (u * 26 if j0 == 0 else -u * 10) + o0 * (30 + 18 * i), 474, 1145) for i in range(2)], 15, 17, 18, FISH, taper=lambda t: 1.2 - 0.6 * t)
        e = c + W.unit(s * m * 0.50 + u * 0.48 + f * 0.70) * 138; w.part = "eye"; w.plate(hold(e, 474, 1145), W.unit(e - c), u, (32, 22, 32), FISH); w.plate(hold(e + W.unit(e - c) * 21, 474, 1145), W.unit(e - c), u, (16, 17, 16), W.BLUE)
        for r in (0, 28):
            for q in range(1 if r == 0 else 6):
                a = q / 6 * math.tau; w.part = "ear"; w.plate(hold(c + s * m * (112 + r * math.cos(a)) + u * (124 + r * math.sin(a)) - f * 10, 474, 1145), W.unit(f + u * 0.2), s, (27, 18, 27), W.BLUE if r == 0 else BEAR)
    for K in ([P[-3] + Z * 80, at(580, 420, 190), at(600, 130, 210), at(560, -170, 220), at(560, -400, 230)], [P[-4] - Z * 100, at(590, 400, -150), at(550, 90, -180), at(600, -200, -180), at(560, -400, -180)],
              [P[1] + Z * 100, at(-680, 270, 170), at(-600, -40, 180), at(-660, -240, 180), at(-610, -400, 190)], [P[1] - Z * 110, at(-600, 260, -190), at(-540, -30, -210), at(-600, -230, -210), at(-560, -400, -210)]):
        Q = leg_(w, K, [(0, 136), (0.35, 92), (0.8, 74), (1, 84)], "leg", BEAR, None, 32, 9)
        for j in range(-2, 3):
            w.part = "claw"; w.rod([hold(Q[-1] + at(27 * j, -6 - 5 * i * i, 84 + 20 * i), 474, 1110) for i in range(3)], 14, 16, 20, FISH)
    w.part = "tail"; w.rod([hold(P[0] + at(-150 - 20 * i, 30 - 14 * i, -10), 500, 1110) for i in range(3)], 52, 46, 22, BEAR)


def salmon(w, c, f, k, bend):
    s = W.unit(np.cross(f, Z)); s = s if s @ Y > 0 else -s; K = [c + f * (x * 26 * k) + s * bend * (1 - (x / 5) ** 2) * k for x in range(-5, 6)]; w.part = "salmon"
    for i in range(10):
        r = [16, 24, 34, 44, 52, 56, 54, 48, 38, 24][i] * k; p = (K[i] + K[i + 1]) / 2; g = W.unit(K[i + 1] - K[i]); u = np.cross(Z, g)
        for q in range(7):
            a = q / 7 * math.tau; o = u * math.cos(a) + Z * math.sin(a) * 0.7; w.plate(hold(p + o * r, 474, 1125), W.unit(o), g, (r * 0.86, 13, 24 * k), W.BLUE if i == 7 and q % 2 else WATER if math.cos(a) * (1 if u @ Y > 0 else -1) > 0.5 else FISH)
    for m in (-1, 1):
        g = W.unit(K[0] - K[1]); w.part = "fish tail"; w.rod([hold(K[0] + W.unit(g + s * m * 0.75) * (12 + 22 * i) * k, 474, 1125) for i in range(4)], 28 * k, 13, 21 * k, FISH, normal=Z); w.part = "fish eye"; w.plate(hold(K[9] + s * 10 * k + Z * m * 30 * k, 474, 1130), Z * m, f, (18, 18, 18), W.BLUE)


def run(w):
    for q, (x, y, z, dx, dy, k, b) in enumerate(((900, 60, 500, -0.12, 0.95, 1.12, 22), (420, -340, 620, 0.55, 0.80, 1.05, -26), (-60, -430, 700, 0.25, 0.92, 1.0, 24), (-460, -330, 640, -0.5, 0.82, 1.05, 26), (-820, -300, 420, 0.45, 0.85, 0.95, -22), (160, -640, 640, -0.35, 0.90, 0.9, -20), (690, -560, 480, 0.2, 0.96, 0.95, 18), (-300, -700, 560, 0.4, 0.88, 0.9, 20))):
        salmon(w, at(x, y, z), W.unit(at(dx, dy, 0.10)), k, b)


def falls(w):
    for i in range(-15, 16):                                               # over the lip, and down
        x = 70 * i; K = [at(x, -470, z) for z in range(-620, 300, 74)] + [at(x, -484 - 7.0 * j * j, 330 + 62 * j - 3 * j * j) for j in range(9)]
        for j, p in enumerate(K):
            if 540 < np.linalg.norm(p) < 1112 and (i * 5 + j * 3) % 8:
                g = W.unit(K[min(len(K) - 1, j + 1)] - K[max(0, j - 1)]); w.part = "water"; w.plate(p, W.unit(np.cross(g, X)), g, (28 if (i + j) % 2 else 50, 15, 66 if j < 12 else 58), W.BLUE if (i + 2 * j) % 7 == 0 else WATER if (i * 3 + j) % 5 else FISH)
    for q in range(64):                                                    # foam at the bottom
        a = q * W.GOLDEN; r = 60 + 420 * ((q * 0.7549) % 1); c = at(1.4 * r * math.cos(a), -930 + 60 * abs(math.sin(3 * q)), 380 + 0.45 * r * math.sin(a)); w.part = "foam"
        if np.linalg.norm(c) < 1080:
            for d in W.fibonacci(6):
                w.plate(c + d * 24, d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (26, 18, 26), W.BLUE if q % 4 == 0 else FISH)
    for q in range(9):                                                     # rocks
        a = 2.6 + 0.55 * q; c = at(800 * math.cos(a), -500 + 40 * math.sin(2 * q), -abs(700 * math.sin(a)) + 60); w.part = "rock"
        for i, d in enumerate(W.fibonacci(28)):
            w.plate(hold(c + d * (70 + 22 * math.sin(2.3 * i + q)), 520, 1112), W.unit(d + at(0, 0.2 * math.sin(i), 0)), W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (50, 20, 46), W.BLUE if i % 9 == 0 else WATER)


def build(w):
    bear(w)
    run(w)
    falls(w)
    B.first(w, "eye", "tooth", "muzzle", "jaw", "ear", "head", "claw", "neck", "leg", "bear", "tail", "fish eye", "salmon", "fish tail", "water", "rock", "foam")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 420, 1120).tolist(), "target": at(770, 340, 400).tolist(), "fov": 78},
    "fish": {"pos": at(60, -260, 1130).tolist(), "target": at(20, -480, 600).tolist(), "fov": 90},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Gull", "Time"), ("Mayfly", "Charge"), ("Crayfish", "Space"))]
HIVES = []
