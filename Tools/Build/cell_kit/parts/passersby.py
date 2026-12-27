"""Twenty motes more, cut out as those in sundries.py and paperwork.py are: more animals, people in the middle of something, and
things seen from a train.

`side` outlines are (z, y) with the front at +z, `flat` ones (x, z) with the top at +z; one outline of n points costs 4 n - 4 triangles."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from . import solids as S
from .paperwork import mirrored
from .sundries import abeam, facing, flat, side

TURN = 2 * math.pi


def sheep():
    """A sheep."""
    return side([(4.5, 1.7), (6.2, 2.0), (7.3, 0.2), (6.3, -0.5), (4.9, 0.1), (4.2, -1.0), (3.3, -1.9), (3.1, -4.8), (2.3, -4.8), (2.0, -2.1), (-2.6, -2.1), (-2.9, -4.8), (-3.7, -4.8), (-4.2, -1.8), (-5.4, 0.3), (-4.7, 2.5), (-2.8, 3.3), (-0.6, 3.7), (1.6, 3.5), (3.6, 3.0)], 2.4)


def dog():
    """A dog, delighted."""
    return side([(6.8, 2.2), (5.2, 3.3), (4.5, 4.4), (3.0, 4.0), (2.7, 1.6), (-2.8, 1.5), (-4.8, 4.6), (-5.6, 4.2), (-4.2, 0.4), (-4.7, -4.0), (-3.5, -4.0), (-2.2, -0.9), (1.5, -1.2), (1.7, -4.0), (2.9, -4.0), (3.6, 0.0), (4.6, 1.3), (6.4, 1.1)], 1.3)


def bear():
    """A bear, on its hind legs to see better."""
    return flat(mirrored([(0, 5.1), (0.9, 5.2), (1.7, 6.5), (2.4, 5.0), (1.7, 3.2), (4.3, 0.6), (3.4, -0.4), (2.4, 0.9), (2.7, -5.8), (0.8, -5.8), (0, -3.2)]), 1.8)


def giraffe():
    """A giraffe."""
    return side([(6.3, 6.0), (4.8, 6.9), (4.4, 8.2), (3.7, 6.7), (2.2, 1.3), (-2.6, 0.2), (-4.2, -3.6), (-3.2, -1.8), (-3.4, -7.6), (-2.4, -7.6), (-1.7, -2.0), (1.4, -1.8), (1.7, -7.6), (2.7, -7.6), (3.2, 0.0), (4.6, 5.4), (6.1, 5.1)], 1.2)


def roo():
    """A kangaroo, half way through a hop."""
    return side([(5.4, 5.0), (4.2, 6.0), (3.6, 7.9), (3.1, 6.0), (2.2, 3.8), (0.0, 2.6), (-2.6, -0.4), (-7.4, -2.6), (-7.2, -3.6), (-2.4, -2.8), (-1.6, -4.2), (-0.6, -5.4), (3.2, -5.4), (3.2, -4.5), (0.9, -4.1), (1.8, -1.6), (2.7, 1.4), (4.6, 0.4), (4.4, 1.5), (3.3, 3.2), (4.1, 4.3)], 1.5)


def monkey():
    """A monkey, hanging about."""
    return M.join(flat([(2.4, 7.2), (3.3, 6.8), (2.2, 2.6), (1.8, -0.8), (3.6, -2.6), (2.7, -5.2), (1.8, -4.8), (2.2, -2.8), (0.4, -1.8), (-1.0, -4.9), (-2.0, -4.6), (-1.3, -0.6), (-3.9, -1.6), (-4.1, -0.7), (-1.3, 1.6), (-2.0, 3.3), (-0.9, 5.0), (0.8, 4.8), (1.3, 3.6)], 1.2), M.spike((-0.6, 0, -1.8), (-4.8, 0, -4.4), 0.5, 3))


def turtle():
    """A turtle, on a long journey."""
    return flat(mirrored([(0, 5.6), (1.1, 4.7), (0.9, 3.2), (2.5, 2.2), (6.4, 0.2), (5.6, -0.9), (3.0, 0.0), (2.4, -2.8), (3.6, -5.0), (1.3, -3.9), (0, -4.7)]), 1.7)


def hummingbird():
    """A hummingbird, standing still."""
    return side([(8.6, 1.2), (4.4, 2.4), (3.2, 3.3), (1.7, 2.8), (0.8, 1.6), (-2.4, 7.0), (-3.5, 6.4), (-1.7, 0.6), (-3.2, -1.6), (-6.2, -4.6), (-4.0, -4.8), (-1.2, -2.6), (1.4, -1.5), (3.0, 0.2), (3.9, 1.5)], 1.2)


def sprinter():
    """Somebody running for it."""
    return side([(1.6, 6.8), (3.0, 6.2), (2.7, 4.8), (1.9, 4.1), (2.9, 2.0), (5.2, 3.2), (5.5, 2.2), (2.9, 0.6), (1.4, 1.6), (1.1, -0.2), (4.0, -0.8), (3.1, -4.8), (2.0, -4.6), (2.4, -2.1), (-0.6, -2.1), (-5.0, -4.2), (-5.5, -3.1), (-1.3, -0.4), (-0.3, 2.0), (0.3, 4.1), (0.7, 5.6)], 1.2)


def ballerina():
    """A dancer, on one toe."""
    return flat([(0, 6.0), (0.9, 5.1), (0.5, 3.9), (3.8, 6.2), (4.3, 5.5), (1.0, 2.6), (0.7, 1.0), (4.2, 0.2), (4.0, -0.8), (0.7, -0.7), (0.3, -6.8), (-0.4, -6.8), (-0.7, -0.7), (-4.0, -0.8), (-4.2, 0.2), (-0.7, 1.0), (-1.0, 2.6), (-4.3, 5.5), (-3.8, 6.2), (-0.5, 3.9), (-0.9, 5.1)], 0.9)


def diver():
    """Somebody who has left the high board."""
    return side([(4.0, -6.8), (3.6, -4.0), (4.9, -3.2), (4.8, -1.8), (3.4, -1.2), (2.0, -0.6), (1.5, 1.0), (0.2, 3.0), (-2.4, 7.0), (-3.5, 7.2), (-1.7, 2.8), (-0.7, 0.2), (0.6, -2.0), (2.2, -3.6), (3.2, -6.8)], 1.1)


def tent():
    """A tent, with the door open."""
    return M.join(flat([(0, 4.4), (5.8, -3.8), (1.9, -3.8), (0, 1.8), (-1.9, -3.8), (-5.8, -3.8)], 6.5), M.strut((0, -3.6, 5.4), (0, -3.6, -3.8), 0.4, sides=3))


def gristmill():
    """A windmill."""
    vane = lambda a: S.cut([(x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a) + 2.6) for x, z in ((0.75, 5.8), (0.75, -5.8), (-0.75, -5.8), (-0.75, 5.8))], 0.5) + np.array([0, 1.7, 0])
    return M.join(flat([(0, 4.4), (1.4, 3.0), (2.5, -6.4), (-2.5, -6.4), (-1.4, 3.0)], 2.6), vane(TURN / 12), vane(TURN / 3))


def beacontower():
    """A lighthouse, both beams lit."""
    beam = lambda e: flat([(e * 1.3, 4.9), (e * 6.8, 6.2), (e * 6.8, 2.8), (e * 1.3, 4.1)], 0.4)
    return M.join(flat(mirrored([(0, 6.6), (1.3, 5.4), (1.0, 3.6), (1.9, 3.4), (1.2, 2.8), (2.3, -6.4)]), 2.0), beam(1), beam(-1))


def palm():
    """A palm tree."""
    return flat([(0.5, 2.4), (2.6, 1.6), (4.4, -1.4), (4.8, 1.6), (2.9, 3.4), (5.6, 5.0), (1.9, 4.8), (0.4, 6.8), (-1.2, 4.9), (-5.2, 5.4), (-2.8, 3.4), (-5.0, 1.4), (-4.2, -1.4), (-2.2, 1.7), (-0.5, 2.4), (-0.9, -1.6), (-0.4, -6.4), (1.4, -6.4), (0.3, -1.6)], 0.9)


def clef():
    """The curly thing at the front of the music."""
    q = [(-1.6, -5.2), (0.2, -6.3), (1.1, -4.8), (-0.6, 4.4), (0.7, 6.8), (1.5, 4.6), (-2.6, -0.2), (-1.6, -3.0), (1.2, -3.2), (2.5, -1.2), (0.7, 0.4), (-0.7, -1.2)]
    return M.tube([(1.15 * x, 0, z) for x, z in q], 0.95, 0.75, up=(0, 1, 0), sides=3)


def midgetsub():
    """A very small submarine."""
    return side([(6.8, 0.0), (5.6, 1.7), (2.3, 2.3), (1.9, 4.2), (0.9, 4.2), (0.9, 5.8), (2.4, 5.8), (2.4, 6.7), (0.1, 6.7), (0.1, 4.2), (-1.3, 4.2), (-1.7, 2.3), (-4.8, 1.6), (-6.2, 0.5), (-7.3, 2.6), (-7.9, 2.6), (-7.9, -2.6), (-7.3, -2.6), (-6.2, -0.5), (-4.8, -1.6), (5.4, -1.7)], 2.2)


def helicopter():
    """A helicopter."""
    blade = lambda a: S.cut([(x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a) + 1.0) for x, z in ((0.5, 7.4), (0.5, -7.4), (-0.5, -7.4), (-0.5, 7.4))], 0.4) + np.array([0, 4.2, 0])
    return M.join(side([(5.6, 0.4), (4.5, 2.2), (1.6, 3.0), (1.0, 4.4), (0.4, 3.0), (-1.4, 1.9), (-6.8, 1.9), (-7.6, 3.8), (-8.4, 3.8), (-7.8, 0.7), (-1.6, 0.1), (0.2, -1.8), (4.4, -1.8)], 2.0), blade(0.4), blade(0.4 + TURN / 4))


def kettle():
    """A kettle."""
    return M.join(side([(6.4, 3.0), (5.2, 3.5), (3.5, 0.6), (2.8, 2.4), (0.7, 3.4), (0.0, 4.4), (-0.7, 3.4), (-2.8, 2.4), (-3.9, -3.0), (3.9, -3.0), (4.0, -1.0)], 3.4), M.tube([(0, 2.4, 2.6), (0, 5.6, 2.0), (0, 6.4, 0), (0, 5.6, -2.0), (0, 2.4, -2.6)], 0.55, sides=3))


def barrow():
    """A wheelbarrow."""
    tyre = side([(2.0 * math.cos(b) + 5.0, 2.0 * math.sin(b) - 2.6) for b in np.arange(7) * TURN / 7], 0.8)
    rod = lambda e: M.strut((e * 1.3, 0.8, -7.4), (e * 0.5, -2.6, 5.0), 0.45, sides=3)
    return M.join(side([(4.8, 3.2), (-4.2, 2.6), (-2.4, -1.4), (2.4, -1.8)], 3.4), tyre, rod(1), rod(-1), M.spike((0, -1.2, -2.0), (0, -4.6, -2.6), 0.7, 3))


MOTES = {f.__name__.capitalize(): f for f in (sheep, dog, bear, giraffe, roo, monkey, turtle, hummingbird, sprinter, ballerina, diver, tent, gristmill, beacontower, palm, clef, midgetsub, helicopter, kettle, barrow)}
SIDEWAYS = "Sheep Dog Giraffe Roo Hummingbird Sprinter Diver Midgetsub Helicopter Kettle Barrow".split()
MOTES = {n: (lambda draw=f, turned=abeam if n in SIDEWAYS else facing: turned(draw())) for n, f in MOTES.items()}
# the weather, the thing looked for in it, and one in how many it is
PAIRS = {"Sheepcount": ("Pappus", "Sheep", 4), "Fetch": ("Leaf", "Dog", 4), "Picnicthief": ("Snowflake", "Bear", 4), "Treetops": ("Leaf", "Giraffe", 4), "Bounce": ("Grain", "Roo", 4),
         "Swingby": ("Petal", "Monkey", 4), "Slowlane": ("Bubbles", "Turtle", 4), "Hoverby": ("Petal", "Hummingbird", 4), "Raceday": ("Confetti", "Sprinter", 4), "Pirouette": ("Feather", "Ballerina", 4),
         "Backflip": ("Drop", "Diver", 4), "Campsite": ("Spark", "Tent", 4), "Millers": ("Feather", "Gristmill", 4), "Guidinglight": ("Rain", "Beacontower", 4), "Desertisland": ("Ring", "Palm", 4),
         "Sonata": ("Splinter", "Clef", 3), "Downscope": ("Bubbles", "Midgetsub", 4), "Airlift": ("Snowflake", "Helicopter", 4), "Brewup": ("Leaf", "Kettle", 4), "Barrowload": ("Petal", "Barrow", 4)}
