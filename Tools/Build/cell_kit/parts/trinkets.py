"""Thirty more motes, each a thing a pilot can name: the second motes of the pairs in `shards.PAIRS`.

They are drawn as the ones in shards.py are: front along +z, about ten units long, at most eighty triangles."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from . import solids as S

TURN = 2 * math.pi


def hoop(radius, width, sides=7, at=(0, 0, 0), across="y", thick=None):
    """A ring; `across` names the axis it is threaded on."""
    a = np.arange(sides) * TURN / sides
    c, s, o = radius * np.cos(a), radius * np.sin(a), 0 * a
    p = np.column_stack({"y": (c, o, s), "x": (o, c, s), "z": (c, s, o)}[across]) + np.array(at)
    up = {"y": (0, 1, 0), "x": (1, 0, 0), "z": (0, 0, 1)}[across]
    return M.tube(p, width, thick or width, up=up, sides=3, closed=True)


def spokes(count, turn=0.0):
    """Turns about z, one for each of `count` copies."""
    for a in np.arange(count) * TURN / count + turn:
        yield np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])


def icicle():
    """Three icicles off one ledge, the longest in the middle."""
    one = lambda x, long, r: S.outward(M.skin([M.loop(4, w) + np.array([x + d, 0, -4.6 + z]) for z, w, d in ((0, r, 0), (long * 0.45, r * 0.62, 0.1), (long, 0.06, 0))]))
    return M.join(one(0, 11.0, 1.25), one(-1.9, 6.0, 0.95), one(1.9, 7.8, 0.95), S.cut([(-3.2, -4.4), (3.2, -4.4), (2.8, -5.6), (-2.8, -5.6)], 1.8))


def iceskate():
    """A skating boot on its blade."""
    boot = S.cut([(-1.6, -3.0), (-1.4, 3.0), (0.2, 3.4), (1.0, 1.0), (3.8, 0.0), (3.8, -1.6), (3.4, -3.0)], 1.7)
    blade = S.cut([(-2.4, -4.4), (4.4, -4.4), (5.2, -3.6), (4.4, -5.2), (-2.4, -5.2)], 0.4)
    s = M.join(boot, blade, *(M.strut((x, 0, -2.8), (x, 0, -4.6), 0.5, sides=3) for x in (-0.8, 2.6)))
    return s @ np.array([[0, 0, 1.0], [0, 1, 0], [-1, 0, 0]])                       # toe first


def bauble():
    """A glass ball off a tree, its cap and loop behind."""
    return M.join(S.turned([(-2.4, 0.9), (-1.0, 2.6), (1.0, 3.1), (3.0, 2.2), (4.2, 0.4)], 5), S.turned([(-3.6, 0.9), (-2.2, 1.0)], 4), hoop(0.9, 0.4, 3, (0, 0, -4.4)))


def handbell():
    """A handbell, mouth first."""
    return M.join(S.turned([(-1.6, 0.9), (-0.8, 1.7), (2.2, 2.1), (4.2, 3.4)], 6), S.ball((0.8, 0.8, 0.9), (0.4, 0, 4.4)), M.strut((0, 0, -1.4), (0, 0, -6.0), 1.0, sides=4))


def welly():
    """A rubber boot, toe first."""
    row = lambda z, r, x=0.0: M.loop(6, r) + np.array([x, 0, z])
    leg = S.outward(M.skin([row(-4.8, 1.9), row(1.4, 1.5), row(3.2, 1.7)]))
    foot = M.tube([(-0.6, 0, 2.4), (2.4, 0, 2.7), (4.6, 0, 3.0)], 2.6, 2.4, up=(0, 1, 0), sides=5, taper=lambda t: 1.0 - 0.3 * t)
    rim = S.turned([(-5.4, 2.2), (-4.7, 2.2)], 6)
    return M.join(leg, foot, rim)


def bucket():
    """A bucket, handle up."""
    a = np.linspace(0, math.pi, 5)
    return M.join(S.turned([(-3.4, 1.9), (2.0, 2.9)], 7), S.turned([(1.6, 3.2), (2.4, 3.2)], 7), M.tube([(2.9 * math.cos(t), 0, 2.0 + 3.6 * math.sin(t)) for t in a], 0.4, sides=3))


def anchor():
    """A ship's anchor, crown first."""
    a = np.linspace(-0.15, math.pi + 0.15, 4)
    arm = M.tube([(4.0 * math.cos(t), 0, 1.2 + 3.6 * math.sin(t)) for t in a], 0.9, 0.9, up=(0, 1, 0), sides=3)
    return M.join(arm, M.strut((0, 0, 4.6), (0, 0, -4.4), 0.9, sides=4), M.strut((0, -2.6, -3.0), (0, 2.6, -3.0), 0.7, sides=3), hoop(1.0, 0.45, 3, (0, 0, -5.4)),
                  *(S.outward(M.spike((e * 4.0, 0, 1.6), (e * 4.6, 0, -2.0), 1.3, 3)) for e in (-1, 1)))


