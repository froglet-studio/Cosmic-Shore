"""The cytoplasm's motes: one small solid each, about 4,200 of them in a cell, and four ways of strewing them.

The game points every mote's +z at the crystal and stretches it with distance (SnowChanger.ShardLaw), which is how a pilot
finds the crystal, so every shape here has a front and is longer than it is wide. Shapes are drawn at the size the motes
at the cell's edge have, in world units; `mesh` takes the stretch back out."""
from __future__ import annotations

import math

import numpy as np

from . import figures, mesh as M
from . import curios as CU
from . import flotsam as FL
from . import latecomers as LC
from . import standouts as SO
from . import turnsout as TN
from . import onthehop as OH
from . import oddfellows as OF
from . import paperwork as PW
from . import passersby as PB
from . import sundries as SU
from . import wanderers as WA
from . import trinkets as TR
from .solids import ball, cut, outward, turned

FAR = np.array([3.5833, 3.5833, 13.8333])          # a mote's scale at the membrane: SnowChanger.ShardLaw at distance 1
SIZE = 1.5                                         # drawn to scale with one another below, then all made this much bigger


def splinter():
    ring = np.array([[0.85, -0.3, 0], [-0.25, 0.8, 0.5], [-0.6, -0.55, -0.4]])
    return np.concatenate([np.stack([ring, np.roll(ring, -1, 0), np.broadcast_to([0.1, 0, 7.5], (3, 3))], 1),
                           np.stack([np.roll(ring, -1, 0), ring, np.broadcast_to([-0.2, 0.1, -3.2], (3, 3))], 1)])


def leaf():
    f = lambda s, q: [q * 1.9 * math.sin(math.pi * s ** 0.8) ** 0.85 + 0, 0.75 * abs(q) * math.sin(math.pi * s) + 1.5 * (s - 0.4) ** 2, -5 + 10 * s]
    return outward(M.sheet(f, (0.02, 0.3, 0.62, 1.0), (-1, 0, 1), 0.16))


def samara():
    """A sycamore's one-winged seed: a nut in front, one long blade behind."""
    wing = lambda s, q: [0.25 + 1.1 * s + (q + 1) * 0.5 * 2.3 * math.sin(math.pi * (0.12 + 0.76 * s)), 0.3 * (q + 1) * s, 2.2 - 9.5 * s]
    nut = M.join(M.place(M.icosphere(0)[0][M.icosphere(0)[1]], scale=(1.0, 0.7, 1.5), at=(0, 0, 3.2)))
    return M.join(outward(nut), outward(M.sheet(wing, (0, 0.5, 1), (-1, 1), 0.2)))


def pappus():
    """A dandelion's seed: the seed leads, the parachute follows."""
    out = [M.spike((0, 0, 3.2), (0, 0, 6.2), 0.42, 4), M.spike((0, 0, 3.4), (0, 0, -2.4), 0.13, 3)]
    for a in np.arange(7) * 2 * math.pi / 7:
        out.append(M.spike((0, 0, -2.2), (2.9 * math.cos(a), 2.9 * math.sin(a), -4.0 - 0.5 * math.cos(3 * a)), 0.12, 3))
    return M.join(*out)


def snowflake():
    out = [M.spike((0, 0, -0.2), (0, 0, 2.6), 0.34, 4)]
    for a in np.arange(6) * math.pi / 3:
        d = np.array([math.cos(a), math.sin(a), 0])
        out.append(M.spike(d * 0.05, d * 3.1, 0.24, 3))
        for b in (-1, 1):
            e = np.array([math.cos(a + b * math.pi / 3), math.sin(a + b * math.pi / 3), 0])
            out.append(M.spike(d * 1.5, d * 1.5 + e * 1.05, 0.15, 3))
    return M.join(*out)


def grain():
    """Blown sand: a pinch of cut grains, not one."""
    rng = np.random.default_rng(5)
    out = []
    for i in range(6):
        at = rng.normal(size=3) * np.array([9, 9, 17])
        r = rng.uniform(0.45, 1.0)
        c = M.loop(4, r, r * 0.75, turn=rng.uniform(0, 1))
        for tip, flip in (((0, 0, r * 1.9), False), ((0, 0, -r * 1.2), True)):
            f = np.stack([c, np.roll(c, -1, 0), np.broadcast_to(tip, c.shape)], 1)
            out.append((f[:, ::-1] if flip else f) + at)
    return M.join(*out)


def spore():
    """A round body with blunt studs."""
    v, t = M.icosphere(0)
    out = [v[t] * 1.15]
    for d in v:
        out.append(M.spike(d * 0.95, d * 2.2, 0.36, 3))
    return M.join(*out)


def barb():
    out = [M.spike((0, 0, 1.0), (0, 0, 6.0), 0.75, 3)]
    for a in np.arange(3) * 2 * math.pi / 3:
        out.append(M.spike((0.2 * math.cos(a), 0.2 * math.sin(a), 2.6), (2.1 * math.cos(a), 2.1 * math.sin(a), -4.4), 0.42, 3))
    return M.join(*out)


def helix():
    t = np.linspace(0, 1, 11)
    a = t * 2 * math.pi * 1.6
    r = 1.7 * (1 - 0.75 * t)
    return M.tube(np.column_stack([r * np.cos(a), r * np.sin(a), -5.5 + 11 * t]), 0.62, 0.5, up=(0, 0, 1), sides=3, taper=lambda s: 1.15 - s)


def ring():
    """A hoop on three lines, drawn along by its nose: look through it and you are looking at the crystal."""
    a = np.arange(9) * 2 * math.pi / 9
    hoop = M.tube(np.column_stack([2.3 * np.cos(a), 2.3 * np.sin(a), 0 * a - 2.4]), 0.42, 0.9, up=(0, 0, 1), sides=3, closed=True)
    return M.join(hoop, *(M.spike((2.3 * math.cos(b), 2.3 * math.sin(b), -2.3), (0, 0, 5.6), 0.16, 3) for b in a[::3]))


def petal():
    """One petal, cupped, with a notch in its rim."""
    f = lambda s, q: [q * 2.9 * math.sin(math.pi * (0.06 + 0.62 * s)) ** 1.1, 1.1 * q * q * (1 - 0.3 * s) + 1.3 * s * s, 4.4 - 8.6 * s + 0.9 * s * (1 - abs(q))]
    return outward(M.sheet(f, (0, 0.35, 0.7, 1), (-1, 0, 1), 0.16))


def feather():
    """Down: a quill, and a vane that has split."""
    vane = lambda a, b, w: M.sheet(lambda s, q: [q * w * math.sin(math.pi * (0.1 + 0.8 * s)), 0.35 * abs(q) + 0.9 * (a + (b - a) * s) ** 2 / 25,
                                                 a + (b - a) * s - 1.3 * abs(q)], (0, 0.5, 1), (-1, 0, 1), 0.14)
    return M.join(M.spike((0, 0, -4.5), (0, 0, 6.6), 0.2, 3), outward(vane(2.8, -1.2, 1.5)), outward(vane(-1.6, -5.8, 1.7)))


def minnow():
    ring = lambda z, h, w: np.array([[w, 0, z], [0, h, z], [-w, 0, z], [0, -h * 0.85, z]])
    body = M.skin([ring(-3.4, 0.28, 0.14), ring(0.2, 1.45, 0.62), ring(3.2, 1.05, 0.55), ring(5.4, 0.2, 0.15)])
    tail = M.skin([ring(-5.9, 1.55, 0.08), ring(-3.2, 0.2, 0.12)])
    return M.join(outward(body), outward(tail))


def drop():
    """A drop drawn out by its fall."""
    rings = [M.loop(5, r, turn=0.3) + np.array([0, 0, z]) for z, r in ((-6.5, 0.08), (-1.5, 0.55), (2.2, 1.2), (3.7, 1.0), (4.6, 0.35))]
    return outward(M.skin(rings))


def ash():
    """A curl of burnt paper."""
    f = lambda s, q: [2.3 * math.sin(2.6 * (s - 0.5)) * (1 + 0.2 * q), 2.3 * math.cos(2.6 * (s - 0.5)) - 1.6 + 0.4 * q * s, q * (3.1 - 1.2 * abs(s - 0.4)) + 1.4 * s]
    return outward(M.sheet(f, (0, 0.33, 0.66, 1), (-1, 0.1, 1), 0.16))


def burr():
    """A seed that wants to be carried: a long body and hooked spines."""
    out = [M.spike((0, 0, -2.6), (0, 0, 4.6), 0.95, 5, shoulder=0.45)]
    for i in range(9):
        a, z = i * 2.4, -2.0 + 0.55 * i
        d = np.array([math.cos(a), math.sin(a), 0])
        out.append(M.spike(d * 0.5 + (0, 0, z), d * 2.7 + (0, 0, z - 1.0), 0.2, 3))
    return M.join(*out)


def confetti():
    """A pinch of cut paper, every piece curled its own way."""
    out = []
    for i, (x, y, z, a) in enumerate(((0, 0, 4.5, 0.3), (6, 3, -6, 1.7), (-5, 5, -1, 2.6), (2, -7, 1, 4.1))):
        c, s = math.cos(a), math.sin(a)
        f = lambda u, v: [1.5 * v * c - 0.7 * u * u * s, 1.5 * v * s + 0.7 * u * u * c, 2.6 * u]
        out.append(M.place(outward(M.sheet(f, (-1, 0, 1), (-1, 1), 0.2)), None, (x, y, z)))
    return M.join(*out)


def dart():
    """A paper plane."""
    wing = lambda e: outward(M.sheet(lambda s, q: [e * q * 3.3 * s, 0.75 * q * s, 6.2 - 11 * s], (0.03, 0.55, 1), (0, 1), 0.16))
    keel = outward(M.sheet(lambda s, q: [0, -1.7 * q * s, 6.0 - 10.5 * s], (0.03, 1), (0, 1), 0.16))
    return M.join(wing(1), wing(-1), keel)


