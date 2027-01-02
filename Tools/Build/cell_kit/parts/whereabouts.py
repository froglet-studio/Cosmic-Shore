"""Ten more tall pictures (see murals.py and outsides.py): a school with its front off, a barn and its loft, a funfair, a plain in Africa from the burrows to the vultures,
an attic, a mangrove, a canyon with a town in it, a railway terminus, a village on the moon, and a laboratory."""
from __future__ import annotations

import math

import numpy as np

from .crosssections import heron, many, rays
from .cutaways import cog
from .friezes import TAU, bird, elephant, horse, line, lion, man, ostrich, put, ringed, shape, soft, span, tortoise, wheel
from .insides import giraffe, owl, rabbit
from .murals import cloud, fish, tall, waves
from .outsides import bed, gull
from .storeys import box, chair, sitting


def cat(k=1.0):
    """Sitting, looking right."""
    return put(soft((-24, 0), (-32, 34), (-14, 62), (8, 66), (18, 40), (20, 0), closed=True, w=4.6) + ringed(12, 82, 17, 4.6, 11) + line((0, 94), (2, 114), (12, 99), w=4) + line((16, 98), (26, 112), (27, 90), w=4) + soft((-24, 6), (-54, 2), (-60, 26), (-48, 40), w=4.4) + line((26, 80), (46, 84), w=3) + line((26, 76), (46, 74), w=3), 0, 0, k)


def mouse(k=1.0):
    return put(soft((-24, 0), (-26, 16), (-6, 24), (16, 16), (30, 4), (20, 0), closed=True, w=4.2) + ringed(8, 24, 7, 3.6, 7) + soft((-24, 4), (-44, 0), (-56, 12), w=3.4) + ringed(18, 10, 2, 3, 5), 0, 0, k)


def hen(k=1.0):
    return put(soft((-30, 20), (-44, 52), (-22, 44), (4, 40), (16, 62), (28, 60), (30, 42), (22, 18), (-4, 8), closed=True, w=4.6) + line((30, 54), (42, 50), (30, 46), w=4) + soft((18, 62), (20, 74), (26, 66), (32, 72), (30, 60), w=3.6) + ringed(23, 53, 2, 3, 5) + soft((-20, 34), (-4, 22), (12, 32), w=3.8) + line((-2, 8), (-2, -8), (8, -8), w=3.6) + line((8, 9), (10, -8), (20, -8), w=3.6), 0, 8, k)


def cow(k=1.0):
    s = soft((-74, 60), (-70, 96), (0, 100), (50, 96), (58, 66), (30, 50), (-50, 48), closed=True, w=5.4) + soft((50, 94), (64, 108), (90, 104), (104, 76), (92, 66), (66, 74), closed=True, w=5) + line((62, 106), (54, 122), w=4.4) + line((78, 107), (84, 124), w=4.4) + ringed(82, 92, 3, 3.4, 5) + soft((58, 100), (40, 106), (44, 96), w=4) + soft((-74, 90), (-88, 60), (-84, 34), w=4)
    return put(s + soft((-44, 94), (-50, 72), (-24, 66), (-14, 90), w=4) + soft((14, 98), (10, 78), (30, 74), (36, 94), w=4) + soft((-34, 48), (-30, 34), (-16, 34), (-12, 48), w=4) + many(line((x, 50), (x + 2, 0), (x + 12, 0), w=5) for x in (-60, -44, 26, 42)), 0, 0, k)


def pig(k=1.0):
    return put(soft((-54, 20), (-50, 52), (0, 60), (40, 50), (50, 30), (36, 14), (-36, 10), closed=True, w=5) + ringed(56, 32, 9, 4.4, 8, 1.3) + line((34, 54), (44, 72), (50, 48), w=4.4) + ringed(42, 42, 2.4, 3, 5) + soft((-54, 36), (-68, 40), (-64, 52), (-58, 44), w=3.6) + many(line((x, 14), (x, -4), w=5) for x in (-36, -22, 14, 28)), 0, 4, k)


def cactus(x, y, k=1.0):
    return put(soft((-16, 0), (-16, 150), (0, 172), (16, 150), (16, 0), w=5) + soft((-16, 60), (-50, 62), (-52, 110), (-40, 120), (-32, 108), (-32, 84), (-16, 82), w=5) + soft((16, 84), (46, 86), (50, 130), (40, 142), (30, 130), (30, 108), (16, 106), w=5) + line((0, 10), (0, 150), w=3.4), x, y, k)


def school():
    """A school with its front off, at ten to four."""
    h = span(4) / 2; y0 = (-560, -270, 20, 310)
    s = line((-h, -560), (h, -560), w=7) + line((-620, -560), (-620, 600), w=8) + line((620, -560), (620, 600), w=8) + line((-680, 600), (0, 830), (680, 600), (-680, 600), w=8) + many(line((-620, y), (620, y), w=6) for y in y0[1:]) + line((40, -560), (40, 20), w=6) + line((-160, 20), (-160, 600), w=6)
    s += box(-70, 760, 70, 780, 5) + line((-56, 780), (-56, 900), w=6) + line((56, 780), (56, 900), w=6) + shape((-84, 900), (0, 980), (84, 900), w=6) + put(soft((0, 60), (-20, 50), (-26, 10), (-40, -10), (40, -10), (26, 10), (20, 50), closed=True, w=5) + ringed(0, -18, 7, 4, 7), 0, 842, 0.8, turn=0.25) + soft((0, 770), (10, 600), (0, 420), (8, 330), w=4)
    desk = lambda x, y, up, f=False: put(sitting() + chair() + line((26, 62), (86, 66), w=5) + line((80, 66), (80, 0), w=5) + (line((0, 70), (14, 120), w=5) if up else []), x, y, 0.95, flip=f)
    board = lambda x, y, W, H: box(x, y, x + W, y + H, 6) + line((x + 10, y - 8), (x + W - 10, y - 8), w=4)
    # sums, on the ground floor left
    s += board(-270, -440, 240, 130) + many(line((-250, -340 - 28 * i), (-250 + L, -340 - 28 * i), w=4) for i, L in enumerate((120, 180, 90))) + put(man(0.2, ((16, 66), (36, 92))), -320, -558, 1.7) + many(desk(x, -558, i == 1) for i, x in enumerate((-570, -455)))
    s += put(soft((0, 0), (20, 16), (44, 0), (22, -10), closed=True, w=4), -440, -340, 1.0, turn=0.4) + line((-430, -330), (-520, -390), w=3)
    # the dinner hall, right
    s += line((90, -470), (580, -470), w=6) + many(line((x, -470), (x, -558), w=5) for x in (110, 335, 560)) + many(put(sitting(), x, -558, 1.0, flip=f) for x, f in ((120, False), (230, False), (440, True), (540, True))) + many(soft((x - 24, -466), (x - 20, -452), (x + 20, -452), (x + 24, -466), w=4) + soft((x - 4, -444), (x + 6, -428), (x - 4, -412), w=3.4) for x in (180, 290, 400, 490)) + many(line((x, -272), (x, -330), w=4) + shape((x - 30, -356), (x + 30, -356), (x + 12, -330), (x - 12, -330), w=4.6) for x in (200, 450))
    # music
    s += box(-590, -268, -440, -130, 6) + line((-440, -200), (-400, -200), (-400, -214), (-440, -214), w=5) + many(line((-436 + 7 * i, -200), (-436 + 7 * i, -212), w=3) for i in range(5)) + put(sitting() + chair(), -360, -268, 1.2, flip=True) + many(put(man(0, ((14, 60), (26, 70))) + soft((14, 72), (24, 80), (14, 86), w=3.6), x, -268, k) for x, k in ((-260, 1.3), (-190, 1.15), (-120, 1.3), (-50, 1.05)))
    s += many(ringed(x, y, 8, 4.4, 7) + line((x + 7, y), (x + 9, y + 34), (x + 24, y + 26), w=4) for x, y in ((-300, -90), (-220, -50), (-130, -80), (-40, -40), (-400, -60)))
    # science, with a bang in it
    s += line((90, -170), (590, -170), w=6) + many(line((x, -170), (x, -268), w=5) for x in (110, 570)) + put(shape((-10, 90), (-10, 50), (-44, 0), (44, 0), (10, 50), (10, 90), w=5) + line((-30, 22), (30, 22), w=4), 300, -168, 1.0) + rays(300, -40, 24, 78, 13, 5) + soft((250, -30), (240, 10), (290, 14), (350, 12), (360, -30), w=4) + put(man(0, ((20, 70), (40, 86))), 170, -268, 1.6) + put(man(0, ((20, 74), (34, 96))), 500, -268, 1.5, flip=True) + put(ringed(0, 60, 16, 4.4, 10) + line((0, 44), (0, 0), w=4) + many(line((0, 40 - 9 * i), (14, 36 - 9 * i), w=3.4) + line((0, 40 - 9 * i), (-14, 36 - 9 * i), w=3.4) for i in range(3)) + line((0, 0), (-10, -40), w=4) + line((0, 0), (10, -40), w=4), 570, -110, 1.0)
    # the library
    s += many(box(x, 24, x + 110, 280, 5) + many(line((x, 24 + 64 * j), (x + 110, 24 + 64 * j), w=4) + many(line((x + 12 + 15 * i, 28 + 64 * j), (x + 12 + 15 * i + 5 * ((i + j) % 4 == 0), 70 + 64 * j + 8 * math.sin(3 * i + j)), w=4) for i in range(6)) for j in range(4)) for x in (-600, -470)) + put(sitting() + chair() + shape((30, 60), (52, 74), (76, 62), (54, 50), w=4), -320, 22, 1.2) + put(cat(), -215, 22, 0.9, flip=True)
    # paint
    s += many(line((x - 44, 22), (x, 200), (x + 44, 22), w=5) + box(x - 48, 90, x + 48, 180, 5) for x in (20, 230, 440)) + ringed(20, 134, 26, 4.4, 11) + rays(20, 134, 32, 42, 9, 3.6) + shape((200, 100), (200, 136), (230, 164), (260, 136), (260, 100), w=4) + soft((400, 110), (430, 160), (460, 116), (480, 140), w=4) + many(put(man(0, ((14, 60), (32, 74))), x, 22, 1.35, flip=True) for x in (120, 330, 550))
    # the gym, and the headmistress
    s += line((-120, 560), (580, 560), w=5) + many(line((x, 560), (x, 340), w=5) for x in (0, 90)) + put(man(0, ((6, 74), (8, 100))), 0, 400, 1.3) + box(260, 312, 420, 380, 6) + line((260, 358), (420, 358), w=4) + put(ringed(14, 26, 11, 4.6, 9) + line((6, 18), (-20, 4), w=6) + line((-20, 4), (-50, 22), w=5) + line((-20, 4), (-48, -8), w=5) + line((4, 14), (20, -16), w=5), 350, 420, 1.3) + put(man(0, ((16, 60), (28, 50))), 520, 312, 1.4, flip=True) + ringed(190, 330, 22, 5, 11)
    s += box(-590, 312, -420, 400, 6) + put(sitting() + chair(), -520, 340, 1.2) + box(-380, 440, -230, 560, 5) + ringed(-305, 500, 26, 4.4, 10) + many(put(man(0, ((6, 34), (4, 24))), x, 312, 0.95, flip=True) for x in (-330, -270, -210)) + ringed(0, 700, 44, 6, 18) + line((0, 700), (-26, 712), w=5) + line((0, 700), (-10, 734), w=5)
    # the playground, and what is under it
    s += line((-h, -900), (h, -900), w=6) + many(put(man(q, a, None), x, -898, k, flip=f) for x, q, a, k, f in ((-820, 1.0, ((16, 60), (30, 76)), 1.3, False), (-700, 1.0, ((14, 50), (30, 60)), 1.2, False), (-90, 0, ((-14, 60), (-26, 80)), 1.3, False), (560, 0.9, ((16, 60), (34, 66)), 1.3, True), (840, 0.4, ((14, 40), (24, 30)), 1.2, True)))
    s += many(box(-560 + 60 * i, -896, -500 + 60 * i, -860, 4.4) for i in range(5)) + line((60, -898), (110, -700), (260, -700), (310, -898), w=6) + many(line((x, -700), (x + d, -820), w=3.6) + line((x + d - 14, -820), (x + d + 14, -820), w=5) for x, d in ((145, -40), (220, 34))) + put(sitting(), 95, -855, 1.0) + ringed(700, -860, 24, 5, 12) + soft((380, -898), (400, -760), (450, -720), (480, -860), (520, -890), w=6) + line((400, -898), (400, -760), w=5) + many(line((380 + i, -880 + 34 * i), (400, -880 + 34 * i), w=3) for i in range(4))
    s += put(owl(0.7), 640, 610, 1.0) + cloud(-740, 760, 0.8) + cloud(720, 800, 0.9) + many(put(bird(1.0, 1), x, y, 1.0) for x, y in ((-420, 820), (-330, 880), (380, 860)))
    return tall(s, 4)


