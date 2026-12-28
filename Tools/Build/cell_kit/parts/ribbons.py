"""Twelve more walls that are one long picture going round, made as those in friezes.py and borders.py are: a sled and its dogs, monkeys on creepers, dinosaurs,
a circus arriving, a night with witches in it, fish each about to be eaten, a traffic jam, cranes over the reeds, wagons, penguins, a chase indoors,
and dolphins with a ship."""
from __future__ import annotations

import math

import numpy as np

from .borders import waves
from .friezes import band, bird, elephant, horse, line, lion, man, put, ringed, shape, soft, span, wheel
from .moving_walls import TAU


def ground(h, y=0.0, w=4.6):
    return line((-h, y), (h, y), w=w)


def quad(legs, w=4.4):
    return [q for leg in legs for q in line(*leg, w=w)]


def husky(k=0):
    """Ninety long, in harness, pulling."""
    s = soft((-40, 40), (-34, 54), (-8, 54), (16, 58), (30, 70), (42, 76), (60, 66), (58, 60), (44, 58), (34, 46), (22, 34), (-6, 36), (-28, 34), closed=True, w=4.6)
    s += line((36, 73), (36, 86), (44, 76), w=3.8) + ringed(48, 69, 1.8, 2.4, 5) + soft((-40, 48), (-54, 60), (-52, 74), (-40, 74), w=5)
    s += line((16, 58), (22, 34), w=3.2) + line((-8, 54), (-6, 36), w=3.2)
    legs = (((24, 38), (44, 26), (58, 32)), ((18, 36), (34, 16), (50, 14)), ((-26, 36), (-42, 20), (-60, 16)), ((-32, 40), (-52, 30), (-70, 30))), (((24, 38), (30, 20), (18, 2)), ((18, 36), (12, 18), (0, 6)), ((-26, 36), (-12, 20), (-14, 2)), ((-32, 40), (-26, 20), (-36, 2)))
    return s + quad(legs[k % 2], 4.2)


def sleddogs():
    """Five dogs, one sled, one person saying the word for stop."""
    W = span(8); h = W / 2
    s = ground(h) + [q for x in np.linspace(-h, h, 15)[:-1] for q in soft((x + 6, -10), (x + 20, -14), (x + 34, -10), w=2.8)]
    for i, x in enumerate((-60, 44, 148, 252, 356)):
        s += put(husky(i), x, 2, 1.1)
    s += line((-190, 40), (-60, 44), (44, 46), (148, 46), (252, 46), (356, 48), w=2.8)
    x = -300
    s += soft((x - 90, 8), (x + 96, 8), (x + 124, 20), (x + 122, 40), (x + 104, 44), w=5) + line((x - 78, 34), (x + 104, 34), w=5) + [q for d in (-66, -20, 30, 78) for q in line((x + d, 8), (x + d + 4, 34), w=3.6)] + soft((x - 74, 34), (x - 92, 74), (x - 104, 92), w=4.6) + line((x - 108, 92), (x - 84, 96), w=4.4)
    s += soft((x - 62, 36), (x - 58, 66), (x - 14, 74), (x + 40, 68), (x + 88, 56), (x + 96, 36), closed=True, w=4.4) + line((x - 34, 36), (x - 30, 72), w=3) + line((x + 14, 36), (x + 16, 72), w=3) + line((x + 60, 36), (x + 58, 64), w=3)
    s += put(man(0.2, ((14, 42), (26, 50))), x - 118, 10, 1.34) + put(ringed(0, 0, 13, 3.4, 12), x - 116, 94, 1.0)
    s += [q for x, k in ((-486, 0.86),) for q in put(line((0, 0), (0, 24), w=5) + soft((-44, 24), (-14, 56), (-32, 58), (-8, 88), (-22, 90), (0, 134), (22, 90), (8, 88), (32, 58), (14, 56), (44, 24), closed=True, w=4.4), x, 0, k)]
    s += [q for x, y in ((-170, 150), (-40, 172), (90, 140), (210, 166), (330, 150), (430, 176)) for a in (0, TAU / 6, TAU / 3) for q in line((x - 11 * math.cos(a), y - 11 * math.sin(a)), (x + 11 * math.cos(a), y + 11 * math.sin(a)), w=2.8)]
    return band(s, 8)


def monkey(up=0):
    """Hanging by one hand at (0, 0), seventy long."""
    s = line((0, 0), (-4, -22), (-10, -38), w=4.6) + ringed(4, -40, 10, 4.2, 10) + ringed(13, -44, 5, 3.2, 7) + ringed(-6, -36, 4, 3, 6) + soft((-10, -44), (-22, -62), (-20, -84), w=8)
    s += line((-12, -48), (18, -62), (36, -46 + 12 * up), w=4.4) + line((-20, -84), (0, -96), (-4, -116), (4, -118), w=4.6) + line((-22, -84), (-36, -98), (-52, -90), (-56, -96), w=4.6)
    return s + soft((-22, -82), (-46, -76), (-62, -56), (-52, -40), (-42, -50), w=3.8)


