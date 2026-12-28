"""Walls of things people make and keep, with a few birds and plants: washing, chandeliers, fiddles, lit streets, swans. Drawn and
returned as in crowds.py: quiet, open, thin bars; ten of them move, each piece about its own middle."""
from __future__ import annotations

import math

import numpy as np

import world as W
from . import mesh as M
from .crowds import IN, lying, shifted, smoothed, spread
from .membranes import RADIUS, STILL, seated
from .moving_walls import TAU, about, bar, level, outline, ring, row, same
from .walls import upright


def mirrored(points):
    """A closed outline from its right half, top to bottom."""
    return points + [(-x, y) for x, y in points[::-1] if x]


def rows(n, seed, lo, hi, gap):
    """Level rows of lo to hi places, and which row each is in."""
    rng = np.random.default_rng(seed)
    d, whose = [], []
    for i, p in enumerate(M.relaxed(n, seed, rounds=26, jitter=0.4)):
        for q in row(p, upright(p), int(rng.integers(lo, hi + 1)), gap):
            if all(j == i or math.acos(min(1.0, q @ o)) > 1.02 * gap for o, j in zip(d, whose)):    # no row runs into another
                d.append(q)
                whose.append(i)
    return np.array(d), np.array(whose), rng


def washing():
    """Washing out on its lines: a shirt, a sheet, a pair of trousers and odd socks, all taken by the same wind."""
    peg = lambda x, y: bar((x, y - 7), (x, y + 8), w=4)
    s = [bar((-138, 34), (-70, 27), (0, 25), (70, 27), (138, 34), w=3.6)]
    s += [outline([(-122, 28), (-108, 24), (-94, 28), (-76, 4), (-88, -6), (-94, 2), (-94, -46), (-122, -46), (-122, 2), (-128, -6), (-140, 4)], 4.4), bar((-108, 22), (-108, -44), w=3), peg(-120, 31), peg(-96, 29)]
    s += [outline([(-62, 26), (6, 24), (4, -30), (-6, -52), (-22, -44), (-40, -54), (-60, -48)], 4.4), bar((-44, 14), (-46, -36), w=3), bar((-16, 14), (-14, -34), w=3), peg(-60, 28), peg(4, 26)]
    s += [outline([(22, 25), (62, 26), (68, -62), (50, -62), (43, -6), (34, -62), (16, -62)], 4.4), bar((22, 14), (62, 15), w=3), peg(24, 27), peg(60, 28)]
    for x, e, k in ((84, 1, 1.0), (112, 1, 0.8)):
        s += [outline([(x, 29), (x + 15 * k, 30), (x + 15 * k, 2), (x + 30 * k, -12), (x + 24 * k, -22), (x + 10 * k, -18), (x, -4)], 4), peg(x + 7 * k, 32)]
    d, _i, _rng = rows(46, 901, 1, 4, 0.29)
    late = d @ W.unit(np.array([0.7, 0.2, 0.6])) * 3
    return M.join(*s), d * RADIUS, level(d), same(np.full(len(d), 1.25)), lambda phase: about((1, 0, 0), 0.30 + 0.24 * np.sin(TAU * phase - late) + 0.10 * np.sin(3 * TAU * phase - 2 * late)) + about(IN, 0.03 * np.sin(2 * TAU * phase - late))


def starbursts():
    """Shells bursting in a night sky, each at another moment of it: some just open, some wide and starting to fall."""
    s = []
    for i in range(18):
        a = TAU * i / 18
        far, drop = (118, 30) if i % 2 else (82, 16)
        q = [(r * math.cos(a), r * math.sin(a) - drop * (r / far) ** 2.4) for r in np.linspace(26, far, 6)]
        s.append(M.tube([(*p, 0) for p in q], 4.4, 4.4, up=IN, sides=3, taper=lambda t: 0.45 + 0.8 * t))
        x, y = q[-1]
        s.append(outline([(x, y + 9), (x + 6, y), (x, y - 9), (x - 6, y)], 3.4))
    s.append(bar((0, -150), (6, -96), (3, -46), w=2.8))
    d, rng = spread(120, 903, -0.1, 0.3, 0.8)
    return M.join(*s), d * RADIUS, level(d), same(0.6 + 1.5 * rng.random(len(d)) ** 1.6), STILL(len(d))