def lilypad():
    """A lily pad with its notch, and the flower on it."""
    a = np.linspace(0.32, TURN - 0.32, 9)
    pad = S.outward(M.slab(np.array([(4.4 * math.sin(t), -4.4 * math.cos(t)) for t in a] + [(0.0, -0.4)]), 0.35))
    return M.join(pad, *(M.spike((0, 0.1, 0.6), (1.9 * math.cos(t), 2.2, 0.6 + 1.9 * math.sin(t)), 0.62, 3) for t in np.arange(6) * TURN / 6), M.spike((0, 0.1, 0.6), (0, 3.0, 0.6), 0.6, 3))


def lifebelt():
    """A lifebelt with its four bands."""
    ring = hoop(3.4, 1.7, 8, thick=1.5)
    return M.join(ring, *(S.outward(M.strut((2.4 * c, 0, 2.4 * s), (4.6 * c, 0, 4.6 * s), 2.0, 2.0, up=(0, 1, 0), sides=3)) for c, s in ((0.71, 0.71), (-0.71, 0.71), (0.71, -0.71), (-0.71, -0.71))))


def bowler():
    """A bowler hat, blown along crown first."""
    return M.join(S.turned([(-1.2, 2.6), (1.4, 2.5), (3.0, 1.8), (3.8, 0.5)], 7), S.turned([(-1.9, 4.4), (-1.1, 4.2)], 7))


def saturn():
    """A world with a ring round it."""
    a = np.arange(10) * TURN / 10
    tilt = np.array([[1, 0, 0], [0, 0.85, 0.53], [0, -0.53, 0.85]])
    ring = M.tube(np.column_stack([4.9 * np.cos(a), 0 * a, 4.9 * np.sin(a)]), 1.5, 0.25, up=(0, 1, 0), sides=3, closed=True) @ tilt
    return M.join(S.ball((2.7, 2.7, 2.7), (0, 0, 0)), ring)


def crown():
    """A crown with five points."""
    a = np.arange(5) * TURN / 5
    return M.join(S.turned([(-2.6, 3.0), (-0.6, 3.2)], 5), *(M.spike((2.6 * math.cos(t), 2.6 * math.sin(t), -0.9), (3.6 * math.cos(t), 3.6 * math.sin(t), 4.0), 1.2, 4) for t in a))


def bugle():
    """A bugle, bell first, its tube once round."""
    a = np.linspace(-0.5 * math.pi, 1.5 * math.pi, 6)
    coil = M.tube([(1.5 + 1.5 * math.cos(t), 0, -1.6 + 2.5 * math.sin(t)) for t in a], 0.6, sides=3)
    return M.join(S.turned([(-5.8, 0.4), (1.8, 0.5), (3.8, 1.1), (5.6, 2.9)], 5), coil, S.turned([(-6.8, 0.9), (-5.8, 0.45)], 3))


def screw():
    """A wood screw, point first, its thread showing."""
    rings = [(-3.6, 1.0)]
    for k in range(5):
        rings += [(-2.4 + 1.5 * k, 0.75 - 0.05 * k), (-1.7 + 1.5 * k, 1.35 - 0.14 * k)]
    return M.join(S.turned(rings[:9] + [(6.4, 0.06)], 3), S.turned([(-5.4, 2.4), (-4.9, 2.4), (-3.4, 0.9)], 4))


def spanner():
    """A spanner, open end first."""
    jaw = lambda e: S.cut([(e * 0.2, 2.2), (e * 2.4, 2.8), (e * 2.6, 5.2), (e * 1.7, 6.6), (e * 1.0, 4.0)], 0.9)
    return M.join(jaw(1), jaw(-1), M.strut((0, 0, 3.0), (0, 0, -4.0), 1.3, 0.8, up=(0, 1, 0), sides=4), hoop(1.6, 1.1, 4, (0, 0, -5.2), thick=0.9))