def monkeyvines():
    """The quick way through a wood, and what is dropped on the way."""
    W = span(8); h = W / 2
    top = lambda x: 176 + 9 * math.sin(4 * math.pi * (x + h) / W)
    s = line(*[(x, top(x)) for x in np.linspace(-h, h, 33)], w=6) + [q for x in np.linspace(-h, h, 25)[:-1] for q in soft((x, top(x)), (x + 12, top(x) + 18), (x + 30, top(x) + 16), (x + 14, top(x) + 4), closed=True, w=3.2)]
    for i, x in enumerate(np.linspace(-h, h, 9)[:-1] + 50):
        sag = 30 + 14 * (i % 3)
        s += soft((x - 60, top(x - 60)), (x - 30, top(x) - sag), (x + 24, top(x) - sag), (x + 62, top(x + 62)), w=3.8)
        s += [q for d in (-34, 30) for q in soft((x + d, top(x) - sag + 6), (x + d + 8, top(x) - sag - 8), (x + d + 2, top(x) - sag - 20), (x + d - 6, top(x) - sag - 8), closed=True, w=3)]
    for i, (x, y) in enumerate(((-380, 134), (-232, 142), (-92, 128), (66, 144), (214, 130), (352, 140))):
        s += put(monkey(i % 2), x, y, 1.02, turn=(0.24, -0.2, 0.05)[i % 3])
    s += put(soft((-14, 6), (-4, -8), (14, -8), (22, 4), (12, -1), (-4, -1), closed=True, w=3.4), 416, 40, 1.2) + put(soft((-14, 6), (-4, -8), (14, -8), (22, 4), (12, -1), (-4, -1), closed=True, w=3.4), 140, 16, 1.1, turn=0.9)
    s += [q for x in np.linspace(-h, h, 11)[:-1] for q in soft((x, -14), (x + 14, 22), (x + 40, 34), w=3.8) + soft((x + 4, -14), (x - 4, 18), (x - 24, 26), w=3.8)]
    return band(s, 8)


def dinosaurs():
    """On the way somewhere, all in good spirits. The small one is late."""
    W = span(6); h = W / 2
    s = ground(h) + [q for x in np.linspace(-h, h, 17)[:-1] for q in line((x + 10, 0), (x + 4, 20), w=3) + line((x + 12, 0), (x + 16, 24), w=3) + line((x + 14, 0), (x + 28, 16), w=3)]
    # the long one
    s += put(soft((-190, 34), (-130, 62), (-70, 92), (-10, 104), (40, 92), (74, 104), (104, 144), (126, 178), (150, 186), (172, 174), (170, 166), (146, 166), (132, 142), (112, 96), (84, 60), (40, 46), (-40, 46), (-84, 58), (-130, 48), closed=True, w=5.4) + ringed(154, 177, 2.4, 2.8, 5) + quad((((50, 54), (54, 26), (50, 0), (62, 0)), ((30, 48), (24, 22), (14, 0), (26, 0)), ((-44, 50), (-36, 24), (-42, 0), (-30, 0)), ((-60, 54), (-70, 26), (-82, 0), (-70, 0))), 5.6), 428, 2, 1.0)
    # three horns
    s += put(soft((-92, 36), (-66, 74), (-20, 90), (26, 82), (40, 62), (34, 34), (-10, 26), (-56, 30), closed=True, w=5.2) + soft((40, 88), (28, 112), (54, 118), (64, 88), (88, 66), (108, 48), (102, 40), (70, 40), (44, 48), closed=True, w=5) + line((66, 86), (106, 104), w=4.4) + line((74, 78), (116, 90), w=4.4) + line((94, 60), (104, 74), w=4) + ringed(76, 66, 2.4, 2.8, 5) + quad((((26, 40), (30, 20), (28, 0), (40, 0)), ((10, 32), (4, 16), (0, 0), (12, 0)), ((-46, 34), (-40, 16), (-44, 0), (-32, 0)), ((-62, 38), (-68, 18), (-74, 0), (-62, 0))), 5.4), 84, 2, 1.06)
    # plates
    s += put(soft((-120, 20), (-80, 44), (-46, 84), (0, 98), (40, 78), (66, 46), (92, 36), (104, 26), (92, 20), (60, 26), (20, 30), (-40, 32), (-78, 28), closed=True, w=5.2) + [q for x, y, a, k in ((-74, 54, 0.9, 0.8), (-52, 80, 0.7, 1.0), (-26, 96, 0.3, 1.25), (4, 101, 0.0, 1.35), (30, 90, -0.5, 1.1), (52, 68, -0.8, 0.8)) for q in put(shape((-11, 0), (-12, 18), (0, 34), (12, 18), (11, 0), w=3.8), x, y, k, turn=a)] + line((-104, 28), (-116, 46), w=4) + line((-94, 34), (-102, 54), w=4) + ringed(90, 31, 2, 2.6, 5) + quad((((34, 36), (40, 16), (38, 0), (50, 0)), ((18, 34), (12, 16), (10, 0), (22, 0)), ((-32, 36), (-24, 16), (-30, 0), (-18, 0)), ((-46, 38), (-54, 18), (-58, 0), (-46, 0))), 5.2), -124, 2, 1.0)
    # the one with the teeth
    s += put(soft((-150, 66), (-90, 72), (-40, 82), (10, 98), (32, 124), (44, 150), (66, 160), (98, 150), (112, 138), (108, 132), (76, 134), (60, 126), (56, 104), (34, 66), (6, 50), (-36, 54), (-90, 58), closed=True, w=5.4) + line((76, 134), (86, 122), (104, 120), (98, 114), (70, 114), (58, 118), w=4.4) + [q for x in (82, 90, 98, 105) for q in line((x - 3, 133), (x, 126), (x + 3, 134), w=2.6)] + ringed(72, 148, 2.6, 2.8, 5) + line((36, 86), (56, 80), (52, 70), w=4) + quad((((8, 54), (28, 34), (12, 14), (18, 0), (36, 0)), ((-14, 54), (-30, 36), (-14, 16), (-34, 4), (-20, 0))), 6), -392, 2, 1.04)
    # small and late
    s += put(soft((-50, 34), (-20, 38), (4, 46), (12, 62), (24, 68), (36, 60), (22, 56), (16, 40), (4, 30), (-16, 28), closed=True, w=4) + quad((((0, 32), (14, 18), (4, 8), (14, 0)), ((-8, 32), (-20, 18), (-28, 22))), 4), -596, 2, 1.0)
    for x, y, k in ((-250, 172, 1.0), (-20, 190, 0.8), (250, 176, 0.9)):                 # wings overhead
        s += put(shape((0, 6), (-26, 22), (-74, 14), (-34, 4), (-8, -6), (6, -4), (34, 8), (70, 22), (28, 24), w=4) + line((4, 2), (26, -6), (40, -8), w=4) + line((4, 4), (-10, 18), w=3.6), x, y, k)
    return band(s, 6)


