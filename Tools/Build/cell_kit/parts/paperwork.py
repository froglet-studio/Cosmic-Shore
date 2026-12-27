"""Twenty motes more, cut out as those in sundries.py are: animals, things to ride and to wear, and things found on the way.

`side` outlines are (z, y) with the front at +z, `flat` ones (x, z) with the top at +z; each is one outline of any shape where one
will do, at 4 n - 4 triangles for n points. `shards.py` holds how a mote is turned, but these turn themselves."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from . import solids as S
from .sundries import abeam, facing, flat, side

TURN = 2 * math.pi


def mirrored(half):
    """An outline from its right-hand half, top to bottom."""
    return list(half) + [(-x, z) for x, z in half[::-1] if abs(x) > 1e-9]


def cottage():
    """A cottage, chimney and all, its door in the front."""
    wall = flat([(0, 5.2), (1.6, 3.6), (1.6, 5.4), (2.8, 5.4), (2.8, 2.4), (5.0, 0.2), (3.8, 0.2), (3.8, -4.6), (-3.8, -4.6), (-3.8, 0.2), (-5.0, 0.2)], 2.0)
    return M.join(wall, flat([(-0.9, -1.4), (0.9, -1.4), (0.9, -4.6), (-0.9, -4.6)], 2.7), flat([(1.8, -0.6), (3.0, -0.6), (3.0, -2.0), (1.8, -2.0)], 2.7))


def hand():
    """A hand, held up."""
    return flat([(-1.9, -5.6), (1.7, -5.6), (2.4, -1.4), (5.0, 1.6), (4.0, 2.6), (2.2, 1.0), (2.3, 5.4), (1.3, 5.6), (0.9, 1.6), (0.5, 6.6), (-0.6, 6.6), (-0.7, 1.6), (-1.3, 6.0), (-2.4, 5.8), (-1.9, 1.2), (-3.1, 4.4), (-4.0, 3.9), (-3.0, -1.4)], 1.0)


def pickaxe():
    """A pickaxe."""
    return M.join(flat([(0, 5.0), (2.6, 4.6), (5.8, 2.4), (2.6, 3.2), (0, 3.4), (-2.6, 3.2), (-5.8, 2.4), (-2.6, 4.6)], 0.9), M.strut((0, 0, 5.6), (0, 0, -6.6), 0.9, sides=4))


def hardhat():
    """A miner's hat with its lamp lit."""
    dome = [(3.6 * math.cos(a), 3.8 * math.sin(a) - 1.4) for a in np.linspace(0, math.pi, 8)]
    return M.join(flat([(5.2, -2.4), (5.2, -1.4)] + dome + [(-5.2, -1.4), (-5.2, -2.4)], 2.0), S.cut([(1.1 * math.cos(a), 1.1 * math.sin(a) + 0.6) for a in np.arange(5) * TURN / 5], 3.0))


def cartwheel():
    """A wheel off a cart."""
    a = np.arange(9) * TURN / 9
    return M.join(M.tube(np.column_stack([4.8 * np.cos(a), 0 * a, 4.8 * np.sin(a)]), 0.9, sides=3, closed=True), *(M.strut((4.8 * math.cos(b), 0, 4.8 * math.sin(b)), (-4.8 * math.cos(b), 0, -4.8 * math.sin(b)), 0.55, sides=3) for b in (0.0, TURN / 6, TURN / 3)))


def cow():
    """A cow."""
    return side([(7.0, 1.6), (6.4, 3.4), (5.6, 4.6), (4.9, 3.4), (3.4, 2.8), (-4.4, 2.8), (-5.4, 1.8), (-5.7, -2.4), (-4.9, -0.4), (-4.8, -4.4), (-3.5, -4.4), (-3.2, -1.2), (-1.6, -1.9), (0.8, -1.1), (1.8, -1.1), (2.0, -4.4), (3.3, -4.4), (3.8, -0.4), (5.0, 1.4), (6.2, 1.0)], 1.7)


def goat():
    """A goat, standing on something it should not be."""
    return side([(6.0, 2.2), (5.0, 3.6), (4.2, 3.9), (2.2, 6.2), (3.2, 3.6), (2.4, 1.6), (-3.2, 1.6), (-4.8, 3.2), (-4.1, 0.6), (-3.8, -4.4), (-2.7, -4.4), (-2.1, -1.0), (1.2, -1.0), (1.6, -4.4), (2.7, -4.4), (3.4, 0.4), (4.6, 1.8), (4.7, 0.0), (5.4, 1.6)], 1.3)


