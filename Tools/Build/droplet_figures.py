#!/usr/bin/env python3
"""What lives in one drop of pond and one of sea: two ladder-joined threads, a tree of vases and a cluster of shells (FigureFlora).

    python3 Tools/Build/droplet_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

All three drift, so they need no ground. Written into the game by author_figure_flora_assets.py. The crystal is at the
origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from curious_figures import square_to
from flora_figure import TAU, Figure, polar
from garden_figures import frame
from openwork_figures import bar
from showy_figures import ring
from wild_figures import ROOM, UP
import world as W

GOLD = 2.39996


def spirogyra():
    """Spirogyra: two clear threads side by side, a green ribbon winding up inside each, joined by the bridges they cross to meet."""
    f = Figure()
    H, R, turns, cells = 150.0, 14.0, 6.0, 3
    sides = (polar(1.0, 0.0), polar(1.0, math.pi))

    def spine(s, v):                                             # the two threads lean together in the middle and apart at the ends
        y = H * (v - 0.44)
        return sides[s] * (27.0 + 8.0 * (2 * v - 0.9) ** 2) + UP * y + polar(9.0 * math.sin(4.4 * v + 0.4 + 1.2 * s), math.pi / 2)

    def at(s, v, u, r):
        d = W.unit(spine(s, min(1.0, v + 0.01)) - spine(s, max(0.0, v - 0.01)))
        x, z = frame(d)
        return spine(s, v) + ring(d, x, z, u) * r, ring(d, x, z, u), d
    for s in (0, 1):
        n = 104
        for i in range(n):                                       # the ribbon
            v0, v1 = i / n, (i + 1) / n
            p, out, _ = at(s, v0, TAU * turns * v0 * (1 - 2 * s), R - 2.6)
            q, _, _ = at(s, v1, TAU * turns * v1 * (1 - 2 * s), R - 2.6)
            bar(f, p, q, out, 7.6, 1.6, "ribbon", i % 34 == 0)
            if i % 9 == 4:                                       # a bright bead every so often along it
                f.plate((p + q) / 2 - out * 2.6, out, W.unit(q - p), (3.4, 3.0, 3.4), "bead")
        for j in range(cells + 1):                               # the walls between the cells
            m = 14
            for i in range(m):
                p, out, d = at(s, j / cells, (i - 0.5) * TAU / m, R + 0.6)
                q, _, _ = at(s, j / cells, (i + 0.5) * TAU / m, R + 0.6)
                bar(f, p, q, out, 2.6, 1.5, "wall")
        for i in range(5):                                       # and the clear side of the thread, only its edges drawn
            for j in range(cells * 5):
                v0, v1 = j / (cells * 5), (j + 1) / (cells * 5)
                p, out, _ = at(s, v0, (i + 0.5) * TAU / 5, R + 0.6)
                q, _, _ = at(s, v1, (i + 0.5) * TAU / 5, R + 0.6)
                bar(f, p, q, out, 1.2, 1.0, "edge", fill=0.80)
        for e, v in ((-1, 0.0), (1, 1.0)):                       # round ends
            for (r0, h0), (r1, h1) in (((R + 0.4, 0.6), (R * 0.72, 5.4)), ((R * 0.72, 5.4), (R * 0.22, 7.6))):
                for i in range(7):
                    p, out, d = at(s, v, i * TAU / 7, r0)
                    q, _, _ = at(s, v, i * TAU / 7, r1)
                    bar(f, p + d * (e * h0), q + d * (e * h1), out + d * e, 3.4 if r0 > R else 2.2, 1.2, "wall")
    for v in (0.22, 0.62, 0.80):                                 # the bridges
        a, b = spine(0, v), spine(1, v)
        d = W.unit(b - a)
        x, z = frame(d)
        a, b = a + d * (R + 0.4), b - d * (R + 0.4)
        parts = max(2, int(float(W.np.linalg.norm(b - a)) / 8.0))
        for i in range(8):
            o = ring(d, x, z, i * TAU / 8)
            for k in range(parts):
                p, q = a + (b - a) * (k / parts), a + (b - a) * ((k + 1) / parts)
                fat = lambda t: 5.6 + 1.8 * abs(2 * t - 1)
                bar(f, p + o * fat(k / parts), q + o * fat((k + 1) / parts), o, 2.6, 1.1, "bridge")
    return f.finish(12.0, heart=ROOM)


def dinobryon():
    """A Dinobryon: a tree made of vases, each new one standing in the lip of the last, two to a lip while there is room."""
    f = Figure()
    H = 46.0
    shape = ((0.0, 0.8), (0.30, 2.2), (0.50, 7.6), (0.70, 9.0), (0.86, 7.0), (0.97, 8.6))          # a point, a belly, a neck, a flared lip
    m = 8

    def vase(base, axis, turn, root):
        axis = W.unit(axis)
        x, z = frame(axis)
        for j in range(len(shape) - 1):
            (h0, r0), (h1, r1) = shape[j], shape[j + 1]
            for i in range(m):
                o = ring(axis, x, z, turn + i * TAU / m)
                p, q = base + axis * (H * h0) + o * r0, base + axis * (H * h1) + o * r1
                bar(f, p, q, o, TAU * (r0 + r1) / 2 / m * 0.62 + 0.4, 1.3, "vase", root and i == 0 and j == 0)
        for i in range(12):                                      # one closed rim, so that it is a vase and not a flower
            e, e2 = ring(axis, x, z, turn + (i - 0.5) * TAU / 12), ring(axis, x, z, turn + (i + 0.5) * TAU / 12)
            bar(f, base + axis * H + e * 9.6, base + axis * H + e2 * 9.6, axis + (e + e2) / 2 * 0.5, 2.6, 1.5, "lip")
        for i in range(2):                                       # two small golden plates inside, and a thread out of the top
            o = ring(axis, x, z, turn + 0.5 + i * math.pi)
            f.plate(base + axis * (H * 0.54) + o * 3.8, o, axis, (3.6, 1.6, 11.0), "gold")
        return base + axis * (H * 0.92), axis

    def grow(base, axis, plane, depth, turn, root=False):
        top, axis = vase(base, axis, turn, root)
        if depth == 0:
            return
        side = square_to(plane, axis)
        for s in (-1, 1):
            if depth == 1 and s == (1 if turn > 2.0 else -1):    # the last round fills only every other lip
                continue
            lean = 0.60 if depth == 2 else 0.42
            grow(top + side * (4.4 * s), axis + side * (lean * s), W.np.cross(axis, side) + side * 0.35, depth - 1, turn + 1.3)
    top, axis = vase(UP * -62.0, UP, 0.0, True)
    side = polar(1.0, 0.0)
    for s in (-1, 1):
        grow(top + side * (4.6 * s), UP + side * (0.85 * s), polar(1.0, math.pi / 2) + side * (0.3 * s), 2, 0.4 + 0.9 * (s + 1))
    return f.finish(12.0, heart=ROOM)


def globigerina():
    """A Globigerina: five glass bubbles wound in a rising spiral, each bigger than the last, bristling with needles."""
    f = Figure()
    sizes = (9.0, 11.6, 14.8, 18.6, 23.0)
    centres = []
    for i, R in enumerate(sizes):
        centres.append(polar(R * 0.62 + 12.6, i * TAU / 4.6) + UP * (16.0 - 7.0 * i))
    for i, (c, R) in enumerate(zip(centres, sizes)):
        n = int(5.0 * R)
        wide = math.sqrt(4 * math.pi / n) * R * 0.74
        for k in range(n):
            h = 1.0 - 2.0 * (k + 0.5) / n
            d = W.unit(polar(math.sqrt(1.0 - h * h), k * GOLD) + UP * h)
            p = c + d * R
            if any(float(W.np.linalg.norm(p - c2)) < R2 + 1.0 for j, (c2, R2) in enumerate(zip(centres, sizes)) if j != i):
                continue                                         # no wall where two bubbles meet
            if i == 4 and float(W.np.dot(d, W.unit(centres[0] - c + UP * 6.0))) > 0.80:
                continue                                         # the mouth of the last one
            x, z = frame(d)
            f.plate(p, d, x, (wide, 1.6, wide), "shell", k % 40 == 7)
            if k % 4 == 1:                                       # a needle out of every fourth plate, long on the big bubbles
                parts = 2 if i < 2 else 3
                out = W.unit(d + 0.25 * W.unit(p))
                for q in range(parts):
                    a, b = p + out * (1.2 + 9.6 * q), p + out * (1.2 + 9.6 * (q + 1))
                    bar(f, a, b, x, 1.5 - 0.35 * q, 1.5 - 0.35 * q, "needle", fill=0.90)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Spirogyra": (spirogyra, "two clear threads with a ribbon wound up inside each, joined by three bridges",
        "Two threads of pond with a spring coiled in each. They have started to build across. Each element is its own plant."),
    "Dinobryon": (dinobryon, "a tree of vases, each standing in the lip of the one before",
        "It lives in a vase, and has put a vase in the vase. You see where this is going. Each element is its own plant."),
    "Globigerina": (globigerina, "five glass bubbles in a rising spiral, each bigger than the last, all bristling with needles",
        "It outgrows a room and builds a bigger one next to it. Most of the sea floor is its old rooms. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
