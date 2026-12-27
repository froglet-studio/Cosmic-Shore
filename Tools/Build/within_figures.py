#!/usr/bin/env python3
"""Three more with what is in them cut out: a drop of water and its fish, an egg and its dinosaur, a mountain and its bear (FigureFlora).

    python3 Tools/Build/within_figures.py [Species ...] [--elements]    # draw them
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


def all_it_needs():
    """One drop of water with a fish cut out of it: a round heavy drop drawn up to a point, swelling toward you, and cut clean through it a plump little fish with a round eye, a fin above and below and a forked tail. The crystal is in the fish."""
    f = Figure()
    ways = facing(0.10)
    n, u, v = ways
    drop = smooth(mirrored([(0.0, 136.0), (8.0, 112.0), (24.0, 82.0), (52.0, 46.0), (80.0, 6.0), (86.0, -34.0), (68.0, -72.0), (34.0, -92.0), (0.0, -96.0)]), passes=2)
    fish = smooth([(-62.0, -4.0), (-46.0, 14.0), (-22.0, 24.0), (-8.0, 42.0), (14.0, 40.0), (18.0, 20.0), (34.0, 6.0), (52.0, 20.0), (68.0, 28.0), (60.0, -4.0), (68.0, -36.0), (52.0, -28.0), (34.0, -13.0), (16.0, -26.0), (8.0, -42.0), (-10.0, -32.0), (-30.0, -28.0), (-50.0, -18.0)], passes=1)
    high = lambda p: 34.0 * math.sqrt(max(0.0, 1.0 - (p[0] / 92.0) ** 2 - ((p[1] + 14.0) / 160.0) ** 2)) - 30.0
    for i in range(6):          # the eye
        a = i * TAU / 6
        p = np.array([-40.0 + 5.4 * math.cos(a), 1.0 + 5.4 * math.sin(a)])
        f.plate(u * p[0] + v * p[1] + n * high(p), n, W.unit(-u * math.sin(a) + v * math.cos(a)), (5.0, 5.0, 5.6), "eye")
    face(f, drop, [fish], high, ways, "water")
    return f.finish(13.0, heart=ROOM)


def slow_start():
    """An egg with a dinosaur cut out of it: the near half of a great smooth egg, swelling toward you, and cut clean through it a long-necked dinosaur standing, a small head held high, a long neck, a round back, four thick legs and a tapering tail with its tip turned up. The crystal is in its body."""
    f = Figure()
    egg = np.array([(math.sin(a) * 94.0 * (1.0 - 0.17 * math.cos(a)), 112.0 * math.cos(a)) for a in np.linspace(0.0, TAU, 160)])
    beast = smooth([(-60.0, 58.0), (-54.0, 72.0), (-38.0, 74.0), (-28.0, 60.0), (-26.0, 38.0), (-12.0, 24.0), (14.0, 24.0), (36.0, 10.0), (54.0, -8.0), (66.0, -8.0), (74.0, 6.0), (80.0, -10.0), (68.0, -26.0), (48.0, -24.0), (42.0, -28.0), (44.0, -58.0), (24.0, -58.0), (20.0, -30.0), (0.0, -30.0), (-4.0, -58.0), (-24.0, -58.0), (-26.0, -24.0), (-38.0, 0.0), (-42.0, 30.0), (-44.0, 52.0)], passes=1)
    wide = lambda y: 94.0 * math.sqrt(max(0.0, 1.0 - (y / 112.0) ** 2)) * (1.0 - 0.17 * y / 112.0)
    high = lambda p: 38.0 * math.sqrt(max(0.0, 1.0 - (p[0] / max(1.0, wide(p[1]))) ** 2) * max(0.0, 1.0 - (p[1] / 112.0) ** 2)) - 34.0
    face(f, egg, [beast], high, facing(0.10), "shell")
    return f.finish(13.0, heart=ROOM)


def its_mountain():
    """A mountain with a bear cut out of it: a tall peak with a lower peak beside it, and cut clean through the slope below a bear walking, a heavy hump at its shoulders, a low head, round ears and four thick legs. The crystal is in the bear."""
    f = Figure()
    peak = np.array([(6.0, 128.0), (28.0, 96.0), (42.0, 68.0), (54.0, 52.0), (68.0, 66.0), (84.0, 82.0), (98.0, 54.0), (116.0, 12.0), (134.0, -30.0), (152.0, -72.0), (-124.0, -72.0), (-104.0, -30.0), (-76.0, 10.0), (-52.0, 48.0), (-26.0, 86.0), (6.0, 128.0)])
    bear = smooth(np.array([(-78.0, -10.0), (-66.0, 8.0), (-54.0, 16.0), (-50.0, 30.0), (-38.0, 28.0), (-34.0, 18.0), (-14.0, 32.0), (6.0, 26.0), (30.0, 24.0), (52.0, 10.0), (58.0, -14.0), (58.0, -56.0), (36.0, -56.0), (34.0, -26.0), (12.0, -22.0), (-10.0, -26.0), (-12.0, -56.0), (-34.0, -56.0), (-36.0, -22.0), (-54.0, -18.0), (-74.0, -22.0)]) * 0.90, passes=1)
    high = lambda p: 10.0 - 0.0016 * p[0] ** 2 - 0.0006 * p[1] ** 2
    face(f, peak, [bear], high, facing(0.10), "slope")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "AllItNeeds": (all_it_needs, "a heavy drop of water drawn up to a point, with a plump little fish cut clean out of it",
        "One drop, one fish. Nobody else fits. Each element is its own plant."),
    "SlowStart": (slow_start, "the near half of a smooth egg, with a long-necked dinosaur cut clean out of it",
        "It will be the size of a house. Not today. Each element is its own plant."),
    "ItsMountain": (its_mountain, "a tall peak with a lower one beside it, and a walking bear cut clean out of the slope",
        "You are welcome to visit. Be gone by autumn. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
