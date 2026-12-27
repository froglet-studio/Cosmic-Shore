"""Walls met on the way: stags, monkeys, crocodiles, turtles and mantas, bare trees, dripping stone, twisters and rain, then oars,
teapots and railway signals. Drawn and returned as in crowds.py: quiet, open, thin bars; most move, each piece about its own middle."""
from __future__ import annotations

import math

import numpy as np

import world as W
from . import mesh as M
from .crowds import IN, smoothed, spread
from .keepsakes import mirrored, rows
from .membranes import RADIUS, STILL
from .moving_walls import TAU, about, bar, level, outline, ring, same


def loop_(points, w=5.0, n=2):
    return outline(smoothed(points, n), w)


def eye(x, y, r=3.2):
    return ring(r, 2.8, 5, at=(x, y))


def stags():
    """Stags on the skyline, heads up, all of them listening."""
    s = [loop_([(-62, 2), (-48, 18), (-14, 16), (14, 20), (28, 40), (36, 60), (50, 66), (66, 54), (62, 48), (48, 48), (44, 30), (36, 4), (30, -10), (34, -72), (26, -72), (20, -20), (-34, -16), (-42, -36), (-38, -72), (-46, -72), (-54, -34), (-58, -14)], 5.4), eye(50, 57)]
    s += [bar((10, -20), (6, -46), (12, -72), w=4.4), bar((-28, -16), (-26, -44), (-22, -72), w=4.4), bar((-62, 2), (-70, -8), w=4.4), bar((38, 60), (24, 66), w=4)]
    for x, e in ((42, -1), (47, 1)):
        beam = [(x, 66), (x + e * 16 - 6, 82), (x + e * 30 - 8, 104), (x + e * 26 - 4, 128)]
        s += [bar(*beam, w=4)] + [bar(beam[k], (beam[k][0] + dx * e, beam[k][1] + dy), w=3.2) for k, dx, dy in ((1, 2, 24), (1, 20, 8), (2, 18, 16), (2, -8, 20))]
    d, i, rng = rows(48, 1101, 1, 3, 0.20)
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.85, 1.3, len(d))), STILL(len(d))


def monkeys():
    """Monkeys along a creeper, each swinging by one arm."""
    s = [bar((-112, 92), (-56, 84), (0, 82), (56, 84), (112, 92), w=4)]
    s += [loop_([(-12, 20), (4, 24), (18, 14), (24, -10), (18, -34), (2, -40), (-12, -30), (-18, -8)], 5), ring(17, 4.6, 11, at=(12, 40)), loop_([(6, 40), (12, 46), (20, 42), (20, 32), (12, 28), (6, 32)], 3), ring(6, 3, 7, at=(-6, 46)), ring(6, 3, 7, at=(28, 48)), eye(11, 41, 2.4), eye(18, 40, 2.4)]
    s += [bar((-10, 18), (-24, 48), (-6, 82), w=5.6), bar((18, 12), (44, 2), (54, 22), w=5.2), bar((-8, -34), (-30, -52), (-22, -76), (-10, -78), w=5.4), bar((14, -36), (30, -58), (22, -82), (34, -86), w=5.4)]
    s.append(bar(*smoothed([(-16, -26), (-44, -34), (-58, -10), (-50, 14), (-36, 12), (-36, 0)], 2)[:-2], w=4))
    d, i, rng = rows(46, 1103, 2, 4, 0.185)
    late = np.arange(len(d)) * 1.9
    return M.join(*s), d * RADIUS, level(d), same(np.full(len(d), 1.05)), lambda phase: about(IN, 0.20 * np.sin(3 * TAU * phase + late))


