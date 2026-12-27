"""Sixteen more walls that are one long picture going round, made as those in friezes.py are: a hunt off a cave roof, a vein and what is loose in it,
the edge of a wood, what is under a field, a factory line, the ascent of somebody, a canal, the bottom of the sea, insects on the move, balloons, a
street, a harvest, hurdles, a mine, some skeletons who are enjoying themselves, and an orchestra."""
from __future__ import annotations

import math

import numpy as np

from .friezes import band, bird, horse, line, lion, man, put, ringed, rider, shape, soft, span, tortoise, wheel
from .moving_walls import TAU


def waves(h, y, deep, times, w=4.0, n=61, late=0.0):
    return line(*[(x, y + deep * math.sin(TAU * times * (x + h) / (2 * h) + late)) for x in np.linspace(-h, h, n)], w=w)


def bison(k=0):
    s = soft((-66, 50), (-58, 78), (-26, 88), (4, 106), (30, 110), (50, 94), (62, 78), (74, 62), (72, 46), (60, 42), (48, 34), (30, 44), (4, 48), (-30, 48), closed=True, w=5.4) + soft((52, 92), (62, 106), (74, 102), w=4.4) + soft((44, 98), (50, 114), (62, 114), w=4) + ringed(60, 70, 2.4, 2.8, 5) + soft((-66, 70), (-82, 78), (-92, 62), w=4)
    s += [q for x in np.linspace(16, 46, 5) for q in line((x, 44 - 0.1 * x), (x - 4, 28 - 0.1 * x), w=3)] + soft((-8, 94), (0, 76), (-6, 56), w=3)
    return s + [q for a, b, c in (((34, 44), (46, 26), (62, 10)), ((22, 46), (28, 24), (46, 2)), ((-38, 50), (-52, 28), (-70, 12)), ((-50, 52), (-66, 34), (-88, 24))) for q in line(a, b, c, w=5)]


def deer(k=0):
    s = soft((-44, 62), (-38, 76), (-6, 74), (18, 78), (30, 98), (36, 116), (46, 118), (60, 106), (56, 100), (44, 102), (38, 84), (30, 64), (2, 58), (-30, 56), closed=True, w=4.8) + line((-44, 72), (-54, 78), w=4) + ringed(46, 111, 2, 2.4, 5) + line((36, 114), (24, 120), w=3.4)
    if k % 2 == 0:
        s += [q for e in (0, 8) for q in soft((38 + e, 117), (28 + e, 136), (34 + e, 158), w=3.8) + line((30 + e, 132), (44 + e, 142), w=3.2) + line((31 + e, 146), (18 + e, 154), w=3.2)]
    return s + [q for a, b, c in (((26, 66), (30, 34), (28, 0)), ((18, 62), (14, 32), (18, 0)), ((-32, 60), (-28, 32), (-32, 0)), ((-40, 64), (-48, 34), (-44, 0))) for q in line(a, b, c, w=4.4)]


def tree(kind, k=1.0):
    if kind == 0:                                                                        # a fir
        s = line((0, 0), (0, 26), w=6) + line((0, 206), (-22, 160), (-12, 162), (-38, 114), (-22, 117), (-54, 64), (-34, 68), (-64, 26), (64, 26), (34, 68), (54, 64), (22, 117), (38, 114), (12, 162), (22, 160), (0, 206), w=4.8)
    elif kind == 1:                                                                      # an oak
        s = line((-10, 0), (-7, 60), w=4.6) + line((12, 0), (8, 60), w=4.6) + soft((-10, 62), (-46, 58), (-66, 82), (-58, 112), (-66, 140), (-36, 166), (-8, 164), (20, 180), (50, 160), (56, 134), (72, 108), (54, 78), (34, 60), (10, 62), closed=True, w=5) + [q for a, b in (((-6, 60), (-28, 100)), ((2, 60), (6, 126)), ((7, 60), (32, 96))) for q in line(a, b, w=3.6)]
    else:                                                                                # a bare one
        s = line((-6, 0), (-3, 70), (-30, 120), (-34, 160), w=4.6) + line((8, 0), (5, 68), (26, 112), (24, 168), w=4.6) + line((-3, 70), (6, 110), (0, 150), w=4) + [q for a, b in (((-24, 110), (-54, 134)), ((-32, 136), (-16, 160)), ((24, 108), (52, 128)), ((26, 134), (44, 158)), ((3, 100), (18, 126)), ((3, 126), (-10, 146))) for q in line(a, b, w=3.2)]
    return put(s, 0, 0, k)


def cavehunt():
    """Off a cave roof: bison going one way very fast, and the people who frightened them."""
    W = span(8); h = W / 2
    s = [q for i, (x, y, k) in enumerate(((340, 6, 1.15), (166, 44, 0.92), (150, -46, 1.0), (-14, 8, 1.1))) for q in put(bison(i), x, y, k)] + put(horse(0, False), -170, 28, 0.94) + put(deer(0), -160, -60, 0.8)
    for i, (x, y) in enumerate(((-296, 34), (-352, -36), (-424, 22))):
        s += put(ringed(2, 60, 6, 4.6, 7) + line((0, 54), (-4, 28), (22, 14), (30, -2), w=6) + line((-4, 28), (-24, 12), (-44, 14), w=6) + line((-1, 48), (22, 56), w=4.4) + line((-1, 48), (-18, 42), w=4.4) + (soft((24, 34), (38, 56), (24, 78), w=4) + line((24, 34), (24, 78), w=2.8) + line((6, 56), (54, 57), w=3) if i != 1 else line((-34, 40), (62, 74), w=3.6) + line((62, 74), (50, 76), w=3.6)), x, y, 1.12)
    s += [q for x, y in ((230, 128), (-70, 134), (-330, 126), (430, -34)) for q in put([p for a, b in zip((-11, -5, 1, 7), (17, 23, 22, 16)) for p in line((a, 0), (a * 1.5, b), w=6)] + soft((-13, 4), (-11, -14), (6, -15), (12, 2), closed=True, w=4) + line((11, -6), (22, 4), w=6), x, y, 1.1)]   # hands
    s += [q for x in np.linspace(-430, 430, 19) for q in ringed(x, 176 + 10 * math.sin(x / 50), 4, 5, 5)] + line(*[(x, -84 + 8 * math.sin(x / 41) + 4 * math.sin(x / 17)) for x in np.linspace(-h, h, 50)][:-1], (h, -84 + 8 * math.sin(-h / 41) + 4 * math.sin(-h / 17)), w=3.4)
    return band(s, 8)


def bloodstream():
    """Inside a vein: red cells going along edge over edge, and a white one after something."""
    W = span(8); h = W / 2
    s = waves(h, 128, 9, 3, 5) + waves(h, 142, 9, 3, 3.6) + waves(h, -128, 9, 3, 5, late=1.0) + waves(h, -142, 9, 3, 3.6, late=1.0)
    s += [q for i, x in enumerate(np.linspace(-h, h, 17)[:-1]) for q in line((x, 128 + 9 * math.sin(TAU * 3 * i / 16)), (x + 7, 142 + 9 * math.sin(TAU * 3 * i / 16)), w=3) + line((x, -128 + 9 * math.sin(TAU * 3 * i / 16 + 1)), (x + 7, -142 + 9 * math.sin(TAU * 3 * i / 16 + 1)), w=3)]
    rng = np.random.default_rng(1601)
    for i, (x, y) in enumerate(((-420, 66), (-402, -54), (-318, 6), (-296, 86), (-236, -74), (-196, 34), (-128, -30), (-108, 78), (-36, -86), (-20, 20), (62, 82), (420, -78), (396, 74))):
        a, flat = rng.uniform(-0.8, 0.8), (1.0, 0.62, 0.34)[i % 3]
        cell = ringed(0, 0, 33, 5, 16, flat) + (ringed(0, 0, 15, 3.6, 11, flat) if flat > 0.4 else soft((-30, 0), (0, -5), (30, 0), w=3.4))
        s += put(cell, x, y, 1.0, turn=a)
    a = np.arange(20) * TAU / 20                                                          # the white one, all elbows
    s += soft(*[(170 + (72 + 9 * (-1) ** i + (34 if i in (0, 1, 19) else 0) - (0 if i not in (18, 2) else 14)) * math.cos(b), -14 + (66 + 7 * (-1) ** i + (26 if i in (2, 18) else 0)) * math.sin(b)) for i, b in enumerate(a)], closed=True, w=5.2) + soft((132, -2), (142, 30), (166, 24), (172, -4), (196, 8), (204, -28), (178, -46), (160, -26), (138, -36), closed=True, w=4) + [q for x, y in ((120, -40), (150, 46), (206, 34), (200, -56), (150, -62), (226, -8)) for q in ringed(x, y, 5, 3, 6)]
    for x, y, t in ((330, 0, 0.3), (368, 38, 0.9)):                                       # what it is after
        s += put(soft((-26, -9), (-30, 4), (-22, 12), (22, 12), (30, 0), (24, -10), closed=True, w=4.2) + [q for d in (-12, 0, 12) for q in line((d, -10), (d + 2, 11), w=2.8)] + [q for e in (-5, 1, 7) for q in soft((28, e), (42, e + 6), (54, e - 4), (66, e + 4), w=2.8)], x, y, 0.9, turn=t)
    s += [q for x, y in ((-360, -100), (-160, 104), (20, -44), (300, -96), (280, 96), (-60, 48)) for q in put(shape((-9, -5), (0, 9), (10, 3), (7, -9), w=3.4), x, y)]
    return band(s, 8)