def star():
    """A five-pointed star, thick in the middle, flying point first."""
    t = math.pi / 2 + np.arange(10) * math.pi / 5
    r = np.where(np.arange(10) % 2 == 0, 1.0, 0.42)
    rim = np.column_stack([3.0 * r * np.cos(t), 0 * t, 5.4 * r * np.sin(t)])
    out = []
    for y, flip in ((0.95, True), (-0.95, False)):
        f = np.stack([rim, np.roll(rim, -1, 0), np.broadcast_to([0, y, 0], rim.shape)], 1)
        out.append(f[:, ::-1] if flip else f)
    return outward(np.concatenate(out))


def note():
    """A quaver: the head leads, the stem and flag follow."""
    head = M.icosphere(0)[0][M.icosphere(0)[1]] * np.array([1.45, 0.75, 1.15]) + np.array([-1.0, 0, 4.2])
    flag = outward(M.sheet(lambda s, q: [0.3 + 2.7 * math.sin(1.9 * s), 0, -5.6 + 4.6 * s + q * 0.75 * (1 - s) + 0.1 * q], (0, 0.5, 1), (-1, 1), 0.3))
    return M.join(head, M.strut((0.3, 0, 4.4), (0.3, 0, -6.2), 0.42, up=(0, 1, 0)), flag)


def button():
    """A coat button, rim and cross-thread."""
    t = np.arange(10) * 2 * math.pi / 10
    rim = M.tube(np.column_stack([2.5 * np.cos(t), 0 * t, 3.9 * np.sin(t)]), 0.8, 0.8, up=(0, 1, 0), sides=3, closed=True)
    return M.join(rim, M.strut((-2.4, 0, 0), (2.4, 0, 0), 0.5, up=(0, 1, 0), sides=3), M.strut((0, 0, -3.8), (0, 0, 3.8), 0.4, up=(0, 1, 0), sides=3))


def whelk():
    """A turret shell, tip first: whorl upon whorl, each turned on from the last."""
    whorl = ((-4.6, 0.5), (-3.4, 2.2), (-1.7, 1.5), (-1.0, 1.95), (0.7, 1.1), (1.3, 1.4), (2.9, 0.65), (6.4, 0.06))
    return outward(M.skin([M.loop(5, r, r * 0.9, turn=0.42 * i) + np.array([0.12 * (-1) ** i, 0, z]) for i, (z, r) in enumerate(whorl)]))


def bee():
    """A bee, going home."""
    body = outward(M.skin([M.loop(5, r) + np.array([0, 0, z]) for z, r in ((-4.2, 0.1), (-2.2, 1.05), (0.4, 1.15), (1.0, 0.6), (2.6, 1.0), (4.2, 0.35))]))
    wing = lambda e: outward(M.sheet(lambda s, q: [e * (0.5 + 3.4 * s), 0.9 + 0.8 * s, 1.4 - 1.9 * s + q * 0.95 * math.sin(math.pi * (0.15 + 0.7 * s))], (0, 1), (-1, 1), 0.14))
    return M.join(body, wing(1), wing(-1))


def spark():
    """A four-armed glint, drawn out along its way."""
    ends = np.array([[2.6, 0, 0], [0, 2.6, 0], [-2.6, 0, 0], [0, -2.6, 0]], float)
    waist = np.array([[0.42, 0.42, 0], [-0.42, 0.42, 0], [-0.42, -0.42, 0], [0.42, -0.42, 0]], float)
    ring = np.stack([ends, waist], 1).reshape(-1, 3)
    return outward(np.concatenate([np.stack([ring, np.roll(ring, -1, 0), np.broadcast_to([0, 0, 7.2], ring.shape)], 1),
                                   np.stack([np.roll(ring, -1, 0), ring, np.broadcast_to([0, 0, -5.0], ring.shape)], 1)]))


def bubbles():
    """Three bubbles going up, the biggest first."""
    return M.join(ball((2.0, 2.0, 2.0), (0, 0, 3.4)), ball((1.25, 1.25, 1.25), (1.9, 0.6, -1.0)), ball((0.8, 0.8, 0.8), (-1.6, -0.9, -4.6)))


def rain():
    """A handful of rain: five long threads, none level with another."""
    return M.join(*(M.spike((x, y, z - 4.2), (x, y, z + 4.2), 0.3, 3, shoulder=0.8)
                    for x, y, z in ((0, 0, 5), (5.5, 2.5, -3), (-4.5, 4.5, -9), (-3, -6, 1), (4, -5, -13))))


def jelly():
    """A jellyfish: the bell leads, four threads follow."""
    bell = M.skin([M.loop(6, r) + np.array([0, 0, z]) for z, r in ((0.3, 1.7), (0.9, 2.5), (3.0, 2.1), (5.0, 0.5))])
    return M.join(outward(bell), *(M.spike((1.5 * math.cos(a), 1.5 * math.sin(a), 0.6), (0.9 * math.cos(a + 0.9), 0.9 * math.sin(a + 0.9), -7.5 + k % 2 * 2.2), 0.24, 3)
                                   for k, a in enumerate(np.arange(4) * math.pi / 2 + 0.4)))


def tadpole():
    """A round head and a tail in mid-stroke."""
    wave = lambda s, q: [1.5 * math.sin(4.4 * s) * s, q * 1.25 * math.sin(math.pi * (0.2 + 0.75 * s)), 1.6 - 8.6 * s]
    return M.join(ball((1.75, 1.55, 2.4), (0, 0, 3.6)), outward(M.sheet(wave, (0, 0.33, 0.66, 1), (-1, 1), 0.3)))


def rod():
    """A microbe: a blunt rod, and the whips that drive it."""
    body = M.skin([M.loop(5, r) + np.array([0, 0, z]) for z, r in ((-1.4, 0.35), (-0.7, 1.3), (4.6, 1.3), (5.5, 0.4))])
    whips = []
    for a in np.arange(2) * math.pi:
        t = np.linspace(0, 1, 4)
        whips.append(M.tube(np.column_stack([(0.4 + 1.5 * t) * np.cos(a + 2.2 * t), (0.4 + 1.5 * t) * np.sin(a + 2.2 * t), -0.9 - 5.6 * t]), 0.34, 0.34, up=(0, 0, 1), sides=3,
                            taper=lambda s: 1.1 - 0.9 * s))
    return M.join(outward(body), *whips)


def gull():
    """A gull on set wings, the way a child draws one, with a body between."""
    body = M.spike((0, 0, -3.6), (0, 0, 4.4), 0.75, 4, shoulder=0.6)
    wing = lambda e: outward(M.sheet(lambda s, q: [e * 6.4 * s, 1.9 * math.sin(2.5 * s) - 0.5 * s, 1.2 + 1.6 * math.sin(math.pi * s) - 3.6 * s * s + q * 1.35 * (1 - 0.8 * s)],
                                     (0, 0.45, 1), (-1, 1), 0.24))
    return M.join(body, wing(1), wing(-1))


def butterfly():
    """Two pairs of wings, half shut, on a thread of a body."""
    def wing(e, z, reach, drop, half, rows):
        return outward(M.sheet(lambda s, q: [e * (0.15 + reach * s), 2.1 * s, z + drop * s + q * half * math.sin(math.pi * (0.14 + 0.6 * s))], rows, (-1, 1), 0.2))
    return M.join(M.spike((0, 0, -3.4), (0, 0, 4.0), 0.42, 4), *(wing(e, *w) for e in (1, -1) for w in ((1.4, 4.0, 1.7, 2.3, (0, 0.55, 1)), (-1.4, 2.9, -2.0, 1.8, (0, 1)))))


def key():
    """A door key, going in teeth first."""
    a = np.arange(7) * 2 * math.pi / 7
    bow = M.tube(np.column_stack([2.1 * np.cos(a), 0 * a, 2.1 * np.sin(a) - 4.6]), 0.75, 0.75, up=(0, 1, 0), sides=3, closed=True)
    return M.join(bow, M.strut((0, 0, -2.8), (0, 0, 6.4), 1.05, up=(0, 1, 0), sides=3), M.strut((0, 0, 5.6), (2.5, 0, 5.6), 1.0, 0.6, up=(0, 1, 0), sides=3),
                  M.strut((0, 0, 3.4), (1.8, 0, 3.4), 1.0, 0.6, up=(0, 1, 0), sides=3))


def coin():
    """A coin in the air, its face proud of its rim."""
    face = lambda y, r: np.array([[r * math.cos(t), y, 1.35 * r * math.sin(t)] for t in np.arange(8) * math.pi / 4])
    return outward(M.skin([face(-0.62, 1.6), face(-0.4, 3.1), face(0.4, 3.1), face(0.62, 1.6)]))


def spoon():
    """A spoon, bowl first."""
    f = lambda s, q: [q * (0.42 + (1.75 * math.sin(math.pi * max(0, (s - 0.5) / 0.52)) if s > 0.5 else 0.25 * (1 - 2 * s))),
                      0.8 * q * q * (s > 0.5) - 1.0 * math.sin(math.pi * max(0, s - 0.45) / 0.6) + 0.9 * (1 - s) ** 2, -6.8 + 13.6 * s]
    return outward(M.sheet(f, (0, 0.5, 0.62, 0.78, 0.93, 1.0), (-1, 0, 1), 0.3))


def bolt():
    """A bolt with its nut part way on."""
    ring = lambda z, r, k: M.loop(k, r) + np.array([0, 0, z])
    return M.join(outward(M.skin([ring(-5.6, 2.1, 6), ring(-3.7, 2.1, 6)])), M.strut((0, 0, -3.8), (0, 0, 6.6), 1.5, up=(0, 1, 0), sides=4),
                  outward(M.skin([ring(1.4, 1.9, 6), ring(3.0, 1.9, 6)])))


def boat():
    """A folded paper boat."""
    keel, bow, stern = np.array([0, -1.3, 0.0]), np.array([0, 1.5, 6.4]), np.array([0, 1.5, -6.4])
    side = [np.array([e * 1.9, 0.9, 0.0]) for e in (1, -1)]
    peak = np.array([0, 3.6, 0.0])
    front, back = np.array([0, 0.4, 2.7]), np.array([0, 0.4, -2.7])
    hull = np.array([[keel, side[0], bow], [side[1], keel, bow], [side[0], keel, stern], [keel, side[1], stern],
                     [bow, side[0], side[1]], [stern, side[1], side[0]]])
    sail = np.array([[peak, side[0] * (0.45, 1, 1), front], [peak, front, side[1] * (0.45, 1, 1)], [peak, back, side[0] * (0.45, 1, 1)], [peak, side[1] * (0.45, 1, 1), back],
                     [side[0] * (0.45, 1, 1), side[1] * (0.45, 1, 1), front], [side[1] * (0.45, 1, 1), side[0] * (0.45, 1, 1), back]])
    return M.join(outward(hull), outward(sail))


