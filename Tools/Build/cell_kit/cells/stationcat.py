"""A cat in a railway cap, sitting behind the core with its feet either side, and a train coming in.

She is paid in cat food.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "stationcat"
SEED = 1313
NAME = "She Is in Charge of the Trains"
DESCRIPTION = "The railway was losing money, so they let all the staff go, and then there was nobody at the last station on the line but the cat. So they made her stationmaster. They had a hat made. It took six months, it is quite a small hat. She sat in the ticket office on weekdays and slept, and people came from the other side of the world to be ignored by her, and paid for a ticket to get there, and the railway is still running. When she died three thousand people came. She is the stationmaster for ever now. There is a deputy."
SUBJECT = "Tama, the calico cat who was stationmaster of Kishi railway station in Japan, in a stationmaster's hat."
PARTS = {"nucleus": "Goldfishbowl", "membrane": "Nightmail", "cytoplasm": ("Fare", "even"), "sky": "Longviaduct"}
ORIGIN = {
    "maker": "a living cat that has been given a hat",
    "today": "a creature that a place can't close without",
    "needs": "a line that is kept open by who comes to see it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TRAIN, PATCH, CAT = W.TEAMS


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


def eye(w, p, n, k, IRIS, up=Y, slit=False):
    """A round eye: a ring, a pupil, and a glint of the plain stuff round it."""
    n = W.unit(n); a = W.unit(np.cross(up, n)); b = np.cross(n, a); w.part = "eye"
    w.plate(hold(p + n * 14, 474, 1150), n, b, ((14 if slit else 26) * k, 24, 40 * k if slit else 26 * k), W.BLUE)
    for r, c in ((34, IRIS), (60, W.BLUE)):
        m = max(8, int(math.tau * r * k / 26))
        for q in range(m):
            t = q / m * math.tau; w.part = "iris" if c is not W.BLUE else "ring"
            w.plate(hold(p + n * (8 if r == 34 else 2) + (a * math.cos(t) + b * math.sin(t)) * r * k, 474, 1150), n, -a * math.sin(t) + b * math.cos(t), (20 * k, 22, math.tau * r * k / m * 0.88), c)


def coat(p):
    """White, with patches of two colours, and none of them asked."""
    q = math.sin(p[0] * 0.0075 + 1.1) + math.sin(p[1] * 0.0082 + p[0] * 0.003) + math.sin(p[2] * 0.009)
    return CAT if q > 0.35 else PATCH if q < -0.95 else W.BLUE


def cat(w):
    c = at(0, 640, 210)
    for i, d in enumerate(W.fibonacci(420)):
        p = c + X * d[0] * 246 + Y * d[1] * 196 + Z * d[2] * 186; n = W.unit(X * d[0] / 246 + Y * d[1] / 196 + Z * d[2] / 186); w.part = "head"
        blaze = abs(d[0]) < 0.20 + 0.25 * max(0, -d[1]) and d[2] > 0.2
        w.plate(hold(p, 474, 1150), n, W.unit(np.cross(n, Y)), (34, 22, 34), W.BLUE if blaze or d[1] < -0.55 else CAT if d[0] > 0 else PATCH)
    for m in (-1, 1):
        n_ = W.unit(X * m * 0.42 + Z * 0.88 + Y * 0.08); eye(w, c + X * m * 104 + Y * 18 + Z * 168, n_, 1.05, TRAIN, slit=True)
        for r in range(6):                                                 # ears, either side of the hat
            for q in range(6 - r):
                w.part = "ear"
                w.plate(hold(c + X * m * (252 + 9 * r) + X * 33 * (q - (5 - r) / 2) + Y * (138 + 33 * r) + Z * 20, 474, 1150), W.unit(Z + X * m * 0.3), Y, (31, 26, 30), W.BLUE if 0 < q < 5 - r and r < 4 else CAT if m > 0 else PATCH)
        for j in range(3):                                                 # whiskers
            w.part = "whisker"
            w.rod([hold(c + X * m * (112 + 31 * i) + Y * (-62 + (j - 1) * (14 + 11 * i)) + Z * (176 - 14 * i), 474, 1150) for i in range(8)], 13, 14, 31, W.BLUE)
        for q in range(9):
            t = q / 9 * math.tau; w.part = "cheek"
            w.plate(hold(c + X * (m * 44 + 36 * math.cos(t)) + Y * (-74 + 30 * math.sin(t)) + Z * 196, 474, 1150), Z, at(-math.sin(t), math.cos(t), 0), (24, 24, 22), W.BLUE)
        # front feet, either side of the core
        P = curve([at(m * 330, 440, 230), at(m * 500, 190, 300), at(m * 520, -120, 330), at(m * 420, -410, 380)], 520, 1100, 30); b = B.Body(B.path(P), [(0, 130), (0.5, 100), (1, 92)], [(0, 120), (0.5, 96), (1, 92)], back=Z); n = len(P)
        for i in range(n):
            s = i / (n - 1)
            for q in range(18):
                f = (q + 0.5 * (i % 2)) / 18 * math.tau - math.pi; p = b.at(s, f, 0); o = W.unit(p - P[i]); w.part = "leg"
                w.plate(hold(p, 474, 1130), o, W.unit(P[min(n - 1, i + 1)] - P[max(0, i - 1)]), (33, 21, 28), W.BLUE if s > 0.72 else coat(p))
        for j in (-1, 0, 1):
            w.part = "paw"
            ball(w, at(m * 405 + 58 * j, -470, 440 - 16 * abs(j)), (X, Y, Z), (44, 52, 62), 26, (26, 21, 26), lambda i, d: W.BLUE)
    for i in range(4):
        w.part = "nose"
        w.plate(hold(c + Y * (-22 - 15 * i) + Z * 204, 474, 1155), Z, X, (17, 24, 58 - 15 * i), CAT)
    for r in range(5):                                                     # the rest of her, behind
        R = 436 + 40 * r; k = int(math.tau * R / 44)
        for q in range(k):
            t = (q + 0.5 * (r % 2)) / k * math.tau; o = at(math.cos(t), math.sin(t), 0); p = o * R - Z * (90 + 34 * r); w.part = "back"
            if math.sin(t) < 0.92:
                w.plate(hold(p, 446, 1120), W.unit(o * 0.45 * r + Z), o, (38, 22, 36), coat(p * 1.3))
    T = curve([at(-560, -480, -200), at(-800, -500, -40), at(-900, -400, 180), at(-800, -290, 380), at(-640, -330, 470)], 560, 1100, 30); w.part = "tail"
    b = B.Body(B.path(T), [(0, 62), (1, 44)], [(0, 62), (1, 44)], back=Y)
    skin(w, b, len(T), 32, 13, lambda s, f, i, q: ("tail", [CAT, PATCH, W.BLUE][(i // 4) % 3]))


def cap(w):
    c = at(0, 832, 190)
    for h in range(5):
        r = 146 + 7 * h + (26 if h == 4 else 0); k = int(math.tau * r / 40)
        for q in range(k):
            t = (q + 0.5 * (h % 2)) / k * math.tau; o = at(math.cos(t), 0, math.sin(t)); w.part = "cap"
            w.plate(hold(c + o * r + Y * 30 * h, 474, 1150), o, Y, (37, 22, 28), W.BLUE if h == 1 else TRAIN)
    for r in (0, 40, 80, 120, 158):
        k = max(1, int(math.tau * r / 40))
        for q in range(k):
            t = q / k * math.tau; w.part = "crown"
            w.plate(hold(c + Y * 142 + at(math.cos(t), 0, math.sin(t)) * r, 474, 1155), Y, at(-math.sin(t), 0, math.cos(t)), (36, 22, 37), TRAIN)
    for r in (172, 206, 236):                                              # the peak
        for q in range(-5, 6):
            t = math.pi / 2 + q * 0.165; w.part = "peak"
            w.plate(hold(c + at(math.cos(t), 0, math.sin(t)) * r - Y * (0.24 * (r - 172)), 474, 1150), W.unit(Y + at(math.cos(t), 0, math.sin(t)) * 0.3), at(-math.sin(t), 0, math.cos(t)), (30, 20, r * 0.152), W.BLUE if r == 236 else TRAIN)
    for q in range(8):                                                     # a badge with a wheel on it
        t = q / 8 * math.tau; w.part = "badge"
        w.plate(hold(c + Y * 82 + Z * 186 + X * 40 * math.cos(t) + Y * 40 * math.sin(t), 474, 1160), Z, -X * math.sin(t) + Y * math.cos(t), (18, 22, 28), CAT)


def line_(w):
    R, y = 830, -655
    P = lambda a, r=R, up=0: at(r * math.sin(a), y + up, r * math.cos(a))
    for i in range(112):
        a = i / 112 * math.tau
        for m in (-1, 1):
            w.part = "rail"
            w.plate(P(a, R + 52 * m), Y, W.unit(P(a + 0.01) - P(a)), (15, 24, 43 * (R + 52 * m) / R), W.BLUE)
        if i % 2 == 0:
            for j in (-1, 0, 1):
                w.part = "sleeper"
                w.plate(P(a, R + 58 * j, -26), Y, at(math.sin(a), 0, math.cos(a)), (27, 18, 55), PATCH)
    for q in range(5):                                                     # the train, which is mostly windows
        for i in range(8):
            a = 0.55 - 0.40 * q - 0.0445 * (i - 3.5); g = W.unit(P(a - 0.01) - P(a)); o = at(math.sin(a), 0, math.cos(a))
            for m in (-1, 1):
                for h in range(4):
                    w.part = "coach"
                    w.plate(P(a, R + 60 * m, 34 + 34 * h), o * m, g, (31, 20, 34), W.BLUE if h == 2 and i % 3 else TRAIN)
            for j in (-1, 0, 1):
                w.part = "roof"
                w.plate(P(a, R + 42 * j, 166 - 8 * abs(j)), W.unit(Y + o * 0.35 * j), g, (40, 20, 34), W.BLUE if j == 0 and i % 2 else TRAIN)
            if i in (0, 7):
                for h in range(4):
                    w.part = "end"
                    w.plate(P(a, R, 34 + 34 * h) + g * (18 if i == 7 else -18), g, Y, (72, 18, 30), W.BLUE if h == 2 else CAT if q == 0 and h == 0 else TRAIN)


def build(w):
    cat(w)
    cap(w)
    line_(w)
    B.first(w, "eye", "iris", "ring", "nose", "cheek", "whisker", "badge", "peak", "cap", "crown", "ear", "head", "paw", "leg", "tail", "coach", "roof", "end", "back", "rail", "sleeper")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(330, 740, 1060).tolist(), "target": at(0, 660, 200).tolist(), "fov": 80},
    "train": {"pos": at(760, -330, 820).tolist(), "target": at(200, -560, 560).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kitten", "Mass"), ("Butterfly", "Time"), ("Firefly", "Charge"), ("Swallow", "Space"))]
HIVES = []
