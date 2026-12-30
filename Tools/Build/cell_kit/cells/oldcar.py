"""A small round car, driven into the wood one autumn because it would not start again.

It was the first thing on wheels that anyone in the village owned. The birch came up through the engine in the third year.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "oldcar"
SEED = 1361
NAME = "The Old Car"
DESCRIPTION = "Nobody had the heart to scrap it, so they pushed it in under the trees. A birch has come up through the bonnet and the core has the back seat. Go in by the open door, round the core and out through the windscreen, or creep underneath between the wheels where the moss is deepest."
ORIGIN = {
    "maker": "a doctor who drove it to every birth for thirty years",
    "today": "a dead flora is eaten or it is not, and is never kept for what it did",
    "needs": "a dead flora that a wood takes in, and grows round instead of through",
}
U = W.unit(np.array([0.05, 0.99, 0.1]))
G = W.unit(np.array([0.74, 0.0, 0.67]) - U * (np.array([0.74, 0.0, 0.67]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



GS = [-860, -830, -760, -660, -520, -400, -200, 100, 280, 440, 530, 680, 770, 820, 850]
LID = [-300, -200, -90, 20, 300, 455, 530, 535, 480, 110, 70, -10, -110, -200, -300]
WIDE = [215, 290, 370, 430, 490, 505, 512, 512, 505, 480, 440, 350, 295, 240, 190]
SILL = -455.0


def shell(a, g, r=0.0):
    """`a` round the section from the left sill over the roof (pi/2 at the top), g along the car."""
    top, b = float(np.interp(g, GS, LID)), float(np.interp(g, GS, WIDE)) + r
    c, s = math.cos(a), math.sin(a)
    mid = (top + SILL) / 2
    v = mid + (top - mid + r) * math.copysign(abs(s) ** 0.62, s)
    x = b * math.copysign(abs(c) ** 0.52, c)
    x *= 1 - 0.30 * max(0.0, (v - 60) / 470)
    return P(x, v, g)


def wheel(w, c, ax, tyre, rim, hub, flat=0.0):
    x, y = W.tangent_pair(ax)
    sec = [(150, -62), (196, -62), (212, 0), (196, 62), (150, 62)]
    T.sheet(w, lambda q, a: c + (x * math.cos(a) + y * math.sin(a)) * sec[q][0] + ax * sec[q][1], range(5), np.linspace(0, math.tau, 25), tyre, thick=14)
    T.turned(w, c + ax * 20, ax, lambda v: (float(np.interp(v, [0, .5, 1], [140, 112, 40])), 46 * v), 14, 3, lambda i, j: hub if j == 2 else rim, thick=11)


def build(w):
    leafy, paint, rust = W.TEAMS
    us = np.linspace(-0.25, math.pi + 0.25, 33)
    gs = np.r_[np.linspace(-860, -600, 7), np.linspace(-550, 400, 19), np.linspace(450, 850, 10)]

    def where(i, j):
        return shell((us[i] + us[i + 1]) / 2, (gs[j] + gs[j + 1]) / 2)

    def part_of(i, j):
        p = where(i, j)
        s, v, g = p @ S, p @ U, p @ G
        if 300 < g < 445 and v > 118 and abs(s) < 330:
            return "glass"
        if -570 < g < -420 and v > 215 and abs(s) < 230:
            return "glass"
        if 120 < v < 415 and (-370 < g < -90 or -30 < g < 270) and abs(s) > 250:
            return "glass"
        if s > 300 and -390 < v <= 415 and -30 < g < 285:
            return "door"
        if ((g + 640) / 80) ** 2 + ((v + 40) / 90) ** 2 < 1 + 0.4 * math.sin(s / 30) and s < 0 or ((g - 560) / 78) ** 2 + (s / 88) ** 2 < 1 and v > -100:
            return "hole"
        return ""

    def near(i, j, what):
        return any(part_of(min(31, max(0, i + p)), min(34, max(0, j + q))) in what for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    w.part = "body"
    T.sheet(w, shell, us, gs, lambda i, j: rust if near(i, j, ("hole", "glass")) or (i * 7 + j * 11) % 41 == 0 else paint, thick=12, fill=0.95, skip=lambda i, j: part_of(i, j) != "")
    w.part = "floor"
    T.sheet(w, lambda s, g: P(s * float(np.interp(g, GS, WIDE)) * 0.95, SILL - 26, g), np.linspace(-1, 1, 10), np.linspace(-760, 760, 17), rust, thick=12, skip=lambda i, j: (i * 5 + j * 3) % 7 < 2)
    # the door, hanging open on its front hinge
    w.part = "door"
    dv = W.unit(S * 0.90 + G * 0.36)
    pane = lambda q, v: P(505 - 130 * max(0.0, (v - 60) / 470), v, 285) + dv * 300 * q
    T.sheet(w, pane, np.linspace(0, 1, 6), np.linspace(-385, 410, 12), lambda i, j: rust if j in (0, 11) or i == 4 and j == 6 else paint, thick=20, skip=lambda i, j: 1 <= i <= 3 and 7 <= j <= 10)
    # wings over the wheels, the wheels, the running boards
    for g0, r0 in ((560, 262), (-560, 262)):
        for z in (-1, 1):
            w.part = "wing"
            base = float(np.interp(g0, GS, WIDE))
            f = lambda a, q: P(z * (base - 60 + 215 * math.sin(math.pi / 2 * q) ** 0.7), -520 + (r0 - 95 * max(0, q - 0.55) ** 1.5) * math.sin(a), g0 + (r0 + 20) * math.cos(a) * (1.12 if (math.cos(a) > 0) == (g0 < 0) else 1.0))
            T.sheet(w, f, np.linspace(0.02, math.pi - 0.02, 15), np.linspace(0, 1, 6), lambda i, j: rust if j == 4 else paint, thick=12)
            w.part = "wheel"
            if (g0, z) == (560, 1):                             # this one came off, and leans on the tree beside it
                wheel(w, P(850, -590, 520), W.unit(S * 0.9 + U * 0.42), leafy, paint, rust)
                continue
            wheel(w, P(z * (base + 88), -570, g0), S * z, leafy, paint, rust)
    w.part = "step"
    for z in (-1, 1):
        T.sheet(w, lambda g, q: P(z * (520 + 110 * q), -475, g), np.linspace(-280, 280, 12), np.linspace(0, 1, 3), rust, thick=16)
    # the face: two lamps, a grille, bumpers fore and aft
    w.part = "lamp"
    for z in (-1, 1):
        c = P(z * 385, -170, 640)
        T.turned(w, c, G, lambda v: (float(np.interp(v, [0, .3, .7, 1], [30, 84, 104, 104])), 150 * v), 14, 4, lambda i, j: rust if j == 3 else paint, thick=11)
        for r, n in ((0, 1), (36, 6), (74, 12)):
            for k in range(n):
                o = T.round_about(G, k * math.tau / n)
                w.plate(c + G * (146 + 10 * (1 - r / 74)) + o * r, G, o, (32, 9, 32), rust)
    w.part = "grille"
    for k in range(-5, 6):
        w.rod([shell(math.pi / 2 - k * 0.055, g, 24) for g in (752, 785, 812, 832, 846)], 15, 15, 45, rust)
    w.rod([P(0, float(np.interp(g, GS, LID)) + 14, g) for g in np.linspace(645, 800, 5)], 17, 20, 44, rust)
    w.part = "bumper"
    for e in (1, -1):
        pts = [P(s, -400, e * (925 - 150 * (abs(s) / 400) ** 2.4)) for s in np.linspace(-400, 400, 24)]
        w.rod(W.resample([p for p in pts if np.linalg.norm(p) < 1150], 46), 50, 22, 46, rust, normal=lambda p: G)
    # the birch through the engine
    w.part = "birch"
    tr = [P(30 * math.sin(v / 210), v, 560 - 20 * math.sin(v / 170) - 0.10 * (v + 700)) for v in np.linspace(-720, 850, 40)]
    T.stem(w, tr, lambda t: 66 - 40 * t, 9, 50, lambda k, i: leafy if (k * 5 + i * 3) % 13 == 0 else rust, thick=13, stagger=0.5)
    rng = np.random.default_rng(3)
    for k in range(15):
        t = 0.52 + 0.46 * k / 14
        a0 = tr[int(t * 39)]
        o = T.round_about(U, k * W.GOLDEN)
        L = 330 * (1.25 - t)
        pts = [a0 + o * L * q + U * (90 * q - 150 * q * q) for q in np.linspace(0, 1, 9)]
        pts = [p for p in pts if 440 < np.linalg.norm(p) < 1120]
        if len(pts) < 4:
            continue
        w.rod(pts, 17, 14, L / 8, rust, taper=lambda t: 1.2 - 0.7 * t)
        for q in range(2, len(pts)):
            for z in (-1, 1):
                h = W.unit(np.cross(U, o) * z + o * 0.4 - U * 0.5)
                T.leaf(w, pts[q] + h * 12, h, W.unit(o * 0.3 + U), 66, 48, leafy, fold=0.3, thick=10)
    # moss and small ferns on the roof, down the back, and what fell off the trees
    w.part = "moss"
    ma, mg = np.linspace(0.75, 2.45, 21), np.linspace(-640, 290, 24)
    bare = lambda i, j: math.sin(ma[i] * 5 + mg[j] / 95) + math.sin(mg[j] / 60 - ma[i] * 7) + 0.5 * math.sin(i * 2.3 + j * 1.7) < 0.55 or shell(ma[i], mg[j]) @ U < 60 or part_of(min(31, int((ma[i] + 0.25) / (math.pi + 0.5) * 32)), int(np.searchsorted(gs, mg[j])) - 1) != ""
    T.sheet(w, lambda a, g: shell(a, g, 30 + 7 * math.sin(9 * a + g / 40)), ma, mg, leafy, thick=17, skip=bare)
    for k in range(14):
        a, g = 1.1 + 0.9 * ((k * 0.7549) % 1), -480 + 55 * k
        w.sow(shell(a, g, 44), U, W.LEDGE)
    # the floor of the wood, trunks behind, and shoots
    w.part = "litter"
    for k in range(260):
        a = k * W.GOLDEN
        r = 790 * math.sqrt((k + 0.5) / 260)
        p = P(r * math.cos(a), -800 + 26 * math.sin(r * math.cos(a) / 110) + 16 * math.sin(k * 1.1), r * math.sin(a))
        w.plate(p, W.unit(U + T.round_about(U, a) * 0.35 * math.sin(k * 1.7)), T.round_about(U, a * 2), (56, 13, 78), leafy if k % 4 else rust)
    w.part = "trunk"
    for k, a in enumerate((-1.62, -1.28, -0.98, -0.62, 2.95, 3.45)):
        r = 930 + 40 * math.sin(k * 2.1)
        foot = P(r * math.cos(a), 0, r * math.sin(a))
        pts = [foot + U * v + S * 30 * math.sin(v / 260 + k) for v in np.linspace(-620, 640, 26)]
        pts = [p for p in pts if np.linalg.norm(p) < 1090]
        if k == 4:                                              # the one that broke
            pts = [p for p in pts if p @ U < -150]
        T.stem(w, pts, lambda t: 58 - 18 * t, 8, 54, lambda q, i: leafy if (q * 3 + i * 5) % 11 == 0 else rust, thick=13, stagger=0.5)
    w.part = "shoot"
    for k in range(46):
        a = k * W.GOLDEN + 0.4
        r = 480 + 330 * ((k * 0.7549) % 1)
        foot = P(r * math.cos(a), -780, r * math.sin(a))
        H = 120 + 80 * math.sin(k * 1.9)
        if abs(foot @ S) < 640 and abs(foot @ G) < 1000 and H > 130:
            H = 110
        for q in range(7):
            o = T.round_about(U, q * math.tau / 7 + k)
            h = W.unit(U + o * 0.75)
            T.leaf(w, foot + h * 8, h, W.unit(o - h * (o @ h)), H, 30, leafy, fold=0.3, thick=10)
        if k % 5 == 0:
            w.sow(foot + S * 60, U, W.BED)
    w.part = "bird"
    bird(w, pane(1, 410) + U * 74, W.unit(G * 0.5 + S), U, 150, rust, paint, -0.5)
    for d in T.spread(14, 101, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(330, 60, 1100).tolist(), "target": P(0, -170, 450).tolist(), "fov": 106},
    "side": {"pos": P(-900, 190, 700).tolist(), "target": P(0, -150, 60).tolist(), "fov": 114},
    "door": {"pos": P(1080, -60, -170).tolist(), "target": P(200, -60, 80).tolist(), "fov": 96},
    "tail": {"pos": P(-640, 440, -830).tolist(), "target": P(0, -60, -200).tolist(), "fov": 104},
}
PARTS = {"nucleus": "Traffic", "membrane": "Woodside", "cytoplasm": ("Workbench", "layers"), "sky": "Hehasntgotalicence"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 9, "sites": W.LEDGE, "scale": 0.5},
    {"species": "LanternCap", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Beetle", "Charge"), ("Wisp", "Space"), ("Gecko", "Time"), ("Ant", "Mass"), ("Butterfly", "Time"))]
HIVES = []
