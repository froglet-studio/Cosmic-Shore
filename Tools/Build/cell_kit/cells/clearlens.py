"""The lens of an eye, with a slice out of it: skins inside skins of long clear cells, meeting in a letter Y, and the core for the oldest part.

New cells are added on the outside all through life and none are ever taken away, so the middle of the lens was made before its owner was born. The front
Y and the back Y are upside down to one another, and each cell runs from an arm of one to an arm of the other.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball

KEY = "clearlens"
SEED = 1321
NAME = "As Old as You Are"
DESCRIPTION = "The lens of an eye, with a slice taken out so that you can get in. It is made of cells as long as your eyelashes, laid side by side in skins, one skin over another. To be clear they had to throw everything away, even the part that says how to mend yourself. So nobody ever repairs it and nobody ever takes any of it out. The skins only go on. The outside is from this year. The middle was there before you were born, and it has seen everything you have. Fly in through the slice and follow one cell from the front of the eye to the back."
ORIGIN = {
    "maker": "cells that gave up everything inside them, to let the light through",
    "today": "every prism in a cell is as old as every other",
    "needs": "a body that only ever adds skins: prisms that show their age by colour, oldest at the middle",
}
YOUNG, MIDDLE, OLD = W.TEAMS
UP = W.unit([0.0, 1.0, 0.08])
N = W.unit([0.62, 0.20, 0.76])                                               # the way the eye is looking
X = W.unit(np.cross(UP, N))
Y = np.cross(N, X)
ARM = 0.72                                                                   # how far down from the pole an arm of the Y reaches
SLICE = 2.62                                                                 # the middle of the slice, round N


def at(R, H, th, f):
    """On a skin R wide and H deep: th down from the front pole, f round it."""
    return (X * math.cos(f) + Y * math.sin(f)) * R * math.sin(th) + N * H * math.cos(th)


def nrm(R, H, th, f):
    return W.unit((X * math.cos(f) + Y * math.sin(f)) * math.sin(th) / R + N * math.cos(th) / H)


def apart(f, g):
    return abs((f - g + math.pi) % math.tau - math.pi)


def fibre(R, H, sector, u, n=90):
    """One cell: from an arm of the front Y, over the edge of the lens, to an arm of the back one, which lies half way between two. Neighbours never cross."""
    turn = 1 if sector % 2 == 0 else -1
    a0 = math.pi / 2 + math.tau * ((sector + 1) // 2) / 3                    # the arm it starts from
    ball_ = lambda th, f: np.array([math.sin(th) * math.cos(f), math.sin(th) * math.sin(f), math.cos(th)])
    S, Q, E = ball_(ARM * (1 - u), a0), ball_(math.pi / 2, a0 + turn * math.pi / 3 * u), ball_(math.pi - ARM * u, a0 + turn * math.pi / 3)
    out = []
    for a, b in ((S, Q), (Q, E)):
        g = math.acos(max(-1.0, min(1.0, float(a @ b))))
        for t in np.linspace(0, 1, n // 2, endpoint=b is E):
            p = (a * math.sin((1 - t) * g) + b * math.sin(t * g)) / math.sin(g)
            out.append((math.acos(max(-1.0, min(1.0, p[2]))), math.atan2(p[1], p[0])))
    return out


def shell(w, R, H, each, dom, part, slice_half):
    """One skin: six fans of cells side by side, each as wide as the room it has, and the two letter Ys left between their ends."""
    for sector in range(6):
        lines = [fibre(R, H, sector, 0.004 + 0.992 * k / (2 * each)) for k in range(2 * each + 1)]
        solid = [np.array([at(R, H, th, f) for th, f in line]) for line in lines]
        for k in range(each):
            P, left, right = solid[2 * k + 1], solid[2 * k], solid[2 * k + 2]
            run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
            n = int((run[-1] - 30) / 54)
            for q in range(n):
                m = int(np.argmin(abs(run - (15 + (run[-1] - 30) * (q + 0.5) / n))))
                m = min(max(m, 1), len(P) - 2)
                th, f = lines[2 * k + 1][m]
                if apart(f, SLICE) < slice_half and math.sin(th) > 0.10:
                    continue
                o, go = nrm(R, H, th, f), W.unit(P[m + 1] - P[m - 1])
                near = [float(np.linalg.norm(side - P[m], axis=1).min()) for side in (left, right)]
                wide = 2 * min(near) * 0.86
                if wide < 13:
                    continue
                w.part = part
                w.plate(P[m], o, go, (min(wide, 74), 10, (run[-1] - 30) / n * 0.90), W.BLUE if k % 5 == 4 else dom)
    for back in (0, 1):                                                      # the seams
        for m in range(3):
            f = math.pi / 2 + math.tau * m / 3 + back * math.pi / 3
            if apart(f, SLICE) < slice_half:
                continue
            w.part = "seam"
            w.rod([at(R + 20, H + 20, (math.pi - th) if back else th, f) for th in np.linspace(0.04, ARM, 10)], 17, 13, 40, W.BLUE,
                  normal=lambda p: W.unit((p - N * float(p @ N)) / R ** 2 + N * float(p @ N) / H ** 2))


def build(w):
    shell(w, 930, 640, 15, YOUNG, "young", 0.80)
    shell(w, 760, 560, 12, MIDDLE, "middle", 0.62)
    shell(w, 590, 486, 10, OLD, "old", 0.42)
    for i in range(60):                                                      # the threads that hold it up and pull it into focus
        f = math.tau * i / 60
        s = (-1, 0, 1)[i % 3]
        w.part = "thread"
        w.rod([at(948, 640, math.pi / 2 - 0.10 * s, f) + (X * math.cos(f) + Y * math.sin(f)) * 190 * t - N * 22 * s * t for t in np.linspace(0, 1, 4)], 9, 9, 30, OLD)
    n = 90
    for i in range(n):                                                       # what the threads pull on
        f = math.tau * i / n
        o = X * math.cos(f) + Y * math.sin(f)
        w.part = "band"
        for s in (-1, 1):
            w.plate(o * 1146 + N * s * 34, o, np.cross(N, o), (52, 13, math.tau * 1146 / n * 0.86), MIDDLE if i % 6 else W.BLUE)
    for i in range(54):                                                      # the coloured part, in front, with a frill at its edge
        f = math.tau * i / 54
        o = X * math.cos(f) + Y * math.sin(f)
        long = 846 - 26 * (i % 2)
        w.part = "iris"
        w.rod([o * (560 + (long - 560) * t) + N * (742 - 46 * t + 14 * math.sin(5 * t + 2 * i)) for t in np.linspace(0, 1, 8)], 40, 9, 44, W.BLUE if i % 6 == 3 else MIDDLE, normal=N,
              taper=lambda t: 0.80 + 0.45 * t)
        w.part = "frill"
        w.plate(o * 536 + N * 744, N, o, (math.tau * 536 / 54 * 0.86, 16, 26), OLD)
    for i in range(34):                                                      # the youngest cells, which still have their middles
        f = math.tau * i / 34
        if apart(f, SLICE) < 0.85:
            continue
        th = math.pi / 2 + 0.16 * math.sin(3 * f)
        o = nrm(930, 640, th, f)
        x, y = W.tangent_pair(o)
        ball(w, at(966, 672, th, f), ((o, 0.6), (N, 1.5), (np.cross(N, o), 1.0)), 24, 14, "young middle", OLD, lambda q: False, 11)
    e = setting.Empty(w, X * math.cos(SLICE) + Y * math.sin(SLICE), 330)
    for k, p in enumerate(e.places(34, 40, 130, high=1000)):                            # drops of the water it lies in
        d = W.unit(np.array([math.sin(3 * k), math.cos(2 * k), math.sin(5 * k)]))
        x, y = W.tangent_pair(d)
        ball(w, p, ((d, 1.0), (x, 1.0), (y, 1.0)), 20, 14, "drop", YOUNG, lambda q: q[2] > 0.7, 11)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 930), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "old", "middle", "young", "seam", "frill", "iris", "thread", "band", "young middle", "drop")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SIDE = X * math.cos(SLICE) + Y * math.sin(SLICE)
SHOTS = {
    "slice": eye(SIDE * 1130 + N * 80, N * 0, 108, N),
    "front": eye(N * 1130 + SIDE * 160, N * 0, 104),
    "three quarters": eye(SIDE * 960 + N * 420, -N * 60, 100, N),
    "back": eye(-N * 1080 + SIDE * 260, N * 0, 104),
}
PARTS = {"nucleus": "Microscope", "membrane": "Observatory", "cytoplasm": ("Tenfold", "even"), "sky": "Eyepieces"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Allium", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Snowdrop", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.3},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Squid", "Mass"), ("Dragonfly", "Space"), ("Turtle", "Time"), ("Mantid", "Charge"))]
HIVES = []