def circusparade():
    """The circus, coming in by the high street."""
    W = span(6); h = W / 2
    s = ground(h)
    for i, (x, k) in enumerate(((-440, 1.0), (-262, 0.86), (-112, 0.72), (12, 0.56))):
        s += put(elephant(), x, 2, k) + put(line((-22, 116), (0, 122), (22, 116), w=3.6) + line((-16, 116), (-14, 96), (14, 96), (16, 116), w=3.6), x - 10, 0, k)
    s += put(man(0.2, ((14, 62), (28, 80)), "tall") + line((28, 80), (28, 46), w=3) + soft((-5, 50), (-12, 30), (-16, 16), w=3.6), 580, 2, 1.36)
    s += put(man(0, ((14, 62), (24, 70)), "cone") + line((0, 50), (-16, 60), (-24, 72), w=4) + [q for a in np.linspace(0.3, 2.84, 5) for q in ringed(26 * math.cos(a), 74 + 34 * math.sin(a), 5, 3, 7)], 478, 2, 1.24)
    x = 372                                                                             # one wheel
    s += wheel(x, 27, 25, 5) + line((x, 27), (x, 72), w=4.6) + line((x - 9, 74), (x + 9, 74), w=5) + ringed(x + 2, 128, 9, 4.2, 9) + line((x, 118), (x - 1, 76), w=6) + line((x - 1, 78), (x + 14, 56), (x + 4, 34), w=4.6) + line((x - 1, 78), (x + 10, 48), (x - 4, 20), w=4.6) + line((x, 112), (x + 34, 122), w=4) + line((x, 112), (x - 34, 118), w=4) + ringed(x + 38, 132, 9, 3.2, 8) + ringed(x - 38, 128, 9, 3.2, 8)
    x = 204                                                                             # the cage, and who is in it
    s += line((x - 92, 32), (x + 92, 32), w=5.6) + line((x - 92, 130), (x + 92, 130), w=5.6) + [q for d in np.linspace(-90, 90, 13) for q in line((x + d, 32), (x + d, 130), w=2.8)] + wheel(x - 56, 18, 18, 5) + wheel(x + 56, 18, 18, 5) + soft((x - 98, 132), (x - 60, 148), (x, 140), (x + 60, 148), (x + 98, 132), w=4.4) + put(lion(True), x - 8, 34, 0.72)
    s += [q for x in np.linspace(-h, h, 7)[:-1] for q in soft((x, 182), (x + 54, 158), (x + 109, 156), (x + 163, 158), (x + W / 6, 182), w=3.4) + [r for t in (0.2, 0.4, 0.6, 0.8) for r in shape((x + W / 6 * t - 9, 162), (x + W / 6 * t + 9, 162), (x + W / 6 * t, 142), w=3)]]
    return band(s, 6)


def witches():
    """A clear night, not much wind, and everybody going to the same place."""
    W = span(8); h = W / 2
    def witch(k):
        s = line((-96, 30), (74, 44), w=4.8) + [q for d in (-10, -4, 2, 8, 14) for q in line((-78, 32), (-128, 26 + d), w=3)] + line((-84, 24), (-82, 40), w=3.6)
        s += ringed(12, 96, 9, 4.2, 9) + line((20, 94), (30, 90), (20, 88), w=3.4) + line((-10, 104), (32, 100), w=4.6) + soft((-2, 103), (4, 124), (-6, 144), (-20, 142), w=4) + line((22, 101), (10, 126), (-6, 144), w=4)
        s += soft((8, 86), (-4, 66), (-14, 38), w=5) + soft((4, 84), (-30, 78), (-62, 54), (-74, 58), (-50, 38), (-20, 36), w=4) + line((4, 78), (24, 60), (36, 42), w=4.2) + line((-12, 38), (14, 26), (20, 8), (32, 8), w=4.6)
        if k % 2 == 0:
            s += put(soft((-14, 0), (-16, 18), (-4, 26), (8, 16), (10, 0), closed=True, w=3.6) + ringed(4, 32, 8, 3.6, 8) + line((-3, 38), (-3, 47), (3, 41), w=3) + line((6, 41), (12, 47), (12, 37), w=3) + soft((-14, 4), (-30, 8), (-32, 24), (-24, 30), w=3.4), -46, 36, 0.86)
        return s
    s = []
    for k, (x, y, q) in enumerate(((-330, 20, 0.94), (-108, 58, 0.78), (90, 4, 1.0), (330, 40, 0.86))):
        s += put(witch(k), x, y, q, turn=0.06 * (-1) ** k)
    a = np.linspace(0.62, TAU - 0.62, 15); b = np.linspace(TAU - 1.0, 1.0, 11)          # the moon
    s += [(np.concatenate([np.column_stack([210 + 40 * np.cos(a), 150 + 40 * np.sin(a)]), np.column_stack([228 + 26 * np.cos(b), 150 + 26 * np.sin(b)])]), True, 4.4)]
    s += [q for x, y, r in ((-440, 160, 9), (-220, 172, 7), (-20, 164, 9), (440, 160, 8), (-190, 14, 7), (210, 16, 8)) for q in line((x - r, y), (x + r, y), w=2.8) + line((x, y - r), (x, y + r), w=2.8)]
    for x, y, k in ((-410, 124, 1.0), (-4, 186, 0.8), (450, 116, 1.0)):
        s += put(soft((0, -2), (-12, 12), (-34, 10), (-24, 2), (-18, -6), (-8, -4), (0, -12), (8, -4), (18, -6), (24, 2), (34, 10), (12, 12), closed=True, w=3.4), x, y, k)
    s += line(*[(x, -26 + z) for x, z in zip(np.linspace(-h, h, 41), np.array([0, 0, 22, 22, 6, 6, 30, 44, 30, 6] * 4 + [0]) * 0.8)], w=4.4)
    return band(s, 8)