def diatom():
    """A pennate diatom: a glass frame pointed at both ends, a rib along it and ribs across."""
    rim = np.array([(2.5 * math.sin(a), 0, 7.0 * math.copysign(abs(math.cos(a)) ** 1.35, math.cos(a))) for a in np.arange(8) * math.pi / 4])
    return M.join(M.tube(rim, 0.85, 1.3, up=(0, 1, 0), sides=3, closed=True), M.strut((0, 0.1, -6.2), (0, 0.1, 6.2), 0.6, 0.8, up=(0, 1, 0), sides=3),
                  *(M.strut((-2.0, 0.1, z), (2.0, 0.1, z), 0.55, 0.7, up=(0, 1, 0), sides=3) for z in (-2.2, 2.2)))


def needles():
    """A pair of pine needles, still in the sheath they grew from."""
    return M.join(M.spike((0, 0, 3.6), (0, 0, 6.6), 0.75, 5), *(M.tube([(e * 0.15, 0, 4.4), (e * 0.9, 0.2, 0.0), (e * 2.2, 0.9 * (e > 0), -8.2)], 0.55, sides=3, taper=lambda t: 1.1 - 0.8 * t)
                                                                for e in (1, -1)))


def krill():
    """A shrimp with its back bent and its legs under it."""
    back = np.array([(0, 0.2, 4.6), (0, 1.3, 1.6), (0, 0.9, -1.8), (0, -1.1, -4.2)])
    out = [M.tube(back, 1.9, 2.1, up=(0, 1, 0), sides=4, taper=lambda t: 0.55 + 1.2 * t * (1 - t) * 1.6 - 0.25 * t)]
    out += [M.spike((0, 0.4, 4.4), (e * 2.0, 2.4, 7.4), 0.2, 3) for e in (1, -1)]
    out += [M.spike((e * 0.3, 0.2, z), (e * 0.9, -2.3, z - 0.9), 0.3, 3) for z in (2.8, 0.9, -0.9) for e in (1, -1)]
    out += [M.spike((0, -0.9, -4.0), (e * 1.5, -2.6, -6.0), 0.55, 3) for e in (1, -1)]
    return M.join(*out)


def salt():
    """Three cubes of salt grown into one another."""
    cube = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)
    box = M.skin([cube[[0, 4, 6, 2]], cube[[1, 5, 7, 3]]])
    tilt = lambda a, b: np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]) @ np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    return M.join(*(M.place(outward(box), tilt(a, b), at, r) for a, b, at, r in ((0.3, 0.4, (0, 0, 1.6), 2.0), (1.0, 0.2, (0.8, 1.0, -1.8), 1.4), (0.2, 1.1, (-0.6, -0.7, -4.0), 0.95))))


def sherd():
    """A piece of a broken pot, still curved the way the pot was."""
    f = lambda s, q: [q * (2.5 - 0.9 * s + 0.5 * math.sin(5 * s)), 1.5 - 1.7 * (q * 0.8 + 0.15) ** 2 - 0.9 * (2 * s - 1) ** 2, -5.0 + 9.8 * s + 0.9 * q * (1 - 2 * s)]
    return outward(M.sheet(f, (0, 0.35, 0.7, 1), (-1, -0.2, 0.5, 1), 0.65))


def bone():
    """A small long bone, two knuckles in front and one behind."""
    ends = [ball((r, r, r * 1.2), (x, 0, z)) for r, x, z in ((1.15, 0.95, 5.0), (1.15, -0.95, 5.0), (1.05, 0, -5.0))]
    return M.join(M.tube([(0, 0, -5.4), (0, 0.25, 0), (0, 0, 5.0)], 1.6, sides=4, taper=lambda t: 1.0 if t in (0, 1) else 0.72), *ends)


def shaving():
    """A curl of wood off a plane."""
    t = np.linspace(0, 1, 10)

    def f(s, q):
        a, r = 9.0 * s, 0.7 + 1.9 * s
        return [r * math.cos(a), r * math.sin(a), 5.6 - 9.5 * s + q * 1.25]
    return outward(M.sheet(f, t, (-1, 1), 0.22))


def copepod():
    """A copepod: a drop of a body with its two long feelers held out, and a forked tail."""
    out = [M.skin([M.loop(5, r) + np.array([0, 0, z]) for z, r in ((-2.4, 0.4), (0.6, 1.5), (3.4, 1.35), (5.0, 0.4))])]
    for e in (1, -1):
        out += [M.tube([(e * 0.4, 0.2, 4.2), (e * 3.4, 0.9, 3.4), (e * 5.6, 0.5, -0.4)], 0.42, sides=3, taper=lambda s: 1.1 - 0.8 * s),
                M.spike((e * 0.15, 0, -2.2), (e * 1.3, 0, -6.4), 0.34, 3)]
    return M.join(*out)


def acorn():
    """An acorn, point first, its cup behind."""
    ring = lambda z, r: M.loop(6, r) + np.array([0, 0, z])
    nut = np.concatenate([M.skin([ring(-1.6, 1.75), ring(1.8, 1.8)]), M.spike((0, 0, 1.8), (0, 0, 5.4), 1.8, 6)])
    cup = M.skin([ring(-4.0, 0.9), ring(-2.8, 2.4), ring(-1.0, 2.45), ring(-0.9, 1.6)])
    return M.join(nut, cup, M.spike((0, 0, -3.6), (0.7, 0, -6.4), 0.42, 3))


def sprig():
    """The end of a fern: a stem and its leaflets, shorter toward the tip."""
    out = [M.spike((0, 0, -6.6), (0, 0.5, 6.4), 0.32, 3)]
    for i, z in enumerate((-4.4, -2.2, 0.0, 2.0, 3.8)):
        long_ = 3.7 - 0.62 * i
        for e in (1, -1):
            a, b = np.array([0, 0.08 * z, z]), np.array([e * long_, -0.5, z + 1.5 - 0.1 * i])
            m, w = a * 0.6 + b * 0.4, np.array([0, 0, 0.80 - 0.07 * i])
            ring = np.array([m - w, m + (0, 0.45, 0), m + w])
            nxt = np.roll(ring, -1, 0)
            out.append(outward(np.concatenate([np.stack([ring, nxt, np.broadcast_to(b, ring.shape)], 1), np.stack([nxt, ring, np.broadcast_to(a, ring.shape)], 1)]) - m) + m)
    return M.join(*out)


def fly():
    """A fly: big eyes first, two short wings laid back."""
    body = outward(M.skin([M.loop(4, r) + np.array([0, 0, z]) for z, r in ((-4.0, 0.15), (-1.6, 1.35), (0.6, 0.7), (1.6, 1.15), (3.2, 0.5))]))
    wing = lambda e: outward(M.sheet(lambda s, q: [e * (0.4 + 2.9 * s), 1.0 + 0.3 * s, 1.0 - 5.4 * s + q * 1.0 * math.sin(math.pi * (0.2 + 0.65 * s))], (0, 1), (-1, 1), 0.14))
    return M.join(body, wing(1), wing(-1), M.strut((-1.6, 0.35, 3.1), (1.6, 0.35, 3.1), 1.4))


def eggshell():
    """The broken half of an egg, round end first."""
    t = np.arange(6) * math.pi / 3
    row = lambda r, z, jag=0.0: np.column_stack([r * np.cos(t), r * np.sin(t), z - jag * (np.arange(6) % 2)])
    return outward(M.skin([row(0.5, 4.2), row(2.7, 2.6), row(3.3, -0.4), row(3.1, -2.2, 2.0), row(2.7, -2.0, 2.0), row(2.2, 1.9)]))


def tooth():
    """A shark's tooth, curved, point first."""
    return outward(M.sheet(lambda s, q: [q * 2.9 * (1 - s) ** 0.8 + 1.6 * s * s, 0, -3.6 + 9.6 * s - 1.1 * (1 - s) * (1 - q * q)], (0, 0.33, 0.67, 1), (-1, 0, 1), 1.0))


def fishbone():
    """What the cat left: a head, a spine, ribs, a tail."""
    ribs = [M.strut((-w, 0, z - 0.9), (w, 0, z - 0.9), 0.36, sides=3) for z, w in ((1.9, 2.6), (0.0, 2.2), (-1.9, 1.6))]
    head = outward(M.spike((0, 0, 3.0), (0, 0, 6.4), 1.7, 4))
    tail = outward(M.sheet(lambda s, q: [q * (0.3 + 2.0 * s), 0, -4.6 - 1.9 * s - 0.8 * s * abs(q)], (0, 1), (-1, 0, 1), 0.4))
    return M.join(head, M.strut((0, 0, 3.1), (0, 0, -4.8), 0.5, sides=3), tail, *ribs)


def toadcap():
    """A small toadstool, cap first."""
    return M.join(outward(M.skin([M.loop(7, r) + np.array([0, 0, z]) for z, r in ((0.6, 0.5), (0.2, 3.6), (1.6, 3.4), (3.4, 1.9), (4.2, 0.3))])),
                  M.strut((0, 0, 0.7), (0.4, 0, -5.6), 1.15, sides=4))


def ladybird():
    """A ladybird with its wing cases up."""
    case = lambda e: outward(M.sheet(lambda s, q: [e * (0.5 + 2.9 * s), 0.9 + 1.6 * math.sin(1.8 * s), 1.6 - 1.6 * s + (q - 0.6) * 1.9 * math.sin(math.pi * (0.25 + 0.6 * s))], (0, 0.5, 1), (-1, 1), 0.3))
    body = outward(M.skin([M.loop(5, r, r * 0.6) + np.array([0, 0, z]) for z, r in ((-3.4, 0.3), (-1.2, 1.7), (1.6, 1.4), (3.5, 0.6))]))
    return M.join(body, case(1), case(-1))


