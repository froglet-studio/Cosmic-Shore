#!/usr/bin/env python3
"""Three places with who lives there cut out: a fir and its hare, a cloud and its swallow, a cell of comb and its bee (FigureFlora).

    python3 Tools/Build/at_home_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from foretold_figures import face
from found_stone_figures import facing
from moonlit_figures import mirrored
from primer_figures import smooth
from wild_figures import ROOM
import world as W

np = W.np


def under_the_branches():
    """A fir tree with a hare cut out of it: three wide skirts of branches one over another, drawn up to a point, on a short trunk, and cut clean through the lowest two a hare sitting, two long ears standing up, a round back and a stub of a tail. The crystal is in the hare."""
    f = Figure()
    fir = np.array(mirrored([(0.0, 178.0), (22.0, 142.0), (50.0, 106.0), (32.0, 106.0), (58.0, 70.0), (88.0, 36.0), (64.0, 36.0), (94.0, -8.0), (128.0, -58.0), (20.0, -62.0), (20.0, -92.0), (0.0, -92.0)]))
    fir = np.concatenate([fir, fir[:1]]) * (1.22, 1.08)
    hare = smooth(np.array([(-62.0, 20.0), (-56.0, 32.0), (-42.0, 40.0), (-38.0, 62.0), (-32.0, 90.0), (-22.0, 92.0), (-18.0, 68.0), (-20.0, 48.0), (-10.0, 62.0), (6.0, 82.0), (18.0, 80.0), (14.0, 60.0), (-4.0, 36.0), (-6.0, 24.0), (18.0, 20.0), (40.0, 4.0), (50.0, -18.0), (62.0, -18.0), (66.0, -32.0), (54.0, -40.0), (44.0, -52.0), (0.0, -52.0), (-46.0, -52.0), (-46.0, -40.0), (-30.0, -36.0), (-36.0, -10.0), (-40.0, 8.0), (-54.0, 10.0)]) + (0.0, 4.0), passes=1)
    high = lambda p: 8.0 - 0.0014 * p[0] ** 2 - 0.0002 * p[1] ** 2
    face(f, fir, [hare], high, facing(0.10), "bough")
    return f.finish(13.0, heart=ROOM)


def back_by_spring():
    """A cloud with a swallow cut out of it: a fat white cloud, five round heaps along its top and a flat foot, swelling toward you, and cut clean through it a swallow on the wing, two long curved wings, a small head and a deeply forked tail. The crystal is in the swallow."""
    f = Figure()
    heaps = [(-84.0, -20.0, 42.0), (-46.0, 28.0, 50.0), (14.0, 48.0, 58.0), (68.0, 16.0, 46.0), (104.0, -24.0, 36.0)]
    def top(x):
        return max([y + math.sqrt(r * r - (x - cx) ** 2) for cx, y, r in heaps if abs(x - cx) < r] or [-60.0])
    line = [(x, top(x)) for x in np.linspace(-124.0, 138.0, 88)]
    cloud = np.array(line + [(138.0, -48.0), (124.0, -62.0), (-108.0, -62.0), (-124.0, -48.0), line[0]])
    bird = smooth(np.array([(-46.0, 0.0), (-36.0, 11.0), (-22.0, 13.0), (-12.0, 40.0), (12.0, 66.0), (44.0, 78.0), (22.0, 46.0), (14.0, 14.0), (26.0, 9.0), (62.0, 18.0), (98.0, 34.0), (72.0, 10.0), (54.0, 0.0), (72.0, -12.0), (100.0, -34.0), (62.0, -20.0), (26.0, -9.0), (12.0, -13.0), (14.0, -34.0), (30.0, -50.0), (0.0, -44.0), (-18.0, -26.0), (-24.0, -12.0), (-36.0, -10.0)]) + (-6.0, 0.0), passes=1)
    high = lambda p: 26.0 * math.sqrt(max(0.0, 1.0 - ((p[0] - 7.0) / 145.0) ** 2 - ((p[1] - 10.0) / 125.0) ** 2)) - 24.0
    face(f, cloud, [bird], high, facing(0.10), "cloud")
    return f.finish(13.0, heart=ROOM)


def room_of_one():
    """One cell of a honeycomb with its bee cut out of it: a thick six-sided plate standing on a corner, a raised wall round it, and cut clean through it a bee seen from above, a round head, four wings and a fat pointed body whose stripes are strips left standing. The crystal is in the bee."""
    f = Figure()
    ways = facing(0.10)
    n, u, v = ways
    cell = np.array([(112.0 * math.sin(k * TAU / 6), 112.0 * math.cos(k * TAU / 6)) for k in range(7)])
    fore = smooth(mirrored([(0.0, 62.0), (14.0, 56.0), (17.0, 42.0), (13.0, 32.0), (22.0, 24.0), (48.0, 38.0), (74.0, 34.0), (76.0, 14.0), (58.0, 2.0), (66.0, -14.0), (54.0, -28.0), (34.0, -20.0), (20.0, -8.0), (0.0, -10.0)]), passes=1)
    belly = lambda y: 26.0 * math.sqrt(max(0.0, 1.0 - ((y + 34.0) / 48.0) ** 2))
    def band(a, b):
        ys = np.linspace(a, b, 7)
        return np.array([(belly(y), y) for y in ys] + [(-belly(y), y) for y in ys[::-1]] + [(belly(a), a)])
    bands = [band(-20.0, -34.0), band(-43.0, -56.0), band(-65.0, -80.0)]
    face(f, cell, [fore] + bands, lambda p: 0.0, ways, "wax")
    for k in range(6):          # the raised wall
        a, b = cell[k], cell[k + 1]
        go = W.unit(u * (b - a)[0] + v * (b - a)[1])
        for i in range(12):
            p = a + (b - a) * (i + 0.5) / 12
            f.plate(u * p[0] + v * p[1] + n * 7.0, W.unit(u * p[0] + v * p[1]), go, (12.0, 3.0, 9.4), "wall")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "UnderTheBranches": (under_the_branches, "a fir of three wide skirts on a short trunk, with a sitting hare, ears up, cut clean out of it",
        "The snow never reaches here. It has checked. Each element is its own plant."),
    "BackBySpring": (back_by_spring, "a fat heaped cloud with a flat foot, and a fork-tailed swallow cut clean out of it",
        "Six thousand miles, and it knows which barn. Each element is its own plant."),
    "RoomOfOne": (room_of_one, "one six-sided cell of honeycomb with a raised wall, and a striped bee cut clean out of it",
        "Built by eye, all the same size. Mind the owner. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
