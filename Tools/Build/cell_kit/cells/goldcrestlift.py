"""A woodcock coming in over the sea at night with the core under it, and a very small bird sitting on its back.

They're both looking straight ahead. It's not been mentioned.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goldcrestlift"
SEED = 1568
NAME = "Is This the One for Norfolk"
DESCRIPTION = "It weighs the same as a sheet of paper. It's the smallest bird there is, over here, it's got a yellow stripe on its head like a road, and it lives in Norway, and in October it comes to Norfolk. That's four hundred miles of sea. And people used to find them on the beach in the morning, sat in the grass, too tired to move, you could pick them up. And they said, well, it can't have flown that. Look at it. And the woodcock come in on the same wind on the same night, great fat things. So that's how. It gets on in Bergen and it holds on behind the ears. They called it the woodcock pilot. They've looked into it. It doesn't. It flies the whole way by itself, in the dark, with its own two wings, on about what's in a peanut. Nobody liked that as much. So there's one that's got a lift. It's asked if this is the one for Norfolk."
SUBJECT = "goldcrest riding on the back of a woodcock across the North Sea, woodcock pilot folklore, bird migration, Regulus regulus"
PARTS = {"nucleus": "Itwassoupwhenhesetoff", "membrane": "Airport", "cytoplasm": ("Migration", "stairs"), "sky": "Downabitleftabit"}
ORIGIN = {
    "maker": "living woodcock, and somebody very small",
    "today": "somebody who's been up all night",
    "needs": "the North Sea, about twenty miles off Cromer, in October",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, UNDER, BIRD = W.TEAMS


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


def woodcock(w):
    P = curve([at(-430, 600, -60), at(-200, 700, -30), at(80, 730, 0), at(330, 670, 60)], 640, 780, 20); tube_(w, P, [(0, 70), (0.3, 170), (0.7, 176), (1, 110)], "woodcock", 34, 14, lambda t, f, i, q: UNDER if math.cos(f) < -0.45 else W.BLUE if i % 4 == 3 else BIRD, Y)
    c = at(480, 610, 170); f = W.unit(at(0.70, -0.30, 0.64)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (120, 112, 130), 220, (29, 15, 29), lambda i, d: W.BLUE if d[1] > 0.3 and int((d[2] + 1) * 5) % 2 else BIRD)
    w.part = "bill"; w.rod([v for v in [c + f * (126 + 20 * i) - u * 9 * i for i in range(12)] if np.linalg.norm(v) < 1150], 30, 28, 20, lambda i, *_: W.BLUE if i % 5 == 4 else UNDER, taper=lambda t: 1.3 - 0.6 * t)
    for m in (-1, 1):                                                      # behind the ears
        o = W.unit(s * m * 0.88 + u * 0.50 - f * 0.05); w.part = "eye"; w.plate(c + o * 124, o, u, (52, 22, 52), UNDER); w.plate(c + o * 146, o, u, (26, 17, 26), W.BLUE)
    for m, K in ((1, [at(-20, 740, 150), at(-380, 730, 300), at(-740, 470, 330), at(-890, 80, 260)]), (-1, [at(120, 760, -140), at(330, 830, -300), at(600, 660, -420), at(780, 330, -450)])):
        J = curve(K, 640, 980, 25); L = len(J); w.part = "bone"; w.rod(list(J), 66, 56, 25, lambda i, *_: W.BLUE if i % 6 == 5 else BIRD, taper=lambda t: 1.3 - 0.7 * t)
        for i in range(1, L):
            t = i / (L - 1); d = W.unit(J[i] - J[i - 1]); g = W.unit(np.cross(d, W.unit(J[i]))) ; g = g if g @ X < 0 else -g
            if True:
                g = W.unit(np.cross(Z, d)); g = g if g @ J[i] < 0 else -g
            for k in range(1, int(6.6 - 2.2 * t)):
                v = J[i] + g * 39 * k + d * 7 * k * t; w.part = "wing"
                if 500 < np.linalg.norm(v) < 1110:
                    w.plate(v, W.unit(np.cross(g, d)), g, (23, 13, 36), W.BLUE if (k + i // 2) % 4 == 0 else UNDER if k > 4 - 2 * t else BIRD)
    for j in range(-2, 3):
        w.part = "tail"; w.rod([v for v in [at(-460 - 30 * i, 570 - 8 * i, -70 + 26 * j * (1 + 0.2 * i)) for i in range(6)] if np.linalg.norm(v) < 1105], 27, 14, 30, lambda i, *_: W.BLUE if i == 5 else BIRD, normal=Y)


def goldcrest(w):                                                          # it's not been mentioned
    c = at(60, 975, 40); f = W.unit(at(0.72, 0.05, 0.69)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "goldcrest"; ball(w, c, (s, u, f), (56, 54, 68), 90, (22, 14, 22), lambda i, d: UNDER if i % 9 else W.BLUE); h = c + f * 66 + u * 44; w.part = "goldhead"; ball(w, h, (s, u, f), (46, 43, 46), 64, (20, 14, 20), lambda i, d: BIRD if abs(d[0]) < 0.32 and d[1] > 0.1 else UNDER)
    w.part = "goldbill"; w.rod([h + f * (52 + 12 * i) for i in range(2)], 12, 12, 12, W.BLUE); w.part = "goldtail"; w.rod([c - f * (72 + 18 * i) + u * 3 * i for i in range(4)], 28, 13, 18, lambda i, *_: W.BLUE if i == 3 else UNDER, normal=u)
    for m in (-1, 1):
        o = W.unit(s * m * 0.85 + u * 0.2 + f * 0.45); w.part = "goldeye"; w.plate(h + o * 54, o, u, (17, 17, 17), W.BLUE); w.part = "goldfoot"; w.rod([c + s * m * 20 - u * (56 + 13 * i) for i in range(2)], 11, 11, 13, W.BLUE)


def sea(w):
    for k in range(14):
        z = -780 + 116 * k
        for i in range(27):
            x = -1040 + 80 * i; ph = 0.0075 * x + 0.7 * k; h = 52 * math.sin(ph) + 22 * math.sin(2 * ph + k); p = at(x, -650 + h, z); w.part = "sea"
            if 560 < np.linalg.norm(p) < 1098:
                w.plate(p, W.unit(at(-0.45 * math.cos(ph), 1, 0.2 * math.sin(k))), X, (100, 9, 72), W.BLUE if h > 52 else SEA)


def build(w):
    woodcock(w)
    goldcrest(w)
    sea(w)
    B.first(w, "eye", "goldeye", "goldbill", "goldfoot", "goldhead", "goldcrest", "goldtail", "bill", "head", "bone", "woodcock", "wing", "tail", "sea")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(760, 660, 1010).tolist(), "target": at(420, 640, 140).tolist(), "fov": 84},
    "small": {"pos": at(300, 1010, 640).tolist(), "target": at(80, 960, 40).tolist(), "fov": 70},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Mass"), ("Minnow", "Time"), ("Gull", "Charge"), ("Krill", "Space"))]
HIVES = []