def barn():
    """A barn with its side off, from the mice up to the owl, and everybody wanting their breakfast."""
    h = span(4) / 2; g = -560
    s = line((-h, g), (h, g), w=7) + line((-640, g), (-640, 260), (-430, 560), (0, 740), (430, 560), (640, 260), (640, g), w=9) + line((-700, 210), (-460, 590), (0, 790), (460, 590), (700, 210), w=6) + line((-640, 60), (640, 60), w=7) + many(line((x, g), (x, 60), w=6) for x in (-220, 220)) + many(line((x + e * 6, -70), (x + e * 110, 60), w=6) for x in (-220, 220) for e in (-1, 1)) + line((-430, 560), (430, 560), w=5) + line((0, 60), (0, 740), w=5)
    s += put(cow(), -470, g, 2.15) + put(cow(0.5), -300, g, 2.0, flip=True) + put(horse(0, False), -30, g, 1.75) + put(pig(), 380, g, 2.0) + many(put(pig(0.42), x, g, 1.9, flip=f) for x, f in ((520, False), (575, True), (610, False)))
    s += many(line((a, y), (b, y), w=5) for a, b in ((-640, -220), (220, 640)) for y in (g + 90, g + 150)) + many(box(x - 50, g, x + 50, g + 46, 5) + many(soft((x - 38 + 15 * i, g + 46), (x - 44 + 18 * i, g + 72), w=3.6) for i in range(6)) for x in (-165,))
    s += many(put(soft((-34, 0), (-30, -30), (0, -42), (30, -30), (34, 0), closed=True, w=4.6) + many(ringed(d, 8, 7, 3.6, 7) + line((d + 6, 9), (d + 14, 14), w=3) for d in (-18, 0, 18)), x, 10, 1.1) for x in (-560, 400)) + put(bird(1.0, 1), -440, -90, 1.2) + put(bird(1.0, 1), 520, -120, 1.2, flip=True)
    s += many(shape((x - 60, y), (x - 60, y + 70), (x + 60, y + 70), (x + 60, y), w=5) + line((x - 24, y), (x - 24, y + 70), w=3.6) + line((x + 24, y), (x + 24, y + 70), w=3.6) for x, y in ((-560, 64), (-430, 64), (-300, 64), (-500, 138), (-370, 138), (-430, 212), (510, 64), (380, 64), (450, 138))) + put(cat(), -430, 284, 0.9) + many(put(mouse(), x, y, 0.9, flip=f) for x, y, f in ((-180, 64, True), (-120, 64, True), (-60, 64, False), (460, 212, False), (90, g, True)))
    s += put(man(0.6, ((16, 60), (40, 76))), 215, 64, 1.7) + line((235, 130), (290, 230), w=5) + many(line((290, 230), (290 + dx, 230 + dy), w=4) for dx, dy in ((40, 14), (30, 30), (14, 40))) + many(soft((300 + d, 250 + e), (330 + d, 290 + e), (320 + d, 320 + e), w=3.6) for d, e in ((0, 0), (20, 10), (-16, 16))) + put(owl(), 0, 566, 1.1) + many(put(owl(0.55), x, 566, 1.0) for x in (-80, 80)) + many(line((x, 560), (x, 500), w=3.4) + put(soft((0, 0), (-16, -14), (-34, -8), (-30, -40), (-10, -46), (0, -60), (10, -46), (30, -40), (34, -8), (16, -14), closed=True, w=4), x, 500, 1.0) for x in (-300, -220, 220, 300))
    s += line((125, g), (125, 180), w=5) + line((195, g), (195, 180), w=5) + many(line((125, y), (195, y), w=4) for y in np.arange(g + 40, 180, 46)) + many(line((x, 60), (x, -20), w=3.6) + soft((x - 26, -100), (x - 30, -40), (x, -20), (x + 30, -40), (x + 26, -100), w=4.6) for x in (-130, -60))
    # the yard, the silo and the weathercock
    s += line((0, 790), (0, 900), w=5) + line((-50, 850), (50, 850), w=4.4) + put(hen(), 0, 880, 0.95) + line((740, g), (740, 220), w=7) + line((900, g), (900, 220), w=7) + soft((740, 220), (760, 290), (820, 320), (880, 290), (900, 220), w=7) + many(line((740, y), (900, y), w=4) for y in np.arange(g + 100, 230, 110)) + many(put(hen(k), x, g, 1.2, flip=f) for x, k, f in ((-880, 1.0, False), (-790, 0.8, True), (680, 0.8, True)))
    tractor = wheel(-70, 62, 62, 4, 6) + ringed(-70, 62, 24, 5, 10) + wheel(90, 36, 36, 3, 6) + shape((-30, 90), (-20, 130), (110, 124), (116, 60), (0, 56), w=6) + line((-60, 130), (-60, 220), (30, 220), (40, 130), w=5) + line((84, 126), (84, 184), w=5) + many(line((60 + 12 * i, 116), (60 + 12 * i, 76), w=3.6) for i in range(4))
    s += put(tractor, -460, -900, 1.35) + put(man(0, ((14, 50), (30, 50)))[:3], -500, -750, 1.3) + line((-h, -900), (h, -900), w=6) + many(soft((x, -898), (x - 10, -850), (x + 4, -800), w=4.4) + many(soft((x, y), (x + e * 30, y + 26), w=4) for e in (-1, 1) for y in (-870, -840)) for x in np.arange(-240, 900, 90))
    s += many(put(ringed(0, 30, 34, 5, 14) + many(ringed(0, 30, r, 3.6, 12) for r in (14, 24)), x, -700, 1.6) for x in (-120, 60, 240)) + put(man(0.4, ((16, 60), (40, 66))), 420, -698, 1.6, flip=True) + soft((520, -690), (560, -640), (660, -640), (700, -690), w=5) + put(cat(), 610, -640, 0.8) + cloud(-760, 640, 1.0) + cloud(760, 620, 0.9) + many(put(bird(1.0, 1), x, y, 1.1) for x, y in ((-640, 480), (-720, 420), (650, 480), (560, 800), (-420, 840)))
    return tall(s, 4)