def fish(kind=0):
    """A hundred long, going right; the bigger the wider the mouth."""
    s = soft((-34, 2), (-14, 22), (16, 26), (38, 14), (48, 5), closed=False, w=5) + soft((-34, -2), (-14, -22), (16, -26), (34, -18), (42, -10), w=5) + line((48, 5), (24, -1), (42, -10), w=4.6)
    s += line((-34, 2), (-60, 24), (-52, 0), (-60, -24), (-34, -2), w=4.8) + ringed(24, 11, 4, 3.2, 7) + soft((-16, 21), (-4, 38), (12, 26), w=4) + soft((8, 14), (2, 0), (8, -16), w=3.2) + soft((-4, 0), (-20, -8), (-10, -14), w=3)
    if kind:
        s += [q for x, y in ((41, 3), (34, 1), (36, -7), (30, -4)) for q in line((x - 3, y), (x, y - 5 if y > 0 else y + 5), (x + 3, y + 1), w=2.4)]
    return s


def biggerfish():
    """There is always one."""
    W = span(6); h = W / 2
    s = []
    for x, y, k, t in ((-430, 82, 2.7, 1), (-196, 86, 1.6, 1), (-46, 80, 1.05, 0), (56, 86, 0.72, 0), (126, 82, 0.5, 0), (176, 84, 0.34, 0)):
        s += [(p, c, w / (k ** 0.45) if k > 1 else w * max(0.55, k ** 0.4) / k ** 0.05) for p, c, w in put(fish(t), x, y, k)]
    x = 330                                                                             # and there is somebody with a net
    s += soft((x - 108, 84), (x - 60, 128), (x + 30, 132), (x + 112, 108), w=5) + soft((x - 108, 84), (x - 60, 40), (x + 30, 36), (x + 112, 60), w=5) + ringed(x - 108, 84, 1, 3, 5) + soft((x - 106, 84), (x - 92, 118), (x - 78, 122), (x - 72, 84), (x - 78, 46), (x - 92, 50), closed=True, w=4)
    s += [q for d in np.linspace(-58, 96, 7) for q in soft((x + d, 128 - 0.13 * (d + 58)), (x + d + 8, 84), (x + d, 42 + 0.12 * (d + 58)), w=2.8)] + [q for y0, y1 in ((106, 98), (84, 84), (62, 70)) for q in line((x - 74, y0), (x + 110, y1), w=2.8)]
    s += line((x + 112, 108), (x + 150, 84), (x + 112, 60), w=4.6) + soft((x + 150, 84), (x + 210, 110), (x + 260, 176), w=4.4)
    s += [q for bx, by, r in ((-590, 40, 9), (-570, 66, 6), (-582, 100, 11), (-290, 164, 8), (-274, 182, 5), (-92, 140, 7), (12, 134, 5), (90, 118, 4), (560, 60, 8), (574, 88, 5), (540, 120, 10)) for q in ringed(bx, by, r, 3, 8)]
    s += waves(h, 196, 6, 12, 4) + [q for x in np.linspace(-h, h, 15)[:-1] for q in soft((x + 14, -20), (x + 6, 4), (x + 18, 22), (x + 10, 44 + 10 * math.sin(3 * x)), w=3.6)]
    return band(s, 6)


