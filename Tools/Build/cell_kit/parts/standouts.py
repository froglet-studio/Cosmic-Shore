"""Twenty motes more, chosen for their edges: of the last twenty the ones that could be told in the game had arms, horns, masts and wheels
that left the body and came back, so every one of these does (see latecomers.py for how they are cut)."""
from __future__ import annotations

import numpy as np

from .latecomers import _tyre
from .sundries import abeam, side


def archer():
    """An archer, holding it."""
    return np.concatenate([side([(0.4, 7.0), (1.6, 5.6), (0.8, 4.4), (6.0, 4.2), (6.0, 3.2), (1.4, 2.8), (1.2, 0.0), (4.0, -6.4), (2.4, -6.8), (-0.2, -1.6), (-3.0, -6.8), (-4.4, -6.2), (-1.8, 0.2), (-1.6, 2.6), (-5.4, 3.6), (-1.2, 4.6), (-1.0, 6.0)], 1.6),
                           side([(3.0, 9.6), (7.2, 3.6), (3.0, -2.4), (5.8, 3.6)], 0.7)])


def golfswing():
    """A golfer, who has just heard a window."""
    return side([(0.6, 7.0), (1.8, 5.8), (1.0, 4.4), (1.4, 2.6), (1.0, -0.4), (3.6, -6.4), (2.0, -6.8), (-0.2, -2.0), (-2.6, -6.8), (-4.2, -6.4), (-1.6, 0.0), (-1.6, 3.0), (-4.6, 4.6), (-8.4, 0.6), (-9.8, 1.8), (-8.6, 2.4), (-5.0, 6.4), (-1.2, 4.6), (-0.8, 6.2)], 1.6)


def weathercock():
    """A weathercock, north by a bit."""
    return side([(-0.5, -7.6), (0.5, -7.6), (0.5, -3.4), (5.6, -3.4), (5.6, -4.8), (8.6, -2.8), (5.6, -0.8), (5.6, -2.2), (0.6, -2.2), (3.0, 0.8), (3.2, 3.6), (4.8, 3.8), (3.2, 5.6), (1.6, 5.4), (0.8, 2.6), (-2.4, 2.4), (-4.6, 6.4), (-6.8, 3.0), (-3.6, -0.8), (-0.6, -2.2)], 1.2)


def stiltwalker():
    """Somebody on stilts, looking in upstairs."""
    return side([(0.2, 9.0), (1.4, 7.8), (0.8, 6.6), (4.2, 7.6), (4.4, 6.6), (1.2, 5.0), (1.0, 3.0), (4.6, -8.6), (3.4, -8.8), (0.0, 1.2), (-3.4, -8.8), (-4.6, -8.6), (-1.4, 3.0), (-1.4, 5.0), (-4.6, 3.8), (-4.8, 4.8), (-1.2, 6.6), (-1.0, 8.0)], 1.3)


def greatstag():
    """A stag, and most of it antlers."""
    return side([(3.0, 3.4), (5.8, 2.6), (6.0, 1.8), (3.6, 1.6), (2.8, -1.2), (3.2, -6.8), (2.2, -6.8), (1.2, -2.0), (-3.0, -2.0), (-3.6, -6.8), (-4.6, -6.8), (-4.8, 0.2), (0.6, 0.8), (1.6, 3.6), (-2.6, 5.4), (-3.4, 9.4), (-0.4, 6.8), (0.6, 10.0), (2.0, 6.4), (4.6, 9.6), (3.8, 5.6)], 1.7)


def ringtail():
    """A lemur, tail first."""
    return side([(5.4, 1.8), (7.4, 0.8), (5.2, -0.4), (4.4, -1.4), (5.0, -5.4), (3.8, -5.4), (2.6, -2.4), (-2.0, -2.0), (-3.0, -5.4), (-4.2, -5.4), (-4.2, 0.4), (-6.4, 5.0), (-4.6, 9.4), (-0.8, 9.6), (0.4, 7.4), (-1.2, 7.8), (-3.4, 7.6), (-4.2, 5.2), (-2.4, 1.6), (3.6, 1.0), (4.0, 2.8)], 1.6)


def anteater():
    """An anteater, in no hurry and all in one line."""
    return side([(3.4, 2.6), (9.6, -3.0), (9.0, -3.8), (3.6, -0.6), (3.4, -5.0), (1.8, -5.0), (1.2, -1.8), (-2.0, -1.8), (-2.4, -5.0), (-4.0, -5.0), (-4.2, -0.8), (-6.2, -4.4), (-9.6, -4.6), (-9.8, 1.6), (-6.4, 4.0), (-4.0, 2.6), (0.4, 3.4)], 1.9)