def woodside():
    """The edge of a wood, late: deer who have heard you, a fox who has not, an owl, a bear scratching its back."""
    W = span(6); h = W / 2
    s = waves(h, -30, 5, 7, 4.4, 61)
    for x, kind, k in ((-570, 0, 0.98), (-486, 1, 0.94), (-400, 0, 0.74), (-104, 0, 1.06), (-24, 2, 0.9), (172, 0, 0.8), (262, 1, 1.05), (456, 2, 0.94), (548, 0, 0.86)):   # the gaps are for whoever is in them
        s += put(tree(kind, k), x, -30 + 4 * math.sin(x))
    s += put(deer(0), -206, -28, 0.96) + put(deer(1), -306, -26, 0.8, flip=True)
    s += put(soft((-40, 24), (-30, 36), (6, 36), (24, 44), (36, 54), (54, 40), (40, 34), (26, 22), (-26, 20), closed=True, w=4.4) + line((30, 50), (32, 62), (39, 52), w=3.4) + soft((-38, 30), (-62, 24), (-84, 34), (-92, 46), (-66, 42), (-40, 36), w=4.2) + line((22, 24), (30, 0), w=4) + line((14, 22), (10, 0), w=4) + line((-26, 22), (-20, 0), w=4) + line((-34, 24), (-44, 2), w=4), 84, -28, 1.0)
    s += put(soft((-30, 2), (-36, 50), (-28, 92), (-16, 112), (0, 122), (18, 116), (34, 104), (30, 94), (22, 88), (32, 50), (26, 2), closed=True, w=5) + ringed(-10, 120, 6, 3.6, 7) + line((20, 76), (44, 92), w=5) + line((22, 60), (46, 62), w=5) + ringed(14, 106, 2, 2.6, 5) + soft((-10, 14), (8, 10), (20, 16), w=3.4), 366, -28, 1.0)   # its back is against the oak
    s += put(ringed(0, 0, 11, 4, 9, 1.4) + ringed(-4, 7, 3, 2.6, 6) + ringed(5, 7, 3, 2.6, 6) + line((-8, 14), (-6, 20), (0, 14), (6, 20), (8, 14), w=3), 430, 70, 1.1)
    s += [q for x in np.linspace(-600, 600, 25) for q in line((x - 6, -32), (x - 9, -18), w=2.8) + line((x, -32), (x + 1, -14), w=2.8) + line((x + 5, -32), (x + 11, -20), w=2.8)]
    s += ringed(-250, 172, 26, 4.6, 18) + [q for x, y in ((-440, 180), (60, 176), (110, 196), (500, 188)) for q in soft((x - 14, y + 5), (x - 6, y + 9), (x, y), (x + 6, y + 9), (x + 14, y + 5), w=3.2)]
    return band(s, 6, still=True)


def undersoil():
    """What is going on under a field: a mole, some rabbits at home, worms, roots, a pipe, and somebody very old."""
    W = span(6); h = W / 2
    s = waves(h, 104, 5, 5, 5, 61)
    s += [q for x in np.linspace(-610, 610, 33) for q in line((x - 4, 104), (x - 7, 122), w=2.8) + line((x + 3, 104), (x + 7, 126), w=2.8)]
    def root(x, top, long, k):                                                           # carrots, and an onion
        if k == 2:
            return soft((x - 5, 104), (x - 26, 86), (x - 24, 60), (x, 50), (x + 24, 60), (x + 26, 86), (x + 5, 104), w=4.6) + soft((x - 2, 100), (x - 10, 76), (x, 54), w=3) + soft((x + 2, 100), (x + 11, 76), (x, 54), w=3) + [q for d in (-8, 0, 8) for q in line((x + d * 0.4, 50), (x + d, 34), w=2.6)] + soft((x, 104), (x - 4, 130), (x - 18, 152), w=3.6) + soft((x, 104), (x + 4, 132), (x + 16, 158), w=3.6)
        return soft((x - 17, 100), (x - 12, 60), (x, 100 - long), (x + 12, 60), (x + 17, 100), w=4.8) + [q for d in (0.2, 0.42, 0.64) for q in line((x - 13 * (1 - d), 100 - d * long), (x - 1, 98 - d * long), w=2.8)] + [q for e in (-1, 0, 1) for q in soft((x, 102), (x + 9 * e, 128), (x + 22 * e, 150 - 6 * abs(e)), w=3.4) + line((x + 9 * e, 128), (x + 9 * e + 9, 140), w=2.8)]
    s += [q for x, l, k in ((-560, 92, 0), (-500, 76, 0), (-440, 0, 2), (150, 84, 0), (212, 0, 2), (274, 98, 0)) for q in root(x, 0, l, k)]
    s += soft((-350, 104), (-330, 60), (-280, 30), (-250, 34), w=5) + soft((-306, 104), (-296, 78), (-262, 62), (-240, 70), w=5) + soft((-250, 34), (-262, -6), (-226, -34), (-150, -38), (-88, -22), (-76, 22), (-104, 62), (-170, 78), (-240, 70), w=5)   # the burrow
    rabbit = soft((-22, 2), (-26, 20), (-10, 32), (6, 26), (12, 34), (24, 32), (28, 22), (18, 14), (16, 2), closed=True, w=4) + soft((12, 34), (4, 54), (16, 50), (18, 34), w=3.6) + ringed(20, 26, 1.8, 2.4, 5) + ringed(-27, 10, 5, 3, 6)
    s += put(rabbit, -190, -32, 1.12) + put(rabbit, -116, -26, 0.9, flip=True) + put(rabbit, -150, 26, 0.56) + put(rabbit, -192, 34, 0.5, flip=True) + soft((-216, 24), (-160, 20), (-100, 24), w=3.4)
    s += soft((-76, 0), (-30, -14), (20, -12), (44, 2), w=4.6) + soft((-78, -22), (-30, -50), (30, -52), (62, -36), w=4.6) + put(soft((-46, 0), (-40, 22), (-8, 30), (24, 22), (46, 6), (24, -8), (-20, -12), closed=True, w=5) + ringed(48, 7, 4, 3.4, 6) + [q for e in (-1, 0, 1) for q in line((26, -6), (40 + 4 * e, -18 + 7 * e), w=3.6)] + [q for e in (-1, 0, 1) for q in line((20, 24), (36 + 4 * e, 34 + 6 * e), w=3.6)] + line((-46, 0), (-60, 6), w=4), 66, -14, 0.92)
    s += [q for x, y, f in ((-390, 0, 1), (-470, -44, -1), (190, -10, 1), (370, 58, -1), (520, 40, 1)) for q in soft((x - 34, y), (x - 18, y + 12 * f), (x, y - 4 * f), (x + 18, y + 10 * f), (x + 36, y), w=6.5)]
    s += line((330, -18), (h, -18), w=4.4) + line((330, -44), (h, -44), w=4.4) + shape((318, -10), (332, -10), (332, -52), (318, -52), w=4) + line((-h, -18), (-560, -18), w=4.4) + line((-h, -44), (-560, -44), w=4.4) + shape((-562, -10), (-548, -10), (-548, -52), (-562, -52), w=4) + [q for d in (0, 12, 26) for q in ringed(306 - 4 * d / 6, -56 - 2 * d, 3.4, 3, 5)]
    y = -112                                                                              # somebody very old
    s += soft((-420, y + 6), (-330, y + 18), (-240, y + 26), (-140, y + 22), (-60, y + 8), (20, y + 14), (70, y + 34), w=5) + [q for x in np.linspace(-280, -110, 9) for q in soft((x, y + 23), (x + 13, y - 4), (x - 2, y - 26 + 0.0016 * (x + 195) ** 2), w=3.8)] + [q for x in np.linspace(-410, -20, 24) for q in line((x, y + 22 - 0.00016 * (x + 200) ** 2 - 4), (x, y + 36 - 0.00016 * (x + 200) ** 2 - 4), w=3)]
    s += soft((68, y + 24), (76, y + 48), (112, y + 50), (156, y + 34), (160, y + 24), (120, y + 26), (96, y + 22), closed=True, w=4.8) + soft((94, y + 20), (122, y + 16), (154, y + 16), w=4.4) + [q for x in (118, 130, 142, 152) for q in line((x, y + 26), (x + 2, y + 18), w=3)] + ringed(96, y + 38, 5, 3.4, 7) + [q for x, d in ((-262, 1), (-118, -1)) for q in line((x, y + 20), (x + 14 * d, y - 12), (x - 6 * d, y - 34), (x + 12 * d, y - 38), w=5)]
    s += [q for x, y_, r in ((-600, -90, 14), (240, -100, 17), (420, -92, 12), (560, -100, 18), (-520, 20, 9), (110, 50, 10), (450, 6, 11)) for q in soft((x - r, y_), (x - 0.4 * r, y_ + 0.8 * r), (x + 0.8 * r, y_ + 0.5 * r), (x + r, y_ - 0.4 * r), (x, y_ - 0.8 * r), closed=True, w=3.8, n=2)]
    return band(s, 6, still=True)


