"""More walls drawn as crowds of one thing with a name, for cells whose own prisms hide the middle, where the wall is most of
what tells one from another. Drawn and returned as in crowds.py: quiet, open, thin bars; seven of them move."""
from __future__ import annotations

import math

import numpy as np

import world as W
from . import mesh as M
from .crowds import IN, lying, smoothed, spread
from .membranes import RADIUS, STILL, seated
from .moving_walls import TAU, about, bar, level, outline, ring, row, same
from .walls import upright


def bamboo():
    """Clumps of bamboo, every cane jointed, with a spray of leaves at some of the joints."""
    s = []
    for i, (x, lo, hi, lean, w) in enumerate(((-74, -104, 118, -10, 9), (-40, -118, 86, -4, 11), (-6, -110, 138, 3, 10), (30, -122, 100, 8, 12), (68, -100, 60, 16, 8))):
        at = lambda t: (x + lean * t * t, lo + (hi - lo) * t)
        ts = np.linspace(0, 1, 6 + i % 2)
        for t0, t1 in zip(ts[:-1], ts[1:]):
            (x0, y0), (x1, y1) = at(t0 + 0.012), at(t1 - 0.012)
            s += [bar((x0 - w * 0.62, y0), (x1 - w * 0.62, y1), w=2.6), bar((x0 + w * 0.62, y0), (x1 + w * 0.62, y1), w=2.6), bar((x1 - w, y1 + 1.5), (x1 + w, y1 + 1.5), w=3.6)]
        for t, e in ((ts[-2], 1), (ts[-1], -1), (ts[-3], -1 if i % 2 else 1)):
            q = np.array(at(t))
            s += [M.spike((*q, 0), (*(q + k * np.array([e * math.cos(a), math.sin(a)])), 0), 7, 4, shoulder=0.4) for a, k in ((0.35, 34), (-0.35, 38), (-0.95, 30))]
    d, rng = spread(150, 601, -0.15, 0.25, 0.7)
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(1.0, 1.55, len(d))), STILL(len(d))


def pines():
    """The edge of a pine wood all round, three trees deep, drawn as a woodcutter would draw it."""
    def tree(x, foot, h, w):
        s, n = [bar((x, foot), (x, foot + 0.16 * h), w=6)], 4
        for k in range(n):
            y, r, t = foot + h * (0.14 + 0.19 * k), w * (1 - 0.21 * k), foot + h * (0.42 + 0.195 * k)
            s.append(outline([(x, t), (x + r * 0.55, y + (t - y) * 0.32), (x + r, y), (x + r * 0.45, y + 5), (x, y - 2), (x - r * 0.45, y + 5), (x - r, y), (x - r * 0.55, y + (t - y) * 0.32)], 4.0))
        return s
    piece = M.join(*tree(-46, -84, 150, 40), *tree(8, -96, 204, 50), *tree(64, -80, 126, 34))
    rng = np.random.default_rng(603)
    d, size = [], []
    for p in M.relaxed(44, 603, rounds=24, jitter=0.5):
        r = row(p, upright(p), int(rng.integers(3, 6)), 0.125)
        d.append(r)
        size += list(rng.uniform(0.8, 1.15, len(r)))
    d = np.concatenate(d)
    return piece, d * RADIUS, level(d), same(size), STILL(len(d))


def owls():
    """Owls on their branches, every one putting its head on one side and then on the other to see you better."""
    s = [outline(smoothed([(0, -62), (-26, -46), (-38, -10), (-37, 24), (-41, 58), (-24, 48), (0, 46), (24, 48), (41, 58), (37, 24), (38, -10), (26, -46)], 2), 4.8), M.spike((0, 26, 0), (0, 6, -10), 9, 4, shoulder=0.3)]
    for e in (-1, 1):
        s += [ring(16, 4.2, 14, at=(e * 18, 28)), ring(7, 5.0, 8, at=(e * 18, 28)), bar((e * 33, 8), (e * 23, -18), (e * 27, -42), w=3.2), *(bar((e * 10 + x, -62), (e * 10 + x, -76), w=3.6) for x in (-5, 0, 5))]
    s += [bar((x - 6, y), (x, y - 6), (x + 6, y), w=2.8) for x, y in ((-9, -4), (9, -4), (0, -17), (-10, -30), (10, -30), (0, -43))]
    s += [bar((-86, -78), (-30, -70), (34, -73), (92, -64), w=6), bar((60, -68), (84, -88), w=4), bar((-56, -74), (-80, -58), w=4)]
    d, rng = spread(170, 605, -0.1, 0.25, 0.7)
    late, n = rng.uniform(0, TAU, len(d)), rng.integers(1, 3, len(d))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.9, 1.5, len(d))), lambda phase: about(IN, 0.42 * np.tanh(2.6 * np.sin(TAU * phase * n + late)))


