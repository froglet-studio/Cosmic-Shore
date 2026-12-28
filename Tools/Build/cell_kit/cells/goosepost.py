"""A goose with both wings right out over the core and its neck stretched after a postman.

He's got as far as the gate.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goosepost"
SEED = 1499
NAME = "He Has Got One for Number Twelve"
DESCRIPTION = "He doesn't mind dogs. He's got biscuits for dogs. He's been doing this for twenty-two years and he's been bitten by a horse, and he's standing at the end of the path at number twelve with his hand on the gate, looking. It's quiet. He can see the door. It's about nine yards. So he goes, quickly, on the grass so that it doesn't crunch, and he's got it half way in the letterbox, and there's a noise behind him like somebody letting a tyre down. It's got both of its arms out. It's got its neck flat along the ground and its tongue's got teeth on it, all the way down the sides, he didn't know that. It isn't even theirs. It came for the summer. There's letters all over the garden. He goes round by the back now and gives them to the lady at fourteen."
SUBJECT = "A goose chasing a postman out of a garden."
PARTS = {"nucleus": "Foramortgage", "membrane": "Doorstomanual", "cytoplasm": ("Mailroom", "even"), "sky": "Noneofyourbusiness"}
ORIGIN = {
    "maker": "living geese, and somebody with a letter",
    "today": "somebody who lives here now",
    "needs": "a garden path with a goose at the end of it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POST, GARDEN, GOOSE = W.TEAMS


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


def goose(w):
    P = curve([at(-120, 660, -330), at(-60, 700, -140), at(0, 690, 60), at(60, 650, 190)], 640, 860, 22); tube_(w, P, [(0, 80), (0.35, 196), (0.75, 190), (1, 116)], "goose", 34, 15, lambda t, f, i, q: W.BLUE if i % 6 == 5 else GOOSE, Y)
    N = curve([at(60, 650, 190), at(330, 610, 330), at(560, 380, 400), at(640, 60, 390), at(640, -220, 380), at(720, -420, 390)], 600, 960, 20); tube_(w, N, [(0, 92), (0.2, 56), (0.8, 44), (1, 54)], "neck", 24, 14, lambda t, f, i, q: W.BLUE if i % 6 == 5 else GOOSE, Z)
    c = at(740, -470, 390); f = W.unit(at(0.10, -0.94, 0.30)); s = W.unit(np.cross(Z, f)); u = np.cross(f, s); u, s = (u, s) if u @ X > 0 else (-u, -s); w.part = "head"; ball(w, hold(c, 500, 1000), (s, u, f), (88, 88, 108), 150, (27, 15, 27), lambda i, d: GOOSE)
    for m in (-1, 1):                                                      # letting a tyre down
        w.part = "bill"; w.rod([hold(c + f * (96 + 19 * i) + u * m * (20 + 5 * i), 484, 1130) for i in range(6)], 54, 26, 19, lambda i, *_: W.BLUE if i == 4 else POST, normal=u, taper=lambda t: 1.15 - 0.4 * t); e = c + W.unit(s * m + u * 0.4 + f * 0.3) * 94; w.part = "eye"; w.plate(hold(e, 484, 1140), W.unit(e - c), f, (30, 24, 30), W.BLUE)
    w.part = "tongue"; w.rod([hold(c + f * (100 + 16 * i), 484, 1130) for i in range(7)], 22, 14, 16, lambda i, *_: W.BLUE if i % 2 else GOOSE, normal=u)
    for m in (-1, 1):                                                      # both of its arms
        A = curve([at(120 * m, 790, -40), at(430 * m, 900, -90), at(760 * m, 700, -120), at(930 * m, 330, -120), at(960 * m, 20, -100)], 700, 1010, 21); n = len(A)
        for i, p in enumerate(A):
            t = i / (n - 1); o = W.unit(at(p @ X, p @ Y, 0)); g = W.unit(A[min(i + 1, n - 1)] - A[max(i - 1, 0)]); L = 5 if t < 0.12 else 9
            for j in range(-3 if t > 0.1 else 0, L - 3):
                v = p + o * 24 * j * 1.0; w.part = "wing"
                if 492 < np.linalg.norm(v) < 1118:
                    w.plate(v, Z, g, (21, 16, 19), W.BLUE if j == 2 else POST if j < -1 else GOOSE)
    for j in range(-2, 3):
        d = W.unit(at(-0.35 + 0.16 * j, 0.45, -1)); w.part = "tail"; w.rod([hold(P[0] + X * 28 * j + d * (40 + 22 * i), 484, 1110) for i in range(6)], 27, 16, 22, lambda i, *_: W.BLUE if i == 4 else GOOSE, normal=Y)
    for m, K in ((-1, [(-120, 540, 60), (-330, 460, 260), (-470, 220, 330), (-520, -60, 330)]), (1, [(60, 520, -140), (240, 420, -400), (330, 0, -520), (330, -440, -480)])):
        L = curve([at(*p) for p in K], 500, 800, 21); w.part = "leg"; w.rod(list(L), 50, 50, 21, lambda i, *_: W.BLUE if i % 5 == 4 else POST); e = L[-1]
        for q in (-1, 0, 1):
            d = W.unit(at(0.42 * q, -0.45, 1)); w.part = "web"; w.rod([hold(e + d * (14 + 20 * i), 484, 1100) for i in range(6)], 30, 18, 20, lambda i, *_: W.BLUE if i == 5 else POST, normal=Y)


def garden(w):
    for i in range(-13, 14):
        for j in range(-11, 12):
            x, z = 78 * i + 39 * (j % 2), 78 * j; p = at(x, -860 - 0.00003 * (x * x + z * z), z); w.part = "path" if abs(x + 60) < 130 else "lawn"
            if np.linalg.norm(p) < 1100:
                w.plate(p, Y, X, (70, 16 if w.part == "path" else 13, 71), (W.BLUE if (i + j) % 2 else GARDEN) if w.part == "path" else W.BLUE if (3 * i + j) % 11 == 0 else GARDEN)
    for m in (-1, 1):                                                      # as far as the gate
        for i in range(11):
            x = m * (160 + 62 * i); w.part = "fence"; V = [v for v in [at(x, -840 + 27 * k, -480) for k in range(9)] if np.linalg.norm(v) < 1106]
            if len(V) > 2:
                w.rod(V, 38, 20, 27, lambda k, *_: W.BLUE if k == len(V) - 1 else GARDEN, normal=Z)
    b = at(-430, -790, 420); w.part = "man"                                # quickly, on the grass
    w.rod([b + at(-9 * i, 60 + 24 * i, 0) for i in range(7)], 96, 72, 24, lambda i, *_: W.BLUE if i == 2 else POST); h = b + at(-74, 252, 0); ball(w, h, (X, Y, Z), (44, 48, 44), 40, (25, 15, 25), lambda i, d: GOOSE); w.rod([h + at(17 * i, 34, 0) for i in range(-2, 4)], 70, 20, 17, W.BLUE, normal=Y)
    for K in ([(0, 50), (-60, 10), (-130, 30), (-150, 60)], [(0, 50), (60, 0), (110, -40), (160, -30)]):
        w.part = "man"; w.rod([b + at(x, y, 20) for x, y in K], 42, 40, 48, POST)
    for K in ([(-40, 200), (-110, 170), (-160, 210)], [(-20, 200), (50, 180), (100, 230)]):
        w.rod([b + at(x, y, 40) for x, y in K], 24, 24, 50, POST)
    for q in range(26):                                                    # letters
        a = q * W.GOLDEN; t = (q * 0.7549) % 1; r = 90 + 330 * t; p = at(80 + r * math.cos(a), -770 + 460 * ((q * 0.5698) % 1), 470 + 0.8 * r * math.sin(a)); w.part = "letter"; g = W.unit(at(math.sin(2 * q), 0.6 * math.cos(q), 1))
        if 500 < np.linalg.norm(p) < 1105:
            w.plate(p, g, W.unit(np.cross(g, at(0.2, 1, 0.1))), (50, 13, 34), W.BLUE if q % 6 == 0 else POST)


def build(w):
    goose(w)
    garden(w)
    B.first(w, "eye", "tongue", "bill", "head", "neck", "goose", "web", "leg", "wing", "tail", "man", "letter", "fence", "path", "lawn")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(940, -300, 900).tolist(), "target": at(720, -440, 380).tolist(), "fov": 76},
    "man": {"pos": at(-420, -460, 1120).tolist(), "target": at(-330, -660, 430).tolist(), "fov": 72},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Bee", "Time"), ("Hedgehog", "Charge"), ("Butterfly", "Space"))]
HIVES = []
