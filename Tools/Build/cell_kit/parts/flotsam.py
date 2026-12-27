"""Twenty more motes a pilot can name: small animals on the move, things that fly, garden things, and what people hold.

Front along +z, about ten units long, at most eighty triangles, as in shards.py."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from . import solids as S

TURN = 2 * math.pi


def loft(rows, sides=6):
    """A body along z from (z, half width, half height, middle's y) rows, back to front."""
    return S.outward(M.skin([M.loop(sides, a, b) + np.array([0, y, z]) for z, a, b, y in rows]))


def about_z(a):
    return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])


def swallow():
    """A swallow, forked tail and all."""
    wing = lambda e: S.cut([(e * 0.4, 2.0), (e * 2.6, 2.7), (e * 6.4, -1.8), (e * 0.4, -0.2)], 0.35)
    return M.join(loft(((-2.8, 0.25, 0.25, 0), (1.6, 1.1, 1.0, 0), (4.8, 0.08, 0.08, 0)), 4), wing(1), wing(-1), *(S.cut([(e * 0.1, -1.2), (e * 0.9, -1.8), (e * 2.0, -6.8)], 0.3) for e in (-1, 1)))


def penguin():
    """A penguin under water, where it flies."""
    flap = lambda e: S.cut([(e * 1.2, 1.4), (e * 4.4, -1.4), (e * 4.0, -2.2), (e * 1.4, -0.6)], 0.45)
    return M.join(loft(((-4.6, 0.4, 0.4, 0), (-1.2, 2.0, 1.8, 0), (2.4, 1.2, 1.2, 0), (4.4, 1.0, 1.0, 0.1), (6.4, 0.06, 0.06, 0)), 5), flap(1), flap(-1))


def hatchling():
    """A turtle, one day old."""
    a = np.arange(6) * TURN / 6 + TURN / 12
    shell = S.outward(M.skin([np.column_stack([r * 0.9 * np.cos(a), 0 * a + y, r * np.sin(a) - 0.4]) for y, r in ((-0.5, 3.2), (1.4, 1.6))]))
    fin = lambda e: S.cut([(e * 1.4, 2.4), (e * 6.0, 0.6), (e * 2.0, 0.6)], 0.4)
    return M.join(shell, loft(((2.0, 0.6, 0.6, 0.1), (4.0, 1.0, 0.9, 0.2), (5.4, 0.2, 0.2, 0.1)), 3), fin(1), fin(-1), S.cut([(3.0, -4.4), (0, -2.0), (-3.0, -4.4), (0, -3.6)], 0.35))


def squid():
    """A squid, going backwards as they do: the pointed end first."""
    arms = [M.spike((0.6 * math.cos(a), 0.6 * math.sin(a), -1.4), (1.5 * math.cos(a), 1.5 * math.sin(a), -5.6 - 1.4 * (k % 2)), 0.45, 3) for k, a in enumerate(np.arange(4) * TURN / 4)]
    return M.join(S.turned([(-2.0, 0.9), (-1.0, 0.8), (0.0, 1.4), (3.0, 1.3), (6.4, 0.08)], 5), S.cut([(0, 6.2), (3.2, 3.2), (0, 2.2), (-3.2, 3.2)], 0.35), *arms)


def beetle():
    """A stag beetle, jaws first."""
    legs = [M.strut((-3.0, -0.3, z + k), (3.0, -0.3, z - k), 0.32, sides=3) for z, k in ((0.6, 0.9), (-0.9, 0.0), (-2.0, -1.0))]
    jaw = lambda e: M.tube([(e * 0.6, 0, 2.9), (e * 1.7, 0, 4.2), (e * 0.5, 0, 6.0)], 0.6, 0.5, sides=3, taper=lambda t: 1.1 - 0.6 * t)
    return M.join(loft(((-4.4, 0.5, 0.4, 0), (-1.6, 2.1, 1.3, 0), (1.0, 1.5, 1.0, 0), (3.2, 1.0, 0.6, 0)), 4), *legs, jaw(1), jaw(-1))


def peapod():
    """A pea pod, open, with four peas."""
    side = lambda e: S.cut([(0, 5.6), (e * 1.9, 1.6), (e * 1.9, -1.6), (0, -5.0)], 0.5)
    pea = lambda z, r: loft(((z - r, 0.3 * r, 0.3 * r, 0.5), (z, r, r, 0.5), (z + r, 0.3 * r, 0.3 * r, 0.5)), 3)
    return M.join(side(1), side(-1), *(pea(z, r) for z, r in ((2.4, 1.1), (0.2, 1.3), (-2.0, 1.1))))


