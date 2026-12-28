"""Twenty motes more, cut out as those in passersby.py are: animals nobody expects to meet, some that were never there at all, and
what the band left behind.

`side` outlines are (z, y) with the front at +z, `flat` ones (x, z) with the top at +z; one outline of n points costs 4 n - 4 triangles."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from . import solids as S
from .paperwork import mirrored
from .sundries import abeam, facing, flat, side

TURN = 2 * math.pi


def _long(a, b, r):
    """The outline of a sausage from a to b, eight points."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array([-d[1], d[0]])
    return [tuple(q) for q in (a - r * n * 0.8 - r * d * 0.6, b - r * n * 0.8 + r * d * 0.6, b + r * n * 0.8 + r * d * 0.6, a + r * n * 0.8 - r * d * 0.6)]


def cockerel():
    """A cockerel, up before everybody."""
    return side([(4.6, 4.2), (6.2, 3.4), (4.6, 2.8), (4.0, 1.6), (4.2, -0.6), (2.4, -2.8), (1.0, -3.4), (1.7, -6.6), (-0.4, -6.6), (-0.4, -3.4), (-2.6, -1.8), (-4.0, 0.4), (-7.0, -0.8), (-7.6, 2.8), (-5.6, 5.6), (-3.2, 4.2), (-1.8, 1.4), (1.2, 1.8), (2.2, 5.0), (3.0, 6.8), (4.4, 5.6)], 1.4)


def llama():
    """A llama, not impressed."""
    return side([(5.6, 5.0), (3.9, 6.0), (3.3, 7.8), (2.7, 6.0), (2.0, 1.8), (-3.2, 2.2), (-4.4, 3.0), (-4.4, 0.6), (-3.9, -6.2), (-2.4, -6.2), (-2.1, -1.4), (1.5, -1.6), (1.7, -6.2), (3.2, -6.2), (3.7, 0.2), (4.3, 3.8), (5.6, 3.9)], 2.0)


def leapfrog():
    """A frog, half way there."""
    return side([(6.8, 4.2), (5.4, 5.8), (4.2, 6.0), (3.6, 5.2), (0.4, 3.4), (-2.2, 0.6), (-4.6, 0.8), (-7.6, -4.2), (-7.2, -6.2), (-6.0, -5.8), (-6.2, -4.4), (-4.2, -1.4), (-3.4, -2.6), (-0.4, -2.0), (1.8, 0.2), (2.8, -2.8), (4.4, -3.4), (4.6, -2.4), (3.8, -1.8), (3.8, 1.6), (6.2, 3.0)], 1.8)


def moose():
    """A moose, looking straight at you."""
    return flat(mirrored([(0, 2.2), (2.8, 1.8), (3.2, 5.6), (4.6, 3.2), (6.8, 6.0), (6.4, 1.4), (4.0, -0.2), (2.2, -0.2), (1.5, -3.2), (2.2, -5.8), (0, -7.0)]), 1.8)


def stork():
    """A stork, with a delivery."""
    return side([(4.0, 5.8), (2.8, 6.6), (1.8, 5.6), (1.8, 2.6), (0.2, 1.8), (-5.4, -0.6), (-2.4, -1.4), (-0.9, -1.4), (-1.1, -7.2), (-0.1, -7.2), (0.2, -1.2), (2.2, 0.0), (3.0, 2.2), (2.9, 4.8), (6.4, 3.8), (5.6, 2.2), (6.0, 0.4), (7.6, 0.2), (8.4, 1.8), (7.2, 3.8), (7.0, 4.8)], 1.4)


def dodo():
    """A dodo. There were some left after all."""
    return side([(3.2, 5.8), (2.0, 5.0), (1.5, 2.6), (-1.6, 3.2), (-3.8, 2.2), (-5.4, 4.0), (-6.4, 2.2), (-4.6, -0.8), (-2.2, -3.2), (-0.8, -3.6), (-0.8, -6.0), (1.6, -6.0), (0.6, -3.6), (2.8, -2.6), (4.0, 0.0), (3.7, 2.8), (5.0, 3.2), (6.4, 1.4), (7.4, 3.0), (5.8, 5.2)], 2.2)


def mermaid():
    """A mermaid, not staying."""
    return side([(3.0, 7.0), (4.2, 5.8), (3.4, 4.2), (5.8, 1.8), (5.2, 1.0), (2.8, 2.6), (2.6, -1.0), (2.2, -4.2), (0.0, -6.2), (-3.6, -6.0), (-7.2, -7.2), (-5.6, -4.6), (-7.4, -1.6), (-4.0, -3.8), (-0.8, -4.2), (0.2, -2.0), (0.6, 1.4), (-0.8, 2.6), (1.2, 6.0)], 1.3)