def crocodiles():
    """Crocodiles, long and low, yawning now and then."""
    top = [(-150, -4), (-116, 8), (-70, 18), (-20, 22), (24, 20), (46, 26), (58, 24), (66, 16), (128, 22), (134, 30)]
    s = [bar(*top, w=5), bar((134, 30), (66, 4), (50, -6), w=4.6), bar((50, -6), (124, -14), (122, -24), (52, -24), (20, -20), (-50, -20), (-100, -12), (-150, -4), w=5), ring(5, 3.4, 7, at=(52, 20))]
    s += [M.spike((x, top_ + 1, 0), (x - 3, top_ + 13, 0), 5, 3) for x, top_ in ((-124, 5), (-108, 10), (-92, 14), (-76, 17), (-58, 19), (-40, 20), (-22, 22), (-4, 21), (14, 20))]
    s += [M.spike((x, y, 0), (x, y + dy, 0), 3.2, 3) for x, y, dy in ((78, 9, -9), (92, 14, -9), (106, 19, -9), (120, 25, -9), (76, -9, 9), (90, -11, 9), (104, -12, 9), (116, -13, 9))]
    s += [bar((x, -16), (x + 12, -34), (x - 2, -46), (x + 14, -48), w=5) for x in (10, -62)]
    d, i, rng = rows(74, 1105, 1, 2, 0.30)
    late = rng.uniform(0, TAU, len(d))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.9, 1.3, len(d))), lambda phase: about(IN, 0.06 * np.sin(TAU * phase + late)) + about((0, 1, 0), 0.10 * np.sin(2 * TAU * phase + late))


def turtles():
    """Sea turtles on their way back to one particular beach."""
    shell = mirrored([(0, 58), (22, 50), (40, 22), (42, -10), (28, -42), (0, -62)])
    s = [loop_(shell, 5.4), outline([(0, 34), (18, 20), (18, -10), (0, -26), (-18, -10), (-18, 20)], 3.6)]
    s += [bar(a, b, w=3.2) for a, b in (((0, 34), (0, 57)), ((18, 20), (39, 28)), ((18, -10), (40, -18)), ((0, -26), (0, -60)), ((-18, -10), (-40, -18)), ((-18, 20), (-39, 28)))]
    s += [loop_([(-10, 56), (-13, 76), (0, 90), (13, 76), (10, 56)], 4.6), eye(-6, 76, 2.4), eye(6, 76, 2.4)]
    for e in (-1, 1):
        s += [loop_([(e * 28, 42), (e * 60, 52), (e * 94, 26), (e * 106, -8), (e * 88, 4), (e * 62, 22), (e * 40, 22)], 4.8), loop_([(e * 28, -40), (e * 50, -54), (e * 56, -76), (e * 40, -68), (e * 18, -52)], 4.2)]
    d, rng = spread(120, 1107, -0.1, 0.3, 0.8)
    late = rng.uniform(0, TAU, len(d))
    lean = rng.uniform(-0.9, 0.9, len(d))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.75, 1.5, len(d))), lambda phase: about(IN, lean + 0.12 * np.sin(2 * TAU * phase + late)) + about((0, 1, 0), 0.30 * np.sin(2 * TAU * phase + late))


def mantas():
    """Mantas flying slowly, wing over wing."""
    s = [outline(smoothed(mirrored([(0, 34), (12, 46), (16, 40), (30, 34), (74, 24), (128, -10), (84, -8), (44, -26), (14, -44), (0, -46)]), 2), 5)]
    s += [bar((e * 14, 38), (e * 20, 58), (e * 12, 62), w=4.4) for e in (-1, 1)] + [bar(*[(3 * math.sin(k), -46 - 13 * k) for k in range(8)], w=3.4)]
    s += [bar((e * (10 + 3 * k), 10 - 8 * k), (e * (24 + 2 * k), 7 - 8 * k), w=2.8) for e in (-1, 1) for k in range(4)] + [eye(-17, 34, 2.6), eye(17, 34, 2.6)]
    d, rng = spread(92, 1109, -0.05, 0.3, 0.8)
    late, lean = rng.uniform(0, TAU, len(d)), rng.uniform(-1.1, 1.1, len(d))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.9, 1.7, len(d))), lambda phase: about(IN, lean + 0.10 * np.sin(TAU * phase + late)) + about((0, 1, 0), 0.55 * np.sin(2 * TAU * phase + late))


