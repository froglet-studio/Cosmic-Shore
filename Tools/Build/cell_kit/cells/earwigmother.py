"""An earwig mother with her eggs, and her pincers round the core, which has been put with the others.

She will turn them all over every day and lick them clean until they hatch. Hardly any insect does that. Nobody ever says so.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import Bigger, ball, skin
import room
import world as W

KEY = "earwigmother"
SEED = 683
NAME = "She Has Never Been in Anybody's Ear"
DESCRIPTION = "An earwig is minding her eggs, and has bent right over backward to put her pincers round the biggest one, which is the core. Fly in between the pincers before they close, up over her back, and down to the nest, where she is counting. She has heard what people say."
PARTS = {"nucleus": "Itsaiddonotopen", "membrane": "Lastonehome", "cytoplasm": ("Hatchery", "even"), "sky": "Seehowyoulikeit"}
ORIGIN = {
    "maker": "a living earwig, a damp place under a stone, and a rumour about a thousand years old",
    "today": "eggs are left where they are laid",
    "needs": "a mother: a creature that gathers its own eggs into one heap, moves them when it is wet, and puts itself between them and anything that comes",
}
Y = W.unit(np.array([0.04, 0.98, 0.20]))
Z = W.unit(np.array([-0.22, 0.0, -0.97]) - Y * (np.array([-0.22, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
EGG, SHELL, EARTH = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def mother(w):
    P = [at(0, -700, 440), at(0, -880, 0), at(0, -760, -480), at(0, -220, -850), at(0, 430, -800), at(0, 850, -430), at(0, 900, -120)]
    bend = B.path(B.bezier(P, 80), 70)
    b = B.Body(bend, [(0, 130), (0.12, 178), (0.22, 170), (0.30, 188), (0.6, 226), (0.85, 200), (1, 150)], [(0, 80), (0.2, 92), (0.6, 118), (1, 84)], back=X)
    n = 50
    def look(s, f, i, q):
        if s < 0.27:
            return ("cape", W.BLUE if i in (5, 12) else SHELL)
        return ("band", EARTH) if i % 5 == 4 else ("abdomen", SHELL)
    skin(w, b, n, 46, 20, look)
    root = bend(1.0)
    for m in (-1, 1):                                                      # the pincers
        Q = [root + X * m * 92, at(m * 330, 960, 170), at(m * 760, 640, 470), at(m * 720, 40, 720), at(m * 420, -300, 800), at(m * 44, -330, 760)]
        claw = B.Body(B.path([hold(q, 560, 1080) for q in B.bezier(Q, 60)], 50), [(0, 104), (0.12, 78), (0.6, 56), (1, 15)], [(0, 88), (0.12, 70), (0.6, 50), (1, 15)], back=Z)
        skin(w, claw, 38, 36, 20, lambda s, f, i, q: ("pincer", W.BLUE if i % 9 == 8 else EGG))
        w.part = "tooth"
        for j in range(9):
            s = 0.10 + 0.05 * j
            p = claw.path(s)
            d = -W.unit(p - Z * (p @ Z) * 0.4)
            w.plate(p + d * (claw.wide(s) + 20), Z, d, (28, 24, 34), SHELL)
    h = at(0, -640, 640)
    plain, big = w, Bigger(w, h, 1.4)
    ax = (X, W.unit(Y + Z * 0.2), W.unit(Z - Y * 0.2))
    for m in (-1, 1):
        w = big
        w.part = "eye"
        ball(w, h + X * m * 128 + Y * 40 + Z * 14, ax, (52, 52, 52), 30, (28, 14, 28), EGG)
        w.part = "jaw"
        J = B.bezier([h + X * m * 74 - Y * 24 + Z * 120, h + X * m * 80 - Y * 40 + Z * 190, h + X * m * 14 - Y * 44 + Z * 214], 10)
        w.rod(W.resample(np.array(J), 30), 28, 24, 29, SHELL, normal=Y)
        w.part = "feeler"
        A = [h + X * m * 86 + Y * 60 + Z * 80, h + X * m * 230 + Y * 150 + Z * 110, h + X * m * 450 + Y * 150 + Z * 20, h + X * m * 610 + Y * 270 - Z * 140]
        for i, q in enumerate(W.resample(np.array([hold(q, 500, 1110) for q in B.bezier(A, 40)]), 44)):
            r = 21 - 0.5 * i
            ball(w, q, (X, Y, Z), (r, r, r), 9, (20, 12, 20), W.BLUE if i % 5 == 4 else SHELL)
        for j, L in enumerate((((150, -800, 290), (520, -700, 420), (640, -820, 440)), ((170, -880, 60), (640, -700, 60), (780, -800, 60)), ((170, -840, -240), (620, -640, -330), (800, -730, -330)))):
            w = plain
            leg = B.Body(B.path([hold(at(m * x, y, z), 500, 1120) for x, y, z in L], 30), [(0, 44), (0.5, 34), (1, 20)], [(0, 44), (0.5, 34), (1, 20)], back=Z)
            skin(w, leg, 13, 34, 16, lambda s, f, i, q: ("leg", W.BLUE if i == 7 else EARTH))
    w = big
    w.part = "head"
    ball(w, h, ax, (142, 98, 132), 130, (36, 17, 36), lambda q, d: W.BLUE if abs(d[0]) < 0.12 and d[1] > 0 else EARTH)


def nest(w):
    """Thirty one, and the big one. She has counted twice."""
    spots = []
    for k in range(31):
        a = k * W.GOLDEN
        r = 118 * math.sqrt(k + 0.4)
        x, z = r * math.sin(a) * 1.1, 330 + r * math.cos(a) * 0.9
        p = at(x, -915 + 0.00028 * (x * x + z * z), z)
        if abs(x) < 260 and z < 760 or not 700 < np.linalg.norm(p) < 1040:
            continue
        spots.append(p)
    for i, p in enumerate(spots):
        w.part = "egg"
        ball(w, p, (X, Y, Z), (58, 66, 58), 50, (25, 13, 25), lambda q, d: W.BLUE if (q + i) % 11 == 0 else EGG)
    for i in range(-19, 20):
        for j in range(-19, 20):
            x, z = (i + 0.5 * (j % 2)) * 60, j * 60
            r = math.hypot(x, z)
            p = at(x, -1052 + 0.00036 * r * r + 16 * math.sin(i * 1.3) * math.sin(j * 1.7), z)
            if 900 < np.linalg.norm(p) < 1138:
                w.part = "earth"
                w.plate(p, Y + X * 0.12 * math.sin(i * 2.1 + j) + Z * 0.12 * math.sin(j * 1.9), X, (52, 20, 50), W.BLUE if (i * 2 + j) % 9 else EARTH)


def build(w):
    mother(w)
    nest(w)
    B.first(w, "eye", "jaw", "feeler", "tooth", "pincer", "head", "leg", "band", "cape", "abdomen", "egg", "earth")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(700, 30, 930).tolist(), "target": at(0, 0, 20).tolist(), "fov": 110},
    "side": {"pos": at(1080, 120, 380).tolist(), "target": at(0, 40, -60).tolist(), "fov": 108},
    "face": {"pos": at(330, -260, 1060).tolist(), "target": at(0, -640, 560).tolist(), "fov": 88},
    "pincers": {"pos": at(-420, 640, 940).tolist(), "target": at(60, 420, 300).tolist(), "fov": 96},
}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Earwig", "Mass"), ("Earwig", "Time"), ("Silverfish", "Charge"), ("Ladybird", "Space"))]
HIVES = []