def trafficjam():
    """Nobody in it has moved since ten past eight, except round the pole."""
    W = span(6); h = W / 2
    s = ground(h, 0, 5) + [q for x in np.linspace(-h, h, 13)[:-1] for q in line((x + 20, -14), (x + 70, -14), w=3.4)]
    head = lambda x, y: ringed(x, y, 7, 3.4, 8)
    def car(k):
        r = soft((-74, 18), (-74, 40), (-46, 46), (-28, 70), (22, 70), (44, 46), (72, 40), (76, 18), w=5) + line((-74, 18), (76, 18), w=4.6) + line((-38, 46), (42, 46), w=3.4) + line((-2, 46), (-2, 69), w=3.4) + ringed(70, 32, 4, 3, 6)
        return r + wheel(-44, 14, 14, 3) + wheel(44, 14, 14, 3) + (head(14, 55) if k else head(12, 55) + head(-18, 54))
    s += put(car(0), -558, 2, 1.0) + put(line((-46, 72), (34, 72), w=3.4) + shape((-40, 74), (-40, 92), (-8, 92), (-8, 74), w=3.8) + shape((-4, 74), (-4, 86), (30, 86), (30, 74), w=3.8), -558, 2, 1.0)
    x = -374                                                                            # the bus
    s += shape((x - 94, 18), (x - 94, 156), (x + 88, 156), (x + 94, 140), (x + 94, 18), w=5.4) + line((x - 94, 88), (x + 94, 88), w=4) + [q for d in np.linspace(-84, 56, 5) for q in shape((x + d, 100), (x + d, 138), (x + d + 28, 138), (x + d + 28, 100), w=3.2) + head(x + d + 14, 112)] + [q for d in np.linspace(-84, 20, 4) for q in shape((x + d, 44), (x + d, 78), (x + d + 28, 78), (x + d + 28, 44), w=3.2)] + line((x + 62, 18), (x + 62, 80), (x + 90, 80), w=3.4) + wheel(x - 56, 16, 17, 4) + wheel(x + 40, 16, 17, 4)
    s += put(car(1), -186, 2, 1.0)
    x = -14                                                                             # hay, and a tractor to pull it
    s += line((x - 66, 26), (x + 58, 26), w=5) + soft((x - 70, 28), (x - 78, 70), (x - 50, 108), (x, 118), (x + 50, 106), (x + 66, 66), (x + 58, 28), w=4.8) + [q for a, b, c, d in ((-50, 50, -30, 60), (-20, 80, 0, 74), (16, 52, 38, 60), (-44, 88, -24, 94), (20, 92, 40, 84), (-10, 40, 10, 46)) for q in line((x + a, b), (x + c, d), w=3)] + wheel(x - 34, 15, 15, 4) + wheel(x + 30, 15, 15, 4) + line((x + 58, 26), (x + 82, 26), w=4)
    s += put(wheel(-26, 28, 28, 4, 5.4) + wheel(48, 16, 16, 3) + shape((-14, 36), (-14, 58), (62, 58), (66, 32), w=4.6) + line((40, 58), (40, 88), w=4) + line((-36, 60), (-34, 104), (6, 104), (10, 60), w=4.2) + head(-14, 84) + line((-14, 76), (-12, 60), w=4.6), x + 116, 2, 1.0)
    s += put(car(0), 260, 2, 1.0)
    x = 402                                                                             # a lorry with a piano on it
    s += line((x - 80, 26), (x + 34, 26), w=5.2) + shape((x + 38, 20), (x + 38, 84), (x + 64, 84), (x + 78, 54), (x + 90, 50), (x + 90, 20), w=5) + shape((x + 46, 56), (x + 46, 76), (x + 60, 76), (x + 69, 56), w=3.2) + wheel(x - 50, 15, 15, 4) + wheel(x - 16, 15, 15, 4) + wheel(x + 64, 15, 15, 4)
    s += shape((x - 66, 28), (x - 66, 96), (x + 2, 96), (x + 2, 66), (x + 22, 62), (x + 22, 50), (x + 2, 48), (x + 2, 28), w=4.4) + [q for d in (5, 10, 15, 20) for q in line((x + d, 60), (x + d - 1, 52), w=2.4)] + line((x - 72, 28), (x - 30, 112), (x + 28, 28), w=3)
    x = 558                                                                             # the only one getting anywhere
    s += wheel(x - 34, 20, 20, 5) + wheel(x + 34, 20, 20, 5) + line((x - 34, 20), (x - 10, 52), (x + 26, 52), (x, 20), (x - 34, 20), w=4) + line((x, 20), (x - 14, 60), w=4) + line((x + 34, 20), (x + 24, 66), (x + 34, 70), w=4) + ringed(x + 8, 114, 9, 4, 9) + soft((x + 4, 104), (x - 10, 88), (x - 14, 64), w=6) + line((x + 2, 98), (x + 18, 80), (x + 32, 70), w=4) + line((x - 14, 64), (x + 8, 48), (x, 14), w=4.6)
    s += [q for x in np.linspace(-h, h, 7)[:-1] for q in soft((x + 26, 176), (x + 36, 190), (x + 54, 186), (x + 66, 196), (x + 84, 188), (x + 90, 174), (x + 58, 170), closed=True, w=3.4)]
    return band(s, 6)


def longneck(k):
    """A crane on the wing, neck out, legs out behind."""
    s = soft((-26, 0), (-8, 10), (14, 8), (30, 6), (56, 14), (72, 14), (84, 10), (72, 8), (56, 6), (30, -4), (4, -8), closed=True, w=4) + line((-24, 0), (-64, -4), w=3.4) + line((-24, -3), (-62, -9), w=3.4)
    if k % 2:
        return s + soft((14, 8), (4, 40), (-22, 66), (-30, 62), (-28, 46), (-34, 40), (-24, 24), (-12, 8), w=4.2) + line((-4, 38), (-24, 28), w=3) + line((-12, 54), (-26, 48), w=3)
    return s + soft((14, -4), (6, -30), (-16, -54), (-24, -50), (-22, -36), (-28, -30), (-20, -14), (-10, -6), w=4.2) + line((-4, -30), (-20, -20), w=3) + soft((12, 8), (20, 26), (10, 46), (0, 30), (-4, 10), w=3.8)


