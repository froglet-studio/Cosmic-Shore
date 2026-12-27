"""Two vampire bats hanging up by their feet with their mouths together, over the core.

One of them hasn't had anything since Tuesday.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "vampirebats"
SEED = 1379
NAME = "She Would Do the Same for You"
DESCRIPTION = "If it doesn't find a cow for two nights running it dies. It's that close. About one in ten of them comes home with nothing, in the dark, light as a glove, and goes along the row. It strokes somebody under the wing, and it licks their face. And the one who's had a good night, who's as round as a plum, opens her mouth and brings some up. She doesn't have to. She'll go a bit short tomorrow. They aren't sisters, they've just hung next to each other for a long time. But she remembers. If you were asked and you didn't, that's remembered as well. People have worked it all out with sums. It looks like two very small umbrellas kissing. Best not to ask what it is."
SUBJECT = "A vampire bat bringing up blood to share with a hungry neighbour in the roost."
PARTS = {"nucleus": "Broomsticks", "membrane": "Bats", "cytoplasm": ("Bloodstream", "even"), "sky": "Undercroft"}
ORIGIN = {
    "maker": "living vampire bats, who have known each other for years",
    "today": "a creature that gives half of its dinner away",
    "needs": "a roof with room for a row of friends",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WING, STONE, BAT = W.TEAMS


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


def bat(w, m):
    """Upside down, feet at the top, leaning in."""
    P = curve([at(m * 470, 900, 120), at(m * 520, 690, 170), at(m * 510, 440, 200), at(m * 420, 280, 290)], 560, 1060, 26); n = len(P); W_ = [(0, 74), (0.35, 148 if m > 0 else 104), (0.7, 128 if m > 0 else 100), (1, 84)]
    b = B.Body(B.path(P), W_, W_, back=Z); skin(w, b, n, 36, 16, lambda t, f, i, q: ("bat", W.BLUE if i % 5 == 4 else BAT))
    c = at(m * 300, 190, 440); f = W.unit(at(-m * 0.92, -0.05, 0.40)); u = -Y; s = W.unit(np.cross(u, f)); u = np.cross(f, s); w.part = "head"
    ball(w, c, (s, u, f), (104, 98, 108), 84, (32, 18, 32), lambda i, d: W.BLUE if i % 9 == 0 else BAT)
    for i in range(3):                                                     # a flat nose, like a dropped tart
        for q in range(8):
            t = q / 8 * math.tau; r = 52 - 14 * i; w.part = "nose"; w.plate(hold(c + f * (104 + 17 * i) + (s * math.cos(t) + u * math.sin(t)) * r, 474, 1140), W.unit(f + (s * math.cos(t) + u * math.sin(t)) * 0.5), np.cross(f, s * math.cos(t) + u * math.sin(t)), (26, 16, math.tau * r / 8 * 0.86), W.BLUE if q % 4 == 0 else WING)
    e = c + W.unit(Z * 0.9 + f * 0.4) * 104 + u * 20; w.part = "eye"
    for r, z, C in ((0, 26, W.BLUE), (28, 14, WING)):
        k = max(1, int(math.tau * r / 27))
        for q in range(k):
            t = q / k * math.tau; w.plate(hold(e + (X * math.cos(t) + Y * math.sin(t)) * r + Z * z, 474, 1145), Z, X, (25, 23, 25), C)
    for j in (-1, 1):                                                      # ears, pointing at the floor
        for h in range(5):
            wd = [58, 62, 50, 34, 18][h]; q0 = c + s * j * 62 + u * (84 + 27 * h) - f * 30; w.part = "ear"
            for x in (-1, 1):
                w.plate(hold(q0 + f * x * wd * 0.27, 474, 1140), W.unit(s * j + f * 0.35 * x + Z * 0.4), u, (wd * 0.5, 14, 25), W.BLUE if h == 2 else WING)
    for K in ((at(m * 560, 760, 60), at(m * 830, 600, 60), at(m * 960, 290, 90), at(m * 880, -90, 150), at(m * 620, -430, 260)),):
        A = curve(list(K), 560, 1090, 25); w.part = "arm"; w.rod(A, 40, 38, 24, lambda i, *_: W.BLUE if i % 6 == 5 else BAT, taper=lambda t: 1.2 - 0.5 * t)
        S = [P[int(t * (n - 1))] + X * m * 60 for t in np.linspace(0.15, 0.95, len(A))]                # and the wing hangs between
        for i in range(0, len(A)):
            V = W.resample(np.array([S[i], (S[i] + A[i]) / 2 + Z * 50 - Y * 40, A[i]]), 34)
            for j, v in enumerate(V[2:-1]):
                w.part = "wing"; w.plate(hold(v, 500, 1110), W.unit(Z + X * m * 0.25), W.unit(V[-1] - V[0]), (23, 19, 31), BAT if i % 7 == 3 else W.BLUE if j % 5 == 4 else WING)
        for d in (at(-m * 0.95, 0.15, 0.2), at(-m * 0.8, -0.55, 0.2)):         # the tip folds back in
            w.part = "arm"; w.rod([hold(A[-1] + W.unit(d) * 25 * i, 484, 1110) for i in range(9)], 24, 24, 24, lambda i, *_: W.BLUE if i == 8 else BAT)
    for j in (-1, 1):
        w.part = "leg"; w.rod([hold(at(m * 470 + 60 * j, 900 + 24 * i, 120), 474, 1130) for i in range(5)], 32, 30, 23, lambda i, *_: W.BLUE if i == 4 else BAT)
        for t in (-1, 0, 1):
            w.part = "claw"; w.rod([hold(at(m * 470 + 60 * j + 19 * t, 1000 + 12 * i, 130 + 18 * i), 474, 1135) for i in range(3)], 13, 14, 20, WING)


def drop(w):                                                               # something passes between them
    for i in range(5):
        w.part = "drop"; w.plate(hold(at(0, 170 - 6 * i * i, 500 + 3 * i) + X * (26 * (i - 2)), 474, 1130), Z, X, (22, 26, 24), W.BLUE if i == 2 else WING)


def roof(w):
    for ring_ in range(-8, 9):
        for j in range(-8, 9):
            x, z = 118 * ring_ + 59 * (j % 2), 104 * j - 40; y = math.sqrt(max(0, 1100 ** 2 - x * x - z * z)); h = 40 * abs(math.sin(ring_ * 1.7 + j * 2.3)); p = at(x, y - h, z); w.part = "stone"
            if y > 420 and np.linalg.norm(p) < 1118:
                w.plate(p, W.unit(-p), X, (106, 4.5, 92), W.BLUE if (ring_ * 3 + j) % 5 == 0 else STONE)
    for q in range(17):                                                    # the rest of the row, seeing nothing
        a = math.pi * (1.06 + 0.88 * q / 16); x, z = 800 * math.cos(a), 640 * math.sin(a); y = 640 - 40 * math.sin(3 * q); w.part = "row"
        for h in range(6):
            r = [22, 42, 50, 46, 34, 18][h]
            for t in np.arange(6) / 6 * math.tau:
                w.plate(hold(at(x + r * math.cos(t), y - 38 * h, z + r * math.sin(t)), 500, 1112), at(math.cos(t), 0, math.sin(t)), Y, (r * 0.9, 8, 34), W.BLUE if h == 3 else STONE)


def build(w):
    for m in (-1, 1):
        bat(w, m)
    drop(w)
    roof(w)
    B.first(w, "eye", "drop", "nose", "ear", "head", "claw", "leg", "arm", "bat", "wing", "row", "stone")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "faces": {"pos": at(0, 260, 1160).tolist(), "target": at(0, 200, 440).tolist(), "fov": 76},
    "row": {"pos": at(0, -120, -300).tolist(), "target": at(0, 700, -560).tolist(), "fov": 100},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Gecko", "Space"))]
HIVES = []
