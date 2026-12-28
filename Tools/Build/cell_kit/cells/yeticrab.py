"""A yeti crab at a hot spring on the bottom of the sea, waving its arms about in the warm, and the core for the warm.

It is blind, and it is not dancing. It is gardening.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "yeticrab"
SEED = 1111
NAME = "It Grows Its Own on Its Arms"
DESCRIPTION = "There is no light down here and nothing to eat, so it grows its own. The fur on its arms is a garden. It holds them over the hot water and waves them slowly from side to side, so that everything on them gets some, and later on it combs them, and that is dinner. The core is the hot water. Fly up between the arms, and go through the fur if you like, as it is only a garden."
PARTS = {"nucleus": "Bendyourknees", "membrane": "Reefwall", "cytoplasm": ("Rockpool", "streams"), "sky": "Geysers"}
ORIGIN = {
    "maker": "a living yeti crab and the vent it cannot go far from",
    "today": "a plant grows on the ground and a creature walks about",
    "needs": "a creature that is somebody else's ground, and carries its garden to where the warm is",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CRAB, ROCK, FUR = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


C = at(0, -650, 380)


def limb(w, P, r0, r1, part, dom, pane=36, thick=16, every=4):
    R = W.resample(np.array([hold(p, 500, 1108) for p in B.bezier(P, 60)]), 38)
    b = B.Body(B.path(R), [(0, r0), (1, r1)], None)
    skin(w, b, max(4, len(R) - 1), pane, thick, lambda s, f, i, q: (part, W.BLUE if i % every == every - 1 else dom))
    return R


def crab(w):
    F = W.unit(at(0, 0.42, 0.90)); U = W.unit(Y - F * (Y @ F)); S_ = np.cross(U, F)
    w.part = "shell"
    ball(w, C, (S_, U, F), (232, 120, 200), 230, (47, 18, 47), lambda q, d: W.BLUE if abs(d[0]) < 0.07 or abs(abs(d[0]) - 0.55) < 0.05 else CRAB)
    for m in (-1, 1):
        w.part = "eye"                                                     # it has the places for them
        ball(w, C + F * 190 + S_ * m * 66 + U * 34, (S_, U, F), (28, 28, 28), 14, (22, 17, 22), W.BLUE)
        P = [C + F * 190 + S_ * m * 40, C + F * 260 + S_ * m * 150 + U * 60, C + F * 250 + S_ * m * 330 + U * 60]
        w.part = "feeler"
        w.rod(W.resample(np.array([hold(p, 480, 1130) for p in B.bezier(P, 20)]), 36), 18, 16, 32, CRAB, normal=U, taper=lambda t: 1.2 - 0.6 * t)
        # the garden
        up = (0, 60)[m > 0]
        P = [at(190 * m, -600, 470), at(640 * m, -560, 480), at(790 * m, -60 + up, 330), at(640 * m, 420 + up, 260), at(440 * m, 620 + up, 330)]
        R = limb(w, P, 62, 50, "arm", CRAB)
        n = len(R)
        for i in range(2, n - 1):
            g = W.unit(R[i + 1] - R[i - 1]); o = W.unit(R[i] - g * (R[i] @ g)); s = np.cross(g, o)
            for q in range(12):
                a = (q + 0.5 * (i % 2)) / 12 * math.tau
                e = o * math.cos(a) + s * math.sin(a)
                L = 120 + 46 * math.sin(math.pi * i / n) + 22 * math.sin(i * 2.1 + q * 1.7)
                d = W.unit(e + g * 0.35 - Y * 0.25)
                w.part = "fur"
                for z in (0.32, 0.78):
                    w.plate(hold(R[i] + e * 52 + d * L * z, 478, 1138), W.unit(np.cross(d, g)), d, (15, 14, L * 0.42), W.BLUE if (i + q) % 6 == 0 and z > 0.5 else FUR)
        g = W.unit(R[-1] - R[-3]); o = W.unit(R[-1] - g * (R[-1] @ g)); s = np.cross(g, o)     # and a pair of tongs at the end of it
        for v in (-1, 1):
            Q = [R[-1], R[-1] + g * 60 + s * v * 80, R[-1] + g * 170 + s * v * 84, R[-1] + g * 250 + s * v * 12]
            QQ = W.resample(np.array([hold(p, 500, 1125) for p in B.bezier(Q, 30)]), 36)
            w.part = "claw"
            w.rod(QQ, 50, 40, 36, CRAB, normal=o, taper=lambda t: 1.2 - 0.75 * t)
        for j in range(3):
            r = C + S_ * m * 190 - F * (70 * j - 40)
            kn = r + S_ * m * (170 + 20 * j) + at(0, 90, -90 * j)
            ft = at((520 + 30 * j) * m, -930, 330 - 230 * j)
            limb(w, [r, kn, (kn + ft) / 2 + S_ * m * 90, ft], 40, 17, "leg", CRAB, 32, 15, 5)


def vent(w):
    """Chimneys that build themselves out of what comes up them."""
    for k, (x, z, h, r) in enumerate(((0, -60, -545, 118), (-430, -330, -330, 84), (460, -300, -260, 92), (-690, 60, -560, 70), (720, -20, -520, 74), (60, -640, -200, 96))):
        y = -math.sqrt(max(0, 1090 ** 2 - x * x - z * z))
        i = 0
        while y < h:
            rr = r * (1.25 - 0.35 * (y + 1100) / (h + 1100)) * (1 + 0.13 * math.sin(i * 1.9 + k))
            n = max(6, int(math.tau * rr / 50))
            for q in range(n):
                a = (q + 0.5 * (i % 2)) / n * math.tau
                e = at(math.cos(a), 0, math.sin(a))
                p = at(x, y, z) + e * rr * (1 + 0.10 * math.sin(3 * a + i))
                if not 474 < np.linalg.norm(p) < 1135:
                    continue
                w.part = "chimney"
                w.plate(p, W.unit(e + Y * 0.2 * math.sin(i * 1.9 + k)), Y, (math.tau * rr / n * 0.88, 20, 40), W.BLUE if (q + i) % 7 == 0 else ROCK)
            y += 45; i += 1
        for j in range(12):                                                # the hot water
            a = j * 2.4
            p = at(x + (20 + 7 * j) * math.cos(a), h + 40 + 42 * j, z + (20 + 7 * j) * math.sin(a))
            if k and np.linalg.norm(p) > 500:
                w.part = "smoke"
                w.plate(hold(p, 480, 1130), W.unit(at(math.cos(a), 0.2, math.sin(a))), W.unit(Y + X * 0.3 * math.sin(a)), (40, 16, 40), W.BLUE if j % 2 else ROCK)
    for i in range(-16, 17):
        for j in range(-15, 16):
            x, z = 62 * i + 31 * (j % 2), 62 * j
            y = -985 + 34 * math.sin(x / 110 + 1) * math.cos(z / 90)
            p = at(x, y, z)
            if np.linalg.norm(p) > 1125:
                continue
            w.part = "seabed"
            w.plate(p, W.unit(at(-0.25 * math.cos(x / 110 + 1), 1, 0.25 * math.sin(z / 90))), X, (54, 18, 54), W.BLUE if (i * 5 + j * 3) % 13 == 0 else ROCK)


def build(w):
    crab(w)
    vent(w)
    B.first(w, "eye", "feeler", "claw", "shell", "arm", "leg", "fur", "chimney", "smoke", "seabed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "arm": {"pos": at(980, 260, 620).tolist(), "target": at(320, 60, 200).tolist(), "fov": 108},
    "crab": {"pos": at(-260, -380, 1080).tolist(), "target": at(0, -560, 300).tolist(), "fov": 100},
    "above": {"pos": at(-300, 1010, 480).tolist(), "target": at(0, -100, 60).tolist(), "fov": 112},
}
FLORA = [
    {"species": "TubeWorm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaPen", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("YetiCrab", "Mass"), ("Dumbo", "Space"), ("Krill", "Time"), ("Isopod", "Charge"))]
HIVES = []
