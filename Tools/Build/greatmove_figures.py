#!/usr/bin/env python3
"""Great moves: geese going south and a leaf making its food."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from margin_figures import P, body
from plains_figures import hose
from nursery_figures import lit, shell
from wild_figures import ROOM, UP
import world as W

np = W.np


def at(x, y, z=0.0):
    return RIGHT * float(x) + UP * float(y) + NEAR * float(z)


def bar(f, a, b, w, thick, part, step=6.0):
    """A straight line of tiles, flat to you."""
    L = float(np.linalg.norm(b - a))
    n = max(1, round(L / step))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, thick, L / n * 0.93), part)


def arrow(f, a, b, part, w=2.6):
    """A line of tiles with two barbs at its far end."""
    bar(f, a, b, w, 2.4, part, 5.4)
    d = W.unit(b - a)
    s = W.unit(np.cross(NEAR, d))
    for g in (-1.0, 1.0):
        v = W.unit(-d + s * 0.8 * g)
        f.plate(b + d * 4.4 + v * 6.4, NEAR, v, (w, 2.4, 9.6), part)


def orb(f, x, y, z, r, part, thick=2.6):
    shell(f, at(x, y, z), UP, RIGHT, NEAR, r, r, r * 0.9, max(3, round(math.pi * r / 6.2)), max(6, round(TAU * r / 6.6)), part, thick=thick)


def geese_south():
    """Seven wild geese going over in autumn, seen from under them: one at the point and three down each side, a great open arrowhead in the sky, every goose with its long neck stretched out ahead, broad wings lifted at the tips and a short fanned tail."""
    f = Figure()
    for k in range(-3, 4):
        a = abs(k)
        x, y, z = 30.0 * k, 62.0 - 40.0 * a + (2.0 if k > 0 else 0.0), -3.0 * a
        beat = 0.35 + 0.30 * math.sin(1.9 * k + 0.6)             # no two wings at the same place in the beat
        o = at(x, y, z)
        body(f, [o - UP * 9.5, o - UP * 6.0, o - UP * 0.5, o + UP * 4.5, o + UP * 8.0], [1.8, 3.4, 4.4, 3.2, 1.8], [1.8, 3.2, 4.0, 3.0, 1.8], 4, 7, "goose", thick=2.0)
        for i in range(3):                                       # the neck
            f.plate(o + UP * (10.6 + 4.7 * i), NEAR, UP, (2.5 if i < 2 else 3.6, 2.6, 4.4), "neck")
        f.plate(o + UP * 24.0, NEAR, UP, (1.8, 1.8, 3.4), "bill")
        for g in (-1.0, 0.0, 1.0):                               # the tail
            v = W.unit(at(0.42 * g, -1.0))
            f.plate(o - UP * 12.4 + RIGHT * 2.7 * g + v * 3.2, NEAR, v, (2.4, 1.8, 6.0), "tail")
        for s in (-1.0, 1.0):
            for i in range(6):
                q = (i + 0.5) / 6
                r = 5.6 + 20.4 * q
                up = beat * 11.0 * q * q
                lead = 5.6 + 3.4 * math.sin(math.pi * min(1.0, q * 1.35)) - 7.0 * q * q   # the front edge bends at the wrist
                chord = 12.6 * (1.0 - q) ** 0.55 + 2.6
                n = W.unit(NEAR - RIGHT * s * beat * q)
                rows = 2 if chord > 8.0 else 1
                for j in range(rows):
                    f.plate(o + RIGHT * s * r + UP * (lead - chord * (j + 0.5) / rows) + NEAR * up, n, UP, (3.2, 2.2, chord / rows * 0.92), "wing")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def food_from_light():
    """How a green leaf makes its food, as on every classroom wall: a plant with broad leaves, its roots in the soil, the sun at the upper corner with three arrows coming down to the leaves, an arrow of water with a drop going up from the roots, and two more arrows, one bringing in a gas of three balls in a row, one letting out a gas of two."""
    f = Figure()
    for i in range(12):                                          # the stem
        y = -44.0 + 8.0 * (i + 0.5)
        def way(v):
            return at(2.0 * math.sin(0.05 * v) - 12.0 * math.exp(-(v / 13.0) ** 2), v)   # it bends round the crystal
        a, b = way(y - 4.0), way(y + 4.0)
        f.plate((a + b) * 0.5, NEAR, W.unit(b - a), (4.4, 4.4, float(np.linalg.norm(b - a)) * 0.92), "stem")

    def leaf(x0, y0, ang, L, w):
        u = at(math.cos(ang), math.sin(ang))
        v = W.unit(np.cross(NEAR, u))
        n = 6
        for i in range(n):
            q = (i + 0.5) / n
            c = at(x0, y0) + u * L * q + UP * (-5.0 * q * q) + NEAR * 5.0 * math.sin(math.pi * q)
            h = w * math.sin(math.pi * min(0.97, q ** 0.8 * 0.94 + 0.04))
            for g in (-1.0, 1.0):
                f.plate(c + v * g * (h * 0.5 + 1.0) + NEAR * 1.6, W.unit(NEAR + v * 0.35 * g), W.unit(u + v * 0.30 * g), (h * 0.90 + 1.0, 2.6, L / n * 0.90), "leaf")
            f.plate(c, NEAR, u, (1.6, 3.2, L / n * 0.93), "rib")
    for x0, y0, a, L, w in ((3.0, -26.0, 0.42, 40.0, 11.0), (-3.0, -22.0, math.pi - 0.42, 40.0, 11.0), (3.0, 14.0, 0.62, 38.0, 10.4), (-3.0, 18.0, math.pi - 0.62, 38.0, 10.4), (3.0, 48.0, 1.05, 26.0, 8.0), (-1.0, 50.0, math.pi - 1.05, 24.0, 7.6)):
        leaf(x0, y0, a, L, w)
    for i in range(22):                                          # the ground
        x = -92.0 + 184.0 * (i + 0.5) / 22
        if abs(x) > 4.6:
            for g in range(3):
                f.plate(at(x, -48.0 + 0.8 * math.sin(1.7 * i), 6.0 - 7.4 * g), UP, RIGHT, (6.8, 3.4, 184.0 / 22 * 0.92), "ground")
    for x1, y1, bend in ((0.0, -98.0, 3.0), (-26.0, -86.0, -5.0), (24.0, -88.0, 5.0), (-44.0, -68.0, -4.0), (42.0, -70.0, 4.0)):
        n = max(5, round(math.hypot(x1, y1 + 50.0) / 6.0))
        p = [at(x1 * q + bend * math.sin(math.pi * q), -50.0 + (y1 + 50.0) * q ** (1.0 if x1 == 0 else 1.35)) for q in [i / n for i in range(n + 1)]]
        for i in range(n):
            f.plate((p[i] + p[i + 1]) * 0.5, NEAR, W.unit(p[i + 1] - p[i]), (3.6 - 2.0 * i / n, 3.4 - 1.8 * i / n, float(np.linalg.norm(p[i + 1] - p[i])) * 0.92), "root")
    orb(f, -74.0, 84.0, 0.0, 14.0, "sun", 3.0)
    for k in range(12):
        a = TAU * (k + 0.5) / 12
        d = at(math.cos(a), math.sin(a))
        f.plate(at(-74.0, 84.0) + d * 21.0, NEAR, d, (3.2, 2.6, 7.0), "ray")
    for x0, y0, x1, y1 in ((-74.0, 55.0, -60.0, 32.0), (-54.0, 60.0, -38.0, 42.0), (-45.0, 78.0, -22.0, 66.0)):
        arrow(f, at(x0, y0), at(x1, y1), "light")
    arrow(f, at(-66.0, -92.0), at(-66.0, -62.0), "water")          # water, with its drop
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        x, y = 6.6 * math.sin(a), -6.6 * math.cos(a)
        if y > 0.0:
            x *= (1.0 - y / 9.6)
            y *= 1.75
        if i % 3 == 0 and y < 5.0:                               # filled, not a hoop
            f.plate(at(-82.0 + x * 0.42, -80.0 + y * 0.42, 4.0), NEAR, UP, (4.4, 2.2, 4.4), "drop")
        f.plate(at(-82.0 + x, -80.0 + y), W.unit(at(math.sin(a), -math.cos(a) * 0.6)), NEAR, (3.8, 2.2, 6.0), "drop")
    arrow(f, at(88.0, 2.0), at(58.0, 2.0), "air")
    for dx, r in ((-11.0, 5.4), (0.0, 4.4), (11.0, 5.4)):
        orb(f, 78.0 + dx, 16.0, 0.0, r, "gas", 2.0)
    arrow(f, at(40.0, 62.0), at(66.0, 80.0), "air")
    for dx in (-5.6, 5.6):
        orb(f, 82.0 + dx, 92.0 + 0.4 * dx, 0.0, 5.6, "gas", 2.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "GeeseSouth": (geese_south, "Seven wild geese going over in an arrowhead, long necks out ahead, each a little behind and to the side of the next", "Every one of them has it easier because of the one in front, and they take turns. Each element is its own plant."),
    "FoodFromLight": (food_from_light, "How a green leaf makes its food: sunlight down, water up from the roots, one gas in and another out", "It eats what falls on it from very far away. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
