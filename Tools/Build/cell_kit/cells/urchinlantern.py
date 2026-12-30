"""The jaws of a sea urchin from underneath, five of them, shut round the core with their points together.

A philosopher looked at this for a long time and said that it was like a lantern. Everybody else had been looking at the spines.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "urchinlantern"
SEED = 1079
NAME = "Somebody Has to Eat the Rock"
DESCRIPTION = "Turn a sea urchin over and there is a mouth, and in the mouth is a machine with forty bones and sixty muscles in it, for working five teeth. The teeth never stop growing. It is as well, because what it does with them is eat rock. They have closed on the core. Go in between two of the jaws, once round inside, and out where the points meet."
PARTS = {"nucleus": "Jaws", "membrane": "Holdthereins", "cytoplasm": ("Feeding", "layers"), "sky": "Curlytails"}
ORIGIN = {
    "maker": "a living sea urchin, and the hollow in the rock that it has eaten to live in",
    "today": "what is hard stays where it is",
    "needs": "a creature that eats the ground: it leaves a hole just its own size, and lives in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
JAW, SPINE, MUSCLE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


# the whole machine is tipped, so that it is seen from below and to one side
ZZ = W.unit(at(-0.52, -0.42, 0.74))
XX = W.unit(X - ZZ * (X @ ZZ))
YY = np.cross(ZZ, XX)


def lay(x, y, z):
    return XX * x + YY * y + ZZ * z


#        out from the axis, along it, and half the width of the jaw there
JAWLINE = [(840, -560, 300), (800, -360, 270), (715, -120, 225), (600, 130, 170), (440, 390, 108), (250, 610, 56), (105, 760, 22)]


def turn(k, r, z, side=0.0):
    a = math.radians(90 + 72 * k)
    u, v = XX * math.cos(a) + YY * math.sin(a), YY * math.cos(a) - XX * math.sin(a)
    return u * r + v * side + ZZ * z


def jaws(w):
    P = B.bezier([np.array((r, z, h), float) for r, z, h in JAWLINE], 80)
    L = W.resample(np.array([(p[0], p[1], 0.0) for p in P]), 47)
    for k in range(5):
        for i in range(len(L) - 1):
            r, z = L[i][0], L[i][1]
            half = float(np.interp(z, [j[1] for j in JAWLINE], [j[2] for j in JAWLINE]))
            g = W.unit(turn(k, L[i + 1][0], L[i + 1][1]) - turn(k, r, z))
            n = max(2, int(2 * half / 50))
            for q in range(n):
                u = -1 + 2 * (q + 0.5) / n
                p = turn(k, r + 54 * (1 - abs(u)) - 30, z, u * half)       # a keel down the middle of each
                o = W.unit(turn(k, 1, 0) * 0.85 + turn(k, 0, 0.35) + turn(k, 0, 0, 1) * u * 0.7)
                o = W.unit(o - g * (o @ g))
                if not 450 < np.linalg.norm(p) < 1130:
                    continue
                edge = q in (0, n - 1)
                w.part = "edge" if edge else "jaw"
                w.plate(p, o, g, (2 * half / n * 0.90, 34 if edge else 13, 42), W.BLUE if edge and i % 2 else JAW)
        # the tooth runs the whole way down the inside, and comes out at the bottom
        T = [hold(turn(k, r - 78, z), 470, 1130) for r, z, _ in JAWLINE[1:-1]] + [turn(k, 74, 770), turn(k, 46, 880)]
        R = W.resample(np.array(B.bezier(T, 60)), 40)
        w.part = "tooth"
        w.rod(R, 40, 34, 37, SPINE, normal=turn(k, 1, 0), taper=lambda t: 1.15 - 0.45 * t)
        # what pulls it open and what pulls it shut
        for s in (-1, 1):
            for j in range(6):
                a = turn(k, 830 - 14 * j, -500 + 72 * j, s * (285 - 14 * j))
                b_ = turn(k + 0.5 * s, 905 - 6 * j, -430 + 78 * j, -s * 40)
                m = (a + b_) / 2 * 1.05
                w.part = "muscle"
                w.rod(W.resample(np.array([hold(p, 520, 1125) for p in B.bezier([a, m, b_], 20)]), 40), 26, 20, 37, W.BLUE if j == 5 else MUSCLE, normal=W.unit(a))
        for j in range(9):                                                 # a brace across the back, from this one to the next
            t = j / 8
            a0, a1 = turn(k, 800, -600, 250), turn(k - 1, 800, -600, -250)
            w.part = "brace"
            p = a0 + (a1 - a0) * t
            w.plate(hold(p + W.unit(p) * 36 * math.sin(math.pi * t), 500, 1120), W.unit(p), W.unit(a1 - a0), (60, 34, 40), JAW if j % 2 else W.BLUE)


def shell(w):
    """The edge of the hole in the shell, and the forest that stands round it."""
    for row in range(4):
        r, z = 985 + 12 * row, -60 - 105 * row
        n = 50
        for i in range(n):
            a = (i + 0.5 * (row % 2)) / n * math.tau
            p = lay(r * math.cos(a), r * math.sin(a), z)
            p = hold(p, 500, 1122)
            w.part = "shell"
            w.plate(p, W.unit(p), ZZ, (108, 16, 92), W.BLUE if i % 5 == 0 else MUSCLE)
    for i in range(55):
        a = (i + 0.3 * math.sin(i * 2.2)) / 55 * math.tau
        z = 60 + 150 * ((i * 3) % 4)
        lean = 0.35 * math.sin(i * 1.7)
        rr = math.sqrt(max(0, 1112 ** 2 - z * z))
        foot = lay(rr * math.cos(a), rr * math.sin(a), z)
        d = W.unit(-foot * 0.62 / 1112 + ZZ * 0.75 + (XX * -math.sin(a) + YY * math.cos(a)) * lean)
        if foot @ Z > 520:                                                 # not between the pilots and the lantern
            continue
        L = 300 + 110 * math.sin(i * 1.3)
        w.part = "spine"
        w.rod([hold(foot + d * t, 640, 1125) for t in np.arange(16, L, 44)], 30, 26, 41, SPINE if i % 6 else W.BLUE, taper=lambda t: 1.25 - 0.95 * t)


def build(w):
    jaws(w)
    shell(w)
    B.first(w, "tooth", "edge", "jaw", "brace", "muscle", "spine", "shell")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "between": {"pos": at(620, -120, 700).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
    "side": {"pos": at(-1000, 250, 520).tolist(), "target": at(0, 60, 100).tolist(), "fov": 108},
    "behind": {"pos": at(200, 160, -1100).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.0},
    {"species": "Halimeda", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaPen", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Diadem", "Charge"), ("Starfish", "Mass"), ("Brittlestar", "Time"), ("Seal", "Space"))]
HIVES = []