def unicorn():
    """A unicorn, rearing up."""
    return side([(4.4, 5.0), (6.0, 8.6), (3.6, 5.8), (1.8, 4.6), (0.6, 1.6), (-2.6, -0.6), (-4.8, 0.2), (-6.4, -3.2), (-4.2, -2.0), (-4.4, -7.0), (-3.2, -7.0), (-2.4, -3.2), (-0.8, -6.6), (0.4, -6.4), (-0.4, -2.2), (2.8, -0.6), (5.6, -1.6), (5.2, 0.0), (3.4, 1.0), (4.2, 3.4), (5.8, 2.8)], 1.5)


def surfer():
    """Somebody standing on a wave."""
    return side([(7.6, -3.4), (5.0, -4.6), (-6.6, -5.6), (-7.0, -4.8), (-2.8, -4.2), (-2.2, -1.4), (0.0, 0.0), (-0.9, 2.2), (-4.8, 3.0), (-4.6, 4.0), (0.4, 4.0), (0.6, 6.0), (2.0, 6.4), (2.5, 5.0), (2.0, 3.8), (5.6, 2.2), (5.2, 1.4), (1.7, 2.0), (2.9, -0.6), (2.6, -3.8)], 1.3)


def cherub():
    """The one with the bow."""
    body = side([(1.2, 6.4), (2.5, 5.0), (1.6, 3.8), (5.0, 3.4), (5.0, 2.6), (1.6, 2.0), (0.2, -5.8), (-0.9, -5.8), (-1.0, 0.4), (-3.6, 0.2), (-6.2, 2.4), (-5.6, 5.8), (-0.9, 2.8), (-0.4, 5.2)], 1.2)
    return M.join(body, side([(3.4, 7.2), (6.2, 5.2), (7.0, 3.0), (6.2, 0.8), (3.4, -1.2), (5.4, 3.0)], 0.5))


def broomrider():
    """Somebody late for a coven."""
    return side([(2.6, 7.6), (3.0, 4.6), (4.2, 4.2), (3.0, 3.4), (3.0, 1.8), (4.8, -0.6), (8.0, 0.2), (8.0, -0.5), (3.6, -2.0), (4.4, -4.4), (3.2, -4.4), (1.8, -2.4), (-3.4, -3.4), (-7.8, -5.4), (-7.4, -2.0), (-3.6, -2.4), (-2.8, -1.4), (-3.4, 0.8), (0.4, 1.6), (0.8, 3.6), (0.0, 4.4)], 1.3)


def balloondog():
    """A dog, made of one long balloon."""
    return M.join(*(side(_long(a, b, r), 1.8 * r) for a, b, r in (((-2.8, 0.4), (3.0, 0.4), 1.5), ((3.2, -0.2), (3.8, -5.6), 1.3), ((-3.0, -0.2), (-3.8, -5.6), 1.3), ((2.6, 1.2), (3.4, 4.6), 1.1), ((3.4, 4.2), (7.2, 3.6), 1.3), ((3.0, 4.6), (1.4, 7.6), 1.2))), side([(-4.2, 0.8), (-3.0, 1.0), (-5.6, 6.2), (-6.8, 5.4)][:3], 1.2))


def scooter():
    """A scooter."""
    tyre = lambda z: side([(2.1 * math.cos(b) + z, 2.1 * math.sin(b) - 4.0) for b in np.arange(6) * TURN / 6], 0.9)
    return M.join(tyre(5.2), tyre(-4.6), side([(2.0, 5.4), (4.0, 5.0), (5.2, -2.8), (2.6, -3.8), (-4.0, -3.8), (-7.0, -1.4), (-5.4, 1.6), (-0.4, 1.0), (0.2, -2.0), (2.4, -2.2)], 1.6))


def wateringcan():
    """A watering can."""
    return M.join(side([(3.0, 2.8), (3.4, -1.0), (6.4, 4.2), (5.8, 5.2), (8.6, 4.0), (7.6, 3.4), (3.6, -4.0), (-3.0, -4.0), (-3.0, 2.8)], 3.0), M.tube([(0, 2.6, 2.2), (0, 5.6, 0.6), (0, 5.4, -3.6), (0, 2.6, -5.4), (0, -2.0, -2.8)], 0.55, sides=3))


