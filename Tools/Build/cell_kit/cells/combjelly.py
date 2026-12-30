"""A comb jelly with the core inside it, rowing with eight rows of combs, and two long fishing lines out.

It is not a jellyfish, and has no sting. The combs split the light as they beat, so it looks lit when it is not.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "combjelly"
SEED = 863
NAME = "All It Does Is Row"
DESCRIPTION = "A comb jelly has eight rows of little combs, one after another, and it rows with all of them. The waves run down it like lights round a sign. Fly in between two rows and round the core, out again at the mouth, and then follow one of the two long lines, with a hundred short ones hanging off it, right round to the end."
PARTS = {"nucleus": "Itkeepstherainoff", "membrane": "Itisquitesafe", "cytoplasm": ("Underice", "even"), "sky": "Aquarium"}
ORIGIN = {
    "maker": "a living comb jelly, and clear water",
    "today": "a creature lights up when it is touched, or not at all",
    "needs": "a wave: a creature whose prisms change colour one after another in rows, always, so that a pilot can see from far off which way it is about to go",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
COMB, LINE, LOBE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def wide(t):
    """t is 1 at the top, -1 at the mouth."""
    return float(np.interp(t, (-1.0, -0.8, -0.5, 0.0, 0.45, 0.75, 0.92, 1.0), (330, 420, 486, 520, 470, 350, 200, 70)))


def skinpoint(t, f, out=0.0):
    r = wide(t) + out
    return at(r * math.sin(f), (720 if t > 0 else 640) * t + out * 0.6 * t, r * math.cos(f) * 0.96)


def jelly(w):
    for j in range(8):
        f = math.tau * (j + 0.5) / 8
        T = np.linspace(0.93, -0.90, 80)
        R = W.resample(np.array([hold(skinpoint(t, f), 484, 1100) for t in T]), 38)
        for i in range(1, len(R) - 1):
            g = W.unit(R[i + 1] - R[i - 1])
            o = W.unit(at(math.sin(f), 0.0, math.cos(f)) + Y * 0.001)
            o = W.unit(o - g * (o @ g))
            s_ = np.cross(g, o)
            beat = math.sin(0.72 * i + 0.5 * j)                            # where the wave is
            wd = 84 * math.sin(math.pi * (0.12 + 0.80 * i / len(R))) ** 0.6
            dom = (LOBE if beat > 0.45 else W.BLUE if beat > -0.25 else COMB)
            w.part = "comb"
            tip = W.unit(o * (0.9 + 0.5 * beat) - g * 0.9)
            for t in (-1, 0, 1):
                w.plate(R[i] + tip * 26 + s_ * t * wd / 3, W.unit(np.cross(s_, tip)), tip, (wd / 3 * 0.86, 13, 46), dom)
        # a plain seam between two rows
        f2 = f + math.tau / 16
        w.part = "seam"
        P = np.array([hold(skinpoint(t, f2, -8), 482, 1100) for t in np.linspace(0.90, -0.62, 40)])
        w.rod(W.resample(P, 48), 17, 13, 48, COMB, normal=lambda q: q)
    w.part = "crown"                                                       # the one thing it balances by
    for r, y, n in ((74, 742, 9), (44, 790, 7)):
        w.ring(at(0, y, 0), Y, r, 26, 22, n, LOBE)
    ball(w, at(0, 846, 0), (X, Y, Z), (34, 34, 34), 22, (22, 13, 22), W.BLUE)
    for m in (-1, 1):                                                      # two lobes, open like a purse
        def p(u, v):
            a = v * 1.05
            return hold(at(math.sin(a) * (430 + 120 * math.sin(math.pi * u)), -560 - 440 * u + 70 * v * v, m * (math.cos(a) * (330 + 200 * math.sin(math.pi * 0.8 * u)))), 520, 1110)
        for i in range(8):
            for j in range(13):
                u, v = (i + 0.5) / 8, (j + 0.5) / 13 * 2 - 1
                if u > 1 - 0.35 * v * v:
                    continue
                a, b = p(u + 0.02, v) - p(u - 0.02, v), p(u, v + 0.02) - p(u, v - 0.02)
                edge = u + 1 / 8 > 1 - 0.35 * v * v or j in (0, 12)
                w.part = "lobe edge" if edge else "lobe"
                if not edge and (i + j) % 2:
                    continue                                               # you can see through it
                w.plate(p(u, v), W.unit(np.cross(a, b)), W.unit(a), (np.linalg.norm(b) / 0.04 / 6.5 * 0.86, 16, np.linalg.norm(a) / 0.04 / 8 * 0.86), LOBE if edge else COMB)


def lines(w):
    for m in (-1, 1):
        def way(t):
            f = (0.0 if m > 0 else math.pi) + m * 0.0 + 4.6 * t
            r = 560 + 400 * min(1, 2.6 * t) ** 0.7 + 40 * math.sin(9 * t)
            return hold(at(r * math.cos(f), 60 + m * 330 * math.sin(math.pi * 1.3 * t) - 160 * t, -r * math.sin(f)), 560, 1020)
        w.part = "sheath"
        s = B.Body(B.path([way(t) for t in np.linspace(0.0, 0.09, 8)], 20), [(0, 70), (1, 34)], [(0, 70), (1, 34)], back=Y)
        skin(w, s, 6, 32, 16, lambda s, f, i, q: ("sheath", W.BLUE if i % 3 == 2 else LINE))
        R = W.resample(np.array([way(t) for t in np.linspace(0.10, 1.0, 120)]), 44)
        w.part = "line"
        w.rod(R, 27, 25, 44, LINE, normal=lambda q: q)
        for i in range(2, len(R) - 1, 2):                                  # the short ones
            g = W.unit(R[i + 1] - R[i - 1])
            d = W.unit(-Y * 0.9 + g * 0.5 * math.sin(i * 0.9) - W.unit(R[i]) * 0.25)
            L = 210 + 60 * math.sin(i * 0.55)
            c = np.cross(d, g)
            Q = [R[i] + d * e + c * 34 * math.sin(e * 0.022 + i) for e in np.arange(26, L, 36)]
            Q = [q for q in Q if 486 < np.linalg.norm(q) < 1125]
            if len(Q) > 1:
                w.part = "short line"
                w.rod(Q, 15, 13, 35, LINE if i % 4 else W.BLUE, normal=g, taper=lambda t: 1.3 - 0.5 * t)


def build(w):
    jelly(w)
    lines(w)
    B.first(w, "crown", "comb", "sheath", "line", "lobe edge", "lobe", "seam", "short line")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-60, 120, 1160).tolist(), "target": at(0, -40, 0).tolist(), "fov": 114},
    "combs": {"pos": at(-620, 420, 780).tolist(), "target": at(0, 40, 0).tolist(), "fov": 96},
    "mouth": {"pos": at(-760, -860, 60).tolist(), "target": at(0, -200, 0).tolist(), "fov": 108},
    "line": {"pos": at(1040, -160, 420).tolist(), "target": at(260, 40, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Diatom", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GiantKelp", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Mass"), ("Salp", "Space"), ("Krill", "Time"), ("Siphon", "Charge"))]
HIVES = []
