"""Twenty-four more motes a pilot can name, for the subjects the first ones left out: books, tools of science, sweets,
small animals and things people carry.

Front along +z, about ten units long, at most eighty triangles, as in shards.py."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from . import solids as S
from .trinkets import hoop, spokes

TURN = 2 * math.pi


def book():
    """A book fallen open, spine down."""
    leaf = lambda e: S.outward(M.skin([np.array([(0, -0.5, z), (e * 2.0, 0.9, z), (e * 4.2, 0.7, z), (e * 4.4, 0.0, z), (e * 2.0, 0.1, z), (0, -1.2, z)]) for z in (-3.2, 3.2)]))
    return M.join(leaf(1), leaf(-1), S.cut([(-0.35, -4.6), (0.35, -4.6), (0.35, 3.0), (-0.35, 3.0)], 0.35))


def suitcase():
    """A suitcase, handle first, two straps round it."""
    a = np.linspace(0, math.pi, 4)
    return M.join(S.cut([(-4.2, -3.2), (4.2, -3.2), (4.2, 2.4), (-4.2, 2.4)], 2.2), *(S.cut([(x - 0.4, -3.6), (x + 0.4, -3.6), (x + 0.4, 2.8), (x - 0.4, 2.8)], 2.8) for x in (-2.4, 2.4)),
                  M.tube([(1.3 * math.cos(t), 0, 2.4 + 1.7 * math.sin(t)) for t in a], 0.5, sides=3))


def locomotive():
    """A small steam engine, chimney up, buffers first."""
    boiler = M.strut((0, 0.3, -1.4), (0, 0.3, 4.6), 2.5, sides=6)
    cab = M.strut((0, 0.9, -4.6), (0, 0.9, -1.6), 3.2, 3.6, up=(0, 1, 0), sides=4)
    return M.join(boiler, cab, M.strut((0, 1.0, 3.4), (0, 3.9, 3.4), 1.0, sides=4), *(M.strut((-1.7, -1.5, z), (1.7, -1.5, z), 1.9, sides=5) for z in (-2.8, 2.6)))


def crab():
    """A crab, claws up."""
    legs = [M.spike((e * 2.0, 0, z), (e * 4.7, -1.2, z * 1.7 - 0.8), 0.55, 3) for e in (-1, 1) for z in (-1.3, -0.2, 0.9)]
    arm = lambda e: M.join(M.strut((e * 2.0, 0, 1.2), (e * 3.6, 0.2, 2.8), 0.6, sides=3), M.spike((e * 3.6, 0.2, 2.6), (e * 2.2, 0.4, 5.4), 1.2, 3), M.spike((e * 3.8, 0.2, 2.6), (e * 3.8, 0.4, 5.0), 0.8, 3))
    return M.join(S.ball((2.7, 1.2, 1.9), (0, 0, 0)), *legs, arm(1), arm(-1))


def doughnut():
    """A ring doughnut, iced on one side."""
    return M.join(hoop(2.7, 2.2, 8, thick=1.9), hoop(2.7, 2.0, 5, (0, 0.6, 0), thick=1.4))


def cheese():
    """A wedge of cheese with a bite of holes."""
    wedge = S.cut([(-2.7, -3.6), (0, -4.2), (2.7, -3.6), (0.0, 5.4)], 2.4)
    return M.join(wedge, *(S.ball((r, 0.45, r), (x, 1.25, z)) for x, z, r in ((-0.6, -2.2, 0.8), (0.9, -0.6, 0.6), (0.0, 1.6, 0.5))))


def icecream():
    """Two scoops in a cone, cone last."""
    return M.join(S.turned([(-6.0, 0.05), (0.8, 2.0)], 6), S.ball((2.3, 2.3, 1.9), (0, 0, 1.9)), S.ball((1.8, 1.8, 1.7), (0.3, 0, 4.4)))


def strawberry():
    """A strawberry under its green star."""
    return M.join(S.turned([(-4.4, 0.1), (-1.6, 2.2), (1.2, 2.9), (2.6, 1.8)], 6), *(M.spike((0, 0, 2.6), tuple(R @ np.array([3.0, 0, 2.3])), 1.0, 3) for R in spokes(5)), M.strut((0, 0, 2.4), (0.4, 0, 4.8), 0.4, sides=3))


def pinecone():
    """A pine cone, its scales open."""
    rows = [M.join(*(M.spike(tuple(R @ np.array([r * 0.3, 0, z - 0.8])), tuple(R @ np.array([r, 0, z + 1.3])), 1.5, 3) for R in spokes(n, k * 0.5))) for k, (z, r, n) in enumerate(((-3.0, 2.6, 4), (-0.9, 3.0, 4), (1.2, 2.3, 4)))]
    return M.join(*rows, S.turned([(-4.6, 0.4), (-1.0, 1.4), (4.4, 0.1)], 4))


def snail():
    """A snail, horns first, its shell on its back."""
    shell = M.join(M.strut((-1.2, 1.5, -0.8), (1.2, 1.5, -0.8), 5.0, sides=7), M.strut((-1.7, 1.7, -0.6), (1.7, 1.7, -0.6), 2.7, sides=5))
    return M.join(M.tube([(0, -1.0, -5.0), (0, -1.0, 1.6), (0, 0.6, 4.2)], 1.5, 1.2, up=(1, 0, 0), sides=4, taper=lambda s: 0.3 + 0.7 * math.sin(math.pi * min(1, 0.15 + s))), shell,
                  *(M.spike((e * 0.3, 0.7, 4.0), (e * 1.0, 2.6, 5.4), 0.35, 3) for e in (-1, 1)))


def spider():
    """A spider, all eight legs bent."""
    legs = []
    for e in (-1, 1):
        for z in (-1.2, -0.3, 0.6, 1.5):
            legs.append(M.spike((e * 0.5, 0, 0.8 + z * 0.4), (e * 4.6, -1.4, z * 2.7), 0.5, 3))
    return M.join(S.ball((1.7, 1.5, 2.1), (0, 0.3, -2.2)), S.ball((1.1, 0.9, 1.2), (0, 0, 1.0)), *legs)


def caterpillar():
    """A caterpillar, humped in the middle."""
    return M.join(*(S.ball((1.4, 1.5, 1.9), p) for p in ((0, 0.0, -2.9), (0, 1.1, 0.0), (0, 0.1, 2.9))), *(M.spike((e * 0.5, 1.1, 3.9), (e * 1.2, 2.9, 4.9), 0.35, 3) for e in (-1, 1)))


def chair():
    """A plain wooden chair."""
    seat = M.strut((0, 0, -2.0), (0, 0, 2.0), 4.0, 0.6, up=(0, 1, 0), sides=4)
    legs = [M.strut((x, 0, z), (x, -4.2, z), 0.6, sides=3) for x in (-1.6, 1.6) for z in (-1.6, 1.6)]
    back = [M.strut((x, 0, -1.7), (x, 4.8, -2.2), 0.6, sides=3) for x in (-1.6, 1.6)]
    return M.join(seat, *legs, *back, M.strut((-1.9, 4.2, -2.1), (1.9, 4.2, -2.1), 1.4, 0.5, up=(0, 1, 0), sides=3))


def scissors():
    """Scissors, a little open, points first."""
    half = lambda e: M.join(M.spike((-e * 0.9, 0, -2.0), (e * 1.3, 0, 6.6), 1.0, 3), hoop(1.35, 0.6, 5, (-e * 1.9, 0, -3.8)))
    return M.join(half(1), half(-1))


def reel():
    """A reel of thread, the end of it loose."""
    return M.join(*(S.turned([(z - 0.45, 2.5), (z + 0.45, 2.5)], 6) for z in (-2.9, 2.9)), S.turned([(-2.5, 1.9), (2.5, 1.9)], 6),
                  M.tube([(1.9, 0, 1.0), (3.6, 0.4, 3.0), (2.8, 0.2, 5.6)], 0.35, sides=3))


def sword():
    """A sword, point first."""
    return M.join(S.cut([(-0.9, -2.0), (-0.8, 5.0), (0, 7.4), (0.8, 5.0), (0.9, -2.0)], 0.5), M.strut((-2.7, 0, -2.3), (2.7, 0, -2.3), 0.8, sides=4), M.strut((0, 0, -2.3), (0, 0, -5.2), 0.7, sides=4), S.ball((0.9, 0.9, 0.9), (0, 0, -5.8)))


def shield():
    """A knight's shield, its boss and its cross."""
    face = S.cut([(-3.4, 4.0), (0, 4.8), (3.4, 4.0), (3.2, -0.6), (1.9, -3.4), (0, -5.2), (-1.9, -3.4), (-3.2, -0.6)], 0.9)
    return M.join(face, M.strut((0, 0.5, 4.2), (0, 0.5, -4.4), 0.9, 0.9, up=(0, 1, 0), sides=3), M.strut((-3.0, 0.5, 1.4), (3.0, 0.5, 1.4), 0.9, 0.9, up=(0, 1, 0), sides=3), S.ball((1.1, 0.7, 1.1), (0, 0.9, 1.4)))