def fox():
    """A fox, brush out behind."""
    return side([(7.0, 1.2), (5.2, 2.6), (4.9, 4.0), (4.1, 2.8), (2.6, 1.5), (-2.6, 1.4), (-4.4, 2.2), (-7.6, 1.6), (-8.4, 0.2), (-5.6, -0.4), (-3.6, 0.1), (-4.1, -3.4), (-3.1, -3.4), (-1.9, -0.6), (1.6, -0.6), (1.9, -3.4), (2.9, -3.4), (3.6, 0.2), (5.0, 0.6)], 1.2)


def pig():
    """A pig."""
    tail = M.tube([(0, 1.0, -4.8), (0.4, 2.0, -5.6), (-0.4, 2.4, -5.0), (0, 3.0, -5.8)], 0.4, sides=3)
    return M.join(side([(6.4, 0.9), (4.8, 2.0), (4.4, 3.5), (3.4, 2.6), (0.0, 3.0), (-3.8, 2.4), (-5.0, 0.4), (-4.6, -3.6), (-3.2, -3.6), (-2.8, -1.8), (1.4, -1.8), (1.8, -3.6), (3.1, -3.6), (3.6, -1.0), (6.2, -0.7)], 2.2), tail)


def whale():
    """A whale, blowing."""
    jet = lambda e: M.tube([(0, 2.2, 2.6), (0, 4.4, 2.6 + 0.2 * e), (0, 5.2, 2.6 + 1.6 * e)], 0.4, sides=3)
    return M.join(side([(6.6, -0.4), (5.8, 1.6), (3.0, 2.4), (-1.0, 1.6), (-4.8, 0.2), (-6.2, 2.4), (-7.6, 3.2), (-7.0, 1.4), (-8.0, 0.0), (-5.6, -0.6), (-2.0, -2.0), (3.0, -2.4), (6.0, -1.6)], 2.2), jet(1), jet(-1))


def crocodile():
    """A crocodile with its mouth open."""
    return side([(8.0, 3.2), (4.4, 2.2), (3.4, 2.7), (2.4, 1.4), (-2.6, 1.2), (-8.4, -0.6), (-3.8, -0.6), (-4.2, -2.4), (-2.8, -2.4), (-2.2, -0.9), (1.0, -0.9), (0.9, -2.4), (2.3, -2.4), (2.8, -0.6), (7.8, -0.4), (7.8, 0.3), (4.2, 0.8)], 1.7)


def camel():
    """A camel, two humps."""
    return side([(7.2, 3.6), (6.0, 4.8), (5.0, 4.2), (4.4, 0.6), (3.0, 1.6), (1.9, 4.0), (0.8, 2.0), (-0.4, 2.0), (-1.7, 4.0), (-3.0, 1.6), (-4.4, 0.8), (-4.0, -4.8), (-2.9, -4.8), (-2.5, -0.9), (1.6, -0.9), (1.8, -4.8), (2.9, -4.8), (3.6, -1.0), (5.4, -0.4), (6.0, 3.2)], 1.4)


def bicycle():
    """A bicycle."""
    q = np.arange(8) * TURN / 8 + TURN / 16
    tyre = lambda z: side([(2.7 * math.cos(b) + z, 2.7 * math.sin(b) - 1.8) for b in q], 0.4)
    rod = lambda a, b: M.spike((0, *a), (0, *b), 0.5, 3)
    return M.join(tyre(4.0), tyre(-4.0), rod((2.4, 2.6), (-1.8, 4.3)), rod((2.6, -2.8), (-2.0, 0.2)), rod((-1.8, -4.0), (3.9, -1.2)), rod((-1.8, 0.0), (2.2, 3.2)), rod((3.8, 2.0), (4.4, 4.4)), rod((3.0, -2.6), (2.9, -0.4)))


def bus():
    """A bus with two floors."""
    deck = lambda y, h, a, b: side([(b, y + h), (b, y), (a, y), (a, y + h)], 2.8)
    wheel = lambda z: side([(z + 1.6, -3.4), (z - 1.6, -3.4), (z - 0.8, -5.4), (z + 0.8, -5.4)], 3.4)
    return M.join(deck(3.6, 1.0, -5.6, 5.4), deck(0.4, 1.2, -5.6, 5.6), deck(-4.0, 2.4, -5.6, 5.8), *(M.strut((0, -3.0, z), (0, 4.0, z), 1.6, sides=3) for z in (-4.8, 4.8)), wheel(3.4), wheel(-3.2))