def chandeliers():
    """Chandeliers down on their chains, two tiers of candles alight on each, one or two still swinging."""
    s = [ring(6, 3, 6, at=(0, 118 - 15 * k), squash=1.35) for k in range(4)]
    s += [outline(mirrored([(0, 64), (9, 52), (5, 34), (14, 14), (7, -8), (15, -28), (0, -48)]), 4), M.spike((0, -48, 0), (0, -66, 0), 8, 4, shoulder=0.4)]
    for reach, y, sag in ((46, 20, 18), (92, -14, 28)):
        for e in (-1, 1):
            for k in (1.0, 0.52):
                x = np.linspace(0, 1, 7)
                s.append(bar(*np.column_stack([e * k * reach * x, y - sag * np.sin(math.pi * x * 0.92)]), w=4.2))
                X = e * k * reach
                s += [bar((X - 8, y), (X + 8, y), w=4), bar((X, y), (X, y + 18), w=4.4), M.spike((X, y + 21, 0), (X, y + 38, 0), 8, 4, shoulder=0.35)]
        n = 5
        s += [bar((-reach + 2 * reach * j / n, y - 3), (-reach + 2 * reach * (j + 0.5) / n, y - 3 - 0.42 * sag), (-reach + 2 * reach * (j + 1) / n, y - 3), w=2.6) for j in range(n)]
    d, rng = spread(124, 905, -0.1, 0.3, 0.6)
    late = rng.uniform(0, TAU, len(d))
    much = 0.03 + 0.16 * rng.random(len(d)) ** 3
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(1.0, 1.7, len(d))), lambda phase: about(IN, much * np.sin(3 * TAU * phase + late)) + about((0, 1, 0), 0.4 * np.sin(TAU * phase + late))


def birdcages():
    """Birdcages hung up at every height, a bird on the perch in each, turning on their hooks."""
    dome = [(r, y) for r, y in ((0, 84), (20, 78), (38, 62), (47, 40), (48, 16))]
    s = [ring(10, 4, 9, at=(0, 98)), bar((-54, -56), (54, -56), w=7), bar((-49, 16), (49, 16), w=3.8), bar((-50, -48), (50, -48), w=3.4)]
    s += [bar(*[(k * r, y) for r, y in dome], (k * 48, -54), w=3.4 if abs(k) < 1 else 4.6) for k in (-1, -0.66, -0.3, 0.3, 0.66, 1)]
    s += [bar((-30, -22), (30, -22), w=4), outline(smoothed([(-13, -2), (-7, 11), (4, 12), (10, 2), (9, -10), (22, -34), (12, -30), (0, -20), (-9, -14)], 2), 4.2), M.spike((-12, 5, 0), (-25, 2, 0), 5, 4, shoulder=0.3)]
    d, rng = spread(150, 907, -0.05, 0.3, 0.7)
    late, n = rng.uniform(0, TAU, len(d)), rng.integers(1, 4, len(d))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.95, 1.6, len(d))), lambda phase: about((0, 1, 0), 0.75 * np.sin(TAU * phase + late)) + about(IN, 0.07 * np.sin(TAU * phase * n + 2 * late))