def cranesover():
    """Cranes going over, and the ones who have come down for a rest."""
    W = span(8); h = W / 2
    s = []
    for i, (x, y) in enumerate(((330, 158), (206, 176), (186, 128), (72, 186), (44, 122), (-90, 176), (-126, 126), (-250, 168))):
        s += put(longneck(i), x, y, 0.82)
    for x, f, k in ((-420, False, 1.0), (-316, True, 0.9), (406, False, 0.96)):          # standing
        s += put(soft((-34, 52), (-20, 68), (6, 70), (18, 62), (26, 78), (22, 98), (28, 112), (36, 110), (32, 98), (34, 78), (22, 54), (0, 48), closed=True, w=4.2) + line((36, 109), (56, 102), w=3.6) + line((0, 48), (2, 24), (-2, 0), (8, 0), w=3.6) + line((-6, 49), (10, 34), (-4, 26), w=3.6) + soft((-34, 54), (-48, 40), (-40, 36), (-26, 48), w=3.6), x, 2, k, f)
    s += waves(h, -8, 4, 8, 3.8) + waves(h, -22, 4, 8, 3.2, late=1.4)
    rng = np.random.default_rng(1871)
    for x in np.r_[np.linspace(-250, 330, 15), np.linspace(-h, -460, 2)[:-1], 470]:
        t = 44 + 30 * rng.random(); d = 10 * rng.uniform(-1, 1)
        s += line((x, -6), (x + d, t), w=3) + (soft((x + d - 4, t - 14), (x + d - 4, t + 6), (x + d + 4, t + 6), (x + d + 4, t - 14), closed=True, w=3.4) if rng.random() < 0.6 else line((x + d * 0.6, t * 0.6), (x + d * 0.6 + 18, t * 0.9), w=3))
    return band(s, 8)


def ox():
    s = soft((-64, 44), (-66, 78), (-40, 86), (0, 82), (34, 92), (52, 86), (72, 80), (84, 60), (76, 52), (60, 56), (44, 46), (20, 38), (-30, 36), closed=True, w=5.2) + soft((58, 86), (66, 102), (82, 106), w=4.2) + soft((52, 87), (50, 104), (62, 114), w=4.2) + ringed(68, 72, 2.2, 2.6, 5) + soft((-66, 74), (-78, 60), (-74, 40), w=3.6) + line((-74, 40), (-70, 30), w=5)
    return s + quad((((30, 44), (36, 20), (32, 0), (42, 0)), ((16, 40), (10, 20), (6, 0), (16, 0)), ((-34, 40), (-28, 20), (-36, 0), (-26, 0)), ((-50, 44), (-58, 22), (-60, 0), (-50, 0))), 5)


def wagontrain():
    """West, at two miles an hour, for five months."""
    W = span(6); h = W / 2
    s = ground(h)
    for i, x in enumerate((-436, 0, 436)):
        w = line((-92, 44), (74, 44), w=5.4) + line((-96, 62), (-92, 44), w=4.4) + line((-96, 62), (78, 62), (74, 44), w=4.4) + soft((-98, 62), (-118, 118), (-100, 152), (-60, 146), (-10, 142), (40, 146), (84, 154), (92, 116), (78, 62), w=5) + [q for d in (-62, -14, 34) for q in soft((d - 4, 62), (d - 14, 106), (d - 4, 145), w=3.2)] + soft((78, 64), (62, 92), (72, 132), (90, 140), w=3.4) + wheel(-58, 27, 27, 5) + wheel(46, 21, 21, 5) + ringed(-20, 36, 8, 3.2, 8)
        s += put(w, x - 96, 0, 0.96) + put(ox(), x + 124, 0, 0.9) + line((x - 24, 42), (x + 66, 46), w=3.8)
        s += put(ringed(0, 34, 7, 3.8, 8) + line((0, 27), (-2, 0), (16, -4), (18, -18), w=5) + line((-1, 20), (18, 14), w=3.8) + (line((-12, 37), (12, 39), w=3.6) + line((-6, 38), (-4, 48), (6, 48), (7, 39), w=3.4) if i != 1 else soft((-7, 28), (-9, 42), (2, 45), (10, 38), w=3.6)), x - 16, 76, 1.16)
        s += soft((x + 2, 92), (x + 50, 84), (x + 110, 74), w=2.4)
    s += put(man(0.3, ((12, 40), (24, 36))), 212, 0, 1.0)
    s += [q for x, y, k in ((-250, 170, 1.0), (-190, 186, 0.8), (150, 176, 0.9), (610, 178, 1.0)) for q in put(soft((-34, 6), (-16, 16), (0, 4), (16, 16), (34, 6), w=4), x, y, k)]
    return band(s, 6)