def factory():
    """A line in a factory that makes teapots, and one arm that is not concentrating."""
    W = span(8); h = W / 2
    s = line((-h, 0), (h, 0), w=5) + line((-h, -26), (h, -26), w=4.4) + [q for x in np.linspace(-h, h, 25)[:-1] for q in ringed(x + W / 48, -13, 8, 3.2, 8)] + line((-h, 178), (h, 178), w=5) + line((-h, 190), (h, 190), w=3.6)
    def pot(stage):
        p = soft((-24, 0), (-32, 20), (-20, 40), (20, 40), (32, 20), (24, 0), closed=True, w=4.6)
        p += soft((30, 14), (44, 24), (48, 40), w=5) if stage > 0 else []
        p += soft((-30, 30), (-50, 32), (-48, 10), (-30, 10), w=4.4) if stage > 1 else []
        p += soft((-15, 41), (0, 50), (15, 41), w=4) + ringed(0, 55, 4, 3.4, 6) if stage > 2 else []
        return p + (soft((-18, 20), (-6, 28), (6, 16), (18, 24), w=3) if stage > 3 else [])
    u = W / 6
    for i in range(6):
        x = -h + u * (i + 0.5)
        s += put(pot(min(i, 4)), x + 30, 2, 1.0) if i != 5 else put(pot(4), x + 30, 14, 1.0, turn=0.5) + put(pot(1), x + 82, 2, 0.6)
        a = x - 18                                                                       # the arm over it
        elbow, hand = (a - 34 + 8 * (i % 3), 118 - 6 * (i % 2)), (x + 26, 76 if i != 5 else 96)
        s += shape((a - 18, 178), (a + 18, 178), (a + 13, 160), (a - 13, 160), w=4) + line((a - 5, 160), (elbow[0] - 5, elbow[1]), w=4) + line((a + 6, 160), (elbow[0] + 6, elbow[1]), w=4) + ringed(*elbow, 9, 4, 9) + line((elbow[0], elbow[1] - 6), hand, w=6.4) + ringed(a, 160, 7, 3.6, 8)
        s += line((hand[0] - 14, hand[1] - 18), (hand[0] - 10, hand[1] - 4), (hand[0] + 10, hand[1] - 4), (hand[0] + 14, hand[1] - 18), w=4.4) + line(hand, (hand[0], hand[1] - 4), w=5)
        s += ([q for j in range(4) for q in line((x + 26 + 10 * math.cos(j * 0.8 + 0.4), 60 + 8 * math.sin(j * 0.8 + 0.4)), (x + 26 + 22 * math.cos(j * 0.8 + 0.4), 60 + 18 * math.sin(j * 0.8 + 0.4)), w=2.8)] if i == 1 else [])
        s += ringed(x + 58, 146, 15, 3.8, 12) + line((x + 58, 146), (x + 58 + 9 * math.cos(1.3 * i), 146 + 9 * math.sin(1.3 * i)), w=3) if i % 2 else shape((x + 42, 130), (x + 74, 130), (x + 74, 162), (x + 42, 162), w=3.8) + [q for d in (0, 10, 20) for q in line((x + 48, 138 + d), (x + 62 + d * 0.4, 138 + d), w=2.8)]
    return band(s, 8)


def ascent():
    """The ascent of somebody: out of the water, on to four legs, up on two, and back down into a chair."""
    W = span(6); h = W / 2
    s = line((-420, 0), (h, 0), w=4.4) + waves(h, -4, 0, 1, 4.4)[:0] + line((-h, 0), (-600, 0), (-580, -12), (-440, -12), (-420, 0), w=4.4) + soft((-600, -2), (-560, 5), (-520, -2), (-480, 5), (-430, -2), w=3.2)
    s += put(soft((-34, 0), (-10, 16), (22, 14), (38, 2), (20, -12), (-10, -12), closed=True, w=4.8) + line((-32, 0), (-54, 16), (-50, -14), (-32, 0), w=4.4) + ringed(24, 4, 3, 3, 6) + soft((6, 6), (-4, -2), (6, -7), w=3.2) + soft((-14, 15), (0, 28), (14, 15), w=3.8), -522, 42, 0.95, turn=0.35)
    s += put(soft((-60, 12), (-20, 16), (14, 24), (44, 24), (56, 14), (40, 8), (0, 6), closed=True, w=4.8) + soft((-58, 12), (-84, 14), (-104, 6), w=4.4) + ringed(42, 19, 2.6, 2.8, 5) + [q for x in (24, -22) for q in line((x, 10), (x + 14, 14), (x + 20, 0), w=4.4) + line((x - 8, 10), (x - 16, 2), w=4.4)], -350, 0, 1.0)
    s += put(soft((-50, 40), (-40, 58), (0, 56), (26, 62), (48, 62), (58, 50), (40, 46), (24, 38), (-30, 34), closed=True, w=4.8) + soft((-48, 48), (-76, 58), (-96, 44), (-112, 52), w=4.2) + ringed(44, 55, 2.4, 2.8, 5) + ringed(34, 64, 6, 3.4, 7) + [q for a, b, c in (((20, 42), (26, 20), (24, 0)), ((10, 40), (4, 20), (10, 0)), ((-28, 38), (-22, 20), (-28, 0)), ((-38, 40), (-46, 22), (-42, 0))) for q in line(a, b, c, w=4.4)], -206, 0, 0.98)
    ape = lambda bend, hold: soft((-20 + bend, 44), (-26 + bend, 72), (-6 + 1.4 * bend, 96), (14 + 1.4 * bend, 86), (12 + bend, 60), (4, 42), closed=True, w=4.8) + soft((2 + 2 * bend, 92), (4 + 2 * bend, 114), (22 + 2 * bend, 118), (34 + 2 * bend, 104), (26 + 2 * bend, 92), (12 + 2 * bend, 88), closed=True, w=4.4) + ringed(24 + 2 * bend, 106, 2.2, 2.6, 5) + line((-4, 44), (12, 24), (4, 0), (16, 0), w=5) + line((-14 + bend, 46), (-20, 24), (-34, 4), (-24, 0), w=5) + line((8 + 1.2 * bend, 84), (28 + bend, 58), (34 + bend, hold), w=4.8)
    s += put(ape(14, 8), -70, 0, 0.86) + put(ape(9, 34), 40, 0, 1.0) + put(ape(5, 48) + line((22, 40), (62, 74), w=5) + shape((58, 66), (72, 76), (64, 88), (52, 76), w=4), 156, 0, 1.1)
    s += put(man(0.4, ((16, 40), (26, 50))), 276, 0, 2.0) + line((328, 0), (328, 168), w=4) + line((320, 150), (328, 172), (336, 150), w=4)
    s += put(man(0.4, ((12, 36), (18, 20)), "tall"), 404, 0, 1.96) + shape((428, 22), (464, 22), (464, 50), (428, 50), w=4.2) + soft((438, 50), (446, 60), (454, 50), w=3.6)
    x = 560                                                                               # and there we are
    s += ringed(x - 14, 98, 15, 4.8, 12) + soft((x - 26, 84), (x - 34, 60), (x - 26, 34), w=6) + line((x - 26, 34), (x + 14, 34), (x + 16, 4), (x + 28, 4), w=5) + line((x - 28, 72), (x + 4, 56), (x + 26, 62), w=4.6) + line((x - 46, 84), (x - 42, 26), (x + 4, 26), w=4.6) + line((x - 20, 26), (x - 20, 6), w=4.6) + line((x - 38, 0), (x - 20, 8), (x - 2, 0), w=4.4)
    s += line((x + 14, 52), (x + 72, 52), w=5) + line((x + 66, 52), (x + 66, 0), w=4.6) + shape((x + 40, 62), (x + 46, 98), (x + 52, 98), (x + 46, 62), w=4) + line((x + 44, 62), (x + 44, 52), w=4)
    return band(s, 6)


