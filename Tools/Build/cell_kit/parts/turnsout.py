"""Twenty motes more: people in the middle of doing something, animals with horns, ears or a tail to be known by, and things off a bench,
each one an outline that leaves the body and comes back (see standouts.py)."""
from __future__ import annotations

import numpy as np

from .latecomers import _tyre
from .sundries import abeam, side


def bronco():
    """A horse going up at the back, and somebody still on it."""
    return np.concatenate([side([(2.0, 1.6), (5.0, 2.0), (8.6, -2.0), (7.4, -3.2), (4.6, -1.2), (4.0, -7.6), (2.6, -7.6), (1.6, -1.6), (-2.8, 0.2), (-8.6, 1.0), (-9.6, 3.2), (-8.4, 3.6), (-4.4, 3.6), (-1.0, 2.6)], 1.9),
                           side([(-0.8, 1.6), (-1.4, 5.0), (-5.6, 8.4), (-4.8, 9.4), (-0.8, 6.8), (0.2, 9.4), (1.8, 8.4), (1.2, 1.4)], 1.4)])


def polevault():
    """Somebody going over, with the pole still under them."""
    return np.concatenate([side([(-7.4, -8.6), (-6.4, -8.8), (-1.0, 2.2), (-2.0, 2.8)], 0.7),
                           side([(-3.6, 1.0), (-2.4, 0.4), (-0.6, 3.6), (1.4, 3.6), (3.0, 1.0), (5.6, -1.2), (6.4, -0.2), (4.0, 2.4), (2.8, 5.4), (6.0, 7.8), (9.2, 7.6), (9.2, 8.8), (5.2, 9.2), (0.8, 6.4), (-1.4, 5.6)], 1.5)])


def javelineer():
    """Somebody about to let go of a javelin."""
    return np.concatenate([side([(-9.4, 2.8), (9.4, 8.0), (9.2, 8.8), (-9.6, 3.6)], 0.6),
                           side([(1.0, 6.2), (2.0, 4.8), (1.0, 3.6), (4.8, 3.4), (4.8, 2.4), (1.2, 1.8), (0.8, -1.2), (4.8, -3.4), (5.0, -7.6), (3.6, -7.6), (3.2, -4.2), (-0.6, -2.4), (-4.4, -7.6), (-5.8, -6.8), (-1.8, 0.0)], 1.6)])


def slamdunk():
    """Somebody a long way off the floor, with a ball."""
    return np.concatenate([side([(5.0, 9.2), (6.4, 10.2), (8.0, 9.4), (8.2, 7.6), (6.8, 6.6), (5.2, 7.4)], 1.7),
                           side([(1.0, 6.4), (2.2, 5.2), (5.4, 7.4), (6.0, 6.4), (2.2, 2.6), (1.6, -0.6), (4.8, -1.0), (3.4, -5.4), (2.2, -5.0), (3.0, -2.6), (-0.8, -2.4), (-4.4, -7.6), (-5.6, -6.6), (-1.6, 0.2)], 1.5)])


def stronglift():
    """Somebody with a bar over their head, wanting it noted."""
    half = [(3.2, -7.4), (1.8, 2.4), (5.2, 7.2), (3.8, 7.4)]
    bar = [(7.2, 7.2), (7.2, 4.4), (9.0, 4.4), (9.0, 11.0), (7.2, 11.0), (7.2, 8.2)]
    return np.concatenate([side([(0.0, -1.8)] + half + [(0.0, 6.6)] + [(-z, y) for z, y in half[::-1]], 1.3), side(bar + [(-z, y) for z, y in bar[::-1]], 0.8)])


def handstand():
    """Somebody the other way up, on purpose."""
    return side([(-3.0, -7.6), (-1.6, -7.6), (-0.8, -3.6), (0.0, -5.4), (1.6, -5.4), (1.8, -3.6), (3.0, -7.6), (4.4, -7.4), (2.4, -1.4), (1.8, 1.6), (7.0, 6.8), (6.0, 7.8), (0.8, 3.6), (-2.6, 9.4), (-4.0, 9.0), (-1.4, 1.8), (-1.2, -1.6)], 1.5)


def enguarde():
    """A fencer, all the way forward."""
    return side([(0.2, 6.6), (1.6, 5.6), (1.0, 4.0), (4.6, 3.2), (10.2, 4.4), (4.8, 2.2), (1.2, 1.8), (1.2, -1.0), (5.2, -2.6), (5.8, -6.6), (7.0, -7.2), (4.4, -7.2), (3.8, -3.8), (-0.6, -2.6), (-7.4, -7.0), (-8.0, -6.0), (-1.6, 0.0), (-1.2, 3.0), (-5.2, 5.8), (-4.6, 6.6), (-1.0, 4.8)], 1.4)