def penguinslide():
    """One way of going down to the sea. The other way is to walk."""
    W = span(8); h = W / 2
    def up(k):
        s = soft((-16, 10), (-20, 40), (-10, 66), (4, 72), (16, 62), (20, 36), (14, 10), closed=True, w=4.6) + soft((2, 54), (-2, 34), (4, 14), w=3) + line((15, 64), (28, 60), (16, 57), w=3.6) + ringed(6, 62, 1.8, 2.4, 5) + line((-12, 2), (4, 2), (-2, 10), w=4) + line((6, 2), (20, 2), (12, 10), w=4)
        return s + (line((-16, 50), (-34, 34), w=4.4) if k % 2 else line((-16, 50), (-32, 58), w=4.4)) + (line((18, 48), (34, 58), w=4.4) if k % 3 == 0 else [])
    lie = soft((-46, 8), (-30, 24), (4, 30), (28, 34), (44, 28), (40, 14), (10, 4), (-28, 3), closed=True, w=4.6) + line((43, 25), (57, 22), (43, 18), w=3.6) + ringed(34, 26, 1.8, 2.4, 5) + line((-8, 26), (-30, 44), w=4.4) + line((-46, 8), (-60, 14), w=4) + line((-46, 7), (-61, 4), w=4)
    hill = lambda x: 96 * (0.5 + 0.5 * math.cos(math.pi * np.clip((x + 130) / 330, 0, 1))) if x > -130 else 96 * np.clip((x + h) / 190, 0, 1)
    s = line(*[(x, hill(x)) for x in np.linspace(-h, h, 57)], w=5)
    s += [q for x in (-430, -372) for q in put(up(int(-x)), x, hill(x) + 1, 0.94, turn=0.12)]
    s += [q for i, x in enumerate((-296, -240, -184)) for q in put(up(i), x, 98, 1.0)]
    for x, t in ((-84, -0.16), (18, -0.40), (118, -0.40)):
        s += put(lie, x, hill(x) + 3, 0.98, turn=t)
    s += put(lie, 262, 6, 1.0) + [q for a in (0.5, 0.95, 1.4, 1.85, 2.4) for q in line((372 + 16 * math.cos(a), 6 + 14 * math.sin(a)), (372 + 48 * math.cos(a), 6 + 44 * math.sin(a)), w=3.6)] + put(line((-10, 0), (-20, 26), w=4.2) + line((8, 0), (14, 28), w=4.2) + line((-26, 28), (-14, 24), w=3.6) + line((8, 28), (22, 27), w=3.6), 372, 2, 1.0)
    s += put(up(3), 446, 1, 0.96, True) + [q for x in (330, 380, 430) for q in soft((x, -8), (x + 14, -14), (x + 28, -8), w=3)]
    s += [q for x, y in ((-60, 150), (60, 176), (170, 130), (300, 160), (420, 134), (-420, 172), (-160, 190), (240, 96)) for a in (0, TAU / 6, TAU / 3) for q in line((x - 9 * math.cos(a), y - 9 * math.sin(a)), (x + 9 * math.cos(a), y + 9 * math.sin(a)), w=2.6)]
    return band(s, 8)


def chaseindoors():
    """The cheese, the mouse, the cat, the dog, and somebody with a broom."""
    W = span(8); h = W / 2
    s = ground(h) + line((-h, 20), (h, 20), w=2.8)
    s += put(shape((-20, 0), (26, 0), (26, 24), (-20, 10), w=4.4) + ringed(12, 10, 4, 2.8, 7) + ringed(-4, 5, 2.6, 2.6, 6), 432, 26, 1.0)
    s += put(soft((-24, 6), (-16, 22), (4, 24), (24, 12), (32, 7), (22, 3), (-10, 2), closed=True, w=4) + ringed(12, 24, 7, 3.4, 8) + ringed(24, 13, 1.6, 2.2, 5) + soft((-24, 8), (-44, 14), (-56, 6), (-74, 14), w=3.2) + quad((((14, 4), (26, -4)), ((-14, 4), (-28, -4))), 3.4), 372, 8, 1.0)
    cat = soft((-56, 44), (-46, 60), (-10, 58), (24, 60), (40, 74), (56, 76), (68, 64), (64, 52), (46, 48), (26, 38), (-14, 40), (-42, 36), closed=True, w=4.8) + line((44, 74), (44, 90), (54, 78), w=3.8) + line((58, 77), (66, 88), (67, 70), w=3.8) + ringed(57, 65, 2, 2.4, 5) + line((66, 58), (84, 62), w=2.4) + line((66, 56), (84, 54), w=2.4) + soft((-56, 48), (-78, 60), (-84, 88), (-72, 98), (-66, 88), w=5) + quad((((30, 42), (56, 34), (78, 40)), ((22, 40), (46, 22), (68, 22)), ((-40, 38), (-60, 22), (-82, 18)), ((-46, 42), (-70, 34), (-92, 36))), 4.4) + [q for x in (-28, -12, 4) for q in line((x, 58), (x + 2, 46), w=3)]
    s += put(cat, 200, 4, 1.06)
    dog = soft((-66, 50), (-56, 72), (-14, 72), (26, 74), (40, 92), (58, 98), (72, 88), (96, 80), (94, 70), (70, 66), (52, 60), (34, 46), (-14, 48), (-48, 42), closed=True, w=5.2) + soft((44, 94), (28, 84), (24, 62), (36, 66), (46, 84), w=4.2) + ringed(64, 84, 2.2, 2.6, 5) + ringed(95, 77, 3, 3, 6) + soft((82, 66), (84, 52), (92, 52), (92, 66), w=3.4) + line((-66, 62), (-92, 92), w=5) + line((38, 78), (56, 62), w=4) + quad((((34, 52), (62, 42), (88, 48)), ((24, 48), (50, 26), (76, 26)), ((-46, 44), (-70, 26), (-94, 22)), ((-52, 50), (-80, 42), (-104, 46))), 5)
    s += put(dog, -24, 4, 1.1)
    x = -262                                                                            # the broom, and who has it
    s += ringed(x + 14, 122, 11, 4.4, 10) + ringed(x + 4, 133, 6, 3.6, 7) + soft((x + 10, 111), (x + 2, 90), (x - 2, 74), w=6.4) + soft((x - 2, 78), (x - 26, 50), (x - 44, 34), (x + 10, 28), (x + 26, 40), (x + 6, 78), w=4.6) + line((x + 6, 30), (x + 34, 18), (x + 28, 2), (x + 40, 2), w=4.6) + line((x - 26, 34), (x - 46, 16), (x - 66, 18), w=4.6) + line((x + 6, 104), (x + 34, 116), (x + 46, 132), w=4.4) + line((x + 4, 102), (x + 22, 92), (x + 34, 108), w=4.4)
    s += line((x + 26, 96), (x + 92, 172), w=4.4) + [q for d in (-0.5, -0.25, 0, 0.25, 0.5) for q in line((x + 90, 170), (x + 90 + 34 * math.cos(0.86 + d), 170 + 34 * math.sin(0.86 + d)), w=3)]
    x = -404                                                                            # what used to be on the table
    s += line((x - 52, 0), (x - 40, 62), w=4.6) + line((x + 44, 0), (x + 50, 50), w=4.6) + line((x - 66, 66), (x + 72, 50), w=5.4) + put(soft((-16, 26), (-18, 6), (0, 0), (18, 6), (16, 26), closed=True, w=3.8) + line((17, 20), (34, 28), w=3.6) + ringed(-22, 14, 7, 3, 8) + ringed(0, 30, 3.4, 2.8, 6), x + 26, 74, 1.0, turn=-0.5) + ringed(x - 40, 88, 13, 3.4, 10, 0.4) + ringed(x - 12, 116, 11, 3.4, 10, 0.5)
    for x, y, a, b in ((-140, 150, 34, 26), (60, 156, 26, 32), (250, 152, 40, 26), (420, 150, 28, 28)):   # pictures, not quite straight
        t = 0.10 * math.sin(x); s += put(shape((-a, -b), (-a, b), (a, b), (a, -b), w=4) + shape((-a + 8, -b + 8), (-a + 8, b - 8), (a - 8, b - 8), (a - 8, -b + 8), w=2.6), x, y, 1.0, turn=t) + line((x - 12, y + b), (x, y + b + 14), (x + 12, y + b), w=2.4)
    return band(s, 8)