def towpath():
    """A canal: a horse in front, a painted boat a long way behind it, a lock, and somebody asleep on the roof."""
    W = span(6); h = W / 2
    s = line((-h, 0), (h, 0), w=4.6) + waves(h, -26, 4, 12, 3.8, 97) + waves(h, -46, 4, 9, 3, 61)
    s += put(horse(2), 470, 0, 1.0) + put(man(0.3, ((12, 48), (26, 60)), "cone"), 562, 0, 1.12) + soft((418, 76), (340, 30), (250, 22), (150, 30), w=3)
    b = soft((180, 32), (168, 4), (136, -24), w=5) + line((136, -24), (-400, -24), w=5) + soft((-400, -24), (-424, 6), (-430, 32), w=5) + line((180, 32), (110, 18), (-372, 18), (-430, 32), w=4.6) + shape((-310, 18), (-310, 74), (66, 74), (66, 18), w=4.8) + line((-322, 80), (78, 80), w=4.4) + shape((-300, 30), (-222, 30), (-222, 64), (-300, 64), w=3.6)
    b += [q for x in (-190, -128, -66, -4) for q in shape((x, 34), (x + 34, 34), (x + 34, 62), (x, 62), w=3.8) + soft((x + 17, 62), (x + 6, 56), (x + 3, 34), w=2.8) + soft((x + 17, 62), (x + 28, 56), (x + 31, 34), w=2.8)] + [q for a in np.arange(6) * TAU / 6 for q in ringed(-261 + 11 * math.cos(a), 47 + 11 * math.sin(a), 5.4, 3, 6)] + ringed(-261, 47, 5, 3, 6)
    b += line((-60, 80), (-58, 122), (-46, 122), (-44, 80), w=4.4) + line((-64, 122), (-40, 122), w=4) + soft((-52, 130), (-66, 146), (-88, 146), (-104, 160), (-132, 158), w=3.8) + [q for x in (26, 46) for q in shape((x - 8, 80), (x - 10, 98), (x + 10, 98), (x + 8, 80), w=3.4) + ringed(x - 6, 106, 6, 3, 6) + ringed(x + 6, 108, 6, 3, 6)]
    b += put(ringed(48, 9, 8, 4, 8) + soft((40, 6), (10, 14), (-20, 8), w=6) + line((-20, 8), (-38, 22), (-52, 4), w=4.6) + line((52, 17), (60, 25), (44, 21), w=3.6), -190, 82, 1.1) + put(man(0, ((-14, 40), (-28, 38))), -356, 18, 1.2, flip=False) + line((-392, 66), (-442, 34), (-452, -20), w=4.4)
    s += put(b, 40, 0, 1.0)
    s += [q for x in (-h + 40, -h + 104) for q in line((x, -50), (x, 34), w=6) + line((x - 66, 48), (x + 46, 30), w=6)] + put(bird(1, 0), -h + 60, 44, 0.8)
    s += [q for x, k in ((-470, 0.62), (300, 0.7), (380, 0.5)) for q in put(tree(1), x, 2, k)] + [q for x in (-392, 240) for q in line((x, 0), (x + 4, 24), w=3) + line((x + 8, 0), (x + 16, 30), w=3) + line((x + 14, 0), (x + 26, 22), w=3)]
    return band(s, 6)


def seabed():
    """The bottom of the sea: a ship that got there first, a diver, an octopus with the diver's other boot, and a chest."""
    W = span(6); h = W / 2
    s = waves(h, -100, 7, 5, 5, 61) + [q for x in np.linspace(-600, 600, 16) for q in soft((x - 16, -118), (x, -113 + 3 * math.sin(x)), (x + 16, -118), w=3)]
    w = soft((-190, 30), (-176, -30), (-130, -84), (-60, -98), w=5.4) + line((-190, 30), (-150, 14), (-60, 6), (60, -14), (140, -20), w=5) + soft((140, -20), (150, -56), (138, -100), w=5) + line((-184, -4), (-90, -24), (50, -40), (146, -46), w=3.6) + line((-170, -40), (-80, -56), (60, -70), (146, -74), w=3.6) + [q for x in (-120, -66, -12, 42, 96) for q in ringed(x, -2 - 0.17 * (x + 120) - 24, 9, 3.6, 8)]
    w += line((-90, 10), (-128, 150), w=5.4) + line((-126, 116), (-60, 128), w=4) + line((10, -6), (22, 70), (34, 66), w=5) + line((-150, 122), (-76, 128), w=4) + soft((-146, 120), (-130, 90), (-142, 64), (-118, 60), (-92, 84), (-80, 126), w=3.6) + line((-128, 150), (-188, 32), w=2.8) + soft((-190, 30), (-214, 44), (-236, 60), w=4.6) + soft((-20, -98), (-6, -66), (28, -62), (40, -98), w=4)
    s += put(w, -330, 0, 1.0)
    d = ringed(0, 118, 22, 5, 14) + ringed(6, 118, 11, 4, 10) + line((-24, 98), (24, 98), w=5) + soft((-22, 96), (-30, 70), (-24, 42), (24, 42), (30, 70), (22, 96), w=5) + line((-14, 42), (-18, 10), (-34, 6), (-34, -4), (-8, -4), (-6, 40), w=4.6) + line((14, 42), (26, 14), (16, -4), (42, -4), (40, 10), (28, 40), w=4.6) + line((-26, 86), (-52, 66), (-46, 50), w=6) + line((26, 86), (54, 88), (72, 104), w=6) + soft((-10, 138), (-20, 200), (6, 240), w=3.8) + ringed(80, 108, 9, 4, 8) + [q for j in (-1, 0, 1) for q in line((92, 112 + 5 * j), (112, 116 + 14 * j), w=2.8)]
    s += put(d, 70, -100, 1.0) + [q for y, r in ((40, 6), (64, 9), (96, 7), (122, 11)) for q in ringed(104 + 9 * math.sin(y), y, r, 3, 7)]
    o = soft((-34, 40), (-46, 84), (-22, 116), (16, 116), (40, 86), (30, 40), w=5.4) + ringed(-14, 66, 8, 4, 8) + ringed(12, 66, 8, 4, 8) + ringed(-12, 65, 3, 3, 5) + ringed(14, 65, 3, 3, 5)
    o += [q for a, b, c, e in (((-34, 40), (-70, 20), (-96, 34), (-88, 54)), ((-24, 34), (-54, 0), (-92, 2), (-106, 18)), ((-10, 32), (-24, -4), (-54, -14), (-62, 0)), ((4, 32), (4, 0), (24, -14), (38, 0)), ((18, 34), (44, 4), (80, 0), (92, 18)), ((30, 40), (66, 34), (82, 66), (70, 96))) for q in soft(a, b, c, e, w=6)] + shape((56, 98), (62, 126), (78, 124), (76, 108), (94, 102), (92, 92), w=4)
    s += put(o, 300, -92, 1.05) + put(shape((-40, 0), (-40, 34), (40, 34), (40, 0), w=5) + soft((-40, 38), (-46, 62), (-20, 82), (24, 78), (40, 40), w=5) + line((-40, 38), (40, 40), w=4) + [q for x, y in ((-24, 44), (-10, 48), (4, 45), (18, 47), (-2, 56)) for q in ringed(x, y, 6, 3, 7)] + shape((-6, 14), (6, 14), (6, 26), (-6, 26), w=3.4), 172, -102, 0.8)
    s += [q for x, l in ((-560, 150), (-534, 110), (-96, 130), (-120, 90), (430, 170), (456, 130), (400, 100), (590, 120)) for q in soft(*[(x + 12 * math.sin(4 * u + x), -100 + l * u) for u in np.linspace(0, 1, 7)], w=5) + [p for u in (0.3, 0.5, 0.7, 0.88) for p in line((x + 12 * math.sin(4 * u + x), -100 + l * u), (x + 12 * math.sin(4 * u + x) + 15 * (-1) ** int(10 * u), -90 + l * u), w=3.2)]]
    fish = soft((-22, 0), (-4, 12), (18, 8), (26, 0), (18, -8), (-4, -11), closed=True, w=4) + line((-20, 0), (-36, 12), (-33, -11), (-20, 0), w=3.8) + ringed(16, 2, 2, 2.6, 5)
    s += [q for i, (x, y) in enumerate(((-20, 96), (-62, 74), (-66, 116), (-112, 98), (470, 96), (512, 72), (520, 118), (566, 94), (330, 140), (214, 150), (260, 172))) for q in put(fish, x, y, 0.92 if i < 8 else 0.7)]
    s += line((540, -100), (540, -10), w=6) + ringed(540, 2, 11, 4.6, 9) + line((518, -20), (562, -20), w=5) + soft((492, -62), (506, -92), (540, -104), (574, -92), (588, -62), w=6) + line((484, -72), (492, -58), (506, -66), w=4) + line((574, -66), (588, -58), (596, -72), w=4)
    return band(s, 6, still=True)


