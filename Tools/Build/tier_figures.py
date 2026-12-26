#!/usr/bin/env python3
"""Three trees known by their outline: a cedar in flat shelves, a tree hung with sausages, and a spruce in drooping tiers (FigureFlora).

    python3 Tools/Build/tier_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

Cedar, SausageTree and Spruce all stand on the ground.
Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from bold_figures import square
from crop_figures import tip
from flora_figure import TAU, Figure, polar
from garden_figures import stalk
from wild_figures import ROOM, UP, walk
import world as W


def cedar():
    """A cedar of the mountains: two thick trunks from one foot, and wide level shelves of needles at different heights with clear air between them."""
    f = Figure()

    def shelf(at, out, reach, wide):
        """A level bough that forks into a fan, carrying one flat broken table of needles."""
        bough = walk(at, lambda t: out + UP * (0.55 - 0.75 * t), 5, reach / 5)
        stalk(f, bough, lambda t: 3.2 - 1.6 * t, "bough", False)
        side = W.unit(W.np.cross(UP, out))
        c0 = at + out * reach * 0.62 + UP * (bough[-1][0] - at)[1]
        step = 5.4
        n = int(wide // step)
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                x, y = i * step, j * step
                a = math.atan2(y, x)
                edge = wide * (0.84 + 0.16 * math.sin(5 * a + reach))
                if math.hypot(x * 0.86, y) > edge:
                    continue
                lift = 1.5 - 0.9 * (math.hypot(x, y) / wide) ** 2 * 2 + 0.7 * ((i + j) % 2)
                f.plate(c0 + out * x + side * y + UP * (lift + 1.2), UP, out, (4.7, 1.5, 4.7), "needles")

    for k, (a, lean, n) in enumerate(((0.7, 0.16, 13), (3.9, 0.34, 9))):
        o = polar(1, a)
        trunk = walk(o * 11.0 - UP * 8.0, lambda t, o=o, lean=lean: UP + o * lean * (1.3 - 1.4 * t), n, 6.6)
        for j, (c, g, L, t) in enumerate(trunk):
            w = (7.4 if k == 0 else 5.8) * (1 - 0.55 * t)
            f.plate(c, square(o, g), g, (w, w, L * 0.93), "trunk", j == 0)
        shelves = ((4, 1.5, 21.0, 13.5), (6, 4.4, 22.0, 13.5), (8, 0.2, 19.0, 12.5), (10, 3.0, 16.0, 11.5)) if k == 0 else ((3, 3.4, 18.0, 12.0), (5, 5.3, 17.0, 11.5))
        for j, b, reach, wide in shelves:
            shelf(trunk[j][0], polar(1, b), reach, wide)
        e, g = tip(trunk)
        shelf(e - UP * 1.5, polar(1, a + 0.8), 3.0, 11.0 if k == 0 else 9.0)
    return f.finish(12.0, heart=ROOM)


def sausage_tree():
    """A sausage tree: a stout trunk and a wide low crown, with a dozen heavy sausages hanging far below it on long cords."""
    f = Figure()
    trunks = []
    for k in range(3):                                      # three roots lean in over the crystal and join
        a = 0.4 + k * TAU / 3
        o = polar(1, a)
        root = walk(o * 15.0 - UP * 8.0, lambda t, o=o: UP - o * 0.40 * (1 - t) ** 0.7, 5, 6.2)
        stalk(f, root, lambda t: 5.4 - 0.6 * t, "trunk")
        trunks.append(tip(root)[0])
    mid = sum(trunks) / 3
    bole = walk(W.np.array([0.0, mid[1] + 0.8, 0.0]), lambda t: UP + polar(1, 2.0) * 0.1, 5, 6.4)
    for c, g, L, t in bole:
        f.plate(c, square(polar(1, 0.4), g), g, (9.0 - 2.0 * t, 9.0 - 2.0 * t, L * 0.93), "trunk")
    top, _ = tip(bole)
    for k in range(6):
        a = 0.2 + k * TAU / 6
        o = polar(1, a)
        long = 38.0 + 6.0 * (k % 2)
        bough = walk(top - UP * 2.0, lambda t, o=o: o + UP * (0.95 - 1.15 * t), 7, long / 7)
        stalk(f, bough, lambda t: 4.0 - 2.2 * t, "bough", False)
        side = W.unit(W.np.cross(UP, o))
        for j in range(2, 7):                               # tufts of long leaves lie along the top of the bough
            c, g, L, t = bough[j]
            for m in (-1, 1):
                for q in range(2):
                    d = W.unit(side * m + g * (0.7 - 0.9 * q) + UP * 0.28)
                    f.plate(c + d * 6.6 + UP * 2.2, square(UP, d), d, (4.8, 1.1, 8.4), "leaf")
            f.plate(c + UP * 4.0, UP, g, (4.8, 1.1, L * 0.9), "leaf")
        for q, (j, drop) in enumerate(((3, 11.0 + 5.0 * (k % 3)), (6, 8.0 + 6.0 * ((k + 1) % 3)))):
            c = bough[j][0]
            cord = walk(c - UP * 2.0, lambda t, o=o: -UP + o * 0.05, 4, drop / 4)
            stalk(f, cord, lambda t: 1.1, "cord", False)
            e, g = tip(cord)
            size = 1.0 if q == 0 else 0.86
            for i, w in enumerate((3.4, 5.6, 6.6, 6.6, 5.8, 3.6)):   # the sausage
                f.plate(e - UP * (1.8 + 3.7 * i) * size, square(o, UP), UP, (w * size, w * size, 3.5 * size), "sausage")
    return f.finish(12.0, heart=ROOM)


def spruce():
    """A spruce: a straight spire in seven drooping skirts, each bough hung with needles and tipped with a long cone."""
    f = Figure()
    foot = 4
    for k in range(foot):                                   # it stands on four roots, so there is a way in to the crystal
        o = polar(1, 0.4 + k * TAU / foot)
        root = walk(o * 16.0 - UP * 8.0, lambda t, o=o: UP * 1.0 - o * 0.72 * (1 - 0.5 * t), 4, 6.4)
        stalk(f, root, lambda t: 3.8, "trunk")
    trunk = walk(UP * 13.0, lambda t: UP, 14, 6.0)
    for c, g, L, t in trunk:
        f.plate(c, polar(1, 0.4), UP, (5.6 - 4.2 * t, 5.6 - 4.2 * t, L * 0.94), "trunk")
    e, _ = tip(trunk)
    f.plate(e + UP * 3.4, polar(1, 0.4), UP, (1.2, 1.2, 6.4), "trunk")
    for r in range(7):
        t = r / 6
        y = 19.0 + 11.6 * r
        reach = 33.0 * (1 - t) ** 0.9 + 6.0
        n = (9, 9, 8, 8, 7, 6, 5)[r]
        for k in range(n):
            a = 0.3 * r + k * TAU / n
            o = polar(1, a)
            cells = max(2, round(reach / 5.2))
            bough = walk(UP * y + o * 1.5, lambda s, o=o: o + UP * (0.05 - 1.05 * s + 0.9 * s * s), cells, reach / cells)
            side = W.unit(W.np.cross(UP, o))
            for j, (c, g, L, s) in enumerate(bough):
                w = 9.0 * (1 - 0.62 * s) * (1 - 0.35 * t) if j else 3.0
                f.plate(c, square(UP, g), g, (w * 0.5, 1.8, L * 0.95), "needles" if j else "bough")
                if j and w > 4.5:                           # drooping sprays either side of the bough
                    for m in (-1, 1):
                        d = W.unit(side * m + g * 0.5 - UP * 0.75)
                        f.plate(c + d * w * 0.55, square(UP, d), d, (L * 0.7, 1.1, w * 0.62), "needles")
            if (k + r) % 3 == 0 and r < 6:
                e, g = tip(bough)
                for i, w in enumerate((2.0, 2.9, 2.0)):
                    f.plate(e - UP * (1.6 + 2.7 * i), o, UP, (w, w, 2.5), "cone")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Cedar": (cedar, "thick trunks holding wide level shelves of needles, one above another with clear air between",
        "A tree in shelves, each one dead level, as if somebody had plans for them. Fly between. Each element is its own plant."),
    "SausageTree": (sausage_tree, "a stout tree on leaning roots with heavy sausages hanging far below it on long cords",
        "A tree hung with sausages. They are not sausages. Mind your canopy all the same. Each element is its own plant."),
    "Spruce": (spruce, "a straight spire of seven drooping skirts of needles, hung with long cones",
        "A straight spire in seven drooping skirts, dressed for snow that hasn't come. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