def hourglasses():
    """Hourglasses, every one running, and every one turned over just before its sand is out."""
    glass = [(0, 0)]
    half = [(34, 66), (36, 44), (27, 22), (5, 3), (5, -3), (27, -22), (36, -44), (34, -66)]
    s = [bar((-50, y), (50, y), w=8) for y in (74, -74)] + [bar((x, 72), (x, -72), w=4) for x in (-45, 45)]
    s += [bar(*[(e * x, y) for x, y in half], w=4) for e in (-1, 1)]
    s += [bar((-24, 18), (24, 18), w=3), bar((-12, 11), (12, 11), w=3), bar((0, 2), (0, -44), w=2.6), outline([(-32, -64), (32, -64), (14, -50), (0, -42), (-14, -50)], 3.6), bar((-18, -57), (18, -57), w=3)]
    d, rng = spread(170, 909, -0.05, 0.3, 0.7)
    late = rng.random(len(d))

    def turn(phase):
        t = np.mod(phase + late, 1.0) * 2
        half_turn = lambda x: np.clip((x - 0.80) / 0.20, 0, 1) ** 2 * (3 - 2 * np.clip((x - 0.80) / 0.20, 0, 1))
        return about(IN, math.pi * (np.floor(t) + half_turn(np.mod(t, 1.0))))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.7, 1.35, len(d))), turn


def fiddles():
    """Fiddles and their bows, hung in rows as a maker hangs them to dry."""
    body = mirrored([(0, 30), (16, 29), (29, 18), (29, 2), (19, -10), (18, -24), (31, -36), (37, -56), (27, -76), (0, -83)])
    s = [outline(smoothed(body, 2), 5), outline([(-4, 30), (4, 30), (4, 96), (-4, 96)], 3.4), outline([(-5, -12), (5, -12), (8, -66), (-8, -66)], 3), bar((-13, -34), (13, -34), w=4.4), ring(7, 3.8, 8, at=(3, 106))]
    s += [bar((e * 5, y), (e * 15, y + 2), w=3.4) for e, y in ((1, 98), (-1, 92), (1, 86), (-1, 80))]
    s += [bar((e * 17, -20), (e * 13, -28), (e * 16, -38), (e * 12, -46), w=3) for e in (-1, 1)]
    s += [bar((54, 92), (60, 10), (56, -82), w=3.6), bar((54, 92), (50, 84), (49, -74), (56, -78), w=2.6)]
    d, _i, _rng = rows(56, 911, 2, 5, 0.115)
    late = d @ W.unit(np.array([0.5, 0.3, 0.8])) * 6
    return M.join(*s), d * RADIUS, level(d), same(np.full(len(d), 1.2)), lambda phase: about(IN, 0.045 * np.sin(2 * TAU * phase - late))


def rungs():
    """Ladders put up against nothing, some of them two tied together, leaning every way a ladder leans."""
    s = [bar((-19, -170), (-16, 170), w=6), bar((19, -170), (16, 170), w=6), *(bar((-19, y), (19, y), w=4.4) for y in np.arange(-150, 160, 27))]
    d, rng = spread(150, 913, -0.1, 0.35, 0.8)
    lean = np.array([upright(q) + rng.normal() * 0.34 * np.cross(upright(q), q) for q in d])
    k = rng.uniform(0.75, 1.25, len(d))
    return M.join(*s), d * RADIUS, seated(d, lean), np.column_stack([k, k * rng.uniform(0.8, 1.7, len(d)), k]), STILL(len(d))


def casements():
    """The windows across the street, shutters back, a box of flowers under each, a cat in some."""
    s = [outline([(-34, -52), (34, -52), (34, 40), (24, 56), (0, 63), (-24, 56), (-34, 40)], 5.4), bar((0, 61), (0, -52), w=3.8), bar((-34, 20), (34, 20), w=3.8), bar((-34, -16), (34, -16), w=3.4)]
    for e in (-1, 1):
        s += [outline([(e * 42, -52), (e * 72, -58), (e * 72, 38), (e * 42, 44)], 4.4), *(bar((e * 46, y), (e * 68, y - 2), w=2.8) for y in (-36, -20, -4, 12, 28))]
        s += [bar((e * 34, 40), (e * 24, 22), (e * 34, -8), w=3)]
    s += [outline([(-42, -62), (42, -62), (36, -82), (-36, -82)], 4.2)]
    for x, h in ((-30, 0), (-15, 6), (0, 1), (16, 7), (31, 0)):
        s += [ring(6, 3.2, 6, at=(x, -48 + h)), bar((x, -61), (x, -54 + h), w=2.6)]
    d, _i, _rng = rows(52, 915, 1, 4, 0.18)
    return M.join(*s), d * RADIUS, level(d), same(np.full(len(d), 1.15)), STILL(len(d))