def dragonfly():
    """A dragonfly, four wings straight out."""
    body = outward(M.skin([M.loop(3, r) + np.array([0, 0, z]) for z, r in ((-7.2, 0.16), (-0.4, 0.42), (1.6, 0.95), (3.2, 0.7), (4.2, 0.95), (4.9, 0.3))]))
    wing = lambda e, z, back: outward(M.sheet(lambda s, q: [e * (0.4 + 5.0 * s), 0.6 + 0.3 * s, z + back * s + q * 0.8 * math.sin(math.pi * (0.2 + 0.62 * s))], (0, 1), (-1, 1), 0.13))
    return M.join(body, *(wing(e, z, b) for e in (-1, 1) for z, b in ((2.4, 0.9), (0.7, -1.4))))


def trio():
    """A drop of water at its smallest: one large ball holding two small ones."""
    a = 0.91
    ends = [(e * 3.6 * math.sin(a), 0, -3.6 * math.cos(a)) for e in (-1, 1)]
    return M.join(ball((1.9, 1.9, 1.9), (0, 0, 1.6)), *(ball((1.15, 1.15, 1.15), p) for p in ends), *(M.strut((0, 0, 1.0), p, 0.6, sides=3) for p in ends))


def umbrella():
    """An umbrella, open, going up."""
    t = np.arange(8) * math.pi / 4
    row = lambda r, z: np.column_stack([r * np.cos(t), r * np.sin(t), 0 * t + z])
    return M.join(outward(M.skin([row(0.3, 4.6), row(2.7, 3.5), row(4.4, 1.3), row(2.5, 2.9)])), M.tube([(0, 0, 3.0), (0, 0, -4.6), (0.8, 0, -5.5), (1.6, 0, -4.7)], 0.4, sides=3))


def envelope():
    """A letter in its envelope."""
    p = np.array([(-4.0, 0, -2.7), (4.0, 0, -2.7), (4.0, 0, 2.7), (-4.0, 0, 2.7)])
    back = outward(M.skin([p + np.array([0, y, 0]) for y in (-0.22, 0.22)]))
    return M.join(back, M.tube([(-3.9, 0.35, 2.6), (0, 0.35, -0.5), (3.9, 0.35, 2.6)], 0.42, 0.3, up=(0, 1, 0)))


def balloon():
    """A balloon that somebody has let go, its string after it."""
    skin = outward(M.skin([M.loop(6, r) + np.array([0, 0, z]) for z, r in ((-1.1, 0.25), (1.2, 1.9), (3.2, 2.5), (5.1, 1.7), (5.9, 0.4))]))
    return M.join(skin, M.tube([(0, 0, -1.0), (0.5, 0, -3.2), (-0.3, 0, -5.4), (0.3, 0, -7.6)], 0.26, sides=3))


def teacup():
    """A teacup, foot first, its handle to one side."""
    t = np.arange(6) * math.pi / 3
    row = lambda r, z: np.column_stack([r * np.cos(t), r * np.sin(t), 0 * t + z])
    return M.join(outward(M.skin([row(1.5, 3.0), row(2.6, 1.2), row(3.1, -2.4), row(2.6, -2.4), row(1.6, 1.6)])),
                  M.tube([(2.7, 0, -1.6), (4.5, 0, -1.2), (4.3, 0, 0.6), (2.5, 0, 1.0)], 0.5, sides=3))


def paw():
    """The print of a paw, toes first."""
    toe = lambda x, z, r: ball((r, 0.45, r * 1.3), (x, 0, z))
    pad = outward(M.slab(np.array([(-2.2, -2.8), (0, -2.1), (2.2, -2.8), (1.9, -0.4), (0, 1.0), (-1.9, -0.4)]), 0.9))
    return M.join(pad, toe(-1.1, 3.3, 0.85), toe(1.1, 3.3, 0.85))


def scallop():
    """A scallop shell, ribbed, hinge last."""
    us = np.linspace(-1.0, 1.0, 9)
    fan = lambda s, u: [s * 5.4 * math.sin(u), (0.9 if round((u + 1) * 4) % 2 else 0.2) * s, -3.2 + s * 6.6 * math.cos(u)]
    return M.join(outward(M.sheet(fan, (0.12, 1), us, 0.45)), M.strut((-1.4, 0.1, -2.7), (1.4, 0.1, -2.7), 0.7, sides=3))


TURN = 2 * math.pi


def mirrored(half):
    """An outline from its right half, top to bottom."""
    return half + [(-x, z) for x, z in half[::-1] if x]


def duckling():
    """A bath duck."""
    return M.join(outward(M.skin([M.loop(6, a, b) + np.array([0, y, z]) for z, a, b, y in ((3.0, 0.5, 0.4, -0.3), (1.8, 1.9, 1.4, -0.4), (-1.0, 2.2, 1.6, -0.5), (-3.2, 1.0, 0.8, 0.4), (-4.4, 0.2, 0.2, 1.5))])),
                  ball((1.35, 1.35, 1.35), (0, 2.2, 1.7)), outward(M.spike((0, 2.0, 2.7), (0, 1.8, 4.2), 0.6, 3)))


def gingerbread():
    """A gingerbread man, arms out."""
    return M.join(cut(mirrored([(0.7, 1.6), (3.6, 2.2), (4.0, 0.9), (1.5, -0.2), (1.6, -1.6), (2.9, -4.6), (1.3, -5.1), (0, -2.6)])), cut([(1.8 * math.cos(a), 3.1 + 1.8 * math.sin(a)) for a in np.arange(5) * TURN / 5]))


def mitten():
    """A mitten, dropped, cuff last."""
    return M.join(cut([(-1.8, -2.6), (-2.1, 1.0), (-1.7, 3.6), (0, 4.6), (1.6, 3.6), (2.0, 1.0), (1.7, -2.6)], 1.3), cut([(1.4, -0.8), (3.4, 1.2), (3.9, 2.4), (2.9, 2.9), (1.4, 1.4)], 1.2), cut([(-2.2, -4.4), (-2.2, -2.8), (2.2, -2.8), (2.2, -4.4)], 1.7))


def brick():
    """A toy brick, four studs up."""
    at = lambda x0, x1, y0, y1, z0, z1: outward(M.skin([np.array([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]) for y in (y0, y1)]))
    return M.join(at(-3.0, 3.0, -1.2, 1.0, -2.0, 2.0), *(at(x - 0.6, x + 0.6, 0.9, 1.7, z - 0.6, z + 0.6) for x in (-1.5, 1.5) for z in (-1.0, 1.0)))


def pawn():
    """A pawn off a chess board."""
    return M.join(outward(M.skin([M.loop(5, r) + np.array([0, 0, z]) for z, r in ((-4.2, 2.3), (-3.2, 2.3), (-2.4, 1.2), (1.0, 0.7), (1.6, 1.4), (2.0, 0.6))])), ball((1.5, 1.5, 1.5), (0, 0, 3.1)))


def cherries():
    """Two cherries on one stalk."""
    return M.join(ball((1.8, 1.8, 1.8), (-2.2, 0, -2.4)), ball((1.8, 1.8, 1.8), (2.2, 0, -1.6)), M.tube([(-2.2, 0, -0.9), (-1.2, 0, 2.2), (0.3, 0, 4.2)], 0.4, sides=3), M.tube([(2.2, 0, -0.2), (1.6, 0, 2.2), (0.3, 0, 4.2)], 0.4, sides=3))


def pip():
    """A pip, fat end last."""
    return outward(M.skin([M.loop(6, r, r * 0.5) + np.array([0, 0, z]) for z, r in ((4.4, 0.1), (1.6, 1.4), (-0.8, 2.1), (-2.6, 1.5), (-3.3, 0.4))]))


def amphora():
    """A jar with two handles."""
    side = lambda e: M.tube([(e * 0.8, 0, 4.2), (e * 2.4, 0, 3.8), (e * 2.2, 0, 1.6)], 0.5, sides=3)
    return M.join(outward(M.skin([M.loop(5, r) + np.array([0, 0, z]) for z, r in ((-5.0, 0.4), (-2.6, 1.3), (1.2, 2.4), (2.8, 0.9), (4.9, 1.3))])), side(1), side(-1))


def candle():
    """A candle, burning."""
    return M.join(outward(M.skin([M.loop(6, 1.1) + np.array([0, 0, z]) for z in (-4.8, 1.6)])), M.strut((0, 0, 1.5), (0, 0, 2.5), 0.3, sides=3), outward(M.skin([M.loop(5, r) + np.array([0, 0, z]) for z, r in ((2.4, 0.25), (3.3, 0.95), (5.9, 0.08))])),
                  outward(M.skin([M.loop(6, r) + np.array([0, 0, z]) for z, r in ((-5.2, 2.3), (-4.6, 2.5))])))


def seahorse():
    """A seahorse, tail curled."""
    line = [(-1.9, 0, 3.9), (-0.2, 0, 4.4), (0.6, 0, 3.0), (0.1, 0, 1.2), (1.0, 0, -0.8), (0.9, 0, -2.9), (-0.3, 0, -4.5), (-1.6, 0, -4.2), (-1.4, 0, -3.1)]
    girth = (0.35, 0.95, 0.8, 1.25, 1.5, 0.95, 0.6, 0.42, 0.25)
    return M.join(M.tube(line, 1.5, 1.3, up=(0, 1, 0), sides=4, taper=lambda t: girth[int(round(t * 8))]), cut([(-0.8, 0.2), (-2.4, 1.0), (-2.2, -0.8)], 0.3))


def sock():
    """An odd sock."""
    return M.join(M.tube([(-1.2, 0, 4.6), (-1.2, 0, 1.0), (-1.0, 0, -1.8), (0.4, 0, -3.4), (3.4, 0, -3.6)], 2.4, 1.2, up=(0, 1, 0), sides=6), cut([(-2.7, 4.2), (-2.7, 5.6), (0.3, 5.6), (0.3, 4.2)], 1.7))


def emmet():
    """An ant, head first."""
    legs = [M.strut((-3.0, -0.2, z + 1.4 * b), (3.0, -0.2, z + 1.4 * b * k), 0.3, sides=3) for z, b, k in ((0.9, 1, 1), (0.3, 0.3, -1), (-0.6, -1, 1))]
    return M.join(outward(M.skin([M.loop(4, r) + np.array([0, 0, z]) for z, r in ((-4.8, 0.3), (-3.2, 1.4), (-1.2, 0.35), (0.3, 0.9), (1.6, 0.35), (2.8, 1.15), (4.0, 0.4))])), *legs)


