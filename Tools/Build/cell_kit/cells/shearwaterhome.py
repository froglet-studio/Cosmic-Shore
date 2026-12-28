"""A shearwater that has just landed on its front, with its wings up round the core like somebody who's fallen over a chair.

That's its front door, behind it. It overshot.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "shearwaterhome"
SEED = 1557
NAME = "That Went Better Than Last Night"
DESCRIPTION = "It's been to Argentina. It's done six thousand miles, it's slept on the sea, it's come back to the same island and the same field and the same hole, in the pitch dark with no moon, because of the gulls. There's nothing out there that flies better than that. And it can't land. It's not got the legs for it. It comes in over the wall at forty miles an hour and folds up, and there's a thump. And there's another one. They're coming down all over the hill like somebody throwing boots. It sits there a minute. It's got grass on. And there's a noise from under the ground like a cockerel being strangled, and that's his wife, she's been in there on the egg for six days, and she knows his thump. He goes up to the door on his elbows. It's the wrong door. He says sorry to a rabbit."
SUBJECT = "Manx shearwater crash landing at its burrow at night, Puffinus puffinus, Skomer, migration to Argentina"
PARTS = {"nucleus": "Heathasgonein", "membrane": "Airport", "cytoplasm": ("Feather", "even"), "sky": "Starfield"}
ORIGIN = {
    "maker": "living shearwaters, and a hill with holes in",
    "today": "somebody back from Argentina",
    "needs": "a dark hillside on Skomer, with no moon",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TURF, UNDER, BIRD = W.TEAMS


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


def bird(w):
    P = curve([at(0, -560, -420), at(0, -640, -200), at(0, -650, 60), at(0, -610, 300)], 620, 760, 20); tube_(w, P, [(0, 80), (0.3, 170), (0.7, 178), (1, 118)], "bird", 33, 14, lambda t, f, i, q: UNDER if math.cos(f) < -0.1 else W.BLUE if i % 7 == 6 else BIRD, Y)
    c = at(0, -560, 440); f = W.unit(at(0.24, 0.10, 0.96)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (126, 116, 130), 230, (30, 15, 30), lambda i, d: W.BLUE if i % 14 == 0 else UNDER if d[1] < -0.1 else BIRD)
    for i in range(9):                                                     # and a hook on the end
        w.part = "bill"; w.plate(c + f * (124 + 19 * i) - u * (20 + (6 * (i - 6) ** 2 if i > 6 else 0)), W.unit(u + f * (0.6 if i > 6 else 0)), f, (54 - 3.4 * i, 42 - 2.6 * i, 18), W.BLUE if i in (2, 8) else UNDER)
    for m in (-1, 1):
        w.part = "tube"; w.rod([c + f * (132 + 18 * i) + u * 14 + s * m * 13 for i in range(3)], 16, 18, 18, W.BLUE); o = W.unit(s * m * 0.80 + u * 0.32 + f * 0.50); w.part = "eye"; w.plate(c + o * 132, o, u, (42, 22, 42), UNDER); w.plate(c + o * 154, o, u, (22, 17, 22), W.BLUE)
        J = curve([at(120 * m, -640, 40), at(430 * m, -600, 60), at(720 * m, -380, 70), at(850 * m, 0, 60), at(800 * m, 420, 40), at(610 * m, 780, 20)], 640, 1040, 25); L = len(J); w.part = "bone"; w.rod(list(J), 72, 60, 25, lambda i, *_: W.BLUE if i % 7 == 6 else BIRD, taper=lambda t: 1.25 - 0.75 * t)
        for i in range(1, L):                                              # like somebody who's fallen over a chair
            t = i / (L - 1); d = W.unit(J[i] - J[i - 1]); g = W.unit(np.cross(Z, d)); g = g if g @ J[i] < 0 else -g; g = W.unit(g * 0.93 - d * 0.35 * t); n = int(6 - 3.4 * abs(t - 0.45) * 1.3)
            for k in range(1, n + 1):
                v = J[i] + g * 40 * k - Z * (6 + 9 * k); w.part = "wing"
                if 505 < np.linalg.norm(v) < 1110:
                    w.plate(v, W.unit(Z + g * 0.2), g, (23, 13, 36), W.BLUE if k == n else BIRD if k < 3 else UNDER if i % 3 else BIRD)
        w.part = "foot"; F = [at((150 + 30 * i) * m, -700 - 13 * i, -330 - 33 * i) for i in range(6)]
        for j in (-1, 0, 1):
            w.rod([v for v in [F[0] + (F[i] - F[0]) + X * j * 14 * i for i in range(6)] if np.linalg.norm(v) < 1105], 25, 15, 38, lambda i, *_: W.BLUE if i == 5 else UNDER, normal=Y)
    for j in range(-2, 3):
        w.part = "tail"; w.rod([v for v in [at(40 * j * (1 + 0.12 * i), -540 + 5 * i, -450 - 32 * i) for i in range(7)] if np.linalg.norm(v) < 1105], 42, 14, 32, lambda i, *_: W.BLUE if i == 6 else BIRD, normal=Y)


def hill(w):
    holes = [at(-560, -760, 330), at(520, -800, -260), at(-300, -830, -480), at(300, -880, 420)]
    for i in range(460):
        a = i * W.GOLDEN; r = 850 * math.sqrt((i + 0.5) / 460); p = at(r * math.cos(a), -860 + 0.13 * r * math.sin(a + 2) + 12 * math.sin(5 * a), r * math.sin(a)); b = 2.2 * a; w.part = "turf"
        if np.linalg.norm(p) < 1100 and all(np.linalg.norm((p - h) * np.array([1, 0.0, 1]) if False else at((p - h) @ X, 0, (p - h) @ Z)) > 86 for h in holes):
            w.plate(p, W.unit(at(0.3 * math.cos(b), 1, 0.3 * math.sin(b))), at(math.cos(b), 0, math.sin(b)), (30, 12, 58), W.BLUE if i % 9 == 0 else TURF)
    for h in holes:                                                        # it's the wrong door
        for i in range(13):
            a = i / 13 * math.tau; w.part = "door"; p = at(h @ X, -838, h @ Z) + at(78 * math.cos(a), 26 * abs(math.sin(a)), 78 * math.sin(a))
            if np.linalg.norm(p) < 1105:
                w.plate(p, W.unit(at(-math.cos(a), 0.7, -math.sin(a))), at(-math.sin(a), 0, math.cos(a)), (40, 18, 34), W.BLUE if i % 3 == 0 else TURF)
    for q in range(5):                                                     # like somebody throwing boots
        a = 1.05 + 0.55 * q; p = ring(a, 950 + 20 * math.sin(3 * q), -160 + 70 * q); d = W.unit(at(0.5 - 0.1 * q, -0.8, 0.3)); s = W.unit(np.cross(d, Z)); w.part = "boot"; w.rod([p + d * 22 * i for i in range(-2, 3)], 44, 36, 22, lambda i, *_: W.BLUE if i == 2 else BIRD)
        for m in (-1, 1):
            w.part = "boot"; w.rod([v for v in [p + s * m * (34 + 26 * i) - d * (8 + 13 * i) for i in range(5)] if np.linalg.norm(v) < 1108], 34, 13, 27, lambda i, *_: BIRD if i < 4 else W.BLUE, taper=lambda t: 1.2 - 0.7 * t)


def build(w):
    bird(w)
    hill(w)
    B.first(w, "eye", "tube", "bill", "head", "bone", "bird", "wing", "foot", "tail", "door", "boot", "turf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(240, -300, 1120).tolist(), "target": at(0, -520, 360).tolist(), "fov": 80},
    "wing": {"pos": at(-920, 320, 620).tolist(), "target": at(-560, 60, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Moth", "Time"), ("Gull", "Charge"), ("Rootvole", "Space"))]
HIVES = []