def snails():
    """Snails on a wet wall, horns out, all going somewhere else, with the road each has made behind it."""
    t = np.linspace(0, 1, 34)
    a, r = 0.5 + 2.6 * TAU * t, 44 * (1 - t) ** 0.8 + 3
    s = [M.tube(np.column_stack([-4 + r * np.cos(a), 20 + r * np.sin(a), 0 * a]), 4.8, 4.8, up=IN, sides=3), *(bar((-4 + 43 * math.cos(b), 20 + 43 * math.sin(b)), (-4 + 31 * math.cos(b), 20 + 31 * math.sin(b)), w=2.6) for b in np.linspace(0.2, 3.4, 8))]
    s += [outline(smoothed([(-84, -30), (-40, -24), (24, -22), (46, -8), (58, 16), (74, 20), (82, 8), (74, -14), (52, -32), (0, -36), (-50, -35)], 2), 4.4), bar((66, 18), (72, 44), w=3), bar((74, 17), (90, 40), w=3), ring(4, 3.4, 6, at=(72, 48)), ring(4, 3.4, 6, at=(92, 43))]
    s += [bar((-92 - 26 * k, -32 + 3 * (k % 2)), (-108 - 26 * k, -32 + 3 * ((k + 1) % 2)), w=3) for k in range(4)]
    d, rng = spread(190, 607, -0.5, 0.35, 0.7)
    lean = np.array([upright(q) + 0.75 * rng.normal(size=3) for q in d])
    return M.join(*s), d * RADIUS, seated(d, lean), same(rng.uniform(0.75, 1.35, len(d))), STILL(len(d))


def hares():
    """Hares going flat out all the way round, ears back, and one in three sitting up to look."""
    run = [(-70, -6), (-58, 14), (-30, 26), (0, 20), (28, 26), (46, 36), (62, 32), (72, 18), (62, 10), (46, 8), (40, -8), (66, -34), (60, -40), (28, -16), (0, -8), (-24, -12), (-62, -40), (-96, -48), (-98, -42), (-68, -30), (-54, -14)]
    sit = [(-26, -46), (-34, -20), (-22, 8), (-10, 26), (-6, 42), (8, 50), (22, 44), (28, 34), (14, 26), (12, 4), (16, -30), (30, -44), (26, -50), (-10, -50)]
    piece = M.join(outline(smoothed(run, 2), 6.2), outline(smoothed([(42, 34), (18, 52), (-10, 56), (12, 42)], 2), 4.8), ring(3.6, 3, 6, at=(56, 24)), ring(6, 3.6, 7, at=(-76, 2)),
                   outline(smoothed([(150 + 1.25 * x, -14 + 1.25 * y) for x, y in sit], 2), 6.2), *(outline(smoothed([(150 + x, 46 + y) for x, y in ear], 2), 4.6) for ear in (((-2, 0), (-16, 38), (-8, 52), (4, 34), (6, 2)), ((8, 2), (10, 40), (20, 50), (22, 30), (14, 2)))), ring(3.6, 3, 6, at=(168, 34))) - np.array([40, 0, 0])
    rng = np.random.default_rng(609)
    d = []
    for p in M.relaxed(25, 609, rounds=24, jitter=0.6):
        up = upright(p)
        for j in range(2):
            d.append(row(W.unit(p + up * 0.17 * j + 0.10 * j * np.cross(up, p)), up, int(rng.integers(2, 4)), 0.31))
    d = np.concatenate(d)
    return piece, d * RADIUS, level(d), same(rng.uniform(0.9, 1.25, len(d))), STILL(len(d))