def beetlemarch():
    """Everybody small, going somewhere: a stag beetle, a caterpillar, ants with a leaf, a snail being overtaken."""
    W = span(8); h = W / 2
    leg = lambda x, y, d: line((x, y), (x + 11 * d, y + 11), (x + 20 * d, 0), w=3.8)
    beetle = soft((-54, 16), (-50, 46), (-16, 60), (22, 50), (30, 20), closed=True, w=5) + line((-52, 20), (30, 24), w=3.4) + soft((30, 20), (34, 44), (54, 44), (60, 24), closed=True, w=4.6) + soft((56, 40), (78, 58), (104, 50), (100, 40), w=4.8) + line((86, 55), (88, 44), w=3.8) + soft((58, 26), (76, 26), (90, 32), w=4.2) + ringed(52, 36, 2.6, 2.8, 5) + leg(38, 18, 1) + leg(10, 16, 1) + leg(-12, 16, -1) + leg(-36, 16, -1)
    ant = ringed(-26, 24, 15, 4.4, 10, 0.75) + ringed(0, 25, 8, 4, 8) + ringed(20, 30, 11, 4.2, 9) + soft((26, 38), (36, 52), (46, 48), w=3.2) + leg(4, 18, 1) + leg(0, 18, -1) + line((-3, 18), (-14, 9), (-18, 0), w=3.6)
    leaf = soft((-40, 64), (-10, 92), (36, 96), (62, 80), (30, 58), (-10, 54), closed=True, w=4.4) + line((-52, 58), (62, 80), w=3.4) + [q for x in (-16, 6, 28) for q in line((x, 67 + 0.2 * x), (x + 14, 84 + 0.05 * x), w=2.8) + line((x, 67 + 0.2 * x), (x + 16, 62), w=2.8)]
    snail = soft((-58, 4), (-20, 8), (30, 8), (46, 22), (52, 46), (64, 48), (70, 34), (62, 10), (40, 0), (-40, 0), closed=True, w=4.6) + soft(*[(-8 + r * math.cos(a), 40 + r * math.sin(a)) for r, a in zip(np.linspace(37, 4, 22), np.linspace(-1.3, 12.4, 22))], w=4.4, n=2) + line((56, 48), (58, 64), w=3.4) + line((63, 47), (69, 62), w=3.4)
    s = line((-h, 0), (h, 0), w=4.4) + put(beetle, 352, 2, 1.18) + put(ant + leaf, 206, 2, 1.0) + put(ant, 128, 2, 0.9) + put(snail, 16, 2, 1.06) + put(ant, 30, 80, 0.62)
    c = [(-346 + 27 * i, 22 + 17 * max(0.0, math.sin(1.05 * i - 0.6)) ** 1.2) for i in range(10)]
    s += [q for i, (x, y) in enumerate(c) for q in ringed(x, y, 17, 4.4, 12) + line((x - 4, y - 15), (x - 5, y - 23), w=4) + line((x + 5, y - 15), (x + 5, y - 23), w=4) + ringed(x, y + 3, 5, 3, 6)] + ringed(c[-1][0] + 26, c[-1][1] + 8, 20, 4.8, 13) + ringed(c[-1][0] + 34, c[-1][1] + 13, 3, 3, 6) + line((c[-1][0] + 26, c[-1][1] + 28), (c[-1][0] + 20, c[-1][1] + 46), w=3.4) + line((c[-1][0] + 32, c[-1][1] + 27), (c[-1][0] + 38, c[-1][1] + 45), w=3.4)
    s += put(ant, -416, 2, 0.9) + put(ant + ringed(6, 62, 22, 4.4, 14) + line((6, 44), (14, 36), w=3.4), -h + 4 + 0, 2, 0.0001)[:0]
    s += [q for x, l, d in ((-452, 170, 16), (-230, 196, -14), (-60, 150, 18), (90, 184, -18), (268, 164, 14), (446, 190, -16)) for q in soft((x, 0), (x + d * 0.3, l * 0.55), (x + d, l * 0.92), (x + d * 2.6, l), w=3.6)]
    fly = lambda t: soft((-22, 0), (0, 6), (24, 0), (0, -6), closed=True, w=4) + soft((4, 5), (-10, 34), (-26, 32), (-6, 5), w=3.4) + soft((8, 5), (6, 36), (22, 34), (12, 4), w=3.4) + ringed(27, 1, 5, 3.4, 7)
    return band(s + put(fly(0), -150, 140, 1.0, turn=0.2) + put(fly(1), 190, 156, 0.8, turn=-0.1) + put(fly(1), 330, 138, 0.9, turn=0.1), 8)


def balloonrace():
    """Balloons, all sizes, in a wind; one has a cow in it."""
    W = span(8); h = W / 2
    def balloon(kind):
        t = np.linspace(-2.05, 2.05, 17)
        out = [(62 * math.sin(a), 74 + 62 * math.cos(a) * (1.0 if math.cos(a) > 0 else 1.12)) for a in t]
        s = soft((-9, -14), *out, (9, -14), w=5, n=2) + line((-9, -14), (9, -14), w=4)
        s += [q for f in (-0.62, -0.22, 0.22, 0.62) for q in soft((8 * f, -14), (52 * f * 0.9, 24), (62 * f, 76), (44 * f, 120), (0, 136), w=3)]
        if kind == 1:
            s += line(*[(x, 66 + (9 if i % 2 else -5)) for i, x in enumerate(np.linspace(-61, 61, 13))], w=3.4)
        elif kind == 2:
            s += soft((-60, 84), (0, 72), (60, 84), w=3.4) + soft((-58, 54), (0, 42), (58, 54), w=3.4)
        s += [q for x in (-9, 9) for q in line((x, -14), (x * 1.5, -44), w=2.8)] + shape((-16, -44), (16, -44), (13, -68), (-13, -68), w=4.4) + line((-14, -56), (14, -56), w=2.8)
        if kind == 2:
            s += ringed(6, -30, 9, 4, 8, 0.9) + ringed(14, -34, 5, 3.2, 6) + line((2, -22), (-4, -14), w=3.2) + line((9, -22), (14, -15), w=3.2)
        else:
            s += ringed(-5, -34, 5, 3.4, 7) + ringed(7, -35, 5, 3.4, 7) + (line((7, -38), (22, -28), w=3) if kind else [])
        return s
    s = [q for i, (x, y, k) in enumerate(((-386, 20, 1.12), (-236, -52, 0.86), (-150, 66, 0.72), (-20, -10, 1.2), (118, 62, 0.62), (190, -56, 0.95), (330, 24, 1.08), (430, -88, 0.56))) for q in put(balloon(i % 3), x, y, k)]
    for x, y, k in ((-300, 126, 1), (60, -112, 1.1), (262, 142, 0.8), (-100, -120, 0.8)):
        s += put(soft((-52, 0), (-58, 14), (-38, 24), (-22, 36), (4, 34), (18, 24), (42, 24), (54, 10), (48, 0), closed=True, w=4), x, y, k)
    s += [q for x, y in ((-60, 134), (-32, 142), (250, 30), (276, 40)) for q in soft((x - 13, y + 4), (x - 5, y + 8), (x, y), (x + 5, y + 8), (x + 13, y + 4), w=3.4)]
    return band(s, 8)