def dragonflies():
    """Dragonflies holding still in the air, then not."""
    s = [ring(9, 4.4, 9, at=(0, 52)), ring(6.5, 3.6, 7, at=(-9, 58)), ring(6.5, 3.6, 7, at=(9, 58)), loop_([(0, 44), (9, 34), (8, 16), (0, 8), (-8, 16), (-9, 34)], 4.4), bar((0, 8), (0, -92), w=5.4), bar((-6, -92), (0, -86), (6, -92), w=3.4)] + [bar((-5, y), (5, y), w=3) for y in (-10, -28, -46, -64)]
    for e in (-1, 1):
        s += [loop_([(e * 7, 36), (e * 44, 52), (e * 98, 58), (e * 108, 46), (e * 90, 34), (e * 40, 30)], 4.2), loop_([(e * 7, 24), (e * 44, 24), (e * 92, 8), (e * 98, -6), (e * 78, -10), (e * 36, 6)], 4.2)]
        s += [bar((e * 12, 35), (e * 96, 49), w=2.6), bar((e * 12, 21), (e * 86, 0), w=2.6)]
    d, rng = spread(130, 1111, -0.1, 0.3, 0.8)
    late, lean = rng.uniform(0, TAU, len(d)), rng.uniform(-math.pi, math.pi, len(d))
    dart = lambda x: np.sign(np.sin(x)) * np.abs(np.sin(x)) ** 0.35
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.6, 1.25, len(d))), lambda phase: about(IN, lean + 0.32 * dart(2 * TAU * phase + late))


def squirrels():
    """Squirrels sitting up with something, tails over their backs."""
    s = [loop_([(-6, -52), (-22, -34), (-24, -8), (-12, 14), (4, 24), (6, 42), (18, 54), (32, 48), (46, 34), (40, 28), (26, 26), (22, 8), (26, -18), (22, -40), (34, -52)], 5.2), loop_([(-18, -48), (-52, -44), (-70, -8), (-62, 38), (-34, 60), (-14, 46), (-22, 32), (-40, 30), (-44, 4), (-30, -22)], 5), eye(28, 42), loop_([(12, 52), (8, 68), (20, 62), (22, 54)], 3.6)]
    s += [bar((14, 14), (36, 6), (40, 14), w=4.4), loop_([(38, 10), (46, 12), (48, 22), (42, 28), (36, 22)], 3.8), bar((36, 24), (50, 24), w=3.4), bar((-6, -30), (14, -26), (18, -44), w=3.8)]
    s += [bar((-88, -56), (70, -56), w=4)]
    d, i, rng = rows(56, 1113, 1, 3, 0.155)
    late = rng.uniform(0, TAU, len(d))
    nib = lambda x: np.clip(np.sin(x), 0, 1) ** 6
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.95, 1.35, len(d))), lambda phase: about(IN, 0.10 * nib(3 * TAU * phase + late))


def flamingos():
    """Flamingos on one leg each, changing legs in no particular order."""
    s = [loop_([(-44, 6), (-26, 22), (4, 24), (24, 12), (22, -4), (2, -14), (-24, -12)], 5.2), bar(*smoothed([(20, 10), (42, 22), (46, 44), (30, 60), (30, 82), (46, 92), (58, 84), (58, 84)], 2)[:13], w=5), M.spike((56, 84, 0), (66, 64, 0), 6, 4, shoulder=0.4), eye(48, 85, 2.4)]
    s += [bar((-2, -14), (0, -62), (0, -112), w=4), bar((0, -112), (16, -116), w=3.6), bar((-10, -14), (14, -46), (-14, -58), w=4), bar((-34, 6), (-12, 8), (10, 0), w=3.2), bar((-44, 6), (-54, -4), w=3.8)]
    d, i, rng = rows(46, 1115, 2, 5, 0.115)
    late = rng.uniform(0, TAU, len(d))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.95, 1.25, len(d))), lambda phase: about(IN, 0.07 * np.sin(2 * TAU * phase + late)) + about((0, 1, 0), 0.45 * np.sin(TAU * phase + late))


