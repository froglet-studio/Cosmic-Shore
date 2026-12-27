"""A langur sitting behind the core with both arms round it and a very long tail, on duty.

It's true. They had him on the books.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "langurjob"
SEED = 1524
NAME = "He Is With the Council"
DESCRIPTION = "There were monkeys in the ministry. They were the small red ones, they'd been in the files, they'd had the wires down, and one of them had taken somebody's lunch out of a drawer with a lock on it. So the city of Delhi took on some staff. He came to work on the back of a bicycle. He's grey, with a black face and a tail as long as a bus queue, and he didn't do anything. He sat on the wall. And every small red monkey in the street stopped what it was doing and remembered it had to be somewhere. That was the job. He got it done by nine, and then he had bananas. It was a proper post, he was paid by the month. And then there was a rule brought in that you couldn't employ a langur. So now there's forty men who do the noise. They're very good. One or two of the monkeys have been to listen."
SUBJECT = "A langur monkey employed to frighten macaques away from government offices in Delhi."
PARTS = {"nucleus": "Mountaintop", "membrane": "Geese", "cytoplasm": ("Firstline", "even"), "sky": "Lunchbreak"}
ORIGIN = {
    "maker": "living langurs and macaques, and a ministry",
    "today": "somebody with a regular job",
    "needs": "the wall outside a government office in Delhi",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FACE, STONE, LANGUR = W.TEAMS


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


def langur(w):
    P = curve([at(0, -560, -330), at(0, -200, -560), at(0, 200, -560), at(0, 540, -330), at(0, 640, -200)], 570, 760, 21); tube_(w, P, [(0, 250), (0.35, 262), (0.75, 214), (1, 130)], "langur", 40, 5, lambda t, f, i, q: W.BLUE if i % 6 == 5 else LANGUR, X)
    c = at(0, 700, 40); f = W.unit(at(-0.12, -0.24, 0.96)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (176, 166, 150), 280, (33, 15, 33), lambda i, d: W.BLUE if i % 14 == 0 else FACE if d[2] > 0.5 and d[1] < 0.6 else LANGUR)
    w.part = "muzzle"; ball(w, c + f * 134 - u * 46, (s, u, f), (76, 56, 58), 70, (26, 15, 26), lambda i, d: FACE); w.part = "mouth"; w.rod([c + f * 198 + s * 21 * i - u * (66 - 1.5 * i * i) for i in range(-2, 3)], 16, 22, 21, W.BLUE, normal=f)
    for q in range(34):                                                    # a ruff of it, all round
        a = math.radians(-60 + 300 * q / 33); d = s * math.cos(a) + u * math.sin(a); V = [c + d * (172 + 26 * i) + f * (44 - 10 * i) for i in range(5)]; w.part = "ruff"
        if all(500 < np.linalg.norm(v) < 1130 for v in V):
            w.rod(V, 34, 8, 26, lambda i, *_: W.BLUE if i == 4 and q % 2 else LANGUR, normal=f, taper=lambda t: 1.2 - 0.6 * t)
    for m in (-1, 1):
        o = W.unit(s * m * 0.42 + u * 0.12 + f * 0.9); w.part = "eye"; w.plate(c + o * 160, o, u, (50, 24, 40), LANGUR); w.plate(c + o * 182, o, u, (22, 18, 24), W.BLUE); w.part = "brow"; w.rod([c + o * 168 + u * (44 + 5 * (i % 2)) + s * m * 21 * (i - 1.5) for i in range(5)], 24, 30, 21, LANGUR, normal=o)
        A = curve([at(210 * m, 440, -300), at(520 * m, 330, -150), at(640 * m, 60, 80), at(500 * m, -160, 330), at(170 * m, -230, 500)], 530, 760, 21); tube_(w, A, [(0, 116), (0.4, 82), (0.85, 62), (1, 54)], "arm", 28, 6, lambda t, f1, i, q: FACE if t > 0.86 else W.BLUE if i % 6 == 5 else LANGUR, X)
        for j in range(4):
            w.part = "finger"; w.rod([hold(A[-1] + at(-m * (18 + 19 * i), 42 - 26 * j, 34 - 4 * i), 500, 1100) for i in range(5)], 20, 26, 19, lambda i, *_: W.BLUE if i == 4 else FACE, normal=Z)
        L = curve([at(230 * m, -560, -240), at(600 * m, -420, -60), at(700 * m, -330, 240), at(520 * m, -640, 380), at(480 * m, -780, 470)], 580, 1010, 21); tube_(w, L, [(0, 138), (0.4, 100), (0.8, 66), (1, 60)], "leg", 30, 6, lambda t, f1, i, q: FACE if t > 0.86 else W.BLUE if i % 6 == 5 else LANGUR, X)
        w.part = "foot"; w.rod([hold(L[-1] + at(0, -30, 26 * i), 500, 1100) for i in range(6)], 90, 34, 26, lambda i, *_: W.BLUE if i == 5 else FACE)
    T = curve([at(120, -560, -470), at(520, -520, -520), at(880, -200, -330), at(930, 220, -120), at(800, 560, 60), at(620, 520, 200), at(660, 330, 230)], 620, 1050, 22); w.part = "tail"; w.rod(list(T), 36, 28, 22, lambda i, *_: FACE if i > len(T) - 7 else W.BLUE if i % 6 == 5 else LANGUR)   # as long as a bus queue
    for i in range(4):                                                     # a proper post
        for j in range(5):
            w.part = "badge"; w.plate(at(-46 + 31 * i, 500 - 30 * j, 200 + 26 * j * 0) + Z * 60, W.unit(at(0, 0.2, 1)), Y, (28, 18, 27), W.BLUE if (j in (1, 3)) else FACE)


def wall(w):
    for i in range(-14, 15):                                               # he sat on the wall
        for j in range(-6, 7):
            p = at(72 * i + 36 * (j % 2), -860, 84 * j); w.part = "wall"
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y, X, (77, 18, 66), W.BLUE if (i * 2 + j) % 9 == 0 else STONE)
    for x, y, z, k, t in ((-860, -300, 330, 70, 0.4), (-930, 60, 200, 60, 0.7), (-800, 420, 260, 56, 0.9), (780, -480, 520, 66, -0.4), (900, -180, 420, 56, -0.7)):   # they'd remembered they had to be somewhere
        c = at(x, y, z); f = W.unit(at(-math.cos(t) if x < 0 else math.cos(t), abs(math.sin(t)), -0.2)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f)
        if np.linalg.norm(c) < 1040:
            w.part = "red"; ball(w, c, (s, u, f), (k * 0.6, k * 0.6, k), 56, (k * 0.36, 16, k * 0.36), lambda i, d: W.BLUE if i % 9 == 0 else FACE); h = c + f * k * 1.2 + u * k * 0.3; ball(w, h, (s, u, f), (k * 0.42, k * 0.42, k * 0.42), 26, (k * 0.28, 14, k * 0.28), lambda i, d: FACE)
            for m in (-1, 1):
                for r in (1, -1):
                    V = [c + f * r * k * (0.7 + 0.2 * i) + s * m * k * 0.4 - u * k * (0.5 + 0.18 * i) for i in range(5)]; w.part = "redleg"; w.rod([v for v in V if np.linalg.norm(v) < 1110] or [V[0], V[0]], 18, 18, k * 0.27, FACE)
            V = [c - f * k * (1.0 + 0.2 * i) + u * k * 0.14 * i for i in range(5)]; w.rod([v for v in V if np.linalg.norm(v) < 1110] or [V[0], V[0]], 16, 16, k * 0.24, W.BLUE)


def build(w):
    langur(w)
    wall(w)
    B.first(w, "eye", "mouth", "muzzle", "brow", "head", "ruff", "badge", "finger", "foot", "arm", "leg", "tail", "langur", "red", "redleg", "wall")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-120, 760, 1140).tolist(), "target": at(0, 680, 100).tolist(), "fov": 66},
    "red": {"pos": at(-460, 240, 1120).tolist(), "target": at(-820, 80, 260).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kestrel", "Mass"), ("Gecko", "Time"), ("Butterfly", "Charge"), ("Beetle", "Space"))]
HIVES = []
