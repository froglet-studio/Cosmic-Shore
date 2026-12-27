"""Walls of places and days out: breaking waves, icicles, arches, palms, cactuses, cartwheels, carp on poles, fans, masks, knots, skiers, climbers,
dancers, gables, trams and elephants. Drawn and returned as in crowds.py: quiet, open, thin bars; most move, each piece about its own middle."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .crowds import IN, smoothed, spread
from .keepsakes import mirrored, rows
from .membranes import RADIUS, STILL
from .moving_walls import TAU, about, bar, level, outline, ring, same
from .wayside import eye, loop_

UP = (0, 1, 0)


def curve(points, w=5.0, n=3):
    """An open curve through the points."""
    p = [points[0], *points, points[-1]]
    q = smoothed(p, n)
    return bar(*q[n:-2 * n + 1], w=w)


def breakers():
    """One great wave after another, each about to come down."""
    s = [curve([(-150, -46), (-96, -36), (-44, 0), (-6, 46), (46, 72), (92, 58), (108, 22), (92, 0), (70, 8), (66, 26)], 5.6), curve([(66, 26), (40, 24), (22, -4), (30, -34), (78, -48), (150, -46)], 5.2)]
    s += [curve([(-70 + 26 * k, -30 + 7 * k), (-34 + 22 * k, -2 + 14 * k), (0 + 21 * k, 34 + 9 * k), (30 + 15 * k, 54 + 2 * k)], 3.4) for k in range(3)]
    for x, y, a in ((108, 24, -1.1), (98, 48, -0.4), (80, 64, 0.1), (56, 72, 0.5)):
        u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        p = np.array([x, y], float)
        s += [bar(p, p + 13 * u + 3 * v, p + 17 * u - 6 * v, w=3.4), bar(p + 6 * u, p + 12 * u + 11 * v, w=3)]
    s += [ring(3.2, 2.8, 5, at=q) for q in ((124, 66), (112, 84), (88, 92), (134, 40))]
    d, i, rng = rows(56, 1301, 1, 3, 0.30)
    late = rng.uniform(0, TAU, len(d))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.8, 1.35, len(d))), lambda phase: about(IN, 0.10 * np.sin(2 * TAU * phase + late))


def icicles():
    """Icicles along a gutter, no two the same length, one or two of them dripping."""
    rng = np.random.default_rng(1303)
    s = [bar((-126, 86), (126, 86), w=5), bar((-126, 98), (126, 98), w=4.2)]
    x = -118.0
    for k in range(13):
        w = rng.uniform(6, 10.5)
        long = rng.uniform(36, 168) if k % 3 else rng.uniform(100, 178)
        s.append(bar((x, 84), (x + 0.40 * w, 84 - 0.45 * long), (x + w, 84 - long), (x + 1.55 * w, 84 - 0.45 * long), (x + 2 * w, 84), w=3.6))
        if long > 120:
            s += [bar((x + w, 78), (x + w, 84 - 0.62 * long), w=2.6), loop_([(x + w, 70 - long), (x + w + 4, 59 - long), (x + w, 54 - long), (x + w - 4, 59 - long)], 2.8)]
        x += 2 * w + 1.5
    d, i, rng = rows(40, 1305, 1, 3, 0.235)
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.9, 1.2, len(d))), STILL(len(d))


def arches():
    """Arches on top of arches, bringing somebody their water."""
    s = [bar((-132, 92), (132, 92), w=5), bar((-132, 80), (132, 80), w=4), bar((-132, 14), (132, 14), w=4.6), bar((-132, 5), (132, 5), w=3.6)]
    t = np.linspace(0, math.pi, 9)
    for k in range(6):
        c = -110 + 44 * k
        s.append(bar((c - 16, 14), (c - 16, 50), *[(c - 16 * math.cos(a), 50 + 18 * math.sin(a)) for a in t[1:-1]], (c + 16, 50), (c + 16, 14), w=3.8))
    for k in range(3):
        c = -88 + 88 * k
        s.append(bar((c - 34, -96), (c - 34, -42), *[(c - 34 * math.cos(a), -42 + 36 * math.sin(a)) for a in t[1:-1]], (c + 34, -42), (c + 34, -96), w=4.6))
        s += [bar((c - 38, -42), (c - 28, -42), w=3.4), bar((c + 28, -42), (c + 38, -42), w=3.4)]
    s += [bar((-132, -96), (-122, -96), w=4), bar((122, -96), (132, -96), w=4), bar((-54, -96), (-34, -96), w=4), bar((34, -96), (54, -96), w=4)]
    d, i, rng = rows(34, 1307, 1, 4, 0.264)
    return M.join(*s), d * RADIUS, level(d), same(np.full(len(d), 1.0)), STILL(len(d))


def palmgrove():
    """Palms along a front, all leaning the same way."""
    s = [curve([(-14, -112), (-6, -60), (8, -8), (30, 40)], 7), bar((-26, -112), (0, -112), w=4)]
    s += [bar((-15 + 0.16 * k * k, -96 + 17 * k), (1 + 0.36 * k * k, -92 + 17 * k), w=3) for k in range(8)]
    top = np.array([30.0, 40.0])
    for a, long in ((-0.35, 86), (0.10, 92), (0.62, 78), (1.25, 66), (1.92, 66), (2.55, 82), (3.05, 92), (3.52, 84)):
        u = np.array([math.cos(a), math.sin(a)])
        p = [top + u * long * t + np.array([0, -58 * t * t]) for t in (0, 0.25, 0.5, 0.75, 1.0)]
        s.append(bar(*p, w=4))
        for t in (0.35, 0.55, 0.75, 0.92):
            c = top + u * long * t + np.array([0, -58 * t * t])
            s.append(bar(c, c + np.array([u[0] * 5, -19 + 6 * t]), w=2.8))
    s += [ring(5.2, 3.2, 6, at=(30 + x, 32 + y)) for x, y in ((-7, 0), (5, -4), (0, 6))]
    d, i, rng = rows(52, 1309, 1, 4, 0.20)
    late = d @ np.array([0.5, 0.3, 0.8]) * 3
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.85, 1.3, len(d))), lambda phase: about(IN, -0.04 + 0.05 * np.sin(2 * TAU * phase - late))


def cactusrow():
    """Cactuses with their arms up, one with a hat on it."""
    s = [loop_([(-17, -100), (-18, 40), (-14, 78), (0, 90), (14, 78), (18, 40), (17, -100)], 5), bar((-6, -96), (-6, 76), w=2.8), bar((6, -96), (6, 76), w=2.8), bar((-60, -100), (62, -100), w=4)]
    s += [curve([(-18, -22), (-44, -24), (-62, -8), (-64, 40), (-52, 54), (-40, 40), (-39, 8), (-18, 4)], 4.6), curve([(18, -48), (48, -50), (66, -34), (68, 6), (56, 20), (44, 6), (43, -22), (18, -26)], 4.6)]
    s += [bar((-52, -6), (-52, 42), w=2.6), bar((56, -32), (56, 8), w=2.6)]
    for x, y, e in ((-18, 60, -1), (18, 52, 1), (-18, -60, -1), (18, -74, 1), (-64, 18, -1), (68, -14, 1), (-18, 28, -1), (18, 14, 1)):
        s.append(bar((x + e * 9, y + 5), (x, y), (x + e * 9, y - 5), w=2.6))
    s += [bar((0, 90), (-9, 101), (0, 97), (9, 101), (0, 90), w=3)]
    d, i, rng = rows(54, 1311, 1, 3, 0.20)
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.75, 1.35, len(d))), STILL(len(d))


def cartwheels():
    """Cartwheels, going round."""
    s = [ring(74, 7, 28), ring(63, 3.4, 24), ring(13, 5, 10), ring(5, 3.4, 6)]
    s += [bar((14 * math.cos(a), 14 * math.sin(a)), (40 * math.cos(a), 40 * math.sin(a)), (63 * math.cos(a), 63 * math.sin(a)), w=4.6) for a in np.arange(12) * TAU / 12]
    s += [bar((63 * math.cos(a), 63 * math.sin(a)), (74 * math.cos(a), 74 * math.sin(a)), w=3) for a in (np.arange(6) + 0.25) * TAU / 6]
    d, rng = spread(128, 1313, -0.1, 0.3, 0.7)
    turn = rng.choice([-2, -1, 1, 1, 2], len(d))
    late = rng.uniform(0, TAU, len(d))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.6, 1.35, len(d))), lambda phase: about(IN, turn * TAU * phase + late)


def carpstreamers():
    """Carp made of cloth, swimming up the wind on their poles."""
    s = [bar((-92, -118), (-92, 108), w=5), ring(9, 3.6, 8, at=(-92, 118)), *[bar((-92 + 9 * math.cos(a), 118 + 9 * math.sin(a)), (-92 - 9 * math.cos(a), 118 - 9 * math.sin(a)), w=2.6) for a in (0.4, 1.4, 2.5)]]
    for y, k in ((72, 1.0), (16, 0.86), (-32, 0.70)):
        p = lambda x, z: (-88 + k * x, y + k * (z + 6 * math.sin(x / 26.0)))
        up = [p(x, z) for x, z in ((6, 17), (40, 22), (84, 18), (124, 9), (142, 5), (176, 24))]
        dn = [p(x, z) for x, z in ((160, 1), (176, -22), (142, -6), (124, -9), (84, -18), (40, -21), (6, -17))]
        s += [outline(up + dn, 4.4), bar((-92, y + 4), p(6, 17), w=2.6), bar((-92, y + 4), p(6, -17), w=2.6), ring(6 * k, 2.8, 8, at=p(26, 5)), ring(2.4 * k, 2.4, 5, at=p(26, 5))]
        s += [bar(p(x, 12), p(x + 9, 0), p(x, -12), w=2.8) for x in (48, 66, 84, 102)] + [bar(p(38, 19), p(44, 0), p(38, -18), w=3)]
    d, i, rng = rows(40, 1315, 1, 3, 0.25)
    late = d @ np.array([0.6, 0.2, 0.75]) * 4
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.9, 1.25, len(d))), lambda phase: about(UP, 0.20 * np.sin(3 * TAU * phase - late)) + about(IN, 0.035 * np.sin(2 * TAU * phase - late))


def fans():
    """Paper fans, being opened and shut at somebody."""
    a = np.linspace(0.30, math.pi - 0.30, 13)
    p = lambda r, t: (r * math.cos(t), r * math.sin(t) - 46)
    s = [bar(*[p(118, t) for t in a], w=4.8), bar(*[p(56, t) for t in a], w=4)]
    s += [bar(p(4, t), p(118, t), w=4.8 if j in (0, 12) else 2.8) for j, t in enumerate(a)]
    s += [ring(6, 4, 7, at=(0, -46)), curve([(0, -52), (-7, -72), (5, -88), (-2, -108)], 3), *[bar((-2, -108), (-2 + x, -122), w=2.4) for x in (-6, 0, 6)]]
    s += [ring(9, 3, 8, at=p(88, t)) for t in (0.95, 1.55, 2.2)] + [bar(p(80, 1.05), p(76, 1.3), p(80, 1.45), w=2.8), bar(p(80, 1.7), p(74, 1.9), p(80, 2.1), w=2.8)]
    d, rng = spread(112, 1317, -0.1, 0.3, 0.7)
    late, lean = rng.uniform(0, TAU, len(d)), rng.uniform(-0.6, 0.6, len(d))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.7, 1.35, len(d))), lambda phase: about(IN, lean + 0.22 * np.sin(4 * TAU * phase + late))


def festmasks():
    """Masks hung up by the door, each of them somebody for one night."""
    s = [loop_(mirrored([(0, 88), (44, 82), (66, 46), (62, 4), (44, -44), (18, -82), (0, -90)]), 5.2)]
    for e in (-1, 1):
        s += [loop_([(e * 14, 16), (e * 30, 28), (e * 50, 22), (e * 36, 8)], 4.2), curve([(e * 10, 36), (e * 30, 50), (e * 54, 40)], 4), curve([(e * 64, 60), (e * 92, 78), (e * 96, 116), (e * 74, 100), (e * 52, 78)], 4.4), ring(6.5, 3, 7, at=(e * 40, -14)), bar((e * 60, -4), (e * 74, -26), (e * 66, -52), w=3.2), ring(4.4, 2.8, 6, at=(e * 66, -58))]
    s += [bar((-5, 28), (-9, -14), (0, -20), (9, -14), (5, 28), w=3.8), loop_([(-30, -40), (0, -34), (30, -40), (20, -60), (0, -68), (-20, -60)], 4.2), bar((-24, -46), (24, -46), w=3), *[bar((x, -38), (x, -46), w=2.6) for x in (-14, -5, 5, 14)], loop_([(0, 80), (9, 68), (0, 56), (-9, 68)], 3.4)]
    d, i, rng = rows(56, 1319, 1, 3, 0.185)
    late = rng.uniform(0, TAU, len(d))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.8, 1.15, len(d))), lambda phase: about(IN, 0.09 * np.sin(2 * TAU * phase + late)) + about(UP, 0.24 * np.sin(TAU * phase + 1.7 * late))


def knotwork():
    """A figure of eight, tied in rope, over and over."""
    t = np.linspace(0, TAU, 49)[:-1]
    s = []
    for e in (-1, 1):
        p = np.column_stack([92 * np.sin(t) , 40 * np.sin(2 * t), 9 * np.cos(3 * t)])
        n = np.column_stack([-80 * np.cos(2 * t), 92 * np.cos(t), 0 * t])
        n /= np.linalg.norm(n, axis=1)[:, None]
        s.append(M.tube(p + 5.2 * e * n, 4.2, 4.2, up=(0, 0, 1), sides=3, closed=True))
    s += [curve([(-150, 30), (-118, 6), (-96, -4)], 6), curve([(96, 4), (118, -8), (150, -34)], 6), *[bar((150, -34), (162 + x, -46 + y), w=2.6) for x, y in ((0, 8), (2, -2), (-6, -8))]]
    d, rng = spread(118, 1321, -0.1, 0.3, 0.7)
    return M.join(*s), d * RADIUS, level(d) , same(rng.uniform(0.7, 1.3, len(d))), STILL(len(d))


def skiers():
    """Skiers, all on their way down and none of them able to stop."""
    s = [bar((-88, 6), (70, -72), (84, -72), w=4.6), bar((-70, 18), (88, -60), (100, -58), w=4)]
    s += [ring(12, 4.2, 9, at=(22, 82)), bar((14, 92), (4, 104), (-4, 100), w=4), curve([(16, 70), (-8, 48), (-22, 18)], 7), bar((-22, 18), (18, 4), (0, -34), w=6), bar((-16, 20), (26, 12), (16, -24), w=5), bar((10, 62), (34, 38), (54, 46), w=5), bar((12, 60), (20, 34), (44, 30), w=4.4)]
    s += [bar((58, 50), (-34, 4), w=2.8), bar((48, 34), (-46, -6), w=2.8), ring(6, 2.6, 6, at=(-32, 5)), ring(6, 2.6, 6, at=(-44, -5)), curve([(16, 70), (-10, 78), (-34, 68), (-54, 78)], 3.6)]
    s += [curve([(-88, 6), (-112, 22), (-134, 24)], 3), curve([(-78, 0), (-104, 4), (-130, -4)], 3), *[ring(3, 2.6, 5, at=q) for q in ((-118, 38), (-140, 12), (-104, -14))]]
    d, rng = spread(96, 1323, -0.1, 0.3, 0.75)
    late = rng.uniform(0, TAU, len(d))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.7, 1.35, len(d))), lambda phase: about(IN, 0.12 * np.sin(3 * TAU * phase + late))


def climbers():
    """Climbers on one rope, each hoping the one above knows."""
    def man(x, y, e):
        q = lambda *p: [(x + e * a, y + b) for a, b in p]
        return [ring(9, 3.8, 8, at=(x + e * 4, y + 38)), bar(*q((0, 28), (-4, 0)), w=7), bar(*q((0, 26), (20, 34), (30, 56)), w=4.6), bar(*q((0, 24), (-22, 20), (-26, 42)), w=4.6), bar(*q((-4, 0), (20, -4), (22, -30), (30, -32)), w=5), bar(*q((-4, 0), (-18, -24), (-12, -52), (-4, -54)), w=5), bar(*q((-9, 26), (-20, 16), (-12, 2)), w=5)]
    s = man(-24, 78, 1) + man(20, -12, -1) + man(-14, -104, 1)
    s += [curve([(-28, 78), (-34, 44), (2, 16), (16, -8)], 3), curve([(24, -12), (30, -46), (-4, -78), (-18, -104)], 3), curve([(-28, 78), (-52, 104), (-44, 134), (-36, 150)], 3)]
    s += [curve([(52, 150), (44, 100), (62, 50), (52, -10), (66, -70), (54, -120), (62, -164)], 4.2), curve([(-66, 150), (-74, 90), (-60, 30), (-74, -40), (-58, -100), (-70, -164)], 4.2), bar((44, 100), (18, 96), w=3), bar((-60, 30), (-34, 26), w=3), bar((66, -70), (40, -66), w=3)]
    d, i, rng = rows(48, 1325, 1, 2, 0.19)
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.85, 1.15, len(d))), STILL(len(d))


def dancers():
    """Dancers with their skirts out, going round."""
    s = [ring(10, 4.2, 9, at=(0, 88)), ring(5, 3.2, 6, at=(0, 103)), bar((0, 78), (0, 40), w=8), curve([(-2, 72), (-34, 78), (-52, 104), (-40, 122)], 4.8), curve([(2, 72), (32, 60), (58, 74), (74, 68)], 4.8)]
    hem = [(-86 + 172 * k / 12.0, -26 - 10 * math.sin(math.pi * k / 12.0) + (7 if k % 2 else -5)) for k in range(13)]
    s += [bar((-7, 42), hem[0], w=4.8), bar((7, 42), hem[-1], w=4.8), bar(*hem, w=4.8)] + [bar((-6 + k, 38), hem[k], w=2.8) for k in range(2, 12, 2)]
    s += [curve([(-60, 2), (-30, -8), (0, -11), (30, -8), (60, 2)], 3.2), bar((-10, -36), (-14, -84), (-2, -92), w=4.6), bar((10, -34), (26, -70), (18, -88), w=4.6)]
    d, i, rng = rows(64, 1327, 1, 3, 0.20)
    late, way = rng.uniform(0, TAU, len(d)), rng.choice([-1, 1], len(d))
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.8, 1.2, len(d))), lambda phase: about(UP, way * TAU * 2 * phase + late)


def gables():
    """The tall thin houses along a canal, no two gables alike."""
    s = [bar((-138, -96), (138, -96), w=5)]
    tops = ([(-20, 0), (-20, 12), (-12, 12), (-12, 26), (-5, 26), (-5, 38), (5, 38), (5, 26), (12, 26), (12, 12), (20, 12), (20, 0)], [(-20, 0), (0, 40), (20, 0)], [(-20, 0), (-19, 10), (-10, 16), (-8, 30), (0, 42), (8, 30), (10, 16), (19, 10), (20, 0)], [(-20, 0), (-20, 8), (-9, 12), (-9, 34), (0, 42), (9, 34), (9, 12), (20, 8), (20, 0)])
    for k, (h, t) in enumerate(((46, 0), (66, 1), (38, 2), (58, 3), (72, 0), (44, 1))):
        x = -112.5 + 45 * k
        s += [bar((x - 20, -96), *[(x + 1.0 * a, h + b) for a, b in tops[t]], (x + 20, -96), w=4.2), ring(3.6, 2.6, 6, at=(x, h + 10)), bar((x - 9, -96), (x - 9, -66), (x + 1, -66), (x + 1, -96), w=3)]
        n = int((h + 60) // 32)
        for j in range(n):
            y = -46 + j * (h + 50) / n
            s += [outline([(x + e * 9 - 5, y), (x + e * 9 + 5, y), (x + e * 9 + 5, y + 16), (x + e * 9 - 5, y + 16)], 2.6) for e in (-1, 1)]
    s += [curve([(-138, -110), (-90, -106), (-40, -112), (10, -106), (60, -112), (138, -107)], 3)]
    d, i, rng = rows(34, 1329, 1, 3, 0.277)
    return M.join(*s), d * RADIUS, level(d), same(np.full(len(d), 1.0)), STILL(len(d))


def trams():
    """Trams under their wires, all the way round the wall."""
    s = [bar((-140, 92), (140, 92), w=3.4), bar((-104, -52), (-108, 30), (-96, 44), (96, 44), (108, 30), (104, -52), (-104, -52), w=5), bar((-107, 8), (107, 8), w=3.6), bar((-104, -34), (104, -34), w=3), bar((-60, 44), (-50, 53), (50, 53), (60, 44), w=3.8), bar((-22, 53), (6, 72), (-16, 91), w=3.4), bar((-28, 92), (0, 92), w=5)]
    s += [outline([(x - 13, 13), (x + 13, 13), (x + 13, 37), (x - 13, 37)], 3.2) for x in (-84, -50, 16, 50, 84)] + [bar((-32, -52), (-32, 38), (0, 38), (0, -52), w=3.4), bar((-16, -52), (-16, 38), w=2.8)]
    for x in (-66, 62):
        s += [ring(13, 4.4, 10, at=(x - 17, -62)), ring(13, 4.4, 10, at=(x + 17, -62))]
    s += [bar((-140, -77), (140, -77), w=3.6), ring(6, 3, 7, at=(98, -14)), ring(6, 3, 7, at=(-98, -14))]
    d, i, rng = rows(40, 1331, 2, 4, 0.29)
    late = i * 1.7
    return M.join(*s), d * RADIUS, level(d), same(np.full(len(d), 1.0)), lambda phase: about(IN, 0.012 * np.sin(6 * TAU * phase + late))


def elephantwalk():
    """Elephants walking in line, each holding on to the one in front."""
    s = [loop_([(-64, 6), (-58, 38), (-30, 54), (6, 54), (32, 46), (44, 58), (66, 58), (80, 40), (80, 20), (70, 6), (58, 0), (44, 2), (38, -14), (34, -72), (12, -72), (10, -20), (-22, -22), (-28, -72), (-52, -72), (-54, -20)], 5.4)]
    s += [curve([(80, 30), (94, 4), (92, -26), (104, -38), (116, -30)], 5.4), loop_([(44, 52), (24, 48), (18, 22), (30, 2), (46, 10), (52, 32)], 4.4), eye(66, 38), curve([(72, 10), (88, -4), (104, -2)], 4), curve([(-64, 24), (-78, 10), (-80, -12)], 3.6), bar((-80, -12), (-84, -22), w=5)]
    s += [curve([(12, -20), (4, -44), (6, -66), (-6, -68)], 4), curve([(-26, -22), (-14, -46), (-20, -66), (-8, -68)], 4), *[bar((x, -66), (x + 3, -72), w=2.6) for x in (16, 24, -46, -38)]]
    d, i, rng = rows(36, 1333, 2, 4, 0.235)
    late = np.arange(len(d)) * 1.4
    return M.join(*s), d * RADIUS, level(d), same(np.full(len(d), 1.12)), lambda phase: about(IN, 0.045 * np.sin(3 * TAU * phase + late))


OUTINGS = {"Breakers": breakers, "Icicles": icicles, "Arches": arches, "Palmgrove": palmgrove, "Cactusrow": cactusrow, "Cartwheels": cartwheels, "Carpstreamers": carpstreamers, "Fans": fans, "Festmasks": festmasks,
           "Knotwork": knotwork, "Skiers": skiers, "Climbers": climbers, "Dancers": dancers, "Gables": gables, "Trams": trams, "Elephantwalk": elephantwalk}