def gaslights():
    """A long street's lamps after dark, going away round every corner, moths and all."""
    s = [bar((0, -150), (0, 44), w=6.4), bar((-15, -150), (15, -150), w=8), bar((-9, -128), (9, -128), w=6), bar((-24, 26), (24, 26), w=4.4), bar((-9, 44), (9, 44), w=5)]
    s += [outline([(-14, 46), (14, 46), (23, 88), (-23, 88)], 4.2), outline([(-29, 90), (29, 90), (9, 110), (-9, 110)], 4.2), bar((0, 110), (0, 122), w=5), M.spike((0, 52, 0), (0, 80, 0), 10, 4, shoulder=0.35)]
    s += [bar((44 * math.cos(a), 68 + 44 * math.sin(a)), (62 * math.cos(a), 68 + 62 * math.sin(a)), w=3) for a in np.arange(9) * TAU / 9 + 0.2]
    rng = np.random.default_rng(917)
    d, size = [], []
    for p in M.relaxed(24, 917, rounds=26, jitter=0.5):         # each street's lamps get smaller as they go away
        q, x = p, W.unit(np.cross(upright(p), p)) * rng.choice([-1, 1])
        k = 1.75
        for _ in range(int(rng.integers(5, 9))):
            d.append(q)
            size.append(k)
            q = W.unit(q + x * 0.155 * k + upright(q) * 0.034 * k)
            k *= 0.76
    d = np.array(d)
    return M.join(*s), d * RADIUS, level(d), same(size), STILL(len(d))


def swans():
    """Swans on still water, each with the swan underneath it, rocking as they come."""
    swan = [(-70, 4), (-84, 26), (-62, 24), (-50, 38), (-34, 24), (-22, 36), (0, 20), (22, 10), (36, 22), (36, 46), (26, 64), (30, 84), (48, 90), (60, 80), (74, 72), (58, 70), (48, 74), (46, 62), (56, 44), (58, 18), (46, 2), (20, -4), (-40, -4)]
    s = [outline(smoothed(swan, 2), 4.8), bar((-46, 16), (-20, 20), (6, 8), w=3.2), bar((-34, 8), (-10, 10), (10, 2), w=3)]
    s += [outline([(x, -14 - 0.55 * (y + 4)) for x, y in swan], 2.6)]
    s += [bar((x0, y), (x1, y), w=3) for x0, x1, y in ((-116, -78, -8), (64, 110, -10), (-104, -64, -44), (-20, 22, -74), (72, 96, -32))]
    d, rng = spread(150, 919, -0.2, 0.3, 0.7)
    R = level(d)
    flip = rng.choice([-1.0, 1.0], len(d))
    late, n = rng.uniform(0, TAU, len(d)), rng.integers(1, 3, len(d))
    return M.join(*s), d * RADIUS, R * np.stack([flip, np.ones(len(d)), flip], 1)[:, None, :], same(rng.uniform(0.8, 1.45, len(d))), lambda phase: about(IN, 0.065 * np.sin(TAU * phase * n + late))