def frogs():
    """Frogs seen from above, some sitting and some half way through a jump."""
    def frog(x, y, out):
        s = [outline(smoothed([(0, 50), (-15, 44), (-25, 26), (-25, 0), (-16, -26), (0, -34), (16, -26), (25, 0), (25, 26), (15, 44)], 2), 4.8), bar((-9, 28), (-7, -18), w=2.8), bar((9, 28), (7, -18), w=2.8)]
        for e in (-1, 1):
            s.append(ring(6.5, 4.2, 8, at=(e * 15, 37)))
            knee, heel, toe = ((e * 52, -6), (e * 26, -34), (e * 58, -50)) if not out else ((e * 34, -52), (e * 22, -84), (e * 34, -112))
            s += [bar((e * 16, -24), knee, heel, toe, w=5), *(bar(toe, (toe[0] + 17 * math.sin(e * 0.5 + b), toe[1] - 17 * math.cos(e * 0.5 + b)), w=3.4) for b in (-0.55, 0, 0.55))]
            hand = (e * 46, 44) if not out else (e * 34, 78)
            s += [bar((e * 23, 18), (e * 44, 18) if not out else (e * 40, 44), hand, w=4.4), *(bar(hand, (hand[0] + 13 * math.sin(e * 0.4 + b), hand[1] + 13 * math.cos(e * 0.4 + b)), w=3) for b in (-0.6, 0, 0.6))]
        return M.join(*s) + np.array([x, y, 0])
    d, rng = spread(150, 611, -0.15, 0.3, 0.7)
    return M.join(frog(-66, -14, False), frog(68, 20, True)), d * RADIUS, lying(d, rng), same(rng.uniform(0.7, 1.25, len(d))), STILL(len(d))


def bicycles():
    """Bicycles, hung up by nothing, every one with its bell on, rocking to and fro."""
    s = []
    for x in (-58, 58):
        s += [ring(40, 6.5, 20, at=(x, -20)), ring(5, 4, 6, at=(x, -20)), *(bar((x + 5 * math.cos(a), -20 + 5 * math.sin(a)), (x + 38 * math.cos(a), -20 + 38 * math.sin(a)), w=2.6) for a in np.arange(9) * TAU / 9)]
    s += [bar((-58, -20), (-24, 34), w=6.2), bar((-58, -20), (-8, -22), w=6.2), bar((-26, 46), (-8, -22), w=6.4), bar((-8, -22), (38, 30), w=6.6), bar((-24, 32), (37, 36), w=6.6), bar((58, -20), (36, 34), (32, 52), w=6.6),
          bar((32, 52), (46, 58), (56, 50), (50, 42), w=5.6), bar((-42, 48), (-28, 49), (-12, 45), w=8), ring(11, 3.8, 10, at=(-8, -22)), bar((-8, -22), (2, -40), (10, -40), w=3.8), bar((-8, -22), (-18, -4), (-10, -4), w=3.8), ring(5, 3.4, 7, at=(40, 64))]
    d, rng = spread(170, 613, -0.1, 0.3, 0.7)
    late = rng.uniform(0, TAU, len(d))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(1.25, 1.9, len(d))), lambda phase: about(IN, 0.16 * np.sin(TAU * phase * 2 + late))