def tulip():
    """A tulip on its stalk, a leaf to each side."""
    a = np.arange(6) * TURN / 6
    cup = S.outward(M.skin([np.column_stack([r * np.cos(a), r * np.sin(a), z + k * np.where(np.arange(6) % 2, 1, -1)]) for z, r, k in ((1.2, 0.4, 0), (2.8, 1.9, 0), (5.6, 1.8, 1.0))]))
    return M.join(cup, M.strut((0, 0, 1.4), (0, 0, -6.0), 0.5, sides=3), *(S.cut([(e * 0.2, -5.6), (e * 1.5, -3.0), (e * 2.6, 0.4), (e * 0.7, -2.0)], 0.35) for e in (-1, 1)))


def holly():
    """Two leaves of holly and three berries."""
    leaf = lambda e: M.place(S.cut([(0, 0), (1.7, 1.0), (0.9, 2.2), (1.6, 3.4), (0, 6.4), (-1.6, 3.4), (-0.9, 2.2), (-1.7, 1.0)], 0.35), np.array([[math.cos(e), 0, math.sin(e)], [0, 1, 0], [-math.sin(e), 0, math.cos(e)]]), at=(0, 0, -0.8))
    return M.join(leaf(0.75), leaf(-0.75), *(M.strut((x, -0.7, z), (x, 0.7, z), 1.0, sides=3) for x, z in ((-1.0, -1.7), (1.0, -1.7))))


def kite():
    """A kite with two bows on its tail."""
    bow = lambda z: M.join(*(S.cut([(0, z), (e * 1.7, z + 1.1), (e * 1.7, z - 1.1)], 0.3) for e in (-1, 1)))
    return M.join(S.cut([(0, 6.0), (2.9, 2.8), (0, -2.0), (-2.9, 2.8)], 0.3), M.strut((-2.7, 0.25, 2.8), (2.7, 0.25, 2.8), 0.4, sides=3), M.strut((0, 0, -1.8), (0, 0, -7.6), 0.3, sides=3), bow(-4.2), bow(-7.0))


def papercrane():
    """A crane folded out of paper."""
    wing = lambda e: S.outward(M.skin([np.array([(e * 0.2, 0.2, 1.5), (e * 0.2, 0.2, -1.5), (e * 0.2, -0.3, -1.5), (e * 0.2, -0.3, 1.5)]), np.array([(e * 5.4, 2.4, 0.2), (e * 5.4, 2.4, -0.5), (e * 5.4, 2.2, -0.5), (e * 5.4, 2.2, 0.2)])]))
    return M.join(S.outward(M.spike((0, -1.4, 0), (0, 1.2, 0), 1.7, 4, shoulder=0.5)), wing(1), wing(-1), M.spike((0, -0.4, 0.8), (0, 2.8, 5.0), 0.7, 3), M.spike((0, 2.9, 4.6), (0, 2.0, 6.6), 0.45, 3), M.spike((0, -0.4, -0.8), (0, 3.0, -5.6), 0.7, 3))


def rocket():
    """A rocket, three fins, its fire behind it."""
    fin = lambda a: M.place(S.cut([(0.8, -0.4), (3.0, -4.8), (0.8, -3.4)], 0.4), about_z(a))
    return M.join(S.turned([(-3.8, 1.0), (-1.0, 1.5), (3.4, 1.2), (6.4, 0.06)], 5), *(fin(k * TURN / 3) for k in range(3)), M.spike((0, 0, -3.7), (0, 0, -7.2), 0.8, 3))


def satellite():
    """A satellite with its two wings out."""
    return M.join(S.turned([(-1.8, 1.3), (1.8, 1.3)], 4), *(S.cut([(e * 1.9, 1.3), (e * 6.6, 1.3), (e * 6.6, -1.3), (e * 1.9, -1.3)], 0.25) for e in (-1, 1)), M.strut((-2.0, 0, 0), (2.0, 0, 0), 0.4, sides=3), S.turned([(1.7, 0.3), (3.2, 1.9)], 6), M.strut((0, 0, 3.0), (0, 0, 4.8), 0.3, sides=3))


def wineglass():
    """A glass, foot last."""
    return M.join(S.turned([(-5.6, 2.1), (-5.2, 2.1), (-4.8, 0.3), (-0.6, 0.3), (0.4, 1.7), (2.6, 2.2), (5.0, 1.7)], 5))


def skillet():
    """A frying pan with an egg in it."""
    ring = lambda n, r, y: np.column_stack([r * np.cos(np.arange(n) * TURN / n), 0 * np.arange(n) + y, r * np.sin(np.arange(n) * TURN / n) + 2.4])
    return M.join(S.outward(M.skin([ring(7, 2.6, -0.8), ring(7, 3.3, 0.5), ring(7, 2.9, 0.5), ring(7, 2.4, -0.4)])), M.strut((0, 0.2, -0.6), (0, 0.6, -6.6), 0.9, sides=3), S.outward(M.skin([ring(5, 1.0, -0.4), ring(5, 0.6, 0.6)])))