def paperdolls():
    """Chains of paper dolls cut out all at once, hand in hand, a skirt and then a pair of trousers."""
    s = []
    for x, skirt in ((-37, True), (37, False)):
        head = [(x + 13 * math.cos(a), 56 + 14 * math.sin(a)) for a in np.linspace(-1.15, 4.29, 10)]
        low = [(x - 11, 6), (x - 28, -34), (x - 12, -34), (x - 12, -66), (x - 3, -66), (x - 3, -34), (x + 3, -34), (x + 3, -66), (x + 12, -66), (x + 12, -34), (x + 28, -34), (x + 11, 6)] if skirt else [(x - 12, 0), (x - 17, -66), (x - 5, -66), (x, -18), (x + 5, -66), (x + 17, -66), (x + 12, 0)]
        s.append(bar((x + 37, 18), (x + 12, 26), *low[::-1], (x - 12, 26), (x - 37, 18), w=4.4))
        s.append(bar((x + 37, 28), (x + 14, 38), (x + 5, 41), *head, (x - 5, 41), (x - 14, 38), (x - 37, 28), w=4.4))
    d, i, rng = rows(40, 921, 2, 6, 148 * 1.2 / RADIUS)
    late = rng.uniform(0, TAU, i[-1] + 1)[i] + 0.0
    return M.join(*s), d * RADIUS, level(d), same(np.full(len(d), 1.2)), lambda phase: about((1, 0, 0), 0.22 * np.sin(TAU * phase + late))


def grapes():
    """A vine along its wires, a bunch under every leaf."""
    s = [bar((-122, 62), (-60, 66), (0, 60), (60, 67), (122, 62), w=5)]
    leaf = [(0, 0), (-16, 8), (-34, 2), (-28, -14), (-42, -28), (-22, -34), (-18, -52), (0, -42), (18, -52), (22, -34), (42, -28), (28, -14), (34, 2), (16, 8)]
    for x, y, k in ((-74, 62, 1.0), (46, 66, 1.15)):
        s += [outline(shifted(leaf, (x, y), k), 4.2), *(bar((x, y), (x + a * k, y + b * k), w=2.6) for a, b in ((0, -34), (-30, -22), (30, -22)))]
    for x, y, n in ((-14, 48, 4), (100, 46, 3)):
        s.append(bar((x, y + 15), (x, y - 2), w=4))
        s += [ring(8.4, 3.4, 6, at=(x + 17 * (j - (m - 1) / 2), y - 10 - 15 * r)) for r, m in enumerate(range(n, 0, -1)) for j in range(m)]
    d, _i, _rng = rows(52, 923, 1, 4, 0.255)
    return M.join(*s), d * RADIUS, level(d), same(np.full(len(d), 1.25)), STILL(len(d))


def horseshoes():
    """Horseshoes nailed up for luck, and a few that somebody nailed up the wrong way round."""
    t = np.linspace(-0.62, math.pi + 0.62, 15)
    out = [(48 * math.cos(-a), -4 + 56 * math.sin(-a)) for a in t]
    inn = [(29 * math.cos(-a), -2 + 37 * math.sin(-a)) for a in t[::-1]]
    s = [outline(out + inn, 5)]
    for a in (0.25, 0.75, 1.25, math.pi - 1.25, math.pi - 0.75, math.pi - 0.25):
        x, y = 38.5 * math.cos(-a), -3 + 46.5 * math.sin(-a)
        s.append(outline([(x - 4, y), (x, y + 4), (x + 4, y), (x, y - 4)], 3))
    d, rng = spread(300, 925, -0.05, 0.25, 0.7)
    wrong = rng.random(len(d)) < 0.12
    lean = np.array([(-1 if w else 1) * upright(q) + 0.10 * rng.normal(size=3) for q, w in zip(d, wrong)])
    return M.join(*s), d * RADIUS, seated(d, lean), same(rng.uniform(0.7, 1.45, len(d))), STILL(len(d))