def bison():
    """Bison as somebody drew them on a cave roof, with a few hands and spots beside them."""
    s = [loop_([(-86, -4), (-74, 16), (-40, 26), (0, 52), (30, 50), (46, 28), (62, 18), (78, -4), (74, -26), (60, -30), (50, -14), (36, -34), (26, -22), (-20, -26), (-44, -20), (-70, -20)], 5.6), bar((48, 26), (62, 36), (60, 50), w=4.6), eye(62, 2), bar((-86, -4), (-104, -14), (-106, -34), w=4)]
    s += [bar(a, b, c, w=4.8) for a, b, c in (((-68, -20), (-76, -44), (-62, -62)), ((-48, -20), (-44, -46), (-54, -62)), ((16, -24), (10, -48), (20, -64)), ((32, -32), (36, -50), (28, -64)))]
    s += [bar((x, y), (x + 8, y + 15), w=3) for x, y in ((-10, 20), (6, 24), (22, 20), (-24, 8))] + [ring(3.4, 3, 6, at=(-90 + 15 * k, 52 + 5 * math.sin(2 * k))) for k in range(5)]
    d, rng = spread(110, 1117, -0.1, 0.25, 0.75)
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.75, 1.55, len(d)) * np.where(rng.random(len(d)) < 0.5, 1, 1)), STILL(len(d))


def stalactites():
    """Stone coming down to meet stone coming up, one drip at a time."""
    rng = np.random.default_rng(1119)
    s = [bar(*[(x, 96 + 5 * math.sin(x / 17)) for x in np.linspace(-110, 110, 12)], w=4.4), bar(*[(x, -96 + 4 * math.sin(x / 14 + 1)) for x in np.linspace(-110, 110, 12)], w=4.4)]
    for x, long in ((-86, 62), (-52, 104), (-20, 48), (14, 128), (50, 72), (84, 92)):
        w = 7 + long / 13
        s += [bar((x - w, 95), (x - w * 0.45, 95 - long * 0.5), (x, 95 - long), (x + w * 0.45, 95 - long * 0.5), (x + w, 95), w=3.8), bar((x + 1, 92), (x, 95 - long * 0.66), w=2.6)]
        up = min(long * 0.42, 172 - long)
        s.append(bar((x - w * 1.1, -95), (x - w * 0.55, -95 + up * 0.7), (x, -95 + up), (x + w * 0.55, -95 + up * 0.7), (x + w * 1.1, -95), w=3.8))
        if long > 90:
            s.append(loop_([(x, 84 - long), (x + 4, 74 - long), (x, 69 - long), (x - 4, 74 - long)], 2.8))
    d, i, rng = rows(40, 1121, 1, 3, 0.215)
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.95, 1.2, len(d))), STILL(len(d))


def baretrees():
    """Trees in the middle of winter, every twig showing."""
    rng = np.random.default_rng(1123)
    s = []

    def grow(p, a, long, w, deep):
        q = (p[0] + long * math.sin(a), p[1] + long * math.cos(a))
        mid = ((p[0] + q[0]) / 2 + rng.uniform(-3, 3), (p[1] + q[1]) / 2)
        s.append(bar(p, mid, q, w=w))
        if deep:
            for lean in ((-0.52, 0.46) if deep % 2 else (-0.62, 0.02, 0.56)):
                grow(q, a + lean + rng.uniform(-0.12, 0.12), long * rng.uniform(0.62, 0.78), max(2.6, w * 0.70), deep - 1)
    grow((0, -100), 0.03, 62, 8.4, 4)
    s += [bar((-7, -84), (-22, -102), (-40, -106), w=4), bar((7, -84), (20, -102), (36, -107), w=4)]
    d, i, rng2 = rows(58, 1125, 1, 2, 0.21)
    late = rng2.uniform(0, TAU, len(d))
    return M.join(*s), d * RADIUS, level(d), same(rng2.uniform(0.75, 1.3, len(d))), lambda phase: about(IN, 0.025 * np.sin(2 * TAU * phase + late))


