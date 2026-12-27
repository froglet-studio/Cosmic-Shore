#!/usr/bin/env python3
"""Rock folded into waves, a crowned virus and a planet's shield bent back by the wind of its star (FigureFlora).

    python3 Tools/Build/section_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT
from orbit_figures import globe
from small_figures import cord
from wild_figures import ROOM, UP
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def block_axes(lean):
    """Across, up and toward you, for a block of land tipped a little so that its top shows."""
    ahead = W.unit(B * 0.94 + UP * lean)
    x = W.unit(A - ahead * float(A @ ahead))
    up = np.cross(ahead, x)
    return x, up if float(up @ UP) > 0 else -up, ahead


def folded_rock():
    """Rock folded into waves: a square block of land whose beds, laid down flat, have been pushed from both ends until they buckle into a high arch and a trough, bed lying in bed, all of them showing on the cut face. The crystal is under the arch, where the lowest bed has lifted off."""
    f = Figure()
    x, up, ahead = block_axes(0.34)
    half = 92.0
    first = True

    def bed(u, j):
        return 34.0 * math.cos((u + 4.0) / 29.0) * (1.0 - 0.05 * j) + 13.0 * j - 12.0
    for j in range(5):
        us = np.linspace(-half, half, 1200)
        ys = np.array([bed(u, j) for u in us])
        ends = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(us), np.diff(ys)))])
        n = round(ends[-1] / 9.6)
        thick = (8.6, 5.0, 9.4, 5.6, 8.6)[j]
        for i in range(n):
            k0, k, k1 = (min(1199, int(np.searchsorted(ends, ends[-1] * (i + e) / n))) for e in (0.03, 0.5, 0.97))
            p = x * us[k] + up * ys[k]
            e = W.unit(x * (us[k1] - us[k0]) + up * (ys[k1] - ys[k0]))
            nrm = np.cross(e, ahead)
            nrm = nrm if float(nrm @ up) > 0 else -nrm
            rows = 5 if j in (0, 4) else 1          # only the lowest and the highest bed are seen from inside or above
            for q in range(rows):
                z = 27.0 - 11.0 * q
                near = first and j == 0 and q == 2 and abs(us[k]) < 12
                f.plate(p + ahead * z, nrm, e, (10.4 if rows > 1 else 9.0, thick, ends[-1] / n * 0.95), "hard bed" if j % 2 == 0 else "soft bed", root=near)
                first = first and not near
            if rows == 1:
                f.plate(p - ahead * 17.0, nrm, e, (9.0, thick, ends[-1] / n * 0.95), "soft bed" if j % 2 else "hard bed")
    return f.finish(13.0, heart=ROOM)


def crowned_ball():
    """A virus as every newspaper drew it: a round ball studded all over with short stalks, each ending in a three-lobed knob, the crystal inside."""
    f = Figure()
    globe(f, A * 0.0, 46.0, "coat", root=True)
    n = 34
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        a = i * W.GOLDEN
        d = W.unit(A * math.cos(a) * math.sqrt(1 - y * y) + UP * y + B * math.sin(a) * math.sqrt(1 - y * y))
        s1 = W.unit(np.cross(d, UP + A * 0.37))
        s2 = np.cross(d, s1)
        for k in range(2):
            f.plate(d * (52.5 + 8.4 * k), s1, d, (4.6, 4.6, 8.0), "stalk")
        for k in range(3):
            b = k * TAU / 3 + i
            o = s1 * math.cos(b) + s2 * math.sin(b)
            f.plate(d * 70.5 + o * 5.4, d, o, (7.4, 7.0, 7.4), "crown")
    return f.finish(13.0, heart=ROOM)


def wind_shadow():
    """A planet's shield bent back by the wind of its star: a round planet with the crystal in it, closed loops standing off it on both sides, squeezed close on the side the wind comes from, drawn out into a long tail behind, and one bowed line in front where the wind first meets it."""
    f = Figure()
    F = W.unit(NEAR * 0.97 + UP * 0.10)
    X = W.unit(RIGHT - F * float(RIGHT @ F))
    Y = np.cross(X, F)
    Y = Y if float(Y @ UP) > 0 else -Y
    globe(f, A * 0.0, 17.0, "planet", root=True)
    for big in (1.0, 1.75, 2.6):          # the loops, flat, as the book draws them
        # the lines of a bar magnet, let out of the poles: short and blunt toward the wind, long away from it
        for L, pull, part in ((19.0 * big + 7.0, -1.0, "day side"), (24.0 * big + 6.0, 1.65, "night side")):
            t0 = math.asin(math.sqrt(17.0 / L))
            pts = [X * pull * L * math.sin(t) ** 3 + Y * L * math.sin(t) ** 2 * math.cos(t) * 1.15 for t in np.linspace(t0, math.pi - t0, 400)]
            cord(f, pts, 3.4, 3.0, part, step=8.8)
    for s in (1.0, -1.0):          # open lines, streaming away behind
        for k in range(4):
            pts = [X * (-14.0 + 128.0 * v) + Y * s * (47.0 + 9.0 * k + 6.0 * math.sin(v * 3.0) - 10.0 * (1 - v) ** 3) for v in np.linspace(0.0, 1.0, 300)]
            cord(f, pts, 3.4, 3.0, "tail", step=8.8)
    for turn in (0.0, 0.62, -0.62):          # the bow wave
        pts = [X * (-66.0 + 58.0 * abs(v) ** 2.0 + 14.0 * abs(v) ** 4) + (Y * math.cos(turn) + F * math.sin(turn)) * 88.0 * v for v in np.linspace(-1.0, 1.0, 500)]
        cord(f, pts, 5.6, 4.0, "bow wave", step=8.8)
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "FoldedRock": (folded_rock, "a square block of land whose beds of rock have buckled into a high arch and a trough, one lying in another",
        "It was flat once. Somebody leaned on it. Each element is its own plant."),
    "CrownedBall": (crowned_ball, "a round ball studded all over with short stalks, each one ending in a knob of three lobes",
        "Keep two arms' lengths between you. Each element is its own plant."),
    "WindShadow": (wind_shadow, "a planet inside nested loops, squeezed flat on one side and drawn out into a long tail on the other, with a bow wave in front",
        "You would never know there was a wind, from in here. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
