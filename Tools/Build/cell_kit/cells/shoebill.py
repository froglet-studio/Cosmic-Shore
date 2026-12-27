"""A shoebill standing over the core with its enormous bill just above it, not moving.

It will stand like that for four hours. Lungfish come up to breathe now and then, and that is all it is thinking about.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "shoebill"
SEED = 727
NAME = "It Has All Day"
DESCRIPTION = "A shoebill is standing among the papyrus with its bill over the core, waiting for it to move. The bill is as big as a clog and about as gentle. Fly along the pale edge of it to the hook at the end, up between the eyes, and round behind through the folded wings. It will not turn its head. It has seen you."
PARTS = {"nucleus": "Armchair", "membrane": "Fishbones", "cytoplasm": ("Reedbed", "layers"), "sky": "Waders"}
ORIGIN = {
    "maker": "a living shoebill and a lungfish that is going to need some air",
    "today": "every hunter in the cell chases",
    "needs": "a waiter: a creature that stands beside the place where something has to come up, does not move at all, and then moves once",
}
Y = W.unit(np.array([0.0, 0.98, 0.18]))
Z = W.unit(np.array([0.16, 0.0, -0.98]) - Y * (np.array([0.16, 0.0, -0.98]) @ Y))
X = np.cross(Y, Z)
REED, FEATHER, BILL = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


def fluff(w, part, body, rows, pane, dom, sd, thick=16, long=1.5):
    w.part = part
    B.tufts(w, body, rows, pane, dom, along=1, out=0.12, long=long, thick=thick, seed=sd)


def head(w):
    c = at(0, 745, 60)
    look = W.unit(Z * 0.84 - Y * 0.54)
    up = W.unit(Y - look * (Y @ look))
    ax = (X, up, look)
    w.part = "head"
    ball(w, c, ax, (232, 190, 220), 260, (42, 18, 44), lambda q, d: W.BLUE if q % 13 == 0 else FEATHER, lambda d: d[2] < 0.72 and not (d[2] > 0.1 and abs(d[0]) > 0.55 and d[1] > 0.1))
    for m in (-1, 1):
        e = c + X * m * 178 + up * 84 + look * 104
        o = W.unit(X * m * 0.62 + look * 0.72 + up * 0.22)
        w.part = "eye"
        w.plate(e + o * 50, o, up, (44, 16, 44), W.BLUE)
        w.ring(e + o * 34, o, 64, 44, 20, 14, REED, face="axis")
        w.part = "brow"                                                    # a brow, which does all of the work
        w.rod([e + o * 58 + up * (70 - 16 * t * m * m) + np.cross(o, up) * m * -1 * (t * 58) - up * 22 * (1 - t) for t in (-1, -0.33, 0.33, 1)], 34, 26, 38, FEATHER, normal=o)
    w.part = "tuft"
    for j in range(7):
        a = (j - 3) * 0.26
        d = W.unit(-look * 0.75 + up * 0.75 + X * math.sin(a) * 1.1)
        w.rod([hold(c - look * 130 + up * 130 + X * 34 * (j - 3) + d * e_, 480, 1125) for e_ in (10, 58, 106, 150)], 26, 12, 46, FEATHER, normal=look, taper=lambda t: 1.2 - 0.7 * t)
    # the bill: wide in the middle, a ridge down it, and a nail at the end
    P = B.path([hold(p, 540, 1100) for p in B.bezier([c + look * 120 - up * 10, c + look * 300 + up * 24, at(0, 480, 560), at(0, 250, 690)], 30)], 30)
    wide = [(0, 176), (0.35, 214), (0.7, 196), (1, 104)]
    upper = B.Body(P, wide, [(0, 128), (0.35, 138), (0.7, 112), (1, 60)], back=up)
    def top(s, f, i, q):
        if abs(f) > 1.62:
            return None
        return ("ridge", REED) if abs(f) < 0.20 else ("bill", W.BLUE if math.sin(7 * s + 3 * f) > 0.78 else BILL)
    skin(w, upper, 15, 40, 22, top)
    lower = B.Body(B.path([P(s) - W.unit(up) * 26 for s in np.linspace(0, 0.97, 12)], 24), wide, [(0, 120), (0.4, 108), (1, 40)], back=up)
    skin(w, lower, 14, 40, 20, lambda s, f, i, q: ("jaw", FEATHER if i % 4 == 3 else BILL) if abs(f) > 1.86 else None)
    for m in (-1, 1):
        w.part = "edge"
        w.rod(W.resample(np.array([upper.at(s, m * 1.70, 12) for s in np.linspace(0.03, 0.98, 24)]), 38), 26, 22, 38, REED, normal=up)
    w.part = "nail"
    e, g = P(1.0), W.unit(P(1.0) - P(0.93))
    w.rod([hold(e + g * t - up * 0.0060 * t * t, 474, 1100) for t in (16, 46, 76, 104)], 62, 40, 30, REED, normal=up, taper=lambda t: 1.2 - 0.75 * t)


def bird(w):
    grey = lambda s, f, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else FEATHER
    fluff(w, "neck", B.Body(B.path(B.bezier([at(0, 690, -90), at(0, 640, -420), at(0, 380, -620), at(0, 200, -640)], 30), 24), [(0, 130), (0.6, 150), (1, 250)], [(0, 130), (0.6, 130), (1, 190)], back=-Z), 14, 50, grey, 3)
    fluff(w, "body", B.Body(B.path(B.bezier([at(0, 260, -640), at(0, 0, -690), at(0, -330, -620), at(0, -560, -500)], 30), 24), [(0, 250), (0.45, 350), (1, 170)], [(0, 180), (0.45, 230), (1, 130)], back=-Z), 19, 58, grey, 5)
    for m in (-1, 1):
        w.part = "wing"                                                    # folded, long feathers in three rows
        for row, (y0, L, k) in enumerate(((300, 330, 6), (90, 440, 7), (-110, 560, 8))):
            for j in range(k):
                a = 0.32 + 0.15 * j
                root = at(m * (330 + 30 * row) * math.cos(a - 0.7), y0 - 16 * j, -560 + (330 + 24 * row) * math.sin(a - 0.5) + 22 * row)
                g = W.unit(-Y - Z * 0.10 + X * m * 0.05 * (3 - j))
                n = W.unit(X * m * math.cos(a - 0.7) + Z * math.sin(a - 0.4))
                w.rod(W.resample(np.array([hold(root + g * t, 520, 1120) for t in np.linspace(0, L, 8)]), 58), 58, 14, 58, W.BLUE if (j + row) % 5 == 4 else FEATHER, normal=n, taper=lambda t: 1.05 - 0.45 * t)
        w.part = "leg"
        tube(w, (at(m * 150, -540, -470), at(m * 190, -700, -300), at(m * 200, -800, -420), at(m * 200, -1010, -330)), [(0, 58), (0.4, 32), (1, 30)], [(0, 58), (0.4, 32), (1, 30)], 13, 34, lambda s, f, i, q: ("leg", W.BLUE if i == 6 else BILL), back=Z)
        for t in (-0.75, -0.25, 0.25, 0.75):
            d = W.unit(Z * 0.9 + X * t)
            w.part = "toe"
            w.rod([hold(at(m * 200, -1030, -330) + d * e_ - Y * 0.0 * e_, 480, 1130) for e_ in (54, 100, 146, 192, 238)], 32, 24, 44, BILL, normal=Y)


def papyrus(w):
    """Mops on sticks, and it stands in the middle as if it had been planted too."""
    for k, (x, z, h) in enumerate(((-820, -120, 420), (-640, -560, 560), (-930, 230, 40), (800, -200, 520), (640, -620, 420), (940, 200, 120), (690, 560, -330))):
        foot = at(x * 0.62, -900 + 0.00010 * (x * x + z * z), z * 0.62)
        top = at(x, h, z)
        S = [hold(p, 540, 1060) for p in B.bezier([foot, at(x * 0.86, -400, z * 0.86), at(x * 1.02, (h - 400) / 2, z * 1.02), top], 30)]
        w.part = "stem"
        w.rod(W.resample(np.array(S), 46), 24, 22, 44, REED, normal=Z)
        e, g = S[-1], W.unit(S[-1] - S[-4])
        a, b = W.tangent_pair(g)
        w.part = "mop"
        for j in range(26):
            f = j * W.GOLDEN
            t = 0.25 + 1.45 * math.sqrt((j + 0.5) / 26)
            d = g * math.cos(t) + (a * math.cos(f) + b * math.sin(f)) * math.sin(t)
            q = [e + d * r - Y * 0.0010 * r * r for r in (34, 78, 122, 166)]
            q = [p for p in q if 486 < np.linalg.norm(p) < 1125]
            if len(q) > 1:
                w.rod(q, 13, 11, 42, REED if j % 4 else W.BLUE, normal=np.cross(d, Y) + a * 1e-3)


def build(w):
    head(w)
    bird(w)
    papyrus(w)
    B.first(w, "eye", "nail", "edge", "ridge", "brow", "bill", "jaw", "tuft", "head", "toe", "leg", "neck", "wing", "body", "stem", "mop")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-800, 200, 810).tolist(), "target": at(0, 60, 0).tolist(), "fov": 110},
    "stare": {"pos": at(-250, 1010, 540).tolist(), "target": at(-20, 720, 60).tolist(), "fov": 96},
    "front": {"pos": at(-60, -120, 1130).tolist(), "target": at(0, 300, 60).tolist(), "fov": 104},
    "wings": {"pos": at(760, 160, -860).tolist(), "target": at(100, 0, -300).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Papyrus", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Orchid", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Heron", "Mass"), ("Egret", "Time"), ("Hippo", "Charge"), ("Crocodile", "Space"))]
HIVES = []
