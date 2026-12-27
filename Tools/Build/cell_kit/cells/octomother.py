"""An octopus mother in her den, with her arms round the core and her eggs hung up in strings behind it.

There are about fifty thousand. She has not eaten since she laid them.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "octomother"
SEED = 1202
NAME = "She Will Not Be Going Out Again"
DESCRIPTION = "She found a hole, and pulled the stones in after her, and hung them up one string at a time, like wisteria. That was in the spring. Since then she has blown clean water over them, and stroked them, and pushed away everybody who came to the door, and she has not once gone out for dinner. If you go near enough you can see that there are eyes in them now. It will be this week. Come in at the door, along an arm, round behind the core between the strings, and up past her eye, and do not knock anything."
PARTS = {"nucleus": "Krakenship", "membrane": "Seabed", "cytoplasm": ("Hatchery", "beads"), "sky": "Kelpbeds"}
ORIGIN = {
    "maker": "a living octopus and the eggs she is minding",
    "today": "a creature looks after itself first",
    "needs": "a creature that stays in, for as long as it takes",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DEN, EGG, OCTOPUS = W.TEAMS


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


def mother(w):
    c = at(0, 700, 200)
    w.part = "mantle"
    ball(w, c + at(130, 110, -260), (X, Y, Z), (340, 230, 300), 330, (54, 22, 54), lambda q, d: W.BLUE if q % 9 == 0 else OCTOPUS, keep=lambda d: np.linalg.norm(c + at(130 + d[0] * 340, 110 + d[1] * 230, -260 + d[2] * 300)) < 1120)
    w.part = "head"
    ball(w, c + at(0, -40, 130), (X, Y, Z), (265, 185, 200), 240, (44, 22, 44), lambda q, d: W.BLUE if q % 9 == 0 else OCTOPUS)
    for m in (-1, 1):
        n_ = W.unit(at(m * 0.45, 0.10, 0.88)); e = c + at(m * 172, 10, 325)
        u = W.unit(np.cross(n_, Y)); v = np.cross(n_, u)
        w.part = "eye"
        for q in range(12):
            a = q / 12 * math.tau; o = u * math.cos(a) + v * math.sin(a)
            w.plate(hold(e + o * 92, 480, 1134), n_, o, (44, 32, 44), DEN)
        w.plate(hold(e + n_ * 14, 480, 1134), n_, u, (128, 28, 46), W.BLUE)
    arms = (
        [at(-250, 600, 260), at(-450, 450, 400), at(-560, 130, 420), at(-480, -230, 420), at(-190, -500, 450), at(180, -560, 430), at(420, -430, 390), at(470, -260, 330)],
        [at(250, 600, 260), at(430, 460, 400), at(560, 260, 430), at(600, -80, 370), at(520, -340, 230), at(360, -560, 60), at(120, -650, -40), at(-60, -600, -30)],
        [at(-300, 670, 170), at(-620, 560, 260), at(-830, 280, 260), at(-850, -80, 230), at(-720, -400, 260), at(-540, -620, 400), at(-420, -700, 580), at(-240, -740, 640)],
        [at(300, 670, 170), at(500, 620, 280), at(790, 390, 300), at(860, 40, 320), at(780, -300, 380), at(610, -560, 460), at(420, -680, 560), at(470, -600, 690)],
        [at(-280, 700, 60), at(-640, 640, -60), at(-860, 380, -120), at(-900, 40, -140), at(-780, -280, -60), at(-740, -500, 60)],
        [at(230, 720, 40), at(620, 640, -60), at(870, 340, -80), at(900, 0, -60), at(820, -340, 20), at(700, -560, 80)])
    for a, T in enumerate(arms):
        P = curve(T, 512, 1070, 31); n = len(P)
        r = [(0, 92), (0.35, 62), (0.75, 38), (1, 12)]
        b = B.Body(B.path(P), r, r, back=W.unit(at(0, 0.1, 1)))
        skin(w, b, n, 36, 21, lambda s, f, i, q: ("arm", W.BLUE if i % 5 == 4 else OCTOPUS))
        for i in range(3, n - 2, 2):                                       # suckers, on the side toward the core
            g = W.unit(P[i + 1] - P[i - 1]); o = -P[i] / np.linalg.norm(P[i]); o = W.unit(o - g * (o @ g)); s_ = np.cross(g, o)
            rr = 92 - 80 * i / n
            for m in (-1, 1):
                w.part = "sucker"
                w.plate(hold(P[i] + o * (rr + 12) + s_ * m * rr * 0.45, 474, 1130), W.unit(o + s_ * m * 0.4), g, (rr * 0.5 + 12, 22, rr * 0.5 + 12), DEN)


def eggs(w):
    """Strings of eggs from the roof, all round the back of the core."""
    k = 0
    for ring, (R, m, lo, hi) in enumerate(((600, 11, 0, 1.25), (790, 17, 0, 1.75), (970, 21, 0, 1.95))):
        for q in range(m):
            a = -hi + 2 * hi * (q + 0.5) / m
            d = at(math.sin(a), 0, -math.cos(a))
            x = d * R
            top = math.sqrt(max(0, 1040 ** 2 - R * R)) if R > 700 else 620
            L = int(8 + 7 * ((k * 0.7549) % 1) + (3 if ring else 0)); k += 1
            for j in range(L):
                p = x + Y * (top - 40 - 62 * j) + d * 14 * math.sin(j * 0.7 + q)
                if not 490 < np.linalg.norm(p) < 1100 or p @ Y < -820:
                    continue
                w.part = "egg"
                b_ = j * 2.4
                for e in range(3):                                         # three to a place, like grapes
                    o = at(math.cos(b_ + e * 2.094), -0.35, math.sin(b_ + e * 2.094))
                    w.plate(p + o * 24, W.unit(o), Y, (30, 24, 46), W.BLUE if (j + e) % 6 == 0 else EGG)


def den(w):
    for q, d in enumerate(W.fibonacci(620)):                               # the stones she pulled in after her
        if d @ Y > -0.74 and not (d @ Y > 0.93):
            continue
        s = 0.7 + 0.6 * ((q * 0.7549) % 1)
        o = W.unit(-d + at(math.sin(q), 0, math.cos(q * 1.3)) * 0.35)
        w.part = "stone"
        w.plate(d * 1080, o, W.unit(np.cross(o, X)), (112 * s, 62, 96 * s), W.BLUE if q % 7 == 0 else DEN)


def build(w):
    mother(w)
    eggs(w)
    den(w)
    B.first(w, "eye", "head", "sucker", "arm", "mantle", "egg", "stone")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-240, 560, 1080).tolist(), "target": at(-80, 740, 260).tolist(), "fov": 100},
    "eggs": {"pos": at(420, -40, -560).tolist(), "target": at(-500, 120, -560).tolist(), "fov": 112},
    "under": {"pos": at(-200, -640, 860).tolist(), "target": at(0, 40, 0).tolist(), "fov": 114},
}
FLORA = [
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaFan", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeSponge", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Octopus", "Mass"), ("Crab", "Charge"), ("Brittlestar", "Time"), ("Seal", "Space"))]
HIVES = []