def mallet():
    """A mallet, head first."""
    return M.join(S.outward(M.spike((-3.4, 0, 3.6), (3.4, 0, 3.6), 1.9, 6, shoulder=0.97)), M.strut((0, 0, 4.0), (0, 0, -6.4), 1.0, sides=4))


def match():
    """A match, alight."""
    flame = S.turned([(1.8, 0.3), (3.0, 1.7), (4.6, 1.2), (7.6, 0.05)], 5)
    return M.join(M.strut((0, 0, 2.6), (0, 0, -6.4), 0.9, sides=4), flame, S.outward(M.spike((0.9, 0, 2.6), (2.0, 0, 5.4), 0.6, 3)))


def ammonite():
    """An ammonite, open end first."""
    t = np.linspace(0, 1.75 * TURN, 13)
    r = 0.95 * np.exp(0.14 * t)
    p = np.column_stack([r * np.cos(t), 0 * t, r * np.sin(t)])
    return M.tube(p, 2.0, 1.7, up=(0, 1, 0), sides=3, taper=lambda s: 0.95 / 4.4 * math.exp(0.14 * s * 1.75 * TURN)) * 1.15


def trilobite():
    """A trilobite, head shield first."""
    ribs = [S.cut([(-w, z - 0.45), (-w * 0.5, z + 0.5), (w * 0.5, z + 0.5), (w, z - 0.45)], 0.8) for z, w in ((0.6, 3.2), (-1.0, 2.9), (-2.6, 2.3))]
    head = S.cut([(-3.6, 1.6), (-2.6, 4.0), (0, 5.0), (2.6, 4.0), (3.6, 1.6)], 1.2)
    return M.join(head, *ribs, M.spike((0, 0.4, 3.0), (0, 0.3, -5.8), 0.9, 3))


def barley():
    """An ear of barley with its long hairs."""
    out = [M.strut((0, 0, -6.6), (0, 0, 3.0), 0.4, sides=3)]
    for k, z in enumerate((-2.0, -0.4, 1.2, 2.8)):
        for e in (-1, 1):
            out.append(M.spike((e * 0.3, 0, z - 0.4), (e * 1.7, 0, z + 2.0), 0.7, 3))
    return M.join(*out, *(M.spike((0, 0, 3.0), (x, 0, 7.6), 0.3, 3) for x in (-1.6, 0, 1.6)))


def toast():
    """A slice of toast with a pat of butter."""
    bread = S.cut([(-2.8, -3.6), (-2.8, 1.4), (-3.5, 2.6), (-2.6, 4.0), (0, 4.5), (2.6, 4.0), (3.5, 2.6), (2.8, 1.4), (2.8, -3.6)], 1.2)
    return M.join(bread, S.cut([(-1.1, -0.6), (0.4, -1.1), (1.0, 0.4), (-0.5, 1.0)], 2.2))


def apple():
    """An apple with its stalk and one leaf."""
    return M.join(S.turned([(3.0, 1.2), (3.4, 2.0), (1.0, 3.5), (-1.6, 3.0), (-3.0, 1.5)][::-1], 6), M.strut((0, 0, 2.6), (0.6, 0, 5.4), 0.5, sides=3), S.cut([(0.5, 4.2), (2.0, 5.6), (3.6, 5.2), (2.2, 4.0)], 0.3))


def banana():
    """A banana."""
    t = np.linspace(-1.05, 1.05, 6)
    return M.tube([(5.4 * math.cos(a) - 4.6, 0, 5.6 * math.sin(a)) for a in t], 2.3, 2.3, up=(0, 1, 0), sides=5, taper=lambda s: 0.24 + 0.76 * math.sin(math.pi * min(1, 0.06 + s * 0.94)) ** 0.6)


def heart():
    """A heart, point last."""
    return S.cut([(0, -5.0), (3.9, 0.2), (3.8, 2.8), (2.0, 4.2), (0, 2.6), (-2.0, 4.2), (-3.8, 2.8), (-3.9, 0.2)], 1.7)


def thunderbolt():
    """A bolt of lightning, as it is drawn on a warning sign."""
    top = S.cut([(-2.6, -6.4), (0.6, -6.4), (2.6, -0.4), (-0.4, 0.6)], 1.0)
    low = S.cut([(-2.9, -0.7), (2.8, -0.7), (3.0, 0.4), (1.0, 7.0), (-0.2, 0.9)], 1.0)
    return M.join(top, low)


