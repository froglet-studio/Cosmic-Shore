"""A perambulator, coach built, left in the nettles at the bottom of an orchard.

Four children had it, then a load of coal, then a dog that was poorly. It is quite used to being needed.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.cuckoo import bird

KEY = "pram"
SEED = 1567
NAME = "The Perambulator"
DESCRIPTION = "It carried four children, then coal, then a dog that was not well, and after that nobody asked it. The core is asleep in it now with the hood up. Drop in over the quilt and go round behind the core under the pleats, leave by the board that is missing underneath, and thread the wheels, where the dog roses have started. Go quietly."
ORIGIN = {
    "maker": "a coach builder, who made it exactly as he would have made a coach",
    "today": "nothing in a cell is ever tucked in",
    "needs": "a dead flora with springs under it, that rocks whatever is put in it",
}
U = W.unit(np.array([0.03, 0.99, 0.08]))
G = W.unit(np.array([0.9, 0.0, 0.44]) - U * (np.array([0.9, 0.0, 0.44]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())


HINGE = P(-70, -20, 0)


def land(s, g):
    r = math.hypot(s, g)
    return -min(905 + 10 * math.sin(s / 90) * math.cos(g / 80), math.sqrt(max(1.0, 1140 ** 2 - r * r)))


def tub(a, b, r=0.0):
    """The body: `a` round it, `b` from the rim (0) to the keel (1)."""
    c = math.cos(b * math.pi / 2) ** 0.62
    s = 690 * c * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a))
    return P(s + r * math.cos(a) * c, -20 - 480 * math.sin(b * math.pi / 2) ** 0.9 + 150 * (abs(s) / 690) ** 2.6 - r * math.sin(b * math.pi / 2), (520 + r) * c * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a)))


def hood(psi, th, r=0.0):
    """The hood: `psi` is how far round the hinge a hoop has been lifted, `th` goes over from side to side."""
    q = math.sin(th) ** 0.55
    R = 668 + r
    return HINGE + (S * math.cos(psi) + U * math.sin(psi)) * R * q + G * (548 + r) * math.copysign(abs(math.cos(th)) ** 0.8, math.cos(th))


def build(w):
    green, coach, brass = W.TEAMS
    w.part = "tub"
    an, bs = np.linspace(0, math.tau, 45), np.linspace(0.0, 0.97, 13)
    gone = lambda i, j: i >= 9 and j in (17, 18, 19, 20, 21, 22, 23) or i in (5, 6) and j in (31, 32, 33)
    T.sheet(w, lambda b, a: tub(a, b), bs, an, coach, thick=17, skip=gone)
    w.part = "lines"                                            # the gold line that every coach has
    for b, r in ((0.0, 14), (0.30, 18), (0.36, 18)):
        w.rod([tub(a, b, r) for a in np.linspace(0, math.tau, 72)], 15 if b else 28, 14 if b else 26, 46, brass, normal=lambda p: W.unit(P(p @ S / 690 ** 2, 0, p @ G / 520 ** 2)))
    # the hood, in pleats, with a hoop between every two
    w.part = "hood"
    lifts = np.linspace(math.radians(186), math.radians(72), 25)
    ths = np.linspace(0.10, math.pi - 0.10, 26)
    T.sheet(w, lambda p, t: hood(p, t, -24 * (1 if int(round((lifts[0] - p) / (lifts[0] - lifts[1]))) % 4 == 2 else 0)), lifts, ths, coach, thick=16, skip=lambda i, j: 9 <= i <= 11 and 16 <= j <= 18)
    for k in range(0, 25, 4):
        w.rod([hood(lifts[k], t, 16) for t in np.linspace(0.06, math.pi - 0.06, 40)], 17, 15, 48, brass, normal=lambda p: W.unit(p - HINGE))
    w.part = "fringe"                                           # and a scalloped edge along the front
    for k in range(27):
        t = 0.16 + (math.pi - 0.32) * k / 26
        p, q = hood(lifts[-1], t, 6), hood(lifts[-1] - 0.12, t, -10)
        h = W.unit(q - p)
        w.plate(p + h * 40, W.unit(p - HINGE), h, (58, 12, 74), brass)
    for z in (-1, 1):                                           # the hinge, a brass star
        c = HINGE + G * z * 566
        for k in range(8):
            h = T.round_about(G, math.tau * k / 8)
            w.plate(c + h * 44, G, h, (28, 15, 74), brass)
        path = [c + P(40 + 240 * t, 20 + 330 * t * (1 - 0.35 * t), 14 * z) for t in np.linspace(0, 1, 8)]
        w.rod(path, 15, 15, 46, brass, normal=lambda p: G)
    # the beads strung across
    w.part = "beads"
    for k in range(9):
        t = (k + 0.5) / 9
        c = P(330 + 70 * math.sin(math.pi * t), 330 - 60 * math.sin(math.pi * t), -470 + 940 * t)
        T.turned(w, c, G, lambda q: (32 * math.sin(math.pi * (0.06 + 0.88 * q)), 62 * (q - 0.5)), 7, 4, green if k % 2 else brass, thick=10)
    # the quilt, kicked half off
    w.part = "quilt"
    def quilt(t, x):
        s = 130 + 470 * x
        if t < 0.5:
            return P(s, 64 + 130 * (s / 690) ** 2.6 + 34 * math.sin(math.pi * t * 2) + 9 * math.sin(9 * x + 8 * t), -440 + 1960 * t * (1 - 0.13 * x * x) * 0.96)
        q = (t - 0.5) * 2
        e = 512 * (1 - 0.16 * x * x) + 58
        return P(s + 26 * math.sin(3 * q), 58 + 130 * (s / 690) ** 2.6 - 470 * q, e + 26 * math.sin(5 * q + 7 * x) + 44 * math.sin(math.pi * q) ** 0.7)
    T.sheet(w, quilt, np.linspace(0, 1, 23), np.linspace(0, 1, 9), lambda i, j: (green, brass, green, coach)[(i // 2 + 2 * (j // 2)) % 4] if (i // 2 + j // 2) % 2 else brass, thick=16)
    # the pushing handle, a long curve with a turned bar
    w.part = "handle"
    for z in (-1, 1):
        path = [P(600 + 390 * t, -40 + 330 * t ** 1.6, z * (470 - 170 * t)) for t in np.linspace(0, 1, 12)]
        w.rod(path, 18, 18, 48, brass)
    w.rod([P(1000, 296, g) for g in np.linspace(-320, 320, 9)], 34, 34, 72, coach)
    # the springs and the carriage
    w.part = "springs"
    for x in (-1, 1):
        for z in (-1, 1):
            path = [P(x * (470 + 150 * math.cos(a)), -560 + 148 * math.sin(a), 404 * z) for a in np.linspace(-1.9, 1.75, 17)]
            path = [p for p in path if np.linalg.norm(p) < 1120]
            for q in (0, 20):
                w.rod([p + (p - P(x * 470, -560, 404 * z)) * q / 148 for p in path], 26, 12, 42, brass, normal=lambda p: W.unit(p - P(x * 470, -560, 404 * z)))
    for z in (-1, 1):
        w.rod([P(s, -706, 404 * z) for s in np.linspace(-470, 470, 12)], 22, 20, 78, brass)
    for x in (-1, 1):
        w.rod([P(470 * x, -706, g) for g in np.linspace(-452, 452, 11)], 20, 20, 78, brass)
    w.part = "wheels"
    for x in (-1, 1):
        for z in (-1, 1):
            c, r = P(470 * x, -700, 470 * z), 212
            for k in range(30):
                a = math.tau * k / 30
                o = S * math.cos(a) + U * math.sin(a)
                p = c + o * r
                if np.linalg.norm(p) < 1158:
                    w.plate(p, o, np.cross(G, o), (32, 16, 41), coach)
                    w.plate(p - o * 26, o, np.cross(G, o), (24, 10, 34), brass)
            for k in range(12):
                a = math.tau * k / 12
                o = S * math.cos(a) + U * math.sin(a)
                w.rod([c + o * t for t in (34, 88, 142, 176)], 10, 10, 50, brass)
            T.turned(w, c - G * 24, G, lambda t: (30 * math.cos((t - 0.5) * 2.4), 60 * t), 8, 3, brass, thick=12)
    # the bottom of the orchard: grass, nettles and the dog rose
    w.part = "grass"
    for m in range(620):
        a, r = m * W.GOLDEN, 1110 * math.sqrt((m + 0.5) / 620)
        s, g = r * math.cos(a), r * math.sin(a)
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 660 else 0.1))
        p = P(s, land(s, g), g)
        w.plate(p, up, T.round_about(U, 1.3 * m), (56, 13, 62), green)
        if m % 60 == 0:
            w.sow(p + up * 14, up, W.BED)
        if m % 2 and r > 330 and clear(p + up * 60, 250):
            for q in range(3):
                h = W.unit(up + T.round_about(up, 2.1 * q + m) * 0.45)
                H = 70 + 60 * abs(math.sin(m))
                w.rod([p + h * H * t for t in (0.1, 0.55, 1.0)], 19, 9, H * 0.45, green, taper=lambda t: 1.2 - 0.7 * t)
    w.part = "nettles"
    for m in range(46):
        a = math.pi * (1.06 + 0.88 * ((m * 0.618) % 1))
        r = 700 + 330 * ((m * 0.414) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g), g)
        H = 330 + 170 * abs(math.sin(1.7 * m))
        up = W.unit(U - P(s, 0, g) / 2600)
        if not (clear(p + up * H * 0.6, 330) and clear(p, 330)):
            continue
        w.rod([p + up * H * t for t in np.linspace(0, 1, 6)], 13, 13, H / 5.4, green)
        for q in range(1, 7):
            for z in (-1, 1):
                h = W.unit(T.round_about(up, math.pi / 2 * (q % 2) + m) * z - up * 0.28)
                T.leaf(w, p + up * H * (0.14 * q + 0.10), h, W.unit(np.cross(np.cross(up, h), h)), 104 - 8 * q, 62 - 5 * q, green, fold=0.3, thick=12)
    w.part = "roses"
    starts = [(P(470, -890, 600), P(120, -330, 640), P(-330, -80, 660), P(-600, 260, 560)), (P(-760, -780, 420), P(-800, -300, 330), P(-790, 120, 60), P(-600, 500, -200)), (P(560, -880, 400), P(720, -560, 130), P(860, -120, -160), P(900, 130, -230))]
    for q, pts in enumerate(starts):
        t_ = np.linspace(0, 1, 30)
        b = [(1 - t) ** 3 * pts[0] + 3 * t * (1 - t) ** 2 * pts[1] + 3 * t * t * (1 - t) * pts[2] + t ** 3 * pts[3] + W.unit(pts[1]) * 30 * math.sin(9 * t) for t in t_]
        w.rod(b, 16, 15, 44, green)
        for k, p in enumerate(b[2:]):
            o = W.unit(p)
            h = W.unit(T.round_about(o, 2.4 * k) + o * 0.5)
            for y in (0, 1):
                T.leaf(w, p + h * (16 + 58 * y), h, o, 60, 42, green, fold=0.3, thick=11)
            if k % 4 == 1:
                f = p + o * 62
                for y in range(5):
                    d = W.unit(T.round_about(o, math.tau * y / 5) + o * 0.45)
                    w.plate(f + d * 42, W.unit(o - d * 0.4), d, (32, 12, 34), coach)
                w.plate(f + o * 10, o, S, (18, 16, 18), brass)
    w.part = "wren"
    bird(w, P(1000, 372, 90), W.unit(-S + G * 0.6), U, 140, coach, brass, -0.7)
    for d in T.spread(14, 211, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(420, 60, 1050).tolist(), "target": P(0, -90, 0).tolist(), "fov": 114},
    "in": {"pos": P(960, 520, 330).tolist(), "target": P(-120, -10, 0).tolist(), "fov": 106},
    "wheels": {"pos": P(-520, -620, 790).tolist(), "target": P(120, -330, 0).tolist(), "fov": 108},
    "hood": {"pos": P(-880, 520, -480).tolist(), "target": P(0, 0, 0).tolist(), "fov": 106},
}
PARTS = {"nucleus": "Carousel", "membrane": "Bothends", "cytoplasm": ("Workbench", "layers"), "sky": "Nowherefast"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Butterfly", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("LeafInsect", "Mass"), ("Wisp", "Charge"))]
HIVES = []