def funfair():
    """A funfair after dark: the wheel, the coaster, the swings, and a goldfish that nobody wants to carry."""
    h = span(4) / 2; g = -560
    s = line((-h, g), (h, g), w=7); c, R = (-330, 120), 440
    s += ringed(*c, R, 8, 48) + ringed(*c, R - 50, 5, 44) + ringed(*c, 44, 6, 14) + many(line((c[0] + 44 * math.cos(a), c[1] + 44 * math.sin(a)), (c[0] + R * math.cos(a), c[1] + R * math.sin(a)), w=5) for a in np.arange(12) * TAU / 12) + line((c[0], c[1]), (c[0] - 210, g), w=8) + line((c[0], c[1]), (c[0] + 210, g), w=8)
    for i, a in enumerate(np.arange(12) * TAU / 12):
        x, y = c[0] + R * math.cos(a), c[1] + R * math.sin(a)
        s += line((x, y), (x, y - 26), w=4) + soft((x - 40, y - 60), (x - 30, y - 96), (x + 30, y - 96), (x + 40, y - 60), w=5) + line((x - 44, y - 60), (x + 44, y - 60), w=5) + many(ringed(x + d, y - 42, 9, 4, 8) for d in ((-16, 14) if i % 3 else (0,))) + ringed(x, y + 14, 7, 3.6, 6)
    track = lambda x: 210 + 190 * math.sin(0.0125 * (x - 160)) + 120 * math.cos(0.021 * x)
    xs = np.linspace(170, h - 10, 34)
    s += line(*[(x, track(x)) for x in xs], w=8) + line(*[(x, track(x) - 26) for x in xs], w=5) + many(line((x, track(x) - 26), (x, g), w=4.6) for x in xs[1::4]) + many(line((xs[1 + 4 * i], y), (xs[5 + 4 * i], y + 110), w=3.4) for i in range(7) for y in np.arange(g + 10, min(track(xs[1 + 4 * i]), track(xs[5 + 4 * i])) - 140, 120))
    for x in (400, 480, 560):
        t = math.atan2(track(x + 10) - track(x - 10), 20); s += put(shape((-36, 6), (-40, 40), (30, 40), (44, 20), (36, 6), w=5) + ringed(-14, 56, 10, 4.4, 8) + line((-14, 46), (-26, 84), w=4) + line((-10, 46), (4, 82), w=4), x, track(x), 1.0, turn=t)
    # the roundabout, underneath
    s += shape((330, -250), (560, -150), (790, -250), w=6) + line((560, -150), (560, -110), w=4) + shape((560, -110), (600, -124), (560, -136), w=4) + many(soft((330 + 46 * i, -250), (353 + 46 * i, -276), (376 + 46 * i, -250), w=4.6) for i in range(10)) + line((330, g + 30), (790, g + 30), w=6) + many(line((x, -262), (x, g + 30), w=4) + put(horse(i % 2, True), x - 10, y, 0.72) for i, (x, y) in enumerate(((390, -490), (510, -460), (640, -500), (740, -455))))
    # stalls
    s += box(-900, g, -700, -420, 5) + shape((-920, -330), (-900, -420), (-700, -420), (-680, -330), w=6) + many(line((-900 + 40 * i, -420), (-908 + 48 * i, -330), w=4) for i in range(6)) + put(man(0, ((16, 60), (30, 66))), -830, -520, 1.2)
    s += put(man(0.3, ((14, 60), (20, 80))), 130, g, 1.6) + many(soft((160, g + 128), (150 + 40 * i, g + 220), (110 + 34 * i, g + 262 + 18 * (i % 2)), w=3) + soft((110 + 34 * i, g + 262 + 18 * (i % 2)), (86 + 34 * i, g + 304 + 18 * (i % 2)), (110 + 34 * i, g + 336 + 18 * (i % 2)), (134 + 34 * i, g + 304 + 18 * (i % 2)), closed=True, w=4.6) for i in range(4))
    # the queue, the ghost train and the goldfish, a floor down
    s += line((-h, -900), (h, -900), w=6) + many(put(man(q, a, t), x, -898, k, flip=f) for x, q, a, t, k, f in ((-880, 0.5, ((14, 50), (30, 50)), None, 1.4, False), (-800, 0.2, ((14, 40), (20, 30)), None, 1.0, False), (-560, 0.8, ((14, 60), (36, 58)), "tall", 1.5, False), (-90, 0.3, ((14, 50), (30, 60)), None, 1.4, True), (250, 0.7, ((16, 50), (34, 40)), None, 1.4, False), (820, 0.4, ((14, 60), (24, 84)), None, 1.4, True)))
    s += put(ringed(0, 0, 32, 5, 14) + put(fish(0.45), 0, -4) + soft((-8, 32), (0, 50), (8, 32), w=4), 316, -830, 1.0)
    s += ringed(-505, -740, 40, 5, 16) + many(ringed(-505 + 26 * math.cos(q), -740 + 20 * math.sin(q), 12, 3.8, 8) for q in (0.4, 2.4, 4.4)) + line((-505, -780), (-505, -805), w=4)
    s += soft((-420, -900), (-420, -720), (-310, -640), (-200, -720), (-200, -900), w=7) + many(shape((-390 + 40 * i, -745), (-376 + 40 * i, -790), (-360 + 40 * i, -742), w=4.4) for i in range(5)) + ringed(-350, -700, 13, 5, 9) + ringed(-268, -700, 13, 5, 9) + put(shape((-40, 10), (-46, 50), (40, 50), (46, 10), w=5) + wheel(-24, 4, 12, 2, 4) + wheel(24, 4, 12, 2, 4) + ringed(-10, 70, 12, 4.4, 9) + ringed(18, 68, 11, 4.4, 9), -300, -890, 1.0)
    s += box(400, -898, 470, -640, 6) + ringed(435, -610, 34, 6, 14) + many(line((410, y), (430, y), w=4) for y in np.arange(-880, -650, 28)) + ringed(435, -740, 12, 5, 8) + put(man(0, ((6, 80), (-14, 104))), 540, -898, 1.6, flip=True) + line((560, -740), (640, -690), w=6) + box(630, -715, 690, -660, 6)
    s += shape((640, -898), (720, -720), (800, -898), w=6) + many(line((x, 760 + 40 * math.sin(0.02 * x)), (x + 60, 760 + 40 * math.sin(0.02 * (x + 60))), w=4) + ringed(x + 30, 736 + 40 * math.sin(0.02 * x + 0.6), 11, 4.4, 8) for x in np.arange(-h, h - 30, 60 * 1.0476)) + many(rays(x, y, 12, 60, 12, 4.4) for x, y in ((250, 860), (430, 640), (620, 880), (-720, 880), (820, 660))) + many(ringed(x, y, 5, 4, 5) for x, y in ((-840, 620), (-900, 300), (100, 660), (-60, 860)))
    return tall(s, 4)


def acacia(k=1.0):
    return put(soft((-14, 0), (-10, 120), (-40, 230), (-150, 300), w=6) + soft((14, 0), (10, 120), (50, 230), (170, 300), w=6) + soft((0, 130), (10, 220), (6, 300), w=5) + soft((-250, 300), (-230, 344), (-110, 372), (30, 380), (170, 366), (260, 330), (262, 300), (120, 312), (0, 300), (-120, 312), closed=True, w=6) + many(line((x, 330), (x + 24, 336), w=4) for x in (-170, -90, -10, 70, 150)), 0, 0, k)


def plains():
    """The plains, from the aardvark's front room to the vultures, at the time of day when everybody comes down to drink."""
    h = span(4) / 2; g = lambda x: -330 + 22 * math.sin(0.0100 * x) + 12 * math.sin(0.0233 * x + 1)
    s = line(*[(x, g(x)) for x in np.linspace(-h, -190, 25)], w=7) + line(*[(x, g(x)) for x in np.linspace(300, h, 21)], w=7) + soft((-190, g(-190)), (-120, -400), (50, -430), (230, -400), (300, g(300)), w=7) + waves(-160, 270, -370, 5, 5, 5, 25)
    s += put(acacia(), -560, g(-560), 1.55) + put(acacia(), 640, g(640), 1.25) + put(giraffe(), -380, g(-380), 2.0, flip=True) + put(giraffe(), -760, g(-760), 1.5) + put(elephant(), -30, -352, 1.75) + put(elephant(), 110, -350, 0.95) + put(elephant(), 330, g(330), 1.5, flip=True)
    zebra = lambda k, f: many([horse(0, False)] + [line((x, 92), (x + 4, 56), w=4.4) for x in np.linspace(-36, 26, 7)])
    s += put(zebra(0, 0), 520, g(520), 1.1, flip=True) + put(ostrich(), 830, g(830), 1.25, flip=True) + put(ostrich(), -900, g(-900), 1.0)
    s += soft((420, g(420)), (400, -180), (470, -90), (640, -70), (740, -130), (790, -240), (800, g(800)), w=7) + soft((470, -92), (520, -190), (500, -300), w=5) + soft((640, -72), (660, -180), (720, -280), w=5) + put(lion(), 580, -76, 1.5, flip=True) + put(lion(False), 700, -112, 1.0)
    # the sun, going, and who goes round it
    s += ringed(120, 330, 170, 8, 40) + many(line((120 - w, 330 + y), (120 + w, 330 + y), w=5) for y, w in ((-110, 126), (-60, 156), (-10, 168))) + rays(120, 330, 196, 250, 26, 5)
    vult = lambda: soft((-120, 20), (-70, 46), (-20, 16), (0, 24), (20, 16), (70, 46), (120, 20), (70, 24), (24, -4), (0, -18), (-24, -4), (-70, 24), closed=True, w=5) + many(line((e * 120, 20), (e * (138 + 4 * i), 8 + 14 * i), w=4) for e in (-1, 1) for i in range(3))
    s += many(put(vult(), x, y, k, turn=t) for x, y, k, t in ((-250, 720, 1.2, 0.2), (120, 800, 1.0, -0.1), (430, 700, 1.2, -0.3), (-20, 640, 0.7, 0.3), (330, 880, 0.8, 0.1), (-480, 860, 0.8, -0.2))) + cloud(-780, 700, 1.1) + cloud(760, 640, 1.0)
    s += many(soft((x, g(x)), (x + d, g(x) + 50), (x + 2.2 * d, g(x) + 84), w=4) for x0 in np.arange(-900, 940, 104) for x, d in ((x0, 8), (x0 + 12, -6), (x0 + 22, 14)) if not -220 < x < 320)
    # downstairs
    s += soft((-640, g(-640)), (-600, -420), (-480, -480), (-420, -560), w=6) + soft((-560, g(-560)), (-530, -400), (-420, -440), (-380, -500), w=6) + soft((-420, -560), (-560, -620), (-560, -740), (-380, -780), (-180, -740), (-190, -580), (-300, -500), (-380, -500), w=7)
    aard = soft((-100, 30), (-90, 74), (-20, 92), (50, 70), (84, 40), (130, 14), (126, 6), (74, 22), (40, 14), (-60, 10), closed=True, w=5.4) + soft((44, 74), (34, 116), (52, 118), (62, 66), w=4.6) + soft((62, 68), (64, 106), (80, 100), (74, 54), w=4.6) + soft((-98, 40), (-150, 20), (-190, 24), w=6) + ringed(78, 46, 3, 3.4, 5) + many(line((x, 16), (x - 4, -6), (x + 12, -6), w=5) for x in (-60, -40, 26, 44))
    s += put(aard, -360, -748, 1.05) + line((-290, -560), (-290, -600), w=4) + ringed(-290, -616, 15, 4.4, 9)
    s += many(soft((x, y), (x + 60, y + 34), (x + 120, y), (x + 60, y - 28), closed=True, w=5.4) for x, y in ((20, -560), (170, -520), (120, -640), (280, -600), (40, -740), (210, -740), (360, -700))) + many(line(a, b, w=4.6) for a, b in (((110, -580), (150, -612)), ((210, -550), (190, -606)), ((290, -520), (330, -566)), ((110, -668), (90, -708)), ((230, -664), (270, -706)), ((350, -630), (410, -668)), ((160, -740), (210, -740)), ((200, -500), (190, -440)))) + many(put(ringed(0, 0, 7, 4, 6) + ringed(13, 3, 6, 4, 6) + ringed(-15, 2, 9, 4, 7), x, y, 1.0) for x, y in ((70, -560), (100, -556), (230, -518), (175, -638), (335, -598), (90, -738), (262, -742), (290, -736), (415, -700)))
    warthog = put(pig(), 0, 0) + soft((62, 26), (76, 30), (74, 46), w=4.4)
    s += soft((560, g(560)), (580, -470), (640, -540), w=6) + soft((660, g(660)), (670, -430), (720, -480), w=6) + soft((640, -540), (560, -620), (590, -740), (740, -760), (880, -700), (850, -560), (720, -480), w=7) + put(warthog, 740, -726, 1.2, flip=True) + many(put(pig(0.4), x, -728, 1.2) for x in (640, 820)) + soft((-860, -520), (-820, -480), (-740, -500), (-760, -600), (-840, -610), closed=True, w=5) + put(tortoise(), -560, g(-560) - 4, 0.7) + many(put(rabbit(0.6), x, y, 1.0) for x, y in ((-806, -600),)) + many(ringed(x, y, r, 4.4, 8, 0.8) for x, y, r in ((-760, -720, 24), (-680, -840, 18), (-240, -860, 26), (0, -840, 20), (520, -840, 24), (900, -820, 18), (-880, -840, 20), (470, -480, 14), (-100, -540, 18), (260, -880, 16)))
    return tall(s, 4)