def tumbler():
    """A tumbleweed: two hoops of dry stalk, one through the other."""
    a = np.arange(6) * TURN / 6
    x, y, z = 4.4 * np.cos(a), 4.4 * np.sin(a), 0.7 * np.sin(2 * a)
    return M.join(M.tube(np.column_stack([x, z, y]), 0.45, sides=3, closed=True), M.tube(np.column_stack([z, x * 0.6 - y * 0.75, x * 0.75 + y * 0.6]) * 0.93, 0.45, sides=3, closed=True))


def pumpkin():
    """A small pumpkin with its stalk on."""
    a = np.arange(10) * TURN / 10
    row = lambda r, z: np.column_stack([r * np.where(np.arange(10) % 2, 0.80, 1.0) * np.cos(a), r * np.where(np.arange(10) % 2, 0.80, 1.0) * np.sin(a), 0 * a + z])
    return M.join(outward(M.skin([row(1.1, -2.4), row(3.3, 0.0), row(1.1, 2.2)])), M.tube([(0, 0, 1.9), (0.1, 0, 3.4), (1.0, 0, 4.3)], 0.8, sides=4))


def snowman():
    """A snowman, three balls and a carrot."""
    return M.join(ball((2.5, 2.5, 2.3), (0, 0, -2.6)), ball((1.8, 1.8, 1.7), (0, 0, 0.7)), ball((1.25, 1.25, 1.25), (0, 0, 3.2)), outward(M.spike((0, 1.0, 3.2), (0, 3.0, 3.0), 0.35, 3)))


def moth():
    """A moth coming to the light."""
    wing = lambda e: cut([(e * 0.3, 2.6), (e * 4.6, 3.6), (e * 4.2, 0.6), (e * 2.4, 0.0), (e * 2.9, -2.8), (e * 0.4, -1.6)], 0.35)
    return M.join(outward(M.skin([M.loop(4, r) + np.array([0, 0, z]) for z, r in ((-3.6, 0.2), (1.0, 1.0), (3.6, 0.4))])), wing(1), wing(-1), *(outward(M.spike((e * 0.3, 0, 3.2), (e * 1.9, 0, 5.6), 0.35, 3)) for e in (-1, 1)))


def ghost():
    """A ghost, with a hem."""
    t = np.arange(8) * TURN / 8
    row = lambda r, z, k=0.0: np.column_stack([r * np.cos(t), r * np.sin(t), z + k * np.where(np.arange(8) % 2, 1, -1)])
    return outward(M.skin([row(2.2, -2.6, 0.6), row(3.1, -4.6, 1.0), row(2.3, 0.6), row(2.0, 3.0), row(0.7, 4.8)]))


def bulb():
    """A light bulb, screw first."""
    return M.join(outward(M.skin([M.loop(5, r) + np.array([0, 0, z]) for z, r in ((-4.6, 0.5), (-3.2, 2.2), (-1.2, 2.8), (0.8, 2.0), (2.2, 1.2))])), outward(M.skin([M.loop(5, r) + np.array([0, 0, z]) for z, r in ((2.0, 1.5), (4.0, 1.3), (4.9, 0.5))])))


def froglet():
    """A very small frog, half way through a jump."""
    leg = lambda e: M.tube([(e * 1.0, 0, -1.6), (e * 2.6, 0, -2.0), (e * 1.2, 0, -4.6), (e * 2.6, 0, -6.0)], 0.7, 0.5, sides=3)
    arm = lambda e: M.strut((e * 1.0, 0, 1.6), (e * 2.9, 0, 3.4), 0.55, sides=3)
    return M.join(outward(M.skin([M.loop(4, a, b) + np.array([0, 0, z]) for z, a, b in ((-2.4, 0.6, 0.5), (0.8, 1.8, 1.1), (3.8, 0.6, 0.4))])), leg(1), leg(-1), arm(1), arm(-1))


def cog():
    """A cog out of a clock."""
    a = (np.arange(16) + 0.55 * (np.arange(16) % 2)) * TURN / 16
    r = np.where(np.arange(16) % 2, 4.5, 3.0)
    return M.join(cut(list(zip(r * np.cos(a), r * np.sin(a))), 0.9), M.strut((0, -1.3, 0), (0, 1.3, 0), 1.7, sides=4))


def chilli():
    """A chilli, point first."""
    return M.join(M.tube([(0, 0, -2.8), (0.6, 0, -1.0), (0.7, 0, 1.4), (0, 0, 3.6), (-1.5, 0, 5.4)], 2.5, sides=5, taper=lambda t: 1.0 - 0.88 * t ** 1.6), M.strut((0, 0, -2.6), (-0.7, 0, -5.0), 0.6, sides=4), outward(M.skin([M.loop(5, r) + np.array([0, 0, z]) for z, r in ((-3.5, 0.5), (-2.4, 1.55))])))


def die():
    """A die, corner first."""
    p = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float) * 2.1
    e1, e2, e3 = np.array([1, -1, 0]) / math.sqrt(2), np.array([1, 1, -2]) / math.sqrt(6), np.array([1, 1, 1]) / math.sqrt(3)
    turn = np.array([e1, e2, e3])
    box = np.array([p[[a, b, c]] for a, b, c in ((0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3))])
    dot = lambda q, n: M.spike(np.array(q) * 1.0, np.array(q) + 0.5 * np.array(n), 0.6, 4)
    dots = [dot((2.0, 0, 0), (1, 0, 0)), dot((0.9, 2.0, 0.9), (0, 1, 0)), dot((-0.9, 2.0, -0.9), (0, 1, 0)), *(dot((k, -k, 2.0), (0, 0, 1)) for k in (-1.1, 0, 1.1))]
    return M.join(outward(box), *(outward(d) for d in dots)) @ turn.T


def phage():
    """A virus that lands on germs: a head, a neck and six legs."""
    legs = [M.tube([(0, 0, 1.6), (2.4 * math.cos(a), 2.4 * math.sin(a), 0.4), (3.3 * math.cos(a), 3.3 * math.sin(a), 4.2)], 0.36, sides=3) for a in np.arange(3) * TURN / 3 + 0.3]
    return M.join(outward(M.skin([M.loop(5, r) + np.array([0, 0, z]) for z, r in ((-6.0, 0.3), (-3.6, 2.2), (-1.2, 0.5))])), M.strut((0, 0, -1.4), (0, 0, 2.2), 1.0, sides=3), *legs)


def antibody():
    """An antibody: a Y, each arm of it double."""
    s = [M.strut((e * 0.7, 0, -4.6), (e * 0.7, 0, 0.0), 1.1, sides=4) for e in (-1, 1)]
    for e in (-1, 1):
        s += [M.strut((e * 0.8, 0, 0.0), (e * 3.6, 0, 4.0), 1.1, sides=4), M.strut((e * 2.4, 0, 0.0), (e * 4.8, 0, 3.2), 0.9, sides=4)]
    return M.join(*s)


def corpuscle():
    """A red cell of the blood, dished on both sides."""
    t = np.arange(8) * TURN / 8
    row = lambda r, y: np.column_stack([r * np.cos(t), 0 * t + y, r * np.sin(t)])
    return outward(M.skin([row(1.2, -0.35), row(2.9, -1.1), row(4.0, 0.0), row(2.9, 1.1), row(1.2, 0.35)]))


def skyrocket():
    """A firework going up on its stick."""
    return M.join(outward(M.skin([M.loop(6, r) + np.array([0, 0, z]) for z, r in ((0.0, 1.1), (3.4, 1.1), (3.4, 1.7), (5.8, 0.1))])), M.strut((1.2, 0, 2.4), (1.2, 0, -6.4), 0.5, sides=4), *(outward(M.spike((x, y, 0.2), (2.6 * x, 2.6 * y, -3.0), 0.6, 3)) for x, y in ((-0.5, 0.5), (-0.5, -0.5), (0.3, 0.0))))


def pencil():
    """A pencil, sharp end first."""
    return M.join(outward(M.skin([M.loop(6, r) + np.array([0, 0, z]) for z, r in ((-5.4, 1.1), (3.2, 1.1), (6.2, 0.08))])), outward(M.skin([M.loop(6, r) + np.array([0, 0, z]) for z, r in ((-6.8, 1.1), (-5.0, 1.4))])))


def mouse():
    """A mouse, nose first, tail out."""
    return M.join(outward(M.skin([M.loop(5, r, r * 0.8) + np.array([0, 0, z]) for z, r in ((-3.4, 0.5), (-0.8, 1.9), (4.6, 0.25))])), *(cut([(e * 0.6, 1.2), (e * 1.7, 3.0), (e * 2.5, 1.2)], 0.4) + np.array([0, 1.0, 0]) for e in (-1, 1)),
                  M.tube([(0, 0, -3.2), (0.9, 0, -5.0), (-0.4, 0, -6.6), (0.6, 0, -8.2)], 0.45, sides=3))


def bat():
    """A bat, wings out."""
    wing = lambda e: outward(M.sheet(lambda s, q: [e * (0.6 + 5.2 * s), 0.7 * math.sin(3 * s), (1.9 + 1.0 * math.sin(3.1 * s)) if q > 0 else (-1.6 + 1.5 * s + 1.1 * (s in (0.3, 1.0)))], (0, 0.3, 0.6, 1.0), (-1, 1), 0.25))
    return M.join(outward(M.skin([M.loop(3, r) + np.array([0, 0, z]) for z, r in ((-3.0, 0.2), (1.4, 1.1), (3.6, 0.5))])), wing(1), wing(-1), *(outward(M.spike((e * 0.45, 0, 3.0), (e * 0.8, 0, 4.9), 0.45, 3)) for e in (-1, 1)))


def peg():
    """A clothes peg, jaws first."""
    half = lambda e: cut([(e * 0.35, 6.2), (e * 1.7, 5.4), (e * 1.5, 1.0), (e * 2.6, -5.8), (e * 1.3, -5.8), (e * 0.3, 0.6)], 1.5)
    return M.join(half(1), half(-1), turned_across(0.95, 2.4, (0, 0, 0.8)))


