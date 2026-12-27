"""Walls that are one tall picture: the whole height of the cell is used, from under the floor to over the roof, and the picture stands four to six
times round. A beanstalk, the sea from top to bottom, everything under a house, a gorilla with a city, a way to the moon, a waterfall, a tree with a
village in it, snakes and ladders, a circus, a lighthouse, a marble run and a very tall pile of animals. They stand still: a wall this tall that
turned would turn the room."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .borders import deer, tree
from .friezes import bird, horse, line, lion, man, put, ringed, shape, soft, span, wheel
from .membranes import RADIUS, STILL
from .moving_walls import TAU, same


def tall(strokes, times, thick=1.9):
    """A picture on the ball itself: x runs round it and y up it, in units at the equator, so what is high up narrows with the ball."""
    tubes = []
    for p, closed, w in strokes:
        q = np.concatenate([p, p[:1]]) if closed else p
        cut = [q[:1]]
        for a, b in zip(q, q[1:]):
            n = max(1, math.ceil(np.linalg.norm(b - a) / 80.0))
            cut.append(a + (b - a) * (np.arange(1, n + 1) / n)[:, None])
        q = np.concatenate(cut)
        q = q[:-1] if closed else q
        q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > 0.2]]
        a, b = q[:, 0] / RADIUS, q[:, 1] / RADIUS
        up = lambda c: c / np.linalg.norm(c)
        c = RADIUS * np.column_stack([np.cos(b) * np.sin(a), np.sin(b), np.cos(b) * np.cos(a)])
        tubes.append(M.tube(c, thick * w, thick * w, up=up, sides=3 if closed or w < 4 else 4, closed=closed))
    piece = M.join(*tubes)
    t = TAU * np.arange(times) / times
    c, s, o, one = np.cos(t), np.sin(t), 0 * t, 0 * t + 1
    frames = np.stack([np.stack([c, o, s], 1), np.stack([o, one, o], 1), np.stack([-s, o, c], 1)], 1)
    return piece, np.zeros((times, 3)), frames, same(np.ones(times)), STILL(times)


def cloud(x, y, k=1.0):
    return put(soft((-80, 0), (-92, 22), (-62, 40), (-36, 60), (6, 58), (30, 40), (66, 40), (86, 18), (76, 0), closed=True, w=5), x, y, k)


def waves(x0, x1, y, deep, times, w=5.0, n=49, late=0.0):
    return line(*[(x, y + deep * math.sin(TAU * times * (x - x0) / (x1 - x0) + late)) for x in np.linspace(x0, x1, n)], w=w)


def fish(k=1.0):
    return soft((-34, 0), (-6, 18), (26, 13), (40, 0), (26, -13), (-6, -17), closed=True, w=4.6) + line((-30, 0), (-54, 18), (-50, -16), (-30, 0), w=4.4) + ringed(25, 3, 3, 3, 5) + soft((8, 13), (2, 0), (8, -12), w=3.2)


def beanstalk():
    """The beanstalk, somebody half way up it, and whose house that is at the top."""
    h = span(5) / 2
    y = np.linspace(-820, 640, 44)
    twist = lambda e: line(*[(e * (34 - 0.012 * (v + 820)) * math.sin(v / 78.0) + 26 * math.sin(v / 260.0), v) for v in y], w=7)
    s = twist(1) + twist(-1)
    for i, v in enumerate(np.linspace(-690, 560, 15)):
        e, x = (-1) ** i, 26 * math.sin(v / 260.0) + 26 * (-1) ** i
        k = 1.25 - 0.035 * i
        s += put(soft((0, 0), (40, 34), (92, 46), (142, 14), (104, -22), (46, -20), closed=True, w=5) + line((0, 0), (142, 14), w=3.6) + [q for u in (44, 78, 108) for q in line((u, 6), (u + 20, 26), w=3) + line((u, 6), (u + 22, -10), w=3)], x, v, k, flip=e < 0)
        if i % 3 == 1:
            s += put(soft((0, 0), (60, 30), (104, 14), (96, -20), (70, -14), (76, 4), w=4), x, v + 40, 1.0, flip=e > 0)
    s += put(ringed(0, 64, 11, 5, 10) + line((0, 53), (-4, 14), w=8) + line((-2, 46), (28, 66), (34, 92), w=5) + line((-2, 44), (20, 30), (34, 46), w=5) + line((-4, 14), (24, 6), (30, -18), w=5.4) + line((-4, 14), (4, -22), (24, -40), w=5.4) + line((-10, 72), (4, 88), (13, 70), w=4), -76, -110, 1.7)
    for x, v, k in ((-250, 640, 1.9), (0, 600, 2.2), (250, 640, 1.9), (-440, 560, 1.2), (430, 570, 1.25)):
        s += cloud(x, v, k)
    c = line((-190, 760), (-190, 960), w=6) + line((190, 760), (190, 960), w=6) + line((-120, 760), (-120, 890), (120, 890), (120, 760), w=6) + soft((-46, 760), (-46, 820), (0, 852), (46, 820), (46, 760), w=5.4)
    for x, top in ((-155, 960), (155, 960)):
        c += line((x - 48, top), (x, top + 120), (x + 48, top), (x - 48, top), w=5.4) + line((x, top + 120), (x, top + 160), w=4) + shape((x, top + 160), (x + 46, top + 148), (x, top + 134), w=4) + shape((x - 13, top - 90), (x + 13, top - 90), (x + 13, top - 45), (x - 13, top - 45), w=4)
    c += [q for x in (-96, -48, 0, 48, 96) for q in shape((x - 15, 890), (x + 15, 890), (x + 15, 916), (x - 15, 916), w=4.4)] + line((-120, 760), (-190, 760), w=5) + line((120, 760), (190, 760), w=5)
    c += ringed(0, 965, 44, 5.4, 14) + ringed(-15, 974, 6, 4, 6) + ringed(17, 974, 6, 4, 6) + soft((-20, 948), (0, 938), (22, 950), w=4.4) + soft((-44, 976), (-34, 1016), (0, 1008), (34, 1018), (44, 976), w=4.4) + line((-96, 916), (-60, 930), (-40, 940), w=5) + line((96, 916), (60, 930), (40, 940), w=5)     # he is in
    s += c + waves(-h, h, -820, 8, 4, 6)
    s += put(shape((-90, 0), (-90, 90), (90, 90), (90, 0), w=5) + line((-112, 84), (0, 176), (112, 84), w=5.6) + shape((-20, 0), (-20, 56), (16, 56), (16, 0), w=4.4) + [q for x in (-62, 40) for q in shape((x, 34), (x + 32, 34), (x + 32, 64), (x, 64), w=4) + line((x + 16, 34), (x + 16, 64), w=3)] + shape((40, 132), (40, 190), (66, 190), (66, 110), w=4.4) + soft((53, 196), (40, 220), (62, 240), (48, 268), w=4), -390, -812, 1.25)
    s += put(soft((-64, 46), (-60, 78), (-20, 82), (28, 80), (44, 96), (60, 98), (84, 84), (80, 74), (60, 74), (48, 58), (38, 44), (-40, 42), closed=True, w=5) + [q for x in (-54, -38, 26, 38) for q in line((x, 46), (x + 2, 0), w=5)] + soft((44, 96), (38, 110), (48, 116), w=4) + ringed(62, 86, 2.6, 3, 5) + soft((-30, 80), (-20, 62), (0, 66), (4, 80), w=4) + soft((-64, 72), (-78, 52), (-74, 30), w=4) + soft((-24, 42), (-14, 28), (0, 42), w=4), 330, -812, 1.7)
    return tall(s, 5)


def fathoms():
    """The sea from the top to the bottom, and who lives on which floor."""
    h = span(4) / 2
    s = waves(-h, h, 700, 16, 8, 6.4, 97) + waves(-h, h, 660, 12, 6, 4, 73)
    s += put(soft((-150, 60), (-130, 10), (-60, -14), (70, -14), (130, 12), (160, 66), closed=True, w=6) + shape((-60, 62), (-60, 120), (30, 120), (44, 62), w=5) + line((70, 62), (70, 220), w=5) + shape((70, 212), (128, 194), (70, 176), w=4.4) + [q for x in (-40, -8) for q in ringed(x, 92, 10, 4, 8)] + [q for x in (-90, -30, 30, 90) for q in ringed(x, 26, 9, 4, 8)], -430, 706, 1.25)
    s += line((-300, 690), (-292, 420), (-300, 150), w=3.6) + put(ringed(0, 110, 25, 5.4, 14) + ringed(8, 110, 12, 4, 10) + soft((-26, 86), (-34, 54), (-26, 18), (26, 18), (34, 54), (26, 86), closed=True, w=5) + line((-14, 18), (-20, -30), (-4, -36), w=5.4) + line((14, 18), (30, -22), (46, -22), w=5.4) + line((30, 70), (64, 50), (84, 70), w=5.4) + line((-30, 70), (-56, 92), (-40, 116), w=5.4), -300, 20, 1.2)
    s += [q for x, y, k, f in ((60, 560, 1.2, 0), (150, 520, 1.1, 0), (130, 590, 1.0, 0), (230, 570, 1.2, 0), (230, 500, 1.0, 0), (310, 535, 1.1, 0), (-560, 480, 1.6, 1), (-660, 420, 1.3, 1), (520, 330, 1.7, 1)) for q in put(fish(), x, y, k, flip=bool(f))]
    whale = soft((-260, 40), (-190, 30), (-90, 70), (40, 92), (170, 78), (240, 30), (236, -20), (180, -52), (60, -58), (-60, -30), (-190, 10), closed=True, w=6.4) + soft((-256, 40), (-310, 86), (-352, 80), (-312, 44), (-350, 4), (-306, 2), (-250, 28), w=5.4) + soft((238, -8), (170, -16), (110, 4), w=4.6) + ringed(150, 16, 5, 4, 7) + [q for d in range(6) for q in soft((228 - 18 * d, -22 - 3 * d), (140 - 14 * d, -34 - 2 * d), (40 - 10 * d, -48 + 3 * d), w=3)][:12] + soft((60, -30), (30, -110), (-10, -120), (10, -40), w=5)
    s += put(whale, 420, 130, 1.15, flip=True)
    for x, y, k in ((-640, 180, 1.2), (-540, 70, 0.8), (60, 330, 1.0)):                    # jellies
        s += put(soft((-50, 0), (-46, 40), (0, 64), (46, 40), (50, 0), w=5.4) + soft((-50, 0), (-34, 10), (-17, 0), (0, 10), (17, 0), (34, 10), (50, 0), w=4.4) + [q for i, u in enumerate((-36, -18, 0, 18, 36)) for q in soft((u, 2), (u + 12, -40), (u - 10, -84), (u + 8, -130 - 14 * (i % 2)), w=3.6)], x, y, k)
    squid = soft((-40, 0), (-46, 70), (-30, 160), (0, 214), (30, 160), (46, 70), (40, 0), w=6) + soft((-32, 150), (-84, 150), (-14, 210), w=5) + soft((32, 150), (84, 150), (14, 210), w=5) + ringed(-22, 22, 13, 4.6, 10) + ringed(22, 22, 13, 4.6, 10) + ringed(-22, 22, 4, 4, 6) + ringed(22, 22, 4, 4, 6)
    squid += [q for i, u in enumerate(np.linspace(-34, 34, 6)) for q in soft((u, 0), (u * 1.8, -60), (u * 1.3 + 14 * (-1) ** i, -130), (u * 2.3, -190 + 10 * (i % 2)), w=5)] + [q for e in (-1, 1) for q in soft((e * 20, 0), (e * 100, -80), (e * 70, -190), (e * 116, -260), w=4) + soft((e * 116, -260), (e * 136, -292), (e * 108, -310), (e * 98, -276), closed=True, w=4)]
    s += put(squid, -110, -370, 1.2, turn=0.35)
    lamp = soft((-80, 0), (-60, 54), (10, 72), (70, 40), (84, 6), (40, -4), (78, -28), (30, -62), (-50, -50), closed=True, w=6) + line((84, 6), (72, -8), (64, 4), (52, -8), (44, 0), w=4) + line((78, -28), (68, -12), (58, -26), (48, -10), w=4) + ringed(34, 34, 8, 4.4, 8) + soft((20, 70), (44, 130), (100, 128), (116, 96), w=4.4) + ringed(116, 82, 14, 5, 10) + [q for a in np.arange(8) * TAU / 8 for q in line((116 + 21 * math.cos(a), 82 + 21 * math.sin(a)), (116 + 33 * math.cos(a), 82 + 33 * math.sin(a)), w=3)] + line((-78, 4), (-124, 40), (-116, -34), (-78, 4), w=5)
    s += put(lamp, 380, -330, 1.4) + put(fish(), 640, -280, 1.0, flip=True)
    s += line((-h, -760), (-700, -740), (-560, -770), (-470, -700), (-430, -560), (-380, -560), (-350, -690), (-240, -770), (0, -790), (180, -760), (330, -790), (520, -760), (640, -780), (h, -760), w=6)
    s += [q for d in (-24, 0, 26) for q in soft((-405 + d, -556), (-400 + 1.6 * d, -500), (-420 + 1.8 * d, -440), (-390 + 2.4 * d, -380), w=4.4)]
    s += [q for x, l in ((-620, 120), (-590, 170), (-560, 100), (-660, 90)) for q in line((x, -762), (x + 6, -762 + l), w=6) + soft((x + 6, -762 + l), (x - 14, -742 + l), (x + 6, -730 + l), (x + 26, -742 + l), closed=True, w=4)]
    s += put(soft((-60, 0), (-64, 36), (-20, 58), (30, 54), (62, 30), (58, 0), closed=True, w=5) + [q for e in (-1, 1) for q in soft((e * 56, 24), (e * 100, 44), (e * 112, 84), w=5) + soft((e * 112, 84), (e * 92, 108), (e * 104, 124), (e * 134, 112), (e * 128, 84), w=4.6) + [p for i in range(3) for p in line((e * (30 + 14 * i), 2), (e * (56 + 20 * i), 14), (e * (64 + 24 * i), -16), w=4)]] + line((-18, 56), (-22, 76), w=4) + line((16, 56), (22, 76), w=4), 160, -756, 1.1)
    s += put([q for a in np.arange(5) * TAU / 5 + 0.3 for q in line((14 * math.cos(a - 0.6), 14 * math.sin(a - 0.6)), (56 * math.cos(a), 56 * math.sin(a)), (14 * math.cos(a + 0.6), 14 * math.sin(a + 0.6)), w=4.6)], 470, -720, 1.0)
    return tall(s, 4)


def downbelow():
    """One small house, and everything there is underneath it."""
    h = span(5) / 2
    s = waves(-h, h, 560, 6, 3, 6.4)
    s += put(shape((-90, 0), (-90, 90), (90, 90), (90, 0), w=5) + line((-112, 84), (0, 176), (112, 84), w=5.6) + shape((-20, 0), (-20, 56), (16, 56), (16, 0), w=4.4) + [q for x in (-68, 36) for q in shape((x, 34), (x + 32, 34), (x + 32, 64), (x, 64), w=4)] + shape((40, 132), (40, 190), (66, 190), (66, 110), w=4.4) + soft((53, 196), (40, 226), (62, 250), (46, 286), w=4), -120, 564, 1.4)
    s += put(tree(1), 330, 562, 1.7) + put(tree(0), -540, 562, 1.3) + put(man(0.3, ((14, 40), (26, 34))), 130, 562, 1.8) + line((176, 564), (164, 690), w=4) + [q for x in np.linspace(-700, 700, 21) for q in line((x, 566), (x - 5, 584), w=3) + line((x + 8, 566), (x + 14, 588), w=3)]
    s += soft((330, 562), (310, 480), (350, 420), (320, 360), w=5) + soft((330, 560), (390, 470), (450, 440), w=5) + soft((330, 560), (270, 490), (230, 470), w=5)
    s += waves(-h, h, 330, 14, 2, 4.6, late=0.6) + waves(-h, h, 60, 18, 2, 4.6, late=1.7) + waves(-h, h, -240, 20, 3, 5, late=0.4) + waves(-h, h, -560, 16, 4, 5.4, late=2.0)
    s += put(soft((-60, 0), (-20, -14), (30, -10), (70, 8), w=4.4) + soft((-46, 6), (-40, 38), (-8, 50), (30, 40), (50, 14), (24, -2), (-20, -6), closed=True, w=5) + ringed(56, 16, 5, 4, 6) + [q for e in (0, 1) for q in line((34, 2 + 34 * e), (58, -10 + 60 * e), w=4)], -300, 420, 1.3) + soft((-420, 556), (-400, 480), (-340, 430), w=4) + [q for x, y in ((-60, 440), (80, 400), (560, 430)) for q in soft((x - 40, y), (x - 20, y + 15), (x, y - 5), (x + 20, y + 13), (x + 42, y), w=7)]
    am = [(r * math.cos(t), r * math.sin(t)) for r, t in zip(np.linspace(100, 7, 44), np.linspace(0, 5.6 * math.pi, 44))]    # ammonites
    s += [q for x, y, k in ((-520, 190, 1.0), (560, 210, 0.75), (-60, 170, 0.55)) for q in put(soft(*am, w=5, n=2) + [p for i in range(0, 30, 2) for p in line(tuple(np.array(am[i]) * 0.98), tuple(np.array(am[min(43, i + 14)]) * 1.06), w=3)], x, y, k)]
    tri = soft((-44, 40), (-60, 74), (0, 100), (60, 74), (44, 40), closed=True, w=5) + soft((-44, 40), (-36, -20), (0, -80), (36, -20), (44, 40), w=5) + [q for i in range(7) for q in soft((-42 + 5 * i, 28 - 15 * i), (0, 34 - 15 * i), (42 - 5 * i, 28 - 15 * i), w=3.4)] + ringed(-26, 72, 8, 4, 7) + ringed(26, 72, 8, 4, 7) + line((-13, 38), (-8, -66), w=3) + line((13, 38), (8, -66), w=3)
    s += put(tri, 190, 200, 1.0, turn=0.4) + put(tri, 380, 160, 0.6, turn=-0.7)
    y = -90                                                                               # and somebody larger
    s += soft((-640, y - 40), (-520, y + 20), (-380, y + 60), (-220, y + 66), (-80, y + 30), (40, y + 26), (150, y + 66), (230, y + 82), w=6) + [q for x in np.linspace(-430, -170, 9) for q in soft((x, y + 62 - 0.0009 * (x + 290) ** 2), (x + 26, y + 8), (x + 2, y - 54 + 0.0024 * (x + 300) ** 2), w=4.6)]
    s += [q for x in np.linspace(-620, 190, 30) for q in line((x, np.interp(x, (-640, -520, -380, -220, -80, 40, 150, 230), (y - 40, y + 20, y + 60, y + 66, y + 30, y + 26, y + 66, y + 82)) - 9), (x, np.interp(x, (-640, -520, -380, -220, -80, 40, 150, 230), (y - 40, y + 20, y + 60, y + 66, y + 30, y + 26, y + 66, y + 82)) + 13), w=3.4)]
    s += put(soft((0, 0), (14, 52), (70, 72), (150, 50), (224, 30), (232, 8), (150, 4), (60, -8), closed=True, w=5.6) + soft((40, -10), (120, -34), (216, -22), (222, -10), w=5.2) + ringed(58, 38, 13, 4.4, 10) + ringed(196, 28, 5, 3.6, 6) + [q for x in range(90, 224, 17) for q in line((x, 4), (x + 5, -12), (x + 11, 5), w=3.4)], 220, y + 60, 1.05)
    s += line((-400, y + 40), (-360, y - 60), (-420, y - 110), (-370, y - 128), w=6) + line((-190, y + 50), (-150, y - 50), (-200, y - 104), (-150, y - 122), w=6)
    rng = np.random.default_rng(1801)                                                     # stones, then heat
    for x, yy, r in zip(np.linspace(-660, 660, 12), rng.uniform(-470, -340, 12), rng.uniform(24, 58, 12)):
        a = np.arange(6) * TAU / 6 + rng.uniform(0, 1)
        q = rng.uniform(0.7, 1.1, 6)
        s += shape(*zip(x + r * q * np.cos(a), yy + r * q * np.sin(a)), w=4.6) + line((x + r * q[0] * math.cos(a[0]), yy + r * q[0] * math.sin(a[0])), (x, yy), (x + r * q[2] * math.cos(a[2]), yy + r * q[2] * math.sin(a[2])), w=3.4) + line((x, yy), (x + r * q[4] * math.cos(a[4]), yy + r * q[4] * math.sin(a[4])), w=3.4)
    s += [q for i, x in enumerate(np.linspace(-h, h, 10)[:-1] + h / 9) for q in soft((x - 70, -900), (x - 50, -760), (x - 70, -680 - 30 * (i % 2)), (x - 10, -740), (x + 6, -640 + 40 * (i % 2)), (x + 30, -760), (x + 74, -700), (x + 60, -900), w=5.4)] + waves(-h, h, -900, 12, 6, 6) + waves(-h, h, -960, 10, 5, 5)
    return tall(s, 5)


def kingofthecity():
    """A city at night, a gorilla on the tallest thing in it, and the aeroplanes, who are being very rude."""
    h = span(5) / 2
    def block(x, w, y1, nx, ny, top=0):
        s = line((x - w, -800), (x - w, y1), (x + w, y1), (x + w, -800), w=5.6)
        for i in range(nx):
            for j in range(ny):
                if (3 * i + 5 * j + int(x)) % 7 > 1:
                    a, b = x - w + 2 * w * (i + 0.5) / nx, y1 - 46 - j * (y1 + 800 - 70) / ny
                    s += shape((a - 0.26 * 2 * w / nx, b - 15), (a + 0.26 * 2 * w / nx, b - 15), (a + 0.26 * 2 * w / nx, b + 15), (a - 0.26 * 2 * w / nx, b + 15), w=3.4)
        if top == 1:
            s += put(line((-34, 0), (-30, 44), w=4.4) + line((34, 0), (30, 44), w=4.4) + shape((-44, 44), (-44, 110), (44, 110), (44, 44), w=5) + line((-52, 110), (0, 146), (52, 110), w=5) + line((-44, 78), (44, 78), w=3.4), x, y1, 0.9)
        elif top == 2:
            s += line((x, y1), (x, y1 + 150), w=4.4) + line((x - 26, y1 + 60), (x + 26, y1 + 60), w=3.6) + line((x - 16, y1 + 100), (x + 16, y1 + 100), w=3.6)
        return s
    s = block(-650, 88, -260, 3, 7, 1) + block(-452, 90, 20, 3, 10) + block(-262, 78, -330, 3, 6, 2) + block(262, 82, -180, 3, 8, 1) + block(462, 96, 90, 4, 11, 2) + block(664, 82, -380, 3, 5)
    s += line((-130, -800), (-130, 120), (-96, 120), (-96, 300), (-60, 300), (-60, 420), (-28, 420), (-28, 470), (28, 470), (28, 420), (60, 420), (60, 300), (96, 300), (96, 120), (130, 120), (130, -800), w=6.4) + [q for i in range(13) for x in (-90, -45, 0, 45, 90) for q in line((x, 80 - 66 * i), (x, 44 - 66 * i), w=7) if (i * 3 + int(x) // 45) % 5] + [q for i in range(3) for x in (-56, 0, 56) for q in line((x, 270 - 54 * i), (x, 240 - 54 * i), w=6)] + line((0, 470), (0, 960), w=5)
    ape = soft((-54, 0), (-74, 70), (-62, 150), (-30, 186), (30, 186), (62, 150), (72, 70), (54, 0), w=6.4) + soft((-40, 182), (-46, 226), (-24, 262), (18, 262), (44, 226), (38, 182), w=6) + soft((-26, 214), (0, 188), (28, 214), (18, 234), (-14, 234), closed=True, w=4.6) + ringed(-13, 240, 5, 4, 6) + ringed(15, 240, 5, 4, 6) + line((-14, 210), (0, 204), (16, 211), w=4)
    ape += soft((-60, 156), (-130, 190), (-168, 262), (-150, 330), w=10) + ringed(-146, 346, 16, 6, 9) + soft((60, 150), (110, 110), (84, 70), (26, 74), w=10) + soft((-52, 6), (-86, -30), (-50, -62), (-18, -50), w=9) + soft((52, 6), (84, -30), (48, -62), (16, -50), w=9) + soft((-34, 130), (0, 112), (34, 130), w=4.4) + soft((-20, 76), (0, 66), (22, 76), w=4)
    s += put(ape, 0, 536, 1.05)
    plane = soft((-80, 0), (-60, 14), (40, 16), (70, 6), (66, -10), (20, -16), (-60, -6), closed=True, w=5) + line((-20, 44), (56, 50), w=6) + line((-24, -22), (52, -18), w=6) + line((-6, 45), (-8, -20), w=3.6) + line((40, 48), (38, -18), w=3.6) + line((-80, 0), (-100, 34), (-74, 8), w=4.6) + line((78, 38), (76, -26), w=4.4) + ringed(14, -34, 9, 4, 8) + ringed(4, 26, 8, 4, 7)
    s += put(plane, -340, 640, 1.25, turn=-0.12) + put(plane, 350, 760, 1.15, flip=True, turn=0.2) + put(plane, 420, 480, 0.95, flip=True, turn=-0.1) + put(plane, -390, 380, 0.85, turn=0.25)
    s += [q for a, b in (((-215, 624), (-150, 632)), ((-128, 634), (-96, 638)), ((240, 742), (170, 728))) for q in line(a, b, w=3.4)] + ringed(560, 900, 88, 6, 26) + [q for x, y, r in ((530, 920, 17), (590, 880, 24), (566, 940, 10)) for q in ringed(x, y, r, 4, 10)] + cloud(-560, 820, 1.2) + cloud(-120, 1010, 0.9) + line((-h, -800), (h, -800), w=6)
    for i, x in enumerate((-590, -420, -250, 250, 400, 560)):                              # below, leaving
        s += put(man(0.6, ((14, 60), (24, 82)) if i % 2 else ((-10, 62), (-20, 84))), x, -900, 1.15, flip=x < 0)
    return tall(s + line((-h, -902), (h, -902), w=5), 5)


def moonshot():
    """The way to the moon, with the one who has just set off and the one who is nearly there."""
    h = span(5) / 2
    s = line((-h, -780), (h, -780), w=6)
    rocket = soft((-44, 0), (-50, 110), (-46, 240), (-26, 330), (0, 380), (26, 330), (46, 240), (50, 110), (44, 0), w=6.4) + line((-44, 0), (44, 0), w=5.6) + line((-49, 90), (49, 90), w=4.4) + line((-46, 240), (46, 240), w=4.4) + ringed(0, 285, 15, 5, 11) + shape((-48, 80), (-92, 10), (-90, -40), (-44, 6), w=5.4) + shape((48, 80), (92, 10), (90, -40), (44, 6), w=5.4) + line((0, 70), (0, -30), w=6) + soft((-28, 0), (-36, -26), (36, -26), (28, 0), w=5) + [q for y in (130, 160, 190) for q in line((-16, y), (16, y), w=4)]
    s += put(rocket, -330, -660, 1.0)
    g = line((-190, -780), (-190, -250), w=5.6) + line((-120, -780), (-120, -250), w=5.6) + line((-190, -250), (-155, -180), (-120, -250), w=5) + [q for i in range(9) for q in line((-190, -780 + 59 * i), (-120, -721 + 59 * i), w=3.6) + line((-190, -721 + 59 * i), (-120, -721 + 59 * i), w=3.6)] + [q for y in (-560, -430, -330) for q in line((-190, y), (-278, y), w=5)]
    s += g + [q for i, x in enumerate((-430, -385, -300, -260, -470, -225)) for q in put(soft((-34, 0), (-44, 28), (-14, 50), (20, 46), (40, 22), (32, 0), closed=True, w=4.6), x, -776, 0.8 + 0.1 * (i % 3))]
    s += [q for i, x in enumerate((60, 130, 196, 262, 330)) for q in put(man(0, ((14, 62), (26, 84)) if i % 2 else ((12, 40), (20, 50)), (None, "tall", None, "cone", None)[i]), x, -778, (1.6, 1.7, 1.0, 1.4, 1.7)[i], flip=True)] + put(tree(0), 520, -778, 1.2) + put(tree(1), 640, -778, 0.9)
    way = [(-330, -190), (-330, 0), (-290, 190), (-190, 380), (-40, 520), (110, 610)]
    s += [q for i, (a, b) in enumerate(zip(way, way[1:])) for t in (0.12, 0.55) for q in line(tuple(np.array(a) + t * (np.array(b) - a)), tuple(np.array(a) + (t + 0.24) * (np.array(b) - a)), w=5)]
    c = np.array([330, 790.0])
    s += ringed(*c, 210, 7, 44) + [q for x, y, r in ((-70, 60, 46), (60, -70, 58), (80, 90, 28), (-100, -80, 30), (-10, 10, 20), (0, 150, 22), (140, 20, 20)) for q in ringed(c[0] + x, c[1] + y, r, 4.6, max(9, r // 3), 0.9) + soft((c[0] + x - 0.6 * r, c[1] + y + 0.35 * r), (c[0] + x, c[1] + y + 0.62 * r), (c[0] + x + 0.6 * r, c[1] + y + 0.35 * r), w=3.4)]
    pod = shape((-46, 0), (-30, 66), (30, 66), (46, 0), w=5.6) + ringed(0, 36, 12, 4.6, 9) + line((-30, 66), (0, 92), (30, 66), w=5) + line((-40, 0), (-70, -50), (-84, -50), w=5) + line((40, 0), (70, -50), (84, -50), w=5) + line((0, 0), (-12, -34), (12, -34), (0, 0), w=4.4)
    s += put(pod, 80, 700, 1.0, turn=-0.7)
    saucer = soft((-80, 0), (-30, 20), (30, 20), (80, 0), (30, -20), (-30, -20), closed=True, w=5.4) + soft((-34, 20), (-24, 52), (24, 52), (34, 20), w=5) + ringed(0, 34, 8, 4, 7) + [q for x in (-46, 0, 46) for q in ringed(x, 0, 6, 4, 6)]
    s += put(saucer, -480, 700, 1.1, turn=0.2) + put(line((-70, 0), (70, 0), w=4) + shape((-24, -24), (24, -24), (24, 24), (-24, 24), w=5) + shape((-120, -20), (-50, -20), (-50, 20), (-120, 20), w=4.6) + shape((120, -20), (50, -20), (50, 20), (120, 20), w=4.6) + [q for x in (-97, -73, 73, 97) for q in line((x, -20), (x, 20), w=3.2)] + soft((-22, 40), (0, 26), (22, 40), w=4.4) + line((0, 26), (0, 50), w=3.6), 420, 300, 1.15, turn=0.4)
    s += put(soft((-20, 0), (-60, -30), (-160, -80), (-90, -20), (-150, 10), (-60, 24), closed=True, w=5) + ringed(10, 8, 30, 5.4, 14), -120, 880, 1.0, turn=0.5)
    rng = np.random.default_rng(1803)
    for x, y in zip(np.linspace(-690, 690, 22), rng.permutation(np.linspace(-60, 1010, 22))):
        if np.hypot(x - c[0], y - c[1]) > 250 and abs(x + 480) + abs(y - 700) > 170 and abs(x - 420) + abs(y - 300) > 200:
            r = rng.uniform(9, 21)
            s += line((x - r, y), (x + r, y), w=3.6) + line((x, y - r), (x, y + r), w=3.6)
    return tall(s + cloud(-560, -260, 1.2) + cloud(300, -330, 1.4) + cloud(620, -120, 0.9), 5)


def cataract():
    """A waterfall the height of the world, the salmon who mean to go up it and the bears who mean them to."""
    h = span(5) / 2
    s = line((-h, 620), (-520, 640), (-360, 610), (-250, 630), w=6.4) + line((250, 620), (380, 640), (540, 610), (h, 620), w=6.4)
    s += line((-250, 630), (-262, 420), (-236, 300), (-280, 120), (-250, -60), (-296, -240), (-270, -420), (-320, -560), w=6.4) + line((250, 620), (240, 440), (276, 270), (246, 80), (290, -90), (262, -300), (310, -440), (300, -560), w=6.4)
    s += [q for i, x in enumerate(np.linspace(-205, 205, 10)) for q in line(*[(x * (1 + 0.12 * (0.5 - v / 1200)) + 9 * math.sin(v / 90.0 + 2 * i), v) for v in np.linspace(600 - 25 * (i % 3), -520 + 35 * (i % 2), 15)], w=4.4 if i % 2 else 5.4)]
    s += [q for i, x in enumerate(np.linspace(-330, 330, 8)) for q in soft((x - 60, -590), (x - 54, -540), (x - 14, -510 + 14 * (i % 2)), (x + 34, -526), (x + 58, -590), w=5)]
    s += [q for j, y in enumerate((-640, -700, -770, -850)) for q in waves(-h, h, y, 12, 5 - j % 2, 5.4 - 0.4 * j, 61, late=j)] + [q for x, y in ((-390, 660), (-450, 700), (-120, 670), (20, 680), (150, 670)) for q in soft((x - 70, y), (x - 20, y + 10), (x + 30, y - 6), (x + 80, y + 4), w=4.4)]
    crag = lambda e: [q for y in (480, 250, 20, -210, -420) for q in line((e * 300, y), (e * 400, y - 34), (e * 470, y + 20), (e * 590, y - 20), (e * 700, y + 10), w=4.6) + line((e * 420, y - 26), (e * 440, y - 120), w=4) + line((e * 600, y - 14), (e * 580, y - 100), w=4)]
    s += crag(1) + crag(-1)
    salmon = soft((-64, 0), (-14, 24), (40, 20), (70, 2), (44, -16), (-14, -20), closed=True, w=5.4) + line((-58, 0), (-96, 30), (-88, -28), (-58, 0), w=5) + ringed(48, 6, 4, 4, 6) + soft((30, 18), (22, 0), (30, -16), w=4) + line((-8, 24), (6, 42), (20, 23), w=4.4) + [q for x in (-26, -6, 12) for q in soft((x, 12), (x + 8, 2), (x, -10), w=3)]
    s += put(salmon, -90, 130, 1.25, turn=1.2) + put(salmon, 100, -120, 1.35, turn=1.45) + put(salmon, -60, -350, 1.4, turn=1.1) + put(salmon, 130, 330, 1.05, turn=1.75)
    bear = soft((-110, 40), (-116, 96), (-70, 128), (0, 122), (50, 128), (74, 146), (92, 168), (112, 158), (132, 136), (158, 122), (152, 106), (118, 102), (96, 82), (80, 56), (40, 48), (-40, 46), closed=True, w=6.4) + soft((84, 160), (76, 180), (96, 184), (102, 166), w=5) + ringed(120, 138, 4, 4, 6) + [q for x in (-94, -62, 34, 62) for q in line((x, 52), (x + 4, 0), (x + 26, 0), w=7)]
    s += put(bear, 470, -556, 1.15, flip=True) + put(bear, -520, -556, 0.95)
    s += line((290, -556), (h, -552), w=6) + line((-h, -552), (-316, -556), w=6) + [q for x, k, i in ((-640, 1.35, 0), (-520, 1.6, 0), (-400, 1.2, 0), (360, 1.2, 0), (470, 1.7, 0), (620, 1.4, 0)) for q in put(tree(i), x, 630, k)]
    s += [q for r in (560, 600, 640) for q in line(*[(r * math.cos(a) * 0.9, -560 + r * math.sin(a) * 0.62) for a in np.linspace(0.35, math.pi - 0.35, 25)], w=3.6)] + put(bird(1, 1), 380, 210, 2.2) + put(bird(1, 1), -440, 330, 1.8, flip=True)
    return tall(s, 5)


def treetown():
    """One tree, and the whole town that lives in it."""
    h = span(5) / 2
    s = soft((-150, -800), (-110, -620), (-100, -300), (-112, 0), (-90, 240), (-70, 430), w=7) + soft((150, -800), (112, -620), (100, -300), (110, 0), (92, 240), (70, 430), w=7) + soft((-150, -800), (-290, -850), (-420, -840), w=6.4) + soft((150, -800), (280, -850), (430, -835), w=6.4) + soft((-40, -800), (-60, -870), (-150, -910), w=6) + soft((40, -800), (70, -880), (170, -910), w=6)
    boughs = [((-108, -330), (-260, -300), (-470, -230)), ((106, -190), (280, -150), (500, -90)), ((-108, 20), (-280, 70), (-520, 120)), ((100, 160), (300, 220), (520, 290)), ((-84, 300), (-240, 400), (-420, 470))]
    s += [q for a, b, c in boughs for q in soft(a, b, c, w=7) + soft((a[0], a[1] - 44), (b[0], b[1] - 30), c, w=6)]
    for x, y, r in ((-420, 640, 150), (-190, 760, 175), (60, 830, 180), (300, 740, 170), (500, 560, 150), (-560, 300, 110), (620, 370, 100), (-590, -190, 90), (600, -60, 85)):      # leaves, by the cloud
        a = np.arange(11) * TAU / 11
        s += soft(*[(x + r * (1 + 0.10 * (-1) ** i) * math.cos(b), y + 0.72 * r * (1 + 0.10 * (-1) ** i) * math.sin(b)) for i, b in enumerate(a)], closed=True, w=5.4) + [q for i in range(4) for q in soft((x - 0.5 * r + 0.3 * r * i, y - 0.1 * r + 0.2 * r * (i % 2)), (x - 0.38 * r + 0.3 * r * i, y + 0.10 * r + 0.2 * r * (i % 2)), (x - 0.24 * r + 0.3 * r * i, y - 0.1 * r + 0.2 * r * (i % 2)), w=3.6)]
    def hut(k=0):
        q = shape((-62, 0), (-62, 82), (62, 82), (62, 0), w=5) + line((-86, 74), (0, 156), (86, 74), w=5.6) + shape((-14, 0), (-14, 50), (16, 50), (16, 0), w=4.4) + shape((-50, 30), (-26, 30), (-26, 58), (-50, 58), w=4) + shape((30, 30), (52, 30), (52, 58), (30, 58), w=4) + line((-84, 0), (84, 0), w=6) + line((-60, 0), (-30, -44), w=5) + line((60, 0), (30, -44), w=5)
        return q + (shape((34, 122), (34, 172), (54, 172), (54, 104), w=4.4) + soft((44, 178), (32, 200), (52, 220), w=3.8) if k else ringed(0, 104, 12, 4, 9))
    s += put(hut(1), -360, -216, 1.25) + put(hut(0), 390, -74, 1.2) + put(hut(1), -390, 146, 1.15) + put(hut(0), 370, 288, 1.1) + put(hut(1), -290, 470, 0.9)
    s += soft((-54, -800), (-54, -720), (0, -670), (54, -720), (54, -800), w=5.4) + ringed(30, -745, 5, 4, 6) + [q for y in (-520, -60, 330) for q in ringed(0, y, 34, 5, 14) + line((-34, y), (34, y), w=3.6) + line((0, y - 34), (0, y + 34), w=3.6)]
    def ladder(a, b, n):
        a, b = np.array(a, float), np.array(b, float); o = np.array([-(b - a)[1], (b - a)[0]]); o = o / np.linalg.norm(o) * 17
        return line(tuple(a - o), tuple(b - o), w=4) + line(tuple(a + o), tuple(b + o), w=4) + [q for t in (np.arange(n) + 0.5) / n for q in line(tuple(a + t * (b - a) - o), tuple(a + t * (b - a) + o), w=3.6)]
    s += ladder((-330, -800), (-330, -275), 13) + ladder((300, -120), (260, 200), 8) + ladder((-470, -40), (-440, 80), 4) + [q for t in np.linspace(0, 1, 13) for q in line((-270 + 560 * t, -216 + 140 * t - 90 * math.sin(math.pi * t)), (-270 + 560 * t, -166 + 140 * t - 80 * math.sin(math.pi * t)), w=3.4)]
    s += line(*[(-270 + 560 * t, -216 + 140 * t - 90 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 15)], w=5) + line(*[(-270 + 560 * t, -166 + 140 * t - 80 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 15)], w=4) + put(man(0.4, ((16, 40), (28, 52))), 20, -232, 1.35) + put(man(0, ((10, 60), (2, 84))), -330, -560, 1.35) + put(man(0.5, ((14, 40), (24, 30)), "tall"), 210, -800, 1.6) + put(man(0, ((-14, 58), (-26, 78)), "cone"), 460, -72, 1.0)
    s += line((520, 280), (520, 120), w=3.6) + line((564, 296), (564, 120), w=3.6) + line((510, 118), (574, 118), w=5) + put(ringed(2, 60, 8, 4.4, 9) + line((0, 52), (-2, 28), (20, 26), (30, 8), w=5.4) + line((0, 46), (16, 60), w=4), 540, 92, 1.0) + line((-h, -800), (-420, -806), w=5.6) + line((430, -806), (h, -800), w=5.6) + put(deer(1), 560, -802, 1.35, flip=True) + put(bird(1, 0), -560, -112, 1.4) + put(bird(1, 0), 230, 208, 1.3, flip=True)
    return tall(s, 5)


def snakesladders():
    """Snakes and ladders, and who is winning."""
    h = span(6) / 2
    n, m, w, y0 = 6, 10, 2 * h * 0.92 / 6, -870
    k = 1740 / m
    X = lambda i: -0.92 * h + w * i
    s = [q for i in range(n + 1) for q in line((X(i), y0), (X(i), y0 + m * k), w=4.4)] + [q for j in range(m + 1) for q in line((X(0), y0 + j * k), (X(n), y0 + j * k), w=4.4)]
    mid = lambda i, j: np.array([X(i) + w / 2, y0 + (j + 0.5) * k])
    s += [q for i in range(n) for j in range(m) if (i + j) % 2 == 0 for q in ringed(*(mid(i, j) + np.array([-0.34 * w, 0.32 * k])), 11, 3.4, 8)]
    for (a, b), (c, d) in (((0, 0), (1, 3)), ((4, 1), (5, 5)), ((2, 4), (0, 7)), ((3, 6), (4, 9)), ((1, 8), (0, 9))):
        p, q = mid(a, b), mid(c, d); o = np.array([-(q - p)[1], (q - p)[0]]); o = o / np.linalg.norm(o) * 30; r = int(np.linalg.norm(q - p) / 62)
        s += line(tuple(p - o), tuple(q - o), w=7) + line(tuple(p + o), tuple(q + o), w=7) + [t for u in (np.arange(r) + 0.5) / r for t in line(tuple(p + u * (q - p) - o), tuple(p + u * (q - p) + o), w=6)]
    for (a, b), (c, d), bend in (((5, 9), (3, 3), 4), ((1, 6), (3, 1), 3), ((2, 9), (1, 5), 3), ((5, 3), (4, 0), 2)):   # head, tail
        p, q = mid(a, b), mid(c, d); o = np.array([-(q - p)[1], (q - p)[0]]); o /= np.linalg.norm(o)
        c_ = [p + (q - p) * u + o * 46 * math.sin(math.pi * bend * u) * min(1, 6 * u) for u in np.linspace(0, 1, 36)]
        g = np.gradient(np.array(c_), axis=0); g /= np.linalg.norm(g, axis=1, keepdims=True); side = np.column_stack([-g[:, 1], g[:, 0]]); fat = 17 * (1 - np.linspace(0, 1, 36) ** 2.2)[:, None]
        s += line(*map(tuple, np.array(c_) + side * fat), w=5.4) + line(*map(tuple, np.array(c_) - side * fat), w=5.4) + [t for i in range(4, 32, 3) for t in line(tuple(c_[i] + side[i] * fat[i]), tuple(c_[i + 1]), tuple(c_[i] - side[i] * fat[i]), w=3.6)]
        t = math.atan2(-g[0][1], -g[0][0])
        s += put(soft((-6, -18), (20, -28), (52, -15), (62, 0), (52, 15), (20, 28), (-6, 18), w=5.6) + ringed(30, 14, 5, 4, 6) + ringed(30, -14, 5, 4, 6) + line((62, 0), (84, 0), (98, 10), w=4) + line((84, 0), (98, -10), w=4), *p, 1.0, turn=t)
    pawn = soft((-34, 0), (-22, 16), (-10, 56), (-18, 66), (18, 66), (10, 56), (22, 16), (34, 0), closed=True, w=5.6) + ringed(0, 86, 21, 5.6, 12)
    s += put(pawn, *(mid(2, 0) + (0, -60)), 1.1) + put(pawn, *(mid(5, 6) + (0, -60)), 1.1) + put(pawn, *(mid(3, 8) + (-10, -60)), 1.1)
    die = shape((-46, -46), (46, -46), (46, 46), (-46, 46), w=5.6) + shape((46, -46), (76, -22), (76, 68), (46, 46), w=5) + shape((-46, 46), (-14, 68), (76, 68), (46, 46), w=5) + [q for x, y in ((-24, -24), (24, -24), (0, 0), (-24, 24), (24, 24)) for q in ringed(x, y, 6, 5, 7)]
    s += put(die, *mid(2, 2), 0.95, turn=0.2)
    return tall(s, 6)


def bigtent():
    """Under the big top: the trapeze, the wire, the cannon, and a sea lion holding the whole thing together."""
    h = span(5) / 2
    s = [q for i in range(7) for q in soft((0, 1010), (-h + 2 * h * i / 6 * 0.96 + 0.02 * h, 800), (-h + 2 * h * i / 6, 640), w=5)] + [q for i in range(6) for q in soft((-h + 2 * h * i / 6, 640), (-h + 2 * h * (i + 0.5) / 6, 580), (-h + 2 * h * (i + 1) / 6, 640), w=5.4)] + line((-h, 640), (h, 640), w=5.4) + line((0, 1010), (0, 1070), w=5) + shape((0, 1070), (70, 1052), (0, 1030), w=4.6)
    s += [q for x in (-690, 690) for q in line((x, 640), (x, -780), w=8)]
    swing = lambda x, a: (x + 420 * math.sin(a), 620 - 420 * math.cos(a))
    for x, a in ((-330, -0.42), (290, 0.45)):                                              # the trapeze
        u = np.array(swing(x, a)); d = np.array([math.cos(a), math.sin(a)]) * 44
        s += line((x - 44, 610), tuple(u - d), w=3.6) + line((x + 44, 610), tuple(u + d), w=3.6) + line(tuple(u - 1.2 * d), tuple(u + 1.2 * d), w=6)
    flyer = ringed(0, 0, 15, 5.4, 10) + line((0, -14), (-6, -64), w=9) + line((-6, -64), (-40, -104), (-74, -92), w=6) + line((-6, -64), (-20, -116), (-50, -136), w=6)
    ux, uy = swing(-330, -0.42); vx, vy = swing(290, 0.45)
    s += line((ux - 20, uy), (ux + 6, uy - 58), w=5) + line((ux + 24, uy + 14), (ux + 16, uy - 58), w=5) + put(flyer, ux + 10, uy - 78, 1.05, turn=-0.25)
    s += put(ringed(0, 0, 15, 5.4, 10) + line((14, 2), (62, 8), w=9) + line((62, 8), (112, 22), (134, 4), w=6) + line((62, 8), (118, -6), (142, -18), w=6) + line((18, 8), (-12, 30), (-44, 34), w=5) + line((20, 0), (-10, -18), (-46, -14), w=5), -40, 330, 1.25, turn=0.15)
    s += put(line((-10, 0), (-8, -46), w=6) + line((12, 0), (12, -46), w=6) + soft((-14, 0), (0, 18), (14, 0), w=6) + line((2, -48), (4, -98), w=9) + ringed(5, -116, 15, 5.4, 10) + line((0, -94), (-34, -128), (-62, -120), w=5) + line((8, -94), (-10, -140), (-40, -146), w=5), vx, vy, 1.05, turn=0.3)
    s += line((-690, 60), (0, 36), (690, 60), w=5) + line((-690, 0), (-620, 0), (-620, 58), w=5) + line((690, 0), (620, 0), (620, 58), w=5)
    s += put(wheel(0, 34, 34, 5) + line((0, 34), (0, 90), w=5) + line((-14, 90), (16, 90), w=6) + ringed(4, 166, 15, 5.4, 10) + line((2, 150), (0, 94), w=9) + line((0, 94), (24, 70), (6, 40), w=6) + line((0, 94), (18, 60), (-4, 24), w=6) + line((-170, 128), (178, 134), w=4.4) + line((2, 142), (-40, 130), w=5) + line((2, 142), (44, 132), w=5) + line((-14, 180), (4, 204), (20, 178), w=5) + put(bird(1, 0), 160, 136, 0.9), -200, 44, 1.1) + put(lion(True), 330, 48, 0.72)
    seal = soft((-150, 0), (-90, 16), (-20, 20), (30, 60), (44, 130), (60, 170), (96, 182), (118, 168), (100, 150), (84, 120), (86, 50), (60, 6), (20, -6), (-60, -8), closed=True, w=6.4) + line((-150, 0), (-196, 26), (-184, -4), (-204, -20), (-150, -2), w=5.4) + soft((40, 40), (76, 0), (112, -8), w=6) + ringed(84, 166, 4, 4, 6) + line((108, 164), (134, 156), w=3) + line((108, 162), (134, 146), w=3)
    s += put(seal, -120, -600, 1.25) + ringed(20, -290, 74, 6, 22) + soft((-54, -290), (20, -262), (94, -290), w=4.6) + soft((20, -216), (-8, -290), (20, -364), w=4.6) + soft((20, -216), (48, -290), (20, -364), w=4.6)
    s += put(soft((-30, 0), (-36, 60), (-14, 92), (20, 92), (38, 58), (30, 0), w=5.6) + ringed(2, 122, 30, 5.6, 14) + ringed(2, 114, 8, 5, 8) + ringed(-10, 130, 4, 4, 6) + ringed(15, 130, 4, 4, 6) + soft((-14, 104), (2, 96), (18, 104), w=4.4) + soft((-28, 128), (-50, 140), (-40, 158), (-22, 146), w=4.6) + soft((32, 128), (54, 140), (44, 158), (26, 146), w=4.6) + line((-10, 152), (4, 190), (20, 150), w=5) + line((36, 74), (70, 96), (72, 130), w=5) + line((-34, 74), (-66, 90), (-70, 124), w=5) + [q for x, y in ((-70, 150), (-46, 200), (4, 224), (52, 204), (74, 156)) for q in ringed(x, y, 10, 4.6, 8)] + soft((-30, 0), (-60, -14), (-20, -20), (0, -4), w=5.4) + soft((30, 0), (62, -14), (22, -20), (0, -4), w=5.4), 20, -210, 0.9)     # the clown is on the ball
    s += shape((-190, -780), (110, -780), (60, -622), (-150, -622), w=6) + [q for x in (-90, -30, 30) for q in line((x - 10, -780), (x * 0.85 - 4, -622), w=3.8)]
    s += put(line((-84, -40), (90, 22), w=6.4) + line((-66, -88), (108, -30), w=6.4) + line((90, 22), (108, -30), w=6) + soft((-84, -40), (-110, -76), (-66, -88), w=6) + wheel(-20, -84, 44, 6), 400, -650, 1.25) + put(ringed(0, 0, 15, 5.4, 10) + line((-12, -6), (-52, -26), w=9) + line((-52, -26), (-88, -36), (-110, -52), w=6) + line((-52, -26), (-86, -52), (-98, -74), w=6) + line((8, 6), (44, 28), w=5) + line((-4, 6), (30, 40), w=5), 640, -470, 1.1)
    s += line((-h, -780), (h, -780), w=6.4) + [q for i, x in enumerate(np.linspace(-h, h, 14)[:-1] + h / 13) for q in ringed(x, -880 + 12 * (-1) ** i, 24, 5, 12) + soft((x - 44, -960), (x - 32, -916), (x + 32, -916), (x + 44, -960), w=5)] + put(horse(0), -510, -776, 1.45)
    return tall(s, 5)


def rocklight():
    """A lighthouse in the worst of it, its keeper at the rail, and something with arms."""
    h = span(5) / 2
    s = line((-92, -560), (-58, 360), w=6.6) + line((92, -560), (58, 360), w=6.6) + [q for y0, y1 in ((-500, -330), (-160, 10), (170, 320)) for q in line((-92 + 0.037 * (y0 + 560), y0), (92 - 0.037 * (y0 + 560), y0 + 40), w=5) + line((-92 + 0.037 * (y1 + 560), y1 - 40), (92 - 0.037 * (y1 + 560), y1), w=5) + [p for t in (0.2, 0.5, 0.8) for p in line((-88 + 176 * t, y0 + 40 * t + 8), (-82 + 164 * t, y1 - 40 + 40 * t - 8), w=3.4)]]
    s += line((-104, 360), (104, 360), w=7) + line((-104, 360), (-104, 410), (104, 410), (104, 360), w=4.6) + [q for x in np.linspace(-78, 78, 7) for q in line((x, 360), (x, 410), w=3.4)] + shape((-48, 364), (-48, 500), (48, 500), (48, 364), w=5.6) + line((-66, 500), (0, 590), (66, 500), (-66, 500), w=6) + line((0, 590), (0, 640), w=4.6) + ringed(0, 446, 24, 5.6, 14) + shape((-22, -560), (-22, -478), (22, -478), (22, -560), w=5) + [q for y in (-250, 80) for q in shape((-14, y), (14, y), (14, y + 40), (-14, y + 40), w=4.4)]
    s += [q for e in (-1, 1) for a, b in (((60, 466), (720, 620)), ((60, 440), (720, 300))) for q in line((e * a[0], a[1]), (e * b[0], b[1]), w=5)] + put(man(0, ((14, 58), (30, 66))), -82, 414, 1.0, flip=True)
    s += line((-330, -760), (-250, -640), (-190, -650), (-140, -560), (150, -560), (200, -630), (270, -640), (340, -760), w=6.4) + line((-190, -650), (-150, -730), w=4.4) + line((60, -560), (90, -680), (40, -750), w=4.4)
    def breaker(x, y, k, f=False):
        return put(soft((-190, 0), (-110, 30), (-40, 110), (40, 150), (110, 130), (126, 78), (90, 56), (64, 78), (82, 96), w=6.4) + soft((-70, 0), (0, 50), (50, 30), (70, -20), w=5) + soft((-130, 0), (-50, 60), (20, 104), (70, 108), w=4) + [q for a, b in ((130, 150), (150, 110), (100, 176), (60, 186)) for q in ringed(a, b, 7, 4, 6)], x, y, k, flip=f)
    s += breaker(-520, -700, 1.35) + breaker(520, -700, 1.35, True) + breaker(-300, -850, 1.0) + breaker(250, -860, 1.0, True) + [q for j, y in enumerate((-780, -880, -960)) for q in waves(-h, h, y, 16, 6 - j, 5.4, 61, late=2 * j)]
    arm = lambda x, y, k, f: put(soft((-60, -60), (-40, 90), (-90, 230), (-40, 350), (50, 360), (80, 290), (30, 250), (4, 290), w=7) + soft((30, -60), (40, 90), (-10, 220), (0, 262), w=6) + [q for u, v in ((8, 20), (14, 90), (-2, 150), (-26, 210), (-30, 270), (4, 326), (46, 314)) for q in ringed(u, v, 12, 4.4, 8)], x, y, k, flip=f)
    s += arm(-640, -560, 1.05, False) + arm(610, -540, 1.25, True)
    s += [q for x, y, k, f in ((-430, 60, 2.0, False), (-560, 180, 1.5, False), (390, 110, 1.8, True), (520, 0, 1.4, True), (-300, 220, 1.2, False)) for q in put(bird(1, 1), x, y, k, flip=f)]
    s += cloud(-480, 820, 2.0) + cloud(-120, 900, 1.8) + cloud(300, 830, 2.3) + cloud(620, 900, 1.5) + [q for x, y in ((-470, 800), (330, 810)) for q in line((x, y), (x - 40, y - 90), (x + 10, y - 100), (x - 50, y - 220), w=6)] + [q for i, x in enumerate(np.linspace(-690, 690, 20)) for q in line((x, 740 - 60 * (i % 3)), (x - 26, 660 - 60 * (i % 3)), w=3.2) if abs(x) > 130]
    return tall(s, 5)


def marblerun():
    """A marble run, with a good deal more run than marbles."""
    h = span(6) / 2
    s = [q for x in (-540, 540) for q in line((x, -900), (x, 900), w=7)]
    ball = lambda x, y, r=24: ringed(x, y, r, 6, 14) + soft((x - 0.5 * r, y + 0.2 * r), (x, y + 0.55 * r), (x + 0.4 * r, y + 0.35 * r), w=3.4)
    def chute(x0, y0, x1, y1):
        o = np.array([0, 40.0])
        return line((x0, y0), (x1, y1), w=7) + line((x0, y0 + o[1]), (x1, y1 + o[1]), w=4) + [q for t in np.linspace(0.06, 0.94, 7) for q in line((x0 + t * (x1 - x0), y0 + t * (y1 - y0)), (x0 + t * (x1 - x0), y0 + t * (y1 - y0) + 40), w=3.4)]
    s += soft((-120, 880), (-90, 800), (-26, 760), w=7) + soft((120, 880), (90, 800), (26, 760), w=7) + line((-120, 880), (120, 880), w=5) + line((-26, 760), (-26, 700), w=6) + line((26, 760), (26, 716), w=6) + [q for x, y in ((-50, 850), (4, 836), (56, 852), (-20, 800), (26, 794)) for q in ball(x, y, 21)]
    s += chute(-60, 690, 430, 610) + soft((430, 610), (510, 590), (516, 520), (440, 500), w=7) + chute(440, 500, -330, 400) + ball(170, 688) + ball(-90, 462) + ball(60, 482)
    a = np.linspace(math.pi / 2, math.pi / 2 + TAU, 27)                                   # over and round
    s += line((-330, 400), (-400, 384), w=7) + line(*[(-400 + 104 * math.cos(b), 280 + 104 * math.sin(b)) for b in a], w=7) + line(*[(-400 + 62 * math.cos(b), 280 + 62 * math.sin(b)) for b in a], w=4) + ball(-400 + 83, 280, 18) + ball(-400 - 60, 280 - 58, 18)
    s += chute(-400, 176, 60, 110) + ball(-200, 176)
    w = np.array([200, 40.0])                                                             # a wheel with buckets
    s += ringed(*w, 120, 6, 28) + ringed(*w, 20, 5, 10) + [q for b in np.arange(8) * TAU / 8 + 0.2 for q in line(tuple(w + 20 * np.array([math.cos(b), math.sin(b)])), tuple(w + 120 * np.array([math.cos(b), math.sin(b)])), w=4) + put(line((-24, 26), (-18, -8), (18, -8), (24, 26), w=5), *(w + 132 * np.array([math.cos(b), math.sin(b)])), 1.0)] + ball(*(w + np.array([134, 34])), 17) + ball(*(w + np.array([100, 116])), 17)
    s += chute(350, -100, -120, -190) + ball(120, -106) + [q for i in range(6) for q in line((-150 - 56 * i, -230 - 40 * i), (-206 - 56 * i, -230 - 40 * i), (-206 - 56 * i, -270 - 40 * i), w=7)] + ball(-232, -204) + ball(-346, -284) + soft((-486, -470), (-510, -520), (-460, -552), w=7)
    s += chute(-460, -552, 20, -610) + ball(-250, -540) + shape((60, -700), (100, -560), (200, -560), (240, -700), w=6) + [q for x, y in ((110, -676), (150, -680), (190, -676), (130, -644), (172, -642)) for q in ball(x, y, 18)]
    s += line((430, -800), (430, 640), w=5) + line((490, -800), (490, 640), w=5) + [q for y in np.arange(-770, 620, 110) for q in line((436, y), (484, y + 8), w=6) + ringed(460, y + 26, 15, 5, 10)] + ringed(460, -800, 38, 5.6, 14) + ringed(460, 654, 30, 5.6, 12)
    s += chute(240, -720, 430, -790) + line((-540, -900), (540, -900), w=7) + line((-540, 900), (540, 900), w=7) + put(ringed(0, 116, 26, 6, 13) + soft((-6, 90), (-26, 50), (-18, 6), w=9) + line((-6, 76), (34, 92), (62, 130), w=6.4) + line((-18, 6), (28, 10), (34, -46), w=7) + line((-18, 6), (6, -8), (0, -46), w=7) + line((-24, 128), (-6, 150), (22, 140), w=5), -240, -850, 1.35)
    return tall(s, 6)


def talltale():
    """Everybody on everybody's shoulders, to get one biscuit."""
    h = span(6) / 2
    s = []
    ele = soft((-190, 60), (-210, 190), (-120, 256), (20, 262), (110, 240), (150, 250), (196, 226), (212, 170), (198, 120), (220, 40), (246, 10), (232, -8), (196, 20), (168, 96), (130, 104), (110, 60), (0, 52), (-100, 50), closed=True, w=7) + soft((96, 236), (60, 220), (50, 150), (84, 116), (118, 140), (122, 200), w=5.6) + ringed(160, 196, 6, 5, 7) + soft((176, 108), (212, 104), (232, 124), w=5) + [q for x in (-176, -120, 40, 90) for q in line((x, 66), (x, 0), (x + 44, 0), (x + 44, 62), w=6)] + soft((-204, 170), (-238, 120), (-230, 70), w=5)
    bear = soft((-110, 40), (-116, 96), (-70, 128), (0, 122), (50, 128), (74, 146), (92, 168), (112, 158), (132, 136), (158, 122), (152, 106), (118, 102), (96, 82), (80, 56), (40, 48), (-40, 46), closed=True, w=6.4) + soft((84, 160), (76, 180), (96, 184), (102, 166), w=5) + ringed(120, 138, 4, 4, 6) + [q for x in (-94, -62, 34, 62) for q in line((x, 52), (x + 4, 0), (x + 26, 0), w=7)]
    pig = soft((-80, 40), (-84, 86), (-40, 108), (30, 104), (62, 96), (92, 90), (108, 74), (104, 56), (80, 48), (50, 34), (-30, 30), closed=True, w=6) + ringed(102, 66, 11, 4.6, 8) + soft((56, 98), (58, 120), (78, 98), w=4.6) + ringed(78, 82, 3.6, 3.6, 5) + soft((-82, 80), (-104, 92), (-96, 70), (-114, 72), w=4) + [q for x in (-62, -40, 26, 48) for q in line((x, 36), (x + 2, 0), w=6)]
    a = np.arange(15) * TAU / 15
    sheep = soft(*[((68 + 8 * (-1) ** i) * math.cos(b) - 6, 72 + (38 + 6 * (-1) ** i) * math.sin(b)) for i, b in enumerate(a)], closed=True, w=5.4) + soft((58, 90), (88, 98), (104, 76), (92, 60), (62, 66), w=5.4) + line((66, 94), (54, 104), w=5) + ringed(86, 82, 3.4, 3.6, 5) + [q for x in (-44, -26, 20, 38) for q in line((x, 34), (x, 0), w=5.4)]
    dog = soft((-60, 36), (-62, 62), (-20, 70), (30, 72), (46, 96), (70, 100), (98, 84), (94, 74), (70, 70), (56, 46), (20, 36), closed=True, w=5.6) + soft((50, 96), (34, 86), (38, 62), w=5) + ringed(70, 88, 3.4, 3.6, 5) + ringed(97, 80, 4, 4.4, 6) + soft((-60, 58), (-84, 82), (-78, 104), w=5) + [q for x in (-50, -34, 26, 40) for q in line((x, 40), (x, 0), w=5)]
    cat = soft((-34, 0), (-38, 44), (-12, 74), (10, 78), (22, 40), (26, 0), closed=True, w=5.4) + ringed(8, 98, 23, 5.4, 13) + line((-10, 112), (-10, 138), (4, 120), w=5) + line((12, 121), (26, 136), (27, 110), w=5) + ringed(1, 102, 3, 3.6, 5) + ringed(17, 102, 3, 3.6, 5) + line((28, 94), (48, 98), w=2.8) + line((28, 90), (48, 86), w=2.8) + soft((-34, 8), (-62, 10), (-70, 40), (-54, 52), w=5)
    hen = soft((-46, 60), (-40, 24), (0, 12), (34, 30), (36, 62), (44, 84), (30, 98), (14, 86), (8, 60), (-20, 50), closed=True, w=5.2) + soft((22, 98), (20, 112), (30, 104), (36, 112), (40, 96), w=4.4) + line((44, 88), (60, 82), (44, 78), w=4.4) + ringed(32, 88, 2.8, 3.4, 5) + soft((-24, 40), (0, 28), (18, 42), w=4.4) + line((-6, 14), (-8, 0), w=4.4) + line((10, 14), (12, 0), w=4.4)
    mouse = soft((-34, 4), (-30, 32), (0, 40), (24, 28), (42, 12), (20, 2), closed=True, w=5) + ringed(10, 40, 11, 4.6, 9) + ringed(26, 18, 2.6, 3.4, 5) + soft((-34, 8), (-60, 12), (-72, 34), w=4) + line((12, 34), (34, 62), w=4.6)
    y = -760
    for fig, k, dx, top, flip in ((ele, 1.25, -14, 258, False), (bear, 1.35, 12, 124, True), (pig, 1.4, -4, 104, False), (sheep, 1.3, 8, 112, True), (dog, 1.35, 0, 70, False), (cat, 1.2, 4, 118, True), (hen, 1.15, -4, 98, False), (mouse, 1.2, 0, 60, False)):
        s += put(fig, dx, y, k, flip=flip)
        y += k * top
    s += line((190, y + 44), (h * 0.96, y + 44), w=7) + line((300, y + 44), (300, y - 30), (420, y + 44), w=5) + put(soft((-52, 0), (-58, 96), (-40, 116), (40, 116), (58, 96), (52, 0), closed=True, w=6) + line((-46, 116), (46, 116), (40, 140), (-40, 140), (-46, 116), w=5.4) + ringed(0, 150, 9, 4.6, 8) + [q for u, v in ((-24, 30), (18, 26), (-4, 64), (28, 70)) for q in ringed(u, v, 20, 4.6, 11) + ringed(u - 5, v + 4, 2, 3, 5) + ringed(u + 7, v - 5, 2, 3, 5)], 320, y + 48, 1.0) + ringed(120, y - 4, 25, 5.4, 13) + [q for u, v in ((112, y + 4), (128, y - 12), (126, y + 8)) for q in ringed(u, v, 2.4, 3.4, 5)]
    s += line((-h, -760), (h, -760), w=6.4) + line((-h, -850), (h, -850), w=5) + [q for x in np.linspace(-h, h, 9)[:-1] for q in line((x, -760), (x, -850), w=4)] + put(shape((-60, 0), (-60, 130), (60, 130), (60, 0), w=5.6) + line((-60, 65), (60, 65), w=4) + line((0, 0), (0, 130), w=4) + soft((-84, 140), (-70, 60), (-86, -10), w=5) + soft((84, 140), (70, 60), (86, -10), w=5) + line((-92, 144), (92, 144), w=6) + ringed(28, 100, 15, 4, 11), -390, 120, 1.7)
    s += put(put(cat, 0, 0, 1.0), 440, -758, 1.3, flip=True) + put(soft((-70, 0), (-60, 14), (60, 14), (70, 0), closed=True, w=5) + line((-30, 14), (-30, 60), (30, 60), (30, 14), w=4), -470, -756, 1.0)
    return tall(s, 6)


MURALS = {"Beanstalk": beanstalk, "Fathoms": fathoms, "Downbelow": downbelow, "Kingofthecity": kingofthecity, "Moonshot": moonshot, "Cataract": cataract, "Treetown": treetown,
          "Snakesladders": snakesladders, "Bigtent": bigtent, "Rocklight": rocklight, "Marblerun": marblerun, "Talltale": talltale}
