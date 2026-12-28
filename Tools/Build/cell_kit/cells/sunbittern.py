"""A sunbittern opening its wings and its tail all round the core, with its head down in front.

It was brown a second ago.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sunbittern"
SEED = 1398
NAME = "It Was Only a Brown Bird a Minute Ago"
DESCRIPTION = "It walks about at the edge of the stream, and it's brown. It's got a bit of grey. You could look at it for an hour and tell somebody afterwards that you hadn't seen anything. Then something comes too close to the nest, and it opens. There's an eye on each side as big as a plate, with red round it, and gold, and black bars, and a whole sunset going off round the edge. It's got its head down underneath and it's hissing. The thing that came too close has remembered an appointment. It stays like that for a while in case, and then it folds one side, and then the other, and it's got a bit of grey on it, and it goes back to looking for a snail."
SUBJECT = "A sunbittern spreading its wings and tail in a threat display with eyespots."
PARTS = {"nucleus": "Heisallours", "membrane": "Firebird", "cytoplasm": ("Reedbed", "even"), "sky": "Overgrown"}
ORIGIN = {
    "maker": "living sunbitterns, and a stream with somewhere to stand",
    "today": "a plain creature that has been keeping something folded up",
    "needs": "a shady bank that somebody lights up when they're cross",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GOLD, BAR, FIRE = W.TEAMS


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


def fan(w):
    """Two wings and a tail, opened all the way, as one great half-moon."""
    for k in range(20):
        r = 470 + 31 * k; A0, A1 = -0.34 + 0.012 * k, math.pi + 0.34 - 0.012 * k; n = int(r * (A1 - A0) / 38)
        for q in range(n):
            t = (q + 0.5) / n; a = A0 + (A1 - A0) * t; tail_ = 1.18 < a < math.pi - 1.18; edge = min(abs(a - 1.18), abs(a - math.pi + 1.18)) * r < 26
            if edge or (k > 17 and int(a * 16) % 3 == 0) or (tail_ and k > 18):
                continue
            z = -70 + 0.00034 * (r - 470) ** 2 - (70 if tail_ else 0); p = at(r * math.cos(a), r * math.sin(a), z); m = 1 if math.cos(a) > 0 else -1; c = at(770 * math.cos(math.pi / 2 - m * 1.05), 770 * math.sin(math.pi / 2 - m * 1.05), z); d = np.linalg.norm(p - c); w.part = "tail" if tail_ else "wing"
            if np.linalg.norm(p) > 1112:
                continue
            if tail_:
                C = BAR if k in (6, 7, 14, 15) else FIRE if k in (8, 16) else W.BLUE if k % 5 == 0 else GOLD
            else:
                C = BAR if d < 70 else FIRE if d < 150 else GOLD if d < 215 else BAR if d < 245 else W.BLUE if q % 9 == 4 and k % 2 else BAR if k in (3, 16) else FIRE if k > 13 else GOLD
            w.plate(p, W.unit(at(-0.35 * math.cos(a) * (r - 470) / 600, -0.35 * math.sin(a) * (r - 470) / 600, 1)), at(math.cos(a), math.sin(a), 0), (35, 14, 27), C)
    for m in (-1, 1):                                                      # fingers, along the top edge of each wing
        for j in range(5):
            a = math.pi / 2 - m * (0.62 + 0.24 * j); w.part = "quill"; w.rod([at(r * math.cos(a), r * math.sin(a), -20 + 0.00034 * (r - 470) ** 2) for r in np.arange(480, 1050, 26)], 11, 14, 24, lambda i, *_: W.BLUE if i % 4 == 0 else BAR)


def bird(w):
    P = curve([at(0, -470, -190), at(0, -560, -30), at(0, -590, 130), at(0, -570, 250)], 540, 900, 25); tube_(w, P, [(0, 104), (0.4, 138), (1, 92)], "bird", 32, 15, lambda t, f, i, q: W.BLUE if i % 5 == 4 else FIRE if q % 4 else BAR)
    N = curve([P[-1], at(0, -600, 380), at(0, -570, 500), at(0, -500, 590)], 560, 1000, 23); tube_(w, N, [(0, 78), (0.4, 46), (1, 40)], "neck", 23, 15, lambda t, f, i, q: W.BLUE if i % 4 == 3 else FIRE)
    c = N[-1] + at(0, 26, 40); f = W.unit(at(0, -0.10, 0.99)); w.part = "head"; ball(w, c, (X, Y, f), (56, 54, 72), 46, (27, 16, 27), lambda i, d: GOLD if abs(d[1] - 0.35) < 0.14 or abs(d[1] + 0.35) < 0.14 else W.BLUE if i % 9 == 0 else BAR)
    for g_ in (-0.09, 0.10):                                               # hissing
        w.part = "bill"; w.rod([hold(c + W.unit(f + Y * g_) * (72 + 22 * i), 474, 1140) for i in range(8)], 24, 18, 21, lambda i, *_: W.BLUE if i == 7 else GOLD, taper=lambda t: 1.3 - 0.8 * t)
    for m in (-1, 1):
        w.part = "eye"; e = c + W.unit(X * m * 0.9 + Y * 0.2 + f * 0.35) * 62; w.plate(hold(e, 474, 1140), X * m, Y, (30, 20, 30), FIRE); w.plate(hold(e + X * m * 18, 474, 1140), X * m, Y, (14, 15, 14), W.BLUE)
        L = curve([at(60 * m, -660, 40), at(90 * m, -780, 80), at(76 * m, -900, 30)], 560, 1090, 24); w.part = "leg"; w.rod(L, 24, 24, 23, lambda i, *_: W.BLUE if i % 4 == 3 else GOLD)
        for a in (-0.5, 0, 0.5, math.pi):
            w.part = "toe"; w.rod([hold(L[-1] + at(math.sin(a) * (14 + 21 * i), -8, math.cos(a) * (14 + 21 * i)), 480, 1105) for i in range(4)], 14, 14, 20, GOLD)


def stream(w):
    for i in range(120):
        a = i * W.GOLDEN; r = 40 + 640 * math.sqrt((i + 0.5) / 120); p = at(r * math.cos(a), -930 + 0.00010 * r * r * (1 if False else -1), r * math.sin(a)); w.part = "stone"
        if np.linalg.norm(p) < 1105:
            w.plate(p, W.unit(at(0.2 * math.sin(3 * i), 1, 0.2 * math.cos(2 * i))), W.unit(at(math.cos(i), 0, math.sin(i))), (56, 22, 46), W.BLUE if i % 7 == 0 else BAR if i % 3 else FIRE)
    for q in range(9):                                                     # what it's really looking for
        a = 0.4 + 0.71 * q; c = at(420 * math.cos(a), -880, 420 * math.sin(a)); w.part = "snail"
        for i in range(9):
            b = 0.75 * i; r = 9 + 4.6 * i; w.plate(c + at(r * math.cos(b), 30 + r * math.sin(b), 0), at(math.cos(b), math.sin(b), 0), Z, (26 + 2 * i, 13, 15 + 1.5 * i), W.BLUE if i % 4 == 0 else GOLD)


def build(w):
    fan(w)
    bird(w)
    stream(w)
    B.first(w, "eye", "bill", "head", "neck", "bird", "quill", "wing", "tail", "leg", "toe", "snail", "stone")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 60, 0).tolist(), "fov": 120},
    "head": {"pos": at(300, -260, 1120).tolist(), "target": at(0, -480, 560).tolist(), "fov": 78},
    "wing": {"pos": at(980, 620, 560).tolist(), "target": at(560, 420, 0).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("TreeFrog", "Mass"), ("Dragonfly", "Time"), ("Crayfish", "Charge"), ("Butterfly", "Space"))]
HIVES = []
