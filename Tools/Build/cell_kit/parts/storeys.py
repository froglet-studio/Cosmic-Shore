"""Twelve more walls that are one tall picture, made as those in murals.py are: a block of flats with its front off, a pothole and the people down it, the
inside of a pyramid, one living cell, a dresser, a mountain with skiers, a fire mountain cut in half, a web, a library, a clock tower, a family tree and a
kelp forest."""
from __future__ import annotations

import math

import numpy as np

from .friezes import bird, line, lion, man, put, ringed, shape, soft, span, wheel
from .borders import tree
from .moving_walls import TAU
from .murals import cloud, fish, tall, waves


def box(x0, y0, x1, y1, w=5.0):
    return shape((x0, y0), (x1, y0), (x1, y1), (x0, y1), w=w)


def sitting(k=1.0):
    """Somebody on a chair, facing right; the seat is at 34."""
    return put(ringed(2, 92, 12, 5, 10) + line((0, 80), (-6, 40), w=7) + line((-6, 40), (28, 40), (30, 2), (40, 2), w=5.4) + line((-2, 68), (22, 54), (36, 62), w=5), 0, 0, k)


def chair():
    return line((-22, 90), (-22, 0), w=5) + line((-22, 34), (18, 34), (18, 0), w=5)


def flats():
    """A block of flats with the front off, at a quarter past seven in the evening."""
    h = span(5) / 2
    x, y, W, H = -480, -820, 320, 235
    s = [q for i in range(4) for q in line((x + W * i, y), (x + W * i, y + 7 * H), w=6)] + [q for j in range(8) for q in line((x, y + H * j), (x + 3 * W, y + H * j), w=6)]
    s += line((x - 40, y + 7 * H), (x + 60, y + 7 * H + 130), (x + 3 * W - 60, y + 7 * H + 130), (x + 3 * W + 40, y + 7 * H), w=6) + [q for u in (0.24, 0.62) for q in box(x + 3 * W * u, y + 7 * H + 130, x + 3 * W * u + 70, y + 7 * H + 210)] + put(lion(False), 40, y + 7 * H + 130, 0.6) + put(bird(1, 0), 250, y + 7 * H + 132, 1.2)
    o = lambda i, j: (x + W * i, y + H * j)
    at = lambda i, j, q: put(q, *o(i, j))
    lamp = line((160, 235), (160, 196), w=3.4) + line((132, 176), (146, 198), (174, 198), (188, 176), (132, 176), w=4.4)
    window = box(216, 90, 290, 180, 4.6) + line((253, 90), (253, 180), w=3.4) + line((216, 135), (290, 135), w=3.4)
    bed = line((30, 0), (30, 90), w=5.4) + line((30, 44), (210, 44), (210, 0), w=5.4) + soft((62, 46), (90, 78), (150, 72), (206, 50), w=5) + ringed(52, 64, 13, 5, 10) + [q for a, b, c in ((70, 104, 10), (96, 130, 14), (128, 164, 18)) for q in line((a - c, b + c), (a + c, b + c), (a - c, b - c), (a + c, b - c), w=4)]
    s += at(0, 6, bed + window)
    s += at(1, 6, put(sitting() + chair(), 74, 0, 1.0) + box(150, 40, 262, 108) + box(158, 48, 254, 100, 3.6) + line((166, 40), (160, 0), w=4.4) + line((246, 40), (252, 0), w=4.4) + line((206, 108), (180, 146), w=3.6) + line((206, 108), (236, 146), w=3.6) + lamp)
    s += at(2, 6, box(30, 0, 100, 150) + ringed(65, 114, 20, 4.6, 12) + line((65, 114), (65, 128), w=3.6) + line((65, 114), (74, 108), w=3.6) + line((65, 82), (65, 36), w=3.6) + ringed(65, 32, 9, 4.6, 8) + put(man(0, ((14, 60), (22, 84))), 180, 0, 1.4) + line((140, 210), (300, 210), w=4) + [q for u in (156, 190, 226, 262) for q in line((u, 210), (u - 8, 160), (u + 18, 160), (u + 12, 210), w=4)])
    s += at(0, 5, soft((40, 60), (46, 10), (90, 0), (190, 0), (230, 12), (236, 60), w=6) + line((28, 60), (248, 60), w=6) + ringed(74, 88, 15, 5, 11) + [q for u, v, r in ((110, 70, 15), (136, 78, 18), (166, 70, 14), (196, 72, 16), (150, 104, 12), (182, 116, 9), (206, 138, 11)) for q in ringed(u, v, r, 4, 10)] + line((236, 60), (252, 96), (232, 102), w=5))
    piano = box(150, 0, 270, 126) + line((150, 62), (124, 62), (124, 48), (150, 48), w=5) + line((128, 48), (128, 0), w=4.4) + box(172, 84, 226, 116, 3.6)
    s += at(1, 5, piano + put(sitting(), 86, 0, 1.0) + line((64, 34), (104, 34), w=5) + line((70, 34), (70, 0), w=4) + line((98, 34), (98, 0), w=4) + [q for u, v in ((184, 160), (222, 184), (256, 158)) for q in ringed(u, v, 8, 4.6, 7) + line((u + 8, v), (u + 8, v + 32), (u + 22, v + 24), w=3.6)])
    s += at(2, 5, [q for u in (30, 150) for q in box(u, 0, u + 110, 200, 4.6)] + [q for u in (30, 150) for v in (50, 100, 150) for q in line((u, v), (u + 110, v), w=4)] + [q for u in (30, 150) for v in (0, 50, 100, 150) for t in range(6) if (t * 3 + v // 50 + u) % 5 for q in line((u + 12 + 16 * t, v + 4), (u + 12 + 16 * t + (4 if t % 3 == 0 else 0), v + 40), w=5)] + put(man(0, ((14, 62), (24, 70))), 286, 0, 1.35, flip=True))
    s += at(0, 4, line((40, 66), (220, 66), w=6) + line((56, 66), (56, 0), w=5) + line((204, 66), (204, 0), w=5) + put(sitting(0.98), 34, 0) + put(sitting(0.98), 226, 0, flip=True) + soft((96, 68), (104, 84), (148, 84), (156, 68), w=5) + [q for u in (110, 128, 144) for q in soft((u, 90), (u - 8, 110), (u + 6, 128), w=3.4)] + lamp)
    s += at(1, 4, put(ringed(0, 128, 14, 5, 10) + line((0, 114), (0, 62), w=7) + line((0, 62), (40, 56), (46, 20), w=5.4) + line((0, 62), (-26, 32), (-60, 40), w=5.4) + line((0, 104), (44, 116), (62, 148), w=5) + line((0, 104), (-40, 116), (-62, 146), w=5), 160, 18, 1.0) + [q for u in (60, 270) for q in ringed(u, 172, 12, 4.4, 8) + line((u + 12, 172), (u + 12, 206), w=3.6)] + line((40, 0), (280, 0), w=6))
    s += at(2, 4, box(40, 0, 150, 96) + line((40, 60), (150, 60), w=4) + ringed(68, 78, 7, 4, 7) + ringed(96, 78, 7, 4, 7) + ringed(124, 78, 7, 4, 7) + box(58, 12, 132, 50, 4) + box(66, 98, 116, 132, 5) + line((116, 124), (146, 130), w=5) + [q for u in (80, 100) for q in soft((u, 140), (u - 10, 160), (u + 8, 184), w=3.6)] + put(man(0, ((-14, 58), (-30, 62)), "tall"), 210, 0, 1.5))
    s += at(0, 3, [q for u in (56, 106, 156, 206) for q in box(u, 90, u + 34, 180, 4) + ringed(u + 17, 142, 10, 3.8, 8)] + put(sitting() + chair(), 120, 0, 0.9) + soft((40, 0), (44, 40), (56, 60), (70, 40), (74, 0), w=4.6))
    s += at(1, 3, line((60, 0), (120, 150), w=4.6) + line((180, 0), (124, 150), w=4.6) + box(74, 60, 174, 146, 5) + soft((86, 74), (108, 110), (126, 86), (146, 118), (164, 78), w=4) + put(man(0, ((-14, 54), (-34, 64)), "cone"), 246, 0, 1.5))
    s += at(2, 3, soft((40, 0), (34, 50), (52, 76), (170, 76), (190, 50), (184, 0), w=6) + line((52, 34), (174, 34), w=5) + put(lion(False), 112, 34, 0.52) + line((250, 0), (250, 130), w=4.6) + line((220, 130), (236, 172), (264, 172), (280, 130), (220, 130), w=5))
    s += at(0, 2, line((30, 0), (290, 200), w=5) + line((30, 34), (240, 196), w=4) + [q for t in np.linspace(0.05, 0.9, 10) for q in line((30 + 260 * t, 200 * t), (30 + 260 * t, 200 * t + 32), w=3.4)] + put(man(0.4, ((14, 44), (24, 54))), 210, 140, 0.95))
    s += at(1, 2, [q for u in (50, 130, 210) for q in box(u, 0, u + 66, 70, 5) + ringed(u + 33, 34, 22, 4.4, 13) + line((u + 6, 60), (u + 26, 60), w=3.4)] + line((36, 190), (284, 176), w=3.6) + [q for i, u in enumerate((60, 104, 150, 196, 240)) for q in line((u, 188 - 0.05 * u), (u - 4, 140), (u + 26, 138), (u + 24, 186 - 0.05 * u), w=4)])
    s += at(2, 2, wheel(110, 40, 40, 6) + wheel(222, 40, 40, 6) + line((110, 40), (140, 100), (206, 100), (166, 40), (110, 40), w=5) + line((222, 40), (200, 122), (222, 130), w=5) + line((132, 116), (140, 100), w=5) + line((116, 116), (150, 116), w=6))
    s += at(0, 1, box(50, 0, 130, 180) + ringed(118, 90, 5, 4, 6) + box(180, 60, 270, 170, 4.4) + soft((180, 170), (206, 130), (196, 60), w=4) + soft((270, 170), (244, 130), (254, 60), w=4))
    s += at(1, 1, box(90, 0, 230, 196) + line((160, 0), (160, 196), w=4.4) + soft((90, 196), (160, 226), (230, 196), w=5) + ringed(148, 90, 5, 4, 6) + ringed(172, 90, 5, 4, 6) + put(tree(0), 44, 0, 0.62) + put(tree(0), 276, 0, 0.62))
    s += at(2, 1, box(30, 50, 290, 170, 4.6) + put(soft((-26, 0), (-6, 14), (20, 10), (30, 0), (20, -10), (-6, -13), closed=True, w=4) + line((-24, 0), (-42, 14), (-40, -12), (-24, 0), w=4), 110, 116, 1.1) + put(soft((-26, 0), (-6, 14), (20, 10), (30, 0), (20, -10), (-6, -13), closed=True, w=4) + line((-24, 0), (-42, 14), (-40, -12), (-24, 0), w=4), 214, 92, 1.0, flip=True) + line((60, 50), (60, 0), w=5) + line((260, 50), (260, 0), w=5) + [q for u, v in ((130, 140), (138, 156)) for q in ringed(u, v, 4, 3.4, 6)])
    s += at(0, 0, soft((60, 0), (40, 90), (100, 150), (200, 150), (260, 90), (240, 0), w=6) + ringed(150, 74, 34, 5, 16) + [q for u in range(5) for q in soft((126 + 12 * u, 56), (120 + 12 * u, 72), (132 + 12 * u, 92), w=3.6)] + line((150, 150), (150, 235), w=7)) + at(1, 0, [q for v in (0, 40, 80) for u in range(3 - v // 40) for q in soft((70 + 66 * u + v * 0.8, v), (70 + 66 * u + v * 0.8, v + 36), (128 + 66 * u + v * 0.8, v + 36), (128 + 66 * u + v * 0.8, v), closed=True, w=4.6)] + soft((250, 8), (262, 24), (284, 20), (290, 8), closed=True, w=4) + soft((290, 10), (306, 14), (310, 26), w=3.4)) + at(2, 0, line((40, 60), (280, 60), w=6) + line((56, 60), (56, 0), w=5) + line((264, 60), (264, 0), w=5) + [q for a in (0.0, 1.0) for q in line((90 + 90 * a, 62), (90 + 90 * a, 100), w=4.6)] + line((150, 130), (150, 200), w=5) + line((128, 130), (172, 130), (172, 118), (128, 118), (128, 130), w=4.6) + line((216, 62), (240, 120), w=5))
    s += line((-h, y), (x, y), w=6) + line((x + 3 * W, y), (h, y), w=6) + put(tree(1), -620, y, 2.0) + put(tree(1), 640, y, 1.7) + ringed(-590, 820, 60, 6, 22) + cloud(600, 700, 1.1)
    return tall(s, 5)


def potholers():
    """A hole in a field, five people on one rope, and what the furthest of them has just seen."""
    h = span(5) / 2
    left = [(-250, 740), (-90, 720), (-70, 560), (-140, 430), (-330, 380), (-420, 260), (-360, 130), (-120, 90), (-60, -40), (-110, -170), (-380, -230), (-560, -360), (-590, -560), (-480, -760), (-200, -830), (60, -820)]
    right = [(250, 735), (70, 720), (60, 540), (120, 400), (330, 340), (470, 220), (400, 90), (150, 60), (60, -60), (130, -200), (420, -240), (600, -380), (620, -590), (480, -770), (200, -830), (60, -820)]
    s = soft(*left, w=7) + soft(*right, w=7) + line((-h, 750), (-250, 740), w=6.4) + line((h, 745), (250, 735), w=6.4) + [q for x in np.linspace(-700, 700, 24) if abs(x) > 110 for q in line((x, 742), (x - 6, 768), w=3.4) + line((x + 9, 742), (x + 16, 772), w=3.4)] + put(tree(1), -500, 742, 1.3) + put(tree(2), 520, 740, 1.3)
    s += line((330, 740), (240, 760), (20, 750), (4, 560), (0, 90), (6, -640), w=4) + line((330, 740), (330, 790), w=6)
    c = ringed(2, 64, 9, 4.6, 9) + line((-7, 70), (2, 80), (13, 70), w=4.6) + ringed(14, 71, 3, 3.6, 5) + line((0, 55), (-8, 26), w=7) + line((0, 50), (16, 62), (18, 88), w=4.6) + line((-2, 46), (14, 40), (18, 26), w=4.6) + line((-8, 26), (14, 22), (10, 2), w=5) + line((-8, 26), (6, 8), (-6, -10), w=5)
    s += [q for y, k in ((610, 1.35), (400, 1.35), (180, 1.4), (-60, 1.35), (-330, 1.45)) for q in put(c, -26 + 4 * math.sin(y), y, k)]
    rng = np.random.default_rng(1901)
    def hang(x, y, l, w=20):
        return line((x - w, y), (x - 0.3 * w, y - 0.7 * l), (x, y - l), (x + 0.3 * w, y - 0.7 * l), (x + w, y), w=5)
    s += [q for x, y, l in ((-340, 372, 60), (-290, 386, 100), (-240, 398, 70), (250, 366, 110), (310, 350, 70), (380, 312, 60), (-460, -290, 90), (-400, -240, 150), (-330, -216, 110), (-270, -204, 190), (-200, -190, 120), (210, -216, 130), (270, -224, 210), (340, -230, 120), (400, -236, 170), (460, -262, 90)) for q in hang(x, y, l)]
    s += [q for x, y, l in ((-430, -790, 110), (-370, -806, 180), (-300, -818, 90), (260, -826, 150), (330, -816, 230), (400, -796, 110), (-300, 112, 60), (-240, 100, 90), (290, 74, 80)) for q in hang(x, y, -l, 24)]
    s += [q for j in range(3) for q in waves(-220 + 24 * j, 200 - 24 * j, -800 + 18 * j, 5, 4, 4, 25)]                       # a lake
    s += soft((-540, -500), (-470, -470), (-440, -520), (-400, -480), w=4.4) + put(soft((-150, 30), (-90, 70), (0, 74), (70, 90), (110, 120), (170, 118), (210, 84), (160, 66), (90, 50), (40, 34), (-60, 28), closed=True, w=5.6) + soft((-148, 34), (-220, 20), (-280, 50), w=5) + ringed(150, 98, 6, 4.4, 7) + line((206, 80), (180, 74), (160, 78), w=3.6) + [q for i in range(8) for q in line((-100 + 24 * i, 68 + 2 * i), (-90 + 24 * i, 96 + 2 * i), (-78 + 24 * i, 70 + 2 * i), w=4)] + [q for u in (-90, 40) for q in line((u, 32), (u - 14, 0), (u + 16, 0), w=6)], 330, -560, 1.05, flip=True)         # that
    s += put([q for e in (-1, 1) for q in soft((e * 6, 0), (e * 40, 26), (e * 78, 10), (e * 58, 4), (e * 44, -12), (e * 26, -2), (e * 6, -12), w=4.4)] + ringed(0, 2, 8, 4.4, 8), -250, 230, 1.0) + put([q for e in (-1, 1) for q in soft((e * 6, 0), (e * 40, 26), (e * 78, 10), (e * 58, 4), (e * 44, -12), (e * 26, -2), (e * 6, -12), w=4.4)] + ringed(0, 2, 8, 4.4, 8), 270, 190, 0.9)
    s += [q for x, y, r in zip(rng.uniform(-690, 690, 26), rng.uniform(-900, 640, 26), rng.uniform(16, 40, 26)) if abs(x) > (190 if y > 420 else 520 if y > 60 else 250 if y > -160 else 660) for q in line((x - r, y), (x, y + 0.5 * r), (x + r, y - 0.1 * r), w=4)]
    return tall(s, 5)


def insidepyramid():
    """A pyramid with its side off: the way in, the wrong way, and who is at the end of the right one."""
    h = span(4) / 2
    s = line((-860, -560), (0, 700), (860, -560), w=7) + line((-h, -560), (h, -560), w=6.4)
    for j in range(1, 14):
        y = -560 + 90 * j
        half = 860 * (1 - (y + 560) / 1260)
        if half > 50:
            s += line((-half, y), (-half + 60, y), w=4.4) + line((half - 60, y), (half, y), w=4.4)
    way = lambda *p, w=34: [q for a, b in zip(p, p[1:]) for o in [np.array([-(b[1] - a[1]), b[0] - a[0]]) / math.hypot(b[0] - a[0], b[1] - a[1]) * w] for q in line(tuple(np.array(a) + o), tuple(np.array(b) + o), w=5) + line(tuple(np.array(a) - o), tuple(np.array(b) - o), w=5)]
    s += way((-640, -220), (-300, -390)) + way((-240, -390), (200, -390)) + way((-160, -340), (120, -60)) + way((240, -440), (240, -640)) + way((150, 30), (60, 190)) + way((-250, -430), (-420, -700))
    s += box(-150, 190, 250, 400, 6) + line((-150, 400), (50, 470), (250, 400), w=5.4)       # the room
    s += put(soft((-120, 0), (-124, 40), (-90, 66), (60, 62), (110, 44), (122, 0), closed=True, w=6) + ringed(-82, 36, 20, 5, 12) + line((-60, 6), (-60, 60), w=4) + [q for u in (-34, 2, 38, 74) for q in line((u, 4), (u - 6, 60), w=4)], 50, 206, 0.95) + [q for x in (-108, 208) for q in put(soft((-20, 0), (-24, 40), (0, 62), (24, 40), (20, 0), closed=True, w=4.6) + soft((-16, 60), (0, 92), (16, 60), w=4.6), x, 196, 0.9)]
    s += [q for x, k in ((-60, 0), (0, 1), (60, 2), (116, 3)) for q in put((ringed(0, 0, 12, 4, 8) + line((0, -12), (0, -44), w=4) + line((-14, -24), (14, -24), w=4), soft((-20, 0), (0, 12), (20, 0), (0, -10), closed=True, w=4) + ringed(0, 1, 4, 3.6, 6) + soft((4, -10), (0, -30), (-14, -28), w=3.6), bird(0.8, 0), line((-14, -30), (-14, 6), w=4) + soft((-14, 6), (0, 14), (12, 2), w=4) + line((4, -30), (14, 0), w=4))[k], x, 356, 0.95)]
    s += box(-400, -200, -200, -80, 5.4) + [q for x, y, r in ((-370, -186, 18), (-330, -186, 18), (-290, -186, 18), (-250, -186, 18), (-350, -152, 18), (-310, -152, 18), (-270, -152, 18)) for q in ringed(x, y, r, 4.4, 10)]
    who = ringed(2, 64, 9, 4.6, 9) + line((-12, 69), (16, 69), w=5) + soft((-7, 70), (0, 84), (9, 70), w=4.6) + line((0, 55), (-4, 28), w=7) + line((-4, 28), (12, 14), (14, -4), w=5) + line((-4, 28), (-14, 12), (-26, -2), w=5) + line((0, 50), (18, 48), (30, 60), w=4.6) + soft((30, 60), (26, 78), (36, 90), (40, 74), (30, 60), w=4)
    s += put(who, -90, -418, 0.92) + put(who, -20, -418, 0.88) + put(who, 60, -418, 0.92)
    s += put(ringed(0, 80, 14, 5, 10) + line((0, 66), (0, 24), w=9) + line((0, 60), (34, 58), w=6) + line((0, 48), (36, 44), w=6) + line((0, 24), (8, 0), w=6) + line((0, 24), (-8, 0), w=6) + line((-12, 86), (12, 78), w=3.4) + line((-10, 50), (10, 42), w=3.4) + line((-8, 36), (10, 30), w=3.4) + soft((-8, 30), (-34, 14), (-50, 24), w=3.6), 160, -424, 0.95, flip=True)                 # he is not well
    s += [q for x in (214, 226, 238, 250, 262) for q in line((x - 5, -646), (x, -606), (x + 5, -646), w=4)] + soft((-420, -710), (-460, -760), (-380, -790), (-300, -760), (-360, -720), w=5) + [q for x in (-410, -380, -350) for q in soft((x, -750), (x + 14, -738), (x + 4, -722), w=4)]
    s += [q for x, k in ((-820, 1.2), (830, 1.4)) for q in put(soft((0, 0), (10, 90), (-6, 190), w=7) + [p for a in (0.2, 0.9, 1.6, 2.3, 2.9) for p in soft((-6, 190), (-6 + 50 * math.cos(a), 200 + 44 * math.sin(a)), (-6 + 96 * math.cos(a), 176 + 40 * math.sin(a)), w=5)], x, -560, k)]
    s += ringed(560, 740, 80, 6.4, 26) + [q for a in np.arange(14) * TAU / 14 for q in line((560 + 100 * math.cos(a), 740 + 100 * math.sin(a)), (560 + 140 * math.cos(a), 740 + 140 * math.sin(a)), w=4.6)] + [q for x, y in ((-520, 640), (-440, 700), (-620, 720)) for q in put(soft((-30, 8), (-14, 18), (0, 0), (14, 18), (30, 8), w=5), x, y, 1.3)]
    s += [q for j, y in enumerate((-820, -900)) for q in waves(-h, h, y, 16, 4 + j, 5, 61, late=j)]
    return tall(s, 4)


def livingcell():
    """One living cell with all its rooms, as drawn in every exercise book, only properly."""
    h = span(4) / 2
    a = np.arange(40) * TAU / 40
    R = lambda b: 1 + 0.05 * math.sin(3 * b + 0.6) + 0.04 * math.sin(5 * b)
    s = soft(*[(800 * R(b) * math.cos(b), 720 * R(b) * math.sin(b)) for b in a], closed=True, w=7, n=2) + soft(*[(762 * R(b) * math.cos(b), 682 * R(b) * math.sin(b)) for b in a], closed=True, w=4.4, n=2)
    s += [q for b in np.arange(60) * TAU / 60 for q in line((762 * R(b) * math.cos(b), 682 * R(b) * math.sin(b)), (800 * R(b) * math.cos(b), 720 * R(b) * math.sin(b)), w=3.4)]
    s += ringed(-120, 60, 230, 7, 40) + [q for i in range(16) for b0 in [TAU * i / 16] for q in line(*[(-120 + 200 * math.cos(b0 + t), 60 + 200 * math.sin(b0 + t)) for t in np.linspace(0.05, 0.31, 5)], w=4.6)] + ringed(-60, 110, 66, 6, 20) + ringed(-60, 110, 34, 4.4, 14)
    rng = np.random.default_rng(1903)
    s += [q for x, y, t in ((-210, 130, 0.4), (-230, -10, 1.6), (-130, -80, 2.6), (-20, -40, 0.9), (-170, 40, 2.0)) for q in put(soft((-46, 10), (-20, 30), (6, 0), (34, 26), (50, 6), w=5) + soft((-46, -10), (-18, 4), (8, -26), (34, 0), (50, -16), w=5), x, y, 0.9, turn=t)]
    for k in range(4):                                                                    # folds round the nucleus, beaded
        r = 285 + 44 * k
        p = [(-120 + r * math.cos(b), 60 + r * math.sin(b)) for b in np.linspace(-0.95 + 0.06 * k, 0.85 - 0.05 * k, 17)]
        s += line(*p, w=5.4) + [q for x, y in p[1::2] for q in ringed(x + 14, y, 6, 3.8, 6)]
    mito = soft((-110, 0), (-86, 48), (0, 58), (86, 48), (110, 0), (86, -48), (0, -58), (-86, -48), closed=True, w=6) + line(*[(-84 + 13 * i, 32 * (-1) ** (i // 2)) for i in range(14)], w=4.6)
    s += [q for x, y, t, k in ((-440, 380, 0.5, 1.0), (-520, -120, 1.5, 0.95), (420, -420, -0.4, 1.05), (90, 500, 0.1, 1.0), (560, 200, 1.2, 0.85), (-250, -520, 0.2, 0.9)) for q in put(mito, x, y, k, turn=t)]
    s += [q for i in range(6) for q in soft((190 - 8 * i, -190 - 40 * i), (90, -214 - 40 * i), (-20 - 6 * i, -180 - 40 * i), w=6)] + [q for x, y in ((220, -230), (234, -290), (-60, -230), (-72, -320), (226, -350), (40, -460)) for q in ringed(x, y, 17, 5, 10)]
    s += [q for x, y, r in ((440, 420, 60), (-590, 170, 40), (330, 560, 34), (600, -140, 46), (-430, -380, 56), (190, 330, 30)) for q in ringed(x, y, r, 5.4, 16) + [p for u in rng.uniform(0, TAU, 4) for p in ringed(x + 0.45 * r * math.cos(u), y + 0.45 * r * math.sin(u), 0.13 * r, 3.8, 6)]]
    s += [q for c, t in (((-360, 220), 0.3), ((-330, 270), 1.8)) for q in put([p for i in range(9) for p in line((math.cos(TAU * i / 9) * 30, math.sin(TAU * i / 9) * 30), (math.cos(TAU * i / 9 + 0.5) * 14, math.sin(TAU * i / 9 + 0.5) * 14), w=5)], *c, 1.0, turn=t)]
    s += [q for x, y in zip(rng.uniform(-620, 620, 46), rng.uniform(-560, 580, 46)) if (x / 680) ** 2 + (y / 600) ** 2 < 0.95 and math.hypot(x + 120, y - 60) > 250 for q in ringed(x, y, 6, 4, 6)]
    s += [q for i, b in enumerate(np.linspace(0.25, 1.0, 9)) for q in soft((800 * math.cos(b), 720 * math.sin(b)), (860 * math.cos(b + 0.03), 780 * math.sin(b + 0.03)), (900 * math.cos(b - 0.02 * (-1) ** i), 850 * math.sin(b - 0.02 * (-1) ** i)), w=4.6)]
    return tall(s, 4)


def dresser():
    """A kitchen dresser, everything on it, and a mouse on every shelf."""
    h = span(6) / 2
    s = box(-540, -860, 540, -250, 7) + box(-510, -210, 510, 720, 7) + line((-570, -250), (570, -250), w=7) + line((-570, -212), (570, -212), w=6) + line((-560, 720), (-520, 790), (520, 790), (560, 720), (-560, 720), w=6) + [q for y in (100, 410) for q in line((-510, y), (510, y), w=6.4) + line((-510, y + 40), (510, y + 40), w=3.6)]
    s += [q for x in (-420, -180, 60) for q in ringed(x, 540, 92, 6, 26) + ringed(x, 540, 60, 4.4, 20) + [p for a in np.arange(6) * TAU / 6 for p in ringed(x + 30 * math.cos(a), 540 + 30 * math.sin(a), 13, 4, 8)]]
    jug = soft((-60, 0), (-78, 60), (-50, 120), (-56, 160), w=6) + soft((60, 0), (78, 60), (50, 120), (64, 160), w=6) + line((-60, 0), (60, 0), w=6) + soft((-56, 160), (0, 150), (64, 160), (86, 178), (0, 172), (-56, 160), w=4.6) + soft((-56, 140), (-112, 130), (-108, 60), (-74, 50), w=6)
    s += put(jug, 290, 414, 1.15)
    cup = soft((-46, 0), (-40, -52), (-18, -70), (18, -70), (40, -52), (46, 0), closed=True, w=5.6) + soft((44, -10), (76, -16), (70, -46), (38, -50), w=5)
    s += [q for x in (-440, -300, -160, -20, 120, 260, 400) for q in line((x, 410), (x, 392), (x + 10, 380), w=4) + put(cup, x, 372, 0.95, turn=-0.35)]
    s += put(soft((-90, 0), (-116, 50), (-80, 104), (80, 104), (116, 50), (90, 0), closed=True, w=6) + soft((112, 40), (150, 60), (166, 104), w=8) + soft((-110, 78), (-168, 86), (-160, 26), (-108, 30), w=6) + soft((-52, 106), (0, 132), (52, 106), w=5.4) + ringed(0, 142, 12, 5, 9) + soft((-60, 40), (-20, 70), (20, 34), (60, 64), w=4.4), -320, 104, 1.0)
    s += [q for i, x in enumerate((0, 120, 240, 360, 450)) for k in [1.0 - 0.09 * i] for q in put(soft((-46, 0), (-46, 130), (46, 130), (46, 0), closed=True, w=5.4, n=2) + line((-52, 132), (52, 132), w=6) + ringed(0, 144, 9, 4.4, 7) + box(-28, 40, 28, 84, 4), x, 106, k)]
    s += put(soft((-150, 0), (-190, 60), (-206, 96), w=6) + soft((150, 0), (190, 60), (206, 96), w=6) + line((-150, 0), (150, 0), w=6) + line((-214, 96), (214, 96), w=6) + [q for x, y, r in ((-120, 128, 40), (-40, 140, 46), (50, 132, 42), (130, 126, 38), (0, 206, 40)) for q in ringed(x, y, r, 5.4, 15) + line((x, y + r - 6), (x + 10, y + r + 18), w=4)], -220, -206, 0.95)
    s += put(box(-150, 0, 150, 90, 6) + soft((-150, 90), (-130, 140), (130, 140), (150, 90), w=6) + [q for u in (-90, -30, 30, 90) for q in line((u - 16, 112), (u + 16, 126), w=4.4)], 230, -206, 0.95)
    s += [q for x0, x1 in ((-520, -10), (10, 520)) for q in box(x0, -460, x1, -290, 6) + ringed((x0 + x1) / 2, -375, 17, 5.4, 11) + box(x0, -840, x1, -480, 6) + box(x0 + 50, -800, x1 - 50, -520, 4.6)] + ringed(-50, -650, 14, 5.4, 9) + ringed(50, -650, 14, 5.4, 9)
    mouse = soft((-34, 4), (-30, 32), (0, 40), (24, 28), (42, 12), (20, 2), closed=True, w=5) + ringed(10, 40, 11, 4.6, 9) + ringed(26, 18, 2.6, 3.4, 5) + soft((-34, 8), (-60, 12), (-72, 34), w=4)
    s += put(mouse, 440, 416, 1.25, flip=True) + put(mouse, -120, 106, 1.2) + put(mouse, 20, -204, 1.25) + put(mouse, 330, 792, 1.3, flip=True)
    s += put(soft((-90, 4), (-100, 50), (-50, 74), (30, 70), (66, 60), (90, 78), (116, 66), (118, 36), (94, 22), (60, 6), closed=True, w=6) + line((84, 72), (84, 100), (102, 80), w=5) + line((104, 78), (116, 98), (118, 68), w=5) + line((92, 48), (100, 46), w=4) + line((108, 46), (114, 46), w=4) + soft((-90, 14), (-130, 4), (-120, -40), (-138, -70), w=6), -280, 792, 1.1)
    s += line((-h, -900), (h, -900), w=6) + [q for x in (-500, 500) for q in line((x - 24, -860), (x - 14, -900), w=6) + line((x + 24, -860), (x + 14, -900), w=6)]
    return tall(s, 6)


def skimountain():
    """A mountain, a cable car, everybody coming down it, and the one who lives there."""
    h = span(5) / 2
    s = line((-h, -260), (-560, -60), (-470, 60), (-360, 210), (-290, 420), (-170, 560), (-60, 820), (20, 740), (90, 780), (190, 540), (300, 430), (390, 190), (520, 20), (620, -130), (h, -260), w=7)
    s += line((-290, 420), (-210, 350), (-170, 420), (-90, 330), (-30, 440), (40, 330), (110, 430), (180, 350), (240, 420), (300, 430), w=5.4) + [q for a, b, c in (((-60, 820), (-40, 660), (-110, 560)), ((90, 780), (110, 640), (70, 560)), ((-360, 210), (-300, 120), (-340, 40)), ((390, 190), (330, 90), (360, 10))) for q in line(a, b, c, w=4.4)]
    track = lambda n, x0, a, y0, y1, w, e=0: line(*[(x0 + a * math.sin(TAU * n * t + e) * (0.4 + 0.8 * t), y0 + (y1 - y0) * t) for t in np.linspace(0, 1, 34)], w=w)
    s += track(3, -120, 90, 290, -640, 4) + track(3, -106, 90, 290, -640, 4) + track(4, 210, 80, 260, -660, 4, 1.0) + track(4, 224, 80, 260, -660, 4, 1.0)
    skier = ringed(6, 70, 10, 5, 9) + line((0, 60), (-14, 34), w=8) + line((-14, 34), (14, 24), (2, 4), w=6) + line((0, 54), (24, 44), w=5) + line((24, 50), (-34, 18), w=3.6) + line((-46, 10), (44, -4), (56, 4), w=5) + line((6, 80), (-20, 86), w=4)
    s += put(skier, -60, 120, 1.25) + put(skier, -210, -110, 1.35, flip=True) + put(skier, 270, 60, 1.25, turn=-0.15) + put(skier, 150, -190, 1.35, flip=True, turn=0.15) + put(skier, -40, -390, 1.5, turn=-0.1)
    s += ringed(290, -470, 62, 6, 18) + line((250, -430), (210, -390), w=7) + line((334, -428), (380, -396), w=7) + line((262, -526), (222, -560), w=7) + line((222, -400), (260, -376), w=5) + line((390, -410), (370, -374), w=5) + ringed(290, -404, 14, 5, 10)              # it has happened to all of us
    a, b = np.array([-690, -520.0]), np.array([560, 560.0])
    s += line(tuple(a), (-180, -110), tuple(b), w=4.4) + [q for x, y0, y1 in ((-560, -700, -410), (520, 20, 530)) for q in line((x - 22, y0), (x, y1), (x + 22, y0), w=5.4) + line((x - 40, y1), (x + 40, y1), w=6)]
    s += [q for x, y in ((-400, -290), (120, 176), (390, 414)) for q in line((x, y), (x + 6, y - 40), w=4.4) + put(soft((-56, 0), (-60, -56), (-44, -78), (44, -78), (60, -56), (56, 0), closed=True, w=5.4, n=2) + line((-58, -40), (58, -40), w=4) + [p for u in (-30, 0, 30) for p in ringed(u, -20, 9, 4, 8)], x + 6, y - 40, 1.0)]
    s += [q for x, y, k in ((-640, -700, 1.6), (-520, -720, 1.2), (-400, -690, 1.4), (460, -690, 1.5), (580, -710, 1.9), (680, -690, 1.2), (-440, -120, 0.8), (-500, -200, 0.9), (500, -160, 0.9), (570, -250, 1.0), (440, -80, 0.7)) for q in put(tree(0), x, y, k)]
    yeti = soft((-50, 0), (-64, 70), (-50, 130), (-30, 176), (0, 190), (30, 176), (50, 130), (64, 70), (50, 0), w=6) + [q for x in (-40, -14, 14, 40) for q in line((x, 40), (x + 6, 20), (x + 12, 40), w=4)] + ringed(-12, 154, 5, 4.4, 6) + ringed(14, 154, 5, 4.4, 6) + soft((-12, 134), (0, 128), (14, 134), w=4.4) + line((56, 120), (92, 160), (86, 200), w=9) + line((-56, 120), (-84, 80), w=9) + line((-50, 0), (-10, 0), (0, 30), (10, 0), (50, 0), w=6)
    s += put(yeti, -430, 130, 0.72) + put(box(-60, 0, 60, 60) + line((-90, 54), (0, 120), (90, 54), w=6) + box(-14, 0, 14, 40, 4.4) + line((36, 96), (36, 130), w=6) + soft((36, 140), (24, 160), (44, 184), w=4), 60, -690, 1.4) + line((-h, -720), (-300, -700), (100, -690), (400, -705), (h, -720), w=6) + put(man(0, ((14, 60), (26, 82)), "cone"), 250, -696, 1.4)
    rng = np.random.default_rng(1905)
    s += [q for x, y in zip(rng.uniform(-700, 700, 34), rng.uniform(300, 960, 34)) if y > 880 - 1.35 * abs(x - 10) + 60 for q in line((x - 11, y), (x + 11, y), w=3.4) + line((x - 6, y - 10), (x + 6, y + 10), w=3.4) + line((x + 6, y - 10), (x - 6, y + 10), w=3.4)]
    return tall(s, 5)


def firemountain():
    """A fire mountain cut in half, so you can see where it keeps it."""
    h = span(4) / 2
    s = soft((-900, -240), (-560, -120), (-330, 120), (-190, 380), (-110, 460), w=7) + soft((900, -240), (560, -110), (330, 130), (190, 390), (110, 460), w=7) + soft((-110, 460), (-60, 410), (-44, 300), (-52, 0), (-40, -300), (-110, -420), w=6) + soft((110, 460), (60, 410), (44, 300), (50, 0), (44, -300), (120, -420), w=6)
    s += soft((-110, -420), (-420, -450), (-520, -600), (-380, -760), (0, -810), (400, -750), (520, -600), (410, -450), (120, -420), w=7) + [q for x, y, r in ((-300, -620, 34), (-160, -540, 24), (-90, -690, 40), (60, -600, 30), (180, -720, 36), (290, -590, 26), (-240, -720, 20), (20, -500, 18), (380, -660, 20)) for q in ringed(x, y, r, 5, 13)] + [q for y in (-660, -560) for q in waves(-420, 420, y, 14, 4, 4.4, 41)]
    s += [q for k in range(3) for e in (-1, 1) for q in soft((e * (90 + 40 * k), -330 + 180 * k), (e * 330, -250 + 130 * k), (e * (640 - 110 * k), -270 + 90 * k), w=4.6)] + soft((-46, -80), (-220, -30), (-330, 60), (-390, 130), w=6) + soft((-46, -120), (-240, -70), (-370, 30), (-440, 104), w=6)
    s += soft((-440, 104), (-470, 160), (-420, 190), (-390, 130), w=5.4) + [q for x, y in ((-440, 220), (-420, 260), (-460, 290)) for q in ringed(x, y, 10, 4.4, 8)]
    for a, l in zip(np.linspace(0.55, math.pi - 0.55, 9), (300, 420, 350, 480, 400, 470, 330, 430, 290)):             # up
        s += soft((60 * math.cos(a), 440), (60 * math.cos(a) + 0.5 * l * math.cos(a), 440 + 0.75 * l * math.sin(a)), (60 * math.cos(a) + l * math.cos(a), 440 + 0.86 * l * math.sin(a)), w=5.4) + put(shape((-16, -12), (4, -20), (20, -4), (12, 16), (-12, 14), w=5), 60 * math.cos(a) + 1.1 * l * math.cos(a), 440 + 0.84 * l * math.sin(a), 1.0, turn=a)
    s += [q for x, y, k in ((-330, 850, 1.6), (-60, 960, 2.0), (260, 880, 1.7), (520, 800, 1.2), (-590, 780, 1.1)) for q in cloud(x, y, k)]
    s += [q for e in (-1, 1) for q in soft((e * 120, 440), (e * 210, 330), (e * 180, 240), (e * 300, 150), (e * 270, 60), (e * 420, -10), (e * 400, -90), w=5.4)]
    s += waves(-h, -620, -260, 8, 4, 5, 25) + waves(620, h, -260, 8, 4, 5, 25) + [q for x, k in ((-760, 0.9), (-690, 0.7), (640, 0.8), (720, 1.0)) for q in put(tree(1), x, -196 + (0 if abs(x) > 700 else 24), k)] + [q for i, x in enumerate((-800, -850, 800, 860)) for q in put(man(0.7, ((14, 62), (24, 84))), x, -216, 1.0, flip=x < 0)]
    rng = np.random.default_rng(1907)
    s += [q for x, y, r in zip(rng.uniform(-880, 880, 40), rng.uniform(-900, -330, 40), rng.uniform(18, 40, 40)) if (x / 560) ** 2 + ((y + 610) / 230) ** 2 > 1.15 for q in line((x - r, y), (x, y + 0.4 * r), (x + r, y - 0.2 * r), w=4)]
    return tall(s, 4)


def webweaver():
    """One web between two twigs with the dew on it, its maker, and the day's callers."""
    h = span(5) / 2
    n, c = 22, np.array([10, 60.0])
    a = np.arange(n) * TAU / n + 0.08
    far = 560 + 90 * np.sin(3 * a + 1) + 60 * np.cos(2 * a)
    s = [q for i, (b, r) in enumerate(zip(a, far)) for q in line(tuple(c + (26 if i % 2 else 200) * np.array([math.cos(b), math.sin(b)])), tuple(c + r * np.array([math.cos(b), math.sin(b)])), w=3.8)]
    rounds = 9
    pts = []
    for k in range(n * rounds):
        b, r = a[k % n] + TAU * (k // n), 215 + 300 * k / (n * rounds)
        pts.append((c[0] + r * math.cos(b) * (1 + 0.05 * math.sin(3 * b + 1)), c[1] + r * math.sin(b) * (1 + 0.05 * math.sin(3 * b + 1))))
    out = []
    for p, q in zip(pts, pts[1:]):
        m = (np.array(p) + np.array(q)) / 2
        out += [p, tuple(c + (m - c) * 0.965)]
    s += line(*out, pts[-1], w=3.4) + [q for i in range(7, len(pts), 11) for q in ringed(*pts[i], 9, 4, 7)] + [q for r in (30, 46) for q in line(*[tuple(c + r * np.array([math.cos(b), math.sin(b)])) for b in [*a, a[0]]], w=3.2)]
    s += soft((-700, -900), (-640, -500), (-660, -60), (-560, 400), (-600, 820), w=9) + soft((640, -920), (700, -460), (630, 20), (690, 460), (600, 900), w=9) + soft((-560, 400), (-330, 640), (-120, 760), (160, 740), w=8) + soft((640, 300), (430, 620), (200, 800), w=7)
    leaf = soft((0, 0), (40, 34), (92, 46), (142, 14), (104, -22), (46, -20), closed=True, w=5) + line((0, 0), (142, 14), w=3.6)
    s += [q for x, y, k, t in ((-644, -500, 1.0, 0.6), (-660, -120, 1.1, 2.6), (-590, 300, 1.0, 2.9), (-420, 560, 1.0, 1.9), (-190, 730, 1.1, 1.2), (690, -480, 1.1, 2.6), (636, 0, 0.8, 0.3), (690, 440, 1.0, 0.8), (400, 660, 1.0, 0.5), (640, 720, 1.0, 1.9)) for q in put(leaf, x, y, k, turn=t)]
    spider = soft((-60, 0), (-84, 40), (-60, 92), (0, 108), (60, 92), (84, 40), (60, 0), closed=True, w=6.4) + soft((-34, -4), (-40, -44), (0, -66), (40, -44), (34, -4), closed=True, w=6) + ringed(-14, -48, 6, 4.4, 6) + ringed(14, -48, 6, 4.4, 6) + line((0, 98), (0, 14), w=4) + line((-30, 60), (30, 60), w=4) + line((-22, 34), (22, 34), w=4)
    spider += [q for e in (-1, 1) for (p, r, t) in (((30, -40), (90, -110), (70, -190)), ((38, -30), (130, -50), (170, -130)), ((38, -16), (136, 30), (190, 110)), ((32, -4), (110, 90), (120, 190))) for q in line((e * p[0], p[1]), (e * r[0], r[1]), (e * t[0], t[1]), w=6)]
    s += put(spider, 10, 40, 1.0)
    fly = soft((-26, 0), (-4, 16), (26, 10), (30, 0), (26, -10), (-4, -14), closed=True, w=5) + ringed(36, 0, 11, 5, 9) + soft((0, 10), (-30, 50), (-56, 40), (-8, 8), w=4) + soft((0, -10), (-30, -46), (-56, -36), (-8, -8), w=4)
    s += put(soft((-14, -50), (-30, 0), (-14, 50), (14, 50), (30, 0), (14, -50), closed=True, w=5.4) + [q for y in (-30, -12, 6, 24) for q in line((-26, y - 6), (26, y + 8), w=4)], 420, -520, 1.2, turn=0.4) + line((420, -455), (420, -330), w=3.4) + line((-120, -430), (-130, -640), w=3.4) + put(fly, -130, -690, 1.1, turn=-1.4) + put(fly, 520, -640, 1.0) + put(fly, 330, -790, 1.0, flip=True)
    return tall(s, 5)


def bookstacks():
    """A library up to the ceiling, two ladders, a cat, and the one book that isn't there."""
    h = span(6) / 2
    s, y0, H, m = [], -900, 150, 12
    rng = np.random.default_rng(1909)
    s += [q for x in (-590, 0, 590) for q in line((x, y0), (x, y0 + H * m), w=7)] + [q for j in range(m + 1) for q in line((-590, y0 + H * j), (590, y0 + H * j), w=6)]
    for j in range(m):
        for x0 in (-590, 0):
            x, stop = x0 + 16, x0 + 575
            while x < stop - 40:
                w, t = rng.uniform(26, 50), rng.uniform(86, 132)
                if rng.uniform() < 0.10:                                                  # a gap, or one leaning into it
                    s += shape((x + 34, y0 + H * j + 5), (x + 34 + w, y0 + H * j + 5 + 0.3 * w), (x + w + 4, y0 + H * j + 0.92 * t), (x + 4, y0 + H * j + 0.86 * t), w=4)
                    x += w + 62
                    continue
                s += line((x, y0 + H * j), (x, y0 + H * j + t), (x + w, y0 + H * j + t), (x + w, y0 + H * j), w=4)
                if rng.uniform() < 0.4:
                    s += line((x + 5, y0 + H * j + 0.72 * t), (x + w - 5, y0 + H * j + 0.72 * t), w=3)
                x += w + 5
    def ladder(a, b, n):
        a, b = np.array(a, float), np.array(b, float); o = np.array([-(b - a)[1], (b - a)[0]]); o = o / np.linalg.norm(o) * 34
        return line(tuple(a - o), tuple(b - o), w=8) + line(tuple(a + o), tuple(b + o), w=8) + [q for t in (np.arange(n) + 0.5) / n for q in line(tuple(a + t * (b - a) - o), tuple(a + t * (b - a) + o), w=7)]
    s += ladder((-240, -940), (-370, 640), 17) + ladder((420, -940), (300, 200), 12)
    who = ringed(2, 64, 10, 6.5, 10) + line((0, 54), (-6, 26), w=11) + line((0, 48), (24, 58), (36, 80), w=7) + line((-2, 44), (16, 34), (28, 46), w=7) + line((-6, 26), (14, 16), (12, -8), w=7.5) + line((-6, 26), (-10, 4), (0, -18), w=7.5)
    s += put(who, -330, 340, 1.9) + put(who, 380, -330, 1.8, flip=True) + put(soft((-90, 4), (-100, 50), (-50, 74), (30, 70), (66, 60), (90, 78), (116, 66), (118, 36), (94, 22), (60, 6), closed=True, w=8) + line((84, 72), (84, 100), (102, 80), w=7) + line((104, 78), (116, 98), (118, 68), w=7) + soft((-90, 14), (-130, 4), (-120, -60), (-138, -90), w=8), 60, 903, 1.1)
    return tall(s, 6, 1.6)


def clocktower():
    """A clock tower with one wall missing, and the man whose fault it is if it stops."""
    h = span(5) / 2
    s = line((-250, -860), (-250, 480), w=7) + line((250, -860), (250, 480), w=7) + line((-300, 480), (300, 480), w=7) + line((-300, 480), (0, 940), (300, 480), w=7) + line((0, 940), (0, 1040), w=5) + [q for y in (-520, -190, 130) for q in line((-250, y), (250, y), w=6)] + line((-h, -860), (h, -860), w=6.4)
    c = (0, 306)
    s += ringed(*c, 158, 7, 40) + ringed(*c, 128, 4.4, 34) + [q for i in range(12) for a in [TAU * i / 12] for q in line((132 * math.sin(a), 306 + 132 * math.cos(a)), (154 * math.sin(a), 306 + 154 * math.cos(a)), w=6)] + line(c, (-64, 372), w=9) + line(c, (46, 416), w=7) + ringed(*c, 13, 6, 9)
    s += put(soft((-90, 0), (-70, 20), (-52, 90), (-30, 130), (30, 130), (52, 90), (70, 20), (90, 0), closed=True, w=6) + ringed(0, -10, 15, 5.4, 9) + line((0, 130), (0, 160), w=6) + line((-60, 160), (60, 160), w=6), 0, 560, 1.0)
    def cog(x, y, r, n, t=0.0):
        q = []
        for i in range(n):
            for u, v in ((0.0, 1.0), (0.22, 1.18), (0.48, 1.18), (0.70, 1.0)):
                a = t + TAU * (i + u) / n
                q.append((x + r * v * math.cos(a), y + r * v * math.sin(a)))
        return shape(*q, w=5.4) + ringed(x, y, 0.22 * r, 5, 10) + [p for a in np.arange(5) * TAU / 5 + t for p in line((x + 0.22 * r * math.cos(a), y + 0.22 * r * math.sin(a)), (x + 0.86 * r * math.cos(a), y + 0.86 * r * math.sin(a)), w=4.4)]
    s += cog(-120, -30, 92, 18) + cog(58, 20, 72, 14, 0.12) + cog(166, -78, 54, 11, 0.2) + cog(20, -118, 48, 10)
    s += line((0, -190), (0, -470), w=6) + soft((-54, -452), (0, -410), (54, -452), (0, -506), closed=True, w=6.4) + [q for x, y0 in ((-180, -420), (180, -330)) for q in line((x, -190), (x, y0), w=4) + box(x - 26, y0 - 86, x + 26, y0, 6)]
    s += [q for i in range(10) for q in line((-250 + 44 * i, -860 + 34 * i), (-206 + 44 * i, -860 + 34 * i), (-206 + 44 * i, -826 + 34 * i), w=6)]
    s += put(ringed(2, 64, 10, 5.4, 10) + line((0, 54), (-4, 28), w=8) + line((0, 48), (22, 52), (34, 66), w=5) + line((34, 66), (58, 86), w=5) + line((-4, 28), (12, 14), (10, 0), w=6) + line((-4, 28), (-12, 12), (-18, 0), w=6) + line((-10, 72), (16, 74), w=5), -200, -186, 1.35)
    s += soft((130, -860), (130, -740), (180, -700), (230, -740), (230, -860), w=6) + ringed(210, -780, 6, 4.4, 6)
    s += [q for x, y, k, f in ((-430, 560, 1.7, False), (-560, 440, 1.3, False), (430, 660, 1.8, True), (560, 520, 1.3, True)) for q in put(bird(1, 1), x, y, k, flip=f)] + put(bird(1, 0), -210, 500, 1.3) + put(bird(1, 0), 210, 500, 1.3, flip=True)
    house = lambda x, w, t: line((x - w, -860), (x - w, t), (x, t + 0.9 * w), (x + w, t), (x + w, -860), w=5.4) + [q for u in (-0.45, 0.45) for v in np.arange(-780, t - 70, 130) for q in box(x + u * w - 18, v, x + u * w + 18, v + 60, 4)] + box(x + 0.4 * w, t + 0.52 * w, x + 0.4 * w + 28, t + 1.0 * w + 20, 4.4)
    s += house(-640, 95, -420) + house(-430, 110, -560) + house(420, 105, -470) + house(630, 95, -600) + ringed(500, 860, 84, 6.4, 26) + ringed(470, 880, 16, 4.4, 9) + ringed(530, 840, 24, 4.4, 11) + cloud(-460, 800, 1.6) + [q for x in (-330, 330) for q in put(man(0.5 if x < 0 else -0.4, ((12, 60), (18, 84)) if x < 0 else ((12, 40), (20, 30)), "tall" if x > 0 else None), x, -858, 1.35, flip=x > 0)]
    return tall(s, 5)


def familytree():
    """A family tree with everybody hung on it, all the way back."""
    h = span(5) / 2
    s = soft((-90, -820), (-60, -560), (-50, -300), (-34, 60), (-20, 420), w=7) + soft((90, -820), (60, -560), (50, -300), (36, 60), (20, 420), w=7) + soft((-90, -820), (-220, -880), (-330, -870), w=6.4) + soft((90, -820), (230, -890), (340, -870), w=6.4) + line((-h, -840), (-180, -840), w=5.4) + line((180, -840), (h, -840), w=5.4)
    spots = [(-470, -300), (470, -260), (-270, -60), (290, 0), (-540, 120), (560, 180), (-320, 300), (330, 370), (-560, 540), (560, 600), (-190, 610), (180, 680), (-380, 830), (380, 880), (0, 930)]
    for x, y in spots:
        y0 = max(-430, y - 210 - 0.18 * abs(x))
        s += soft((0.06 * x, y0), (0.55 * x, y0 + 60), (x, y - 96), w=6.4)
        s += [q for t, e in ((0.4, 1), (0.7, -1)) for q in put(soft((0, 0), (22, 26), (60, 20), (74, 0), (46, -16), closed=True, w=4.4), 0.06 * x + 0.92 * x * t, y0 + 100 * t, 0.9, turn=1.0 * e + 0.4)]
    def face(k):
        head = ringed(0, 0, 30, 5, 14, 1.12) + ringed(-11, 4, 3.4, 4, 6) + ringed(11, 4, 3.4, 4, 6) + soft((-12, -14), (0, -19 + 8 * (k % 3 == 1)), (12, -14), w=4)
        hats = (soft((-32, 10), (-30, 36), (0, 46), (30, 36), (32, 10), w=5), line((-40, 26), (40, 26), w=5.4) + line((-24, 26), (-22, 66), (22, 66), (24, 26), w=5.4), soft((-32, 0), (-46, 30), (-14, 52), (16, 50), (46, 28), (32, 0), w=5) + ringed(0, 58, 13, 4.6, 9), line((-26, 24), (-30, 58), (-12, 40), (0, 64), (12, 40), (30, 58), (26, 24), (-26, 24), w=5), soft((-24, -20), (-20, -54), (0, -66), (20, -54), (24, -20), w=5) + soft((-16, -8), (0, -4), (16, -8), w=5), line((-30, 14), (-34, 60), (-12, 32), w=5) + line((30, 14), (34, 60), (12, 32), w=5) + line((-44, -2), (-22, -6), w=3) + line((44, -2), (22, -6), w=3), soft((-30, 12), (-40, 6), (-46, -30), (-34, -44), w=5) + soft((30, 12), (40, 6), (46, -30), (34, -44), w=5) + soft((-30, 14), (0, 40), (30, 14), w=5))[k % 7]
        return head + hats
    for i, (x, y) in enumerate(spots):
        frame = ringed(x, y, 88, 6, 26, 1.12) + ringed(x, y, 74, 4, 22, 1.12) if i % 3 else box(x - 78, y - 94, x + 78, y + 94, 6) + box(x - 64, y - 80, x + 64, y + 80, 4)
        s += frame + put(face(i), x, y + 4, 1.0) + soft((x - 52, y - 58), (x - 22, y - 42), (x + 22, y - 42), (x + 52, y - 58), w=5)
    s += box(-60, -760, 60, -650, 5) + ringed(0, -700, 26, 5, 12) + ringed(-9, -696, 3.4, 4, 6) + ringed(9, -696, 3.4, 4, 6) + soft((-8, -712), (0, -716), (8, -712), w=4) + soft((-26, -690), (0, -664), (26, -690), w=5) + put(man(0, ((14, 62), (28, 80))), -330, -838, 1.7) + put(man(0, ((14, 50), (26, 62)), "cone"), 300, -838, 1.0, flip=True) + put(lion(False), 460, -838, 0.6, flip=True)
    return tall(s, 5)


def kelpforest():
    """A kelp forest from its feet to the light, with an otter asleep in the top of it."""
    h = span(4) / 2
    s = waves(-h, h, 760, 14, 7, 6.4, 85)
    for i, x in enumerate((-840, -660, -455, -250, 20, 300, 530, 760)):
        top = 750 - 30 * (i % 3)
        p = lambda u: (x + 46 * math.sin(3.4 * u + 1.3 * i) * u ** 0.5, -780 + (top + 780) * u)
        s += line(*[p(u) for u in np.linspace(0, 1, 22)], w=6.4)
        for j, u in enumerate(np.linspace(0.08, 0.97, 13)):
            a, b = p(u); e = (-1) ** (i + j)
            if any(abs(a + 70 * e - x0) < 150 and abs(b - y0) < 170 for x0, y0 in ((-360, -30), (-560, 80), (400, -330), (170, 150), (-110, 420), (420, 500), (640, -80), (-720, 300))):
                continue
            s += ringed(a + 16 * e, b + 6, 9, 4.4, 7) + soft((a + 26 * e, b + 8), (a + 72 * e, b + 34), (a + 128 * e, b + 14), (a + 82 * e, b + 2), (a + 26 * e, b + 4), w=4.4)
        s += [q for d in (-34, -12, 14, 36) for q in soft((x, -776), (x + d * 0.7, -800), (x + d * 1.4, -836), w=5)]
    otter = soft((-150, 10), (-90, 40), (20, 44), (90, 34), (128, 52), (166, 44), (176, 16), (150, -6), (100, -8), (0, -20), (-90, -14), closed=True, w=6.4) + soft((-150, 10), (-200, 26), (-236, 10), (-150, -4), w=5.4) + ringed(146, 34, 4, 4.4, 6) + ringed(170, 26, 6, 4.6, 7) + line((60, 40), (74, 72), (96, 60), w=6) + line((30, 42), (44, 76), (70, 70), w=6) + ringed(78, 78, 17, 5, 11) + line((-120, 26), (-138, 56), w=6) + line((-96, 34), (-108, 64), w=6) + line((168, 12), (190, 4), w=3.4) + line((170, 18), (194, 16), w=3.4)
    s += put(otter, -110, 776, 1.25)
    s += [q for x, y, k, f in ((-160, 460, 1.3, 0), (-90, 400, 1.2, 0), (-180, 370, 1.1, 0), (-40, 470, 1.1, 0), (400, 540, 1.3, 1), (440, 470, 1.1, 1), (-720, 300, 1.4, 0), (640, -80, 1.5, 1)) for q in put(fish(), x, y, k, flip=bool(f))]
    s += put(soft((-90, 60), (-110, 0), (-90, -60), (-30, -80), (50, -60), (96, 0), (50, 60), (-30, 80), closed=True, w=6.4) + soft((-20, 78), (6, 170), (30, 66), w=6) + soft((-20, -78), (6, -170), (30, -66), w=6) + ringed(56, 14, 9, 5, 8) + soft((80, -6), (70, -14), (76, -22), w=4.4) + soft((-104, 34), (-124, 20), (-118, 0), (-126, -20), (-104, -34), w=5) + soft((0, 14), (-26, 0), (0, -16), w=4.6), 170, 150, 1.0, flip=True)
    horse = soft((10, 120), (-14, 104), (-16, 70), (20, 40), (28, 0), (10, -40), (-14, -66), (-8, -92), (14, -88), (10, -70), w=7) + soft((10, 120), (40, 116), (76, 96), (74, 86), (34, 92), (22, 80), (48, 44), (52, 4), (34, -36), (10, -52), w=5.4) + ringed(24, 104, 5, 4.4, 6) + line((0, 118), (-6, 136), (8, 124), (16, 138), (20, 120), w=4.4) + soft((-6, 60), (-30, 40), (4, 20), w=5) + [q for y in (30, 10, -10) for q in line((24, y), (46, y - 4), w=3.6)]
    s += put(horse, -360, -30, 1.25) + put(horse, -560, 90, 0.9, flip=True) + put(horse, 400, -330, 1.15, flip=True)
    urchin = lambda x, y, r: ringed(x, y, 0.55 * r, 5, 12) + [q for a in np.arange(16) * TAU / 16 for q in line((x + 0.55 * r * math.cos(a), y + 0.55 * r * math.sin(a)), (x + r * math.cos(a), y + r * math.sin(a)), w=4)]
    s += urchin(-360, -760, 66) + urchin(-150, -780, 50) + urchin(180, -766, 70) + urchin(630, -770, 58) + put([q for a in np.arange(5) * TAU / 5 + 0.3 for q in line((16 * math.cos(a - 0.6), 16 * math.sin(a - 0.6)), (70 * math.cos(a), 70 * math.sin(a)), (16 * math.cos(a + 0.6), 16 * math.sin(a + 0.6)), w=5)], 410, -770, 1.0)
    s += put(soft((-60, 0), (-64, 36), (-20, 58), (30, 54), (62, 30), (58, 0), closed=True, w=5) + [q for e in (-1, 1) for q in soft((e * 56, 24), (e * 100, 44), (e * 112, 84), w=5) + soft((e * 112, 84), (e * 92, 108), (e * 104, 124), (e * 134, 112), (e * 128, 84), w=4.6) + [p for i in range(3) for p in line((e * (30 + 14 * i), 2), (e * (56 + 20 * i), 14), (e * (64 + 24 * i), -16), w=4)]], -560, -790, 1.0) + waves(-h, h, -830, 12, 5, 6, 61)
    return tall(s, 4)


STOREYS = {"Flats": flats, "Potholers": potholers, "Insidepyramid": insidepyramid, "Livingcell": livingcell, "Dresser": dresser, "Skimountain": skimountain,
           "Firemountain": firemountain, "Webweaver": webweaver, "Bookstacks": bookstacks, "Clocktower": clocktower, "Familytree": familytree, "Kelpforest": kelpforest}