def dress():
    """A frock."""
    return flat(mirrored([(0, 3.8), (1.4, 5.6), (2.2, 5.6), (1.7, 3.0), (1.3, 1.2), (2.6, -1.8), (4.4, -5.4), (1.6, -4.8), (0, -5.6)]), 0.9)


def trousers():
    """A pair of trousers."""
    return flat(mirrored([(2.3, 5.4), (2.9, 1.6), (3.3, -5.6), (1.0, -5.6), (0, 1.0)]), 1.2)


def shopclock():
    """A clock, at ten past ten as they always are in shops."""
    a = np.arange(10) * TURN / 10
    points = lambda x, z, w: flat([(x, z), (-0.2 * x - w * z, -0.2 * z + w * x), (-0.2 * x + w * z, -0.2 * z - w * x)], 2.4)
    return M.join(flat([(5.0 * math.cos(q), 5.0 * math.sin(q)) for q in a], 1.0), points(3.4, 2.0, 0.16), points(-2.1, 1.5, 0.26), flat([(0.6, 4.8), (0.9, 6.2), (-0.9, 6.2), (-0.6, 4.8)], 0.9))


def coathanger():
    """A coat hanger."""
    return M.join(M.tube([(0, 0, 1.6), (6.0, 0, -2.2), (-6.0, 0, -2.2)], 0.8, sides=3, closed=True), M.tube([(0, 0, 1.6), (0, 0, 2.8), (1.4, 0, 3.8), (0.7, 0, 5.2), (-0.9, 0, 4.8)], 0.6, sides=3))


def heron():
    """A heron, waiting."""
    return M.join(side([(6.2, 4.8), (3.0, 5.4), (2.0, 6.0), (0.2, 6.2), (1.0, 5.2), (1.9, 3.4), (0.8, 1.8), (-1.6, 1.4), (-4.6, -1.4), (-1.0, -0.8), (1.6, 0.2), (2.7, 2.6), (2.4, 4.6)], 1.0), *(M.strut((x, -0.2, z), (x, -6.4, z), 0.36, sides=3) for x, z in ((-0.2, -0.4), (0.2, 0.7))))


def firtree():
    """A fir tree."""
    return flat(mirrored([(0, 6.6), (2.0, 3.2), (1.0, 3.2), (3.1, 0.0), (1.6, 0.0), (4.3, -3.8), (0.8, -3.8), (0.8, -6.0)]), 0.9)


MOTES = {f.__name__.capitalize(): f for f in (cottage, hand, pickaxe, hardhat, cartwheel, cow, goat, fox, pig, whale, crocodile, camel, bicycle, bus, dress, trousers, shopclock, coathanger, heron, firtree)}
SIDEWAYS = "Cow Goat Fox Pig Whale Crocodile Camel Bicycle Bus Heron".split()
MOTES = {n: (lambda draw=f, turned=abeam if n in SIDEWAYS else facing: turned(draw())) for n, f in MOTES.items()}
# the weather, the thing looked for in it, and one in how many it is
PAIRS = {"Chimneys": ("Snowflake", "Cottage", 4), "Highfive": ("Confetti", "Hand", 3), "Digdeep": ("Sherd", "Pickaxe", 4), "Nightshift": ("Dust", "Hardhat", 4), "Cartload": ("Shaving", "Cartwheel", 4),
         "Milking": ("Petal", "Cow", 4), "Billygoat": ("Splinter", "Goat", 4), "Afterdark": ("Leaf", "Fox", 4), "Sty": ("Drop", "Pig", 4), "Thereshe": ("Bubbles", "Whale", 4),
         "Smile": ("Bubbles", "Crocodile", 4), "Saltroad": ("Grain", "Camel", 4), "Downhillfast": ("Leaf", "Bicycle", 4), "Threeatonce": ("Rain", "Bus", 4), "Ballgown": ("Feather", "Dress", 4),
         "Dryingday": ("Pappus", "Trousers", 4), "Tenpastten": ("Pappus", "Shopclock", 4), "Wardrobe": ("Button", "Coathanger", 3), "Waterside": ("Drop", "Heron", 4), "Treeline": ("Snowflake", "Firtree", 4)}
