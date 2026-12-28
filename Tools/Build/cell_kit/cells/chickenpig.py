"""A pig standing over the core with a chicken on its back.

Neither of them has said anything about it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "chickenpig"
SEED = 1513
NAME = "She Gets Off at the Trough"
DESCRIPTION = "It's raining a bit and there's a puddle from here to the barn. And the pig's setting off across it, he's a big pig, he's got one ear over his eye. And there's a chicken stood on him. She's not sitting. She's standing up, side on, with her feet apart, like you'd stand on a bus. She got on at the gate. It's every morning, she waits by the post, and he comes along, and he slows down. He doesn't stop. She has a look about, on the way, she picks something off him and eats it. When he goes down into the deep bit she puts one wing out. He gets to the trough and she steps down on to the edge, and shakes her skirts, and off she goes to see to whatever it is. He's never looked round. But she was broody for a fortnight in May, and he stood at that post."
SUBJECT = "A chicken riding on a pig's back."
PARTS = {"nucleus": "Oneofthegirls", "membrane": "Shelaiditherself", "cytoplasm": ("Sty", "even"), "sky": "Noneofyourbusiness"}
ORIGIN = {
    "maker": "living pigs and hens, and something wet to cross",
    "today": "two people who get the same bus",
    "needs": "a farmyard in the rain",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HEN, YARD, PIG = W.TEAMS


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


def pig(w):
    P = curve([at(470, 420, 0), at(300, 590, 0), at(0, 640, 0), at(-320, 590, 0), at(-500, 400, 0)], 600, 780, 21); tube_(w, P, [(0, 150), (0.2, 196), (0.55, 204), (0.85, 190), (1, 120)], "pig", 35, 5, lambda t, f, i, q: W.BLUE if i % 7 == 6 else PIG, Y)
    c = at(660, 400, 70); f = W.unit(at(0.66, -0.30, 0.69)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (176, 164, 190), 300, (34, 15, 34), lambda i, d: W.BLUE if i % 13 == 0 else PIG)
    tube_(w, [c + f * (150 + 21 * i) - u * 34 for i in range(6)], [(0, 92), (1, 76)], "snout", 27, 15, lambda t, f1, i, q: W.BLUE if i == 2 else PIG, u)
    e = c + f * 278 - u * 34
    for i in range(30):                                                    # the end of him
        a = i * W.GOLDEN; r = 82 * math.sqrt((i + 0.5) / 30); w.part = "disc"; v = s * math.cos(a) + u * math.sin(a)
        if abs(r * math.cos(a) - 32) > 20 and abs(r * math.cos(a) + 32) > 20 or abs(r * math.sin(a)) > 28:
            w.plate(hold(e + v * r, 484, 1150), f, v, (27, 17, 27), HEN)
    for m in (-1, 1):
        w.part = "nostril"; w.plate(hold(e + s * m * 32 + f * 6, 484, 1150), f, u, (27, 22, 42), W.BLUE); o = W.unit(s * m * 0.62 + u * 0.45 + f * 0.64); w.part = "eye"; w.plate(hold(c + o * 186, 484, 1150), o, u, (38, 22, 34), HEN); w.plate(hold(c + o * 206, 484, 1150), o, u, (18, 17, 18), W.BLUE)
        for i in range(8):                                                 # one ear over his eye
            wd = 128 * (1 - i / 9); b = c + s * m * 104 + u * 146 - f * 16 + (f * 24 * i - u * (0.5 * i * i) + s * m * 5 * i if m > 0 else u * 20 * i + s * m * 13 * i)
            for j in range(3):
                w.part = "ear"; w.plate(hold(b + s * (j - 1) * wd / 3, 484, 1150), W.unit(u + f * 0.3 if m > 0 else f), W.unit(f if m > 0 else u), (wd / 3 * 0.9, 17, 23), W.BLUE if i % 4 == 3 else HEN if j == 1 else PIG)
        for x, sw in ((470, 0.16 * m), (-470, -0.18 * m)):
            K = [at(x * 1.04, 380, 120 * m), at(x * 1.12 + 200 * sw, 60, 150 * m), at(x * 1.06 + 500 * sw, -300, 150 * m), at(x * 1.02 + 600 * sw, -560, 150 * m)]; L = leg_(w, K, [(0, 128), (0.4, 92), (1, 62)], "leg", PIG, foot=HEN, pane=30, thick=8)
    T = [at(-610 - 24 * i, 470 + 9 * i, 0) + at(0, math.cos(0.95 * i), math.sin(0.95 * i)) * 46 for i in range(15)]; w.part = "curl"; w.rod(T, 34, 34, 40, lambda i, *_: W.BLUE if i % 5 == 4 else HEN)


def hen(w):
    c = at(-60, 960, 30); f = W.unit(at(0.96, 0.10, 0.25)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); ok = lambda v: np.linalg.norm(v) < 1160
    w.part = "hen"; ball(w, c, (s, u, f), (70, 74, 104), 120, (27, 15, 27), lambda i, d: W.BLUE if i % 9 == 0 else HEN)
    N = [c + f * (80 + 13 * i) + u * (30 + 19 * i) for i in range(4)]; w.part = "henneck"; w.rod([v for v in N if ok(v)], 62, 58, 23, HEN, taper=lambda t: 1.3 - 0.5 * t); h = c + f * 136 + u * 108; w.part = "henhead"; ball(w, h, (s, u, f), (34, 34, 38), 30, (20, 14, 20), lambda i, d: HEN)
    w.part = "comb"; w.rod([h + f * (24 - 17 * i) + u * (46 + 7 * (i % 2)) for i in range(4)], 18, 34, 17, PIG); w.rod([h + f * (44 + 13 * i) for i in range(3)], 20, 18, 13, W.BLUE, taper=lambda t: 1.2 - 0.6 * t); w.rod([h + f * 30 - u * (40 + 13 * i) for i in range(2)], 18, 18, 13, PIG)
    for j in range(-2, 3):
        d = W.unit(-f * 1.0 + u * (0.8 + 0.2 * j)); w.part = "hentail"; w.rod([v for v in [c - f * 70 + u * 20 + d * (24 + 20 * i) for i in range(6)] if ok(v)], 26, 16, 20, lambda i, *_: W.BLUE if i == 4 else HEN)
    for m in (-1, 1):
        w.part = "henleg"; w.rod([c + f * 24 * m + s * 20 * m - u * (72 + 14 * i) for i in range(5)], 18, 18, 14, W.BLUE)
        for i in range(5):                                                 # she puts one wing out
            w.part = "henwing"; v = c + (s * m * 78 + f * (50 - 28 * i) - u * 4 * i if m < 0 else s * (80 + 26 * i) + u * 14 * i); w.plate(v, W.unit(s * m if m < 0 else u + f * 0.2), f, (54, 14, 26) if m < 0 else (24, 14, 74), W.BLUE if i == 4 else HEN)


def yard(w):
    for i in range(-13, 14):
        for j in range(-11, 12):
            x, z = 78 * i + 39 * (j % 2), 78 * j; r = math.hypot(x, z); p = at(x, -650 - 0.00018 * r * r, z); w.part = "yard"
            if 520 < np.linalg.norm(p) < 1096:
                w.plate(p, Y, X, (71, 8, 72), W.BLUE if min(abs(math.hypot(x - 500 * a, z - 150 * b) - q) for a in (-1, 1) for b in (-1, 1) for q in (110, 230)) < 24 else YARD)
    for q in range(17):                                                    # a gate, and that's the post
        y = -640 + 40 * q; w.part = "post"; w.plate(at(-860, y, 300), X, Y, (64, 60, 36), W.BLUE if q == 16 else YARD) if np.linalg.norm(at(-860, y, 300)) < 1090 else None
    for y in (-560, -440, -320, -200):
        w.part = "gate"; w.rod([v for v in [at(-850 + 10 * i, y, 260 - 36 * i) for i in range(15)] if 500 < np.linalg.norm(v) < 1090], 40, 22, 37, lambda i, *_: W.BLUE if i % 5 == 4 else YARD)
    for i in range(16):                                                    # the trough
        for z in (-70, 70):
            w.part = "trough"; v = at(620 + 26 * i - 90, -590, 560 + z); w.plate(v, Z, Y, (24, 20, 100), W.BLUE if i in (0, 15) else HEN) if np.linalg.norm(v) < 1085 else None


def build(w):
    pig(w)
    hen(w)
    yard(w)
    B.first(w, "nostril", "eye", "disc", "snout", "ear", "head", "comb", "henhead", "henneck", "henleg", "henwing", "hentail", "hen", "leg", "pig", "curl", "trough", "post", "gate", "yard")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(900, 420, 1000).tolist(), "target": at(700, 400, 150).tolist(), "fov": 72},
    "hen": {"pos": at(160, 960, 860).tolist(), "target": at(-20, 920, 20).tolist(), "fov": 66},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Swallow", "Time"), ("Bee", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