def turned_across(radius, long, at):
    """A short bar lying across a mote, along y."""
    x, y, z = at
    return outward(M.spike((x, y - long / 2, z), (x, y + long / 2, z), radius, 6, shoulder=0.96))


def nail():
    """A nail, point first."""
    return M.join(turned([(-5.8, 0.65), (3.6, 0.6), (6.4, 0.05)], 4), turned([(-6.6, 2.0), (-5.7, 2.0)], 7))


def fishhook():
    """A fish hook with its barb, eye behind."""
    t = np.linspace(0, math.pi * 1.08, 6)
    bend = [(1.7 - 1.7 * math.cos(a), 0, 3.4 + 2.6 * math.sin(a)) for a in t]
    return M.join(M.tube([(0, 0, -4.4), *bend, (3.3, 0, 0.6)], 0.62, 0.62, up=(0, 1, 0), sides=3, taper=lambda s: 1.15 - 0.5 * s), M.spike((3.2, 0, 1.4), (2.0, 0, 2.6), 0.4, 3), M.tube([(0.95 * math.cos(a), 0, -5.4 + 1.2 * math.sin(a)) for a in np.arange(5) * math.tau / 5], 0.5, 0.5, up=(0, 1, 0), sides=3, closed=True))


def shoe():
    """A horseshoe, toe first."""
    t = np.linspace(-0.55, math.pi + 0.55, 8)
    return M.join(M.tube([(3.5 * math.cos(a), 0, 0.4 + 4.4 * math.sin(a)) for a in t], 1.7, 1.0, up=(0, 1, 0), sides=3), *(cut([(e * 2.6 - 0.9, -2.6), (e * 2.6 + 0.9, -2.6), (e * 2.6 + 0.9, -3.6), (e * 2.6 - 0.9, -3.6)], 1.2) for e in (1, -1)))


def cork():
    """A cork, still with the wire's mark round it."""
    return turned([(-4.6, 1.9), (-0.4, 1.75), (0.1, 1.45), (0.7, 2.3), (3.2, 2.7), (4.6, 1.7)], 7)


def arrow():
    """An arrow in flight, three feathers to it."""
    fletch = lambda a: M.place(cut([(0.2, -3.2), (1.7, -4.4), (1.7, -7.0), (0.2, -6.2)], 0.25), np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]))
    return M.join(M.strut((0, 0, -7.0), (0, 0, 5.2), 0.6, sides=3), cut([(0, 8.4), (1.5, 5.0), (0.3, 5.6), (-0.3, 5.6), (-1.5, 5.0)], 0.6), *(fletch(k * math.tau / 3) for k in range(3)))


def quill():
    """A goose quill cut for writing, nib first."""
    vane = lambda s, q: [q * (0.55 + 1.5 * math.sin(math.pi * min(1, s * 0.92 + 0.08)) ** 0.7) + 0.9 * s * s, 0.3 * abs(q), 0.4 - 8.0 * s]
    return M.join(outward(M.sheet(vane, (0, 0.35, 0.7, 1), (-1, 0, 1), 0.2)), M.tube([(0, 0, 6.6), (0, 0, 1.0), (0.2, 0, -3.4), (0.9, 0, -7.4)], 0.5, 0.5, sides=3, taper=lambda s: 0.35 + 1.1 * min(1, 5 * s) * (1 - 0.6 * s)))


def popcorn():
    """A piece of popcorn."""
    v = np.array([(1.6, 0.5, 1.6), (-1.5, 0.8, 1.0), (0.2, -1.4, 0.2)])
    return M.join(*(M.place(outward(M.skin([M.loop(4, w, turn=0.4) + np.array([0, 0, z]) for z, w in ((-0.95, 0.35), (0.0, 1.05), (0.95, 0.35))])), at=p, scale=k) for p, k in zip(v, (2.2, 2.0, 2.4))), turned([(-4.2, 0.4), (-2.9, 1.1)], 5))


def clover():
    """A clover with a leaf too many."""
    leaf4 = lambda a: M.place(cut([(0, 0.2), (1.75, 3.0), (0, 3.4), (-1.75, 3.0)], 0.35), np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]), at=(0, 0, 1.6))
    return M.join(*(leaf4(k * math.pi / 2 + math.pi / 4) for k in range(4)), M.tube([(0, 0, 1.5), (0.4, 0, -2.0), (-0.4, 0, -6.0)], 0.4, 0.4, sides=3))


def rose():
    """A rose on a short stem, a leaf to one side."""
    return M.join(turned([(0.2, 0.4), (1.6, 2.0), (3.6, 2.6), (4.9, 1.9)], 5), turned([(4.0, 1.2), (6.0, 1.1)], 5), M.strut((0, 0, 0.8), (0.3, 0, -6.2), 0.5, sides=3), cut([(0.2, -2.0), (2.6, -1.2), (3.6, -2.6), (1.8, -3.6)], 0.3))


def shuttlecock():
    """A shuttlecock, cork first."""
    fin = lambda a: M.place(cut([(0.7, 2.4), (1.1, 2.6), (3.6, -4.8), (1.9, -4.8)], 0.3), np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]))
    return M.join(turned([(2.2, 1.35), (3.8, 1.35), (5.0, 0.6)], 5), *(fin(k * math.tau / 3.0) for k in range(3)))


def carrot():
    """A carrot, point first, its top still on."""
    return M.join(turned([(-2.4, 1.0), (-1.6, 1.9), (2.0, 1.2), (6.6, 0.08)], 6), *(M.spike((0, 0, -2.2), (2.0 * math.cos(a), 2.0 * math.sin(a), -6.6), 0.55, 3) for a in (0.3, 2.0, 3.6, 5.1)))


def lantern():
    """A lantern swinging on its handle."""
    return M.join(turned([(-3.2, 2.0), (-2.4, 2.3)], 4), turned([(2.0, 2.3), (3.6, 0.7)], 4), *(M.strut((1.8 * math.cos(a), 1.8 * math.sin(a), -2.6), (1.8 * math.cos(a), 1.8 * math.sin(a), 2.4), 0.45, sides=3) for a in np.arange(3) * math.tau / 3), M.spike((0, 0, -2.2), (0, 0, 1.4), 0.9, 4, shoulder=0.35), cut([(-1.1, 3.2), (0, 5.6), (1.1, 3.2), (0, 4.6)], 0.4))


def firefly():
    """A firefly with its lamp lit behind it."""
    wing = lambda e: cut([(e * 0.4, 2.0), (e * 3.6, 0.8), (e * 3.8, -1.4), (e * 1.2, -1.0)], 0.25) + np.array([0, 0.9, 0])
    return M.join(turned([(-1.0, 1.1), (1.8, 1.2), (3.4, 0.7), (4.4, 0.2)], 4), turned([(-4.8, 0.5), (-3.2, 1.7), (-1.4, 1.2)], 4), wing(1), wing(-1))


def ticket():
    """A ticket with its corner clipped."""
    return M.join(cut([(-2.3, 5.0), (1.3, 5.0), (2.3, 3.9), (2.3, -5.0), (-2.3, -5.0)], 0.4), *(cut([(-1.5, z + 0.35), (1.5, z + 0.35), (1.5, z - 0.35), (-1.5, z - 0.35)], 0.9) for z in (1.9, -1.0)), cut([(0.9 * math.cos(a), -3.2 + 0.9 * math.sin(a)) for a in np.arange(4) * math.tau / 4], 1.0))


SHARDS = {"Splinter": splinter, "Leaf": leaf, "Samara": samara, "Pappus": pappus, "Snowflake": snowflake, "Grain": grain,
          "Spore": spore, "Barb": barb, "Helix": helix, "Ring": ring, "Petal": petal, "Feather": feather, "Minnow": minnow,
          "Drop": drop, "Ash": ash, "Burr": burr,
          "Confetti": confetti, "Dart": dart, "Star": star, "Note": note, "Button": button, "Whelk": whelk, "Bee": bee, "Spark": spark,
          "Bubbles": bubbles, "Rain": rain, "Jelly": jelly, "Tadpole": tadpole, "Rod": rod, "Gull": gull, "Butterfly": butterfly,
          "Key": key, "Coin": coin, "Spoon": spoon, "Bolt": bolt, "Boat": boat,
          "Diatom": diatom, "Needles": needles, "Krill": krill, "Salt": salt, "Sherd": sherd, "Bone": bone, "Shaving": shaving,
          "Copepod": copepod, "Acorn": acorn, "Sprig": sprig,
          "Fly": fly, "Eggshell": eggshell, "Tooth": tooth, "Fishbone": fishbone, "Toadcap": toadcap, "Ladybird": ladybird, "Dragonfly": dragonfly, "Trio": trio, "Umbrella": umbrella, "Envelope": envelope, "Balloon": balloon, "Teacup": teacup, "Paw": paw, "Scallop": scallop,
          "Duckling": duckling, "Gingerbread": gingerbread, "Mitten": mitten, "Brick": brick, "Pawn": pawn, "Cherries": cherries, "Pip": pip, "Amphora": amphora, "Candle": candle, "Seahorse": seahorse, "Sock": sock, "Emmet": emmet, "Tumbleweed": tumbler, "Pumpkin": pumpkin, "Snowman": snowman,
          "Moth": moth, "Ghost": ghost, "Bulb": bulb, "Froglet": froglet, "Cog": cog, "Chilli": chilli, "Die": die, "Phage": phage, "Antibody": antibody, "Corpuscle": corpuscle,
          "Skyrocket": skyrocket, "Pencil": pencil, "Mouse": mouse, "Bat": bat,
          "Peg": peg, "Nail": nail, "Fishhook": fishhook, "Shoe": shoe, "Cork": cork, "Arrow": arrow, "Quill": quill, "Popcorn": popcorn, "Clover": clover, "Rose": rose, "Shuttlecock": shuttlecock, "Carrot": carrot, "Lantern": lantern, "Firefly": firefly, "Ticket": ticket, **TR.MOTES, **CU.MOTES, **FL.MOTES, **WA.MOTES, **SU.MOTES, **PW.MOTES, **PB.MOTES, **OF.MOTES, **LC.MOTES, **SO.MOTES, **TN.MOTES, **OH.MOTES}