def twisters():
    """Twisters, tall and thin, each going round on its own toe."""
    s = []
    for k in range(9):
        y, r = -112 + 25 * k, 7 + 0.9 * k ** 2
        a = np.arange(13) * TAU / 13 + 0.6 * k
        s.append(M.tube(np.column_stack([r * np.cos(a) + 9 * math.sin(0.75 * k), y + 0.17 * r * np.sin(a), 0.5 * r * np.sin(a)]), 3.4 + 0.2 * k, up=(0, 1, 0), sides=3, closed=True))
    s += [bar((-34, -106), (-16, -116), (-26, -122), w=3), bar((22, -108), (34, -118), (18, -124), w=3), bar((-10, -128), (12, -126), w=3)]
    d, rng = spread(120, 1127, -0.1, 0.3, 0.7)
    late, way = rng.uniform(0, TAU, len(d)), np.where(rng.random(len(d)) < 0.85, 1, -1)
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.7, 1.35, len(d))), lambda phase: about((0, 1, 0), way * (TAU * 2 * phase) + late) + about(IN, 0.09 * np.sin(TAU * phase + late))


def rainclouds():
    """Rainclouds in a row, and what is under them getting it."""
    s = [loop_([(-74, 14), (-82, 34), (-62, 50), (-40, 46), (-24, 70), (8, 74), (28, 54), (50, 60), (74, 44), (76, 22), (58, 12), (0, 10)], 5.2), bar((-34, 34), (-22, 44), (-8, 42), w=3.2)]
    rng = np.random.default_rng(1129)
    for k in range(14):
        x, y = -66 + 9.6 * k + rng.uniform(-2, 2), rng.uniform(-66, -8)
        s.append(bar((x, y), (x - 7, y - 24), w=2.9))
    d, i, rng = rows(56, 1131, 1, 3, 0.155)
    late = rng.uniform(0, TAU, len(d))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.9, 1.5, len(d))), lambda phase: about(IN, 0.045 * np.sin(TAU * phase + late))


def dandelions():
    """Dandelion clocks, going a little at a time."""
    s = [bar((0, -108), (5, -56), (1, -12), w=4.4), ring(7, 4, 8), loop_([(4, -92), (34, -76), (52, -84), (28, -96)], 3.6), loop_([(-1, -98), (-34, -88), (-48, -98), (-26, -106)], 3.6)]
    for k in range(20):
        a = TAU * k / 20
        if k in (3, 4):
            continue
        p = lambda r, da=0.0: (r * math.cos(a + da), r * math.sin(a + da))
        s += [bar(p(9), p(46), w=2.6), *(bar(p(44), p(57, da), w=2.4) for da in (-0.13, 0, 0.13))]
    for x, y, a in ((78, 56, 0.5), (104, 82, 0.8), (62, 88, 0.3)):
        u, v = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)])
        c = np.array([x, y], float)
        s += [bar(c - u * 14, c + u * 12, w=2.6), *(bar(c + u * 10, c + u * 20 + v * q, w=2.4) for q in (-9, 0, 9))]
    d, rng = spread(120, 1133, -0.1, 0.3, 0.7)
    late = d @ W.unit(np.array([0.6, 0.2, 0.7])) * 3 + rng.normal(size=len(d)) * 0.4
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.75, 1.45, len(d))), lambda phase: about(IN, -0.07 + 0.10 * np.sin(2 * TAU * phase - late))


def oars():
    """Rowing eights seen from above, all their oars going together."""
    s = [loop_([(-146, 0), (-90, 9), (0, 11), (90, 9), (146, 0), (90, -9), (0, -11), (-90, -9)], 4.4)]
    for k in range(8):
        x, e = -84 + 24 * k, 1 if k % 2 else -1
        s += [bar((x, 0), (x - 12, e * 58), w=3.2), outline([(x - 9, e * 58), (x - 17, e * 57), (x - 21, e * 76), (x - 12, e * 77)], 3.2), ring(4.6, 3, 6, at=(x + 2, 0))]
    d, rng = spread(74, 1135, -0.1, 0.25, 0.7)
    lean = rng.normal(size=len(d)) * 0.12
    pull = lambda phase: np.sin(4 * TAU * phase + rng_late)
    rng_late = rng.uniform(0, TAU, len(d))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.9, 1.45, len(d))), lambda phase: about((1, 0, 0), 0.30 * pull(phase)) + about(IN, lean)


