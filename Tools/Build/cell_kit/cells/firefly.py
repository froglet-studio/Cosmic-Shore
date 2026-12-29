"""A firefly over long grass, with the core for its lamp, and somebody in the grass who has answered.

The light is cold: nearly nothing of it is lost as heat. Each kind has its own code.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "firefly"
SEED = 769
NAME = "Two Short and One Long"
DESCRIPTION = "A firefly is going by over the long grass with the core for its lamp. It says two short and one long, which is its name, and then it waits. Fly between the bands of its tail and round the lamp, out under the wings, and down into the grass, where somebody has said it back."
PARTS = {"nucleus": "Lamp", "membrane": "Heisstandingin", "cytoplasm": ("Lamplight", "swell"), "sky": "Somewhereelse"}
ORIGIN = {
    "maker": "a living firefly and one like it that cannot fly, sitting on a stem below",
    "today": "the core gives light, and no creature uses it to say anything",
    "needs": "a signal: a creature that lights up in a pattern of its own, waits, and turns toward whoever gives the same one back",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CASE, GLOW, GRASS = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def beetle(w):
    """The tail is five bands round the core, open between them, and the underside is the lamp."""
    for k, (x, r) in enumerate(((-330, 420), (-170, 500), (0, 530), (170, 505), (330, 420), (455, 270))):
        n = int(math.tau * r / 50)
        for t in (-1, 0, 1):
            for q in range(n):
                f = math.tau * (q + 0.5 * (t % 2)) / n
                d = Y * math.cos(f) + Z * math.sin(f)
                under = math.cos(f) < -0.30
                front = d @ Z > 0.45 and d @ Y > -0.35 and k in (1, 2, 3)
                if t and front:
                    continue                                               # open on the side it is seen from
                xx = x + t * 38
                rr = r * math.sqrt(max(0.05, 1 - ((xx - 0) / 640) ** 2)) / math.sqrt(max(0.05, 1 - (x / 640) ** 2))
                p = at(xx, -30) + d * rr
                if not 470 < np.linalg.norm(p) < 1130:
                    continue
                w.part = "lamp" if under else "band"
                out = W.unit(d + X * (xx / 700))
                w.plate(p, out, W.unit(X - out * (X @ out)), (43, 20, 33), GLOW if under else W.BLUE if t == 1 else CASE)
    chest = tube(w, (at(-430, 150, 0), at(-560, 330, 0), at(-740, 440, 0), at(-850, 440, 0)), [(0, 250), (0.4, 230), (1, 170)], [(0, 190), (0.4, 190), (1, 130)], 9, 48, lambda s, f, i, q: ("chest", W.BLUE if i % 4 == 0 else CASE), thick=22, lo=520)
    h = at(-900, 380, 0)
    g = W.unit(-X * 0.90 - Y * 0.42)
    up = W.unit(Y - g * (Y @ g))
    for i in range(6):                                                     # the shield over its face, lit at the rim
        a = 1.25 * i / 5
        n = 9 + 3 * i
        for q in range(n):
            f = math.tau * q / n
            d = W.unit(Z * math.cos(f) * 1.15 + g * math.sin(f))
            p = h + up * (150 - 50 * a * a) + d * (36 + 44 * i)
            w.part = "shield"
            if np.linalg.norm(p) < 1128:
                w.plate(p, W.unit(up + d * 0.35 * a), d, (40, 18, 38), GLOW if i in (4, 5) else GRASS if i < 2 else CASE)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, h + Z * m * 118 - up * 44 + g * 30, (Z, up, g), (112, 116, 112), 110, (35, 17, 35), GRASS)
        w.part = "feeler"
        P = B.bezier([h + g * 90 + Z * m * 50, h + g * 190 + Z * m * 220 - up * 60, at(-760, -120, m * 620), at(-560, -260, m * 800)], 40)
        for i, p in enumerate(W.resample(np.array([hold(q, 560, 1110) for q in P]), 42)[:-1]):
            w.plate(p, up, W.unit(P[min(39, i + 2)] - P[min(38, i)]), (36 - 0.7 * i, 20, 32), W.BLUE if i % 3 == 2 else CASE)
        for j, (rx, fx) in enumerate(((-760, -900), (-620, -640), (-500, -380))):  # legs, folded for flying
            r = at(rx, 230 - 40 * j, m * 150)
            tube(w, (r, r + Z * m * 230 - Y * 60, at(fx - 60, 20, m * 480), at(fx + 60, -210, m * 430)), [(0, 30), (0.5, 21), (1, 11)], [(0, 30), (0.5, 21), (1, 11)], 13, 26, lambda s, f, i, q: ("leg", W.BLUE if i == 6 else CASE), lo=500)


def wings(w):
    for m in (-1, 1):
        root = at(-520, 420, m * 130)
        case = W.unit(X * 0.10 + Y * 0.86 + Z * m * 0.60)                  # the hard cases, held up out of the way
        n0 = W.unit(-X * 0.9 + Y * 0.1 + Z * m * 0.2)
        n0 = W.unit(n0 - case * (n0 @ case))
        side = np.cross(case, n0)
        for i in range(13):
            t = (i + 0.5) / 13
            wd = 150 * math.sin(math.pi * (0.16 + 0.80 * t)) ** 0.6
            for j in range(6):
                v = (j + 0.5) / 6 * 2 - 1
                p = root + case * 640 * t + side * v * wd + n0 * (90 * (1 - v * v) + 60 * math.sin(math.pi * t))
                if 480 < np.linalg.norm(p) < 1128:
                    w.part = "case"
                    w.plate(p, W.unit(n0 + side * v * 0.8), case, (wd / 3 * 0.88, 22, 42), GLOW if j in (0, 5) else W.BLUE if j in (2, 3) and i % 4 == 0 else CASE)
        out = W.unit(X * 0.62 + Y * 0.30 + Z * m * 0.62)                    # the soft ones, that do the work
        def leaf(u, v):
            q = at(-400, 400, m * 160) + out * 960 * u + (X * 0.62 - Z * m * 0.62) * v * 300 * math.sin(math.pi * min(1, 0.10 + 0.86 * u)) ** 0.8 + Y * (170 * math.sin(math.pi * u) - 60 * v * u)
            return hold(q, 575, 1115)
        nn = W.unit(Y - out * (Y @ out))
        w.part = "wing"
        w.rod(W.resample(np.array([leaf(0.5 - 0.5 * math.cos(t), math.sin(t)) for t in np.linspace(0.05, math.tau - 0.05, 70)]), 46), 34, 18, 46, GRASS, normal=nn)
        w.part = "vein"
        for v in (-0.62, -0.30, 0.0, 0.30, 0.62):
            w.rod(W.resample(np.array([leaf(u, v) for u in np.linspace(0.05, 0.93, 30)]), 46), 22, 16, 46, W.BLUE, normal=nn)


def grass(w):
    for k in range(30):
        f = math.tau * k / 30 + 0.1
        d = X * math.sin(f) + Z * math.cos(f)
        side = np.cross(Y, d) * (1 if k % 2 else -1)
        L = 0.40 + 0.60 * abs(math.sin(k * 1.9))
        if d @ Z > 0.25:
            L *= 0.30                                                      # short on the near side, so the lamp shows
        P = B.bezier([d * (470 + 90 * math.sin(k * 2.1)) - Y * 960, d * 800 - Y * 640, d * 900 - Y * (560 - 380 * L) + side * 40, d * 860 - Y * (460 - 380 * L) + side * 260], 30)
        w.part = "grass"
        w.rod(W.resample(np.array([hold(p, 620, 1090) for p in P]), 50), 54, 20, 50, W.BLUE if k % 5 == 0 else GRASS, normal=d, taper=lambda t: 1.15 - 0.9 * t ** 1.6)
    # the one who answered
    s = B.bezier([at(330, -980, 300), at(420, -800, 380), at(470, -640, 400), at(430, -560, 420)], 20)
    w.part = "stem"
    w.rod(W.resample(np.array(s), 42), 40, 40, 42, GRASS, normal=Z)
    b = tube(w, (at(200, -520, 480), at(330, -470, 470), at(470, -500, 440), at(600, -590, 380)), [(0, 34), (0.3, 66), (0.8, 74), (1, 24)], [(0, 34), (0.3, 58), (0.8, 66), (1, 24)], 10, 34,
             lambda s, f, i, q: ("answer", GLOW if s > 0.6 else CASE), lo=520, thick=17)
    w.part = "code"                                                        # two short and one long
    for k, (a0, a1) in enumerate(((0.06, 0.20), (0.34, 0.48), (0.62, 1.05))):
        e = b.path(1.0)
        for t in np.linspace(a0, a1, 3 if k < 2 else 8):
            p = hold(e + X * (90 + 330 * t) + Y * (40 + 330 * t * t) - Z * 60 * t, 480, 1125)
            w.plate(p, Z, W.unit(X + Y * 1.6 * t), (34, 20, 24), GLOW)


def build(w):
    beetle(w)
    wings(w)
    grass(w)
    B.first(w, "eye", "code", "answer", "shield", "feeler", "lamp", "band", "chest", "leg", "case", "wing", "vein", "stem", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-60, -20, 1165).tolist(), "target": at(-30, 20, 0).tolist(), "fov": 114},
    "lamp": {"pos": at(640, -330, 860).tolist(), "target": at(60, -120, 0).tolist(), "fov": 104},
    "face": {"pos": at(-960, 160, 620).tolist(), "target": at(-700, 330, 0).tolist(), "fov": 96},
    "above": {"pos": at(300, 1010, 540).tolist(), "target": at(-60, 0, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Foxglove", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Firefly", "Charge"), ("Firefly", "Time"), ("Moth", "Space"), ("TreeFrog", "Mass"))]
HIVES = []
