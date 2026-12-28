"""An aardvark digging, with the core between its front feet and most of the hill coming out behind.

Ask it something and it will be two metres further down.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "aardvark"
SEED = 1226
NAME = "You Will Have to Speak Up"
DESCRIPTION = "It has a pig's nose and a rabbit's ears and a kangaroo's tail, and it is not related to any of them, or to anybody. It is all that is left of its family. What it is for is digging. Four men with spades were raced against one once, and it had gone. Its ears fold down so that the sand does not get in, and its nose shuts. Come in down the slope, round the core, along the long face to the ears, and out at the back, through the sand, which is still going up."
PARTS = {"nucleus": "Hislipsmoved", "membrane": "Plains", "cytoplasm": ("Digging", "streams"), "sky": "Sentries"}
ORIGIN = {
    "maker": "a living aardvark on a night plain",
    "today": "a creature goes round a hill",
    "needs": "a creature that goes through whatever is in front of it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HILL, CLAW, HIDE = W.TEAMS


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


def beast(w):
    P = curve([at(-770, 40, -60), at(-660, 420, -60), at(-380, 700, -40), at(0, 800, 0), at(300, 760, 90), at(480, 640, 200)], 480, 1050, 40)
    r = [(0, 110), (0.22, 215), (0.45, 240), (0.7, 190), (1, 130)]
    skin(w, B.Body(B.path(P), r, r, back=Y), len(P), 54, 9, lambda s, f, i, q: ("body", W.BLUE if i % 5 == 4 else HIDE))
    T = curve([at(-770, 60, -70), at(-900, -160, -40), at(-930, -400, 60), at(-820, -620, 200)], 560, 1080, 38)
    skin(w, B.Body(B.path(T), [(0, 150), (0.4, 92), (1, 26)], [(0, 150), (0.4, 92), (1, 26)], back=X), len(T), 40, 18, lambda s, f, i, q: ("tail", W.BLUE if i % 4 == 3 else HIDE))
    H = curve([at(470, 660, 200), at(600, 500, 330), at(640, 260, 450), at(600, 20, 560), at(520, -170, 620)], 500, 1060, 34)
    skin(w, B.Body(B.path(H), [(0, 150), (0.25, 176), (0.6, 104), (0.9, 78), (1, 92)], [(0, 150), (0.25, 184), (0.6, 108), (0.9, 78), (1, 92)], back=X), len(H), 36, 34, lambda s, f, i, q: ("head", W.BLUE if i % 5 == 4 else CLAW))
    e = H[-1]; F_ = W.unit(H[-1] - H[-4]); s_ = W.unit(np.cross(F_, X)); w.part = "snout"
    for q in range(14):
        a = q / 14 * math.tau; g = s_ * math.cos(a) + np.cross(F_, s_) * math.sin(a)
        w.plate(hold(e + F_ * 26 + g * 78, 480, 1130), g, F_, (30, 34, 46), HIDE)
    for m in (-1, 1):
        w.plate(hold(e + F_ * 44 + s_ * m * 34, 480, 1130), F_, s_, (38, 24, 44), W.BLUE)
    c = H[int(0.30 * len(H))]; U = W.unit(at(0.55, 0.75, 0)); G = W.unit(np.cross(U, F_)); G = G if G @ Z > 0 else -G
    for m in (-1, 1):
        w.part = "eye"
        w.plate(hold(c + G * m * 170 - F_ * -20, 480, 1130), G, Y, (62, 30, 62), HIDE)
        w.plate(hold(c + G * m * 196 - F_ * -20, 480, 1130), G, Y, (34, 22, 34), W.BLUE)
        b = at(540 + m * 110, 640, 300 - m * 40); g = W.unit(at(0.10 + 0.55 * m, 0.80, 0.10)); n = W.unit(np.cross(g, Y + Z * 0.01)); n = W.unit(at(0.1, 0.0, 1.0) - g * (at(0.1, 0.0, 1.0) @ g)); s2 = np.cross(n, g)
        for j in range(9):                                                 # rabbit's ears
            h = 92 * math.sin(math.pi * (j + 1.2) / 10.5) ** 0.7; p = b + g * (30 + 38 * j)
            for k in (-1, 0, 1):
                if np.linalg.norm(p + s2 * k * h) < 1122:
                    w.part = "ear"
                    w.plate(p + s2 * k * h * 0.72 - n * 13 * (k == 0), W.unit(n - s2 * k * 0.5), g, (h * 0.66, 24, 35), HIDE if k == 0 else CLAW)
    for x, z, knee, foot, r in ((230, 230, at(200, 330, 520), at(60, -300, 640), 92), (330, -230, at(560, 230, -420), at(420, -420, -330), 104), (-520, 170, at(-690, 40, 300), at(-600, -560, 330), 118), (-470, -220, at(-640, 60, -330), at(-470, -600, -330), 128)):
        Q = curve([at(x, 560, z), knee, knee * 0.45 + foot * 0.55 + at(20, 0, 20), foot], 486, 1080, 36)
        skin(w, B.Body(B.path(Q), [(0, r), (0.5, r * 0.72), (1, r * 0.62)], [(0, r), (0.5, r * 0.72), (1, r * 0.62)], back=Z), len(Q), 40, 9, lambda s, f, i, q: ("leg", W.BLUE if i % 5 == 4 else HIDE))
        g0 = W.unit(foot - knee); s3 = W.unit(np.cross(g0, W.unit(foot)))
        for q in range(4):                                                 # and spades on the ends of them
            d = W.unit(g0 + s3 * (0.42 * (q - 1.5)) + X * 0.25)
            for j in range(4):
                w.part = "claw"
                w.plate(hold(foot + d * (30 + 38 * j) + s3 * 34 * (q - 1.5) - Y * 3 * j * j, 478, 1130), W.unit(W.unit(foot)), d, (40 - 7 * j, 30, 35), CLAW)


def hill(w):
    for q, d in enumerate(W.fibonacci(2700)):
        a = math.atan2(d @ X, d @ Z)
        edge = -0.50 + 0.30 * max(0, d @ X) + 0.04 * math.sin(5 * a)
        if d @ Y > edge or (d @ Z > 0.55 and d @ Y > -0.72):
            continue
        k = 1 if (d @ X) > 0.25 else 0                                     # the face it is working on, cut back in steps
        r = 1106 - 40 * k * (int(6 * (d @ Y + 1)) % 2); w.part = "hill"
        w.plate(d * r, -d, W.unit(np.cross(d, X)), (56, 22, 56), W.BLUE if q % 7 == 0 else HILL)
    for k in range(17):                                                    # and where it is all going
        a = -0.9 + 1.8 * k / 16; v = 0.72 + 0.28 * ((k * 0.7549) % 1)
        Q = curve([at(-430, -560, 260 * a), at(-700 * v, -160, 420 * a), at(-900 * v, 300 * v, 700 * a), at(-900 * v, 640 * v, 900 * a * v)], 560, 1110, 44)
        for j, p in enumerate(Q[:-1]):
            if (j + 2 * k) % 3 == 0:
                continue
            w.part = "sand"; z = 20 + 16 * ((j * 0.618 + k * 0.7549) % 1)
            w.plate(p + at(0, 14 * math.sin(5 * j + k), 16 * math.cos(3 * j + 2 * k)), W.unit(p + Z * 90 * math.sin(j)), W.unit(Q[j + 1] - p), (z, z, z), W.BLUE if (j + k) % 9 == 0 else HILL)


def build(w):
    beast(w)
    hill(w)
    B.first(w, "eye", "snout", "claw", "ear", "head", "leg", "body", "tail", "hill", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(300, 560, 1000).tolist(), "target": at(560, 430, 300).tolist(), "fov": 92},
    "paws": {"pos": at(60, -700, 860).tolist(), "target": at(300, -260, 340).tolist(), "fov": 108},
    "behind": {"pos": at(-900, -200, 840).tolist(), "target": at(-300, 240, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "CottonGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Orycteropus", "Mass"), ("Ant", "Charge"), ("Owl", "Time"), ("Fox", "Space"))]
HIVES = []
