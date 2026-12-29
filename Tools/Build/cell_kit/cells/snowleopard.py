"""A snow leopard lying along a ledge over the core, with its tail hung all the way round.

The tail is nearly as long as the rest of it, and is for balance, and for a scarf.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "snowleopard"
SEED = 1105
NAME = "It Has Been There the Whole Time"
DESCRIPTION = "You have walked past it twice. It is lying along the top of the ledge with its chin out over the edge, and it has let its tail hang down round the core where the warm is. It has been watching you since the bottom of the valley. It is not going to do anything. Fly in under its chin, follow the tail round, and go up between its paws."
PARTS = {"nucleus": "Bendyourknees", "membrane": "Catasleep", "cytoplasm": ("Treeline", "even"), "sky": "Sierra"}
ORIGIN = {
    "maker": "a living snow leopard on its own mountain",
    "today": "a creature is either there or not there",
    "needs": "a creature that nobody sees until it moves, though it was on the map from the start",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
COAT, SPOT, PALE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def polar(keys, n=60):
    """A line round the core from (degrees, distance, depth) keys. 0 degrees is +X, 90 is up."""
    k = np.asarray(keys, float)
    t = np.linspace(0, 1, len(k))
    out = []
    for s in np.linspace(0, 1, n):
        a, r, z = (float(np.interp(s, t, k[:, j])) for j in range(3))
        a = math.radians(a)
        out.append(hold(at(r * math.cos(a), r * math.sin(a), z), 480, 1125))
    out = np.array(out)
    for _ in range(3):
        out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
    return B.path(out, 40)


def body(w, line, wide, tall, n, pane, look, thick=12):
    b = B.Body(line, wide, tall)
    skin(w, b, n, pane, thick, look)
    return b


BACK = polar([(44, 800, 210), (60, 790, 90), (82, 760, -20), (108, 760, -50), (132, 780, -30), (148, 780, 0)])
TAIL = polar([(146, 800, 0), (164, 850, 40), (186, 850, 120), (212, 810, 180), (240, 780, 210), (268, 770, 230), (296, 780, 250), (320, 820, 260), (340, 900, 240)])


def rosette(i, q):
    """A ring of dark round a plain middle, and the rows out of step."""
    r = i // 5
    a, b = i % 5, (q + 2 * (r % 2)) % 4
    if a == 2 and b == 1:
        return W.BLUE
    return SPOT if (a in (1, 3) and b == 1) or (a == 2 and b in (0, 2)) else COAT


def cat(w):
    b = body(w, BACK, [(0, 110), (0.16, 150), (0.45, 138), (0.8, 166), (1, 110)], [(0, 116), (0.16, 156), (0.45, 140), (0.8, 170), (1, 110)], 38, 34,
             lambda s, f, i, q: ("belly", PALE) if abs(f) > 2.2 else ("coat", rosette(i, q)))
    body(w, TAIL, [(0, 92), (0.2, 84), (0.8, 96), (0.95, 84), (1, 40)], [(0, 92), (0.2, 84), (0.8, 96), (0.95, 84), (1, 40)], 72, 38,
         lambda s, f, i, q: ("tail", PALE if abs(f) > 2.5 and i % 6 > 1 else SPOT if i % 6 < 2 or s > 0.94 else W.BLUE if (i + 5 * q) % 13 == 0 else COAT))
    for P, wd in (([at(500, 600, 330), at(330, 470, 520), at(270, 330, 570), at(250, 190, 600)], 74),      # one paw hung over
                  ([at(700, 560, 210), at(830, 420, 330), at(850, 270, 420), at(790, 160, 520)], 74),
                  ([at(-560, 600, 150), at(-560, 560, 380), at(-420, 480, 470), at(-300, 440, 560)], 92)):
        R = W.resample(np.array([hold(p, 520, 1110) for p in B.bezier(P, 40)]), 38)
        bb = B.Body(B.path(R), [(0, wd * 1.25), (0.5, wd * 0.9), (0.85, wd * 0.86), (1, wd * 1.1)], None)
        skin(w, bb, len(R), 37, 12, lambda s, f, i, q: ("leg", SPOT if (i * 2 + q * 3) % 7 == 0 else COAT))
        g = W.unit(R[-1] - R[-3])
        o = W.unit(Z - g * (Z @ g)); s = np.cross(g, o)
        for j in range(4):
            w.part = "toe"
            ball(w, hold(R[-1] + g * 62 + s * (j - 1.5) * 46, 500, 1120), (s, o, g), (27, 36, 38), 15, (25, 32, 25), PALE)


def face(w):
    c = at(500, 620, 440)
    F = W.unit(at(-0.28, -0.34, 1)); U = W.unit(Y - F * (Y @ F)); S_ = np.cross(U, F)
    def fur(q, d):
        if d[1] > 0.25 and d[2] > 0.1:
            return SPOT if math.sin(d[0] * 17) * math.sin(d[1] * 14) > 0.35 else COAT
        return SPOT if q % 7 == 0 else COAT
    w.part = "face"
    ball(w, c, (S_, U, F), (206, 176, 170), 270, (42, 18, 42), fur)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, c + S_ * m * 88 + U * 48 + F * 156, (S_, U, F), (46, 40, 34), 34, (24, 26, 24), lambda q, d: W.BLUE if d[2] > 0.72 else PALE)
        w.part = "muzzle"
        ball(w, c + S_ * m * 46 - U * 58 + F * 178, (S_, U, F), (58, 50, 52), 44, (27, 36, 27), lambda q, d: W.BLUE if q % 9 == 0 else PALE)
        w.part = "ear"
        e = c + S_ * m * 156 + U * 154 - F * 10
        ball(w, e, (S_, U, F), (66, 64, 26), 44, (26, 16, 26), lambda q, d: PALE if d[2] > 0.3 else SPOT)
        for j in range(4):
            d = W.unit(S_ * m + U * (0.22 - 0.22 * j) + F * 0.35)
            r = c + S_ * m * 92 - U * (44 + 12 * j) + F * 196
            w.part = "whisker"
            w.rod([hold(r + d * q, 480, 1138) for q in np.arange(24, 170, 42)], 13, 12, 40, W.BLUE, normal=F)
    w.part = "nose"
    ball(w, c - U * 14 + F * 232, (S_, U, F), (32, 24, 22), 14, (22, 15, 22), SPOT)
    w.part = "chin"
    ball(w, c - U * 120 + F * 140, (S_, U, F), (62, 40, 46), 30, (27, 36, 27), PALE)


def ledge(w):
    for i in range(46):
        a = math.radians(30 + 128 * i / 45)
        for j in range(-5, 9):
            z = 56 * j + 20 * math.sin(i * 1.7)
            r = 548 + 24 * math.sin(i * 0.8 + j) + (18 if (i // 3 + j) % 2 else 0)
            p = at(r * math.cos(a), r * math.sin(a), z)
            if np.linalg.norm(p) < 480 or abs(z - 70) > (190 if z > 70 else 330) - 60 * math.sin(i * 1.1) ** 2:
                continue
            w.part = "ledge"
            w.plate(p, W.unit(at(math.cos(a), math.sin(a), 0.1 * math.sin(j * 2 + i))), Z, (18, 40, 50), W.BLUE if (i * 5 + j * 3) % 11 == 0 else SPOT)


def build(w):
    face(w)
    cat(w)
    ledge(w)
    B.first(w, "nose", "eye", "whisker", "muzzle", "ear", "chin", "face", "toe", "leg", "coat", "belly", "tail", "ledge")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(200, 380, 1100).tolist(), "target": at(460, 560, 400).tolist(), "fov": 88},
    "tail": {"pos": at(-820, -420, 860).tolist(), "target": at(-200, 0, 0).tolist(), "fov": 112},
    "under": {"pos": at(700, -420, 820).tolist(), "target": at(150, 240, 60).tolist(), "fov": 112},
}
FLORA = [
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Snowflake", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
    {"species": "Edelweiss", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Leopard", "Mass"), ("Midge", "Time"), ("Dragonfly", "Space"), ("Beetle", "Charge"))]
HIVES = []
