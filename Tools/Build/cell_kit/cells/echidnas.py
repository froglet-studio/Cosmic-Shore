"""Seven echidnas in a line, nose to tail, going round the core after the one in front.

It can go on for weeks. When she stops, they all bump into one another.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "echidnas"
SEED = 1114
NAME = "Everybody Is Behind Her"
DESCRIPTION = "In winter she goes for a walk, and somebody falls in behind her, and somebody falls in behind him. There have been eleven of them at once, in a row, all the way across a car park. Nobody pushes, because of the spines. The one at the back is the smallest and has only just found out about it. The core is what they have been going round. Fly along the line against the traffic, or over the top, but not by touching."
PARTS = {"nucleus": "Youmissedabit", "membrane": "Wheat", "cytoplasm": ("Hatchery", "clumps"), "sky": "Howmuchisthebigone"}
ORIGIN = {
    "maker": "living echidnas, in July",
    "today": "creatures of one kind keep apart or flock together",
    "needs": "creatures that make a line behind whoever is in front, and go wherever the line goes",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FUR, TRACK, SPINE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


N_ = W.unit(at(0.10, 0.88, 0.46))                                          # which way is up, on the road they are on
E1 = W.unit(X - N_ * (X @ N_))
E2 = np.cross(E1, N_) if np.cross(E1, N_) @ Z > 0 else -np.cross(E1, N_)


def road(a, r=800.0, up=0.0):
    return (E1 * math.cos(a) + E2 * math.sin(a)) * r + N_ * (up - 160)


def echidna(w, a, s):
    c = road(a, 800, 128 * s)
    F = W.unit(road(a + 0.02) - road(a - 0.02))
    U = N_; S_ = np.cross(U, F)
    w.part = "coat"
    ball(w, c, (S_, U, F), (128 * s, 104 * s, 166 * s), int(120 * s + 24), (41, 9, 41), lambda q, d: W.BLUE if q % 11 == 0 else FUR)
    for q, d in enumerate(W.fibonacci(int(150 * s + 30))):                 # all leaning backwards
        if d[1] < -0.10 or d[2] > 0.50:
            continue
        o = W.unit(S_ * d[0] + U * d[1] + F * (d[2] - 0.55))
        r = c + S_ * d[0] * 128 * s + U * d[1] * 104 * s + F * d[2] * 166 * s
        L = (86 + 26 * math.sin(q * 1.9)) * (0.55 + 0.45 * s)
        for j in range(2):
            w.part = "spine"
            w.plate(hold(r + o * (26 + L * (j + 0.5) / 2), 474, 1138), W.unit(np.cross(o, F) + S_ * 1e-3), o, (25 - 9 * j, 24 - 8 * j, L / 2 * 0.9), W.BLUE if j == 1 and q % 5 == 0 else SPINE)
    h = c + F * 190 * s - U * 14 * s
    w.part = "head"
    ball(w, h, (S_, U, F), (82 * s, 74 * s, 84 * s), int(50 * s + 12), (31, 16, 31), FUR)
    w.part = "beak"                                                        # for ants, and for finding out who that is
    w.rod([h + F * (88 * s + 33 * j) - U * (7 * j + 2 * j * j) for j in range(6)], 34 * s, 32 * s, 32, SPINE, normal=U, taper=lambda t: 1.3 - 0.6 * t)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(h + S_ * m * 74 * s + U * 40 * s + F * 40 * s, W.unit(S_ * m + U * 0.4), F, (36 * s, 26, 36 * s), SPINE)
        for f in (96, -96):
            sw = 26 * math.sin(a * 9 + f)
            r = c + F * f * s + S_ * m * 116 * s
            w.part = "leg"
            w.rod([r - U * (34 * s + 32 * j) + F * sw * j * 0.6 + S_ * m * 10 * j for j in range(int(3 * s + 0.6))], 58 * s, 50 * s, 31, FUR, normal=F)
            for j in range(3):
                w.part = "claw"
                w.plate(r - U * 106 * s + F * (62 * s + sw) + S_ * (m * 22 + (j - 1) * 21 * s), U, F, (13, 13, 46 * s), SPINE)


def track(w):
    n = 116
    for i in range(n):
        a = i / n * math.tau
        for q in range(-3, 4):
            r = 800 + 45 * q + 12 * math.sin(i * 1.3)
            if abs(q) == 3 and math.sin(i * 2.3 + q) < 0.1:
                continue
            w.part = "track"
            w.plate(hold(road(a, r, -8 * abs(q) + 9 * math.sin(i * 0.9 + q)), 470, 1130), N_, W.unit(road(a + 0.01) - road(a)), (41, 15, 39 * r / 800), W.BLUE if (i + 2 * q) % 12 == 0 else TRACK)
    for i in range(60):                                                    # and the ground it is on, hanging down
        a = i / 60 * math.tau
        d = 60 + 90 * abs(math.sin(i * 1.7))
        w.part = "root"
        w.rod([hold(road(a, 800 - 30 * j * 0.6, -50 - 38 * j), 480, 1130) for j in range(int(d / 38) + 2)], 46, 24, 37, TRACK, normal=W.unit(road(a) + N_ * 160), taper=lambda t: 1.2 - 0.7 * t)


def build(w):
    a = 1.05                                                               # she is at the front, on this side
    for k, s in enumerate((1.32, 1.12, 1.06, 1.0, 0.92, 0.84, 0.70)):
        echidna(w, a, s)
        a -= (0.40 * s + 0.40 * (1.12, 1.06, 1.0, 0.92, 0.84, 0.70, 0)[k]) + 0.02
    track(w)
    B.first(w, "eye", "beak", "claw", "head", "spine", "coat", "leg", "track", "root")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "her": {"pos": at(-240, -80, 1130).tolist(), "target": at(260, -300, 560).tolist(), "fov": 92},
    "line": {"pos": at(940, 560, 620).tolist(), "target": at(200, -60, 60).tolist(), "fov": 110},
    "over": {"pos": at(-160, 1080, 300).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Banksia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Echidna", "Mass"), ("Ant", "Charge"), ("Lyrebird", "Time"), ("Kangaroo", "Space"))]
HIVES = []