def penguins():
    """Penguins in their rows, all shuffling from one foot to the other to keep warm."""
    s = [outline(smoothed([(0, 66), (-16, 60), (-20, 44), (-27, 22), (-31, -14), (-22, -52), (0, -58), (22, -52), (31, -14), (27, 22), (20, 44), (16, 60)], 2), 4.8)]
    s += [bar((-13, 38), (-19, 8), (-16, -34), (0, -47), (16, -34), (19, 8), (13, 38), (0, 30), (-13, 38), w=3.2), M.spike((0, 50, 0), (15, 43, 0), 7, 4, shoulder=0.3), ring(2.6, 3, 5, at=(-7, 53)), ring(2.6, 3, 5, at=(7, 53))]
    for e in (-1, 1):
        s += [bar((e * 27, 22), (e * 44, -10), (e * 40, -18), (e * 30, -4), w=4), outline([(e * 6, -60), (e * 24, -60), (e * 26, -69), (e * 4, -69)], 3.4)]
    d, i, rng = rows(54, 927, 2, 7, 0.108)
    late = np.arange(len(d)) * math.pi + rng.uniform(-0.5, 0.5, len(d))
    return M.join(*s), d * RADIUS, level(d), same(1.15 + 0.35 * rng.random(len(d))), lambda phase: about(IN, 0.13 * np.sin(5 * TAU * phase + late))


def skulls():
    """The wall of a charnel house: skulls on their shelves over crossed bones, all looking out."""
    s = [outline(smoothed(mirrored([(0, 62), (26, 56), (42, 34), (42, 8), (32, -8), (27, -22), (16, -26)]), 2), 5), outline([(-22, -30), (22, -30), (18, -52), (-18, -52)], 4), *(bar((x, -32), (x, -50), w=3) for x in (-10, 0, 10))]
    s += [outline(smoothed([(e * 7, 14), (e * 14, 24), (e * 27, 22), (e * 31, 8), (e * 21, -2), (e * 9, 2)], 2), 4) for e in (-1, 1)] + [outline([(0, -2), (6, -15), (-6, -15)], 3.4)]
    for e in (-1, 1):
        p, q = np.array([e * 62.0, -100.0]), np.array([-e * 58.0, -66.0])
        w = (q - p) / np.linalg.norm(q - p)
        v = np.array([-w[1], w[0]])
        s += [bar(p + 4 * v, q + 4 * v, w=3.2), bar(p - 4 * v, q - 4 * v, w=3.2), *(ring(7, 3.4, 7, at=tuple(c + k * 7 * v)) for c in (p, q) for k in (-1, 1))]
    d, _i, _rng = rows(50, 929, 1, 5, 0.155)
    return M.join(*s), d * RADIUS, level(d), same(np.full(len(d), 1.2)), STILL(len(d))


def thistles():
    """Thistles gone over a whole hillside, prickles out and heads up."""
    s = []
    for x, top, lean, k in ((-44, 48, -16, 0.9), (4, 96, 6, 1.15), (48, 30, 20, 0.8)):
        f = np.array([x * 0.25, -120.0])
        h = np.array([x + lean, top])
        at = lambda t: f + (h - f) * t + np.array([x * 0.35 * math.sin(math.pi * t), 0])
        s.append(bar(*[at(t) for t in np.linspace(0, 1, 6)], w=5))
        for j, t in enumerate((0.24, 0.42, 0.60, 0.77)):
            e = 1 if (j + (x > 0)) % 2 else -1
            q, l = at(t), 44 * k * (1.1 - 0.5 * t)
            s.append(bar(q, q + (e * 0.36 * l, 0.42 * l), q + (e * 0.42 * l, 0.16 * l), q + (e * 0.74 * l, 0.44 * l), q + (e * 0.70 * l, 0.12 * l), q + (e * 1.08 * l, 0.30 * l), w=3.4))
        c = h + (0, 14 * k)
        s += [outline(smoothed([(c[0] + 15 * k * math.cos(a), c[1] + 14 * k * math.sin(a)) for a in np.arange(7) * TAU / 7], 2), 4), *(bar(c + (15 * k * u, 9 * k), c + (27 * k * u, 38 * k - 10 * abs(u) * k), w=3) for u in (-1, -0.6, -0.2, 0.2, 0.6, 1))]
        s += [bar(c + (-10 * k, -5 * k), c + (0, 3 * k), c + (10 * k, -5 * k), w=2.6)]
    d, rng = spread(140, 931, -0.15, 0.25, 0.7)
    late = d @ W.unit(np.array([0.8, 0.1, 0.5])) * 3
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.85, 1.5, len(d))), lambda phase: about(IN, 0.09 * np.sin(TAU * phase - late) + 0.05 * np.sin(3 * TAU * phase - 2 * late))