def teapots():
    """Teapots pouring, stopping, and pouring again."""
    s = [loop_([(-40, 18), (-48, -8), (-36, -40), (0, -48), (36, -40), (48, -8), (40, 18), (0, 26)], 5.4), loop_([(-26, 26), (-20, 40), (0, 46), (20, 40), (26, 26)], 4.4), ring(5, 4, 7, at=(0, 54)), bar((-24, -50), (24, -50), w=5)]
    s += [bar(*smoothed([(-42, 10), (-72, 18), (-84, -6), (-66, -32), (-44, -28), (-44, -28)], 2)[:9], w=5), bar((46, -18), (66, -4), (74, 24), (88, 32), w=5), bar((46, 4), (58, 14), (64, 32), (86, 40), w=4.4)]
    s += [bar((-24, 2), (-8, -10), (8, 2), (24, -10), w=3.2), loop_([(-10, -18), (0, -12), (10, -18), (0, -34)], 3)]
    d, rng = spread(150, 1137, -0.05, 0.3, 0.7)
    late = rng.uniform(0, TAU, len(d))
    tip = lambda x: 1 / (1 + np.exp(-5 * (np.sin(x) - 0.35)))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.7, 1.3, len(d))), lambda phase: about(IN, -0.62 * tip(TAU * phase + late))


def alleycats():
    """Cats along the top of a fence at night, thinking about singing."""
    s = [bar((-128, -46), (128, -46), w=4.4), bar((-128, -86), (128, -86), w=3.6)]
    s += [outline([(x - 11, -112), (x - 11, -30), (x, -18), (x + 11, -30), (x + 11, -112)], 3.4) for x in np.linspace(-112, 112, 7)]
    sit = [(-16, -18), (-24, 2), (-18, 26), (-6, 40), (-12, 54), (-12, 74), (-2, 64), (10, 64), (20, 74), (20, 54), (14, 42), (20, 22), (24, -18)]
    s += [loop_([(x - 58, y) for x, y in sit], 5), eye(-59, 54, 2.4), eye(-49, 54, 2.4), bar((-78, -14), (-92, -40), (-84, -66), (-96, -78), w=4.4)]
    s += [loop_([(24, -12), (30, 14), (54, 22), (84, 16), (92, 26), (90, 44), (100, 36), (108, 36), (118, 44), (116, 22), (104, 8), (104, -14), (96, -16), (90, -2), (48, -2), (38, -16)], 5), eye(100, 26, 2.4), eye(109, 26, 2.4), bar((28, 12), (12, 34), (18, 62), (8, 72), w=4.4)]
    d, i, rng = rows(44, 1139, 1, 3, 0.225)
    late = rng.uniform(0, TAU, len(d))
    return M.join(*s), d * RADIUS, level(d), same(np.full(len(d), 1.05)), lambda phase: about((0, 1, 0), 0.06 * np.sin(TAU * phase + late))


def signals():
    """Railway signals, arms up for go and out for stop, every one of them changing its mind."""
    s = [bar((-22, 0), (92, 0), w=5), outline([(-10, 11), (92, 11), (92, -11), (-10, -11)], 4.4), bar((72, 10), (72, -10), w=4.4), ring(11, 4, 9, at=(-28, 9)), ring(11, 4, 9, at=(-28, -15)), ring(5, 4, 7)]
    d, rng = spread(230, 1141, -0.1, 0.3, 0.65)
    late, much = rng.random(len(d)), np.where(rng.random(len(d)) < 0.5, 0.75, -0.75)

    def arm(phase):
        t = np.mod(phase + late, 1.0)
        ease = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
        return about(IN, much * (ease((t - 0.20) / 0.07) - ease((t - 0.66) / 0.07)))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.75, 1.3, len(d))), arm


WAYSIDE = {"Stags": stags, "Monkeys": monkeys, "Crocodiles": crocodiles, "Turtles": turtles, "Mantas": mantas, "Dragonflies": dragonflies, "Squirrels": squirrels, "Flamingos": flamingos, "Bison": bison, "Stalactites": stalactites,
           "Baretrees": baretrees, "Twisters": twisters, "Rainclouds": rainclouds, "Dandelions": dandelions, "Oars": oars, "Teapots": teapots, "Alleycats": alleycats, "Signals": signals}