def peacocktail():
    """A peacock, going past for some time."""
    return side([(4.0, 7.2), (3.6, 9.0), (5.0, 7.6), (6.8, 6.4), (4.8, 6.2), (4.4, 2.0), (2.0, -1.2), (2.4, -5.0), (3.6, -5.6), (0.8, -5.6), (0.8, -1.6), (-3.0, -2.4), (-9.8, -6.0), (-10.4, -3.6), (-9.0, -1.4), (-3.4, 1.4), (1.6, 2.8), (3.0, 6.0)], 1.5)


def hangglider():
    """Somebody under a wing, over a view."""
    return side([(8.6, 3.0), (0.6, 6.6), (-7.4, 4.4), (-8.0, 3.4), (-0.6, 4.6), (1.2, 0.8), (-6.4, -1.0), (-6.4, -2.2), (1.6, -1.2), (3.6, -0.4), (4.4, 1.0), (3.2, 2.0), (2.0, 1.4), (1.0, 4.4), (8.0, 2.2)], 1.6)


def sailboard():
    """A board, a sail and somebody hanging off it."""
    return side([(9.0, -5.8), (-8.0, -5.8), (-8.0, -4.8), (-3.6, -4.8), (-5.6, 1.0), (-6.6, 4.8), (-5.0, 5.4), (-4.0, 3.4), (0.4, 3.8), (0.4, 2.6), (-3.8, 1.4), (-2.0, -4.8), (1.2, -4.8), (1.2, 9.8), (7.8, -1.2), (2.2, -1.8), (2.2, -4.8), (9.0, -4.8)], 1.0)


def pennyfarthing():
    """A penny farthing, and the way down."""
    return np.concatenate([_tyre(1.6, -2.0, 5.2, 8), _tyre(-6.0, -5.4, 1.9, 5), side([(2.6, 5.0), (3.4, 6.6), (2.2, 6.0), (-2.0, 5.2), (-3.8, 5.0), (-6.6, -5.4), (-5.6, -5.4), (-3.0, 3.6)], 1.4)])


def towercrane():
    """A crane, with something on the end of it."""
    return side([(-1.0, -8.4), (1.0, -8.4), (0.8, 4.8), (7.8, 4.8), (7.8, 0.8), (6.4, 0.8), (6.4, -2.2), (9.8, -2.2), (9.8, 0.8), (8.4, 0.8), (8.4, 6.0), (0.8, 6.0), (0.0, 8.8), (-0.8, 6.0), (-6.4, 6.0), (-6.4, 2.2), (-3.8, 2.2), (-3.8, 4.8), (-0.8, 4.8)], 1.0)


def rockingchair():
    """A rocking chair, still going."""
    return side([(-3.4, 8.0), (-2.2, 8.0), (-1.4, 3.2), (3.8, 3.2), (3.8, 2.2), (-1.0, 2.0), (-0.6, -0.4), (4.4, -0.4), (4.4, -1.6), (3.6, -1.6), (3.4, -5.2), (6.8, -4.0), (7.2, -5.0), (1.0, -6.8), (-5.0, -6.2), (-8.0, -4.4), (-7.4, -3.6), (-2.6, -5.4), (-1.8, -1.6), (-2.0, -0.6)], 1.5)


def openpiano():
    """A grand piano, with the lid up."""
    return side([(6.6, 1.2), (6.6, 0.2), (4.6, 0.0), (4.4, -5.6), (3.2, -5.6), (3.0, -0.4), (-4.8, -0.4), (-5.0, -5.6), (-6.2, -5.6), (-6.6, 1.8), (2.6, 8.4), (3.4, 7.6), (-3.8, 1.9), (4.2, 1.9), (4.4, 1.2)], 1.8)


def candelabra():
    """A branched candlestick, for company."""
    half = [(2.8, -7.0), (0.6, -5.6), (0.6, -1.4), (5.0, -0.8), (6.4, 6.6), (4.8, 6.6), (3.8, 0.8), (0.6, 0.6), (0.6, 8.6)]
    return side(half + [(-z, y) for z, y in half[::-1]], 1.2)


