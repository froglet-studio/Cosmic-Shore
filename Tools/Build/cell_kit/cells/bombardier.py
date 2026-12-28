"""A bombardier beetle that has just been sat on, and the core for the bang.

It mixes it itself. It is as hot as a kettle.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bombardier"
SEED = 1102
NAME = "It Did Say Not to Touch"
DESCRIPTION = "It keeps two harmless things in two separate tanks in its tail. When somebody picks it up it lets them both into a third room, and what comes out is boiling, and pops like a cork four hundred times a second. It can aim. The core is the bang. The toad has let go. Fly in along the smoke and go round the end of the beetle, but not too near the end."
PARTS = {"nucleus": "Circuscannon", "membrane": "Beetles", "cytoplasm": ("Fireworks", "streams"), "sky": "Notinthemood"}
ORIGIN = {
    "maker": "a living bombardier beetle and a toad that will know another time",
    "today": "a creature that is caught is eaten",
    "needs": "a creature with a bang in it, that pushes away whatever has hold of it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BEETLE, BANG, TOAD = W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


C = at(-560, 412, 190)
F = W.unit(at(-0.74, 0.58, 0.34))                                          # going away from it, uphill
U = W.unit(at(0.30, 0.42, 0.85) - F * (at(0.30, 0.42, 0.85) @ F))          # and showing his back
S = np.cross(U, F)


def beetle(w):
    def cases(q, d):
        if abs(d[0]) < 0.06 or math.sin(d[0] * 26) > 0.88:
            return W.BLUE
        return BEETLE
    w.part = "cases"
    ball(w, C, (S, U, F), (240, 150, 250), 360, (44, 14, 48), cases, keep=lambda d: d[2] < 0.86)
    w.part = "chest"
    ball(w, C + F * 272, (S, U, F), (150, 100, 90), 90, (36, 18, 36), lambda q, d: W.BLUE if q % 9 == 0 else BANG)
    h = C + F * 366
    w.part = "head"
    ball(w, h, (S, U, F), (86, 66, 66), 54, (30, 18, 30), BANG)
    t = C - F * 236
    for k in range(3):                                                     # the turret, and it turns
        w.part = "turret"
        w.ring(t - F * (4 + 24 * k), F, 74 - 14 * k, 32, 30, 11 - k, W.BLUE if k == 2 else TOAD)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, h + S * m * 70 + U * 40, (S, U, F), (32, 32, 32), 24, (20, 16, 20), TOAD)
        P = [h + F * 50 + S * m * 34, h + F * 120 + S * m * 160 + U * 40, h + F * 60 + S * m * 330 + U * 80]
        w.part = "feeler"
        w.rod(W.resample(np.array([hold(p, 480, 1130) for p in B.bezier(P, 30)]), 36), 24, 22, 32, BANG, normal=U)
        for j, (f, out, back) in enumerate(((290, 330, 170), (60, 420, -60), (-130, 380, -330))):
            r = C + F * f + S * m * 130 - U * 40
            P = [r, r + S * m * out * 0.5 + U * 110 + F * back * 0.4, r + S * m * out + F * back - U * 70, r + S * m * (out + 70) + F * back * 1.25 - U * 130]
            R = W.resample(np.array([hold(p, 480, 1125) for p in B.bezier(P, 40)]), 38)
            b = B.Body(B.path(R), [(0, 38), (0.45, 26), (0.5, 32), (1, 12)], None)
            w.part = "leg"
            skin(w, b, max(6, len(R)), 28, 15, lambda s, f_, i, q: ("leg", W.BLUE if i % 5 == 0 else BEETLE))


def bang(w):
    """It goes the other way from him, all of it, in pops."""
    A = -F
    u = W.unit(np.cross(A, Y)); v = np.cross(A, u)
    for k in range(34):
        a = k * 2.39996
        r = math.sqrt((k + 0.5) / 34)
        th = 0.30 + 1.12 * r
        d = W.unit(A * math.cos(th) + (u * math.cos(a) + v * math.sin(a)) * math.sin(th))
        far = 1075 - 260 * r * r - 90 * (k % 3)
        L = np.arange(452, far, 56)
        for i, R in enumerate(L):
            t = (R - 440) / 640
            w.part = "bang"
            w.plate(d * R, W.unit(np.cross(d, A + u * 0.01)), d, (32 + 62 * t, 16 + 14 * t, 44), W.BLUE if i % 4 == 3 else BANG)
        e = d * (far + 10)                                                 # each one ends in a puff
        w.part = "puff"
        if k % 2 == 0:
            for q in range(7):
                f = q / 7 * math.tau
                o = W.unit(np.cross(d, X + Z * 0.2)); o2 = np.cross(d, o)
                g = W.unit(o * math.cos(f) + o2 * math.sin(f) + d * 0.5)
                w.plate(hold(e + g * 52, 480, 1138), g, W.unit(np.cross(g, d)), (46, 16, 46), BANG if q % 3 else W.BLUE)


def toad(w):
    """He is thinking about it with his tongue."""
    c = at(630, -590, 330)
    G = W.unit(at(-0.52, 0.44, 0.66)); V = W.unit(Y - G * (Y @ G)); H = np.cross(V, G)
    w.part = "toad"
    ball(w, c, (H, V, G), (232, 170, 220), 260, (46, 18, 46), lambda q, d: W.BLUE if q % 11 == 0 else TOAD, keep=lambda d: not (d[2] > 0.55 and abs(d[1] - 0.05) < 0.34))
    for i in range(13):                                                    # a mouth all the way round to the ears
        f = (i - 6) * 0.21
        for s in (1, -1):
            w.part = "lip"
            w.plate(hold(c + H * 226 * math.sin(f) + G * 214 * math.cos(f) + V * (8 + s * (62 - 30 * abs(f / 1.3))), 480, 1138), W.unit(H * math.sin(f) + G * math.cos(f)), W.unit(H * math.cos(f) - G * math.sin(f)), (28, 22, 44), W.BLUE)
    P = [c + G * 200, c + G * 330 - V * 10, c + G * 400 - V * 90 + H * 60, c + G * 360 - V * 230 + H * 110]
    R = W.resample(np.array([hold(p, 470, 1125) for p in B.bezier(P, 30)]), 36)
    for q in (-1, 1):
        w.part = "tongue"
        w.rod([p + H * 24 * q for p in R], 44, 26, 33, BANG, normal=W.unit(G + V))
    for m in (-1, 1):
        e = c + H * m * 146 + V * 150 + G * 90
        w.part = "toad's eye"
        ball(w, e, (H, V, G), (74, 74, 74), 58, (32, 18, 32), lambda q, d: W.BLUE if d[2] > 0.76 else BANG)
        for (a, b_, k) in ((150, 90, 0), (-150, 60, 1)):
            r = c + G * a * 0.5 + H * m * 190 - V * 80
            P = [r, r + H * m * 130 + V * (60 + 60 * k), r + H * m * 170 - V * 100 + G * a * 0.4, r + H * m * 180 - V * 130 + G * (a * 0.4 + 60)]
            RR = W.resample(np.array([hold(p, 480, 1125) for p in B.bezier(P, 30)]), 38)
            bb = B.Body(B.path(RR), [(0, 78), (0.6, 46), (1, 34)], None)
            skin(w, bb, max(5, len(RR)), 36, 17, lambda s, f, i, q: ("toad's leg", W.BLUE if i % 4 == 0 else TOAD))
            for j in range(4):
                d = W.unit(G + H * (j - 1.5) * 0.45 - V * 0.2)
                w.part = "toad's toe"
                w.rod([hold(RR[-1] + d * q, 480, 1138) for q in (20, 54, 88)], 22, 18, 32, TOAD, normal=V, taper=lambda t: 1.2 - 0.5 * t)


def bark(w):
    """What he was walking up."""
    for i in range(-9, 10):
        for j in range(-11, 9):
            p = C + S * (62 * i) + F * (62 * j + 31 * (i % 2)) - U * (190 + 26 * math.sin(i * 0.9 + 0.3 * j))
            r = np.linalg.norm(p)
            if not 520 < r < 1120 or (p @ F) < 470 or abs(i) > 6 + math.sin(j * 1.3) * 2:
                continue
            w.part = "bark"
            w.plate(p, W.unit(U + S * 0.35 * math.cos(i * 0.9 + 0.3 * j)), F, (54, 20, 56), W.BLUE if (i * 5 + j * 3) % 13 == 0 else TOAD)


def build(w):
    beetle(w)
    toad(w)
    bang(w)
    B.first(w, "eye", "feeler", "head", "turret", "leg", "chest", "cases", "toad's eye", "lip", "tongue", "toad", "toad's toe", "toad's leg", "bang", "puff")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "beetle": {"pos": at(-420, 420, 1010).tolist(), "target": at(-440, 330, 100).tolist(), "fov": 105},
    "toad": {"pos": at(220, -480, 1010).tolist(), "target": at(460, -480, 260).tolist(), "fov": 105},
    "side": {"pos": at(860, 620, 420).tolist(), "target": at(0, 0, 60).tolist(), "fov": 112},
}
FLORA = [
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "NestFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "ReindeerLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Charge"), ("Ant", "Mass"), ("Midge", "Time"), ("Dragonfly", "Space"))]
HIVES = []