def highstreet():
    """The street at half past five: a bus with everybody on it, a bicycle, a van, a very small car with a very large driver."""
    W = span(6); h = W / 2
    s = line((-h, 0), (h, 0), w=4.6) + line((-h, -8), (h, -8), w=3)
    bus = shape((-150, 14), (-150, 158), (128, 158), (140, 146), (144, 14), w=5.2) + line((-150, 88), (142, 88), w=4) + line((-150, 80), (142, 80), w=3) + [q for x in (-88, 88) for q in wheel(x, 16, 24, 4)] + shape((-140, 22), (-116, 22), (-116, 74), (-140, 74), w=3.8)
    bus += [q for i, x in enumerate(np.linspace(-124, 116, 7)) for q in shape((x - 15, 102), (x + 15, 102), (x + 15, 144), (x - 15, 144), w=3.4) + ringed(x + 2 * (-1) ** i, 122, 6.5, 3.2, 7) + soft((x - 11, 103), (x - 6, 113), (x + 8, 113), (x + 11, 103), w=3)] + [q for i, x in enumerate(np.linspace(-88, 78, 5)) for q in shape((x - 15, 44), (x + 15, 44), (x + 15, 74), (x - 15, 74), w=3.4) + (ringed(x, 60, 6.5, 3.2, 7) if i != 2 else [])] + shape((106, 40), (138, 40), (136, 74), (106, 74), w=3.6) + ringed(120, 56, 7, 3.4, 8)
    s += put(bus, 380, 0, 1.0)
    van = shape((-90, 14), (-90, 110), (34, 110), (40, 74), (78, 66), (84, 14), w=5) + shape((44, 72), (40, 102), (56, 98), (70, 72), w=3.8) + [q for x in (-54, 50) for q in wheel(x, 14, 20, 4)] + soft((-70, 62), (-50, 84), (-10, 84), (6, 62), (-10, 44), (-50, 44), closed=True, w=3.8) + line((-52, 64), (-12, 64), w=3.6) + ringed(54, 84, 5, 3, 6)
    s += put(van, 130, 0, 1.0)
    bike = wheel(-36, 26, 26, 5) + wheel(38, 26, 26, 5) + line((-36, 26), (-16, 60), (24, 60), (0, 26), (-36, 26), w=4) + line((-22, 68), (0, 26), w=4) + line((38, 26), (22, 72), (34, 78), w=4) + line((-32, 70), (-12, 70), w=5) + ringed(12, 136, 10, 4.4, 9) + soft((8, 124), (-10, 104), (-20, 74), w=6.4) + line((-18, 76), (12, 62), (4, 22), w=5) + line((4, 116), (24, 98), (34, 80), w=4.4) + shape((38, 82), (62, 82), (58, 104), (42, 104), w=3.8) + soft((46, 104), (40, 124), (54, 120), (62, 128), (56, 104), w=3.6)
    s += put(bike, -20, 0, 0.96)
    car = soft((-62, 16), (-64, 38), (-44, 44), (-32, 72), (18, 74), (38, 46), (62, 40), (64, 16), w=5) + line((-64, 14), (64, 14), w=4.4) + wheel(-36, 14, 16, 3) + wheel(38, 14, 16, 3) + ringed(2, 92, 17, 4.6, 12) + line((-14, 100), (-8, 116), (12, 116), (18, 100), w=4) + line((-22, 102), (26, 102), w=4) + soft((-20, 46), (-14, 72), w=4) + ringed(8, 94, 2.4, 2.8, 5) + line((22, 62), (30, 50), w=4) + soft((62, 34), (72, 34), (72, 26), (62, 26), w=3.6)
    s += put(car, -176, 0, 1.0)
    for i, x in enumerate((-280, -338, -410)):
        s += put(man(0.5 * (-1) ** i, ((12, 40), (6, 26)), (None, "tall", "cone")[i]), x, 0, (1.4, 1.6, 0.9)[i], flip=i == 1) + (shape((x + 6, 24), (x + 30, 24), (x + 30, 44), (x + 6, 44), w=3.6) if i == 0 else [])
    s += put(lion(False), -466, 0, 0.46) + soft((-440, 24), (-424, 40), (-414, 30), w=3)
    s += line((-548, 0), (-548, 150), w=5) + shape((-562, 150), (-534, 150), (-530, 176), (-566, 176), w=4) + line((-570, 178), (-548, 196), (-526, 178), w=4) + line((-572, 138), (-524, 138), w=3.6) + shape((-610, 0), (-610, 84), (-576, 84), (-576, 0), w=4.4) + soft((-610, 84), (-593, 98), (-576, 84), w=4.4) + shape((-603, 54), (-583, 54), (-583, 64), (-603, 64), w=3.2)
    return band(s, 6)


def harvesthome():
    """The end of the harvest: a loaded cart, a windmill, stooks, and a scarecrow with friends."""
    W = span(6); h = W / 2
    s = waves(h, 0, 4, 3, 4.6, 61)
    s += put(horse(2), 40, 2, 1.1) + line((96, 70), (100, 60), w=3) + line((-20, 56), (-86, 44), w=4.4) + line((-86, 44), (-300, 44), w=5) + wheel(-126, 30, 30, 5) + wheel(-262, 34, 36, 6)
    s += soft((-306, 48), (-330, 92), (-310, 136), (-250, 158), (-170, 154), (-104, 132), (-82, 90), (-96, 48), w=5) + [q for i in range(17) for q in line((-300 + 12.4 * i, 70 + 34 * abs(math.sin(2.3 * i))), (-288 + 12.4 * i, 92 + 34 * abs(math.sin(2.3 * i))), w=3)] + put(ringed(14, 40, 8, 4, 8) + line((8, 32), (-10, 6), (16, 4), (36, 12), w=5) + line((4, 26), (24, 22), w=4), -206, 152, 1.0) + line((-150, 146), (-124, 194), w=3.4) + line((-134, 196), (-124, 194), (-118, 184), w=3.2)
    m = line((-34, 0), (-22, 104), w=5) + line((34, 0), (22, 104), w=5) + soft((-24, 104), (-16, 126), (16, 126), (24, 104), w=4.8) + line((-24, 104), (24, 104), w=4) + soft((-9, 0), (-9, 24), (0, 32), (9, 24), (9, 0), w=4) + shape((-6, 62), (6, 62), (6, 78), (-6, 78), w=3.4)
    for a in np.arange(4) * TAU / 4 + 0.5:
        c, d = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        o = np.array([0, 110.0])
        m += line(o, o + 86 * c, w=4) + line(o + 20 * c, o + 20 * c + 18 * d, o + 84 * c + 18 * d, o + 84 * c, w=3.4) + [q for t in (36, 52, 68) for q in line(o + t * c, o + t * c + 18 * d, w=2.8)]
    s += put(m, -500, 0, 1.0)
    s += [q for x, k in ((196, 1.0), (262, 0.86), (-390, 0.8), (572, 0.9)) for q in put([p for d in (-26, -14, 0, 14, 26) for p in soft((d, 0), (d * 0.24, 44), (d * 0.9, 88), w=4)] + line((-9, 46), (9, 46), w=5) + [p for d in (-24, -12, 0, 12, 24) for p in line((d, 86), (d + 6, 96), w=3.2) + line((d, 86), (d - 6, 95), w=3.2)], x, 2, k)]
    x = 420
    s += line((x, 0), (x, 116), w=5) + line((x - 58, 92), (x + 58, 92), w=5) + ringed(x, 128, 14, 4.6, 11) + line((x - 24, 138), (x + 24, 138), w=4.4) + line((x - 14, 139), (x - 10, 162), (x + 11, 160), (x + 14, 139), w=4.4) + line((x - 48, 98), (x - 46, 70), (x - 20, 78), (x - 26, 34), (x - 8, 42), (x + 4, 32), (x + 24, 36), (x + 20, 78), (x + 46, 70), (x + 48, 98), w=4.2) + put(bird(1, 0), x - 46, 98, 0.8) + put(bird(1, 0), x + 46, 98, 0.7, flip=True) + put(bird(1, 1), x + 110, 40, 0.9, flip=True)
    s += [q for x_ in np.linspace(-600, 600, 31) for q in line((x_, 0), (x_ - 5, 13), w=2.8) + line((x_ + 5, 0), (x_ + 8, 15), w=2.8)] + ringed(300, 168, 24, 4.6, 16) + [q for a in np.arange(12) * TAU / 12 for q in line((300 + 32 * math.cos(a), 168 + 32 * math.sin(a)), (300 + 42 * math.cos(a), 168 + 42 * math.sin(a)), w=3.4)]
    return band(s, 6, still=True)