def attic():
    """Everything that anybody has ever said they would sort out at the weekend."""
    h = span(4) / 2; g = -430
    s = line((-820, g - 20), (0, 620), (820, g - 20), w=9) + line((-900, g - 20), (0, 700), (900, g - 20), w=6) + line((-h, g), (h, g), w=8) + line((-h, g - 40), (h, g - 40), w=5) + many(line((x, g), (x, g - 40), w=4) for x in np.linspace(-h, h, 17)[:-1]) + line((-268, 270), (268, 270), w=6) + line((-300, g), (-300, 228), w=5) + line((300, g), (300, 228), w=5) + line((0, 270), (0, 620), w=6) + many(line((e * 300, 60), (e * 130, 270), w=5) for e in (-1, 1))
    trunk = box(-90, 0, 90, 80, 6) + soft((-90, 80), (-84, 122), (84, 122), (90, 80), w=6) + many(line((x, 0), (x, 118), w=4.4) for x in (-50, 50)) + box(-12, 62, 12, 92, 4.6)
    s += put(trunk, -150, g, 1.1) + put(cat(), -150, g + 134, 1.0) + many(box(x, y, x + w, y + 70, 5) + line((x, y + 50), (x + w, y + 50), w=3.6) + line((x + w / 2, y + 50), (x + w / 2, y + 70), w=3.6) for x, y, w in ((-560, g, 110), (-440, g, 100), (-500, g + 74, 110), (-470, g + 148, 90), (470, g, 120), (490, g + 74, 90)))
    s += put(line((0, 90), (0, 0), w=5) + line((-34, 0), (34, 0), w=5) + soft((0, 90), (-40, 110), (-26, 160), (-46, 210), (-16, 240), (16, 240), (46, 210), (26, 160), (40, 110), closed=True, w=5) + line((0, 240), (0, 262), w=5) + ringed(0, 270, 8, 4, 7) + line((0, 100), (0, 236), w=3.4), 40, g, 1.15)
    rocker = put(horse(0, False), 0, 18, 1.0) + soft((-90, 26), (-40, 0), (40, 0), (100, 28), w=6)
    s += put(rocker, 190, g, 1.15) + line((-230, 268), (-230, 160), w=3.4) + put(soft((-30, 0), (-34, 50), (0, 80), (34, 50), (30, 0), closed=True, w=4.6) + many(line((x, 2), (x, 64), w=3.4) for x in (-18, 0, 18)) + put(bird(0.6), 0, 14, 0.5), -230, 82, 1.0) + ringed(400, g + 48, 46, 6, 18) + line((400, g + 48), (400, g + 82), w=4.4) + line((400, g + 48), (424, g + 40), w=4.4) + many(line((400 + 36 * math.cos(a), g + 48 + 36 * math.sin(a)), (400 + 42 * math.cos(a), g + 48 + 42 * math.sin(a)), w=3.6) for a in np.arange(12) * TAU / 12)
    s += many(put(soft((0, 0), (-16, 20), (-44, 22), (-60, 2), (-40, 4), (-28, -8), (-14, -2), (0, -14), (14, -2), (28, -8), (40, 4), (60, 2), (44, 22), (16, 20), closed=True, w=4), x, y, k, turn=t) for x, y, k, t in ((-120, 400, 1.0, 0.2), (110, 450, 0.9, -0.2), (60, 340, 0.8, 0.1))) + many(line((x, 268), (x, 236), w=3.4) + soft((x - 12, 236), (x - 16, 200), (x, 170), (x + 16, 200), (x + 12, 236), closed=True, w=4.4) for x in (80, 120, 160))
    s += ringed(0, 490, 44, 6, 16) + line((-44, 490), (44, 490), w=4) + line((0, 446), (0, 534), w=4)
    # out on the roof
    s += shape((330, 278), (330, 640), (450, 640), (450, 125), w=6) + line((318, 640), (462, 640), w=6) + many(box(340 + 40 * i, 640, 370 + 40 * i, 690, 5) for i in range(3)) + many(line((330, y), (450, y), w=3.4) for y in (320, 370, 420, 470, 520, 570, 610)) + many(soft((355 + 40 * i, 700), (375 + 40 * i, 750), (345 + 40 * i, 800), (380 + 40 * i, 850), w=4.6) for i in (0, 2)) + put(cat(), -240, 400, 1.1) + put(cat(), -420, 172, 0.9, flip=True) + ringed(-600, 660, 110, 7, 30) + many(ringed(-600 + x, 660 + y, r, 4.4, 10) for x, y, r in ((-36, 30, 22), (34, -26, 28), (20, 50, 13))) + many(rays(x, y, 0, 14, 5, 3.6) for x, y in ((-860, 560), (-800, 860), (-380, 860), (-180, 760), (160, 860), (640, 760), (820, 600), (600, 480), (900, 860), (-880, 260), (880, 240)))
    s += line((0, 700), (0, 880), w=5) + many(line((-w, y), (w, y), w=4) for y, w in ((860, 60), (830, 84), (800, 60))) + many(put(bird(0.9), x, 860, 0.9, flip=f) for x, f in ((-36, False), (36, True)))
    # the ceiling below, and the bedroom that hears it all
    s += line((-h, -900), (h, -900), w=7) + many(line((x, g - 40), (x, -900), w=6) for x in (-560, 200)) + put(bed(), -200, -898, 2.6) + line((-180, g - 40), (-180, g - 130), w=4) + shape((-230, g - 170), (-130, g - 170), (-156, g - 130), (-204, g - 130), w=5) + box(20, -898, 160, -640, 6) + line((90, -898), (90, -640), w=4) + ringed(78, -770, 4, 4, 5) + ringed(102, -770, 4, 4, 5) + box(-500, -760, -400, -620, 5) + line((-450, -760), (-450, -620), w=3.6) + line((-500, -690), (-400, -690), w=3.6)
    s += line((330, -900), (330, g), w=5) + line((420, -900), (420, g), w=5) + many(line((330, y), (420, y), w=4.4) for y in np.arange(-860, g, 44)) + put(man(0.4, ((12, 60), (18, 80))), 372, -760, 1.5) + put(man(0.2, ((14, 40), (26, 30))), 560, -898, 1.6, flip=True) + put(man(0, ((14, 60), (22, 76))), 680, -898, 1.1, flip=True) + ringed(-760, -760, 60, 6, 20) + put(sitting() + chair(), -800, -898, 1.5) + many(put(mouse(), x, g - 34, 0.8, flip=f) for x, f in ((-620, False), (-540, False), (600, True))) + put(soft((0, 0), (-40, 40), (-36, 90), (0, 110), (36, 90), (40, 40), closed=True, w=5) + line((0, 110), (0, 130), w=4), 800, -760, 1.0) + many(soft((640 + 20 * i, g + 4), (644 + 20 * i, g + 70), (660 + 20 * i, g + 90), w=4.4) for i in range(4))
    return tall(s, 4)


