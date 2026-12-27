#!/usr/bin/env python3
"""A short cut through space, a drum caught in mid-beat and a strip of paper folded eight times (FigureFlora).

    python3 Tools/Build/fabric_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from primer_figures import F, X, Y, spot
from small_figures import cord
from wild_figures import ROOM
import world as W

np = W.np


def short_cut():
    """A short cut through space, as every book about it draws it: two flat nets, one above the other, each sinking into a throat in its middle, and the two throats are one. Go in at the top and come out at the bottom, somewhere else. The crystal hangs in the throat."""
    f = Figure()
    up = W.unit(Y * 0.90 + F * 0.44)
    e1 = W.unit(X - up * float(X @ up))
    e2 = np.cross(up, e1)
    throat = 19.0

    def at(x, y, s):
        r = max(throat, math.hypot(x, y))
        return e1 * x + e2 * y + up * s * throat * 1.12 * math.acosh(r / throat)

    def square_on(x, y, s):
        r = max(throat * 1.02, math.hypot(x, y))
        slope = 1.12 / math.sqrt((r / throat) ** 2 - 1.0)
        return W.unit(up * s - (e1 * x + e2 * y) / r * slope)
    for q in range(20):          # the throat itself, a ring you can fly through
        a = (q + 0.5) * TAU / 20
        o = e1 * math.cos(a) + e2 * math.sin(a)
        f.plate(o * throat, o, up, (TAU * throat / 20 * 0.92, 3.0, 9.0), "throat", root=q % 5 == 0)
    step = 13.0
    for s in (1.0, -1.0):
        for q in range(16):          # out of the throat in smooth ribs, until the net takes over
            a = (q + 0.5) * TAU / 16
            for r0, r1 in ((20.4, 24.6), (25.2, 32.0)):
                p, z = at(r0 * math.cos(a), r0 * math.sin(a), s), at(r1 * math.cos(a), r1 * math.sin(a), s)
                m = (r0 + r1) / 2
                f.plate((p + z) / 2, square_on(m * math.cos(a), m * math.sin(a), s), W.unit(z - p), (3.8, 2.6, float(np.linalg.norm(z - p)) * 0.95), "rib")
        for q in range(24):
            a = (q + 0.5) * TAU / 24
            r = 34.0
            f.plate(at(r * math.cos(a), r * math.sin(a), s), square_on(r * math.cos(a), r * math.sin(a), s), W.unit(-e1 * math.sin(a) + e2 * math.cos(a)), (4.0, 2.6, TAU * r / 24 * 0.95), "rib")
        for k in range(-6, 7):          # the net, both ways
            for i in range(-6, 6):
                m = (i + 0.5) * step
                for way in (0, 1):
                    x, y = (m, k * step) if way == 0 else (k * step, m)
                    if math.hypot(x, y) < 37.0:
                        continue
                    dx, dy = (step / 2, 0.0) if way == 0 else (0.0, step / 2)
                    d = at(x + dx, y + dy, s) - at(x - dx, y - dy, s)
                    f.plate(at(x, y, s), square_on(x, y, s), W.unit(d), (3.4 if abs(k) < 6 else 5.0, 2.6 if abs(k) < 6 else 4.0, float(np.linalg.norm(d)) * 0.80), "net" if abs(k) < 6 else "hem")
    return f.finish(13.0, heart=ROOM)


def mid_beat():
    """The skin of a drum, stopped in the middle of a beat: a round net held at its rim, one half swollen up into a hill and the other sunk into a valley, with a straight line between them that never moves at all. The crystal hangs over the valley."""
    f = Figure()
    up = W.unit(Y * 0.80 + F * 0.60)
    e1 = W.unit(X - up * float(X @ up))
    e2 = np.cross(up, e1)
    big = 84.0
    shift = -e1 * 34.0          # the crystal is over the low half

    def lift(r, a):          # the second beat of a round drum: J1, as near as a short series gives it
        x = 3.8317 * r / big
        j = sum((-1) ** m / (math.factorial(m) * math.factorial(m + 1)) * (x / 2) ** (2 * m + 1) for m in range(14))
        return 58.0 * j * math.cos(a)

    def at(r, a):
        return shift * -1.0 + (e1 * math.cos(a) + e2 * math.sin(a)) * r + up * (lift(r, a) - 4.0)

    def square_on(r, a):
        d1 = at(r + 0.5, a) - at(max(0.0, r - 0.5), a)
        d2 = at(r, a + 0.5 / max(r, 3.0)) - at(r, a - 0.5 / max(r, 3.0))
        n = W.unit(np.cross(d1, d2))
        return n if float(n @ up) > 0 else -n
    rows = [12.0 * k for k in range(1, 7)]
    for r in rows:
        n = max(6, round(TAU * r / 9.6))
        for i in range(n):
            a = (i + 0.5) * TAU / n
            d = at(r, a + math.pi / n) - at(r, a - math.pi / n)
            f.plate(at(r, a), square_on(r, a), W.unit(d), (3.8, 2.8, float(np.linalg.norm(d)) * 0.93), "skin", root=(r == 36.0 and abs(math.cos(a) + 1.0) < 0.03))
    for k in range(24):
        a = k * TAU / 24
        for i in range(14):
            r = 6.0 + 78.0 * (i + 0.5) / 14
            if (k % 4 and r < 24.0) or (k % 2 and r < 48.0) or min(abs(r - q) for q in rows) < 1.5:
                continue
            d = at(r + 2.8, a) - at(r - 2.8, a)
            f.plate(at(r, a), square_on(r, a), W.unit(d), (3.4, 2.6, float(np.linalg.norm(d)) * 0.95), "skin")
    for i in range(56):          # the rim, which holds still
        a = (i + 0.5) * TAU / 56
        o = e1 * math.cos(a) + e2 * math.sin(a)
        c = -shift + o * (big + 1.0) - up * 4.0
        for z in (-9.0, 0.0):
            f.plate(c + up * z, o, np.cross(up, o), (8.4, 4.4, TAU * (big + 1.0) / 56 * 0.95), "rim")
    return f.finish(13.0, heart=ROOM)


def folded_eight_times():
    """A strip of paper folded in half eight times, always the same way, and then opened until every fold stands at a right angle. It makes a coastline of square bays that never crosses itself, and four of them would fill a floor. The strip stands on its edge, and the crystal is in one of the bays."""
    f = Figure()
    folds = []
    for _ in range(8):
        folds = folds + [1] + [-t for t in reversed(folds)]
    way, at = 0, np.zeros(2)
    line = [at.copy()]
    for t in folds + [0]:
        at = at + np.array([math.cos(way * math.pi / 2), math.sin(way * math.pi / 2)])
        line.append(at.copy())
        way += t
    line = np.array(line)
    size = 15.4
    lean = W.unit(F * 0.80 + Y * 0.50 + X * 0.18)
    e1 = W.unit(X - lean * float(X @ lean))
    e2 = np.cross(lean, e1)
    mids = (line[:-1] + line[1:]) / 2
    centre = mids.mean(axis=0)
    # the bay nearest the middle that no fold of paper runs through
    grid = [(x + 0.5, y + 0.5) for x in range(int(line[:, 0].min()), int(line[:, 0].max())) for y in range(int(line[:, 1].min()), int(line[:, 1].max()))]
    empty = min(grid, key=lambda c: 4.0 * sum(1 for m in mids if abs(m[0] - c[0]) + abs(m[1] - c[1]) < 0.6) + 0.35 * math.hypot(c[0] - centre[0], c[1] - centre[1]))
    c0 = np.array(empty)
    order = np.argsort([np.linalg.norm(m - c0) for m in mids])
    for i, (a, b) in enumerate(zip(line[:-1], line[1:])):
        p, q = (a - c0) * size, (b - c0) * size
        d = q - p
        m = (p + q) / 2
        along = W.unit(e1 * d[0] + e2 * d[1])
        for h in (-13.0, -4.0):
            f.plate(e1 * m[0] + e2 * m[1] + lean * h, W.unit(np.cross(along, lean)), along, (8.6, 3.0, size * 0.74), "paper", root=(i == order[0] and h > -10.0))
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "ShortCut": (short_cut, "two square nets one above the other, each sinking into a throat in its middle, and the two throats are one",
        "Somewhere else is only a few lengths away. Each element is its own plant."),
    "MidBeat": (mid_beat, "a round net held at its rim, one half swollen into a hill and the other sunk into a valley",
        "Listen: it is about to finish. Each element is its own plant."),
    "FoldedEightTimes": (folded_eight_times, "a strip standing on its edge, turning at right angles two hundred and fifty-five times into a coastline of square bays",
        "It was one strip of paper and a little patience. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