def axe():
    """An axe, head first."""
    return M.join(M.strut((0, 0, -6.4), (0, 0, 5.4), 0.8, sides=4), S.cut([(-1.1, 5.2), (0.6, 5.0), (3.2, 6.2), (3.6, 4.0), (3.2, 1.8), (0.6, 3.0), (-1.1, 2.8)], 0.9), M.strut((0, 0, -6.6), (0, 0, -5.4), 1.2, sides=4))


def shovel():
    """A spade, blade first."""
    return M.join(S.cut([(0, 6.4), (1.9, 4.8), (2.0, 1.2), (-2.0, 1.2), (-1.9, 4.8)], 0.5), M.strut((0, 0, 1.6), (0, 0, -5.0), 0.6, sides=4), M.tube([(0, 0, -4.8), (1.3, 0, -5.8), (1.1, 0, -6.8), (-1.1, 0, -6.8), (-1.3, 0, -5.8)], 0.55, sides=3, closed=True))


def jigsaw():
    """One piece of a jigsaw: two knobs and two notches."""
    knob = lambda x, z: S.cut([(x + 1.0 * math.cos(a), z + 1.0 * math.sin(a)) for a in np.arange(5) * TURN / 5], 0.9)
    return M.join(S.cut([(-2.6, 2.6), (2.6, 2.6), (2.6, -2.6), (0.9, -2.6), (0, -1.0), (-0.9, -2.6), (-2.6, -2.6), (-2.6, -0.9), (-1.0, 0), (-2.6, 0.9)], 0.9), knob(0, 3.5), knob(3.5, 0))


def violin():
    """A violin, scroll first."""
    half = [(0.0, -1.0), (1.6, -1.6), (0.8, -3.4), (1.9, -4.8), (1.6, -6.2), (0.0, -6.6)]
    return M.join(S.cut([(x, z) for x, z in half] + [(-x, z) for x, z in half[-2:0:-1]], 1.1), M.strut((0, 0.5, -3.4), (0, 0.5, 5.0), 0.6, sides=4), S.ball((0.6, 0.6, 0.8), (0, 0.5, 5.4)), M.strut((-1.1, 0.5, 4.2), (1.1, 0.5, 4.2), 0.3, sides=3))


def skull():
    """A skull, crown first."""
    return M.join(loft(((-1.6, 1.3, 1.1, 0.4), (-0.4, 1.9, 1.7, 0.2), (1.6, 2.4, 2.3, -0.3), (3.4, 1.7, 1.9, -0.5), (4.2, 0.6, 0.7, -0.5)), 5), S.cut([(-1.1, -3.6), (1.1, -3.6), (1.3, -2.0), (-1.3, -2.0)], 1.4) + np.array([0, 0.9, 0]),
                  *(M.strut((e * 0.9, 0.9, 0.3), (e * 0.95, 2.2, 0.3), 1.2, sides=3) for e in (-1, 1)))


def parachute():
    """A parachute, and whoever it is, hanging behind."""
    return M.join(S.turned([(2.4, 3.2), (4.2, 2.7), (5.8, 0.6)], 6), *(M.strut((2.9 * math.cos(a), 2.9 * math.sin(a), 2.6), (0.2 * math.cos(a), 0.2 * math.sin(a), -3.2), 0.18, sides=3) for a in np.arange(3) * TURN / 3), S.turned([(-6.0, 0.4), (-3.6, 1.0), (-2.2, 0.4)], 4))


MOTES = {f.__name__.capitalize(): f for f in (swallow, penguin, hatchling, squid, beetle, peapod, tulip, holly, kite, papercrane, rocket, satellite, wineglass, skillet, axe, shovel, jigsaw, violin, skull, parachute)}
# the weather, the thing looked for in it, and one in how many it is
PAIRS = {"Migration": ("Feather", "Swallow", 4), "Icefloe": ("Bubbles", "Penguin", 4), "Firstswim": ("Bubbles", "Hatchling", 4), "Inkcloud": ("Spore", "Squid", 4), "Leaflitter": ("Leaf", "Beetle", 4),
         "Shelling": ("Sprig", "Peapod", 3), "Bulbfield": ("Petal", "Tulip", 3), "Advent": ("Snowflake", "Holly", 4), "Blowyday": ("Leaf", "Kite", 5), "Folding": ("Petal", "Papercrane", 4),
         "Liftoff": ("Spark", "Rocket", 4), "Overhead": ("Star", "Satellite", 4), "Toasting": ("Bubbles", "Wineglass", 4), "Fryup": ("Salt", "Skillet", 5), "Woodcutting": ("Shaving", "Axe", 4),
         "Digging": ("Grain", "Shovel", 4), "Lastpiece": ("Button", "Jigsaw", 2), "Recital": ("Note", "Violin", 3), "Catacomb": ("Ash", "Skull", 4), "Airdrop": ("Pappus", "Parachute", 4)}
