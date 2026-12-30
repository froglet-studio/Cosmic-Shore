"""Twenty motes more: people throwing, rowing, kicking and dancing, animals with a beak, a trunk of armour or a long tongue, and heavy things
out of a house, each one an outline that leaves the body and comes back (see turnsout.py)."""
from __future__ import annotations

import numpy as np

from .latecomers import _tyre
from .sundries import abeam, side


def discusman():
    """Somebody wound right up, with a plate in one hand."""
    return np.concatenate([side([(2.6, 6.4), (4.2, 5.0), (3.2, 3.2), (5.4, 0.2), (4.6, -0.8), (1.8, 1.0), (0.6, -1.4), (4.2, -3.6), (3.6, -7.6), (2.2, -7.6), (2.0, -4.4), (-1.6, -2.8), (-5.6, -6.8), (-6.8, -5.8), (-0.8, 3.4), (-5.4, 5.8), (0.6, 5.4)], 1.6),
                           _tyre(-6.6, 7.0, 2.4, 5, 1.0)])


def hurdler():
    """Somebody over the third, with seven to go."""
    return np.concatenate([side([(3.0, 7.8), (4.6, 6.8), (3.8, 5.0), (7.4, 4.4), (7.0, 3.2), (3.4, 3.0), (2.8, 1.8), (9.4, 1.4), (9.6, 0.2), (-2.6, -0.2), (-5.8, -3.0), (-9.2, -1.6), (-5.8, -1.2), (-3.0, 1.6), (0.2, 3.4), (-3.6, 4.6), (-3.2, 5.8), (2.0, 5.6)], 1.5),
                           side([(-0.6, -7.6), (0.6, -7.6), (0.6, -2.4), (-0.6, -2.4)], 3.4)])


def sculler():
    """Somebody in a very thin boat, going backwards on purpose."""
    return np.concatenate([side([(-9.8, -2.0), (-7.0, -3.6), (7.0, -3.6), (9.8, -2.0), (4.0, -2.2), (3.4, 0.4), (0.4, -0.6), (-0.4, 0.8), (3.2, 2.4), (3.0, 3.6), (-1.2, 3.0), (-1.4, 4.6), (-0.6, 6.4), (-2.4, 7.4), (-3.8, 6.0), (-3.2, 4.2), (-3.6, -2.2)], 1.4),
                           side([(3.0, 2.6), (9.4, -6.2), (8.0, -6.6), (2.2, 2.2)], 0.7)])


def highkick():
    """Somebody whose foot is a good deal higher than you would think."""
    return side([(-2.2, 6.8), (-0.8, 5.8), (-1.2, 4.0), (1.8, 3.8), (1.6, 2.6), (-0.4, 2.2), (0.6, 0.6), (8.0, 6.6), (8.8, 5.6), (1.0, -1.6), (0.4, -7.6), (-1.4, -7.6), (-1.6, -1.4), (-3.0, 1.0), (-6.2, 0.6), (-6.2, 1.8), (-3.8, 3.2), (-3.8, 5.8)], 1.6)


def overarm():
    """Somebody serving."""
    return np.concatenate([side([(1.0, 6.0), (2.4, 4.4), (1.6, 2.8), (5.2, 6.6), (6.0, 5.6), (2.0, 0.4), (3.0, -7.4), (1.6, -7.6), (-0.4, -2.6), (-4.4, -7.0), (-5.4, -6.0), (-1.4, 2.4), (-4.4, 5.0), (-3.0, 7.6), (-0.8, 4.4)], 1.5),
                           _tyre(-3.4, 9.0, 2.2, 7, 0.6)])


def kickflip():
    """Somebody and a board, with some air between them and everything else."""
    return np.concatenate([side([(0.2, 8.6), (2.0, 7.2), (1.0, 5.8), (5.8, 6.4), (5.6, 5.0), (1.4, 3.6), (0.8, 1.4), (4.6, 0.2), (4.6, -3.4), (3.0, -3.4), (2.6, -1.2), (-3.6, -3.4), (-5.0, -2.6), (-1.6, 4.0), (-6.0, 5.2)], 1.5),
                           side([(-8.0, -2.8), (-5.0, -6.2), (-3.6, -4.8), (3.6, -4.8), (5.0, -6.2), (8.0, -2.8), (0.0, -3.8)], 2.4)])


def norseman():
    """Somebody with horns on, an axe up, and a round door for a shield."""
    return np.concatenate([side([(-1.6, 9.0), (-0.4, 7.0), (1.0, 7.0), (2.2, 9.0), (1.6, 4.0), (4.4, 4.4), (4.4, 9.0), (8.4, 9.4), (8.0, 5.8), (5.4, 6.6), (5.4, 3.0), (1.8, 1.8), (3.6, -7.4), (0.2, -2.4), (-3.8, -7.4), (-1.8, 3.6)], 1.7),
                           _tyre(-3.6, 1.0, 3.0, 6, 1.0)])