def hurdles():
    """A hurdles race with no last hurdle, and a tortoise in lane one."""
    W = span(8); h = W / 2
    s = line((-h, 0), (h, 0), w=4.6) + line((-h, -20), (h, -20), w=3.4) + line((-h, -44), (h, -44), w=3.4)
    over = ringed(24, 98, 9, 4.6, 9) + soft((18, 88), (4, 72), (-6, 54), w=6.6) + line((-6, 54), (24, 60), (62, 62), (70, 68), w=5) + line((-6, 54), (-34, 50), (-46, 66), (-54, 62), w=5) + line((16, 86), (36, 78), (54, 86), w=4.4) + line((16, 86), (-8, 88), (-20, 74), w=4.4)
    run = ringed(16, 96, 9, 4.6, 9) + soft((12, 86), (4, 68), (0, 46), w=6.6) + line((0, 46), (26, 38), (22, 12), (32, 8), w=5) + line((0, 46), (-12, 24), (-38, 26), (-42, 16), w=5) + line((10, 84), (30, 68), (44, 82), w=4.4) + line((10, 84), (-14, 72), (-22, 52), w=4.4)
    hurdle = shape((-3, 0), (-3, 52), (5, 52), (5, 0), w=4.4) + line((-22, 0), (12, 0), w=4.6) + line((-3, 40), (5, 40), w=3.4)
    for i in range(4):
        x = -h + W * (i + 0.5) / 4
        s += put(hurdle, x, 0, 1.1) + (put(over, x + 4, 18 + 5 * (i % 2), 1.18) if i != 2 else put(run, x - 66, 0, 1.18)) + (put(run, x + 116, 0, 1.12) if i in (0, 3) else [])
    s += line((-h + W * 0.375 + 90, 0), (-h + W * 0.375 + 142, 16), w=4.6) + line((-h + W * 0.375 + 130, 0), (-h + W * 0.375 + 154, 40), w=4.6)      # one that did not go well
    s += put(tortoise(), 210, -20, 0.62) + [q for i, x in enumerate(np.linspace(-h, h, 25)[:-1]) for q in ringed(x + W / 48, 150 + 5 * (-1) ** i, 7, 3.4, 7) + soft((x + W / 48 - 13, 132), (x + W / 48 - 9, 142 + 5 * (-1) ** i), (x + W / 48 + 9, 142 + 5 * (-1) ** i), (x + W / 48 + 13, 132), w=3.4)] + line((-h, 128), (h, 128), w=4) + [q for x in np.linspace(-h, h, 9)[:-1] for q in line((x + 30, 170), (x + 30, 200), (x + 54, 192), (x + 30, 184), w=3.2)]
    return band(s, 8)


def minecarts():
    """A mine, on the way out: full tubs, tired people, a lamp each, and a canary who is fine."""
    W = span(8); h = W / 2
    s = line((-h, 0), (h, 0), w=5) + [q for x in np.linspace(-h, h, 33)[:-1] for q in line((x + 6, -4), (x + 6, -11), (x + 20, -11), (x + 20, -4), w=3)]
    rng = np.random.default_rng(1607)
    def tub(k):
        t = line((-42, 66), (-34, 20), (34, 20), (42, 66), w=5) + line((-46, 66), (46, 66), w=5) + wheel(-20, 12, 12, 3) + wheel(20, 12, 12, 3) + line((-38, 44), (38, 44), w=3.4) + line((34, 24), (56, 24), w=4)
        for x, y, r in ((-28, 74, 13), (-8, 80, 15), (14, 78, 14), (32, 73, 11), (2, 96, 12)) if k else ():
            a = np.arange(6) * TAU / 6 + rng.uniform(0, 1)
            t += shape(*[(x + r * rng.uniform(0.75, 1.1) * math.cos(b), y + r * rng.uniform(0.75, 1.1) * math.sin(b)) for b in a], w=3.8)
        return t
    miner = lambda bend, tool: ringed(4 + bend, 74, 9, 4.4, 9) + line((-7 + bend, 78), (-2 + bend, 89), (12 + bend, 87), (18 + bend, 78), (-9 + bend, 78), w=4) + ringed(15 + bend, 85, 3.6, 3, 6) + line((21 + bend, 86), (44 + bend, 92), w=2.8) + line((21 + bend, 83), (44 + bend, 76), w=2.8) + soft((bend, 64), (-6, 48), (-2, 32), w=6.4) + line((-2, 32), (14, 18), (12, 0), (20, 0), w=5) + line((-2, 32), (-10, 16), (-26, 4), (-20, 0), w=5) + (line((bend, 60), (22, 46), (40, 50), w=4.6) if tool == 0 else line((bend, 60), (20, 48), w=4.6) + line((-20, 34), (32, 90), w=4) + soft((14, 100), (34, 92), (44, 74), w=5))
    for i, x in enumerate((-400, -266, -132)):
        s += put(tub(1), x, 2, 1.12)
    s += put(miner(8, 0), -34 - 440 + 0, 2, 0.001)[:0] + put(tub(0) + ringed(0, 84, 9, 4.4, 9) + line((0, 74), (0, 62), w=6) + line((-10, 88), (-4, 98), (8, 97), (13, 88), w=4) + line((0, 70), (20, 62), w=4.4), 2, 2, 1.12)
    s += put(miner(4, 1), 116, 2, 1.36) + put(miner(6, 1), 206, 2, 1.24) + put(miner(5, 0), 296, 2, 1.36) + put(ringed(0, 0, 18, 4, 12, 1.15) + [q for d in (-9, 0, 9) for q in line((d, -19), (d, 19), w=2.6)] + ringed(0, 24, 5, 3, 6) + put(bird(1, 0), -6, -8, 0.36), 356, 44, 1.1)
    a = np.linspace(0, TAU, 6)[:-1]
    s += put(horse(2, True), 414, 2, 0.72)
    for x in np.linspace(-h, h, 5)[:-1]:                                                  # props, a roof
        s += line((x + 60, 0), (x + 64, 160), w=6) + line((x + 30, 162), (x + 98, 162), w=6) + line((x + 64, 130), (x + 86, 160), w=4) + line((x + 63, 130), (x + 42, 160), w=4)
    s += line(*[(x, 178 + 9 * math.sin(5 * math.pi * i / 24) * (-1) ** i) for i, x in enumerate(np.linspace(-h, h, 49))], w=4)
    return band(s, 8)


