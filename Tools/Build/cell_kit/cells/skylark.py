"""A skylark over a field with its song coming down round the core, and somebody on a nest at the bottom of it.

You can never find it. You have to look where the song starts.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin, Bigger
import room
import world as W

KEY = "skylark"
SEED = 1322
NAME = "It Is Coming from That Dot"
DESCRIPTION = "It goes straight up out of the grass singing, and it goes on singing all the way up until you can't see it, and then it stays there, and it doesn't stop. It has been going for eleven minutes. It breathes in and out about fourteen times a second, in between the notes, so there is never a gap. It is saying this is my field, and look how much breath I've got. If a hawk comes after it, it sings louder. The hawk is meant to notice that somebody who can do that and sing as well isn't worth it."
SUBJECT = "A Eurasian skylark singing in a hovering song flight above a barley field, its mate on a ground nest."
PARTS = {"nucleus": "Heisallours", "membrane": "Riceterraces", "cytoplasm": ("Sonata", "even"), "sky": "Masthead"}
ORIGIN = {
    "maker": "living larks and a field to sing over",
    "today": "a creature that sings over the place that is its own",
    "needs": "a sound that comes down round you and shows where it started",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SONG, FIELD, LARK = W.TEAMS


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


def lark(w):
    w = Bigger(w, at(0, 760, 200), 1.3)
    o = at(0, 760, 200); f = W.unit(at(0.55, 0.62, 0.55)); u = W.unit(np.cross(np.cross(f, at(0, 0.3, 1)), f)); s = np.cross(u, f)    # its front to you, going up
    P = lambda x, y, z: o + s * x + u * y + f * z
    w.part = "body"
    ball(w, P(0, 0, 0), (s, u, f), (92, 88, 158), 190, (32, 21, 32), lambda i, d: W.BLUE if i % 7 == 0 else LARK)
    w.part = "head"
    ball(w, P(0, 10, 196), (s, u, f), (68, 66, 72), 78, (28, 21, 28), lambda i, d: W.BLUE if i % 6 == 0 else LARK)
    for i in range(3):
        for m in (-1, 1):                                                  # wide open
            w.part = "bill"
            w.plate(hold(P(0, 10 + m * (12 + 11 * i), 272 + 21 * i), 474, 1150), W.unit(u * m - f * 0.4), f, (30 - 8 * i, 20, 23), SONG)
        w.part = "crest"
        w.rod([hold(P(26 * (i - 1), -52 - 24 * h, 178 - 21 * h), 474, 1150) for h in range(3)], 21, 16, 26, lambda h, *_: W.BLUE if h == 2 else LARK)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(hold(P(m * 68, 14, 214), 474, 1150), W.unit(s * m + u * 0.3), f, (24, 22, 24), SONG)
        for j in range(10):                                                # wings out, going like anything
            a = math.radians(44 - 9.5 * j); d = s * m * math.cos(a) + f * math.sin(a); L = [13, 14, 14, 13, 12, 11, 9, 8, 7, 6][j]; w.part = "wing"
            w.rod([hold(P(m * 62, 0, 60 - 14 * j) + d * (14 + 30 * i), 474, 1140) for i in range(L)], 28, 15, 30, lambda i, *_, L=L: W.BLUE if i == L - 1 else LARK, normal=u)
    for j in range(-3, 4):
        w.part = "tail"
        w.rod([hold(P(22 * j, 0, -150) + W.unit(-f + s * 0.16 * j) * (8 + 29 * i), 474, 1140) for i in range(7)], 25, 15, 29, lambda i, *_, j=j: W.BLUE if abs(j) == 3 or i == 6 else LARK, normal=u)


def song(w):
    n = 300                                                                # down round the core, wider as it goes
    for i in range(n):
        t = i / (n - 1); a = 1.4 + 5.6 * math.tau * t; r = 560 + 330 * math.sin(math.pi * min(1, t * 1.05)) ** 1.0 * (0.35 + 0.65 * t); y = 420 - 900 * t
        o = at(math.cos(a), 0, math.sin(a)); g = W.unit(at(-math.sin(a), -0.12, math.cos(a))); p = o * r + Y * y
        if not 500 < np.linalg.norm(p) < 1110:
            continue
        trill = (i // 9) % 3; h = [0, 20, -16][trill] * (1 if i % 2 else -1); big = 1 + 0.5 * (trill == 1); w.part = "note"
        w.plate(p + Y * h, o, g, (34 * big, 20, 30), W.BLUE if trill == 0 else SONG)
        if trill == 1 and i % 3 == 0:
            for k in range(1, 4):
                w.part = "grace"
                w.plate(p + Y * (h + 30 * k), o, Y, (13, 18, 25), W.BLUE if k == 3 else SONG)


def field(w):
    for q in range(330):                                                   # barley, and it is all its own
        a = q * W.GOLDEN; r = 250 + 660 * ((q * 0.7549) % 1) ** 0.8; x, z = r * math.cos(a), r * math.sin(a); p = at(x, -800 + 20 * math.sin(3 * a), z); L = 3 + q % 4; e = W.unit(at(0.25 + 0.12 * math.sin(q), 1, 0.15 * math.cos(q * 2)))
        if math.hypot(x - 150, z - 420) < 170:
            continue
        Q = [p + e * 29 * h + at(3.0 * h * h, 0, 0) for h in range(L)]; Q = [v for v in Q if 500 < np.linalg.norm(v) < 1110]
        if len(Q) > 1:
            w.part = "stalk"
            w.rod(Q, 20, 12, 29, lambda h, *_, k=len(Q): W.BLUE if h >= k - 1 else FIELD)
    for i in range(-15, 16):
        for j in range(-15, 16):
            p = at(62 * i, -850, 62 * j)
            if np.linalg.norm(p) < 1115:
                w.part = "soil"
                w.plate(p, Y, X, (56, 9, 56), W.BLUE if j % 4 == 0 else FIELD)
    c = at(150, -790, 420)                                                 # she is on the nest, and has heard it before
    for h in range(3):
        for q in range(16):
            t = (q + 0.5 * (h % 2)) / 16 * math.tau; o = at(math.cos(t), 0, math.sin(t)); w.part = "nest"
            w.plate(hold(c + o * (108 + 14 * h) + Y * 25 * h, 474, 1130), W.unit(o - Y * 0.4), Y, (43, 22, 27), W.BLUE if (q + h) % 4 == 0 else SONG)
    f = W.unit(at(0.7, 0.05, 0.7)); s = np.cross(Y, f); w.part = "hen"
    ball(w, c + Y * 72, (s, Y, f), (78, 66, 112), 96, (30, 21, 30), lambda i, d: W.BLUE if i % 4 == 0 else LARK)
    ball(w, c + Y * 134 + f * 96, (s, Y, f), (46, 46, 50), 36, (26, 20, 26), lambda i, d: LARK)
    for i in range(3):
        w.plate(hold(c + Y * 132 + f * (154 + 19 * i), 474, 1130), Y, f, (24 - 6 * i, 24, 20), SONG)


def build(w):
    lark(w)
    song(w)
    field(w)
    B.first(w, "eye", "bill", "crest", "head", "body", "wing", "tail", "hen", "nest", "note", "grace", "stalk", "soil")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "lark": {"pos": at(-460, 760, 860).tolist(), "target": at(0, 800, 150).tolist(), "fov": 84},
    "nest": {"pos": at(420, -520, 980).tolist(), "target": at(150, -740, 420).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Hobby", "Time"), ("Ladybird", "Charge"), ("Mouse", "Space"))]
HIVES = []