def jester():
    """A jester, with a hat of three minds."""
    return side([(0.0, 9.6), (1.4, 6.6), (4.6, 7.6), (6.0, 5.2), (4.2, 5.8), (2.0, 3.4), (1.4, 1.6), (5.4, -0.4), (5.0, -1.4), (1.8, -1.0), (4.0, -7.4), (1.2, -7.4), (0.0, -3.4), (-3.4, -7.4), (-5.0, -5.8), (-1.6, 1.4), (-2.0, 3.4), (-4.2, 5.8), (-6.0, 5.2), (-4.6, 7.6), (-1.4, 6.6)], 1.4)


def strawman():
    """A scarecrow, which has frightened nobody since May."""
    half = [(0.6, -8.8), (0.6, -4.0), (3.0, -4.6), (1.8, 1.0), (8.2, 1.2), (7.6, 3.4), (1.4, 3.2), (1.4, 5.6), (3.8, 5.8), (1.4, 9.4)]
    return side(half + [(-z, y) for z, y in half[::-1]], 1.2)


def rodandline():
    """Somebody fishing, sitting down to it."""
    return np.concatenate([side([(-3.2, 5.4), (-1.6, 4.4), (-2.4, 2.8), (1.2, 1.4), (1.0, 0.4), (-2.0, 0.2), (-2.0, -2.0), (2.4, -2.2), (2.8, -7.0), (1.4, -7.0), (1.0, -3.6), (-5.6, -4.0), (-5.2, 2.4), (-4.4, 4.4)], 1.7),
                           side([(0.4, 0.4), (8.8, 8.0), (9.2, -5.6), (8.6, -5.6), (8.2, 6.6), (0.2, 1.4)], 0.6)])


def squirrel():
    """A squirrel, sitting up, with a tail like a question."""
    return side([(3.4, 6.6), (3.8, 4.8), (5.8, 3.2), (3.8, 2.2), (5.6, 0.2), (5.0, -0.8), (3.0, -0.2), (3.0, -4.0), (5.0, -6.2), (-2.4, -6.2), (-5.6, -4.6), (-7.4, 0.0), (-6.4, 6.0), (-3.4, 8.6), (-0.8, 7.0), (-2.6, 5.4), (-3.2, 1.0), (-2.0, -1.8), (0.6, 2.4), (1.6, 5.0)], 1.8)


def mantis():
    """A mantis, giving somebody its full attention."""
    return side([(5.2, 9.8), (5.6, 7.6), (3.2, 6.6), (2.4, 4.2), (6.2, 6.4), (8.4, 1.6), (6.0, 4.0), (1.8, 1.0), (1.0, -1.2), (3.4, -7.4), (2.4, -7.6), (-0.8, -2.0), (-3.4, -7.6), (-4.4, -7.4), (-2.6, -1.8), (-9.8, -4.6), (-9.2, -2.4), (-0.8, 1.2), (1.8, 7.0), (1.4, 8.8)], 1.2)


def marchhare():
    """A hare, going round again."""
    return side([(5.4, 3.0), (8.4, 1.4), (8.0, 0.2), (5.4, -0.2), (9.4, -4.0), (8.4, -4.8), (3.2, -1.6), (-2.6, -1.0), (-6.4, -5.4), (-9.6, -5.6), (-9.6, -4.6), (-7.0, -3.8), (-6.2, 0.0), (-7.6, 1.4), (-5.6, 2.2), (-1.0, 2.8), (3.0, 2.4), (-0.6, 7.4), (0.6, 7.8), (2.4, 6.4), (4.4, 3.8)], 1.6)


def ibex():
    """An ibex, on nothing much."""
    return side([(4.0, 5.2), (7.0, 3.4), (6.6, 2.2), (4.6, 2.4), (3.4, 0.0), (3.0, -6.0), (1.8, -6.0), (1.0, -1.6), (-3.8, -1.6), (-4.0, -6.0), (-5.2, -6.0), (-6.0, 1.0), (0.8, 1.6), (2.0, 4.6), (1.6, 7.0), (-1.4, 7.8), (-4.4, 5.8), (-3.0, 9.2), (0.8, 9.8), (3.4, 8.0)], 1.8)


