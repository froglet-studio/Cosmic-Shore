"""Twenty motes more, cut out as those in oddfellows.py are: birds with too much beak, beasts with too much horn, two that are half
something else, and what was left in the nursery.

`side` outlines are (z, y) with the front at +z, `flat` ones (x, z) with the top at +z; one outline of n points costs 4 n - 4 triangles."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .paperwork import mirrored
from .sundries import abeam, facing, flat, side

TURN = 2 * math.pi


def _tyre(z, y, r, n=6, thick=0.9):
    return side([(z + r * math.cos(a), y + r * math.sin(a)) for a in np.arange(n) * TURN / n], thick)


def pelican():
    """A pelican, with room for more."""
    return side([(1.6, 6.6), (3.0, 6.2), (8.2, 3.6), (5.4, 2.0), (2.6, 3.8), (1.8, 3.2), (2.4, 0.6), (1.6, -2.2), (0.4, -3.4), (0.8, -6.6), (-1.0, -6.6), (-0.8, -3.4), (-3.6, -2.4), (-6.8, -2.4), (-3.6, 1.2), (-0.4, 2.4), (0.2, 5.4)], 1.8)


def toucan():
    """A toucan, mostly beak."""
    return side([(0.8, 5.6), (2.8, 5.8), (3.4, 7.0), (7.4, 6.2), (9.0, 2.4), (6.4, 3.2), (3.2, 2.8), (2.6, 0.4), (0.8, -2.2), (-1.2, -3.0), (-4.4, -7.4), (-5.4, -6.6), (-3.2, -2.0), (-2.4, 1.2), (-1.0, 4.2)], 1.8)


def runningbird():
    """An ostrich, flat out."""
    return side([(3.6, 7.4), (5.8, 6.4), (4.0, 6.0), (3.4, 1.6), (2.2, -0.4), (3.4, -2.6), (6.0, -4.0), (6.4, -4.8), (5.4, -5.0), (2.2, -3.0), (0.6, -1.6), (-1.4, -3.4), (-4.2, -6.4), (-5.0, -5.8), (-2.8, -2.4), (-2.2, -0.8), (-5.6, 0.6), (-4.8, 2.6), (-1.6, 3.0), (2.2, 2.4), (2.8, 6.4)], 1.6)


def kiwi():
    """A kiwi, looking for something it dropped."""
    return side([(2.6, 4.0), (4.2, 3.4), (8.4, -1.8), (3.9, 1.8), (3.0, -0.6), (1.6, -2.2), (2.2, -4.6), (3.6, -5.6), (0.8, -5.6), (0.2, -2.8), (-1.2, -2.8), (-1.0, -5.6), (-2.6, -5.6), (-2.6, -2.6), (-5.0, -0.6), (-5.4, 2.0), (-3.2, 3.8), (-0.2, 3.6), (1.4, 3.2)], 2.4)


def meerkat():
    """A meerkat, on duty."""
    return side([(1.4, 6.8), (3.0, 5.4), (4.6, 4.8), (2.8, 4.0), (2.0, 2.6), (3.6, 0.4), (3.0, -0.2), (1.8, 0.6), (2.0, -3.0), (3.4, -6.4), (0.2, -6.4), (-1.2, -6.0), (-6.4, -6.6), (-6.6, -5.8), (-2.2, -4.6), (-2.0, -1.0), (-1.0, 2.8), (-0.6, 5.4), (0.2, 6.6)], 1.8)


def whiskers():
    """A walrus, sitting up for this."""
    return side([(2.4, 5.4), (4.6, 4.8), (5.6, 3.4), (5.0, 2.4), (5.0, -1.6), (4.2, -1.6), (3.8, 1.8), (2.8, 0.4), (3.0, -2.8), (5.2, -4.6), (4.6, -5.4), (1.6, -4.6), (-4.0, -4.8), (-7.4, -5.4), (-8.0, -3.4), (-5.6, -2.8), (-2.4, 1.2), (0.4, 4.6)], 2.6)


def onehorn():
    """A rhinoceros, in the way."""
    return side([(2.8, 3.4), (3.6, 4.6), (4.4, 3.0), (6.6, 2.0), (8.0, 5.0), (8.2, 0.6), (6.8, -1.0), (4.4, -0.4), (3.2, -1.6), (3.2, -5.0), (1.2, -5.0), (0.8, -1.8), (-3.0, -1.8), (-3.2, -5.0), (-5.2, -5.0), (-5.6, 0.4), (-5.2, 2.8), (-2.0, 3.8), (0.6, 3.2)], 2.6)


def narwhal():
    """A narwhal."""
    return side([(4.0, 1.8), (10.0, 4.6), (4.6, 0.6), (4.2, -1.0), (2.0, -2.2), (0.6, -4.4), (-0.4, -2.4), (-4.0, -1.0), (-6.0, 1.0), (-8.2, 0.6), (-7.4, 2.2), (-8.0, 4.6), (-5.6, 3.0), (-2.6, 1.6), (1.6, 2.6)], 2.0)


def pterodactyl():
    """A pterodactyl, over the sea there used to be."""
    return side([(8.2, 1.6), (4.2, 0.8), (2.4, -0.6), (-1.2, -6.6), (-2.4, -2.6), (-2.2, -0.8), (-6.0, -2.0), (-2.8, 0.6), (-4.0, 3.0), (-2.0, 7.2), (1.2, 1.0), (2.6, 1.6), (1.0, 4.4), (3.4, 2.6)], 1.2)


def dragon():
    """A dragon, a small one."""
    return side([(5.0, 4.6), (8.0, 3.8), (7.4, 2.8), (4.8, 3.0), (3.6, 0.4), (3.8, -2.4), (2.4, -2.4), (1.6, -0.8), (-1.4, -1.2), (-1.6, -3.4), (-3.0, -3.4), (-3.4, -0.6), (-7.6, -3.6), (-8.2, -1.6), (-4.2, 1.4), (-5.4, 6.8), (-2.2, 5.2), (0.6, 6.8), (1.4, 2.0), (3.2, 4.0), (3.4, 5.8)], 1.6)


def centaur():
    """A centaur, making a point."""
    return side([(3.4, 7.2), (4.6, 6.0), (3.8, 4.6), (6.8, 4.0), (6.8, 3.0), (4.0, 2.8), (3.8, 0.0), (4.4, -3.0), (5.0, -6.4), (3.4, -6.4), (2.4, -1.8), (-2.4, -1.6), (-2.8, -6.4), (-4.4, -6.4), (-4.6, -1.0), (-7.0, -2.4), (-5.0, 1.4), (0.8, 1.4), (1.8, 4.2), (2.6, 5.0), (2.4, 6.6)], 1.6)


def tallship():
    """A galleon, all sail."""
    hull = side([(8.0, 0.6), (4.6, -1.8), (3.8, -4.6), (-4.8, -4.6), (-6.8, 1.0), (-4.0, 0.6), (-3.6, -1.6), (3.2, -1.6)], 2.4)
    aft = side([(-2.8, -1.8), (-2.4, 5.8), (0.0, 5.4), (0.8, 2.2), (0.0, -1.8)], 1.0)
    fore = side([(1.4, -1.8), (1.6, 4.6), (3.4, 4.2), (4.4, 1.6), (3.2, -1.8)], 1.0)
    return M.join(hull, aft, fore, side([(-2.6, 5.6), (-2.6, 8.0), (-5.4, 7.0)], 0.5))


def tinman():
    """A robot, arms at its sides."""
    return flat(mirrored([(0, 6.8), (2.4, 6.8), (2.4, 3.4), (5.4, 2.6), (5.4, -2.2), (4.0, -2.2), (2.8, 0.6), (2.8, -6.6), (0.8, -6.6), (0.8, -2.6), (0, -2.6)]), 2.4)


def skier():
    """Somebody on skis, committed."""
    body = side([(1.0, 6.6), (2.8, 6.4), (3.2, 4.8), (2.2, 3.8), (4.8, 2.0), (4.2, 1.2), (1.4, 2.0), (0.8, 0.6), (3.4, -1.0), (2.2, -4.8), (0.8, -4.4), (1.4, -1.6), (-2.2, -0.8), (-1.6, 2.0), (-0.2, 4.0), (0.6, 5.0)], 1.4)
    return M.join(body, side([(-7.0, -2.6), (7.4, -6.6), (8.8, -5.4), (7.2, -5.8), (-6.8, -1.9)], 1.6))


def unicyclist():
    """Somebody on one wheel, arms out."""
    body = side([(0.2, 7.2), (1.6, 6.4), (1.2, 4.8), (5.6, 5.4), (1.4, 3.2), (1.2, 0.4), (2.8, -1.4), (0.9, -4.4), (-0.6, -4.6), (0.8, -1.6), (-1.2, -0.6), (-1.2, 3.2), (-5.4, 5.6), (-0.8, 4.8), (-1.0, 6.4)], 1.2)
    return M.join(body, _tyre(0.0, -4.6, 2.6))


def rocker():
    """A rocking horse, going nowhere quickly."""
    horse = side([(3.6, 6.0), (6.2, 3.6), (5.2, 2.8), (3.4, 3.2), (2.8, 0.4), (4.0, -5.8), (2.4, -6.4), (1.2, -1.4), (-2.2, -1.4), (-3.6, -6.2), (-4.8, -5.8), (-4.2, 1.2), (1.4, 2.2)], 1.6)
    return M.join(horse, side([(7.0, -3.8), (3.0, -6.0), (-3.0, -6.0), (-7.0, -3.8), (-7.2, -4.8), (-3.2, -7.2), (3.2, -7.2), (7.2, -4.8)], 2.2))


def gramophone():
    """A gramophone."""
    horn = side([(-2.4, -2.8), (-3.4, -2.8), (-3.6, 1.0), (-1.6, 2.6), (1.6, 3.6), (3.6, 7.6), (7.4, 1.0), (2.4, 1.8), (-1.0, 1.2), (-2.4, 0.2)], 2.6)
    return M.join(horn, side([(3.4, -2.6), (3.4, -5.4), (-4.4, -5.4), (-4.4, -2.6)], 4.4), side([(4.2, -5.4), (4.2, -6.4), (-5.2, -6.4), (-5.2, -5.4)], 5.4))


def traction():
    """A tractor."""
    body = side([(6.4, 1.4), (6.4, -3.0), (-2.0, -3.4), (-5.4, 1.2), (-4.6, 6.0), (0.2, 6.0), (0.6, 1.6), (3.4, 1.6), (3.4, 4.6), (4.4, 4.6), (4.4, 1.5)], 1.8)
    return M.join(body, _tyre(-3.6, -3.0, 3.6, 6, 2.6), _tyre(4.8, -4.6, 2.0, 5, 2.6))


def babycarriage():
    """A pram, occupied."""
    body = side([(5.0, 1.4), (4.2, -1.6), (1.6, -3.2), (-2.0, -3.2), (-4.6, -1.4), (-5.4, 1.8), (-4.2, 4.6), (-1.4, 6.2), (0.4, 5.8), (0.2, 1.4), (4.0, 1.6), (8.0, 4.0), (8.2, 3.2)], 2.6)
    return M.join(body, _tyre(2.6, -4.8, 1.9, 5, 3.0), _tyre(-3.0, -4.8, 1.9, 5, 3.0))


def genielamp():
    """The kind of lamp you rub."""
    return side([(8.2, 3.2), (6.6, 3.4), (3.4, 1.0), (1.2, 1.8), (0.6, 3.4), (-0.4, 3.4), (-1.2, 1.8), (-3.2, 1.0), (-5.2, 2.8), (-7.8, 1.8), (-7.2, -1.4), (-6.1, -0.9), (-6.5, 1.0), (-5.1, 1.5), (-4.2, -0.8), (-1.2, -2.8), (-2.4, -4.4), (2.4, -4.4), (1.2, -2.8), (3.6, -1.4), (6.0, 0.6)], 2.4)


MOTES = {f.__name__.capitalize(): f for f in (pelican, toucan, runningbird, kiwi, meerkat, whiskers, onehorn, narwhal, pterodactyl, dragon, centaur, tallship, tinman, skier, unicyclist, rocker, gramophone, traction, babycarriage, genielamp)}
FACING = ["Tinman"]
MOTES = {n: (lambda draw=f, turned=facing if n in FACING else abeam: turned(draw())) for n, f in MOTES.items()}
# the weather, the thing looked for in it, and one in how many it is
PAIRS = {"Goodcatch": ("Drop", "Pelican", 4), "Canopybar": ("Leaf", "Toucan", 4), "Flatout": ("Grain", "Runningbird", 4), "Afterlightsout": ("Leaf", "Kiwi", 4), "Onduty": ("Grain", "Meerkat", 4),
         "Hauledout": ("Snowflake", "Whiskers", 4), "Rightofway": ("Grain", "Onehorn", 4), "Underice": ("Bubbles", "Narwhal", 4), "Cretaceous": ("Ash", "Pterodactyl", 4), "Herebe": ("Spark", "Dragon", 4),
         "Halfandhalf": ("Petal", "Centaur", 4), "Treasurefleet": ("Drop", "Tallship", 4), "Assemblyline": ("Splinter", "Tinman", 4), "Freshpowder": ("Snowflake", "Skier", 4), "Onewheel": ("Confetti", "Unicyclist", 4),
         "Nurseryfloor": ("Feather", "Rocker", 4), "Seventyeight": ("Rain", "Gramophone", 4), "Ploughing": ("Grain", "Traction", 4), "Firstouting": ("Petal", "Babycarriage", 4), "Threewishes": ("Spark", "Genielamp", 4)}