def sleuth():
    """Somebody in a cape and two hats at once, looking at the ground."""
    return np.concatenate([side([(-1.4, 7.4), (0.6, 8.6), (2.8, 7.2), (4.8, 6.0), (2.6, 5.4), (1.8, 3.4), (5.6, 1.2), (5.2, 0.2), (1.8, 0.8), (2.6, -7.6), (0.4, -7.6), (-0.8, -3.6), (-2.2, -7.6), (-4.2, -7.4), (-2.8, -3.4), (-5.6, -3.2), (-1.8, 3.6)], 1.8),
                           _tyre(7.0, 0.2, 2.0, 5, 0.5)])


def flamenco():
    """Somebody with a fan up, and a great deal of skirt."""
    return side([(0.4, 6.2), (1.6, 5.2), (0.8, 3.6), (4.2, 6.4), (3.4, 9.8), (6.8, 9.2), (6.4, 6.0), (1.6, 1.8), (1.0, -0.4), (3.4, -4.6), (8.4, -7.4), (4.6, -7.0), (1.0, -7.6), (-3.6, -7.0), (-7.0, -7.4), (-3.6, -3.4), (-1.0, 0.0), (-4.2, 1.6), (-1.0, 3.6), (-1.2, 5.4)], 1.6)


def stallion():
    """A horse on its back legs, for a photograph."""
    return side([(3.6, 9.4), (6.8, 7.0), (6.2, 5.8), (3.8, 6.4), (3.6, 3.4), (7.4, 3.8), (7.0, 0.8), (6.0, 1.0), (6.2, 2.4), (2.8, 0.6), (0.4, -2.6), (1.8, -5.0), (0.6, -7.8), (-0.8, -7.8), (-0.4, -5.2), (-3.8, -3.6), (-7.8, -6.4), (-6.4, -1.4), (-3.4, 0.0), (0.0, 5.4), (2.2, 9.0)], 1.9)


def platypus():
    """A platypus, in case anybody asks."""
    return side([(4.2, 2.0), (5.6, 1.0), (9.6, 0.6), (9.6, -0.4), (5.4, -0.6), (4.0, -1.8), (4.8, -4.0), (2.2, -3.8), (1.6, -2.4), (-2.8, -2.2), (-3.2, -4.0), (-5.6, -4.0), (-5.2, -1.6), (-9.6, -1.8), (-9.4, 0.6), (-5.4, 1.2), (-1.6, 2.6), (2.0, 2.4)], 2.4)


def armadillo():
    """An armadillo, keeping itself to itself."""
    return np.concatenate([side([(5.2, 1.0), (7.0, 2.4), (6.8, 0.6), (9.4, -2.4), (5.4, -1.6), (4.6, -4.4), (3.0, -4.4), (2.6, -1.8), (-3.0, -1.8), (-3.4, -4.4), (-5.0, -4.4), (-5.2, -1.6), (-9.8, -3.8), (-4.4, 2.8), (0.0, 4.4)], 2.2)]
                          + [side([(z - 0.5, -1.6), (z + 0.5, -1.6), (z + 0.5, 3.6), (z - 0.5, 3.6)], 2.9) for z in (-1.6, 1.6)])


def vulture():
    """A vulture, who is in no hurry."""
    return side([(2.0, 6.0), (4.6, 6.4), (6.4, 4.4), (6.4, 2.6), (4.8, 4.4), (2.6, 3.8), (3.0, 1.0), (1.4, -2.4), (2.2, -4.6), (4.6, -5.2), (4.6, -6.2), (-3.0, -6.2), (-3.0, -5.2), (-0.8, -4.6), (-1.6, -3.0), (-5.4, -7.8), (-6.2, -7.0), (-4.4, -0.4), (-3.2, 4.6), (-0.6, 6.8)], 2.2)


def parrot():
    """A parrot, repeating it."""
    return side([(1.8, 7.8), (4.2, 6.8), (5.2, 4.6), (4.0, 3.4), (3.6, 4.6), (2.8, 4.4), (3.4, 1.2), (1.8, -1.8), (3.2, -2.6), (3.2, -3.4), (-3.2, -3.4), (-3.2, -2.6), (-0.8, -2.2), (-3.8, -9.4), (-5.6, -9.2), (-3.6, -1.6), (-3.8, 1.8), (-1.6, 6.0), (-2.8, 8.8), (-0.4, 7.6)], 2.0)