def suits():
    """Hearts, clubs, diamonds and spades, the old patterns, turning over as cards do."""
    heart = [(0, -40), (-30, -8), (-38, 14), (-28, 32), (-10, 32), (0, 18), (10, 32), (28, 32), (38, 14), (30, -8)]
    stalk = [(-4, -14), (-6, -30), (-16, -42), (16, -42), (6, -30), (4, -14)]
    spade = [(0, 42), (-28, 10), (-38, -8), (-30, -24), (-12, -22), *stalk[1:5], (12, -22), (30, -24), (38, -8), (28, 10)]
    club = [ring(15, 5, 12, at=q) for q in ((0, 22), (-19, -6), (19, -6))] + [outline([(-3, -8), (-14, -40), (14, -40), (3, -8)], 4.4)]
    move = lambda pts, x, y: outline([(a + x, b + y) for a, b in pts], 5.2)
    piece = M.join(move(smoothed(heart, 2), -54, 54), move([(0, 44), (-30, 0), (0, -44), (30, 0)], 54, 54), move([(0, 26), (-17, 0), (0, -26), (17, 0)], 54, 54), move(spade, -54, -54), *(c + np.array([54, -54, 0]) for c in club), move([(0.5 * a, 0.5 * b) for a, b in smoothed(heart, 2)], -54, 56))
    d = M.relaxed(150, 615, rounds=26, jitter=0.45)
    rng = np.random.default_rng(615)
    late, way = rng.uniform(0, TAU, len(d)), rng.choice([-1.0, 1.0], len(d))
    return piece, d * RADIUS, level(d), same(rng.uniform(0.75, 1.15, len(d))), lambda phase: about((0, 1, 0), way * (0.95 * np.sin(TAU * phase + late)))


def keys():
    """The keys to everything, no two cut alike, hanging up and swinging a little."""
    def key(x, bow, teeth, long):
        s = [bar((x, 0), (x, -long), w=5.6), bar((x - 8, -9), (x + 8, -9), w=5)]
        if bow == 0:
            s += [ring(20, 5.2, 14, at=(x, 21)), ring(8, 3.6, 8, at=(x, 21))]
        elif bow == 1:
            s += [ring(12, 4.6, 10, at=(x + a, b)) for a, b in ((-13, 13), (13, 13), (0, 34))]
        else:
            s += [outline(smoothed([(x, 2), (x - 26, 20), (x - 18, 38), (x, 28), (x + 18, 38), (x + 26, 20)], 2), 5)]
        return s + [bar((x + 2, -long + 5 + 11 * j), (x + 2 + k, -long + 5 + 11 * j), w=6) for j, k in enumerate(teeth)]
    piece = M.join(*key(-58, 0, (24, 14, 24), 108), *key(0, 2, (18, 28), 82), *key(58, 1, (26, 26, 12), 122)) + np.array([0, 24, 0])
    d, rng = spread(200, 617, -0.1, 0.3, 0.6)
    late = d @ W.unit(np.array([0.7, 0.1, 0.6])) * 4
    return piece, d * RADIUS, level(d), same(rng.uniform(0.85, 1.4, len(d))), lambda phase: about(IN, 0.20 * np.sin(2 * TAU * phase - late))


def dinghies():
    """Small boats out on a Sunday, each with its own bit of water, leaning over and coming up again."""
    s = [outline(smoothed([(-62, -8), (-48, -32), (0, -40), (48, -32), (72, 2), (30, -8), (-20, -11)], 2), 6.4), bar((0, -10), (0, 112), w=4.4), outline(smoothed([(-7, -2), (-7, 104), (-34, 56), (-56, 8)], 3), 5.6), outline([(8, 0), (8, 92), (54, 6)], 5.6),
         *(bar((-8, y), (-8 - k, y - 6), w=2.4) for y, k in ((76, 14), (48, 28), (24, 38))), bar((0, 112), (18, 107), (0, 101), w=4.2)]
    for k, y in enumerate((-54, -68, -82)):
        n = 78 - 18 * k
        s.append(bar(*((x, y + 5 * math.sin(x / 9.5 + k)) for x in np.linspace(-n, n, 11 - 2 * k)), w=4.2))
    d, rng = spread(200, 619, -0.1, 0.25, 0.7)
    late = d @ W.unit(np.array([0.6, 0.5, -0.6])) * 5 + rng.uniform(-0.4, 0.4, len(d))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.8, 1.45, len(d))), lambda phase: about(IN, 0.23 * np.sin(2 * TAU * phase - late))


