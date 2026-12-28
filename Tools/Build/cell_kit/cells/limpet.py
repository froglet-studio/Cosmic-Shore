"""A limpet, seen from the side that nobody sees, which is the side the rock has.

It goes out to eat when the tide is in, and is home again before the tide is out, and fits.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "limpet"
SEED = 1119
NAME = "It Always Comes Back to the Same Place"
DESCRIPTION = "There is a mark on the rock that is exactly its shape, because it made it. When the water comes up it goes off for its dinner, scraping, and when the water goes down it comes back along its own track and turns round until it fits. The core is the foot it holds on with, and nothing will shift it. Go in under the edge where it has been lifted a little, fly round between the foot and the roof, and look out for the feelers."
PARTS = {"nucleus": "Hermitcrab", "membrane": "Hundredstrokes", "cytoplasm": ("Eelgrass", "even"), "sky": "Highwatermark"}
ORIGIN = {
    "maker": "a living limpet under a wave, just before it clamps down",
    "today": "a creature stays wherever it stops",
    "needs": "a creature that goes out with the tide and comes home to one place, and wears the ground there to its own shape",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FLESH, WEED, SHELL = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


A = W.unit(at(-0.50, 0.26, 0.82))                                         # out of the open side of the shell
U = W.unit(Y - A * (Y @ A))
S_ = np.cross(U, A)
RIBS = 26


def cone(a, t):
    """The roof. t is 0 at the lip and 1 at the point, which is not quite in the middle."""
    r = (1 - t) ** 0.86
    rib = 1 + 0.035 * math.cos(RIBS * a) * (1 - t)
    return A * (250 - 1300 * t) + U * (150 * t) + (S_ * math.cos(a) * 1010 + U * math.sin(a) * 880) * r * rib


def shell(w):
    rows = 19
    for i in range(rows):
        t = (i + 0.3) / rows * 0.94
        n = RIBS * (3 if t < 0.35 else 2 if t < 0.7 else 1)
        for q in range(n):
            a = q / n * math.tau
            p = cone(a, t)
            g = W.unit(cone(a, t + 0.02) - p)
            c = W.unit(cone(a + 0.02, t) - cone(a - 0.02, t))
            wide = np.linalg.norm(cone(a + math.pi / n, t) - cone(a - math.pi / n, t))
            w.part = "shell"
            w.plate(hold(p, 478, 1130), np.cross(c, g), g, (wide * 0.84, 10, np.linalg.norm(cone(a, t + 0.94 / rows) - p) * 0.84), W.BLUE if i in (3, 8, 13) else SHELL)
    for k in range(RIBS):                                                  # the ribs stick out past the lip
        a = k / RIBS * math.tau
        w.part = "rib"
        w.rod([hold(cone(a, t) * 1.055, 520, 1138) for t in np.linspace(-0.03, 0.72, 15)], 30, 16, 48, SHELL if k % 2 else W.BLUE, normal=W.unit(cone(a, 0.2)), taper=lambda t: 1.3 - 0.8 * t)


def foot(w):
    for j, (r, h, d) in enumerate(((470, 150, 60), (520, 90, 62), (566, 20, 62), (596, -60, 62), (604, -145, 62), (590, -230, 60))):
        n = int(math.tau * r / 62)
        for q in range(n):
            a = (q + 0.5 * (j % 2)) / n * math.tau
            o = S_ * math.cos(a) * 1.04 + U * math.sin(a) * 0.98
            wave = 12 * math.sin(7 * a + j)
            p = A * (h + wave) + o * r
            w.part = "foot"
            w.plate(hold(p, 480, 1130), W.unit(o + A * (0.9 - 0.25 * j)), W.unit(A - o * (0.9 - 0.25 * j)), (54, 26, d), W.BLUE if q % 9 == 4 else FLESH)


def face(w):
    h = A * 190 - U * 690 + S_ * 40
    F = W.unit(-U * 0.86 + A * 0.5)
    V = W.unit(A - F * (A @ F))
    w.part = "head"
    ball(w, h, (S_, V, F), (168, 124, 150), 130, (48, 28, 48), lambda q, d: W.BLUE if q % 13 == 0 else FLESH)
    for j in range(9):
        a = j / 9 * math.tau
        w.part = "mouth"
        w.plate(hold(h + F * 150 + S_ * 76 * math.cos(a) + V * 60 * math.sin(a), 480, 1138), F, S_ * -math.sin(a) + V * math.cos(a), (30, 30, 46), WEED)
    for m in (-1, 1):
        e = h + S_ * m * 118 + V * 104 + F * 44
        w.part = "eye"
        ball(w, e, (S_, V, F), (50, 50, 50), 24, (30, 20, 30), WEED)
        P = [h + S_ * m * 100 + F * 30, h + S_ * m * 260 + F * 60 + A * 90, h + S_ * m * 370 + F * 60 + A * 250, h + S_ * m * 300 - U * 40 + A * 400]
        w.part = "feeler"
        w.rod(W.resample(np.array([hold(p, 490, 1125) for p in B.bezier(P, 40)]), 32), 54, 46, 31, FLESH, normal=A, taper=lambda t: 1.4 - 0.9 * t)


def fringe(w):
    for k in range(52):
        a = (k + 0.5) / 52 * math.tau
        if abs(math.remainder(a - 1.5 * math.pi, math.tau)) < 0.42:
            continue
        r = cone(a, 0.07) * 0.93
        inn = -W.unit(S_ * math.cos(a) + U * math.sin(a))
        L = 110 + 60 * (k % 3 == 0) + 24 * math.sin(k * 2.4)
        w.part = "fringe"
        w.rod([hold(r + A * (20 + L * s) + inn * L * (0.3 * s + 0.6 * s * s), 500, 1130) for s in np.linspace(0, 1, 6)], 20, 18, 32, FLESH if k % 3 else W.BLUE, normal=A, taper=lambda t: 1.3 - 0.7 * t)


def lodgers(w):
    """Weed on the roof, and three who think it is a rock."""
    for a, t, k in ((1.05, 0.03, 1.0), (1.62, 0.02, 1.3), (2.2, 0.04, 1.05)):
        c = cone(a, t)
        o = W.unit(S_ * math.cos(a) + U * math.sin(a) * 1.1)
        side = np.cross(A, o)
        for j in range(9):
            f = (j - 4) / 4
            P = [c + side * f * 60, c + o * 70 * k + side * f * 150 * k + A * 60, c + o * 60 * k + side * f * 270 * k + A * (230 + 60 * (j % 2)) * k, c + o * 10 + side * (f * 330 + 40 * math.sin(j * 2)) * k + A * (390 - 90 * abs(f)) * k]
            w.part = "weed"
            w.rod(W.resample(np.array([hold(p, 500, 1134) for p in B.bezier(P, 30)]), 42), 46, 44, 40, W.BLUE if j % 4 == 2 else WEED, normal=A, taper=lambda t: 1.2 - 0.6 * t)
    for a, t, k in ((3.35, 0.20, 1.0), (0.1, 0.30, 0.8), (4.0, 0.42, 0.7)):
        c = cone(a, t); o = W.unit(np.cross(W.unit(cone(a + 0.02, t) - cone(a - 0.02, t)), W.unit(cone(a, t + 0.02) - c)))
        s1 = W.unit(np.cross(o, Y)); s2 = np.cross(o, s1)
        for j in range(5):
            for q in range(12):
                b = q / 12 * math.tau
                r = 128 * k * (1 - j / 5.4)
                d = s1 * math.cos(b) + s2 * math.sin(b)
                w.part = "lodger"
                w.plate(hold(c + o * (24 + 34 * j) * k + d * r, 500, 1138), W.unit(d + o * 0.7), W.unit(o - d * 0.7), (r * 0.46, 32, 36 * k), W.BLUE if q % 4 == 0 else WEED)


def build(w):
    foot(w)
    face(w)
    lodgers(w)
    fringe(w)
    shell(w)
    B.first(w, "eye", "mouth", "head", "feeler", "foot", "lodger", "weed", "fringe", "rib", "shell")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(60, -640, 1000).tolist(), "target": at(20, -560, 180).tolist(), "fov": 100},
    "side": {"pos": at(1010, 120, 560).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
    "point": {"pos": at(-560, 520, -860).tolist(), "target": at(0, 60, -300).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Halimeda", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Starfish", "Charge"), ("Copepod", "Time"), ("Minnow", "Space"))]
HIVES = []
