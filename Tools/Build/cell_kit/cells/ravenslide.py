"""A raven on its back, sliding down a white roof with its feet in the air, and the core in its feet.

It's going to go back up and do it again.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "ravenslide"
SEED = 1381
NAME = "It Is Going Back Up for Another Go"
DESCRIPTION = "There's snow on the church in a town in the far north, and there's a raven at the top. It looks about. It sits down, and leans back, and lets go, and it comes all the way down on its shoulders with its feet up. Then it flies round to the top. Somebody has worked out that it isn't cleaning anything, and it isn't looking for anything, and there's nothing to eat at the bottom. They do it when it's sunny. They do it with a jam jar lid sometimes. There was one that did it lying on its front, with its wings held out, and one that rolled. There's another raven at the edge who's been watching with his head on one side. He's far too old for that sort of thing. He's moving round towards the steps."
SUBJECT = "A raven playing, sliding down a snowy roof on its back."
PARTS = {"nucleus": "Cauldron", "membrane": "Kites", "cytoplasm": ("Snowday", "streams"), "sky": "Backwards"}
ORIGIN = {
    "maker": "living ravens, and a steep place with snow on it",
    "today": "a creature that does a thing because it's nice",
    "needs": "a slope that something goes down on purpose",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CLAW, SNOW, RAVEN = W.TEAMS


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


def raven(w):
    """On its back along the bottom, head to your right, tail behind, both feet up round the core."""
    P = curve([at(660, -330, 60), at(420, -590, 80), at(60, -700, 90), at(-320, -660, 100), at(-560, -520, 110)], 590, 980, 26); n = len(P); W_ = [(0, 62), (0.25, 158), (0.6, 186), (0.9, 126), (1, 108)]
    b = B.Body(B.path(P), W_, W_, back=-Y); skin(w, b, n, 38, 12, lambda t, f, i, q: ("raven", W.BLUE if i % 7 == 6 else RAVEN))
    c = at(-690, -380, 150); f = W.unit(at(-0.30, 0.90, 0.34)); s = W.unit(np.cross(Z, f)); u = np.cross(f, s); w.part = "head"
    ball(w, c, (s, u, f), (126, 122, 134), 135, (33, 18, 33), lambda i, d: W.BLUE if i % 11 == 0 else RAVEN)
    for g_, L in ((0.16, 8), (-0.26, 7)):                                  # a very big bill, and it's open
        w.part = "bill"; w.rod([hold(c + W.unit(f + s * g_) * (134 + 24 * i) + s * g_ * 60, 474, 1140) for i in range(L)], 48, 48, 23, lambda i, *_, L=L: W.BLUE if i == L - 1 else CLAW, taper=lambda t: 1.25 - 0.8 * t)
    e = c + W.unit(Z * 0.95 + f * 0.3) * 126; w.part = "eye"
    for r, z, C in ((0, 30, W.BLUE), (29, 18, CLAW), (54, 2, CLAW)):
        k = max(1, int(math.tau * r / 28))
        for q in range(k):
            t = q / k * math.tau; w.plate(hold(e + (X * math.cos(t) + Y * math.sin(t)) * r + Z * z, 474, 1140), Z, X, (26, 24, 26), C)
    for j in range(8):                                                     # a shaggy beard
        q0 = P[-2] + at(-40 + 13 * j, 60 + 14 * j, 110); w.part = "beard"; w.rod([hold(q0 + W.unit(at(0.5, 0.75, 0.35)) * 22 * i, 474, 1130) for i in range(4)], 20, 15, 21, lambda i, *_: W.BLUE if i == 3 else RAVEN)
    for m, K in ((1, [at(300, -560, 240), at(620, -250, 260), at(560, 60, 250), at(500, 210, 260)]), (-1, [at(20, -600, 250), at(-330, -380, 370), at(-520, -90, 330), at(-490, 130, 320)])):
        Q = curve(K, 560, 1040, 25); w.part = "leg"; w.rod(Q, 74, 70, 24, lambda i, *_, L=len(Q): W.BLUE if i % 5 == 4 else RAVEN if i < L * 0.4 else CLAW, taper=lambda t: 1.35 - 0.75 * t)
        for j in range(-1, 3):                                             # got it
            d = W.unit(at(-m * 0.15 + 0.42 * (j - 0.5), 0.9, 0.2)); w.part = "claw"; w.rod([hold(Q[-1] + d * (30 + 25 * i) - X * m * 5 * i * i * 0.6, 478, 1130) for i in range(6)], 30, 28, 24, lambda i, *_: W.BLUE if i > 4 else CLAW, taper=lambda t: 1.15 - 0.5 * t)
    for m in (-1, 1):                                                      # wings, for the corners
        root = at(-60, -640, 90 + 160 * m); A = [root + at(-6 * i, -7 * i + 0.5 * i * i, m * 25 * i) for i in range(17)]; w.part = "arm"; w.rod([hold(v, 500, 1115) for v in A], 50, 34, 24, lambda i, *_: W.BLUE if i % 5 == 4 else RAVEN)
        for i, v in enumerate(A):
            for h in range(7 + i // 3):
                w.part = "wing"; p = v + at(30 + 27 * h, -2 * h, m * 3 * h * (i / 16))
                if 500 < np.linalg.norm(p) < 1115:
                    w.plate(p, W.unit(Y + X * 0.1), X, (22, 13, 25), W.BLUE if h == 5 else RAVEN)
    for j in range(-4, 5):
        d = W.unit(at(0.78, 0.60, 0.11 * j)); w.part = "tail"; w.rod([hold(P[0] + d * (10 + 26 * i) + Z * 11 * j, 474, 1125) for i in range(11 - abs(j))], 27, 15, 25, lambda i, *_: W.BLUE if i > 8 else RAVEN)


def roof(w):
    """Deep snow, with a groove in it as wide as a raven."""
    for i in range(-15, 16):
        for j in range(-12, 13):
            x, z = 72 * i, 76 * j; dip = 70 * math.exp(-((z - 90) / 190) ** 2); y = -890 + 0.34 * x - dip + 14 * math.sin(i * 0.7 + j); p = at(x, y, z); w.part = "snow"
            if 560 < np.linalg.norm(p) < 1118:
                w.plate(p, W.unit(at(-0.34, 1, 0.3 * (z - 90) / 190 * math.exp(-((z - 90) / 190) ** 2))), X, (65, 15, 69), W.BLUE if abs(z - 90) < 80 and i % 2 else SNOW)
    for q in range(44):                                                    # what's coming off it
        t = q / 44; a = 2.3 + 1.5 * ((q * 0.7549) % 1); p = at(700 + 260 * ((q * 0.5698) % 1), -250 + 560 * math.sin(a) * ((q * 0.7549) % 1), 400 * math.cos(3 * q)); w.part = "spray"
        w.plate(hold(p, 500, 1110), W.unit(at(math.sin(q), math.cos(2 * q), 1)), X, (30, 28, 30), W.BLUE if q % 3 == 0 else SNOW)
    c = at(770, 330, -330)                                                 # and the other one, thinking about it
    w.part = "other"; ball(w, c, (X, Y, Z), (92, 120, 92), 70, (29, 17, 29), lambda i, d: W.BLUE if i % 9 == 0 else CLAW); ball(w, c + at(-50, 150, 30), (X, Y, Z), (62, 60, 62), 34, (27, 17, 27), lambda i, d: W.BLUE if i % 9 == 0 else CLAW)
    w.rod([hold(c + at(-122 - 23 * i, 146 - 5 * i, 44), 474, 1130) for i in range(5)], 32, 30, 22, lambda i, *_: W.BLUE if i == 4 else CLAW, taper=lambda t: 1.2 - 0.8 * t)


def build(w):
    raven(w)
    roof(w)
    B.first(w, "eye", "bill", "claw", "head", "leg", "beard", "raven", "arm", "wing", "tail", "other", "spray", "snow")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-900, -120, 1000).tolist(), "target": at(-660, -300, 160).tolist(), "fov": 78},
    "other": {"pos": at(620, 520, 900).tolist(), "target": at(740, 360, -300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Tern", "Time"), ("Skua", "Charge"), ("Hare", "Space"))]
HIVES = []