def chromosomes():
    """Chromosomes, laid out as they are for counting, each doubled and pinched in the middle and banded across."""
    s = []
    for e in (-1, 1):
        for f, top in ((1, 74), (-1, 96)):
            line = [(e * 5, f * 6), (e * 17, f * 0.34 * top), (e * 25, f * 0.72 * top), (e * 24, f * top)]
            s.append(outline(smoothed([(line[0][0] - 1, line[0][1]), (line[1][0] - 9, line[1][1]), (line[2][0] - 11, line[2][1]), (line[3][0] - 6, line[3][1] + f * 6), (line[3][0] + 7, line[3][1] + f * 5), (line[2][0] + 11, line[2][1]), (line[1][0] + 10, line[1][1]), (line[0][0] + 6, line[0][1])], 2), 4))
            s += [bar((x - 9, f * y), (x + 9, f * y - f * 2), w=w) for x, y, w in ((e * 18.5, 0.42 * top, 6), (e * 22, 0.58 * top, 3), (e * 25, 0.76 * top, 7), (e * 25, 0.92 * top, 3))]
    d, rng = spread(300, 621, -0.15, 0.3, 0.7)
    return M.join(ring(8, 5, 8), *s), d * RADIUS, lying(d, rng), np.column_stack([k := rng.uniform(0.8, 1.35, len(d)), k * rng.uniform(0.65, 1.2, len(d)), k]), STILL(len(d))


def neurons():
    """Nerve cells reaching for one another: a star of branches, and one long beaded arm."""
    rng = np.random.default_rng(623)
    s = [outline(smoothed([(16 * math.cos(a) * k, 16 * math.sin(a) * k) for a, k in zip(np.arange(8) * TAU / 8, (1.2, 0.8, 1.25, 0.85, 1.1, 0.8, 1.3, 0.85))], 2), 4.6), ring(5, 4, 7)]
    def branch(p, a, k, w, deep):
        q = p + k * np.array([math.cos(a), math.sin(a)])
        m = (p + q) / 2 + 0.12 * k * rng.normal() * np.array([-math.sin(a), math.cos(a)])
        s.append(bar(tuple(p), tuple(m), tuple(q), w=w))
        if deep:
            for e in (-1, 1):
                branch(q, a + e * rng.uniform(0.3, 0.62), k * rng.uniform(0.62, 0.8), w * 0.76, deep - 1)
    for a in (0.8, 1.75, 2.7, 3.6, 4.6):
        branch(18 * np.array([math.cos(a), math.sin(a)]), a, 34, 5, 2)
    x = np.linspace(18, 150, 7)
    y = 10 * np.sin(x / 30) - 6
    for i in range(6):
        c, h = np.array([(x[i] + x[i + 1]) / 2, (y[i] + y[i + 1]) / 2]), np.array([x[i + 1] - x[i], y[i + 1] - y[i]]) * 0.42
        s.append(outline([tuple(c - h), tuple(c - 0.5 * h + (0, 6)), tuple(c + 0.5 * h + (0, 6)), tuple(c + h), tuple(c + 0.5 * h - (0, 6)), tuple(c - 0.5 * h - (0, 6))], 3.4))
    s.append(bar(*zip(x, y), w=2.6))
    end = np.array([x[-1], y[-1]])
    for a in (-0.7, 0, 0.7):
        q = end + 24 * np.array([math.cos(a), math.sin(a)])
        s += [bar(tuple(end), tuple(q), w=3), ring(4, 3.4, 6, at=tuple(q))]
    d, rng = spread(230, 623, -0.25, 0.3, 0.6)
    return M.join(*s) - np.array([30, 0, 0]), d * RADIUS, lying(d, rng), same(rng.uniform(0.9, 1.5, len(d))), STILL(len(d))