def scroll():
    """A scroll, half unrolled."""
    sheet = M.strut((0, 0, -3.4), (0, 0, 3.4), 4.6, 0.3, up=(0, 1, 0), sides=4)
    return M.join(sheet, *(M.strut((-2.7, 0.4 * e, 3.6 * e), (2.7, 0.4 * e, 3.6 * e), 1.8, sides=6) for e in (-1, 1)))


def flask():
    """A chemist's flask, neck first, a bubble leaving it."""
    return M.join(S.turned([(-4.2, 3.2), (-3.4, 3.4), (1.6, 0.8), (4.4, 0.8)], 5), S.turned([(4.2, 1.3), (4.9, 1.3)], 4), S.ball((0.7, 0.7, 0.7), (0.4, 0, 6.6)))


def magnet():
    """A horseshoe magnet, poles first."""
    a = np.linspace(math.pi, TURN, 5)
    bend = [(-2.4, 0, 1.6)] + [(2.4 * math.cos(t), 0, -1.6 + 2.6 * math.sin(t)) for t in a] + [(2.4, 0, 1.6)]
    return M.join(M.tube(bend, 1.7, 1.5, up=(0, 1, 0), sides=4), *(M.strut((x, 0, 2.0), (x, 0, 4.0), 2.0, 1.8, up=(0, 1, 0), sides=4) for x in (-2.4, 2.4)))