def danse():
    """Skeletons, dancing, one on the fiddle. They have nothing to get up for."""
    W = span(8); h = W / 2
    def bones(arms, legs, extra=()):
        s = soft((-11, 128), (-13, 142), (0, 153), (13, 142), (11, 128), w=4.8) + shape((-7, 128), (7, 128), (6, 119), (-6, 119), w=3.8) + ringed(-5, 138, 3.4, 3.4, 6) + ringed(6, 138, 3.4, 3.4, 6) + [q for x in (-3, 0, 3) for q in line((x, 126), (x, 121), w=2.4)]
        s += line((0, 118), (0, 58), w=5) + [q for y, r in ((106, 17), (97, 18), (88, 17), (79, 14)) for q in soft((-r, y - 6), (-r * 0.6, y + 2), (0, y + 1), (r * 0.6, y + 2), (r, y - 6), w=3.4)] + soft((-15, 60), (-10, 50), (0, 56), (10, 50), (15, 60), (0, 64), closed=True, w=4.4) + line((-19, 112), (19, 112), w=4.4)
        for e, pts in zip((-1, 1), arms):
            s += line((19 * e, 112), *pts, w=4.4) + ringed(*pts[0], 3, 3.4, 5) + [q for d in (-6, 0, 6) for q in line(pts[-1], (pts[-1][0] + 7 * e, pts[-1][1] + d + 3), w=2.8)]
        for e, pts in zip((-1, 1), legs):
            s += line((10 * e, 54), *pts, w=4.8) + ringed(*pts[0], 3.4, 3.4, 5)
        return s + list(extra)
    fiddle = put(soft((-10, 0), (-13, 11), (-7, 18), (-9, 28), (0, 34), (9, 28), (7, 18), (13, 11), (10, 0), closed=True, w=4) + line((0, 30), (0, 62), w=4), 24, 112, 0.9, turn=-1.25) + line((26, 86), (62, 146), w=3.4)
    poses = [((((-42, 94), (-58, 122)), ((36, 96), (50, 118))), (((-16, 28), (-34, 6), (-24, 0)), ((26, 38), (18, 4), (30, 2))), fiddle),
             ((((-40, 128), (-34, 158)), ((40, 128), (34, 158))), (((-30, 42), (-14, 18), (-4, 22)), ((14, 28), (12, 0), (24, 0))), ()),
             ((((-38, 96), (-20, 84)), ((38, 96), (20, 84))), (((-24, 34), (-30, 0), (-18, 0)), ((24, 34), (30, 0), (42, 0))), ()),
             ((((-44, 108), (-62, 130)), ((44, 108), (64, 96))), (((-14, 28), (-12, 0), (0, 0)), ((34, 46), (62, 52), (66, 62))), line((-14, 150), (-12, 176), (12, 176), (14, 150), w=4) + line((-24, 150), (24, 150), w=4.4)),
             ((((-40, 90), (-54, 70)), ((42, 124), (58, 146))), (((-34, 40), (-52, 22), (-44, 14)), ((12, 28), (8, 0), (20, 0))), ())]
    s = line((-h, 0), (h, 0), w=4.4)
    for i in range(6):
        a, l, e = poses[(0, 1, 2, 3, 4, 1)[i]]
        s += put(bones(a, l, e), -h + W * (i + 0.5) / 6, (2, 12, 0, 0, 8, 6)[i], 1.08, flip=i in (3, 5), turn=(0.0, 0.06, -0.05, 0.10, -0.08, 0.05)[i])
    for i in range(6):                                                                    # headstones they got out from behind
        x = -h + W * (i + 1) / 6 - (0.001 if i == 5 else 0)
        s += put(soft((-17, 0), (-17, 34), (0, 50), (17, 34), (17, 0), w=4) + line((-8, 30), (8, 30), w=3) + line((-7, 21), (7, 21), w=3), x - 10, 0, 0.92, turn=0.07 * (-1) ** i)
    s += [q for i, x in enumerate(np.linspace(-430, 430, 8)) for q in ringed(x, 186 + 10 * math.sin(2 * i), 5, 4, 6) + line((x + 5, 186 + 10 * math.sin(2 * i)), (x + 6, 206 + 10 * math.sin(2 * i)), (x + 16, 200 + 10 * math.sin(2 * i)), w=3)]
    return band(s, 8)


def orchestra():
    """The whole orchestra, in a row, and the conductor at the end of it, who can't see most of them."""
    W = span(6); h = W / 2
    s = line((-h, 0), (h, 0), w=4.6) + line((-h, 178), (h, 178), w=4) + [q for x in np.linspace(-h, h, 17)[:-1] for q in soft((x, 178), (x + W / 32, 152), (x + W / 16, 178), w=3.6) + line((x, 178), (x, 156), w=3.4)]
    sat = lambda arms: ringed(0, 92, 11, 4.6, 10) + soft((0, 80), (-5, 60), (-4, 38), w=6.6) + line((-4, 38), (24, 38), (26, 2), (36, 2), w=5) + line((-18, 34), (14, 34), w=4.4) + line((-14, 34), (-16, 0), w=4) + line((10, 34), (12, 0), w=4) + [q for p in arms for q in line((-1, 76), *p, w=4.4)]
    stand = lambda x: line((x, 2), (x, 52), w=3.4) + line((x - 9, 0), (x, 8), (x + 9, 0), w=3.4) + line((x - 12, 50), (x + 4, 76), w=5)
    violin = lambda: sat((((22, 64), (38, 84)), ((20, 70), (30, 92)))) + put(soft((-7, 0), (-9, 9), (-5, 14), (-6, 22), (0, 27), (6, 22), (5, 14), (9, 9), (7, 0), closed=True, w=3.6) + line((0, 24), (0, 48), w=3.6), 10, 84, 0.95, turn=-1.25) + line((14, 62), (44, 112), w=3.2)
    cello = lambda: sat((((24, 66), (30, 88)), ((26, 60), (44, 44)))) + put(soft((-19, 0), (-23, 22), (-13, 34), (-16, 52), (0, 60), (16, 52), (13, 34), (23, 22), (19, 0), closed=True, w=4.4) + line((0, 56), (0, 104), w=4.4) + line((0, 0), (0, -12), w=3.4) + ringed(0, 108, 4, 3.4, 6), 36, 12, 0.92, turn=0.16) + line((14, 46), (72, 40), w=3.4)
    horn = lambda: sat((((22, 62), (34, 66)), ((18, 58), (30, 54)))) + ringed(38, 62, 15, 4.4, 12) + ringed(38, 62, 9, 3.2, 9) + soft((12, 90), (24, 84), (30, 74), w=4) + line((48, 50), (68, 46), w=4.4) + line((50, 52), (66, 26), (74, 50), w=4.4)
    flute = lambda: sat((((22, 78), (30, 90)), ((26, 74), (48, 88)))) + line((8, 90), (66, 92), w=5)
    drums = lambda: put(man(0, ((22, 58), (34, 50))), 0, 0, 1.4) + [q for x in (56, 116) for q in soft((x - 28, 52), (x - 24, 22), (x, 10), (x + 24, 22), (x + 28, 52), w=4.6) + line((x - 30, 52), (x + 30, 52), w=5) + line((x - 14, 14), (x - 20, 0), w=3.6) + line((x + 14, 14), (x + 20, 0), w=3.6)] + line((46, 68), (80, 96), w=3.4) + ringed(82, 98, 5, 4, 6)
    harp = lambda: sat((((26, 70), (44, 70)), ((26, 62), (50, 50)))) + line((34, 2), (78, 2), (84, 150), w=5) + soft((84, 150), (66, 128), (46, 132), (30, 112), w=5) + line((30, 112), (40, 4), w=5) + [q for t in np.linspace(0.12, 0.88, 7) for q in line((30 + 54 * t, 116 + 20 * t), (40 + 34 * t, 6), w=2.4)]
    bass = lambda: put(man(0, ((20, 58), (24, 62))), 0, 0, 1.5) + put(soft((-26, 0), (-31, 30), (-18, 46), (-21, 70), (0, 82), (21, 70), (18, 46), (31, 30), (26, 0), closed=True, w=4.8) + line((0, 78), (0, 142), w=5) + ringed(0, 147, 5, 3.6, 6), 48, 8, 0.96, turn=0.04) + line((22, 50), (92, 44), w=3.6)
    x = -h + 34
    for make, w in ((drums, 178), (bass, 118), (horn, 100), (horn, 104), (harp, 128), (flute, 104), (cello, 118), (cello, 118), (violin, 88), (violin, 88)):
        s += put(make(), x, 2, 1.0)
        x += w
    s += stand(x - 14) + shape((x + 24, 0), (x + 24, 22), (x + 92, 22), (x + 92, 0), w=4.6)
    s += put(ringed(0, 66, 8, 4.4, 9) + soft((-7, 72), (-15, 82), (-2, 80), (6, 90), (10, 76), w=3.4) + line((0, 57), (1, 28), w=6.4) + soft((6, 56), (12, 36), (16, 14), w=3.6) + line((1, 28), (-4, 14), (-3, 0), (-10, 0), w=4.6) + line((1, 28), (7, 14), (5, 0), (-2, 0), w=4.6) + line((0, 50), (-18, 58), (-28, 76), w=4.2) + line((0, 50), (-14, 40), (-30, 46), w=4.2) + line((-28, 76), (-44, 96), w=3), x + 60, 24, 1.36)
    return band(s, 6, still=True)


BORDERS = {"Cavehunt": cavehunt, "Bloodstream": bloodstream, "Woodside": woodside, "Undersoil": undersoil, "Factory": factory, "Ascent": ascent, "Towpath": towpath, "Seabed": seabed,
           "Beetlemarch": beetlemarch, "Balloonrace": balloonrace, "Highstreet": highstreet, "Harvesthome": harvesthome, "Hurdles": hurdles, "Minecarts": minecarts, "Danse": danse, "Orchestra": orchestra}
LOOPS = {"Cavehunt": 180, "Bloodstream": 160, "Factory": 240, "Ascent": 300, "Towpath": 360, "Beetlemarch": 360, "Balloonrace": 300, "Highstreet": 200, "Hurdles": 160, "Minecarts": 240, "Danse": 320}