def swords():
    """The great hall's wall: two swords crossed behind a shield, over and over, and nobody's name under them."""
    s = [outline(smoothed(mirrored([(0, 46), (18, 50), (38, 46), (40, 14), (28, -22), (0, -50)]), 2), 5), bar((0, 44), (0, -46), w=3.6), bar((-38, 16), (38, 16), w=3.6), ring(9, 3.6, 8, at=(-19, 31)), ring(9, 3.6, 8, at=(17, -8))]
    for e in (-1, 1):
        w = np.array([e * 0.64, 0.768])
        v = np.array([-w[1], w[0]])
        for a, b in ((38, 122), (-66, -50)):                   # blade above the shield, and what shows below it
            s += [bar(a * w + 6 * v, b * w + 6 * v, w=3.4), bar(a * w - 6 * v, b * w - 6 * v, w=3.4)]
        s += [bar(122 * w + 6 * v, 142 * w, 122 * w - 6 * v, w=3.4), bar(-66 * w + 26 * v, -66 * w - 26 * v, w=5.4), bar(-66 * w, -94 * w, w=6), ring(7, 4, 7, at=tuple(-102 * w))]
    d, rng = spread(150, 933, -0.05, 0.25, 0.4)
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(1.0, 1.4, len(d))), STILL(len(d))


def buoys():
    """Bell buoys in a swell, no two leaning the same way."""
    s = [outline(smoothed([(-46, -22), (46, -22), (36, -52), (-36, -52)], 2), 5), bar((-30, -20), (-13, 58), w=5), bar((30, -20), (13, 58), w=5), bar((-19, 58), (19, 58), w=5), bar((-24, 6), (24, 6), w=3.6), bar((-28, -16), (19, 32), w=3), bar((28, -16), (-19, 32), w=3)]
    s += [ring(11, 4.4, 9, at=(0, 74)), bar((0, 86), (0, 100), w=4), outline([(-9, 52), (9, 52), (13, 30), (-13, 30)], 3.6), bar((0, 34), (0, 24), w=4)]
    s += [bar(*[(x, -48 + 7 * math.sin(x / 13.0 + k) - 15 * k) for x in np.linspace(-92 + 22 * k, 92 - 14 * k, 13)], w=3.2) for k in (0, 1, 2)]
    d, rng = spread(170, 935, -0.15, 0.3, 0.7)
    late = d @ W.unit(np.array([0.6, 0.3, 0.7])) * 5 + 0.6 * rng.normal(size=len(d))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.85, 1.6, len(d))), lambda phase: about(IN, 0.26 * np.sin(2 * TAU * phase - late) + 0.08 * np.sin(5 * TAU * phase - 2 * late))


KEEPSAKES = {"Washing": washing, "Starbursts": starbursts, "Chandeliers": chandeliers, "Birdcages": birdcages, "Hourglasses": hourglasses, "Fiddles": fiddles, "Rungs": rungs, "Casements": casements,
        "Gaslights": gaslights, "Swans": swans, "Paperdolls": paperdolls, "Grapes": grapes, "Horseshoes": horseshoes, "Penguins": penguins, "Skulls": skulls, "Thistles": thistles, "Swords": swords, "Buoys": buoys}