# A mote faces the crystal, and so does the pilot. Drawn front along +z and left alone, a fish shows its tail and a coin its
# edge, so each is posed for somebody looking past it at the core (`cell_parts.py`'s own look is from the side: do not judge there).
# Stood on end and turned a little, like a sign: whatever has a top.
STAND = """Star Button Coin Sprig Toadcap Umbrella Envelope Balloon Paw Scallop Gingerbread Mitten Pawn Cherries Amphora Candle Seahorse Pumpkin Snowman Ghost
Froglet Cog Antibody Corpuscle Skyrocket Pencil Peg Cork Clover Rose Lantern Ticket Lifebelt Bowler Crown Spanner Mallet Match Ammonite Barley Toast Apple
Heart Thunderbolt Specs Bottle Sandglass Fork Book Suitcase Doughnut Icecream Strawberry Pinecone Scissors Reel Sword Shield Scroll Flask Cactus Ladder Peapod Tulip
Holly Kite Rocket Satellite Wineglass Skillet Axe Shovel Jigsaw Violin Skull Parachute Daisy Pear Cupcake Saw Paintbrush Drum Crescent Astronaut Key Spoon Sock Bucket
Trilobite Ladybird Beetle Spider Crab Gecko Lobster Emmet Hatchling Scorpion Diatom Jelly Rod Chilli Nest Lilypad""".split()
# The same, the other way up: these were drawn point first or mouth first.
TOPPLE = "Teacup Bulb Carrot Icicle Bauble Handbell Nail Screw Anchor Acorn Eggshell Tooth Phage Shuttlecock Fishhook Shoe Magnet Bolt Drop Note Quill Welly".split()
# Turned to show its side: whatever goes along the ground, or through water.
ABEAM = """Minnow Krill Tadpole Duckling Mouse Snail Caterpillar Locomotive Telescope Papercrane Shark Octopus Squid Penguin Viper Hedgehog Rabbit Sledge Broomstick
Boat Arrow Bone Copepod Banana Bugle Comet Cheese Whelk Chair""".split()
# On edge and turned: drawn lying flat, but known from the side.
EDGE = "Fishbone Iceskate".split()
# Climbing and turned, so that both wings are seen: whatever flies.
SOAR = "Swallow Bat Moth Manta Owl Butterfly Gull Dragonfly Bee Fly Firefly Dart".split()
# Come down any way it likes: whatever was blown off something.
FALL = "Leaf Petal Feather Samara Ash Splinter Sherd Needles Shaving Pip Barb Helix".split()


def pitched(s, degrees):
    """The front lifted by this many degrees; 90 stands it on end."""
    c, n = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return s @ np.array([[1.0, 0, 0], [0, c, -n], [0, n, c]])


def rolled(s, degrees):
    """Leaning over sideways, as a flat thing hangs crooked."""
    c, n = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return s @ np.array([[c, n, 0], [-n, c, 0], [0, 0, 1.0]])


POSES = {"stand": lambda s: SU.facing(s), "topple": lambda s: SU.abeam(pitched(s, -90), TURN / 12), "abeam": lambda s: SU.abeam(s), "edge": lambda s: SU.abeam(rolled(s, -90)),
         "soar": lambda s: rolled(SU.abeam(pitched(s, 52), TURN / 14), 12), "fall": lambda s: rolled(SU.abeam(pitched(s, 68), TURN / 12), 38)}


def posed(draw, how):
    return lambda: POSES[how](draw())


SHARDS.update({n: posed(SHARDS[n], how) for how, names in (("stand", STAND), ("topple", TOPPLE), ("abeam", ABEAM), ("edge", EDGE), ("soar", SOAR), ("fall", FALL)) for n in names})
assert len(STAND + TOPPLE + ABEAM + EDGE + SOAR + FALL) == len(set(STAND + TOPPLE + ABEAM + EDGE + SOAR + FALL)), "a mote is posed twice"


def mesh(name):
    return SHARDS[name]() * SIZE / FAR


# ── how they are strewn: the twin of CytoplasmLayout.Density in the game ──────────────────────

# Two motes in one field: (the first, the second, one in how many is the second). SnowChanger draws the second in the first
# one's material, so both take a cell's tint. The second is the rarer and the one looked for: keep it the more knowable shape.
PAIRS = {"Orchard": ("Petal", "Bee", 6), "Oakfall": ("Leaf", "Acorn", 5), "Pinewood": ("Snowflake", "Needles", 3),
         "Seafront": ("Rain", "Gull", 7), "Puddle": ("Drop", "Boat", 6), "Pond": ("Bubbles", "Tadpole", 3), "Cinders": ("Ash", "Spark", 4),
         "Wreck": ("Sherd", "Coin", 4), "Workbench": ("Shaving", "Bolt", 4), "Kitchen": ("Salt", "Spoon", 4),
         "Meadow": ("Pappus", "Butterfly", 6), "Plankton": ("Diatom", "Copepod", 3), "Swarm": ("Krill", "Jelly", 6),
         "Birdsong": ("Feather", "Note", 3), "Midnight": ("Grain", "Star", 6), "Dig": ("Grain", "Bone", 6), "Understorey": ("Spore", "Sprig", 3),
         "Culture": ("Helix", "Rod", 2), "Reef": ("Bubbles", "Minnow", 2), "Pockets": ("Button", "Key", 3), "Parade": ("Confetti", "Dart", 4),
         "Tideline": ("Ring", "Whelk", 3), "Hedgerow": ("Burr", "Samara", 3), "Cavern": ("Splinter", "Drop", 3),
         "Cobweb": ("Pappus", "Fly", 4), "Hatchery": ("Feather", "Eggshell", 3), "Feeding": ("Fishbone", "Tooth", 3), "Quayside": ("Rain", "Fishbone", 6),
         "Toadwood": ("Spore", "Toadcap", 4), "Lawn": ("Sprig", "Ladybird", 5), "Reedbed": ("Drop", "Dragonfly", 5), "Solution": ("Bubbles", "Trio", 2),
         "Downpour": ("Rain", "Umbrella", 7), "Mailroom": ("Confetti", "Envelope", 3), "Fairground": ("Confetti", "Balloon", 5), "Teatime": ("Petal", "Teacup", 5),
         "Tracks": ("Grain", "Paw", 4), "Seabed": ("Grain", "Scallop", 4),
         "Bathtime": ("Bubbles", "Duckling", 4), "Bakery": ("Salt", "Gingerbread", 4), "Snowday": ("Snowflake", "Mitten", 6), "Playroom": ("Confetti", "Brick", 3), "Endgame": ("Coin", "Pawn", 3), "Cordial": ("Drop", "Cherries", 3), "Harvest": ("Leaf", "Pumpkin", 5), "Slicing": ("Drop", "Pip", 2), "Tomb": ("Sherd", "Amphora", 4), "Vespers": ("Ash", "Candle", 5), "Eelgrass": ("Bubbles", "Seahorse", 5), "Laundry": ("Bubbles", "Sock", 4), "Foragers": ("Leaf", "Emmet", 2), "Drought": ("Grain", "Tumbleweed", 5), "Snowmen": ("Snowflake", "Snowman", 6),
         "Lamplight": ("Grain", "Moth", 4), "Haunting": ("Ash", "Ghost", 5), "Filament": ("Spark", "Bulb", 4), "Croaking": ("Rain", "Froglet", 4), "Horology": ("Shaving", "Cog", 3), "Spice": ("Salt", "Chilli", 4), "Wager": ("Coin", "Die", 3),
         "Infection": ("Rod", "Phage", 3), "Immunity": ("Drop", "Antibody", 2), "Bloodstream": ("Drop", "Corpuscle", 2), "Fireworks": ("Spark", "Skyrocket", 5), "Schoolroom": ("Shaving", "Pencil", 4), "Crumbs": ("Grain", "Mouse", 5), "Roost": ("Splinter", "Bat", 4),
         "Linen": ("Petal", "Peg", 4), "Joinery": ("Shaving", "Nail", 3), "Angling": ("Drop", "Fishhook", 4), "Farriery": ("Spark", "Shoe", 4), "Uncorked": ("Bubbles", "Cork", 4), "Volley": ("Splinter", "Arrow", 3), "Scriptorium": ("Grain", "Quill", 4), "Matinee": ("Salt", "Popcorn", 3), "Luck": ("Sprig", "Clover", 4), "Valentine": ("Petal", "Rose", 4), "Rally": ("Feather", "Shuttlecock", 3), "Kitchengarden": ("Grain", "Carrot", 4), "Procession": ("Spark", "Lantern", 5), "Glowflies": ("Spore", "Firefly", 3), "Fare": ("Confetti", "Ticket", 3), **TR.PAIRS, **CU.PAIRS, **FL.PAIRS, **WA.PAIRS, **SU.PAIRS, **PW.PAIRS, **PB.PAIRS, **OF.PAIRS, **LC.PAIRS, **SO.PAIRS, **TN.PAIRS, **OH.PAIRS}

LAYOUTS = {"even": 0, "streams": 1, "layers": 2, "clumps": 3, "rings": 4, "rays": 5, "braid": 6, "whorl": 7,
           "disc": 8, "globes": 9, "funnel": 10, "pillars": 11, "knot": 12, "twine": 13, "fountain": 14, "arches": 15,
           "hourglass": 16, "swell": 17, "beads": 18, **{name: 19 + i for i, name in enumerate(figures.FIGURES)}}
WORN_ONLY = ("disc", "globes", "funnel", "pillars", "knot", "twine", "fountain", "arches", "hourglass", "swell", "beads", *figures.FIGURES)   # a prefab is written only for the motes some cell strews so: every mote every way is a thousand files
FIGURES = ("rings", "rays", "braid", "whorl", *WORN_ONLY)         # these draw one figure, which a haze between would hide
KEEP = 0.04                                          # the share of the empty places that still gets motes
KEEP_FIGURE = 0.025
TRIES = 20
TRIES_FIGURE = 48
SIZE_FIGURE = 1.8                                    # and need larger motes, or the figure is lost at a cell's distances
HOOPS = ((0.4319, 0.8639, 0.2592, 0.56), (-0.8536, 0.2988, 0.4268, 0.72), (0.2261, -0.3618, 0.9044, 0.88))
GLOBES = ((0.52, 0.18, -0.35, 0.30), (-0.45, 0.42, 0.25, 0.34), (0.05, -0.62, 0.22, 0.27), (-0.38, -0.30, -0.52, 0.25),
          (0.28, 0.50, 0.55, 0.22), (0.15, 0.55, -0.62, 0.17), (0.62, -0.38, 0.42, 0.19), (-0.72, -0.25, 0.42, 0.16))
