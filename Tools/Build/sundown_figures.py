#!/usr/bin/env python3
"""Three shapes against a setting sun: a whale's tail, a dolphin in the air and an elephant (FigureFlora).

    python3 Tools/Build/sundown_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import sys

import fungi_figures
from flora_figure import Figure
from moonlit_figures import mirrored, moon
from primer_figures import smooth
import world as W

np = W.np


def bars(*rows, step=7.6, middle=0.0):
    """The low sun is cut into bars: these rows of its face, counted down from its middle, are left out."""
    return lambda p: round((p[1] - middle) / step) in rows


def last_goodbye():
    """A whale's tail against a setting sun: a round domed sun whose lower part is sliced into bars by the sea, and cut clean out of it the two broad flukes of a diving whale with the notch between them, on the narrow stem of its back going down into the water. The crystal is in the stem."""
    tail = smooth(mirrored([(0.0, 26.0), (12.0, 38.0), (40.0, 44.0), (84.0, 62.0), (70.0, 38.0), (46.0, 16.0), (24.0, 4.0), (16.0, -14.0), (18.0, -40.0), (30.0, -66.0), (0.0, -66.0)]), passes=1)
    return moon(Figure(), [tail], (0.0, 0.0), big=108.0, gone=bars(-5, -7, -9, -11, -13))


def all_the_way_out():
    """A dolphin in the air against a setting sun: a round domed sun whose lower part is sliced into bars by the sea, and cut clean out of it a dolphin bent like a bow at the top of its leap, beak down to the left, a curved fin on its back, one flipper and its tail spread behind. The crystal is in its ribs."""
    dolphin = smooth([(-88.0, -36.0), (-66.0, -14.0), (-46.0, 6.0), (-16.0, 20.0), (0.0, 22.0), (8.0, 38.0), (28.0, 50.0), (24.0, 34.0), (26.0, 17.0), (48.0, 2.0), (64.0, -20.0), (76.0, -30.0), (100.0, -30.0), (84.0, -46.0), (76.0, -70.0), (64.0, -54.0), (56.0, -38.0), (40.0, -22.0), (16.0, -14.0), (-8.0, -16.0), (-14.0, -44.0), (-32.0, -22.0), (-52.0, -28.0), (-70.0, -40.0)], passes=1)
    return moon(Figure(), [dolphin], (4.0, 0.0), big=108.0, gone=bars(-8, -10, -12))


def the_way_to_water():
    """An elephant against a setting sun: a round domed sun whose foot is sliced into bars by the heat, and cut clean out of it one great elephant walking, a domed head, a wide ear, a long trunk held up in a curl, a sloping back and four thick legs. The crystal is in its side."""
    elephant = smooth(np.array([(-92.0, 34.0), (-88.0, 52.0), (-72.0, 56.0), (-76.0, 40.0), (-72.0, 22.0), (-60.0, 24.0), (-50.0, 42.0), (-32.0, 48.0), (-16.0, 36.0), (10.0, 38.0), (38.0, 34.0), (58.0, 14.0), (62.0, -10.0), (60.0, -58.0), (38.0, -58.0), (36.0, -30.0), (12.0, -26.0), (-10.0, -28.0), (-12.0, -58.0), (-36.0, -58.0), (-38.0, -26.0), (-50.0, -8.0), (-66.0, 4.0), (-84.0, 12.0)]) + (0.0, -11.0), passes=1)
    return moon(Figure(), [elephant], (-10.0, 0.0), big=108.0, gone=bars(-11, -13))


SPECIES = {
    "LastGoodbye": (last_goodbye, "a round sun sliced into bars at the bottom, with a whale's tail cut clean out of it",
        "It will be an hour before anyone sees it again. Each element is its own plant."),
    "AllTheWayOut": (all_the_way_out, "a round sun sliced into bars at the bottom, with a leaping dolphin cut clean out of it",
        "There is no good reason to do it. It does it every evening. Each element is its own plant."),
    "TheWayToWater": (the_way_to_water, "a round sun sliced into bars at the foot, with an elephant cut clean out of it, its trunk held up",
        "Her mother showed her the way, and her mother before that. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
