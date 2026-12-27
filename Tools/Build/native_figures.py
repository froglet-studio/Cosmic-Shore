#!/usr/bin/env python3
"""Three more places with who belongs there cut out: an iceberg and its penguin, a toadstool and its snail, a dune and its camel (FigureFlora).

    python3 Tools/Build/native_figures.py [Species ...] [--elements]    # draw them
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


def dressed_for_it():
    """An iceberg with a penguin cut out of it: a jagged block of ice with three points, broad below and cut off flat where the sea begins, and cut clean through it a penguin standing, a small head with a beak turned aside, two flippers held away from a stout body and two broad feet. The crystal is in the penguin."""
    f = Figure()
    ice = np.array([(-118.0, -78.0), (-126.0, -30.0), (-104.0, 14.0), (-84.0, 40.0), (-70.0, 34.0), (-46.0, 92.0), (-16.0, 132.0), (6.0, 118.0), (28.0, 92.0), (52.0, 60.0), (66.0, 72.0), (92.0, 30.0), (112.0, -14.0), (122.0, -78.0), (-118.0, -78.0)])
    bird = smooth([(-46.0, 62.0), (-26.0, 72.0), (-10.0, 80.0), (8.0, 74.0), (14.0, 58.0), (12.0, 44.0), (26.0, 32.0), (42.0, 8.0), (54.0, -14.0), (44.0, -20.0), (30.0, -8.0), (32.0, -32.0), (22.0, -50.0), (34.0, -62.0), (4.0, -62.0), (-2.0, -54.0), (-8.0, -62.0), (-38.0, -62.0), (-26.0, -50.0), (-34.0, -32.0), (-32.0, -8.0), (-46.0, -20.0), (-56.0, -14.0), (-44.0, 8.0), (-28.0, 32.0), (-16.0, 44.0), (-20.0, 56.0)], passes=1)
    high = lambda p: 12.0 - 0.10 * abs(p[0] + 8.0) - 0.02 * abs(p[1] - 20.0)
    face(f, ice, [bird], high, facing(0.10), "ice")
    return f.finish(13.0, heart=ROOM)


def home_with_it():
    """A toadstool with a snail cut out of it: a broad round cap over a thick stem, and cut clean through the cap a snail going along, a high round shell, a long flat foot and a raised head with two thick horns. The crystal is in the shell."""
    f = Figure()
    cap = [(134.0 * math.cos(a), -46.0 + 134.0 * math.sin(a) ** 0.86) for a in np.linspace(math.pi, 0.0, 60)]
    stool = np.array(cap + [(128.0, -62.0), (96.0, -68.0), (32.0, -68.0), (28.0, -104.0), (36.0, -146.0), (-36.0, -146.0), (-28.0, -104.0), (-32.0, -68.0), (-96.0, -68.0), (-128.0, -62.0), cap[0]])
    shell = [(6.0 + 37.0 * math.cos(a), 6.0 + 37.0 * math.sin(a)) for a in np.linspace(math.radians(-36.0), math.radians(205.0), 14)]
    snail = smooth(np.array(shell + [(-36.0, -20.0), (-46.0, -8.0), (-50.0, 12.0), (-46.0, 34.0), (-58.0, 38.0), (-64.0, 16.0), (-72.0, 14.0), (-84.0, 32.0), (-94.0, 24.0), (-84.0, 4.0), (-80.0, -14.0), (-66.0, -34.0), (-40.0, -42.0), (40.0, -42.0), (84.0, -40.0), (58.0, -26.0)]), passes=1)
    high = lambda p: 16.0 - 0.0014 * p[0] ** 2 - (0.0 if p[1] > -66.0 else 10.0)
    face(f, stool, [snail], high, facing(0.10), "cap")
    return f.finish(13.0, heart=ROOM)


def no_hurry_no_water():
    """A sand dune with a camel cut out of it: one great slope of sand that climbs in a long sweep to a sharp crest and falls away steeply, and cut clean through it a camel walking, two humps, a neck that dips and rises, a small head and four long legs. The crystal is under the humps."""
    f = Figure()
    dune = np.array([(-196.0, -84.0), (-168.0, -58.0), (-138.0, -14.0), (-110.0, 40.0), (-84.0, 80.0), (-46.0, 108.0), (0.0, 128.0), (44.0, 134.0), (62.0, 112.0), (74.0, 70.0), (92.0, 22.0), (120.0, -32.0), (150.0, -70.0), (156.0, -84.0), (-196.0, -84.0)])
    camel = smooth(np.array([(-78.0, 34.0), (-72.0, 48.0), (-54.0, 48.0), (-48.0, 30.0), (-46.0, 8.0), (-36.0, 4.0), (-32.0, 20.0), (-20.0, 48.0), (-8.0, 46.0), (4.0, 20.0), (12.0, 20.0), (24.0, 46.0), (36.0, 46.0), (46.0, 22.0), (54.0, 4.0), (54.0, -30.0), (56.0, -74.0), (38.0, -74.0), (36.0, -30.0), (24.0, -18.0), (-10.0, -20.0), (-16.0, -34.0), (-14.0, -74.0), (-32.0, -74.0), (-36.0, -30.0), (-46.0, -20.0), (-60.0, -10.0), (-64.0, 10.0), (-64.0, 30.0)]) + (0.0, 4.0), passes=1)
    high = lambda p: 14.0 - 0.0010 * p[0] ** 2 - 0.0008 * p[1] ** 2
    face(f, dune, [camel], high, facing(0.10), "sand")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "DressedForIt": (dressed_for_it, "a jagged three-pointed iceberg, with a standing penguin cut clean out of it",
        "Overdressed for the ice. Perfect for the water. Each element is its own plant."),
    "HomeWithIt": (home_with_it, "a broad round toadstool on a thick stem, with a snail cut clean out of the cap",
        "It never has to go home. It never left. Each element is its own plant."),
    "NoHurryNoWater": (no_hurry_no_water, "a great dune with a sharp crest, and a two-humped camel cut clean out of it",
        "The last water was Tuesday. The next is a rumour. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
