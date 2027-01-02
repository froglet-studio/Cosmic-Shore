"""An ichneumon wasp on a dead log, drilling, and the core inside the log.

The core has been keeping very still. It is no use.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "ichneumon"
SEED = 1142
NAME = "She Can Hear It Through the Wood"
DESCRIPTION = "There is a grub in this log, an inch and a half down, and it has not made a noise since breakfast. She has walked up and down on top, tapping, and listened with her feet. She has a drill longer than she is. It is as fine as a hair and she has never been shown how to use it. Now it is going in. The front of the log has been taken away so that you can see. Fly along inside next to the core, and out of the end, and up round the loop of the drill."
PARTS = {"nucleus": "Hive", "membrane": "Beetles", "cytoplasm": ("Leaflitter", "even"), "sky": "Nearlythrough"}
ORIGIN = {
    "maker": "a living ichneumon wasp in an old wood",
    "today": "a creature that hides is safe",
    "needs": "a creature that can find what is hidden inside something solid, and reach it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WASP, LOG, DRILL = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


AX = W.unit(at(1, 0.10, 0))
U1 = W.unit(Y - AX * (Y @ AX)); U2 = np.cross(AX, U1)                      # U1 up, U2 toward -Z


def around(a, r, x):
    return AX * x + (U1 * math.cos(a) + U2 * math.sin(a)) * r             # a runs from the top toward the camera


def log(w):
    for lay, (r, th) in enumerate(((452, 14), (545, 6))):
        nx = 40
        for i in range(nx):
            x = (i - (nx - 1) / 2) * 47
            n = int(math.tau * r / 62)
            for q in range(n):
                a = (q + 0.5) / n * math.tau
                cut = 0.36 + 0.10 * math.sin(i * 0.7) + 0.05 * math.sin(i * 2.3 + lay)
                hi = 2.45 + 0.12 * math.sin(i * 0.9 + 1) + 0.05 * math.sin(i * 2.9)
                if cut < a < hi and abs(x) < 800:
                    continue
                rr = r + (16 * math.sin(a * 9 + 0.6 * math.sin(i * 0.4)) if lay else 0)
                p = around(a, rr, x)
                if np.linalg.norm(p) > 1110:
                    continue
                w.part = "bark" if lay else "wood"
                w.plate(p, W.unit(p - AX * (p @ AX)), AX, (math.tau * r / n * 0.88, th, 43), W.BLUE if (lay and math.sin(a * 9 + 0.6 * math.sin(i * 0.4)) < -0.75) or (not lay and (i + 3 * q) % 4) else LOG)
    for m in (-1, 1):                                                      # its rings, at each end
        for k, r in enumerate((486, 512)):
            for q in range(44):
                a = (q + 0.5) / 44 * math.tau
                w.part = "end"
                p = around(a, r, m * 935)
                if np.linalg.norm(p) < 1130:
                    w.plate(p, AX * m, U1 * math.cos(a) + U2 * math.sin(a), (math.tau * r / 44 * 0.8, 26, 18), W.BLUE if k else LOG)


def wasp(w):
    k = 1.0
    th = B.Body(B.path([hold(p, 640, 1010) for p in B.bezier([at(180, 850, 60), at(290, 890, 70), at(400, 880, 80), at(470, 840, 90)], 40)]), [(0, 26), (0.3, 80), (0.7, 84), (1, 46)], [(0, 24), (0.3, 86), (0.7, 88), (1, 44)], back=Y)
    skin(w, th, 9, 36, 34, lambda s, f, i, q: ("thorax", W.BLUE if i % 3 == 2 else WASP))
    P = [at(180, 850, 60), at(60, 930, 60), at(-140, 1010, 60), at(-380, 920, 60), at(-520, 740, 60)]
    ab = B.Body(B.path([hold(p, 660, 1030) for p in B.bezier(P, 80)]), [(0, 15), (0.14, 18), (0.34, 56), (0.7, 72), (0.92, 54), (1, 26)], [(0, 15), (0.14, 18), (0.34, 56), (0.7, 74), (0.92, 54), (1, 26)], back=Y)
    skin(w, ab, 22, 34, 34, lambda s, f, i, q: ("belly", W.BLUE if i % 3 == 2 else DRILL if i % 3 == 0 and i > 6 else WASP))
    h = at(550, 800, 100)
    F = W.unit(at(0.80, -0.45, 0.40)); V = W.unit(Y - F * (Y @ F)); S_ = np.cross(V, F)
    w.part = "head"
    ball(w, h, (S_, V, F), (84, 78, 58), 60, (30, 18, 30), lambda q, d: WASP)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, h + S_ * m * 66 + F * 10, (V, F, S_ * m), (58, 44, 36), 28, (26, 18, 26), lambda q, d: DRILL, keep=lambda d: d[2] > -0.2)
        Q = [h + F * 50 + V * 40 + S_ * m * 24, at(760, 960, 130 + m * 60), at(900, 700, 130 + m * 150), at(860, 560, 110 + m * 190)]
        R = W.resample(np.array([hold(p, 560, 1115) for p in B.bezier(Q, 50)]), 32)
        w.part = "feeler"                                                  # tapping
        w.rod(R, 26, 26, 28, lambda i, *_: W.BLUE if i % 3 == 2 else DRILL, normal=Z)
    for j, (s, fx) in enumerate(((0.80, 640), (0.50, 330), (0.22, 20))):
        for m in (-1, 1):
            r = th.at(s, math.pi - m * 0.9, 0)
            a = 0.42 if m > 0 else -0.55
            f = around(a, 592, fx)
            kn = (r + f) / 2 + at((fx - r[0]) * 0.35, 170, m * 110)
            R = W.resample(np.array([hold(p, 560, 1120) for p in B.bezier([r, kn, (kn + f) / 2 + Y * 40, f], 50)]), 34)
            w.part = "leg"
            w.rod(R, 34, 34, 31, lambda i, *_: W.BLUE if i % 4 == 3 else DRILL if i < 5 else WASP, normal=Z, taper=lambda t: 1.35 - 0.6 * t)
    for m in (-1, 1):                                                      # wings, laid back
        for r0, tip, wd, n in ((0.62, at(-350, 1000, m * 480), 150, 11), (0.35, at(-120, 880, m * 520), 110, 8)):
            o = th.at(r0, m * 0.5, 10)
            tp = hold(tip, 600, 1100)
            g = W.unit(tp - o); L = float(np.linalg.norm(tp - o)); u = W.unit(np.cross(g, Y)) * m; nn = W.unit(np.cross(u, g))
            for i in range(n):
                t = (i + 0.5) / n
                ww = wd * math.sin(math.pi * (0.12 + 0.80 * t)) ** 0.7
                c = max(2, int(ww / 40))
                for q in range(c):
                    v = (q + 0.5) / c - 0.35
                    w.part = "wing"
                    w.plate(hold(o + g * L * t + u * v * ww * 1.6, 480, 1136), nn, g, (ww * 1.6 / c * 0.82, 18, L / n * 0.84), W.BLUE if (i + q) % 3 else WASP)
    return ab


def drill(w, ab):
    """Up, over, and straight down through the wood. The sheath is held out of the way, in two halves."""
    e = ab.path(1.0)
    top = at(-150, 610, 60)
    down = [top + (W.unit(at(-0.16, 0.985, 0.1)) * 450 - top) * t for t in np.linspace(0, 1, 6)]
    Q = [e, at(-640, 620, 90), at(-560, 480, 330), at(-190, 860, 330), top + at(-10, 170, 60), top]
    R = W.resample(np.array([hold(p, 640, 1110) for p in B.bezier(Q, 90)]), 33)
    w.part = "drill"
    w.rod(R, 44, 40, 32, lambda i, *_: W.BLUE if i % 3 == 2 else DRILL, normal=Z)
    S = W.resample(np.array([R[-1]] + [p for p in down[1:]]), 30)
    w.rod(S, 26, 26, 28, lambda i, *_: W.BLUE if i % 3 == 2 else DRILL, normal=Z)
    for m in (-1, 1):
        Q = [e + Z * m * 20, at(-820, 760, 60 + m * 120), at(-1010, 420, 60 + m * 190), at(-900, 40, 60 + m * 330), at(-760, -120, 60 + m * 520)]
        R = W.resample(np.array([hold(p, 640, 1110) for p in B.bezier(Q, 90)]), 36)
        w.part = "sheath"
        w.rod(R, 44, 36, 34, lambda i, *_: W.BLUE if i % 4 == 3 else DRILL, normal=Z)
    for q in range(9):                                                     # sawdust
        a = q * 0.7
        w.part = "dust"
        w.plate(hold(around(0.05 + 0.20 * math.cos(a), 612, -130 + 80 * math.sin(a)), 480, 1130), U1, X, (24, 24, 24), DRILL)


def fungus(w):
    """The log has other tenants."""
    for k, (a, x) in enumerate(((3.2, -520), (2.75, -180), (3.5, 160), (2.8, 480), (4.4, -300), (4.5, 330), (3.9, 640))):
        c = around(a, 560, x); o = W.unit(c - AX * (c @ AX))
        s = AX; u = W.unit(np.cross(s, o))
        for r in range(4):
            n = 4 + 2 * r
            for q in range(n):
                f = ((q + 0.5) / n - 0.5) * math.pi
                d = o * math.cos(f) + s * math.sin(f)
                w.part = "bracket"
                w.plate(hold(c + d * (40 + 42 * r), 480, 1130), W.unit(u + d * 0.15), d, (math.pi * (40 + 42 * r) / n * 0.86, 26, 38), W.BLUE if r == 2 else DRILL if k % 2 else WASP)


def build(w):
    ab = wasp(w)
    drill(w, ab)
    fungus(w)
    log(w)
    B.first(w, "eye", "head", "drill", "thorax", "belly", "feeler", "leg", "sheath", "wing", "dust", "bracket", "end", "bark", "wood")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "wasp": {"pos": at(420, 1060, 1000).tolist(), "target": at(20, 820, 60).tolist(), "fov": 100},
    "inside": {"pos": at(900, 60, 520).tolist(), "target": at(0, 20, -60).tolist(), "fov": 108},
    "end": {"pos": at(-1040, 460, 560).tolist(), "target": at(0, 200, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "ShelfStair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StarMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Morel", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ichneumon", "Mass"), ("Firefly", "Charge"), ("Longhorn", "Time"), ("Beetle", "Space"))]
HIVES = []