def tonguetip():
    """A chameleon, and the last of a fly."""
    return np.concatenate([side([(3.8, 5.0), (5.6, 2.4), (5.6, 0.4), (3.4, -0.6), (4.4, -4.0), (3.0, -4.2), (1.4, -1.0), (-2.6, -1.0), (-3.0, -4.2), (-4.4, -4.0), (-4.6, -0.6), (-6.6, -1.6), (-6.4, -3.8), (-8.2, -4.6), (-9.6, -2.6), (-8.4, 0.6), (-4.4, 2.8), (0.8, 3.4)], 1.9),
                           side([(4.6, 0.9), (10.2, 0.9), (10.2, 2.2), (4.6, 1.6)], 0.6)])


def gorilla():
    """A gorilla, leaning on its knuckles."""
    return side([(3.4, 7.2), (5.4, 6.2), (6.2, 3.8), (4.6, 3.0), (5.2, 0.0), (4.8, -6.4), (6.2, -7.0), (2.4, -7.0), (2.0, -1.0), (0.0, -2.4), (-2.2, -3.0), (-1.6, -5.6), (0.0, -7.0), (-4.6, -7.0), (-5.8, -2.0), (-4.2, 2.0), (0.0, 5.6)], 2.8)


def carriagereturn():
    """A typewriter, with the first line in it."""
    return np.concatenate([side([(-6.6, -5.0), (7.6, -5.0), (7.4, -3.8), (2.0, 0.2), (1.8, 2.0), (-0.6, 2.2), (-0.6, 8.2), (-2.2, 8.2), (-2.2, 2.4), (-6.4, 2.0)], 3.2),
                           side([(-3.6, 2.0), (-0.2, 2.0), (-0.2, 3.8), (-3.6, 3.8)], 4.4), side([(3.0, -1.2), (6.2, -3.4), (6.2, -2.4), (3.0, -0.2)], 2.6)])


def oneskate():
    """One roller skate, at the top of the stairs."""
    return np.concatenate([side([(-5.4, -3.4), (6.6, -3.4), (7.4, -1.8), (6.4, 0.0), (2.2, 1.0), (0.8, 2.6), (0.8, 7.2), (-5.4, 7.6), (-5.0, 2.0), (-6.0, -1.0)], 2.2)] + [_tyre(z, -5.4, 1.8, 6, 2.6) for z in (-3.4, 4.2)])


def bathtub():
    """A bath with feet, looking for a bathroom."""
    return side([(-9.0, 3.8), (-9.4, 2.4), (-7.8, 2.2), (-7.0, -2.4), (-5.2, -4.0), (-6.2, -6.4), (-4.2, -6.4), (-3.4, -4.4), (3.4, -4.4), (4.2, -6.4), (6.2, -6.4), (5.2, -4.0), (7.0, -2.0), (7.6, 2.2), (9.0, 2.4), (8.8, 3.6), (6.8, 3.6), (6.8, 6.8), (4.6, 6.8), (4.8, 5.4), (5.6, 3.4)], 3.0)


def smithsblock():
    """An anvil, which ought not to be up here at all."""
    return side([(-5.4, 4.6), (4.6, 4.6), (9.8, 3.4), (5.0, 1.2), (2.6, 0.4), (2.0, -2.6), (4.8, -4.4), (4.8, -6.0), (-4.8, -6.0), (-4.8, -4.4), (-2.0, -2.6), (-2.6, 0.4), (-5.4, 1.0)], 2.6)


MOTES = {f.__name__.capitalize(): f for f in (discusman, hurdler, sculler, highkick, overarm, kickflip, norseman, sleuth, flamenco, stallion, platypus, armadillo, vulture, parrot, tonguetip, gorilla, carriagereturn, oneskate, bathtub, smithsblock)}
MOTES = {n: (lambda draw=f: abeam(draw())) for n, f in MOTES.items()}
# the weather, the thing looked for in it, and one in how many it is
PAIRS = {"Ancientgames": ("Leaf", "Discusman", 4), "Overthethird": ("Dart", "Hurdler", 4), "Backwardsonpurpose": ("Drop", "Sculler", 4), "Highkicks": ("Splinter", "Highkick", 4), "Secondserve": ("Star", "Overarm", 4),
         "Kerbside": ("Bolt", "Kickflip", 4), "Longshipweather": ("Snowflake", "Norseman", 4), "Elementary": ("Splinter", "Sleuth", 4), "Redskirts": ("Petal", "Flamenco", 4), "Reared": ("Grain", "Stallion", 4),
         "Noneofthese": ("Bubbles", "Platypus", 4), "Rolledup": ("Ash", "Armadillo", 4), "Nohurry": ("Bone", "Vulture", 4), "Repeatafterme": ("Feather", "Parrot", 4), "Lastofafly": ("Fly", "Tonguetip", 4),
         "Knuckles": ("Leaf", "Gorilla", 4), "Firstline": ("Note", "Carriagereturn", 4), "Topofthestairs": ("Confetti", "Oneskate", 4), "Bathnight": ("Bubbles", "Bathtub", 4), "Lookup": ("Spark", "Smithsblock", 4)}