def saxophone():
    """A saxophone."""
    return side([(4.4, 7.2), (1.6, 7.6), (0.4, 6.4), (-2.8, -3.6), (-1.8, -6.2), (0.8, -6.8), (3.0, -5.0), (6.6, 0.2), (3.0, 1.4), (1.4, -3.4), (0.4, -4.2), (-0.6, -3.4), (1.6, 5.4), (2.2, 6.2), (4.4, 6.0)], 1.8)


def harp():
    """A harp."""
    frame = side([(3.8, -6.6), (5.0, -6.6), (5.2, 6.6), (4.4, 7.6), (3.2, 6.4), (0.4, 4.0), (-3.4, 5.0), (-5.4, 3.8), (-5.0, 2.8), (-3.2, 3.4), (0.6, 2.4), (3.8, 4.6)], 1.2)
    board = side([(3.8, -6.6), (5.0, -5.0), (-3.6, 4.2), (-5.4, 3.4)], 2.2)
    return M.join(frame, board, *(M.strut((0, a, z), (0, b, z), 0.25, sides=3) for z, a, b in ((0.4, -0.6, 3.0), (2.2, -2.6, 3.8))))


def knight():
    """The piece that never goes straight."""
    return side([(1.0, 6.8), (-0.4, 5.6), (-2.6, 3.8), (-3.4, 0.6), (-2.6, -3.0), (-3.8, -4.4), (-3.8, -6.2), (3.8, -6.2), (3.8, -4.4), (2.6, -3.0), (0.6, 0.4), (3.0, 0.8), (4.6, -0.2), (5.4, 1.2), (3.4, 4.6), (1.8, 5.4)], 2.6)


def moustache():
    """A moustache, waxed."""
    return flat(mirrored([(0, 1.2), (1.6, 2.2), (3.6, 1.4), (5.4, 0.4), (6.9, 1.2), (7.0, 3.0), (8.0, 1.2), (6.8, -1.4), (4.0, -2.2), (1.4, -1.6), (0, -0.2)]), 1.8)


def shades():
    """Dark glasses, for a bright place."""
    arm = lambda e: M.strut((e * 6.6, 0, 1.6), (e * 6.0, -7.0, 0.6), 0.35, sides=3)
    return M.join(flat(mirrored([(0, 1.0), (1.5, 1.8), (7.2, 2.4), (6.4, -1.4), (4.0, -2.8), (1.9, -1.6), (1.1, 0.5), (0, 0.4)]), 0.8), arm(1), arm(-1))


def cobra():
    """A cobra, listening to the band."""
    hood = flat(mirrored([(0, 7.0), (1.4, 6.2), (1.2, 4.6), (3.6, 2.2), (2.2, -1.6), (0, -4.6)]), 1.4)
    loop = lambda r, z: flat([(r, z), (r - 1.2, z + 1.1), (1.2 - r, z + 1.1), (-r, z), (1.2 - r, z - 1.1), (r - 1.2, z - 1.1)], 3.0)
    return M.join(hood, loop(4.2, -4.4), loop(5.6, -6.5))


MOTES = {f.__name__.capitalize(): f for f in (cockerel, llama, leapfrog, moose, stork, dodo, mermaid, unicorn, surfer, cherub, broomrider, balloondog, scooter, wateringcan, saxophone, harp, knight, moustache, shades, cobra)}
FACING = "Moose Moustache Shades Cobra".split()
MOTES = {n: (lambda draw=f, turned=facing if n in FACING else abeam: turned(draw())) for n, f in MOTES.items()}
# the weather, the thing looked for in it, and one in how many it is
PAIRS = {"Crackofdawn": ("Petal", "Cockerel", 4), "Highpasture": ("Snowflake", "Llama", 4), "Leapyear": ("Drop", "Leapfrog", 4), "Moosecall": ("Snowflake", "Moose", 4), "Newarrival": ("Feather", "Stork", 4),
         "Notgoneyet": ("Leaf", "Dodo", 4), "Onlyatlowtide": ("Bubbles", "Mermaid", 4), "Onceuponatime": ("Spark", "Unicorn", 4), "Surfsup": ("Drop", "Surfer", 4), "Lovestruck": ("Petal", "Cherub", 4),
         "Hallowseve": ("Leaf", "Broomrider", 4), "Partytrick": ("Confetti", "Balloondog", 4), "Zipalong": ("Ring", "Scooter", 4), "Greenfingers": ("Petal", "Wateringcan", 4), "Latenightjazz": ("Rain", "Saxophone", 4),
         "Plucked": ("Feather", "Harp", 4), "Twouponeacross": ("Grain", "Knight", 4), "Waxed": ("Splinter", "Moustache", 4), "Sunnyspell": ("Spark", "Shades", 4), "Charmed": ("Grain", "Cobra", 4)}
