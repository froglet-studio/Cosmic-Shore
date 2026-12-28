"""A macaque sitting in the sea with both arms round the core, which is a sweet potato, giving it a good wash.

Her mother does it now as well. She showed her.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "potatowash"
SEED = 1555
NAME = "It Was Her Idea"
DESCRIPTION = "There's an island, and somebody'd put some sweet potatoes out on the beach so they could count the monkeys. And they're nice, but they've got sand on. You sit there and you crunch. Everybody crunched. And there was one who was a year and a half old, they called her Imo, and she picked hers up and went down to the stream and put it in. And she had it, and it was just the potato. So she did the next one. Her friend did it. Her mother did it. It went round the children first, and then it was their mums, and the big old ones sat at the back and went on crunching, they weren't going to be told. And then she found out about the sea. It's got salt in it. That was in 1953. They all do it now. They've no idea who started it, it's just how you have a potato."
SUBJECT = "Japanese macaque Imo washing sweet potatoes in the sea, Koshima island 1953, cultural transmission in monkeys"
PARTS = {"nucleus": "Gorillatower", "membrane": "Bigtank", "cytoplasm": ("Drop", "even"), "sky": "Lookouts"}
ORIGIN = {
    "maker": "living macaques, and sweet potatoes",
    "today": "somebody a year and a half old",
    "needs": "the shallow water off Koshima, in 1953",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, SKIN, MONKEY = W.TEAMS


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


def monkey(w):
    P = curve([at(0, -520, -400), at(0, -160, -590), at(0, 220, -580), at(0, 540, -340), at(0, 660, -140)], 580, 780, 21); tube_(w, P, [(0, 270), (0.35, 290), (0.75, 236), (1, 150)], "monkey", 42, 3, lambda t, f, i, q: W.BLUE if i % 7 == 6 else MONKEY, X)
    c = at(20, 680, 200); f = W.unit(at(0.10, -0.36, 0.93)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (190, 178, 164), 320, (34, 15, 34), lambda i, d: W.BLUE if i % 15 == 0 else SKIN if d[2] > 0.56 and abs(d[0]) < 0.62 and d[1] < 0.55 else MONKEY)
    w.part = "muzzle"; ball(w, c + f * 146 - u * 56, (s, u, f), (82, 60, 58), 76, (27, 15, 27), lambda i, d: SKIN); w.part = "mouth"; w.rod([c + f * 210 + s * 21 * i - u * (74 - 3 * i * i) for i in range(-2, 3)], 16, 22, 21, W.BLUE, normal=f)
    for m in (-1, 1):
        o = W.unit(s * m * 0.36 + u * 0.14 + f * 0.92); w.part = "eye"; w.plate(c + o * 172, o, u, (48, 22, 40), MONKEY); w.plate(c + o * 194, o, u, (20, 18, 22), W.BLUE); w.part = "nostril"; w.plate(c + f * 214 + s * m * 16 - u * 36, f, u, (13, 18, 18), W.BLUE)
        for k in range(8):
            a = math.pi * (-0.4 + 1.5 * k / 7); w.part = "ear"; w.plate(c + s * m * 196 + u * 20 + (s * m * math.cos(a) + u * math.sin(a)) * 36, f, s * m * -math.sin(a) + u * math.cos(a), (28, 20, 26), W.BLUE if k == 3 else SKIN)
        for q in range(9):                                                 # whiskers all round
            a = math.radians(-70 + 17 * q); d = s * m * math.cos(a) + u * math.sin(a); w.part = "ruff"; w.rod([c + d * (182 + 20 * i) + f * (56 - 12 * i) for i in range(4)], 34, 14, 21, lambda i, *_: W.BLUE if i == 3 and q % 2 else MONKEY, normal=f, taper=lambda t: 1.2 - 0.6 * t)
        A = curve([at(230 * m, 460, -290), at(560 * m, 330, -120), at(640 * m, 30, 120), at(480 * m, -180, 370), at(220 * m, -210, 500)], 540, 780, 21); tube_(w, A, [(0, 126), (0.4, 94), (0.85, 70), (1, 58)], "arm", 30, 7, lambda t, f1, i, q: SKIN if t > 0.86 else W.BLUE if i % 7 == 6 else MONKEY, X)
        for j in range(5):
            w.part = "finger"; w.rod([hold(A[-1] + at(-m * (16 + 19 * i), 56 - 27 * j, 34 - 4 * i), 500, 1100) for i in range(5)], 20, 26, 19, lambda i, *_: W.BLUE if i == 4 else SKIN, normal=Z)
        L = curve([at(240 * m, -520, -300), at(620 * m, -440, -60), at(680 * m, -470, 240), at(480 * m, -680, 420)], 580, 1000, 21); tube_(w, L, [(0, 146), (0.5, 108), (1, 74)], "leg", 32, 9, lambda t, f1, i, q: SKIN if t > 0.88 else W.BLUE if i % 7 == 6 else MONKEY, X)


def sea(w):
    for k in range(12):                                                    # it's got salt in it
        z = -560 + 118 * k; n = 26
        for i in range(n):
            x = -1010 + 78 * i; h = 46 * math.sin(0.0085 * x + 0.9 * k) + 34 * math.sin(1.3 * k); y = -600 - 0.10 * max(0, z) + h; p = at(x, y, z); w.part = "sea"
            if 520 < np.linalg.norm(p) < 1098:
                w.plate(p, W.unit(at(-0.39 * math.cos(0.0085 * x + 0.9 * k), 1, 0.25)), X, (92, 17, 68), W.BLUE if h > 48 else SEA)
    for q in range(5):                                                     # everybody crunched
        a = math.radians(205 + 32 * q); c = at(900 * math.cos(a) * 1.0, -330, 640 * math.sin(a) - 80) if False else at(940 * math.cos(a), -260, 700 * math.sin(a)); w.part = "friend"
        if 700 < np.linalg.norm(c) < 1040:
            f = W.unit(-c + Y * 0.0); f = W.unit(at(-math.cos(a), 0, -math.sin(a))); s = np.cross(Y, f); ball(w, c, (s, Y, f), (70, 92, 64), 74, (28, 20, 28), lambda i, d: W.BLUE if i % 9 == 0 else SKIN); ball(w, c + Y * 122 + f * 14, (s, Y, f), (50, 48, 48), 50, (22, 13, 22), lambda i, d: MONKEY)
    for q in range(34):
        a = q * W.GOLDEN; r = 520 + 90 * ((q * 0.7549) % 1); w.part = "drip"; p = at(r * math.cos(a) * 0.8, -330 - 40 * ((q * 0.5698) % 1), 430 + 60 * math.sin(a))
        if np.linalg.norm(p) > 520:
            w.rod([p - Y * 19 * i for i in range(3)], 18, 18, 19, W.BLUE if q % 3 == 0 else SEA)


def build(w):
    monkey(w)
    sea(w)
    B.first(w, "nostril", "eye", "mouth", "muzzle", "ear", "ruff", "head", "finger", "arm", "leg", "monkey", "friend", "drip", "sea")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-220, 820, 1020).tolist(), "target": at(0, 640, 180).tolist(), "fov": 80},
    "hands": {"pos": at(560, -420, 980).tolist(), "target": at(160, -160, 360).tolist(), "fov": 90},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Minnow", "Time"), ("Gull", "Charge"), ("Krill", "Space"))]
HIVES = []