def telescope():
    """A brass telescope on three legs."""
    return M.join(S.turned([(-5.4, 1.0), (-1.4, 1.0)], 5), S.turned([(-1.6, 1.4), (5.2, 1.7)], 5), *(M.spike((0, -0.4, 0), (3.4 * math.cos(t), -5.4, 3.4 * math.sin(t)), 0.7, 3) for t in np.arange(3) * TURN / 3 + 0.5))


def nest():
    """A nest with two eggs in it."""
    return M.join(hoop(2.9, 2.0, 6, thick=1.9), *(S.ball((1.0, 1.1, 1.5), (x, 0.4, 0)) for x in (-1.0, 1.0)))


def cactus():
    """A cactus with both arms up, in its pot."""
    arm = lambda e, z: M.tube([(0, 0, z), (e * 2.6, 0, z), (e * 2.6, 0, z + 2.8)], 1.1, sides=3)
    return M.join(S.turned([(-3.0, 1.2), (3.6, 1.4), (5.2, 0.5)], 5), arm(1, 0.0), arm(-1, -1.0), S.turned([(-5.8, 1.6), (-2.8, 2.4)], 6))


def ladder():
    """A short ladder."""
    return M.join(*(M.strut((x, 0, -6.4), (x, 0, 6.4), 0.6, sides=3) for x in (-1.7, 1.7)), *(M.strut((-1.7, 0, z), (1.7, 0, z), 0.5, sides=3) for z in (-4.8, -2.4, 0, 2.4, 4.8)))


MOTES = {f.__name__.capitalize(): f for f in (book, suitcase, locomotive, crab, doughnut, cheese, icecream, strawberry, pinecone, snail, spider, caterpillar, chair, scissors, reel, sword, shield, scroll,
                                              flask, magnet, telescope, nest, cactus, ladder)}
# the weather, the thing looked for in it, and one in how many it is
PAIRS = {"Bookshop": ("Feather", "Book", 4), "Departures": ("Confetti", "Suitcase", 4), "Trainset": ("Ash", "Locomotive", 4), "Rockpool": ("Drop", "Crab", 4), "Elevenses": ("Salt", "Doughnut", 4),
         "Larder": ("Grain", "Cheese", 4), "Promenade": ("Drop", "Icecream", 5), "Strawberries": ("Leaf", "Strawberry", 4), "Firwood": ("Snowflake", "Pinecone", 4), "Afterrain": ("Rain", "Snail", 4),
         "Webbing": ("Pappus", "Spider", 4), "Nibbling": ("Leaf", "Caterpillar", 4), "Movingday": ("Splinter", "Chair", 5), "Haircut": ("Feather", "Scissors", 4), "Haberdashery": ("Button", "Reel", 3),
         "Duelling": ("Spark", "Sword", 4), "Heraldry": ("Petal", "Shield", 4), "Decrees": ("Ash", "Scroll", 4), "Laboratory": ("Bubbles", "Flask", 4), "Filings": ("Splinter", "Magnet", 4),
         "Stargazing": ("Star", "Telescope", 4), "Nesting": ("Feather", "Nest", 5), "Mirage": ("Grain", "Cactus", 5), "Scrumping": ("Leaf", "Ladder", 5)}
