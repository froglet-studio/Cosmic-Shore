#!/usr/bin/env python3
"""From the terrace and the wood: a papaya tree, a bonsai pine, dry poppy heads and chanterelles (FigureFlora).

    python3 Tools/Build/steps_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from bowl_figures import FACE, X, rind
from flora_figure import TAU, Figure
from market_figures import bent
from openwork_figures import bar
from root_figures import lathe
from wild_figures import ROOM, UP
import world as W

np = W.np


def cut(f, at, d, n, outline, size, part, row=7.6, wide=10.5, droop=0.0):
    """A leaf laid in rows and cut to a closed outline of (across, along) pairs; `droop` bends it away from n toward its rim."""
    d = W.unit(d - n * float(np.dot(d, n)))
    s = np.cross(d, n)
    ys = [y for _, y in outline]
    steps = max(1, round((max(ys) - min(ys)) * size / row))
    high = (max(ys) - min(ys)) / steps
    for i in range(steps):
        y = min(ys) + (i + 0.5) * high
        xs = sorted(x0 + (y - y0) * (x1 - x0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(outline, outline[1:] + outline[:1]) if (y0 > y) != (y1 > y))
        for a, b in zip(xs[::2], xs[1::2]):
            if (b - a) * size < 4.5:
                continue
            m = max(1, round((b - a) * size / wide))
            for k in range(m):
                p = (s * (a + (b - a) * (k + 0.5) / m) + d * y) * size
                slope = 2.0 * droop / size
                f.plate(at + p - n * droop * float(np.dot(p, p)) / size, W.unit(n + p * slope), W.unit(d - n * slope * float(np.dot(p, d))), ((b - a) * size / m * 0.92, 1.8, high * size * 0.92), part)


def papaya():
    """A papaya tree: one straight scarred trunk with no branches, its fruit crowded round the top like a collar, and over them a crown of long bare stalks, each ending in one great fingered leaf."""
    f = Figure()
    axis = -FACE * 34.0
    lathe(f, *bent([axis - UP * 118.0, axis - UP * 106.0, axis - UP * 60.0, axis - UP * 10.0, axis + UP * 40.0], [16.0, 12.0, 10.0, 9.0, 7.0], 8.8), 9, 2.8, "trunk", fill=0.86, root=True)
    lathe(f, *bent([axis + FACE * 8.0 + UP * 32.0, axis + FACE * 22.0 + UP * 33.0, UP * 25.0], [2.4, 2.2, 2.2], 7.0), 5, 1.8, "stalk")
    rind(f, UP * 0.0, W.unit(-UP - FACE * 0.05), [(-27.0, 5.0), (-23.0, 13.0), (-8.0, 22.0), (10.0, 23.0), (25.0, 15.0), (33.0, 4.0)], 15, "fruit", lobes=5, deep=0.05, door=-FACE)
    for k in range(11):          # the others, crowded round the trunk
        a = 0.55 + k * TAU / 12.5 + (0.12 if k % 2 else 0.0)
        o = FACE * math.cos(a) + X * math.sin(a)
        s = (0.92, 0.66, 0.84, 0.72)[k % 4]
        low = (-2.0, 24.0, -14.0, 16.0)[k % 4]
        c = axis + o * (11.0 + 21.0 * s) + UP * low
        ax = W.unit(-UP + o * 0.18)
        rind(f, c, ax, [(-24.0 * s, 4.0), (-19.0 * s, 13.0 * s), (-2.0, 19.5 * s), (13.0 * s, 17.0 * s), (24.0 * s, 10.0 * s), (30.0 * s, 3.0)], 11, "fruit", lobes=5, deep=0.05)
        top = c - ax * 24.0 * s
        bar(f, axis + o * 8.0 + UP * (float(np.dot(top, UP)) + 4.0), top, o, 3.0, 3.0, "stalk", fill=1.0)
    lobe = ((0.0, 1.0), (1.0, 0.92), (-1.0, 0.92), (1.95, 0.72), (-1.95, 0.72))
    for k in range(9):          # the crown
        a = k * TAU / 9 + 0.25
        o = FACE * math.cos(a) + X * math.sin(a)
        rise = 34.0 + 22.0 * (k % 3)
        line, r = bent([axis + UP * 40.0 + o * 4.0, axis + UP * (44.0 + rise * 0.7) + o * 24.0, axis + UP * (40.0 + rise) + o * 62.0], [2.6, 2.2, 1.8], 8.5)
        for p, q, w in zip(line[:-1], line[1:], r):
            bar(f, p, q, W.unit(np.cross(q - p, np.cross(UP, o))), w * 1.7, w * 1.4, "stalk")
        foot = line[-1]
        n = W.unit(UP * 0.85 + o * 0.52)
        d = W.unit(o - UP * 0.55)
        d = W.unit(d - n * float(np.dot(d, n)))
        s = np.cross(d, n)
        for b, long in lobe:          # five fingers, each with teeth of its own
            g = d * math.cos(b) + s * math.sin(b)
            out = [(0.05, 0.10), (0.13, 0.40), (0.34, 0.52), (0.20, 0.62), (0.26, 0.78), (0.09, 0.86), (0.0, 1.0)]
            cut(f, foot, g, n, out + [(-x, y) for x, y in out[-2::-1]], 46.0 * long, "leaf", row=7.8, droop=0.28)
    return f.finish(12.0, heart=ROOM)


def bonsai():
    """A bonsai pine: a short thick trunk bent twice on spreading roots, tapering fast, with bare elbowed branches each carrying one flat cloud of needles, the largest lowest."""
    f = Figure()
    bend = [-X * 14.0 - UP * 84.0, -X * 18.0 - UP * 66.0, -X * 36.0 - UP * 40.0, -X * 42.0 - UP * 14.0, -X * 28.0 + UP * 16.0, X * 2.0 + UP * 36.0, X * 14.0 + UP * 58.0, X * 4.0 + UP * 80.0]
    P, r = bent([p - FACE * 8.0 for p in bend], [19.0, 15.0, 12.5, 11.0, 9.5, 8.0, 6.0, 4.0], 8.5)
    lathe(f, P, r, 10, 3.0, "trunk", root=True)
    for k in range(7):          # the roots, gripping
        a = k * TAU / 7 + 0.3
        o = X * math.cos(a) + FACE * math.sin(a)
        far = 44.0 + 12.0 * math.sin(k * 2.3)
        line, w = bent([P[0] + o * 12.0 + UP * 6.0, P[0] + o * 26.0 - UP * 3.0, P[0] + o * far - UP * 9.0], [7.0, 5.0, 2.4], 8.0)
        for p, q, wide in zip(line[:-1], line[1:], w):
            bar(f, p, q, W.unit(np.cross(q - p, np.cross(UP, o))), wide * 1.5, wide, "root")
    clouds = ((2, -X * 98.0 - UP * 22.0 + FACE * 6.0, 40.0), (5, X * 62.0 + UP * 8.0 + FACE * 10.0, 46.0), (6, -X * 72.0 + UP * 40.0 - FACE * 14.0, 33.0), (9, X * 70.0 + UP * 58.0 - FACE * 12.0, 32.0), (4, -X * 26.0 - UP * 4.0 - FACE * 62.0, 30.0), (len(P) - 1, X * 4.0 + UP * 88.0 - FACE * 8.0, 36.0))
    for i, c, big in clouds:
        p = P[min(i, len(P) - 1)]
        if i < len(P) - 1:
            way = c - p
            line, w = bent([p + W.unit(way) * 8.0, p + way * 0.42 + UP * 7.0, p + way * 0.62 - UP * 5.0, c - W.unit(way) * big * 0.25 - UP * 3.0], [4.4, 3.8, 3.2, 2.6], 8.0)
            lathe(f, line, w, 6, 2.0, "branch")
        rind(f, c, UP, [(-2.0, 3.0), (0.0, big * 0.98), (big * 0.18, big * 0.90), (big * 0.34, big * 0.62), (big * 0.42, big * 0.28), (big * 0.43, 3.0)], max(12, round(TAU * big / 10.5)), "needles", lobes=7, deep=0.10, turn=c[0] * 0.1)
        for k in range(round(big * 1.5)):          # needles stood up in tufts
            a, q = k * W.GOLDEN, math.sqrt((k + 0.5) / (big * 1.5))
            o = X * math.cos(a) + FACE * math.sin(a)
            h = big * 0.43 * math.sqrt(max(0.0, 1.0 - q * q))
            m = c + o * big * 0.93 * q + UP * (h + 3.0)
            bar(f, m, m + W.unit(UP + o * q * 0.9) * 6.0, o, 3.0, 3.0, "tuft", fill=1.0)
    return f.finish(12.0, heart=ROOM)


def poppy_head():
    """Dry poppy heads: round ribbed boxes on long thin stems, each with a narrow waist ring below and on top a flat star-rayed lid with a scalloped rim, and a row of little windows under it."""
    f = Figure()
    for c, s, lean, foot in ((UP * 0.0, 1.0, 0.0, X * 10.0), (-X * 72.0 - UP * 30.0 - FACE * 14.0, 0.78, -0.18, -X * 14.0), (X * 66.0 - UP * 46.0 - FACE * 8.0, 0.70, 0.22, X * 24.0), (X * 38.0 + UP * 48.0 - FACE * 30.0, 0.62, 0.12, X * 18.0)):
        ax = W.unit(UP + X * lean + FACE * 0.34)
        rind(f, c, ax, [(-34.0 * s, 6.5 * s), (-29.0 * s, 13.0 * s), (-16.0 * s, 25.0 * s), (2.0 * s, 31.0 * s), (18.0 * s, 26.0 * s), (25.0 * s, 19.0 * s)], 20 if s == 1.0 else 15, "box", lobes=10, deep=0.05, door=-FACE if s == 1.0 else None)
        u = W.unit(np.cross(ax, FACE))
        v = np.cross(ax, u)
        way = lambda a: u * math.cos(a) + v * math.sin(a)
        for i in range(10):          # posts between the windows, then the lid
            a = i * TAU / 10
            o = way(a)
            bar(f, c + ax * 25.0 * s + o * 18.0 * s, c + ax * 34.0 * s + o * 18.0 * s, o, 2.8 * s, 2.0, "post", fill=1.0)
            for q0, q1, w in ((3.0, 12.0, 3.4), (12.0, 21.5, 6.4), (21.5, 31.0, 8.6)):
                p, q = c + ax * (37.5 - 0.0035 * q0 * q0 * 0.6) * s + o * q0 * s, c + ax * (37.5 - 0.0035 * q1 * q1 * 0.6) * s + o * q1 * s
                bar(f, p, q, ax, w * s, 2.6, "ray", root=False)
            p = c + ax * 35.6 * s + o * 32.0 * s
            bar(f, p, p + W.unit(o + ax * 1.4) * 8.0 * s, o, 11.0 * s, 2.4, "scallop", fill=1.0)
        neck = c - ax * 36.0 * s
        for i in range(8):          # the waist ring
            a0, a1 = i * TAU / 8, (i + 1) * TAU / 8
            bar(f, neck + way(a0) * 9.0 * s, neck + way(a1) * 9.0 * s, ax, 3.4, 3.0, "ring")
        end = foot * 0.45 - UP * 142.0 - FACE * 22.0
        line, r = bent([neck - ax * 2.0, neck - ax * 20.0, (neck + end) / 2 + X * lean * 26.0, end], [3.4 * s + 0.8, 3.0, 3.0, 3.4], 9.0)
        lathe(f, line, r, 5, 2.0, "stem", root=s == 1.0)
    return f.finish(12.0, heart=ROOM)


def chanterelle():
    """Chanterelles: a family of trumpets, stem and cap in one sweep, the lip thrown into waves and turned down, and outside long blunt ridges that fork as they climb."""
    f = Figure()
    for k, (foot, top, big, tilt, waves) in enumerate(((-UP * 100.0, UP * 10.0, 47.0, X * 0.05 + FACE * 0.10, 5), (-UP * 97.0 - X * 16.0 + FACE * 4.0, -X * 74.0 - UP * 20.0 + FACE * 10.0, 32.0, -X * 0.30 + FACE * 0.05, 4), (-UP * 97.0 + X * 15.0 + FACE * 4.0, X * 66.0 - UP * 42.0 + FACE * 14.0, 26.0, X * 0.34 + FACE * 0.05, 4))):
        ax = W.unit(UP + tilt)
        u = W.unit(np.cross(ax, FACE))
        v = np.cross(ax, u)
        long = float(np.linalg.norm(top - foot))
        prof = ((0.0, 0.17), (0.18, 0.13), (0.38, 0.17), (0.56, 0.28), (0.72, 0.46), (0.86, 0.70), (0.95, 0.90), (0.94, 1.04))          # how far along, how wide
        many = max(10, round(TAU * big * 0.62 / 10.0))

        def at(i, a):
            t, w = prof[i]
            spine = foot + (top - foot) * t + (ax * long * t - (top - foot) * t) * t * 0.5
            o = u * math.cos(a) + v * math.sin(a)
            wave = math.sin(waves * a + k) * big * 0.16 * max(0.0, w - 0.4)
            return spine + o * (w * big * (1.0 + 0.10 * max(0.0, w - 0.4) * math.cos(2 * a + k))) + ax * wave

        rough = np.array([(h * long, w * big, 0.0) for h, w in prof])
        walk = W.resample(rough, 8.6)
        near = [min(range(len(walk)), key=lambda i: float(np.linalg.norm(walk[i] - q))) for q in rough]          # where the old corners fell
        prof = [(h / long, w / big) for h, w, _ in walk]
        for i in range(len(prof) - 1):
            m = many if prof[i + 1][1] > 0.42 else max(6, round(many * 0.42))
            for j in range(m):
                a = (j + 0.5 * (i % 2)) * TAU / m
                h = TAU / m / 2
                p, q = at(i, a), at(i + 1, a)
                across = (at(i, a + h) - at(i, a - h) + at(i + 1, a + h) - at(i + 1, a - h)) / 2
                bar(f, p, q, W.unit(np.cross(across, q - p)), float(np.linalg.norm(across)) * 0.92, 2.2, "cap" if prof[i][1] > 0.27 else "stem", root=k == 0 and i == 0 and j == 0)
        ridges = 10 if big > 40 else 7
        for j in range(ridges):          # the ridges, one below, two above
            a = j * TAU / ridges + 0.2
            for i in range(near[2], near[6]):
                fork = 0.17 * min(1.0, max(0.0, (i - near[3]) / max(1, near[5] - near[3])))
                for e in ((-fork, fork) if fork * prof[i][1] * big > 2.0 else (0.0,)):
                    p, q = at(i, a + e * 0.8), at(i + 1, a + e)
                    o = W.unit(W.unit(np.cross(np.cross(q - p, ax), q - p)))
                    o = o if float(np.dot(o, ax)) < 0 else -o
                    bar(f, p + o * 3.6, q + o * 3.6, o, 2.2, 4.2, "ridge")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Papaya": (papaya, "one straight scarred trunk, fruit crowded round its top like a collar, under a crown of long stalks and fingered leaves",
        "It is not a tree, strictly. It is an herb that got carried away. Each element is its own plant."),
    "Bonsai": (bonsai, "a short thick trunk bent twice on gripping roots, with bare elbowed branches each carrying one flat cloud of needles",
        "Three hundred years old, and it has been told no every spring. Each element is its own plant."),
    "PoppyHead": (poppy_head, "round ribbed boxes on long thin stems, each under a flat rayed lid with a scalloped rim and small windows below it",
        "A pepper pot that waits for the wind to do the shaking. Each element is its own plant."),
    "Chanterelle": (chanterelle, "a family of trumpets with wavy turned down lips and blunt forked ridges running up the outside",
        "It smells of apricots, and nobody will tell you where they found it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