def specs():
    """A pair of spectacles, arms behind."""
    return M.join(*(hoop(1.75, 0.5, 5, (e * 2.3, 0, 3.2), "y") for e in (-1, 1)), M.strut((-0.7, 0, 3.6), (0.7, 0, 3.6), 0.45, sides=3),
                  *(M.spike((e * 4.0, 0, 3.4), (e * 4.1, -1.2, -4.6), 0.3, 3) for e in (-1, 1)))


def bottle():
    """A bottle with a letter in it, cork first."""
    return M.join(S.turned([(-5.4, 1.9), (0.6, 2.1), (2.4, 0.8), (4.6, 0.75)], 6), S.turned([(4.4, 0.6), (5.8, 0.8)], 4), S.turned([(3.6, 1.15), (4.2, 1.15)], 6))


def sandglass():
    """An hourglass in its frame."""
    glass = S.turned([(-3.8, 2.0), (-2.4, 1.9), (0, 0.3), (2.4, 1.9), (3.8, 2.0)], 4)
    return M.join(glass, *(S.turned([(z - 0.45, 2.9), (z + 0.45, 2.9)], 4) for z in (-4.2, 4.2)), *(M.strut((R @ np.array([2.5, 0, -4.2])), (R @ np.array([2.5, 0, 4.2])), 0.42, sides=3) for R in spokes(2, 0.6)))


def fork():
    """A table fork, prongs first."""
    return M.join(M.strut((0, 0, -7.0), (0, 0, 0.8), 0.9, 0.5, up=(0, 1, 0), sides=4), S.cut([(-1.7, 2.2), (-1.2, 0.8), (0, 0.2), (1.2, 0.8), (1.7, 2.2)], 0.5), *(M.spike((x, 0, 2.0), (x, 0, 6.6), 0.36, 4, shoulder=0.75) for x in (-1.4, 0, 1.4)))


def comet():
    """A comet with its tail streaming."""
    return M.join(S.ball((1.9, 1.9, 1.9), (0, 0, 4.2)), *(M.spike((x, y, 4.0), (2.4 * x, 2.4 * y, z), 0.75, 3) for x, y, z in ((0, 0, -9.0), (0.9, 0.2, -5.0), (-0.9, 0.3, -6.4), (0.1, -0.9, -4.0), (0.0, 0.9, -5.6))))


MOTES = {f.__name__.capitalize(): f for f in (icicle, iceskate, bauble, handbell, welly, bucket, anchor, lilypad, lifebelt, bowler, saturn, crown, bugle, screw, spanner, mallet, match, ammonite, trilobite, barley,
                                              toast, apple, banana, heart, thunderbolt, specs, bottle, sandglass, fork, comet)}
# the weather, the thing looked for in it, and one in how many it is
PAIRS = {"Thaw": ("Drop", "Icicle", 3), "Rink": ("Snowflake", "Iceskate", 5), "Yuletide": ("Snowflake", "Bauble", 4), "Ringing": ("Note", "Handbell", 3), "Splashing": ("Rain", "Welly", 5),
         "Bailing": ("Drop", "Bucket", 5), "Moorings": ("Bubbles", "Anchor", 5), "Lilypond": ("Drop", "Lilypad", 4), "Overboard": ("Bubbles", "Lifebelt", 5), "Commuters": ("Rain", "Bowler", 5),
         "Spaceflight": ("Star", "Saturn", 5), "Coronation": ("Confetti", "Crown", 4), "Fanfare": ("Confetti", "Bugle", 4), "Fixings": ("Splinter", "Screw", 3), "Repairs": ("Shaving", "Spanner", 4),
         "Carpentry": ("Splinter", "Mallet", 4), "Kindling": ("Ash", "Match", 4), "Fossils": ("Grain", "Ammonite", 4), "Ordovician": ("Grain", "Trilobite", 4), "Threshing": ("Grain", "Barley", 3),
         "Breakfast": ("Salt", "Toast", 4), "Windfalls": ("Leaf", "Apple", 4), "Tropics": ("Drop", "Banana", 4), "Sweethearts": ("Petal", "Heart", 3), "Thunderstorm": ("Rain", "Thunderbolt", 5),
         "Reading": ("Feather", "Specs", 4), "Castaway": ("Drop", "Bottle", 5), "Waiting": ("Grain", "Sandglass", 4), "Supper": ("Salt", "Fork", 3), "Meteors": ("Spark", "Comet", 4)}