AXIS, ACROSS_A, ACROSS_B = (0.379, 0.7581, 0.5307), (0.8945, -0.4472, 0.0), (0.2373, 0.4747, -0.8476)


def density(layout, p):
    """How likely a mote is to stay at p (n, 3), in membrane radii."""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    if layout == "streams":                          # strands: where two slow waves are both still
        a = np.sin(4.1 * x + 1.7 * np.sin(2.3 * y + 0.4)) + np.sin(3.3 * z + 1.9 * np.sin(1.9 * x + 2.0))
        b = np.sin(3.7 * y + 1.6 * np.sin(2.1 * z + 1.1)) + np.sin(2.9 * x + 1.8 * np.sin(2.6 * y + 0.7))
        d = np.exp(-(a * a + b * b) * 6)
    elif layout == "layers":                         # shells within shells, each one rolling
        r = np.sqrt(x * x + y * y + z * z)
        w = r + 0.05 * (np.sin(5.3 * x + 1) + np.sin(4.7 * y + 2) + np.sin(5.9 * z))
        d = np.exp(-(np.sin(w * 11.0) ** 2) * 14)
    elif layout == "clumps":
        c = np.sin(7.1 * x + 1.3 * np.sin(3 * y)) * np.sin(6.3 * y + 1.3 * np.sin(3 * z)) * np.sin(6.9 * z + 1.3 * np.sin(3 * x))
        d = np.clip((c - 0.35) / 0.35, 0, 1) ** 2
    elif layout == "rings":                          # three great hoops, each leaning its own way
        d = np.zeros(len(p))
        for hx, hy, hz, r in HOOPS:
            h = hx * x + hy * y + hz * z
            off = np.sqrt(np.maximum((p * p).sum(1) - h * h, 0)) - r
            d = np.maximum(d, np.exp(-(h * h * 420 + off * off * 260)))
    elif layout == "rays":                           # beams from the core out to the wall
        u, v, w = (p / (np.linalg.norm(p, axis=1, keepdims=True) + 1e-6)).T
        c = np.sin(6.1 * u + 1.1 * np.sin(4 * v)) * np.sin(5.7 * v + 1.3 * np.sin(3.7 * w)) * np.sin(6.5 * w + 1.2 * np.sin(4.3 * u))
        d = np.clip((np.abs(c) - 0.3) / 0.35, 0, 1) ** 2
    elif layout in ("braid", "whorl"):
        h, a, b = p @ AXIS, p @ ACROSS_A, p @ ACROSS_B
        r = np.hypot(a, b)
        if layout == "braid":                        # one great ring plaited from three strands
            tube = np.hypot(r - 0.62, h) - 0.24
            strand = np.cos(3 * np.arctan2(h, r - 0.62) - 7 * np.arctan2(b, a))
            d = np.clip((strand - 0.1) / 0.6, 0, 1) * np.exp(-tube ** 2 * 160)
        else:                                        # two arms winding out, like a galaxy's
            d = np.clip((np.cos(2 * np.arctan2(b, a) - 10 * r) - 0.2) / 0.6, 0, 1) ** 2 * np.exp(-h * h * 9)
    elif layout == "globes":                         # eight hollow balls of motes, no two the same size
        d = np.zeros(len(p))
        for gx, gy, gz, g in GLOBES:
            off = np.sqrt((x - gx) ** 2 + (y - gy) ** 2 + (z - gz) ** 2) - g
            d = np.maximum(d, np.exp(-off * off * 2200))
    elif layout in ("disc", "funnel", "pillars"):
        h, a, b = p @ AXIS, p @ ACROSS_A, p @ ACROSS_B
        r = np.hypot(a, b)
        if layout == "disc":                         # a flat ring round the core, with gaps in it, like a planet's
            gaps = np.clip((np.cos(34 * r + 2.2 * np.sin(9 * r)) + 0.35) / 0.6, 0, 1)
            d = gaps * np.exp(-h * h * 160) * np.clip((r - 0.30) / 0.05, 0, 1)
        elif layout == "funnel":                     # three ribbons winding up a throat that opens
            wide = (h + 0.9) / 1.8
            off = r - 0.10 - 0.62 * wide * wide
            d = np.exp(-off * off * 260) * np.clip((np.cos(3 * np.arctan2(b, a) - 13 * h) + 0.25) / 0.8, 0, 1)
        else:                                        # a wood of columns, all one way
            c = np.sin(9.5 * a + 1.2 * np.sin(4 * b)) * np.sin(9.1 * b + 1.2 * np.sin(4.4 * a))
            d = np.clip((np.abs(c) - 0.62) / 0.25, 0, 1) ** 2
    elif layout in ("knot", "twine", "fountain", "arches", "hourglass", "swell", "beads"):       # hard edges: a soft one is lost in the haze
        h, a, b = p @ AXIS, p @ ACROSS_A, p @ ACROSS_B
        r, turn = np.hypot(a, b), np.arctan2(b, a)
        if layout == "knot":                         # one fat rope tied in a trefoil round the core
            d = np.zeros(len(p))
            for k in (0, 1):
                f = 1.5 * turn + math.pi * k
                q = (r - 0.56 - 0.28 * np.cos(f)) ** 2 + (h - 0.28 * np.sin(f)) ** 2
                d = np.maximum(d, np.clip((0.0121 - q) / 0.004, 0, 1))
        elif layout == "twine":                      # two ropes winding round each other from wall to wall
            c, s = 0.42 * np.cos(4.2 * h), 0.42 * np.sin(4.2 * h)
            q = np.minimum((a - c) ** 2 + (b - s) ** 2, (a + c) ** 2 + (b + s) ** 2)
            d = np.clip((0.0169 - q) / 0.005, 0, 1)
        elif layout == "fountain":                   # six jets rising together and falling away on every side
            off = turn - np.round(turn / (math.pi / 3)) * (math.pi / 3)
            side, out = r * np.sin(off), r * np.cos(off)
            slope = 13.2 * (out - 0.36)
            rise = h - 0.62 + 6.6 * (out - 0.36) ** 2
            d = np.clip((0.011 - rise * rise / (1 + slope * slope) - side * side) / 0.004, 0, 1)
        elif layout == "arches":                     # four bows one inside another, like a rainbow's
            s = np.sqrt(a * a + (h + 0.55) ** 2) - 0.45
            off = s - 0.24 * np.clip(np.round(s / 0.24), 0, 3)
            d = np.where(h > -0.6, np.clip((0.003025 - off * off - 0.15125 * b * b) / 0.0015, 0, 1), 0)
        elif layout == "hourglass":                  # two cones of rings, meeting at the core
            off = (r - 0.10 - 0.72 * np.abs(h)) / 1.23
            d = np.clip((0.0030 - off * off) / 0.0012, 0, 1) * np.clip((np.cos(26 * h) + 0.5) / 0.6, 0, 1)
        elif layout == "swell":                      # sheets lying one over another, all rolling like a sea
            w = h + 0.07 * np.sin(6 * a + 1.4 * np.sin(2 * b)) + 0.04 * np.sin(5 * b)
            d = np.exp(-(np.sin(9 * w) ** 2) * 16)
        else:                                        # ten balls on a string round the core, a large and a small by turns
            n = np.round(turn / (math.pi / 5))
            off = turn - n * (math.pi / 5)
            q = np.sqrt((r * np.cos(off) - 0.66) ** 2 + (r * np.sin(off)) ** 2 + h * h)
            d = np.clip((0.10 + 0.07 * (np.abs(n) % 2) - q) / 0.02, 0, 1)
    elif layout in figures.FIGURES:
        d = figures.inside(layout, p, AXIS, ACROSS_A, ACROSS_B).astype(float)
    else:
        return np.ones(len(p))
    keep = KEEP_FIGURE if layout in FIGURES else KEEP
    return keep + (1 - keep) * d


def field(layout, count, seed=1, radius=1200.0):
    rng = np.random.default_rng(seed)
    out = np.zeros((count, 3))
    open_ = np.arange(count)
    for _ in range(TRIES_FIGURE if layout in FIGURES else TRIES):
        v = rng.normal(size=(len(open_), 3))
        q = v / np.linalg.norm(v, axis=1, keepdims=True) * rng.random((len(open_), 1)) ** (1 / 3)
        out[open_] = q
        open_ = open_[rng.random(len(open_)) >= density(layout, q)]
        if not len(open_):
            break
    return out * radius


def laid(name, layout="even", crystal=(0, 0, 0), spacing=120, radius=1200.0):
    """Every mote's triangles in a cell, by the game's shard law."""
    count = int(round(4 / 3 * math.pi * radius ** 3 / spacing ** 3))
    p = field(layout, count, radius=radius)
    to = np.asarray(crystal, float) - p
    n = np.linalg.norm(to, axis=1)
    d = np.clip(n / radius, 0, 1)
    z = to / np.maximum(n, 1e-6)[:, None]
    up = np.where(np.abs(z[:, 1:2]) < 0.999, [[0.0, 1, 0]], [[1.0, 0, 0]])
    x = np.cross(up, z)
    x /= np.linalg.norm(x, axis=1, keepdims=True)
    F = np.stack([x, np.cross(z, x), z], 2)
    xy = d * 10 / 3 + 0.25
    size = np.column_stack([xy, xy, d * 10 + 0.25 + xy]) * (SIZE_FIGURE if layout in FIGURES else 1)
    first, second, every = PAIRS.get(name, (name, None, 0))
    other = np.arange(count) % every == every - 1 if second else np.zeros(count, bool)       # CytoplasmKinds.IsCompanion
    stand = lambda mote, at: (np.einsum("nij,tcj,nj->ntci", F[at], mesh(mote), size[at]) + p[at][:, None, None]).reshape(-1, 3, 3)
    return np.concatenate([stand(first, ~other)] + ([stand(second, other)] if second else []))