def mangrove():
    """A mangrove at half tide: half the wood is under water, and so is half of everybody in it."""
    h = span(4) / 2; y0 = -200
    bottom = lambda x: -760 + 26 * math.sin(0.0133 * x) + 12 * math.sin(0.03 * x)
    s = many(waves(a, b, y0, 8, n_, 6, 25) for a, b, n_ in ((-h, -740, 2), (-300, -60, 2), (400, 560, 2))) + line(*[(x, bottom(x)) for x in np.linspace(-h, h, 61)], w=7)
    for x, k, top in ((-520, 1.0, 420), (170, 1.15, 470), (750, 0.95, 380)):
        s += soft((x - 34 * k, 40), (x - 26 * k, 200), (x - 60 * k, top), w=7) + soft((x + 34 * k, 40), (x + 26 * k, 200), (x + 50 * k, top), w=7) + many(soft((x + e * 0.4 * r * k * 0.3, 50 + 10 * i), (x + e * 0.62 * r * k, y0 + 170 - 16 * i), (x + e * 0.9 * r * k, y0 - 130), (x + e * r * k, bottom(x + e * r * k)), w=6) for e in (-1, 1) for i, r in enumerate((60, 120, 180, 240)))
        s += soft((x - 260 * k, top - 30), (x - 280 * k, top + 80), (x - 180 * k, top + 170), (x - 60 * k, top + 230), (x + 80 * k, top + 230), (x + 200 * k, top + 160), (x + 270 * k, top + 60), (x + 230 * k, top - 40), (x + 100 * k, top + 4), (x - 100 * k, top + 6), closed=True, w=7)
        s += many(soft((x + dx * k, top + dy), (x + dx * k + 22, top + dy + 18), (x + dx * k + 50, top + dy + 4), (x + dx * k + 22, top + dy - 10), closed=True, w=4) for dx, dy in ((-190, 60), (-120, 130), (-40, 70), (40, 150), (110, 80), (170, 50), (-60, 180), (0, 30))) + many(line((x + dx * k, top - 10), (x + dx * k, top - 60), w=4) + soft((x + dx * k - 7, top - 60), (x + dx * k, top - 130), (x + dx * k + 7, top - 60), closed=True, w=4) for dx in (-170, -120, 130, 180))
    crab = ringed(0, 14, 24, 5, 12, 0.6) + many(line((e * 20, 12), (e * 40, 22 + 6 * i), (e * 48, 2 - 4 * i), w=3.6) for e in (-1, 1) for i in range(3)) + many(line((e * 14, 26), (e * 26, 48), w=4) + shape((e * 22, 46), (e * 20, 68), (e * 30, 58), (e * 38, 66), (e * 34, 46), w=4) + line((e * 7, 27), (e * 8, 40), w=3.4) for e in (-1, 1))
    s += many(put(crab, x, y, k, turn=t) for x, y, k, t in ((-460, 130, 0.9, 1.3), (240, 180, 0.9, 1.4), (-610, bottom(-610), 1.1, 0), (420, bottom(420), 1.2, 0), (-160, bottom(-160), 1.0, 0), (712, 100, 0.8, -1.3)))
    s += put(heron(), -150, y0 - 8, 1.25) + put(heron(), 470, y0 - 8, 1.0, flip=True)
    monkey = ringed(16, 78, 17, 5, 11) + ringed(18, 74, 9, 4, 8) + soft((4, 62), (-16, 30), (-6, 0), (20, 0), (22, 40), (16, 60), w=5) + line((8, 50), (34, 40), (46, 58), w=5) + line((10, 6), (36, 14), (40, -8), w=5) + soft((-8, 4), (-50, -20), (-44, -70), (-70, -76), w=4.4)
    s += put(monkey, 60, 480, 1.1, flip=True) + put(monkey, -640, 420, 1.0) + put(monkey, 830, 360, 0.9, flip=True) + soft((-260, 500), (-180, 380), (-70, 420), (0, 520), w=5)
    croc = soft((-190, 0), (-90, 26), (0, 34), (70, 30), (100, 44), (120, 32), (210, 20), (214, 8), (110, 4), (0, -14), (-90, -8), closed=True, w=6) + many(shape((x, 32), (x + 10, 46), (x + 20, 32), w=4) for x in np.arange(-80, 60, 24)) + many(line((x, 6), (x + 6, -6), (x + 12, 6), w=3.4) for x in np.arange(120, 204, 14)) + ringed(104, 38, 5, 3.6, 6)
    s += put(croc, -180, -440, 1.35) + put(line((-60, -40), (-70, -60), w=5) + line((40, -40), (30, -62), w=5), -180, -400, 1.3) + many(put(fish(k), x, y, 1.0, flip=f) for x, y, k, f in ((40, -330, 0.9, False), (-340, -560, 0.8, True), (-250, -590, 0.8, True), (320, -520, 1.0, False), (400, -560, 0.8, False), (-840, -420, 1.0, False), (880, -480, 0.9, True), (600, -330, 0.7, True), (-60, -640, 0.7, False)))
    ray = soft((0, 40), (-80, 10), (-130, -20), (-60, -40), (0, -50), (60, -40), (130, -20), (80, 10), closed=True, w=5.4) + soft((0, -50), (10, -110), (-6, -170), w=4.4) + ringed(-16, 14, 4, 3.4, 5) + ringed(16, 14, 4, 3.4, 5)
    s += put(ray, 210, -640, 1.0, turn=-0.7) + many(put(soft((-40, 0), (-30, 14), (0, 18), (24, 22), (36, 12), (30, 0), closed=True, w=4.6) + ringed(26, 24, 7, 4, 7) + soft((-20, 16), (-8, 38), (8, 18), w=4) + line((8, 2), (20, -12), w=4), x, y, 1.0, flip=f) for x, y, f in ((-880, bottom(-880) + 6, False), (560, -120, True), (-300, -170, False)))
    s += many(soft((x, bottom(x)), (x - 6, bottom(x) + 40), (x + 2, bottom(x) + 74), w=4.4) for x in np.arange(-900, 940, 58)) + many(ringed(x, bottom(x) - d, r, 4.4, 8, 0.8) for x, d, r in ((-700, 70, 20), (-360, 90, 24), (-20, 80, 18), (300, 100, 26), (620, 70, 20), (860, 110, 22), (-560, 140, 16), (120, 150, 18), (480, 150, 16), (-840, 130, 18)))
    s += ringed(480, 760, 80, 7, 26) + rays(480, 760, 100, 140, 16, 5) + cloud(-300, 800, 1.1) + cloud(-840, 760, 0.8) + many(put(bird(1.0, 1), x, y, 1.2, flip=f) for x, y, f in ((-60, 740, False), (40, 800, False), (-620, 800, True), (780, 760, True))) + gull(-240, 120, 1.2) + gull(480, 180, 1.0, True)
    return tall(s, 4)


