"""Twenty more motes a pilot can name: animals cut out in profile, things that sail and fly, things to eat, and things from a shelf.

Front along +z, about ten units long, at most eighty triangles, as in shards.py. The animals are one outline each: a
silhouette of twenty points says elephant sooner than a body built of boxes does with the same triangles."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from . import solids as S

TURN = 2 * math.pi


def clipped(points):
    """The triangles of a flat outline of any shape, by cutting off its ears one at a time: rows of three corner numbers."""
    p = np.asarray(points, float)
    cross = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    left, out = list(range(len(p))), []
    if sum(cross((0, 0), p[i - 1], p[i]) for i in left) < 0:
        left.reverse()
    while len(left) > 3:
        def ear(k):
            i, j, n = left[k - 1], left[k], left[(k + 1) % len(left)]
            if cross(p[i], p[j], p[n]) <= 1e-9:
                return -1.0
            if any(min(cross(p[i], p[j], p[m]), cross(p[j], p[n], p[m]), cross(p[n], p[i], p[m])) >= -1e-9 for m in left if m not in (i, j, n)):
                return -1.0
            return cross(p[i], p[j], p[n]) / (1e-9 + np.sum((p[i] - p[n]) ** 2))
        best = max(range(len(left)), key=ear)
        if ear(best) < 0:
            raise ValueError("this outline crosses itself")
        out.append((left[best - 1], left[best], left[(best + 1) % len(left)]))
        left.pop(best)
    return np.array(out + [tuple(left)])


def flat(points, thick=0.6):
    """A flat piece in the xz plane from an outline of (x, z) that may be any shape at all: 4 n - 4 triangles."""
    p, t = np.asarray(points, float), clipped(points)
    lift = lambda y: np.column_stack([p[:, 0], np.full(len(p), y), p[:, 1]])
    a = 0.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
    ring = slice(None) if a > 0 else slice(None, None, -1)
    lo, hi = lift(-thick / 2), lift(thick / 2)
    u, v = lo[ring], hi[ring]
    un, vn = np.roll(u, -1, 0), np.roll(v, -1, 0)
    return S.outward(np.concatenate([lo[t], hi[t[:, ::-1]], np.stack([u, v, un], 1), np.stack([un, v, vn], 1)]))


def side(points, thick=0.9):
    """The same piece stood up, seen from the side: an outline of (z, y), the way an animal is drawn."""
    return flat([(y, z) for z, y in points], thick) @ np.array([[0, 1.0, 0], [-1.0, 0, 0], [0, 0, 1.0]])


def abeam(s, angle=TURN / 6):
    """The same mote turned to show its side. A mote faces the crystal, and so does the pilot: left alone, all they would see of
    a flat animal is its tail."""
    c, n = math.cos(angle), math.sin(angle)
    return s @ np.array([[c, 0, -n], [0, 1.0, 0], [n, 0, c]])


def facing(s, angle=TURN / 12):
    """A flat mote stood on end and turned a little, so that it hangs like a sign and is read from most sides."""
    return abeam(s @ np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]]), angle)


def cat():
    """A cat, going somewhere, its tail up."""
    return side([(6.0, 1.5), (5.3, 2.6), (5.1, 4.2), (4.2, 3.1), (3.4, 4.1), (3.0, 1.9), (-2.6, 1.7), (-3.6, 4.6), (-4.9, 5.6), (-4.4, 4.0), (-4.2, 0.2), (-5.0, -3.8), (-3.9, -3.8), (-2.6, -0.6), (1.6, -0.6), (1.4, -3.8), (2.5, -3.8), (3.8, -0.2), (5.2, 0.6)], 1.0)


def dachshund():
    """A dachshund."""
    return M.join(side([(7.2, 0.9), (5.4, 2.6), (4.2, 2.7), (3.0, 0.9), (-5.0, 0.9), (-7.2, 2.8), (-6.0, 0.0), (-5.9, -2.8), (-4.8, -2.8), (-4.2, -1.2), (2.2, -1.2), (2.4, -2.8), (3.5, -2.8), (4.2, 0.0)], 1.3), side([(4.6, 2.5), (3.7, 2.4), (3.4, -0.3), (4.5, 0.2)], 2.0))


def elephant():
    """An elephant with its trunk up."""
    return side([(6.6, 5.0), (5.6, 5.1), (5.6, 2.6), (4.6, 3.6), (2.6, 3.9), (1.2, 2.9), (-3.4, 2.9), (-5.2, 1.4), (-6.2, -1.4), (-5.2, -0.6), (-5.0, -4.2), (-3.0, -4.2), (-2.6, -1.3), (0.6, -1.3), (0.8, -4.2), (2.8, -4.2), (3.2, 0.2), (5.8, 0.0), (4.9, 1.2), (6.8, 1.8)], 1.6)


def dinosaur():
    """One of the long ones."""
    return side([(7.4, 5.0), (6.2, 5.9), (5.0, 5.2), (3.4, 1.6), (0.4, 2.4), (-2.6, 1.6), (-8.0, -1.4), (-3.4, -0.6), (-3.6, -3.8), (-2.1, -3.8), (-1.5, -1.2), (1.2, -1.2), (1.4, -3.8), (2.9, -3.8), (3.4, -0.4), (5.0, 1.6), (6.0, 4.3)], 1.5)


def horse():
    """A horse at the gallop."""
    return side([(6.8, 2.4), (5.4, 4.6), (4.6, 5.4), (3.6, 4.4), (1.9, 1.7), (-2.6, 1.7), (-4.2, 2.4), (-6.6, 0.6), (-3.9, 0.5), (-4.6, -1.8), (-7.2, -3.4), (-3.6, -2.4), (-2.0, -0.7), (1.6, -0.8), (4.6, -3.6), (6.0, -2.4), (4.3, -1.8), (3.4, 0.2), (4.8, 2.8), (6.2, 1.6)], 1.2)


def swan():
    """A swan on the water, one wing half up."""
    return side([(5.6, 4.0), (4.0, 5.2), (2.8, 4.6), (2.9, 3.2), (3.7, 1.2), (2.4, 0.8), (-1.0, 2.4), (-5.4, 2.6), (-4.8, 0.2), (-2.6, -1.6), (2.8, -1.6), (4.8, 0.0), (4.9, 1.4), (4.0, 3.5)], 1.5)


def flamingo():
    """A flamingo on one leg."""
    return M.join(side([(4.0, 3.4), (3.6, 4.9), (2.4, 5.4), (1.3, 4.4), (2.2, 2.6), (1.3, 1.6), (-1.6, 1.6), (-4.2, -0.4), (-1.0, -0.8), (1.6, -0.3), (3.2, 1.7), (3.2, 2.9), (2.5, 4.3)], 0.9), M.strut((0, -0.5, 0.0), (0, -6.6, 0.0), 0.4, sides=3), M.tube([(0, -0.6, 0.2), (0, -3.4, 2.0), (0, -3.9, -0.4)], 0.38, sides=3), M.strut((0, -6.5, -0.4), (0, -6.5, 1.4), 0.4, sides=3))


def pinwheel():
    """A paper windmill on its stick, face on."""
    sail = lambda a: flat([(0.2 * math.cos(a), 0.2 * math.sin(a) + 2.4), (3.9 * math.cos(a), 3.9 * math.sin(a) + 2.4), (2.8 * math.cos(a + 0.75), 2.8 * math.sin(a + 0.75) + 2.4)], 0.5)
    return M.join(*(sail(k * TURN / 6) for k in range(6)), M.strut((0, -0.5, 2.4), (0, -0.5, -6.8), 0.45, sides=3))


def fan():
    """A folding fan, wide open."""
    a = np.linspace(0.12 * math.pi, 0.88 * math.pi, 8)
    leaf = [(6.4 * math.cos(q), 6.4 * math.sin(q) - 2.4) for q in a] + [(3.0 * math.cos(q), 3.0 * math.sin(q) - 2.4) for q in a[::-2]]
    return M.join(flat(leaf, 0.35), *(M.strut((0, 0, -3.0), (3.6 * math.cos(q), 0, 3.6 * math.sin(q) - 2.4), 0.35, sides=3) for q in a[1::2]))


def dinghy():
    """A sailing dinghy, main and jib."""
    return M.join(side([(5.4, -1.8), (-4.8, -1.8), (-3.8, -3.6), (3.6, -3.6)], 2.4), side([(0.4, -1.2), (0.4, 6.4), (-4.4, -0.8)], 0.4), side([(1.0, -1.2), (1.0, 5.0), (4.8, -1.0)], 0.4), M.strut((0, -2.0, 0.7), (0, 6.8, 0.7), 0.35, sides=3))


def biplane():
    """A biplane, coming in."""
    wing = lambda y, w: flat([(-w, 1.4), (w, 1.4), (w, 3.4), (-w, 3.4)], 0.35) + np.array([0, y, 0])
    return M.join(S.turned([(-5.4, 0.3), (2.4, 1.1), (4.6, 0.9)], 4), wing(1.9, 6.4), wing(-1.0, 5.6), *(M.strut((e * 4.4, -1.0, 2.4), (e * 4.4, 1.9, 2.4), 0.35, sides=3) for e in (-1, 1)), flat([(-2.3, -5.6), (2.3, -5.6), (1.6, -4.2), (-1.6, -4.2)], 0.35), side([(-5.8, 0.0), (-5.8, 2.2), (-4.2, 0.2)], 0.35))


def airballoon():
    """A hot air balloon and its basket."""
    lines = [M.strut((e * 1.9, -1.4, 0), (e * 0.8, -4.4, 0), 0.25, sides=3) for e in (-1, 1)]
    bag = S.turned([(-1.8, 1.4), (1.2, 3.6), (3.8, 3.4), (5.8, 1.2)], 7) @ np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]])
    return M.join(S.outward(bag), *lines, S.outward(M.strut((0, -4.3, 0), (0, -6.0, 0), 1.8, sides=4)))


def pizzaslice():
    """A slice of pizza, three bits of sausage."""
    coin = lambda x, z: S.cut([(x + 0.8 * math.cos(q), z + 0.8 * math.sin(q)) for q in np.arange(4) * TURN / 4], 1.1)
    return M.join(flat([(0, 6.4), (3.6, -3.4), (-3.6, -3.4)], 0.6), S.outward(M.strut((-4.0, 0.1, -3.9), (4.0, 0.1, -3.9), 1.4, sides=5)), coin(0.1, 2.8), coin(1.4, -1.0), coin(-1.4, -0.4))


def pretzel():
    """A pretzel."""
    path = [(-2.4, 0.9, -3.3), (0, 0.5, 0.2), (2.0, 0, 3.8), (4.2, 0, 3.2), (4.5, 0, 0), (2.4, 0, -3.7), (-2.4, 0, -3.7), (-4.5, 0, 0), (-4.2, 0, 3.2), (-2.0, 0, 3.8), (0, -0.5, 0.2), (2.4, -0.9, -3.3)]
    return M.tube(path, 1.15, sides=3)


def pineapple():
    """A pineapple with its top on."""
    a = np.arange(5) * TURN / 5
    return M.join(S.turned([(-5.8, 1.0), (-4.2, 2.3), (-0.6, 2.4), (1.0, 1.2)], 6), *(M.spike((0.5 * math.cos(q), 0.5 * math.sin(q), 0.8), (2.4 * math.cos(q), 2.4 * math.sin(q), 5.0), 0.6, 3) for q in a), M.spike((0, 0, 0.8), (0, 0, 6.8), 0.8, 3))


def racket():
    """A tennis racket."""
    q = np.arange(9) * TURN / 9 + TURN / 4
    head = M.tube([(2.7 * math.cos(b), 0, 3.4 * math.sin(b) + 3.0) for b in q], 0.55, sides=3, closed=True)
    return M.join(head, M.strut((0, 0, -0.4), (0, 0, -7.0), 0.8, sides=3), M.strut((-2.6, 0, 3.0), (2.6, 0, 3.0), 0.2, sides=3), M.strut((0, 0, -0.3), (0, 0, 6.3), 0.2, sides=3))


def trophy():
    """A cup with two handles, for winning."""
    stand = np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]])
    ear = lambda e: M.tube([(e * 2.2, 4.0, 0), (e * 4.4, 3.4, 0), (e * 3.6, 1.4, 0), (e * 1.4, 0.6, 0)], 0.55, sides=3)
    return M.join(S.outward(S.turned([(-5.4, 2.1), (-4.2, 1.8), (-3.6, 0.5), (-0.6, 0.5), (4.8, 2.7)], 4) @ stand), ear(1), ear(-1))


def teeshirt():
    """A T-shirt."""
    half = [(1.2, 4.4), (2.6, 4.2), (5.6, 1.6), (4.0, -0.2), (2.6, 0.9), (2.7, -5.0)]
    return flat([(0, 3.5)] + half + [(-x, z) for x, z in half[::-1]], 0.8)


def padlock():
    """A padlock, shut."""
    return M.join(flat([(-3.0, 0.4), (3.0, 0.4), (3.0, -4.2), (2.2, -5.0), (-2.2, -5.0), (-3.0, -4.2)], 1.8), M.tube([(-1.9, 0, 0.2), (-1.9, 0, 2.8), (-0.9, 0, 4.4), (0.9, 0, 4.4), (1.9, 0, 2.8), (1.9, 0, 0.2)], 0.8, sides=3), S.cut([(0, -1.0), (0.7, -2.0), (0, -3.6), (-0.7, -2.0)], 2.3))


def guitar():
    """A guitar."""
    half = [(1.5, 0.4), (1.8, -0.6), (1.1, -1.9), (2.4, -3.6), (2.0, -5.6)]
    ring = [(0.8 * math.cos(q), 0.8 * math.sin(q) - 1.9) for q in np.arange(4) * TURN / 4]
    return M.join(flat(half + [(-x, z) for x, z in half[::-1]], 1.2), M.strut((0, 0.5, -1.2), (0, 0.5, 5.6), 0.7, sides=3), flat([(-0.6, 5.0), (0.6, 5.0), (0.9, 7.0), (-0.9, 7.0)], 0.6), S.cut(ring, 1.6))


MOTES = {f.__name__.capitalize(): f for f in (cat, dachshund, elephant, dinosaur, horse, swan, flamingo, pinwheel, fan, dinghy, biplane, airballoon, pizzaslice, pretzel, pineapple, racket, trophy, teeshirt, padlock, guitar)}
MOTES.update({n: lambda draw=MOTES[n]: abeam(draw()) for n in "Cat Dachshund Elephant Dinosaur Horse Swan Flamingo Dinghy".split()})
MOTES.update({n: lambda draw=MOTES[n]: facing(draw()) for n in "Pinwheel Fan Pizzaslice Pretzel Pineapple Racket Teeshirt Padlock Guitar".split()})
# the weather, the thing looked for in it, and one in how many it is
PAIRS = {"Catflap": ("Feather", "Cat", 4), "Walkies": ("Leaf", "Dachshund", 4), "Trunkcall": ("Grain", "Elephant", 4), "Longago": ("Spore", "Dinosaur", 4), "Gallop": ("Leaf", "Horse", 4),
         "Swanlake": ("Feather", "Swan", 4), "Saltlake": ("Salt", "Flamingo", 4), "Seabreeze": ("Pappus", "Pinwheel", 4), "Teahouse": ("Petal", "Fan", 4), "Regattaday": ("Bubbles", "Dinghy", 4),
         "Airshow": ("Ash", "Biplane", 4), "Overthehills": ("Pappus", "Airballoon", 4), "Takeaway": ("Salt", "Pizzaslice", 4), "Bakersdozen": ("Salt", "Pretzel", 3), "Tropical": ("Drop", "Pineapple", 4),
         "Matchpoint": ("Shuttlecock", "Racket", 3), "Prizegiving": ("Confetti", "Trophy", 4), "Washday": ("Bubbles", "Teeshirt", 4), "Lockandkey": ("Key", "Padlock", 2), "Campfire": ("Spark", "Guitar", 4)}
