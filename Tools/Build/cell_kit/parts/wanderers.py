"""Twenty motes with somebody or something in them: sea hunters, small animals of the ground, a garden, a workshop, a march, the night.

Front along +z, about ten units long, at most eighty triangles, as in shards.py."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from . import solids as S
from .flotsam import TURN, about_z, loft


def upright(points, thick=0.35):
    """A flat shape standing up, from its outline of (y, z): a fin, a comb, a tail."""
    return M.place(S.cut(points, thick), about_z(math.pi / 2))


def shark():
    """A shark, fin and all."""
    side = lambda e: S.cut([(e * 0.8, 1.8), (e * 4.2, -1.0), (e * 0.8, -0.2)], 0.35)
    return M.join(loft(((-5.0, 0.25, 0.3, 0), (-0.6, 1.3, 1.4, 0), (2.8, 1.3, 1.2, 0), (6.4, 0.1, 0.1, 0.2)), 4), side(1), side(-1), upright([(0.8, 1.6), (3.4, -0.8), (0.8, -0.6)]), upright([(0, -4.4), (3.2, -7.0), (0.3, -5.8), (-2.0, -6.6)]))


def manta():
    """A manta ray, wings half up."""
    wing = lambda e: S.outward(M.skin([np.array([(e * 1.0, 0.5, 2.6), (e * 1.0, 0.5, -2.4), (e * 1.0, -0.5, -2.4), (e * 1.0, -0.5, 2.6)]), np.array([(e * 6.2, 2.0, -0.8), (e * 6.2, 2.0, -1.8), (e * 6.2, 1.8, -1.8), (e * 6.2, 1.8, -0.8)])]))
    return M.join(loft(((-3.0, 0.4, 0.3, 0), (0.0, 1.5, 0.8, 0), (3.0, 1.2, 0.6, 0)), 6), wing(1), wing(-1), M.spike((0, 0, -2.6), (0, 0.3, -7.6), 0.35, 3), *(M.spike((e * 1.0, 0, 2.6), (e * 0.8, 0, 5.0), 0.45, 3) for e in (-1, 1)))


def octopus():
    """An octopus on the move, arms out behind."""
    arm = lambda a: M.tube([(0.9 * math.cos(a), 0.9 * math.sin(a), 0.6), (2.6 * math.cos(a), 2.6 * math.sin(a), -2.0), (1.8 * math.cos(a), 1.8 * math.sin(a), -6.0)], 0.6, 0.6, sides=3, taper=lambda t: 1.2 - 0.95 * t)
    return M.join(S.turned([(-0.2, 1.1), (1.4, 1.1), (3.6, 2.2), (6.0, 0.7)], 5), *(arm(a) for a in np.arange(3) * TURN / 3 + 0.5))


def lobster():
    """A lobster, claws first."""
    claw = lambda e: S.cut([(e * 0.4, 1.4), (e * 3.2, 3.0), (e * 3.9, 5.8), (e * 2.6, 4.6), (e * 1.7, 6.6), (e * 1.7, 3.6)], 0.8)
    return M.join(loft(((-4.2, 0.6, 0.5, 0), (-0.8, 1.2, 0.9, 0), (2.8, 0.5, 0.5, 0)), 4), claw(1), claw(-1), S.cut([(0, -3.4), (2.3, -6.4), (-2.3, -6.4)], 0.4))


def viper():
    """A snake, halfway through a bend."""
    z = np.linspace(-6.4, 4.0, 8)
    path = np.column_stack([1.7 * np.sin((z + 6.4) * 0.92), 0 * z, z])
    return M.join(M.tube(path, 1.1, 0.9, sides=4, taper=lambda t: 0.2 + 0.8 * min(1.0, 1.8 * t)), S.cut([(path[-1][0] + x, 4.0 + q) for x, q in ((-0.5, -0.4), (0.5, -0.4), (1.2, 1.0), (0, 2.8), (-1.2, 1.0))], 1.1))


def hedgehog():
    """A hedgehog, all prickles behind a small nose."""
    spine = [M.spike((1.4 * math.sin(a), 1.2 * math.cos(a), z), (3.2 * math.sin(a), 3.0 * math.cos(a), z - 1.8), 0.75, 3) for z, row in ((1.0, (-1.2, 0.0, 1.2)), (-1.4, (-0.7, 0.7)), (-3.0, (-1.3, 0.0, 1.3))) for a in row]
    return M.join(loft(((-3.8, 0.9, 0.8, 0), (-0.6, 2.1, 1.8, 0), (2.2, 1.5, 1.3, -0.2), (5.4, 0.25, 0.25, -0.6)), 5), *spine)


def rabbit():
    """A rabbit in the middle of a jump."""
    ear = lambda e: M.spike((e * 0.5, 1.5, 3.2), (e * 1.3, 3.6, -0.4), 0.7, 3)
    leg = lambda e, z, d: M.strut((e * 0.8, -0.7, z), (e * 0.9, -1.8, z + d), 0.65, sides=3)
    return M.join(loft(((-3.8, 0.7, 0.7, 0.2), (-1.0, 1.9, 1.9, 0), (2.4, 0.9, 0.9, 0.4)), 4), loft(((1.8, 0.7, 0.7, 0.8), (3.4, 1.4, 1.4, 0.9), (5.2, 0.4, 0.4, 0.5)), 3), ear(1), ear(-1), leg(1, 1.4, 3.4), leg(-1, 1.4, 3.4), leg(1, -2.2, -3.8), leg(-1, -2.2, -3.8))


def owl():
    """An owl coming straight at you, wings wide."""
    wing = lambda e: S.cut([(e * 0.8, 2.6), (e * 3.8, 3.4), (e * 7.0, 1.4), (e * 5.4, -1.0), (e * 0.8, -0.6)], 0.5)
    return M.join(loft(((-4.6, 1.5, 0.3, 0), (-1.6, 1.2, 1.0, 0), (2.8, 2.0, 1.8, 0.2), (4.2, 1.4, 1.3, 0.2)), 4), wing(1), wing(-1), M.spike((0, 0, 4.0), (0, -0.7, 5.6), 0.5, 3))


def gecko():
    """A gecko on a wall."""
    leg = lambda e, z, d: M.strut((e * 0.6, 0, z), (e * 3.4, 0, z + d), 0.45, sides=3)
    return M.join(loft(((-2.6, 0.5, 0.4, 0), (0.0, 1.4, 0.7, 0), (2.6, 0.7, 0.5, 0)), 3), S.cut([(0, 1.8), (1.3, 3.6), (0, 5.8), (-1.3, 3.6)], 0.9), M.tube([(0, 0, -2.2), (1.4, 0, -4.4), (-0.2, 0, -7.0)], 0.5, sides=3, taper=lambda t: 1.1 - 0.85 * t), leg(1, 1.6, 1.8), leg(-1, 1.6, 1.0), leg(1, -1.6, -1.0), leg(-1, -1.6, -1.8))


def scorpion():
    """A scorpion, tail over its back."""
    claw = lambda e: S.cut([(e * 0.5, 1.8), (e * 3.1, 3.2), (e * 2.4, 6.4), (e * 1.9, 3.8)], 0.7)
    leg = lambda e, z, d: M.spike((-1.0 * e, -0.3, z), (3.2 * e, -0.5, z + d), 0.5, 3)
    return M.join(loft(((-2.6, 0.7, 0.5, 0), (0.0, 1.5, 0.9, 0), (2.4, 0.9, 0.6, 0)), 3), claw(1), claw(-1), leg(1, 0.2, 0.9), leg(-1, -0.4, -0.9),
                  M.tube([(0, 0, -2.2), (0, 1.2, -5.2), (0, 4.2, -5.2), (0, 4.4, -1.4)], 0.65, sides=3, taper=lambda t: 1.0 - 0.8 * t ** 3))


def daisy():
    """A daisy, face up, six broad petals."""
    a, r = np.array([(k * TURN / 6 + d, q) for k in range(6) for d, q in ((-0.36, 4.6), (0.36, 4.6), (TURN / 12, 1.7))]).T
    return M.join(S.cut(np.column_stack([r * np.cos(a), r * np.sin(a) + 0.6]), 0.4), M.spike((0, 0, 0.6), (0, 1.3, 0.6), 1.5, 4))


def pear():
    """A pear, stalk first, one leaf."""
    return M.join(S.turned([(-5.0, 0.8), (-3.4, 2.8), (-0.8, 3.0), (2.0, 1.6), (4.2, 1.0)], 6), M.strut((0, 0, 4.0), (0.5, 0, 6.4), 0.45, sides=3), S.cut([(0.3, 5.0), (1.8, 5.8), (3.6, 5.2), (1.9, 4.2)], 0.3))


def cupcake():
    """A cupcake with a cherry on it."""
    return M.join(S.turned([(-5.0, 1.7), (-0.8, 2.7)], 5), S.turned([(-0.8, 3.6), (1.0, 3.3), (1.0, 2.3), (4.2, 0.8)], 5), S.ball((1.0, 1.0, 1.0), (0, 0, 5.0)))


def saw():
    """A handsaw, teeth along one side."""
    teeth = [(-1.7 + 0.14 * k + (0.9 if k % 2 else 0), 5.6 - 1.05 * k) for k in range(9)]
    blade = [(1.0, 6.4), (-0.9, 6.4), *((-1.0 - 0.13 * k - (0.8 if k % 2 else 0), 5.4 - 0.95 * k) for k in range(8)), (-1.7, -2.6), (1.6, -2.6)]
    return M.join(S.cut(blade, 0.35), M.tube([(-1.6, 0, -2.6), (1.4, 0, -2.6), (1.9, 0, -6.0), (-0.6, 0, -6.0)], 0.6, sides=3, closed=True))


def paintbrush():
    """A paintbrush, wet end first."""
    return M.join(M.strut((0, 0, -6.8), (0, 0, 0.6), 0.55, 0.85, sides=5), S.turned([(0.4, 1.1), (2.4, 1.2)], 6), S.turned([(2.4, 1.1), (4.0, 1.5), (6.8, 0.1)], 6))


def sledge():
    """A sledge on two runners."""
    runner = lambda e: M.tube([(e * 1.7, -1.0, -5.0), (e * 1.7, -1.0, 3.2), (e * 1.7, 1.6, 5.6)], 0.4, sides=3)
    return M.join(runner(1), runner(-1), *(S.cut([(x - 0.55, 3.4), (x + 0.55, 3.4), (x + 0.55, -4.8), (x - 0.55, -4.8)], 0.4) + np.array([0, 0.3, 0]) for x in (-1.5, 0, 1.5)))


def drum():
    """A side drum, its sticks crossed on top."""
    zig = lambda k: M.strut((2.7 * math.cos(k * TURN / 4), 2.7 * math.sin(k * TURN / 4), -2.6), (2.7 * math.cos((k + 0.5) * TURN / 4), 2.7 * math.sin((k + 0.5) * TURN / 4), 1.8), 0.3, sides=3)
    return M.join(S.turned([(-3.0, 2.7), (2.2, 2.7)], 8), *(zig(k) for k in range(2)), *(M.strut((-3.8 * e, -3.0, 2.7 + 0.4 * e), (3.0 * e, 2.6, 2.7 + 0.4 * e), 0.4, sides=3) for e in (-1, 1)))


def crescent():
    """A new moon, and the star it is holding."""
    a = np.linspace(0.62 * math.pi, 1.88 * math.pi, 7)
    ring = lambda q, w, t: np.array([((4.6 - w) * math.cos(q), t, (4.6 - w) * math.sin(q)), ((4.6 + 0.8 * w) * math.cos(q), 0, (4.6 + 0.8 * w) * math.sin(q)), ((4.6 - w) * math.cos(q), -t, (4.6 - w) * math.sin(q))])
    moon = S.outward(M.skin([ring(q, 0.1 + 2.0 * math.sin(math.pi * k / 6), 0.1 + 0.8 * math.sin(math.pi * k / 6)) for k, q in enumerate(a)]))
    s = np.arange(10) * TURN / 10 + math.pi / 2
    r = np.where(np.arange(10) % 2, 0.7, 1.7)
    return M.join(moon, S.cut(np.column_stack([r * np.cos(s) + 1.4, r * np.sin(s) + 1.6]), 0.4))


def astronaut():
    """Somebody in a space suit, outside."""
    limb = lambda *p: M.strut(*p, 0.75, sides=3)
    return M.join(S.cut([(-1.4, 1.6), (1.4, 1.6), (1.1, -1.8), (-1.1, -1.8)], 1.6), S.ball((1.8, 1.8, 1.8), (0, 0.2, 3.4)), limb((1.2, 0, 1.0), (4.2, 0.6, 2.4)), limb((-1.2, 0, 1.0), (-4.0, 0.4, -0.4)), limb((0.7, 0, -1.4), (1.6, 0.4, -5.8)), limb((-0.7, 0, -1.4), (-1.2, -0.6, -5.8)), S.cut([(0, 2.0), (1.3, -1.4), (-1.3, -1.4)], 1.0) + np.array([0, -1.4, 0]))


def broomstick():
    """A broomstick, and the hat that is riding it."""
    return M.join(M.strut((0, 0, -3.0), (0, 0, 7.0), 0.45, sides=4), S.turned([(-7.6, 2.0), (-4.4, 1.5), (-2.6, 0.5)], 6), M.place(M.join(S.turned([(0, 2.5), (0.4, 2.5)], 6), S.turned([(0.3, 1.4), (4.6, 0.1)], 5)), np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]), at=(0, 0.5, 1.2)))


MOTES = {f.__name__.capitalize(): f for f in (shark, manta, octopus, lobster, viper, hedgehog, rabbit, owl, gecko, scorpion, daisy, pear, cupcake, saw, paintbrush, sledge, drum, crescent, astronaut, broomstick)}
# the weather, the thing looked for in it, and one in how many it is
PAIRS = {"Coastguard": ("Bubbles", "Shark", 5), "Glide": ("Krill", "Manta", 5), "Eightarms": ("Grain", "Octopus", 4), "Lobsterpot": ("Salt", "Lobster", 4), "Snakegrass": ("Leaf", "Viper", 4),
         "Hibernation": ("Leaf", "Hedgehog", 4), "Warren": ("Sprig", "Rabbit", 4), "Nightwatch": ("Feather", "Owl", 4), "Suntrap": ("Splinter", "Gecko", 4), "Underarock": ("Grain", "Scorpion", 4),
         "Daisychain": ("Petal", "Daisy", 2), "Perry": ("Leaf", "Pear", 4), "Birthday": ("Confetti", "Cupcake", 4), "Sawmill": ("Shaving", "Saw", 4), "Studio": ("Drop", "Paintbrush", 3),
         "Downhill": ("Snowflake", "Sledge", 4), "Marchpast": ("Note", "Drum", 4), "Bedtime": ("Star", "Crescent", 4), "Tether": ("Star", "Astronaut", 4), "Broomcupboard": ("Ash", "Broomstick", 4)}