def canyon():
    """A canyon with a town half way up it, a river at the bottom, and a coyote who has come out to sing."""
    h = span(4) / 2
    left = [(-h, 520), (-430, 520), (-420, 380), (-520, 372), (-510, 140), (-400, 130), (-390, -60), (-560, -70), (-540, -330), (-330, -340), (-300, -560), (-260, -700)]
    right = [(h, 460), (520, 460), (500, 330), (390, 322), (400, 90), (560, 82), (540, -120), (420, -130), (400, -380), (300, -392), (290, -560), (240, -700)]
    s = line(*left, w=8) + line(*right, w=8) + many(line(*[(a + (b - a) * q, y + 9 * math.sin(12 * q + y)) for q in np.linspace(0, 1, 9)], w=4) for a, b, y in ((-h, -450, 440), (-h, -560, 300), (-h, -540, 210), (-h, -430, 60), (-h, -620, -130), (-h, -600, -420), (-h, -360, -500), (h, 540, 390), (h, 440, 250), (h, 450, 160), (h, 600, 0), (h, 480, -230), (h, 460, -320), (h, 340, -470)))
    s += many(waves(-250 + d, 230 - d, -700 - 46 * i, 9, 4 - 0.4 * i, 5.4, 25) for i, d in enumerate((0, -20, -50, -80))) + soft((-260, -700), (-400, -800), (-560, -900), w=7) + soft((240, -700), (380, -800), (520, -900), w=7)
    boat = soft((-130, 34), (-90, 0), (90, 0), (130, 34), (0, 24), closed=True, w=6) + many(put(man(0, ((16, 50), (34, 40)))[:2], x, 6, 1.0) + line((x + 24, 44), (x + 44, -26), w=4.6) for x in (-60, 0, 56))
    s += put(boat, -10, -720, 1.0, turn=0.10)
    # the town on its ledge
    def house(x, y, w_, t, door=True): return box(x, y, x + w_, y + t, 6) + many(line((x + 16 + 26 * i, y + t - 14), (x + 16 + 26 * i, y + t + 10), w=4.4) for i in range(int((w_ - 20) // 26))) + (box(x + 0.5 * w_ - 16, y, x + 0.5 * w_ + 16, y + 60, 5) if door else box(x + 0.5 * w_ - 12, y + 0.4 * t, x + 0.5 * w_ + 12, y + 0.4 * t + 26, 4.6))
    s += house(-900, -66, 150, 120) + house(-750, -66, 130, 170) + house(-870, 54, 110, 90, False) + house(-740, 104, 100, 80, False) + many(line((x, -66), (x + 30, y), w=5) + line((x + 26, -66), (x + 56, y), w=5) + many(line((x + 30 * q, -66 + (y + 66) * q), (x + 26 + 30 * q, -66 + (y + 66) * q), w=3.6) for q in np.linspace(0.12, 0.92, 7)) for x, y in ((-615, 140),)) + soft((-h, 270), (-760, 250), (-600, 190), (-545, 60), w=5)
    s += house(620, 86, 130, 110) + house(760, 86, 150, 160) + house(640, 196, 90, 80, False) + many(put(man(q, a, t), x, y, 1.15, flip=f) for x, y, q, a, t, f in ((-580, -66, 0.4, ((14, 50), (30, 50)), None, False), (-840, 144, 0, ((14, 60), (26, 80)), None, False), (590, 86, 0.6, ((14, 40), (26, 30)), None, True), (690, 276, 0, ((16, 60), (34, 66)), None, True), (450, 330, 0.8, ((14, 60), (30, 56)), "tall", False), (-470, 380, 0.4, ((14, 50), (28, 60)), None, True), (460, -126, 0, ((14, 60), (24, 84)), None, True)))
    # the bridge
    sag = lambda x: 226 + 0.00032 * x * x - 40; xs = np.linspace(-505, 396, 21)
    s += line(*[(x, sag(x)) for x in xs], w=6) + line(*[(x, sag(x) + 70) for x in xs], w=5) + many(line((x, sag(x)), (x, sag(x) + 70), w=3.6) for x in xs[1:-1]) + put(horse(0, True), -120, sag(-120) + 2, 0.95) + put(man(0.6, ((14, 50), (30, 60))), 30, sag(30) + 2, 1.15, flip=True) + put(man(0.3, ((-14, 60), (-24, 40))), 160, sag(160) + 4, 1.1, flip=True)
    # who is up on the rim
    howl = soft((-50, 0), (-60, 50), (-34, 90), (0, 110), (18, 150), (30, 196), (40, 160), (34, 120), (26, 70), (30, 0), closed=True, w=5.4) + line((0, 112), (-16, 134), (10, 134), w=4.4) + soft((-50, 6), (-90, 4), (-110, 30), w=5)
    s += put(howl, -520, 526, 1.1) + ringed(-40, 730, 130, 8, 34) + many(ringed(-40 + x, 730 + y, r, 4.6, 10) for x, y, r in ((-46, 36, 26), (40, -30, 34), (30, 60, 16), (-30, -56, 14))) + cactus(-760, 520, 1.3) + cactus(-650, 520, 0.7) + cactus(700, 460, 1.5) + cactus(840, 460, 0.9) + cactus(480, -388 + 8, 0.9)
    eagle = soft((-150, 30), (-90, 50), (-24, 14), (0, 30), (24, 14), (90, 50), (150, 30), (80, 14), (26, -14), (0, -40), (-26, -14), (-80, 14), closed=True, w=5.4) + many(line((e * 150, 30), (e * (168 + 3 * i), 12 + 14 * i), w=4) for e in (-1, 1) for i in range(3)) + line((0, 30), (8, 44), (16, 34), w=4)
    s += put(eagle, 60, 480, 1.0, turn=0.2) + put(eagle, -150, -160, 1.0, turn=-0.2) + put(eagle, 180, -300, 0.7, turn=0.25) + many(rays(x, y, 0, 14, 5, 3.6) for x, y in ((-300, 860), (240, 880), (420, 700), (560, 860), (-560, 840), (-860, 860), (860, 760), (260, 620), (-260, 580)))
    s += put(tortoise(), 460, -378, 0.6) + put(rabbit(), -460, -336, 1.0) + many(ringed(x, y, r, 4.6, 9, 0.8) for x, y, r in ((-420, -540, 30), (-520, -620, 24), (420, -560, 30), (560, -640, 26), (-740, -620, 30), (760, -560, 26), (-660, -800, 24), (700, -780, 30))) + soft((-860, -330), (-800, -250), (-700, -240), (-640, -330), w=6) + put(lion(False), -750, -330, 0.9) + soft((880, -420), (840, -330), (700, -330), (660, -420), w=6) + many(ringed(730 + 40 * i, -390, 5, 4, 5) for i in range(3))
    return tall(s, 4)


def terminus():
    """A railway terminus, with the trains that go somewhere and, underneath, the ones that go round."""
    h = span(4) / 2; g = -250
    arch = lambda cx, r, y, w: soft(*[(cx + r * math.cos(a), y + 0.86 * r * math.sin(a)) for a in np.linspace(0, math.pi, 13)], w=w, n=2)
    s = many(arch(c, 460, 160, 8) + arch(c, 420, 160, 5) + many(line((c + 420 * math.cos(a), 160 + 0.86 * 420 * math.sin(a)), (c + 460 * math.cos(a + 0.05), 160 + 0.86 * 460 * math.sin(a + 0.05)), w=4) for a in np.linspace(0.05, math.pi - 0.1, 19)) + many(line((c + 420 * math.cos(a), 160 + 0.86 * 420 * math.sin(a)), (c, 160), w=4) for a in np.linspace(0.3, math.pi - 0.3, 7)) + line((c - 420, 160), (c + 420, 160), w=5) for c in (-471, 471))
    s += many(line((x - 16, g), (x - 16, 160), w=6) + line((x + 16, g), (x + 16, 160), w=6) + many(ringed(x, y, 14, 4, 8) for y in (130, 96)) for x in (-h + 20, 0, h - 20)) + line((-h, g), (h, g), w=7) + line((-h, g - 60), (h, g - 60), w=5)
    engine = box(-150, 70, 60, 170, 6) + soft((60, 70), (90, 90), (92, 150), (60, 170), w=6) + box(-240, 60, -150, 230, 6) + box(-220, 150, -170, 210, 5) + line((-250, 232), (-140, 232), w=6) + shape((20, 170), (10, 230), (50, 230), (40, 170), w=6) + soft((-70, 170), (-64, 200), (-40, 200), (-34, 170), w=5) + line((-240, 50), (90, 50), w=6) + many(wheel(x, 34, 34, 4, 5) for x in (-190, -110, -30)) + wheel(56, 20, 20, 3, 5) + line((-190, 34), (-30, 34), w=6) + shape((92, 60), (130, 6), (92, 6), w=5) + many(line((x, 74), (x, 166), w=3.6) for x in (-100, -50, 0))
    coach = box(-150, 50, 150, 190, 6) + line((-160, 200), (160, 200), w=5) + many(box(-134 + 56 * i, 110, -92 + 56 * i, 170, 4.6) + (ringed(-113 + 56 * i, 132, 11, 4, 8) if i % 2 == 0 else []) for i in range(5)) + many(wheel(x, 24, 24, 3, 5) for x in (-100, -46, 46, 100)) + line((-150, 90), (150, 90), w=3.6)
    s += put(engine, -330, g, 1.05) + put(coach, -760, g, 1.05) + many(soft((-300 + 40 * i, 20 + 60 * i), (-330 + 40 * i, 60 + 64 * i), (-280 + 40 * i, 96 + 64 * i), (-236 + 40 * i, 60 + 62 * i), closed=True, w=5) for i in range(3)) + put(coach, 760, g, 1.05) + put(coach, 420, g, 1.05)
    crowd = ((-160, 0.6, ((14, 50), (30, 60)), "tall", False), (90, 0.8, ((14, 40), (26, 26)), None, False), (160, 0.2, ((16, 60), (34, 84)), None, True), (220, 0.6, ((14, 50), (28, 50)), None, False))
    s += many(put(man(q, a, t), x, g, 1.35, flip=f) for x, q, a, t, f in crowd) + box(104, g, 150, g + 34, 4.6) + line((116, g + 34), (116, g + 46), (138, g + 46), (138, g + 34), w=3.6)
    # the clock, and the board that says it is late
    s += line((0, 160), (0, 260), w=6) + ringed(0, 330, 74, 8, 26) + ringed(0, 330, 58, 4, 22) + rays(0, 330, 46, 56, 12, 4) + line((0, 330), (0, 372), w=6) + line((0, 330), (-30, 316), w=6) + box(-690, 200, -250, 360, 6) + many(line((-670, 330 - 34 * i), (-670 + L, 330 - 34 * i), w=5) + line((-380, 330 - 34 * i), (-380 + M_, 330 - 34 * i), w=5) for i, (L, M_) in enumerate(((160, 60), (220, 100), (120, 60), (190, 100)))) + many(put(bird(0.9), x, y, 0.9, flip=f) for x, y, f in ((300, 164, False), (370, 164, True), (560, 164, False)))
    # outside, over the roof
    s += shape((-150, 560), (0, 700), (150, 560), w=7) + line((-120, 500), (-120, 560), w=5) + line((120, 500), (120, 560), w=5) + box(-60, 700, 60, 830, 6) + shape((-76, 830), (0, 930), (76, 830), w=6) + ringed(0, 766, 34, 5, 14) + line((0, 766), (0, 790), w=4) + line((0, 766), (16, 760), w=4) + many(put(bird(1.0, 1), x, y, 1.1, flip=f) for x, y, f in ((-300, 700, False), (-380, 760, False), (300, 740, True), (420, 690, True), (520, 780, True))) + cloud(-640, 730, 1.0) + cloud(700, 760, 0.9) + many(line((x, 552), (x, 620), w=5) + shape((x, 620), (x + 60, 604), (x, 588), w=4.6) for x in (-471, 471))
    # down the stairs
    s += many(line((-60 + 26 * i, g - 60 - 26 * i), (-34 + 26 * i, g - 60 - 26 * i), (-34 + 26 * i, g - 86 - 26 * i), w=5) for i in range(10)) + line((-90, g - 60), (190, g - 340), w=5) + many(put(man(0.5, ((14, 50), (26, 44))), x, y, 1.05) for x, y in ((0, g - 110), (110, g - 216))) + line((-h, -590), (h, -590), w=6)
    y = -880
    s += line((-h, y), (h, y), w=7) + soft((-840, y), (-840, y + 150), (-700, y + 230), (180, y + 230), (320, y + 150), (320, y), w=7)
    tube_ = soft((-160, 20), (-166, 90), (-140, 140), (140, 140), (166, 90), (160, 20), closed=True, w=6) + many(box(-130 + 66 * i, 70, -88 + 66 * i, 118, 4.6) + ringed(-109 + 66 * i, 84, 11, 4, 8) for i in range(4)) + many(wheel(x, 14, 14, 2, 4.4) for x in (-110, -70, 70, 110)) + line((-160, 50), (160, 50), w=4)
    s += put(tube_, -560, y, 1.2) + put(tube_, -160, y, 1.2)
    s += ringed(180, -700, 40, 7, 16) + box(124, -712, 236, -688, 5) + many(put(man(q, a, t), x, -878, 1.3, flip=f) for x, q, a, t, f in ((90, 0, ((10, 34), (14, 24)), None, True), (170, 0, ((14, 60), (30, 60)), "tall", True), (250, 0.3, ((14, 50), (30, 40)), None, True), (420, 0.9, ((14, 50), (30, 60)), None, True))) + box(520, -878, 640, -640, 6) + box(540, -760, 620, -670, 5) + line((560, -800), (600, -800), w=5) + put(sitting(), 790, -870, 1.2, flip=True) + put(soft((0, 0), (-30, 6), (-40, 40), (-10, 56), (30, 50), (36, 14), closed=True, w=5) + line((30, 50), (84, 86), w=5) + line((26, 38), (76, 78), w=3.4), 740, -826, 1.0) + many(ringed(700 + 40 * i, -650 + 20 * math.sin(3 * i), 8, 4.4, 7) + line((707 + 40 * i, -650 + 20 * math.sin(3 * i)), (708 + 40 * i, -616 + 20 * math.sin(3 * i)), w=4) for i in range(4))
    s += many(ringed(x, y, r, 4.6, 9, 0.8) for x, y, r in ((-760, -420, 26), (-560, -500, 20), (-330, -400, 24), (360, -420, 26), (560, -500, 20), (780, -400, 28), (-880, -520, 18), (880, -510, 18))) + many(put(mouse(), x, -586, 1.0, flip=f) for x, f in ((-640, False), (-560, False), (620, True)))
    return tall(s, 4)


def suit(k=1.0, arms=((26, 60), (46, 74)), step=0.4):
    return put(ringed(2, 92, 24, 5.4, 14) + soft((-12, 98), (4, 104), (18, 96), w=4) + shape((-22, 68), (-26, 26), (24, 26), (24, 68), w=5.4) + box(-42, 34, -26, 78, 5) + line((10, 58), *arms, w=8) + line((-10, 26), (-14 - 10 * step, 2), (-2 - 10 * step, 0), w=8) + line((12, 26), (18 + 10 * step, 2), (32 + 10 * step, 0), w=8) + box(-10, 40, 10, 54, 4), 0, 0, k)


def moonvillage():
    """A village on the moon. The bus is at half past, and half past is on Thursday."""
    h = span(4) / 2; g = lambda x: -330 + 20 * math.sin(0.0133 * x) + 9 * math.sin(0.0333 * x)
    s = line(*[(x, g(x)) for x in np.linspace(-h, h, 61)], w=7)
    dome = lambda x, r: soft(*[(x + r * math.cos(a), g(x) + r * math.sin(a)) for a in np.linspace(0, math.pi, 13)], w=8, n=2) + many(soft(*[(x + r * q * math.cos(a), g(x) + r * math.sin(a)) for a in np.linspace(0.05, math.pi - 0.05, 9)], w=3.6, n=2) for q in (0.36,)) + line((x - r * 0.94, g(x) + 0.34 * r), (x + r * 0.94, g(x) + 0.34 * r), w=4) + many(ringed(x + e * (r + 4), g(x) + 8, 8, 4, 7) for e in (-1, 1))
    s += dome(-480, 290) + dome(330, 230) + dome(760, 130) + many(line((a, g(a) + 74), (b, g(b) + 74), w=6) + line((a, g(a) + 20), (b, g(b) + 20), w=5) for a, b in ((-200, 108), (560, 636)))
    t = lambda x, k: line((x, g(x)), (x, g(x) + 70 * k), w=5) + soft((x - 50 * k, g(x) + 70 * k), (x - 60 * k, g(x) + 130 * k), (x, g(x) + 170 * k), (x + 60 * k, g(x) + 130 * k), (x + 50 * k, g(x) + 70 * k), closed=True, w=5)
    s += t(-600, 1.0) + t(-340, 0.8) + put(sitting() + chair(), -500, g(-500), 1.1) + put(cow(), -430, g(-430) + 102, 0.9) + line((-540, g(-480) + 100), (-300, g(-480) + 100), w=5) + many(line((-660 + 30 * i, g(-480) + 100), (-660 + 30 * i, g(-480) + 130), w=4) + soft((-672 + 30 * i, g(-480) + 130), (-660 + 30 * i, g(-480) + 154), (-648 + 30 * i, g(-480) + 130), w=4) for i in range(4)) + put(man(0.4, ((14, 60), (24, 80))), 270, g(270), 1.3) + put(bed(), 380, g(380), 1.0) + line((230, g(330) + 80), (430, g(330) + 80), w=5) + put(sitting() + chair(), 290, g(330) + 80, 0.9) + put(cat(), 390, g(330) + 80, 0.7) + put(man(0, ((14, 60), (24, 60))), 750, g(750), 1.1)
    s += put(suit(), 20, g(20) + 78, 1.0) + line((66, g(20) + 78), (66, g(20) + 290), w=5) + shape((66, g(20) + 290), (170, g(20) + 266), (66, g(20) + 222), w=5)
    rover = box(-90, 40, 90, 60, 6) + many(wheel(x, 26, 28, 4, 5) for x in (-66, 0, 66)) + line((70, 60), (90, 120), w=5) + soft((60, 130), (90, 116), (124, 140), w=5) + line((-80, 60), (-80, 150), w=5) + soft((-120, 170), (-96, 144), (-60, 150), w=5) + put(suit(0.75), -20, 58)
    s += put(rover, -90, g(-90) + 78, 0.9)
    # up: the earth, a rocket coming in, and what is going past
    s += ringed(-240, 640, 180, 8, 40) + soft((-330, 760), (-270, 700), (-320, 640), (-380, 650), (-400, 700), w=5) + soft((-250, 800), (-200, 740), (-130, 740), (-110, 660), (-170, 620), (-210, 560), (-190, 500), w=5) + soft((-300, 580), (-260, 540), (-280, 480), (-330, 520), closed=True, w=5) + soft((-90, 600), (-80, 560), (-110, 540), w=5)
    rocket = soft((-44, 0), (-56, 90), (-40, 190), (0, 260), (40, 190), (56, 90), (44, 0), closed=True, w=7) + ringed(0, 150, 22, 5.4, 12) + ringed(0, 90, 13, 4.6, 9) + shape((-48, 60), (-100, -30), (-44, 6), w=6) + shape((48, 60), (100, -30), (44, 6), w=6) + many(soft((x, -8), (x + 6, -50), (x - 4, -90 - 20 * (x == 0)), w=5) for x in (-26, 0, 26))
    s += put(rocket, 330, 420, 1.2, turn=-0.12) + put(ringed(0, 0, 30, 5.4, 13) + box(-150, -22, -44, 22, 5) + box(44, -22, 150, 22, 5) + many(line((e * (62 + 22 * i), -22), (e * (62 + 22 * i), 22), w=3.6) for e in (-1, 1) for i in range(4)) + line((0, 30), (0, 60), w=4) + soft((-26, 76), (0, 58), (26, 76), w=5), 720, 560, 1.0, turn=0.3) + soft((-840, 420), (-740, 470), (-560, 460), w=4) + many(line((-840 + 26 * i, 418 + 8 * i), (-900 + 26 * i, 380 + 10 * i), w=4) for i in range(3)) + many(rays(x, y, 0, 15, 5, 3.6) for x, y in ((-820, 640), (-640, 800), (-620, 240), (0, 860), (60, 360), (110, 640), (560, 800), (820, 800), (880, 300), (640, 260), (-20, 180), (-880, 100)))
    # down: the corridors
    s += many(box(a, y, b, y + 150, 6) for a, b, y in ((-860, -560, -590), (-520, -180, -590), (60, 400, -590), (440, 720, -590), (-700, -300, -830), (-260, 160, -830), (200, 620, -830))) + many(line((x, a), (x, b), w=5) + line((x + 40, a), (x + 40, b), w=5) + many(line((x, y), (x + 40, y), w=3.6) for y in np.arange(a + 16, b, 28)) for x, a, b in ((-480, -440, g(-460)), (300, -440, g(320)), (-240, -680, -590), (560, -680, -590)))
    s += put(bed(), -770, -588, 1.2) + put(bed(), -640, -588, 1.2) + put(sitting() + chair(), -430, -588, 1.1) + line((-380, -520), (-240, -520), w=5) + line((-250, -520), (-250, -588), w=5) + many(line((x, -588), (x, -540), w=4) + many(soft((x, -560 + 14 * j), (x + e * 16, -548 + 14 * j), w=3.6) for e in (-1, 1) for j in range(2)) + line((x, -442), (x, -466), w=3.6) for x in np.arange(100, 390, 44)) + many(ringed(490 + 60 * i, -530, 26, 5, 12) + line((490 + 60 * i, -504), (490 + 60 * i, -444), w=4) for i in range(4)) + many(put(suit(0.9, step=0.2), x, -828, 1.0) for x in (-640, -540, -440)) + put(cog(0, 0, 44, 10), -160, -750, 1.0) + put(cog(0, 0, 30, 8, 0.2), -78, -720, 1.0) + put(man(0, ((14, 50), (34, 56))), 60, -828, 1.3, flip=True) + put(pig(), 300, -828, 1.0) + many(put(hen(), x, -828, 0.9, flip=f) for x, f in ((420, False), (500, True), (570, False)))
    s += many(soft((x - r, y), (x - 0.4 * r, y - 0.35 * r), (x + 0.4 * r, y - 0.35 * r), (x + r, y), w=5) for x, y, r in ((840, -500, 50), (-860, -720, 40), (780, -780, 50), (0, -520, 40))) + many(ringed(x, y, r, 4.4, 8, 0.8) for x, y, r in ((820, -640, 24), (-820, -860, 26), (-60, -640, 20), (720, -900, 18), (900, -860, 22)))
    return tall(s, 4)


def flask(kind, k=1.0, full=0.4):
    """0 a cone, 1 a round one, 2 a tube, 3 a beaker."""
    if kind == 0:
        e = 46 - 34 * full * 1.0
        return put(line((-12, 104), (-10, 104), (-10, 70), (-46, 0), (46, 0), (10, 70), (10, 104), (12, 104), w=5) + line((-e, 70 * full), (e, 70 * full), w=4), 0, 0, k)
    if kind == 1:
        return put(line((-12, 124), (-10, 78), w=5) + line((12, 124), (10, 78), w=5) + soft(*[(42 * math.sin(a), 40 - 40 * math.cos(a)) for a in np.linspace(-math.pi + 0.25, math.pi - 0.25, 11)], w=5, n=2) + line((-40, 32), (40, 32), w=4) + many(ringed(x, y, 4, 3.4, 5) for x, y in ((-12, 18), (8, 14), (4, 26))), 0, 0, k)
    if kind == 2:
        return put(soft((-9, 90), (-9, 10), (0, 0), (9, 10), (9, 90), w=4.6) + line((-9, 40), (9, 40), w=3.6), 0, 0, k)
    return put(line((-34, 74), (-28, 68), (-28, 0), (28, 0), (28, 74), w=5) + line((-28, 36), (28, 36), w=4) + many(line((14, 14 * i), (28, 14 * i), w=3.2) for i in (1, 2, 3, 4)), 0, 0, k)


def laboratory():
    """A laboratory, on the day that it worked, which was not the day that they wrote it down."""
    h = span(4) / 2; ys = (-880, -520, -160, 200, 540)
    s = many(line((-h + 16, y), (h - 16, y), w=7) for y in ys) + line((-h + 16, -880), (-h + 16, 640), w=8) + line((h - 16, -880), (h - 16, 640), w=8) + shape((-h + 16, 640), (-600, 830), (600, 830), (h - 16, 640), w=8)
    bench = lambda x0, x1, y: line((x0, y + 110), (x1, y + 110), w=6) + many(line((x, y), (x, y + 110), w=5) for x in (x0 + 14, x1 - 14))
    # the bottom floor: the big still
    s += put(flask(1, 2.0), -640, -878) + soft((-640, -650), (-630, -590), (-560, -580), (-480, -640), w=6) + soft(*[(-480 + 40 * math.cos(q) + 7 * q, -640 - 9 * q) for q in np.linspace(math.pi / 2, 8.5 * math.pi, 44)], w=4.4, n=1) + line((-290, -858), (-250, -870), w=5) + put(flask(3, 1.2), -230, -878) + put(man(0, ((14, 60), (34, 70))), -110, -878, 2.0, flip=True)
    s += many(cog(x, y, r, n, t) for x, y, r, n, t in ((90, -770, 70, 14, 0), (206, -770, 42, 9, 0.2), (150, -650, 52, 11, 0.1))) + line((90, -770), (90, -878), w=6) + box(300, -878, 560, -600, 7) + many(ringed(340 + 60 * i, -650, 20, 5, 11) + line((340 + 60 * i, -650), (340 + 60 * i + 13 * math.cos(1.2 * i), -650 + 13 * math.sin(1.2 * i)), w=4) for i in range(4)) + many(line((330 + 40 * i, -700), (330 + 40 * i, -740), w=5) + ringed(330 + 40 * i, -700 - 40 * (i % 2), 7, 4.4, 6) for i in range(6)) + line((320, -790), (380, -790), (390, -760), (410, -830), (426, -790), (540, -790), w=5) + put(man(0.2, ((16, 60), (36, 66))), 640, -878, 2.0, flip=True) + put(cat(), 830, -878, 1.3, flip=True) + many(put(mouse(), x, -878, 1.0) for x in (200, 262))
    # the first floor: glass
    s += bench(-900, -260, -520) + put(flask(0, 1.1), -840, -410) + put(flask(1, 0.9), -730, -410) + soft((-730, -300), (-720, -270), (-660, -270), (-640, -330), (-620, -340), w=4.6) + put(flask(3, 1.0), -610, -410) + box(-540, -372, -330, -352, 4.6) + many(put(flask(2, 0.9), -520 + 34 * i, -410) for i in range(6)) + put(man(0, ((14, 60), (32, 76))), -170, -518, 1.8, flip=True) + many(line((x, -166), (x, -210), w=4) + shape((x - 40, -240), (x + 40, -240), (x + 16, -210), (x - 16, -210), w=5) for x in (-700, -400, 480))
    micro = line((-50, 0), (50, 0), w=7) + soft((30, 0), (54, 50), (30, 110), w=7) + shape((-20, 60), (30, 150), (44, 142), (-6, 52), w=5) + line((36, 146), (48, 168), w=7) + line((-40, 30), (24, 30), w=5) + ringed(48, 54, 10, 4.4, 8)
    s += bench(40, 860, -520) + put(micro, 180, -410, 1.2) + put(sitting() + chair(), 350, -518, 1.8, flip=True) + soft((470, -410), (460, -330), (510, -290), (560, -330), (550, -410), closed=True, w=5) + put(soft((0, 0), (-16, 20), (0, 46), (16, 20), closed=True, w=4) + many(soft((0, 40), (e * 24, 62), (e * 20, 84), w=3.8) for e in (-1, 1)), 510, -390, 0.9) + many(put(flask(k, 0.9), x, -410) for k, x in ((0, 640), (3, 730), (1, 810)))
    # the second: electricity
    for x in (-660, -260):
        s += line((x - 26, -158), (x - 18, 50), w=5) + line((x + 26, -158), (x + 18, 50), w=5) + many(ringed(x, -130 + 26 * i, 32, 4.4, 10, 0.3) for i in range(7)) + ringed(x, 90, 44, 7, 18)
    s += line((-616, 90), (-560, 120), (-530, 70), (-480, 116), (-440, 66), (-390, 110), (-360, 76), (-304, 92), w=6) + line((-560, 120), (-540, 160), w=4) + line((-440, 66), (-420, 24), w=4) + put(man(0, ((14, 74), (30, 98))), -470, -158, 1.7) + put(man(0.3, ((14, 40), (6, 60))), -40, -158, 1.7, flip=True)
    s += box(100, -100, 420, 130, 7) + box(130, -30, 390, 110, 5) + line((140, 40), (190, 40), (210, 90), (240, -10), (262, 70), (280, 40), (380, 40), w=5) + many(ringed(150 + 56 * i, -64, 14, 4.6, 9) for i in range(5)) + many(line((x, -158), (x, -100), w=6) for x in (120, 400)) + put(sitting() + chair(), 520, -158, 1.7, flip=True)
    robot = box(-50, 60, 50, 170, 6) + box(-34, 180, 34, 240, 6) + ringed(-14, 214, 9, 4.4, 8) + ringed(14, 214, 9, 4.4, 8) + line((0, 240), (0, 268), w=4) + ringed(0, 276, 8, 4.4, 7) + line((-22, 60), (-22, 0), (-40, 0), w=7) + line((22, 60), (22, 0), (40, 0), w=7) + line((50, 150), (90, 120), (84, 80), w=7) + line((-50, 150), (-92, 170), (-96, 214), w=7) + many(ringed(-24 + 24 * i, 100, 6, 4, 6) for i in range(3))
    s += put(robot, 740, -158, 1.15)
    # the third: the board, and who worked it out
    s += box(-560, 270, 60, 500, 7) + many(soft(*[(-530 + d + 16 * i, 460 - 46 * j + 12 * math.sin(2.3 * i + j)) for i in range(n)], w=4.4, n=2) for j, d, n in ((0, 0, 12), (0, 230, 9), (1, 0, 20), (2, 40, 14), (3, 0, 8), (3, 180, 14))) + ringed(-60, 350, 34, 4.6, 14) + line((-94, 350), (-26, 350), w=4) + put(man(0, ((16, 70), (36, 96))), 130, 202, 2.2, flip=True) + many(box(-880, 210 + 80 * i, -640, 280 + 80 * i, 5) + many(line((-868 + 22 * j, 214 + 80 * i), (-868 + 22 * j + 4 * math.sin(j), 262 + 80 * i + 8 * math.sin(2 * j + i)), w=4.4) for j in range(10)) for i in range(4))
    s += bench(280, 880, 200) + many(put(flask(k, 0.95), x, 310) for k, x in ((3, 340), (0, 450), (2, 520), (2, 550), (1, 640))) + many(soft((450 + d, 420), (460 + d, 460), (440 + d, 500), w=4) for d in (-14, 14)) + put(ringed(0, 60, 44, 5.4, 16) + many(line((44 * math.cos(a), 60 + 44 * math.sin(a)), (-44 * math.cos(a), 60 - 44 * math.sin(a)), w=3.4) for a in (0.4, 1.4)) + line((-30, 0), (0, 16), (30, 0), w=5), 780, 312, 1.1)
    # the roof
    s += soft((-160, 832), (-120, 900), (0, 930), (120, 900), (160, 832), w=7) + line((-20, 900), (-70, 980), w=8) + line((30, 900), (-20, 985), w=8) + many(line((x, 830), (x, 900), w=5) + many(soft((x - 10, 910 + 26 * i), (x + 12, 922 + 26 * i), (x - 6, 936 + 26 * i), w=4) for i in range(2)) for x in (-440, -380)) + line((420, 830), (420, 940), w=5) + many(line((420 - w, y), (420 + w, y), w=4) for y, w in ((930, 40), (905, 56))) + many(box(x - 60, 680, x + 60, 790, 5) + line((x, 680), (x, 790), w=3.6) for x in (-400, -200, 0, 200, 400)) + many(line((x, 540), (x, 575), w=4) + ringed(x, 600, 24, 5, 12) + line((x - 8, 590), (x, 606), (x + 8, 590), w=3.4) for x in (-700, 700))
    return tall(s, 4)


WHEREABOUTS = {"School": school, "Barn": barn, "Funfair": funfair, "Plains": plains, "Attic": attic, "Mangrove": mangrove, "Canyon": canyon, "Terminus": terminus, "Moonvillage": moonvillage, "Laboratory": laboratory}
