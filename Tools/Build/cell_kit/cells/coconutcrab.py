"""A coconut crab that has gone up a palm tree and got the coconut, which is the core.

It is a hermit crab that got too big for shells. It says so itself.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "coconutcrab"
SEED = 1230
NAME = "It Is Not Sharing That"
DESCRIPTION = "It is as wide across as a car door and it lives on land and climbs trees. It started life in a borrowed shell like any other hermit crab, and then it grew out of that one and out of the next one, and in the end it was bigger than anything that anybody had left lying about, and it had to manage without. It can open a coconut with its hands. It takes the husk off first, one string at a time, and it is in no hurry. Come up the trunk, round the core, under the strings, between the claws, and out over its back into the leaves."
PARTS = {"nucleus": "Donotdisturb", "membrane": "Templesteps", "cytoplasm": ("Rockpool", "fountain"), "sky": "Parasols"}
ORIGIN = {
    "maker": "a living coconut crab in a palm tree",
    "today": "a creature needs a shell to live in",
    "needs": "a creature that has grown out of every house there is",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PALM, HUSK, CRAB = W.TEAMS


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


def limb(w, pts, r0, r1, part, pane=36, thick=24):
    Q = curve(pts, 478, 1090, 32)
    skin(w, B.Body(B.path(Q), [(0, r0), (0.6, (r0 + r1) / 2 * 1.15), (1, r1)], [(0, r0), (0.6, (r0 + r1) / 2 * 1.15), (1, r1)], back=Y), len(Q), pane, thick, lambda s, f, i, q: (part, W.BLUE if i % 5 == 4 else CRAB))
    return Q


def crab(w):
    c = at(0, 690, -40); rad = (250, 170, 300); w.part = "crab"
    ball(w, c, (X, Y, Z), rad, 430, (44, 24, 44), lambda q, d: W.BLUE if abs(abs(d[0]) - 0.45) < 0.05 or q % 13 == 0 else CRAB, keep=lambda d: 478 < np.linalg.norm(c + X * d[0] * 250 + Y * d[1] * 170 + Z * d[2] * 300) < 1112)
    T = curve([at(0, 720, -330), at(0, 640, -560), at(0, 440, -720), at(0, 190, -740)], 500, 1090, 40)   # the round soft end, which it used to keep in the shell
    skin(w, B.Body(B.path(T), [(0, 190), (0.4, 230), (0.8, 180), (1, 70)], [(0, 150), (0.4, 200), (0.8, 160), (1, 60)], back=Y), len(T), 46, 24, lambda s, f, i, q: ("tail", W.BLUE if i % 3 == 2 else CRAB))
    for m in (-1, 1):
        b = at(m * 74, 730, 260); w.part = "stalk"
        w.rod([b + at(m * 14, 18, 30) * j for j in range(4)], 34, 32, 34, CRAB)
        w.part = "eye"
        ball(w, b + at(m * 64, 84, 150), (X, Y, Z), (50, 50, 50), 30, (30, 26, 30), lambda q, d: W.BLUE if d[2] > 0.35 else HUSK)
        for j in range(12):                                                # long feelers
            w.part = "feeler"
            w.plate(hold(at(m * (40 + 34 * j), 800 + 34 * j - 2.6 * j * j, 280 + 10 * j), 480, 1130), Z, W.unit(at(1, m * (1.0 - 0.15 * j), 0)), (17, 18, 34), W.BLUE if j % 3 == 2 else HUSK)
        big = 1.0 if m > 0 else 0.80                                       # one claw is always the bigger
        Q = limb(w, [at(m * 210, 680, 160), at(m * 470, 650, 260), at(m * 640, 400, 420), at(m * 600, 170, 560)], 70 * big, 74 * big, "arm")
        e = Q[-1]; g = W.unit(at(-m * 0.55, -0.62, 0.42)); u = W.unit(np.cross(g, Z)) * -m; s_ = np.cross(g, u)
        for v in (-1, 1):
            for j in range(7):
                t = j / 6; w.part = "claw"
                w.plate(hold(e + g * (46 + 47 * j) * big + u * v * (80 + 52 * math.sin(math.pi * t) - 74 * t * t) * big, 474, 1130), u, g, ((150 - 104 * t) * big, (88 - 52 * t) * big, 43 * big), W.BLUE if j == 6 else CRAB)
        for k, (z, x1, y1, z1, x2, y2, z2) in enumerate(((60, 640, 560, 60, 640, -40, 180), (-60, 660, 520, -180, 610, -180, -160), (-180, 560, 480, -420, 420, -160, -460))):
            limb(w, [at(m * 220, 670, z), at(m * x1 * 0.86, y1 + 110, z1), at(m * x1, y1 * 0.45, (z1 + z2) / 2), at(m * x2 * 0.86, y2 - 90, z2)], 58, 20, "leg", 32, 24)


def husk(w):
    """What is left of the outside of the coconut, coming off in strings."""
    for q in range(26):
        a = q / 26 * math.tau; o = at(math.sin(a), 0, math.cos(a)); L = 0.7 + 0.5 * ((q * 0.7549) % 1)
        d0 = W.unit(o * 0.80 - Y * 0.60)
        Q = curve([-Y * 500 + o * 90, d0 * 505, (o * 0.98 - Y * 0.16) * (560 + 60 * L), o * (660 + 190 * L) - Y * (120 + 60 * L), o * (720 + 260 * L) - Y * (330 + 170 * L)], 478, 1112, 36); w.part = "string"
        w.rod(Q, 54, 20, 33, lambda j, *_: W.BLUE if j % 6 == 5 else HUSK, normal=o, taper=lambda t: 1.15 - 0.7 * t)


def palm(w):
    P = curve([at(140, -1060, -160), at(80, -820, -90), at(20, -640, -30), at(0, -500, 0)], 490, 1090, 36)
    skin(w, B.Body(B.path(P), [(0, 170), (0.7, 120), (1, 150)], [(0, 170), (0.7, 120), (1, 150)], back=Z), len(P), 44, 28, lambda s, f, i, q: ("trunk", W.BLUE if i % 3 == 2 else HUSK))
    for q in range(11):                                                    # leaves, all round behind
        a = 0.95 + (math.tau - 1.9) * q / 10; o = at(math.sin(a), 0, math.cos(a)); up = 0.55 + 0.35 * (q % 2)
        Q = curve([o * 330 - Y * 520, o * 650 - Y * (260 - 120 * up), o * 860 + Y * (120 + 330 * up), o * 930 + Y * (60 + 300 * up), o * 1010 - Y * (120 - 200 * up)], 520, 1095, 40)
        s_ = np.cross(Y, o)
        for j, (b, c_) in enumerate(zip(Q, Q[1:])):
            g = W.unit(c_ - b); n = W.unit(np.cross(s_, g)); w.part = "rib"
            w.plate((b + c_) / 2, n, g, (22, 26, 38), W.BLUE)
            if j < 5:
                continue
            L = 190 * math.sin(math.pi * (j - 3) / (len(Q) - 1)) ** 0.7
            for m in (-1, 1):
                d = W.unit(s_ * m * 0.86 + g * 0.45 - n * 0.22 * np.sign(n @ Y))
                for r in range(max(1, int(L / 48))):
                    p = b + d * (32 + 48 * r)
                    if 490 < np.linalg.norm(p) < 1126:
                        w.part = "leaf"
                        w.plate(p, W.unit(np.cross(d, g)), d, (27, 17, 45), PALM)


def build(w):
    crab(w)
    husk(w)
    palm(w)
    B.first(w, "eye", "claw", "stalk", "feeler", "arm", "crab", "leg", "tail", "string", "trunk", "rib", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, 720, 1080).tolist(), "target": at(0, 640, 220).tolist(), "fov": 90},
    "strings": {"pos": at(520, -620, 860).tolist(), "target": at(0, -120, 0).tolist(), "fov": 108},
    "behind": {"pos": at(-760, 500, -800).tolist(), "target": at(0, 260, -100).tolist(), "fov": 110},
}
FLORA = [
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bromeliad", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("CoconutCrab", "Mass"), ("Tern", "Charge"), ("Gecko", "Time"), ("Fregata", "Space"))]
HIVES = []