def toro():
    """A bull, with its mind made up."""
    return side([(3.6, 4.0), (6.4, 2.4), (8.4, 4.4), (9.4, 1.4), (7.4, 0.4), (8.2, -2.8), (6.4, -3.4), (4.4, -1.6), (5.8, -6.4), (4.2, -6.4), (1.8, -2.4), (-3.2, -1.6), (-6.4, -6.4), (-7.8, -6.0), (-6.6, -0.4), (-6.8, 2.2), (-9.8, 6.0), (-8.6, 6.4), (-6.0, 3.6), (0.0, 4.4)], 2.2)


def desklamp():
    """A desk lamp, looking at something."""
    return side([(-6.4, -7.0), (0.8, -7.0), (0.8, -5.8), (-2.2, -5.6), (-4.8, 0.2), (0.6, 5.4), (0.8, 1.4), (8.4, 2.0), (4.2, 7.6), (1.4, 7.8), (-6.4, 0.6), (-3.6, -5.6), (-6.4, -5.8)], 1.8)


def labscope():
    """A microscope, with something in it."""
    return side([(-5.0, -7.2), (4.8, -7.2), (4.8, -5.8), (-1.4, -5.6), (-3.4, -2.6), (3.6, -2.6), (3.6, -1.6), (-3.8, -1.4), (-3.2, 2.0), (-1.4, 3.4), (1.6, -0.8), (3.2, 0.2), (-2.6, 9.2), (-4.4, 8.0), (-2.8, 5.4), (-5.4, 2.8), (-6.2, -1.6), (-4.4, -5.6)], 1.7)


def stitcher():
    """A sewing machine, halfway along a hem."""
    return side([(-7.4, -4.8), (7.4, -4.8), (7.4, -3.4), (3.8, -3.4), (4.0, 0.2), (6.2, 0.2), (6.2, 5.6), (4.0, 5.6), (3.6, 4.2), (-3.6, 4.4), (-4.4, 6.8), (-4.8, 4.2), (-7.0, 4.2), (-7.2, 1.4), (-6.0, 1.0), (-5.8, -2.4), (-5.2, -2.4), (-5.0, 1.0), (0.6, 0.8), (0.6, -3.4), (-7.4, -3.4)], 1.9)


def shoppingtrolley():
    """A shopping trolley, with one wheel that knows better."""
    return np.concatenate([side([(-8.2, 6.6), (-8.0, 7.6), (-5.0, 7.0), (-4.2, 4.0), (8.4, 5.0), (6.4, -1.6), (-2.6, -1.0), (-3.2, -3.2), (6.0, -3.2), (6.0, -4.2), (-4.4, -4.2), (-5.8, 6.0)], 1.9)] + [_tyre(z, -5.8, 1.3, 5) for z in (-3.4, 5.0)])


def fieldgun():
    """A cannon, which goes off at noon."""
    return np.concatenate([side([(9.0, 5.4), (9.8, 3.4), (-2.0, -2.2), (-9.0, -5.8), (-9.4, -4.6), (-4.4, -1.4), (-4.4, 0.6), (-5.6, 1.0), (-4.2, 1.8)], 1.6), _tyre(0.2, -2.4, 4.4, 10)])


MOTES = {f.__name__.capitalize(): f for f in (bronco, polevault, javelineer, slamdunk, stronglift, handstand, enguarde, jester, strawman, rodandline, squirrel, mantis, marchhare, ibex, toro, desklamp, labscope, stitcher, shoppingtrolley, fieldgun)}
MOTES = {n: (lambda draw=f: abeam(draw())) for n, f in MOTES.items()}
# the weather, the thing looked for in it, and one in how many it is
PAIRS = {"Eightseconds": ("Grain", "Bronco", 4), "Overthebar": ("Feather", "Polevault", 4), "Personalbest": ("Dart", "Javelineer", 4), "Buzzerbeater": ("Star", "Slamdunk", 4), "Cleanandjerk": ("Ring", "Stronglift", 4),
         "Upsidedownday": ("Confetti", "Handstand", 4), "Touche": ("Splinter", "Enguarde", 4), "Allfools": ("Confetti", "Jester", 4), "Crowsdontmind": ("Barley", "Strawman", 4), "Quietafternoon": ("Drop", "Rodandline", 4),
         "Wheredidiputit": ("Acorn", "Squirrel", 4), "Longstare": ("Leaf", "Mantis", 4), "Boxingmatch": ("Petal", "Marchhare", 4), "Nofootholds": ("Snowflake", "Ibex", 4), "Redrag": ("Grain", "Toro", 4),
         "Homework": ("Pencil", "Desklamp", 4), "Tenfold": ("Diatom", "Labscope", 4), "Hemming": ("Button", "Stitcher", 4), "Wonkywheel": ("Ticket", "Shoppingtrolley", 4), "Noongun": ("Ash", "Fieldgun", 4)}