def riddler():
    """A riddler, waiting for your answer."""
    return side([(3.4, 7.0), (5.0, 5.8), (5.0, 3.6), (6.0, 1.4), (4.6, 0.8), (4.4, -2.4), (9.6, -2.8), (9.6, -4.8), (-6.8, -4.8), (-9.4, -3.8), (-6.6, -3.2), (-6.4, 0.2), (-3.6, 1.6), (0.4, 0.6), (0.2, 4.6), (1.4, 6.6)], 2.4)


def bigfoot():
    """Something large, walking off the edge of a photograph."""
    return side([(1.6, 7.2), (3.2, 5.8), (2.4, 4.4), (3.6, 1.8), (6.4, 0.0), (6.0, -1.4), (2.6, -0.2), (2.2, -2.6), (5.2, -4.8), (7.2, -5.4), (6.8, -6.8), (3.6, -6.2), (-0.4, -2.8), (-3.4, -6.4), (-5.4, -6.0), (-3.0, -1.6), (-3.2, 1.0), (-6.2, -1.6), (-7.2, -0.6), (-3.2, 4.2), (-0.8, 6.8)], 2.2)


def drummerboy():
    """A drummer, a street behind the rest of the band."""
    return side([(-0.8, 9.2), (0.8, 9.2), (0.8, 7.8), (1.6, 6.2), (0.8, 4.8), (3.2, 5.6), (5.2, 4.2), (3.4, 4.0), (2.0, 2.6), (6.0, 2.6), (6.0, -1.4), (1.6, -1.4), (5.4, -3.0), (4.4, -7.2), (3.2, -7.0), (3.6, -3.8), (0.0, -2.8), (-2.2, -7.2), (-3.4, -6.8), (-1.2, 0.0), (-1.4, 5.8)], 1.7)


def trapeze():
    """Somebody who has just let go with one hand."""
    return side([(-7.6, 9.4), (-6.8, 9.6), (-2.6, 5.2), (0.8, 3.0), (1.8, 4.2), (3.2, 3.4), (3.0, 2.0), (2.0, 1.6), (4.2, -1.0), (8.4, -0.2), (8.6, -1.4), (3.8, -2.6), (0.2, -0.6), (-3.8, -5.2), (-4.8, -4.4), (-0.8, 1.6), (-3.2, 3.6)], 1.5)


def backhoe():
    """A digger, about to."""
    return np.concatenate([side([(-7.2, -4.6), (-7.2, -1.0), (-5.6, -0.8), (-5.4, 4.2), (-1.4, 4.2), (-0.8, 0.0), (3.4, 6.6), (4.6, 6.4), (8.2, 0.6), (9.6, -3.4), (5.4, -3.4), (6.8, 0.2), (3.8, 4.4), (0.6, -1.0), (0.6, -4.6)], 2.4), _tyre(-3.4, -5.0, 2.4, 6)])


MOTES = {f.__name__.capitalize(): f for f in (archer, golfswing, weathercock, stiltwalker, greatstag, ringtail, anteater, peacocktail, hangglider, sailboard, pennyfarthing, towercrane, rockingchair, openpiano, candelabra, riddler, bigfoot, drummerboy, trapeze, backhoe)}
MOTES = {n: (lambda draw=f: abeam(draw())) for n, f in MOTES.items()}
# the weather, the thing looked for in it, and one in how many it is
PAIRS = {"Bullseye": ("Dart", "Archer", 4), "Fore": ("Grain", "Golfswing", 4), "Northbyabit": ("Leaf", "Weathercock", 4), "Upstairswindows": ("Confetti", "Stiltwalker", 4), "Rutting": ("Leaf", "Greatstag", 4),
         "Sunworship": ("Petal", "Ringtail", 4), "Antsforsupper": ("Grain", "Anteater", 4), "Showingoff": ("Feather", "Peacocktail", 4), "Offthecliff": ("Dart", "Hangglider", 4), "Stiffbreeze": ("Drop", "Sailboard", 4),
         "Sundayclub": ("Petal", "Pennyfarthing", 4), "Goingup": ("Brick", "Towercrane", 5), "Onthestoop": ("Snowflake", "Rockingchair", 4), "Concerto": ("Note", "Openpiano", 4), "Candlelit": ("Spark", "Candelabra", 4),
         "Fourlegsatdawn": ("Grain", "Riddler", 4), "Blurryphotograph": ("Snowflake", "Bigfoot", 4), "Halfabeatbehind": ("Confetti", "Drummerboy", 4), "Nonet": ("Star", "Trapeze", 4), "Roadworks": ("Splinter", "Backhoe", 4)}