def shipanddolphins():
    """They need not come. They come every time."""
    W = span(6); h = W / 2
    s = waves(h, 0, 9, 12, 5) + waves(h, -18, 7, 12, 3.6, late=1.2)
    dolphin = soft((-66, -20), (-44, 8), (-10, 28), (26, 28), (48, 14), (56, 4), (70, -4), (66, -9), (50, -8), (30, 0), (0, 4), (-34, -8), closed=True, w=4.8) + soft((-6, 28), (-14, 48), (-22, 50), (-20, 24), w=4.2) + line((14, 4), (4, -16), (0, 4), w=4) + line((-64, -18), (-88, -20), (-76, -32), (-72, -46), (-58, -26), w=4.4) + ringed(44, 10, 2, 2.4, 5)
    for x, y, t, k in ((452, 66, 0.10, 1.0), (330, 40, 0.42, 0.94), (566, 30, -0.44, 0.94), (-336, 54, 0.05, 0.9), (-448, 34, 0.40, 0.84), (-232, 22, -0.5, 0.84)):
        s += put(dolphin, x, y, k, turn=t)
    s += [q for x in (290, 604, -492, -196) for a in (0.7, 1.2, 1.9, 2.4) for q in line((x + 8 * math.cos(a), 10 + 8 * math.sin(a)), (x + 26 * math.cos(a), 10 + 26 * math.sin(a)), w=3)]
    x = 40                                                                              # everything set
    s += soft((x - 150, 62), (x - 132, 18), (x - 90, 2), (x + 90, 2), (x + 132, 28), (x + 158, 58), w=5.4) + line((x - 152, 62), (x - 96, 58), (x + 100, 50), (x + 158, 58), w=5) + line((x - 134, 34), (x + 140, 34), w=3.4) + line((x + 150, 56), (x + 226, 92), w=5) + [q for d in np.linspace(-90, 90, 6) for q in shape((x + d - 6, 38), (x + d - 6, 47), (x + d + 6, 47), (x + d + 6, 38), w=2.6)]
    for d, top in ((-86, 160), (4, 190), (84, 168)):
        s += line((x + d, 54), (x + d, top), w=5)
        ys = np.linspace(66, top - 12, 4)
        for i, (a, b) in enumerate(zip(ys, ys[1:])):
            r0, r1 = 42 - 8 * i, 34 - 8 * i
            s += soft((x + d - r0, a), (x + d - r0 + 12, (a + b) / 2), (x + d - r1, b - 3), w=4) + soft((x + d + r0 - 6, a), (x + d + r0 + 10, (a + b) / 2), (x + d + r1, b - 3), w=4) + line((x + d - r1, b - 3), (x + d + r1, b - 3), w=4) + line((x + d - r0, a), (x + d + r0 - 6, a), w=3)
        s += soft((x + d, top), (x + d - 14, top + 6), (x + d - 26, top), w=3.6)
    s += [q for a in (0.3, 0.62, 0.95) for q in line((x + 150 + 76 * a, 56 + 36 * a), (x + 88, 168 - 46 * (0.95 - a)), w=3.2)]
    for bx, by, k in ((-200, 160, 1.0), (260, 178, 0.9), (330, 150, 0.8), (-390, 180, 0.9), (560, 170, 1.0)):
        s += put(soft((-34, 6), (-16, 18), (0, 4), (16, 18), (34, 6), w=4), bx, by, k)
    return band(s, 6)


RIBBONS = {"Sleddogs": sleddogs, "Monkeyvines": monkeyvines, "Dinosaurs": dinosaurs, "Circusparade": circusparade, "Witches": witches, "Biggerfish": biggerfish, "Trafficjam": trafficjam,
           "Cranesover": cranesover, "Wagontrain": wagontrain, "Penguinslide": penguinslide, "Chaseindoors": chaseindoors, "Shipanddolphins": shipanddolphins}
LOOPS = {"Sleddogs": 200, "Monkeyvines": 240, "Dinosaurs": 320, "Circusparade": 320, "Witches": 220, "Biggerfish": 260, "Trafficjam": 480, "Cranesover": 260, "Wagontrain": 480, "Penguinslide": 280, "Chaseindoors": 160, "Shipanddolphins": 320}