def bottles():
    """Shelves of bottles, flasks and jars, stoppered, each filled to a different height."""
    def bottle(x, half, fill, cork):
        p = [(x - a, b) for a, b in half] + [(x + a, b) for a, b in half[::-1]]
        w = np.interp(fill, [b for _a, b in half], [a for a, _b in half])
        return [outline(p, 4.4), bar((x - w + 2, fill), (x + w - 2, fill), w=3.2), outline([(x - cork, half[-1][1] + 2), (x - cork - 2, half[-1][1] + 13), (x + cork + 2, half[-1][1] + 13), (x + cork, half[-1][1] + 2)], 3.6)]
    s = [bar((-128, -56), (128, -56), w=7), *(bar((x, -56), (x, -74), (x + e * 14, -58), w=4) for x, e in ((-100, 1), (100, -1)))]
    s += bottle(-98, [(20, -50), (21, 14), (14, 28), (7, 36), (7, 60)], -8, 6) + bottle(-48, [(24, -50), (30, -38), (22, -16), (8, 8), (7, 40)], -26, 6) + bottle(2, [(17, -50), (18, 40), (15, 48), (12, 52)], 16, 11)
    s += bottle(50, [(14, -50), (28, -40), (32, -22), (25, -4), (8, 8), (8, 28)], -14, 7) + bottle(98, [(15, -50), (15, 32), (6, 56), (6, 84)], 4, 5)
    rng = np.random.default_rng(625)
    d = np.concatenate([row(p, upright(p), int(rng.integers(1, 4)), 0.21) for p in M.relaxed(76, 625, rounds=30, jitter=0.4)])
    return M.join(*s), d * RADIUS, level(d), same(np.full(len(d), 1.05)), STILL(len(d))


def moons():
    """The moon's whole month in one row, over and over, with the old moon in the new one's arms."""
    s = []
    for k in range(7):
        x, r = (k - 3) * 56, 23
        f = math.cos(math.pi * (k + 0.55) / 7.1)                                     # where the edge of the light crosses the middle
        a = np.linspace(-math.pi / 2, math.pi / 2, 8)
        rim = [(x + r * math.cos(t), r * math.sin(t)) for t in a]
        s.append(outline(rim + [(x + r * f * math.cos(t), r * math.sin(t)) for t in a[::-1][1:-1]], 5.4))
        s += [M.strut((x + r * math.cos(t), r * math.sin(t), 0), (x + r * math.cos(t + 0.16), r * math.sin(t + 0.16), 0), 2.8, sides=4) for t in np.linspace(math.pi / 2 + 0.25, 1.5 * math.pi - 0.4, 6)]
    rng = np.random.default_rng(627)
    d = []
    for p in M.relaxed(18, 627, rounds=30, jitter=0.4):
        up = upright(p)
        for j in range(4):
            d.append(row(W.unit(p + up * (0.16 * j - 0.24) + 0.05 * (j % 2) * np.cross(up, p)), up, 2, 0.46))
    d = np.concatenate(d)
    d = d[rng.random(len(d)) > 0.12]
    return M.join(*s), d * RADIUS, level(d), same(np.full(len(d), 1.4)), STILL(len(d))


def spiders():
    """Spiders let down on their threads, some a long way, swinging a little and turning."""
    s = [bar((0, 0), (0, -96), w=2.6), outline(smoothed([(0, -92), (-15, -104), (-17, -122), (0, -136), (17, -122), (15, -104)], 2), 4.6), ring(9, 4.4, 9, at=(0, -147)), bar((0, -98), (0, -130), w=3), bar((-10, -112), (10, -112), w=2.8)]
    for e in (-1, 1):
        for y0, knee, foot in ((-140, (32, -112), (52, -134)), (-144, (40, -130), (62, -156)), (-148, (36, -158), (52, -186)), (-152, (22, -172), (28, -202))):
            s.append(bar((e * 8, y0), (e * knee[0], knee[1]), (e * foot[0], foot[1]), w=3.4))
    d, rng = spread(210, 629, -0.1, 0.35, 0.7)
    late, n = rng.uniform(0, TAU, len(d)), rng.integers(1, 4, len(d))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.7, 1.5, len(d))), lambda phase: about(IN, 0.16 * np.sin(TAU * phase * n + late)) + about((0, 1, 0), 0.5 * np.sin(TAU * phase + 2 * late))


COMPANY = {"Bamboo": bamboo, "Pines": pines, "Owls": owls, "Snails": snails, "Hares": hares, "Frogs": frogs, "Bicycles": bicycles, "Suits": suits, "Keys": keys, "Dinghies": dinghies,
           "Chromosomes": chromosomes, "Neurons": neurons, "Bottles": bottles, "Moons": moons, "Spiders": spiders}
