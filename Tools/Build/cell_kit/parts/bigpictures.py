"""Ten more tall pictures (see murals.py and farafield.py): a great bridge, an oil rig, a giant's kitchen, a cathedral going up, an arena with the lifts
under it, a temple in the jungle, the allotments, a scrapyard, a morning of balloons and a music festival in the mud."""
from __future__ import annotations

import math

import numpy as np

from .crosssections import goose, heron, many, rays
from .cutaways import cog
from .daysout import barrel, car
from .excursions import OUT, UP, folk, table, tree
from .farafield import crocodile, hatter, panes
from .friezes import TAU, bird, elephant, horse, line, lion, man, put, ringed, shape, soft, span, wheel
from .insides import deer, owl, rabbit
from .murals import cloud, fish, tall, waves
from .outsides import bed, gull, star
from .premises import lamp, rungs
from .storeys import box, chair, sitting
from .whereabouts import cat, cow, hen, mouse, pig

HAUL = ((20, 58), (42, 66))                                             # both hands on something in front


def sunny(x, y, r):
    return ringed(x, y, r, 7, 26) + rays(x, y, r + 26, r + 70, 16, 5)


def dog(k=1.0):
    """Standing, facing right, a hundred long."""
    return put(line((-34, 0), (-34, 30), w=5) + line((26, 0), (26, 30), w=5) + soft((-44, 34), (0, 30), (34, 30), (40, 50), (0, 52), (-44, 50), closed=True, w=5) + soft((36, 46), (44, 70), (70, 66), (74, 54), (48, 48), w=5) + soft((46, 68), (36, 54), (40, 46), w=4.4) + soft((-44, 46), (-60, 62), (-58, 78), w=5), 0, 0, k)


def lorry(k=1.0):
    return put(box(-120, 34, 30, 110, 5.4) + shape((38, 34), (38, 100), (76, 100), (96, 66), (96, 34), w=5.4) + box(50, 66, 78, 90, 4) + many(ringed(x, 20, 20, 5.4, 11) for x in (-86, -36, 66)), 0, 0, k)


def highbridge():
    """The great bridge. By the time they have painted to one end it is time to go back and start again."""
    h = span(4) / 2; d = -60; s = []; T = (-471, 471)
    # two towers and the rope between them, which goes round for ever
    for x in T:
        s += line((x - 62, -620), (x - 44, 700), w=8) + line((x + 62, -620), (x + 44, 700), w=8) + box(x - 60, 700, x + 60, 740, 6) + ringed(x, 772, 16, 5, 9) + rays(x, 772, 24, 50, 8, 4)
        for y0, y1 in ((60, 250), (250, 430), (430, 600)):
            s += line((x - 52, y0), (x + 52, y0), w=6) + line((x - 50, y0), (x + 48, y1), w=4.4) + line((x + 50, y0), (x - 48, y1), w=4.4)
        s += soft((x - 46, 600), (x, 670), (x + 46, 600), w=6) + many(line((x - 60, y), (x + 60, y), w=4.4) for y in (-200, -300))
    xs = np.linspace(-h, h, 49)
    f = lambda x: 90 + 610 * (1 - abs(math.sin(math.pi * (x - 471) / 942))) ** 1.35
    s += line(*[(x, f(x)) for x in xs], w=8) + line(*[(x, f(x) + 16) for x in xs], w=4) + many(line((x, f(x)), (x, d + 30), w=3.4) for x in np.arange(-h + 24, h, 47.1) if min(abs(x - t) for t in T) > 50)
    # the road, what is stuck on it, and the railway underneath
    s += line((-h, d + 30), (h, d + 30), w=6) + line((-h, d), (h, d), w=7) + many(line((x, d + 30), (x, d + 62), w=3.4) for x in np.arange(-h + 12, h, 47.1)) + line((-h, d + 62), (h, d + 62), w=3.6)
    s += many(put(car(k % 2), x, d + 33, 0.62, flip=k % 3 == 1) for k, x in enumerate((-850, -690, -340, -190, 150, 610, 860))) + put(lorry(), -20, d + 33, 0.85) + put(box(-110, 30, 110, 150, 5.4) + line((-110, 92), (110, 92), w=4) + many(box(-96 + 40 * i, y, -66 + 40 * i, y + 34, 3.6) for i in range(5) for y in (50, 104)) + ringed(-66, 20, 20, 5, 10) + ringed(66, 20, 20, 5, 10), 330, d + 33, 0.9) + folk(d + 32, 0.9, (-590, 0.4, OUT), (745, 0.1, UP), (-560, 0.3, OUT, None, True))
    s += line((-h, d - 130), (h, d - 130), w=6.4) + many(line((x, d), (x + 47.1, d - 130), (x + 94.2, d), w=4.4) for x in np.arange(-h, h - 1, 94.2))
    s += many(put(box(-78, 14, 78, 78, 5) + many(box(-64 + 34 * i, 38, -40 + 34 * i, 64, 3.6) for i in range(4)) + ringed(-46, 10, 10, 4, 7) + ringed(46, 10, 10, 4, 7), x, d - 128, 1.0) for x in (-150, 14, 178)) + put(shape((-70, 14), (-70, 60), (-30, 60), (-30, 86), (0, 86), (0, 56), (60, 56), (78, 14), w=5) + many(ringed(q, 10, 11, 4, 8) for q in (-46, 0, 44)) + soft((46, 56), (44, 84), (60, 86), (58, 56), w=4), 342, d - 128, 1.0)
    # the painters, in their cradles, and the one who has stopped for lunch on the rope
    for x, y, k in ((-471, 300, 1), (471, 500, 0), (-250, -240, 1), (260, 330, 0)):
        s += line((x - 74, y), (x + 74, y), w=6) + line((x - 74, y), (x - 74, y + 80), w=3.4) + line((x + 74, y), (x + 74, y + 80), w=3.4) + line((x - 74, y + 40), (x + 74, y + 40), w=3.4) + put(man(0.1, UP, "cap"), x - 24, y + 3, 1.15, flip=k == 1) + shape((x + 28, y + 30), (x + 54, y + 30), (x + 50, y + 4), (x + 32, y + 4), w=4.4) + line((x - 74, y + 80), (x - 40, y + 190), w=3) + line((x + 74, y + 80), (x + 40, y + 190), w=3)
    s += put(sitting(), 60, f(60) - 20, 1.1) + many(gull(x, y, k) for x, y, k in ((-720, 560, 1.1), (-640, 620, 0.8), (-160, 520, 1.2), (160, 600, 1.0), (720, 420, 1.2), (0, 830, 1.0), (240, 860, 0.8))) + sunny(0, 640, 60) + cloud(-740, 820, 1.2) + cloud(760, 850, 1.0) + cloud(-230, 780, 0.8)
    # the water: a liner that will just go under, a tug, a rowing boat, a whale
    w0 = -520; s += waves(-h, h, w0, 8, 12, 6) + shape((-340, w0 + 74), (-296, w0 + 6), (240, w0 + 6), (300, w0 + 84), w=6.4) + box(-250, w0 + 78, 190, w0 + 120, 5) + box(-210, w0 + 120, 140, w0 + 156, 5) + many(shape((x, w0 + 156), (x - 8, w0 + 214), (x + 34, w0 + 214), (x + 42, w0 + 156), w=5) + line((x - 6, w0 + 196), (x + 37, w0 + 196), w=4) for x in (-130, -30, 70)) + many(ringed(x, w0 + 42, 9, 3.6, 7) for x in range(-270, 250, 44)) + many(box(x, w0 + 90, x + 18, w0 + 108, 3.4) for x in range(-236, 170, 36))
    s += put(shape((-80, 40), (-66, 0), (66, 0), (90, 48), w=5.6) + box(-30, 42, 20, 90, 5) + line((-6, 90), (-6, 130), (10, 130), (10, 90), w=5) + many(ringed(10 - 26 * i, 150 + 16 * i, 12 + 4 * i, 4, 9) for i in range(3)), 700, w0 + 2, 1.1) + put(shape((-70, 26), (-50, 0), (50, 0), (72, 28), w=5) + put(sitting(), -10, -8, 0.9) + line((26, 44), (70, -14), w=4), -740, w0 + 2, 1.1)
    # and all the way down: the piers go on, a diver looking at the bolts, wrecks, a cable, the thing that lives by the pier
    b = -900; s += soft((-h, b), (-600, b + 14), (-200, b - 10), (200, b + 16), (640, b - 8), (h, b), w=7) + many(line((x - 62, -620), (x - 96, b + 4), w=7) + line((x + 62, -620), (x + 96, b + 4), w=7) + many(line((x - 66 - q * 0.11, -620 - q), (x + 66 + q * 0.11, -620 - q), w=4) for q in (0, 70, 140, 210)) for x in T)
    s += ringed(-250, -720, 24, 5.4, 11) + ringed(-242, -720, 10, 4, 7) + soft((-250, -744), (-286, -770), (-280, -830), (-222, -830), (-216, -770), (-250, -744), w=5.4) + line((-216, -770), (-180, -748), (-150, -752), w=5.4) + line((-268, -830), (-272, -890), (-250, -890), w=5.4) + line((-234, -830), (-230, -890), (-208, -890), w=5.4) + soft((-256, -698), (-230, -620), (-262, -560), (-250, w0), w=4) + many(ringed(-280 - 6 * i, -690 + 34 * i, 6 + i, 3.6, 6) for i in range(4))
    s += put(soft((-150, 10), (-100, 60), (0, 74), (100, 40), (150, 6), (80, -24), (-60, -26), closed=True, w=6) + soft((-146, 12), (-200, 44), (-190, 8), (-204, -26), (-146, 4), w=5) + ringed(108, 16, 5, 4, 7) + line((70, -14), (140, -2), w=3.6), 60, -690, 1.1) + many(put(fish(), x, y, 0.7, flip=q) for x, y, q in ((-700, -700, 0), (-640, -760, 0), (250, -800, 1), (680, -700, 1), (740, -790, 1), (-60, -830, 0)))
    s += many(soft((471 + 40 * math.cos(a), b + 46 + 30 * math.sin(a)), (471 + 130 * math.cos(a), b + 60 + 90 * math.sin(a)), (471 + 190 * math.cos(a + 0.35), b + 50 + 110 * math.sin(a + 0.35)), w=5.4) for a in (0.0, 0.6, 1.2, 1.9, 2.5, 3.1)) + ringed(471, b + 66, 46, 6, 14, 1.15) + ringed(455, b + 74, 8, 4, 7) + ringed(489, b + 74, 8, 4, 7) + put(car(), -760, b + 8, 0.7, turn=0.3)
    return tall(s, 4)


def drillrig():
    """Nine weeks on, three weeks off. The cook is the only one everybody is afraid of."""
    h = span(4) / 2; d = 0; w0 = -330
    s = line((-640, d), (640, d), w=8) + line((-640, d - 50), (640, d - 50), w=7) + many(line((x, d), (x + 64, d - 50), w=4) + line((x + 64, d - 50), (x + 128, d), w=4) for x in range(-640, 640, 128))
    # the derrick, and the man half way up it
    s += line((-150, d), (-40, 720), w=7) + line((150, d), (40, 720), w=7) + many(line((-150 + 110 * i / 6, d + 120 * i), (150 - 110 * i / 6, d + 120 * i), w=5) + line((-150 + 110 * i / 6, d + 120 * i), (150 - 110 * (i + 1) / 6, d + 120 * (i + 1)), w=4) + line((150 - 110 * i / 6, d + 120 * i), (-150 + 110 * (i + 1) / 6, d + 120 * (i + 1)), w=4) for i in range(6)) + box(-60, 720, 60, 752, 5.4) + line((0, 752), (0, 840), w=5) + ringed(0, 850, 10, 4.6, 8) + line((0, 720), (0, 250), w=5) + shape((-24, 250), (24, 250), (16, 200), (-16, 200), w=5) + line((0, 200), (0, d), w=6)
    s += put(man(0.6, UP, "cap"), -118, 364, 1.25) + put(man(0.4, UP, "cap"), 60, d + 3, 1.4, flip=True) + put(man(0.4, HAUL, "cap"), -66, d + 3, 1.4)
    # the living quarters, four floors of it
    s += box(-620, d, -230, 420, 7) + many(line((-620, y), (-230, y), w=5.4) for y in (105, 210, 315)) + line((-425, d), (-425, 420), w=5) + put(bed(), -530, 318, 1.0) + put(bed(), -330, 318, 1.0) + table(-530, 212, 110, 44) + put(sitting(), -600, 212, 0.9) + put(sitting(), -460, 212, 0.9, flip=True) + box(-380, 236, -290, 300, 4.6) + put(sitting(), -260, 212, 0.9, flip=True)
    s += put(man(0.1, UP, "cook"), -560, 107, 1.05) + table(-480, 107, 90, 42) + soft((-506, 150), (-506, 176), (-456, 176), (-456, 150), w=5) + many(soft((-496 + 16 * i, 180), (-490 + 16 * i, 190), (-498 + 16 * i, 200), w=3.4) for i in range(3)) + folk(107, 1.0, (-380, 0.2, OUT), (-330, 0.2, OUT, "cap"), (-280, 0.2, OUT)) + panes(-600, 30, -540, 80, 2, 1) + box(-500, d, -450, 84, 5) + many(cog(x, y, 26, 10) for x, y in ((-380, 44), (-326, 52))) + ringed(-268, 46, 24, 5, 11)
    # the helipad on top, with one coming down on it; the crane; the flare
    s += line((-660, 440), (-200, 440), w=7) + line((-620, 420), (-660, 440), w=5) + line((-230, 420), (-200, 440), w=5) + put(soft((-70, 30), (-40, 66), (20, 70), (60, 44), (60, 16), (0, 6), (-60, 14), closed=True, w=5.6) + line((-66, 34), (-170, 56), (-182, 84), w=5.4) + ringed(-176, 62, 18, 4, 9) + line((0, 70), (0, 92), w=5) + line((-130, 94), (130, 90), w=5) + soft((20, 66), (26, 34), (60, 34), w=4) + line((-40, -8), (50, -8), w=5) + line((-20, 8), (-24, -8), w=4) + line((30, 8), (34, -8), w=4), -420, 540, 1.3) + folk(442, 1.0, (-610, 0.1, UP), (-250, 0.1, UP, "cap", True))
    s += line((330, d), (330, 230), w=7) + line((370, d), (370, 230), w=7) + box(300, 230, 400, 300, 5.4) + put(man(0.1, OUT), 340, 232, 0.7) + line((390, 290), (780, 560), w=6) + line((390, 250), (780, 540), w=6) + many(line((390 + 65 * i, 250 + 48 * i), (422 + 65 * i, 312 + 45 * i), (455 + 65 * i, 298 + 48 * i), w=3.6) for i in range(6)) + line((778, 550), (778, 60), w=4) + box(730, -30, 826, 60, 5) + line((730, -30), (826, 60), w=3.6) + line((730, 60), (826, -30), w=3.6)
    s += line((640, d), (900, 220), w=6) + line((640, d - 50), (910, 200), w=5) + many(line((680 + 52 * i, d + 34 + 44 * i), (706 + 52 * i, d + 6 + 46 * i), w=3.4) for i in range(5)) + soft((905, 212), (870, 290), (905, 350), (890, 430), (935, 360), (930, 290), (912, 212), w=6) + soft((906, 230), (896, 290), (914, 330), (918, 270), w=4) + many(box(x, d, x + 60, 60 + 24 * (i % 2), 5) for i, x in enumerate((420, 490, 560))) + many(ringed(x, 26, 24, 5, 11) for x in (210, 262)) + ringed(236, 70, 24, 5, 11)
    # legs, ladders, a ship that has come with the post; and weather
    s += many(line((x - 26, d - 50), (x - 40, -900), w=7) + line((x + 26, d - 50), (x + 40, -900), w=7) + many(line((x - 30, y), (x + 32, y - 70), w=4) + line((x + 30, y), (x - 32, y - 70), w=4) for y in range(-80, -860, -110)) for x in (-520, 520)) + rungs(-300, w0 + 10, d - 50, 36, 30) + many(line((x, d - 50), (x, -900), w=5) for x in (-60, 0, 60))
    s += waves(-h, h, w0, 16, 8, 7) + waves(-h, h, w0 - 34, 9, 12, 4) + put(shape((-130, 66), (-100, 0), (100, 0), (140, 72), w=6) + box(-90, 66, -20, 130, 5) + many(box(-80 + 30 * i, 96, -62 + 30 * i, 116, 3.4) for i in range(2)) + line((-54, 130), (-54, 176), w=4) + many(box(0 + 38 * i, 66, 34 + 38 * i, 96, 4.4) for i in range(3)), 250, w0 + 4, 1.0, turn=0.09) + many(gull(x, y, k, f) for x, y, k, f in ((-800, 300, 1.2, 0), (-740, 160, 0.9, 0), (220, 480, 1.1, 1), (860, 640, 1.0, 0), (-840, 60, 1.0, 1)))
    s += cloud(-760, 780, 1.5) + cloud(-300, 850, 1.1) + cloud(380, 800, 1.5) + cloud(800, 780, 1.1) + many(line((x, y), (x - 18, y - 46), w=3.6) for x, y in ((-800, 720), (-740, 700), (-690, 710), (-820, 620), (-750, 600), (340, 730), (400, 720), (460, 730), (360, 640), (430, 630), (560, 700), (800, 700), (850, 690)))
    # below the bottom: what they came for, what was there first
    b = -640; s += soft((-h, b), (-700, b + 14), (-300, b - 12), (100, b + 10), (500, b - 14), (h, b), w=7) + soft((-h, -760), (-600, -744), (-200, -772), (240, -750), (640, -770), (h, -760), w=5) + soft((-240, -900), (-180, -840), (0, -826), (200, -842), (260, -900), (100, -936), (-120, -936), closed=True, w=6) + many(soft((x, -880), (x + 24, -870), (x + 48, -880), w=4) for x in (-170, -60, 60, 150)) + shape((-24, -826), (24, -826), (0, -862), w=5)
    s += put(soft((-150, 0), (-90, 26), (-20, 30), (50, 40), (90, 70), (130, 74), (136, 58), (100, 50), w=5) + many(line((-80 + 24 * i, 28), (-84 + 24 * i, -12), w=4) for i in range(6)) + line((-60, 26), (-74, -34), (-54, -36), w=4.4) + line((40, 36), (34, -30), (52, -32), w=4.4), -740, -850, 1.1) + many(ringed(x, y, r, 4.4, 11) + ringed(x, y, r * 0.55, 3.6, 8) for x, y, r in ((660, -840, 34), (740, -880, 24), (860, -830, 28), (-440, -880, 26)))
    s += put(soft((-120, 0), (-60, 44), (30, 50), (110, 14), (120, -4), (40, -34), (-60, -24), closed=True, w=6) + shape((-20, 48), (10, 96), (26, 50), w=5) + soft((-118, 0), (-160, 50), (-150, 0), (-164, -36), (-116, -4), w=5) + ringed(74, 16, 4, 4, 6) + line((60, -14), (112, 0), w=4), -260, -480, 1.1) + many(put(fish(), x, y, 0.75, flip=q) for x, y, q in ((-760, -450, 0), (-700, -520, 0), (-820, -550, 0), (260, -470, 1), (330, -540, 1), (720, -480, 1), (800, -550, 1), (150, -590, 0)))
    s += put(shape((-60, 0), (-50, 44), (40, 50), (60, 20), (54, 0), w=5.4) + ringed(28, 26, 16, 4.6, 9) + line((60, 12), (96, 24), (104, 12), w=4.4) + line((60, 8), (96, -4), (104, 8), w=4.4) + many(ringed(x, -8, 9, 4, 7) for x in (-36, 0, 36)), 350, b + 6, 1.0)
    return tall(s, 4)


def giantskitchen():
    """He is out until six. They have a ladder, eleven of them, and it is a very large cheese."""
    h = span(4) / 2; g = -760; t = -40
    s = line((-h, g), (h, g), w=8) + many(line((x, g), (x - 50, -940), w=4) for x in range(-880, 940, 157)) + line((-h, -850), (h, -850), w=4)
    # the table, and everything on it
    s += line((-560, t), (620, t), w=9) + line((-560, t - 50), (620, t - 50), w=7) + line((-560, t), (-560, t - 50), w=6) + line((620, t), (620, t - 50), w=6) + many(soft((x - 34, t - 50), (x - 54, t - 160), (x - 22, t - 260), (x - 40, -480), (x - 26, g), w=7) + soft((x + 34, t - 50), (x + 54, t - 160), (x + 22, t - 260), (x + 40, -480), (x + 26, g), w=7) for x in (-470, 530))
    s += shape((-500, t + 4), (-500, t + 130), (-240, t + 200), (-150, t + 100), (-150, t + 4), w=7) + line((-500, t + 130), (-150, t + 100), w=5) + many(ringed(x, y, r, 5, 11) for x, y, r in ((-430, t + 60, 24), (-350, t + 80, 16), (-300, t + 34, 20), (-220, t + 60, 15), (-250, t + 140, 14)))                                     # the cheese
    s += line((-60, t + 4), (-60, t + 210), w=6) + line((120, t + 4), (120, t + 210), w=6) + ringed(30, t + 210, 90, 6, 20, 0.2) + soft((120, t + 170), (200, t + 170), (200, t + 60), (120, t + 60), w=7) + soft((120, t + 146), (174, t + 146), (174, t + 84), (120, t + 84), w=5) + many(soft((0 + 34 * i, t + 236), (16 + 34 * i, t + 280), (-6 + 34 * i, t + 330), (14 + 34 * i, t + 380), w=4.6) for i in range(3))   # his tea
    s += soft((300, t + 6), (270, t + 90), (310, t + 160), (420, t + 180), (530, t + 150), (560, t + 70), (540, t + 6), w=7) + many(soft((x, t + 172 - abs(x - 415) * 0.2), (x + 10, t + 130), (x + 4, t + 90), w=4.4) for x in (340, 390, 440, 490)) + soft((230, t + 8), (250, t + 26), (580, t + 26), (600, t + 8), w=6)      # a loaf
    # the eleven
    s += rungs(-610, g + 4, t + 20, 40, 30) + many(put(man(0.5, UP), -610, y, 1.0) for y in (g + 130, g + 400)) + put(man(0.8, UP), -585, t + 4, 1.0) + folk(t + 3, 1.0, (-120, 0.7, OUT), (230, 0.3, UP, None, True)) + put(man(0.5, HAUL), -540, t + 132, 1.0) + put(man(0.5, HAUL), -300, t + 184, 0.95) + line((-520, t + 176), (-260, t + 220), w=5) + many(line((-500 + 26 * i, t + 180 + 4.4 * i), (-496 + 26 * i, t + 164 + 4.4 * i), w=3.4) for i in range(9))
    s += shape((-60, t + 212), (-20, t + 212), (-24, t + 218), (-60, t + 218), w=3) + put(man(0.0, UP), -66, t + 216, 0.9) + folk(g + 3, 1.0, (-680, 0.1, OUT, None), (-720, 0.4, HAUL)) + line((210, t + 26), (150, -330), (170, -640), w=4) + put(man(0.2, UP), 160, -470, 1.0) + put(shape((-34, 0), (-50, 34), (30, 60), (40, 10), w=5) + ringed(-10, 24, 7, 3.6, 7), 170, -700, 1.1) + folk(g + 3, 1.0, (100, 0.2, UP), (250, 0.2, UP, None, True))
    # the shelf, the pans, a clock, the window with his hat going past
    s += line((-820, 470), (240, 470), w=8) + many(soft((x, 470), (x - 6, 430), (x + 24, 430), w=5) for x in (-760, 160)) + many(line((x - w, 474), (x - w, 474 + y), w=6) + line((x + w, 474), (x + w, 474 + y), w=6) + line((x - w - 8, 474 + y), (x + w + 8, 474 + y), w=6) + soft((x - w, 474 + y), (x, 474 + y + 34), (x + w, 474 + y), w=5) + ringed(x, 474 + y + 42, 9, 4.6, 7) + line((x - w, 540), (x + w, 540), w=3.6) + line((x - w, 590), (x + w, 590), w=3.6) for x, w, y in ((-740, 56, 170), (-590, 48, 140), (-460, 42, 116)))
    s += ringed(-280, 610, 100, 7, 26) + ringed(-280, 610, 84, 4, 22) + line((-280, 610), (-280, 676), w=5.4) + line((-280, 610), (-240, 580), w=6) + many(line((-280 + 72 * math.cos(a), 610 + 72 * math.sin(a)), (-280 + 82 * math.cos(a), 610 + 82 * math.sin(a)), w=4.4) for a in np.arange(12) * TAU / 12) + line((-340, 520), (-360, 476), w=6) + line((-220, 520), (-200, 476), w=6) + put(cat(), -60, 474, 2.2) + ringed(130, 520, 42, 6, 14) + soft((112, 558), (106, 600), (152, 600), (148, 558), w=6)
    s += line((-820, 400), (240, 400), w=4) + many(line((x, 400), (x, 372), w=4.4) + line((x, 372), (x, 260 - e), w=6) + ringed(x, 200 - e, r, 6, 18, sq) for x, r, sq, e in ((-740, 56, 1.0, 0), (-600, 46, 1.0, 10), (-30, 40, 0.8, -10), (90, 50, 1.0, 0)))
    s += box(360, 330, 860, 860, 8) + line((610, 330), (610, 860), w=6) + line((360, 600), (860, 600), w=6) + soft((360, 420), (500, 470), (640, 410), (760, 460), (860, 420), w=5) + fir_(440, 456, 0.8) + fir_(790, 446, 0.9) + ringed(740, 740, 44, 6, 16) + line((400, 640), (590, 640), w=7) + soft((440, 640), (440, 750), (500, 736), (560, 750), (560, 640), w=6) + line((440, 672), (560, 672), w=4.4) + soft((420, 624), (440, 606), (560, 606), (580, 624), w=5) + line((330, 326), (890, 326), w=7)
    # under the table: his boot, a cat much too big to have noticed anything, the mouse who lives here, the giant's dropped spoon
    s += soft((-330, g + 4), (-330, g + 300), (-170, g + 310), (-160, g + 140), (-50, g + 120), (0, g + 60), (0, g + 4), w=8) + line((-340, g + 4), (10, g + 4), w=7) + line((-332, g + 40), (0, g + 40), w=5) + many(line((-210, g + 160 + 36 * i), (-160, g + 176 + 36 * i), w=4.4) for i in range(4)) + soft((330, g + 4), (270, g + 60), (300, g + 150), (420, g + 160), (480, g + 60), w=7) + ringed(300, g + 100, 58, 6, 18) + line((262, g + 142), (268, g + 190), (296, g + 158), w=5) + line((312, g + 158), (340, g + 188), (344, g + 138), w=5) + line((272, g + 104), (290, g + 100), w=4.4) + line((312, g + 100), (330, g + 104), w=4.4)
    s += soft((760, g), (760, g + 110), (820, g + 140), (880, g + 110), (880, g), w=6) + put(mouse(), 820, g + 4, 1.8, flip=True) + ringed(-790, g + 60, 54, 6, 16, 0.4) + soft((-740, g + 60), (-690, g + 50), (-640, g + 66), w=5) + many(ringed(x, y, 8, 4, 7) for x, y in ((30, g + 12), (60, g + 10), (190, g + 12), (690, g + 12))) + put(mouse(), 640, g + 4, 1.1)
    s += lamp(0, 960, 90) + many(line((x, 960), (x, 900), w=4) + many(soft((x, 900 - 26 * i), (x - 24, 880 - 26 * i), (x, 866 - 26 * i), (x + 24, 880 - 26 * i), closed=True, w=4.4) for i in range(5)) for x in (-560, -500, 260))
    return tall(s, 4)


def fir_(x, y, k):
    return put(line((0, 0), (0, 30), w=5) + shape((-46, 30), (-14, 100), (-26, 100), (0, 160), (26, 100), (14, 100), (46, 30), w=5), x, y, k)


def cathedralworks():
    """It will be finished in a hundred and forty years. The man on the end of the rope has asked twice what is for dinner."""
    h = span(4) / 2; g = -560
    arch = lambda x, y, w, t, ww=6: line((x - w, y), (x - w, y + t - w * 1.2), w=ww) + soft((x - w, y + t - w * 1.2), (x - w * 0.7, y + t - w * 0.4), (x, y + t), (x + w * 0.7, y + t - w * 0.4), (x + w, y + t - w * 1.2), w=ww) + line((x + w, y + t - w * 1.2), (x + w, y), w=ww)
    s = line((-h, g), (h, g), w=8)
    # the west front, one tower done, one with trees of scaffolding
    s += line((-420, g), (-420, 560), w=8) + line((-160, g), (-160, 560), w=8) + line((160, g), (160, 240), w=8) + line((420, g), (420, 200), w=8) + many(line((x, y), (x2, y), w=6) for y in (-220, 60) for x, x2 in ((-420, 420),)) + line((-430, 330), (-150, 330), w=6) + line((-440, 560), (-140, 560), w=7) + shape((-410, 560), (-290, 900), (-170, 560), w=7) + many(line((-410 + 24 * i, 560 + 68 * i), (-170 - 24 * i, 560 + 68 * i), w=4) for i in range(1, 5)) + line((-290, 900), (-290, 950), w=5) + line((-306, 930), (-274, 930), w=5)
    s += ringed(0, -78, 118, 7, 30) + ringed(0, -78, 40, 5, 14) + many(line((40 * math.cos(a), -78 + 40 * math.sin(a)), (84 * math.cos(a), -78 + 84 * math.sin(a)), w=4) + ringed(96 * math.cos(a), -78 + 96 * math.sin(a), 18, 4, 8) for a in np.arange(12) * TAU / 12)
    s += arch(0, g, 110, 310, 7) + arch(0, g, 86, 270, 5) + line((0, g), (0, g + 250), w=5) + arch(-290, g, 74, 250) + arch(290, g, 74, 250) + many(arch(x, y, 30, 180, 5) for x in (-345, -235) for y in (-180, 100, 360)) + many(arch(x, -180, 30, 180, 5) for x in (235, 345)) + shape((-160, 60), (0, 260), (160, 60), w=6) + ringed(0, 130, 30, 5, 11) + many(put(man(0.0, ((8, 60), (12, 84))), x, -216, 0.55) for x in (-150, 150))
    s += many(soft((x, y), (x + 40 * q, y + 14), (x + 70 * q, y + 30), (x + 78 * q, y + 14), (x + 50 * q, y), w=5) + line((x + 74 * q, y + 16), (x + 96 * q, y - 30), w=3) for x, y, q in ((-430, 560, -1), (-150, 560, 1), (-430, 330, -1)))                                    # the ones that spit
    # scaffolding, ladders, the great wheel with somebody walking in it, the hook
    s += many(line((x, g if x > 420 else 240), (x, 640), w=4.6) for x in (150, 240, 340, 440, 540)) + many(line((130, y), (560, y), w=5) for y in (280, 400, 520)) + many(line((440, y), (560, y), w=5) for y in (-430, -290, -150, -10, 130)) + many(rungs(x, y, y + 118, 26, 24) for x, y in ((490, -290), (500, -10), (290, 280), (190, 400), (490, 400))) + many(box(170 + 34 * i, 240 + 0, 200 + 34 * i, 262, 3.6) for i in range(7))
    s += ringed(330, 590, 64, 6, 20) + ringed(330, 590, 54, 4, 18) + rays(330, 590, 10, 54, 8, 3.4) + put(man(0.6, OUT), 330, 538, 0.85) + line((250, 640), (120, 780), w=6) + line((360, 660), (120, 780), w=5) + line((120, 780), (120, 420), w=3.6) + box(84, 360, 156, 410, 5) + line((84, 410), (120, 430), (156, 410), w=4)
    s += folk(283, 0.95, (400, 0.2, HAUL, None, True), (240, 0.3, OUT)) + folk(403, 0.95, (440, 0.4, OUT), (350, 0.2, UP, None, True)) + folk(523, 0.95, (210, 0.3, HAUL), (520, 0.4, OUT, None, True)) + folk(-147, 0.9, (470, 0.2, UP),) + folk(563, 0.9, (-420, 0.2, UP), (-180, 0.3, UP, None, True))
    # the yard: masons, an ox cart, the bishop, somebody with the plans the wrong way up; a town of roofs behind
    s += put(cow(), -720, g + 4, 1.3) + put(box(-80, 36, 60, 60, 5) + wheel(-10, 28, 34, 5) + many(box(-70 + 42 * i, 60, -32 + 42 * i, 92, 4) for i in range(3)) + line((60, 48), (110, 50), w=5), -860, g + 4, 1.0) + folk(g + 3, 1.35, (-600, 0.3, UP), (-520, 0.1, HAUL), (640, 0.2, HAUL), (800, 0.3, OUT, "tall", True), (880, 0.2, UP, None, True), (590, 0.1, OUT)) + many(box(x, g + 2, x + 60, g + 42, 5) for x in (680, 700)) + box(690, g + 42, 744, g + 80, 5) + line((822, g + 120), (822, g + 6), w=4) + soft((822, g + 116), (846, g + 138), (842, g + 108), w=4)
    s += many(shape((x, y), (x, y + 60), (x + 44, y + 110), (x + 88, y + 60), (x + 88, y), w=4.6) + panes(x + 28, y + 20, x + 58, y + 50, 2, 1, 3.6) for x, y in ((-900, -330), (-800, -290), (-690, -330), (-580, -290), (620, -290), (720, -330), (830, -290))) + line((-h, -334), (-430, -334), w=5) + line((570, -334), (h, -334), w=5) + sunny(720, 640, 60) + cloud(-740, 600, 1.4) + cloud(-660, 820, 1.0) + cloud(820, 860, 1.0) + many(bird_(x, y) for x, y in ((-60, 560), (0, 620), (-90, 660), (620, 300), (700, 340), (-600, 340), (-540, 390)))
    # the crypt: vaults, a king asleep, bones in rows, monks, and a mole who has got past the foundations
    b = -900; s += line((-h, b), (h, b), w=7) + many(soft((x - 118, b), (x - 118, -760), (x, -640), (x + 118, -760), (x + 118, b), w=6) for x in (-706, -471, -235, 0, 235, 471, 706)) + soft((-h, -640), (-824, -760), (-824, b), w=6) + soft((h, -640), (824, -760), (824, b), w=6)
    s += box(-90, b, 90, b + 60, 5.4) + soft((-80, b + 62), (-60, b + 86), (50, b + 80), (84, b + 62), w=5) + ringed(-66, b + 92, 14, 4.6, 9) + line((-84, b + 104), (-72, b + 118), (-62, b + 106), (-52, b + 116), (-50, b + 100), w=4) + many(ringed(-280 + 30 * i, y, 12, 4, 8) + line((-284 + 30 * i, y - 2), (-283 + 30 * i, y), w=4) for i in range(4) for y in (b + 40, b + 90)) + line((-300, b + 24), (-170, b + 24), w=4) + line((-300, b + 74), (-170, b + 74), w=4)
    s += folk(b + 3, 1.35, (-500, 0.1, UP, "cone"), (-420, 0.2, OUT, "cone", True), (430, 0.3, OUT, "cone"), (500, 0.3, OUT, "cone")) + many(put(barrel(0, 0), x, b + 2, 1.0) for x in (200, 270)) + put(barrel(0, 0), 235, b + 62, 1.0) + put(mouse(), 340, b + 3, 1.0) + put(soft((-40, 0), (-44, 34), (0, 50), (40, 30), (62, 14), (40, 0), closed=True, w=5) + line((20, 0), (40, -14), w=4.4) + ringed(38, 24, 3, 3, 5), 706, b + 6, 1.2) + soft((760, b + 40), (820, -760), (h, -720), w=5) + box(-760, b, -650, b + 90, 5) + ringed(-705, b + 46, 14, 4.6, 9) + line((-760, b + 60), (-650, b + 60), w=4)
    return tall(s, 4)


def bird_(x, y, k=1.0):
    return put(soft((-24, 8), (-12, 16), (0, 2), (12, 16), (24, 8), w=4.4), x, y, k)


def colosseum():
    """The lion has been told his name is Marcus and that somebody will come up in the lift."""
    h = span(4) / 2; g = -260
    s = line((-h, g), (h, g), w=9)
    # three rows of arches going all the way round, the awning, and everybody
    for j, (y, t) in enumerate(((130, 190), (330, 170), (510, 150))):
        n = 10; w = 2 * h / n; full = [i for i in range(n) if j or i not in (4, 5)]
        s += line((-h, y), (h, y), w=7) + many(line((-h + w * (i + 0.16), y), (-h + w * (i + 0.16), y + t * 0.56), w=5.4) + line((-h + w * (i + 0.16), y + t * 0.56), (-h + w * (i + 0.3), y + t * 0.8), (-h + w * (i + 0.5), y + t * 0.88), (-h + w * (i + 0.7), y + t * 0.8), (-h + w * (i + 0.84), y + t * 0.56), w=5) + line((-h + w * (i + 0.84), y), (-h + w * (i + 0.84), y + t * 0.56), w=5.4) for i in full)
        s += many(put(man(0.0, (UP, OUT, HAUL)[(i + j) % 3], (None, "cone", None, "tall")[(i + 2 * j) % 4]), -h + w * (i + 0.5), y + 3, 0.98, flip=(i + j) % 2 == 0) for i in full if (i * 5 + j * 3) % 5 != 2)
    s += line((-h, 668), (h, 668), w=8) + many(line((-h + 188.4 * i + 40, 668), (-h + 188.4 * i + 40, 800), w=5) + soft((-h + 188.4 * i + 40, 800), (-h + 188.4 * i + 126, 740), (-h + 188.4 * i + 228.4, 800), w=4.6) + soft((-h + 188.4 * i + 40, 800), (-h + 188.4 * i + 72, 786), (-h + 188.4 * i + 78, 756), (-h + 188.4 * i + 40, 760), w=4) for i in range(10)) + sunny(-300, 880, 40) + cloud(420, 880, 1.0) + many(bird_(x, y) for x, y in ((0, 880), (60, 900), (760, 870), (-760, 880)))
    # the wall of the ring, the box with the emperor, trumpets
    s += line((-h, 60), (h, 60), w=7) + many(line((x, 60), (x, 130), w=3.6) for x in np.arange(-h + 24, h, 67.3) if abs(x) > 180) + box(-170, 60, 170, 260, 7) + shape((-196, 260), (0, 330), (196, 260), w=6) + put(sitting(), -10, 64, 1.7) + rays(-7, 221, 22, 32, 7, 3.4, 0.3, 2.9) + put(man(0.1, ((12, 60), (26, 78))), 108, 64, 1.3, flip=True) + put(man(0.1, ((12, 60), (26, 78))), -118, 64, 1.3) + soft((-92, 160), (-76, 200), (-50, 190), (-46, 150), w=4) + many(line((x, 130), (x + 90 * q, 170), w=5) + shape((x + 90 * q, 156), (x + 90 * q, 184), (x + 124 * q, 196), (x + 124 * q, 150), w=4.6) for x, q in ((-300, -1), (300, 1)))
    # on the sand: a net, a chariot, a man who has thought again
    s += put(man(0.6, ((14, 60), (34, 60))) + ringed(38, 60, 24, 5, 13) + soft((-8, 74), (2, 100), (16, 86), w=6) + soft((-14, 92), (0, 108), (14, 98), w=5), -230, g + 4, 1.9) + put(man(0.6, UP) + line((22, 62), (70, 96), w=5) + many(line((70, 96), (88, 108 + 12 * q), w=4) for q in (-1, 0, 1)), 40, g + 4, 1.9, flip=True) + soft((-120, g + 180), (-60, g + 210), (-30, g + 150), (-80, g + 110), closed=True, w=5) + line((-110, g + 170), (-46, g + 140), w=3.6) + line((-90, g + 200), (-60, g + 116), w=3.6) + line((-120, g + 150), (-40, g + 180), w=3.6)
    s += put(horse(0), 460, g + 4, 1.6) + put(horse(2), 520, g + 16, 1.5) + wheel(330, g + 38, 36, 6, 5.4) + soft((280, g + 60), (300, g + 130), (372, g + 130), (390, g + 60), closed=True, w=6) + put(man(0.1, HAUL, None), 322, g + 62, 1.5) + line((372, g + 150), (520, g + 140), w=4) + soft((300, g + 200), (250, g + 190), (220, g + 160), (240, g + 120), w=5) + put(man(1.0, UP), -520, g + 4, 1.7, flip=True) + put(lion(), -720, g + 4, 1.5) + ringed(-440, g + 14, 40, 5, 13, 0.3) + line((150, g + 6), (230, g + 14), w=5)
    # under the sand: ropes, wheels, trapdoors, who is waiting
    f = -560; b = -880; s += line((-h, f), (h, f), w=7) + line((-h, b), (h, b), w=8) + many(line((x, g), (x, b), w=7) for x in (-785, -471, -157, 157, 471, 785)) + many(soft((x - 140, f - 60), (x, f - 14), (x + 140, f - 60), w=5) for x in (-628, -314, 0, 314, 628))
    s += box(-90, -420, 90, -270, 6) + put(lion(), -6, -416, 1.25) + many(line((x, -420), (x, -270), w=3.6) for x in (-54, 0, 54)) + many(line((q * 84, -420), (q * 84, b + 170), w=4) for q in (-1, 1)) + ringed(0, b + 110, 60, 6, 18) + rays(0, b + 110, 10, 88, 8, 5) + folk(b + 3, 1.35, (-118, 0.6, HAUL), (118, 0.6, HAUL, None, True))
    s += put(elephant(), -630, f + 4, 1.35) + put(man(0.1, UP), -510, f + 3, 1.3, flip=True) + put(sitting(), 260, f + 3, 1.4) + put(chair(), 260, f + 3, 1.3) + many(line((330 + 30 * i, f + 8), (338 + 30 * i, f + 190), w=4.4) for i in range(4)) + ringed(240, f + 210, 26, 5, 12) + put(ostrich_(), -390, f + 4, 1.0) + put(ostrich_(), -220, f + 4, 0.9, flip=True) + many(line((x, f), (x, g), w=4) for x in range(520, 780, 40)) + put(crocodile(), 640, f + 6, 0.9)
    s += folk(b + 3, 1.35, (-720, 0.3, OUT), (-560, 0.2, HAUL, None, True)) + table(-640, b, 100, 50) + many(ringed(-670 + 28 * i, b + 62, 12, 4, 7) for i in range(3)) + put(bed(), -330, b + 4, 1.4) + put(cat(), -220, b + 4, 1.0) + many(box(240 + 60 * i, b, 292 + 60 * i, b + 56, 5) for i in range(3)) + box(270, b + 56, 330, b + 106, 5) + put(pig(), 620, b + 4, 1.3) + put(pig(), 720, b + 4, 1.0, flip=True) + put(mouse(), 420, b + 4, 1.2) + many(lamp(x, f - 14, 46) for x in (-314, 314)) + put(deer(), 880, b + 4, 1.0, flip=True)
    return tall(s, 4)


def ostrich_():
    return ringed(0, 90, 34, 5.4, 12, 0.7) + line((-8, 66), (-14, 0), w=5) + line((10, 66), (18, 34), (8, 0), w=5) + soft((30, 100), (44, 140), (36, 176), w=5.4) + ringed(42, 184, 10, 4.6, 8) + line((50, 184), (68, 180), w=4) + soft((-32, 96), (-56, 110), (-60, 88), (-34, 82), w=4.6)


def templesteps():
    """Three hundred and sixty five steps, and the snake on every one of them if you come on the right day."""
    h = span(4) / 2; g = -420; s = line((-h, g), (h, g), w=8)
    # the temple
    for i in range(7):
        w = 640 - 74 * i; y = g + 100 * i
        s += line((-w, y), (-w + 26, y + 100), w=6.4) + line((w, y), (w - 26, y + 100), w=6.4) + line((-w + 20, y + 100), (-104, y + 100), w=5.4) + line((104, y + 100), (w - 20, y + 100), w=5.4) + many(box(q * (150 + 74 * j) - 22, y + 28, q * (150 + 74 * j) + 22, y + 70, 3.8) for q in (-1, 1) for j in range(6 - i if i else 0))
    s += line((-110, g), (-96, g + 700), w=6) + line((110, g), (96, g + 700), w=6) + many(line((-84, y), (84, y), w=4) for y in range(g + 26, g + 700, 27))
    t = g + 700; s += box(-150, t, 150, t + 150, 7) + box(-44, t, 44, t + 110, 6) + many(ringed(x, t + 76, 24, 5, 10) + ringed(x, t + 76, 8, 4, 6) for x in (-98, 98)) + line((-170, t + 150), (170, t + 150), w=7) + many(box(x - 26, t + 150, x + 26, t + 230 + 26 * (x == 0), 5) + ringed(x, t + 190, 13, 4, 8) for x in (-100, -34, 34, 100)) + folk(t + 3, 1.0, (0, 0.0, UP, "cone"))
    # the snake down the rail, its head at the bottom; the sun it is waiting for
    s += soft(*[(134 + 24 * (-1) ** i + 7 * (1 - i / 14) * 2, g + 690 - 48 * i) for i in range(14)], w=9) + soft((150, g + 60), (190, g + 96), (270, g + 84), (300, g + 44), (250, g + 30), (300, g + 8), (180, g + 4), (140, g + 20), w=7) + ringed(226, g + 66, 10, 5, 8) + many(line((236 + 16 * i, g + 32), (240 + 16 * i, g + 18), w=3.4) for i in range(4)) + soft((300, g + 26), (340, g + 30), (362, g + 14), w=4) + line((340, g + 30), (364, g + 38), w=4)
    s += ringed(-560, 640, 100, 8, 28) + ringed(-560, 640, 78, 5, 24) + rays(-560, 640, 112, 170, 14, 7) + ringed(-590, 660, 10, 5, 8) + ringed(-530, 660, 10, 5, 8) + soft((-600, 610), (-560, 590), (-520, 610), w=6) + line((-560, 650), (-560, 626), w=5) + cloud(620, 760, 1.3) + cloud(300, 880, 0.9) + cloud(-240, 900, 0.8)
    # jungle: great trees, creepers, monkeys, macaws, a jaguar on a branch
    big = lambda x, top, r, f=1: line((x - 34, g), (x - 22, top), w=7) + line((x + 34, g), (x + 22, top), w=7) + soft((x - 34, g + 60), (x - 70, g + 20), (x - 100, g), w=5) + soft((x + 34, g + 60), (x + 70, g + 20), (x + 100, g), w=5) + many(soft((x + q * r * 0.9, top + v), (x + q * r * 0.6, top + v + r * 0.5), (x + q * r * 0.05, top + v + r * 0.34), w=6) for q in (-1, 1) for v in (0, r * 0.5)) + soft((x - r * 0.9, top), (x - r * 0.4, top - 24), (x, top + 6), (x + r * 0.4, top - 24), (x + r * 0.9, top), w=6) + many(soft((x + d, top), (x + d + 12, top - 130), (x + d - 8, top - 230), w=4) for d in (-r * 0.6, r * 0.55))
    s += big(-820, 200, 150) + big(800, 300, 170) + big(700, -20, 100) + line((-800, 60), (-600, 90), w=7) + line((-600, 90), (-560, 110), w=5)
    monkey = soft((-10, 20), (-14, 50), (6, 60), (18, 44), (12, 18), closed=True, w=4.6) + ringed(10, 74, 13, 4.4, 9) + soft((-10, 22), (-40, 16), (-46, 46), (-30, 50), w=4) + line((14, 50), (30, 84), (28, 112), w=4.4) + line((0, 52), (-18, 86), w=4.4)
    s += put(monkey, 730, 150, 1.2) + put(monkey, 860, 60, 1.1, flip=True) + put(monkey, -880, 0, 1.1) + put(soft((-60, 0), (-20, 26), (40, 24), (66, 34), (90, 30), (88, 12), (50, 6), (-20, -4), closed=True, w=5) + many(ringed(x, 12, 4, 3, 5) for x in (-34, -12, 10, 32)) + soft((-58, 2), (-80, -40), (-66, -80), w=5) + line((-10, -2), (-6, -40), w=5) + line((36, 4), (44, -34), w=5), -690, 88, 1.1)
    s += many(put(bird(1.0, 1), x, y, 1.1, flip=f) + soft((x - 20 * (1 - 2 * f), y + 8), (x - 60 * (1 - 2 * f), y - 14), (x - 84 * (1 - 2 * f), y - 40), w=4) for x, y, f in ((330, 560, 0), (430, 640, 0), (-330, 470, 1))) + many(soft((x, g), (x + d, g + 60), (x + 1.8 * d, g + 70), w=5) for x in (-640, -720, 640, 720, 880) for d in (-40, -16, 18, 42))
    # somebody has got here with a map, a mule, and a hat
    s += folk(g + 3, 1.45, (-420, 0.1, UP)) + put(hatter(0.4, HAUL), -330, g + 3, 1.5) + box(-290, g + 90, -234, g + 134, 4) + put(horse(0), -560, g + 4, 1.0) + box(-590, g + 84, -530, g + 116, 4.4) + put(sitting(), 440, g + 3, 1.3, flip=True) + soft((370, g + 2), (380, g + 34), (392, g + 14), (404, g + 40), (414, g + 2), w=5)
    # underneath: the way in, the room with the lid, darts, the boulder, the well with everything that was ever dropped in it
    b = -900; s += line((-h, b), (h, b), w=7) + box(-240, -660, 240, -470, 7) + box(-110, -660, 110, -600, 6) + soft((-100, -598), (-70, -570), (60, -576), (104, -598), w=5) + ringed(-80, -560, 18, 5, 10) + many(put(man(0.0, ((8, 60), (16, 84)), "cone"), x, -657, 1.5, flip=x > 0) for x in (-180, 180)) + line((-40, g), (-40, -470), w=6) + line((40, g), (40, -470), w=6) + many(line((-40, y), (40, y), w=4) for y in (-440, -455))
    s += line((-240, -560), (-560, -560), (-700, -700), (-h, -700), w=6) + line((-240, -640), (-520, -640), (-680, -790), (-h, -790), w=6) + ringed(-610, -660, 38, 7, 16) + put(man(1.0, UP), -740, -786, 0.95, flip=True) + put(hatter(1.0, UP), -830, -786, 0.95, flip=True) + many(line((x, -562), (x, -590), w=4) + line((x - 6, -582), (x, -594), (x + 6, -582), w=3.4) for x in (-480, -430, -380, -330)) + many(rib(x, b + 4) for x in (-560, -200))
    s += line((420, g), (430, -600), (360, -700), (380, b), w=7) + line((640, g), (650, -580), (840, -680), (830, b), w=7) + waves(366, 838, -690, 7, 4, 6) + many(put(fish(), x, y, 0.7, flip=f) for x, y, f in ((480, -760, 0), (600, -800, 1), (740, -750, 1))) + many(ringed(x, b + 14, 12, 4.4, 8) for x in (450, 480, 520, 700, 740)) + shape((560, b + 4), (556, b + 40), (580, b + 64), (612, b + 64), (634, b + 40), (630, b + 4), w=5) + put(crocodile(), 600, -696, 0.75) + soft((560, g), (550, -540), (566, -640), w=4) + put(man(0.2, UP), 566, -640, 0.9)
    s += many(ringed(-60 + 60 * i, b + 70, 26, 5, 11) + ringed(-68 + 60 * i, b + 74, 5, 3.4, 6) + ringed(-52 + 60 * i, b + 74, 5, 3.4, 6) for i in range(3)) + many(ringed(-30 + 60 * i, b + 26, 26, 5, 11) + ringed(-38 + 60 * i, b + 30, 5, 3.4, 6) + ringed(-22 + 60 * i, b + 30, 5, 3.4, 6) for i in range(-1, 3))
    return tall(s, 4)


def rib(x, y):
    """Somebody who came before."""
    return soft((x - 70, y + 6), (x - 20, y + 16), (x + 40, y + 14), w=4.4) + many(soft((x - 40 + 18 * i, y + 14), (x - 34 + 18 * i, y + 34), (x - 24 + 18 * i, y + 4), w=3.6) for i in range(4)) + ringed(x + 60, y + 18, 16, 4.6, 9) + ringed(x + 64, y + 20, 4, 3, 5)


def allotments():
    """Mr Pell has had the same marrow under a blanket since April and nobody is to look at it."""
    h = span(4) / 2; g = -330; s = line((-h, g), (h, g), w=8)
    veg = {"cab": ringed(0, 24, 26, 5, 12, 0.85) + soft((-24, 20), (-40, 40), (-14, 48), w=4.4) + soft((24, 20), (40, 40), (14, 48), w=4.4) + soft((-8, 10), (0, 30), (10, 40), w=3.6),
           "leek": many(line((0, 0), (d, 62), w=5) for d in (-26, -10, 8, 26)), "sun": line((0, 0), (0, 190), w=5) + ringed(0, 214, 18, 5, 10) + rays(0, 214, 20, 44, 12, 4.4) + soft((0, 60), (30, 84), (50, 70), w=4.4) + soft((0, 100), (-30, 124), (-50, 110), w=4.4),
           "bean": line((-34, 0), (0, 190), w=4.4) + line((34, 0), (0, 190), w=4.4) + soft(*[(26 * math.sin(1.7 * i) * (1 - i / 9), 20 * i) for i in range(9)], w=4) + many(ringed(20 * math.cos(3 * i) * (1 - i / 7), 30 + 24 * i, 8, 3.6, 6) for i in range(6))}
    # hills, terraces of plots going up them, each somebody's
    for j, (y, k) in enumerate(((g + 330, 0.72), (g + 560, 0.5))):
        s += soft((-h, y), (-620, y + 40), (-260, y - 6), (120, y + 44), (520, y - 4), (h, y), w=6) + many(put(veg[("cab", "leek", "bean", "sun")[(i + j) % 4]], x, y + 14, k) for i, x in enumerate(range(-880, 900, 100 + 6 * j)) if (i + j) % 6 != 3)
        s += many(shape((x - 44 * k, y + 14), (x - 44 * k, y + 14 + 90 * k), (x, y + 14 + 130 * k), (x + 44 * k, y + 14 + 90 * k), (x + 44 * k, y + 14), w=4.6) + box(x - 14 * k, y + 14, x + 14 * k, y + 14 + 60 * k, 3.6) for x in ((-646, 134) if j == 0 else (-390, 420)))
    s += folk(g + 354, 0.95, (-430, 0.1, HAUL), (330, 0.3, OUT, "cap", True)) + soft((-h, 440), (-600, 540), (-200, 460), (260, 560), (640, 470), (h, 440), w=5) + many(soft((-400, 470), (-340 + 26 * i, 720 + 24 * i), (0, 860 + 26 * i), (340 - 26 * i, 720 + 24 * i), (430, 470), w=4.6) for i in range(3)) + sunny(-740, 760, 60) + cloud(700, 820, 1.4) + cloud(560, 700, 0.9) + many(line((x, y), (x - 14, y - 40), w=3.4) for x, y in ((640, 740), (690, 740), (740, 750), (790, 740), (660, 670), (720, 680)))
    # the sheds, the greenhouse, the man asleep, the blanket
    s += box(-900, g, -700, g + 190, 6) + shape((-924, g + 184), (-800, g + 280), (-676, g + 184), w=6) + box(-840, g, -770, g + 140, 5) + panes(-760, g + 80, -716, g + 130, 2, 1) + many(line((-900 + 25 * i, g + 142 if 2 <= i <= 5 else g), (-900 + 25 * i, g + 190), w=3) for i in range(1, 8)) + put(owl(), -800, g + 264, 0.9) + put(sitting(), -640, g + 3, 1.6) + put(chair(), -640, g + 3, 1.5) + many(line((-606 + 14 * i, g + 180 + 14 * i), (-592 + 14 * i, g + 180 + 14 * i), (-606 + 14 * i, g + 166 + 14 * i), (-592 + 14 * i, g + 166 + 14 * i), w=3.4) for i in range(3))
    s += box(540, g, 880, g + 150, 6) + line((540, g + 150), (710, g + 260), (880, g + 150), w=6) + many(line((540 + 68 * i, g), (540 + 68 * i, g + 150), w=3.6) + line((540 + 68 * i, g + 150), (710, g + 260), w=3) for i in range(1, 5)) + line((540, g + 60), (880, g + 60), w=4) + many(soft((570 + 66 * i, g + 62), (566 + 66 * i, g + 100), (578 + 66 * i, g + 130), w=4) + ringed(580 + 66 * i, g + 96, 10, 4, 7) + ringed(562 + 66 * i, g + 114, 9, 4, 7) for i in range(5)) + put(man(0.1, UP), 710, g + 3, 0.6)
    s += soft((-160, g + 4), (-140, g + 80), (-40, g + 120), (100, g + 116), (200, g + 70), (216, g + 4), w=7) + soft((-160, g + 20), (-200, g + 14), (-214, g + 4), w=5) + many(line((-120 + 56 * i, g + 84 + 20 * math.sin(i)), (-110 + 56 * i, g + 10), w=3.4) + line((-134 + 60 * i, g + 46), (-100 + 60 * i, g + 46), w=3.4) for i in range(6)) + folk(g + 3, 1.5, (-250, 0.0, OUT, "cap"), (270, 0.1, HAUL, None, True), (330, 0.1, OUT, "tall", True))
    s += line((420, g), (420, g + 200), w=6) + line((350, g + 150), (490, g + 150), w=6) + ringed(420, g + 220, 22, 5, 11) + line((388, g + 240), (452, g + 240), w=5) + shape((404, g + 240), (408, g + 272), (434, g + 272), (438, g + 240), w=5) + shape((384, g + 170), (390, g + 80), (450, g + 80), (456, g + 170), w=5) + put(bird(), 356, g + 158, 0.9) + put(bird(), 476, g + 158, 0.9, flip=True) + many(put(veg[v], x, g + 3, k) for v, x, k in (("sun", -470, 1.4), ("sun", -540, 1.15), ("bean", -400, 1.3), ("bean", -330, 1.2)))
    s += put(shape((-34, 44), (-20, 6), (30, 6), (40, 44), w=5) + ringed(34, 8, 13, 4.4, 8) + line((-30, 40), (-76, 50), w=4.6), 500, g + 3, 1.0)
    # below: the vegetables from their own side, worms, a mole with plans, a rabbit family, Roman bits
    root = lambda x, d, w: soft((x - w, g), (x - w * 0.8, g - d * 0.5), (x, g - d), (x + w * 0.8, g - d * 0.5), (x + w, g), w=5.6) + line((x, g - d), (x + 4, g - d - 36), w=3.6) + many(line((x - w * 0.8, g - d * q), (x - w * 0.2, g - d * q - 3), w=3.4) for q in (0.25, 0.5))
    s += many(root(x, d, w) for x, d, w in ((-470, 150, 26), (-400, 110, 20), (-320, 190, 30), (300, 120, 40), (390, 90, 26), (470, 170, 22))) + many(ringed(x, y, 22, 5, 10, 0.8) for x, y in ((-840, g - 60), (-790, g - 90), (-740, g - 50), (-860, g - 110), (-700, g - 96))) + many(line((x, g), (x + 4, g - 40), w=3.6) for x in (-790, -740))
    s += soft((560, g), (590, -440), (520, -540), w=6) + soft((640, g), (660, -440), (640, -500), w=6) + ringed(600, -620, 120, 6, 24, 0.75) + soft((-150, g), (-140, -440), (-60, -500), (40, -500), (120, -440), (130, g), w=5) + put(rabbit(), 540, -704, 1.2) + put(rabbit(), 668, -704, 1.2, flip=True) + put(rabbit(), 604, -706, 0.6)
    s += put(soft((-44, 0), (-48, 40), (0, 56), (44, 34), (70, 16), (44, 0), closed=True, w=5) + line((24, 2), (46, -16), w=5) + ringed(44, 28, 7, 3.4, 7), -120, -690, 1.6) + ringed(-90, -640, 180, 6, 28, 0.5) + box(-10, -640, 50, -596, 4.4) + line((-6, -630), (20, -604), (44, -626), w=3.4) + many(soft((x, y), (x + 24, y + 22), (x + 48, y), (x + 72, y + 20), (x + 96, y + 4), w=7) for x, y in ((-620, -560), (-860, -640), (180, -560), (760, -500), (-420, -760), (300, -760)))
    b = -860; s += soft((-h, b), (-500, b + 20), (0, b - 14), (460, b + 16), (h, b), w=6) + shape((-700, b - 60), (-716, b - 6), (-690, b + 36), (-650, b + 36), (-624, b - 6), (-640, b - 60), w=5) + soft((-690, b + 30), (-724, b + 20), (-712, b - 10), w=4) + many(ringed(x, b - 40, 14, 4.4, 9) + ringed(x, b - 40, 8, 3, 6) for x in (-300, -260, -200)) + many(box(100 + 36 * i, b - 70, 132 + 36 * i, b - 40, 3.8) + box(118 + 36 * i, b - 40, 150 + 36 * i, b - 12, 3.8) for i in range(6)) + line((600, b - 50), (760, b - 20), w=6) + line((620, b - 26), (640, b - 66), w=5) + soft((760, b - 20), (800, b - 40), (780, b), w=5)
    return tall(s, 4)


def scrapyard():
    """The dog is called Princess. There is a car here for every place anybody ever meant to go."""
    h = span(4) / 2; g = -520; s = line((-h, g), (h, g), w=8)
    # the heaps
    def heap(x, n, seed):
        out = []; y = g + 4
        for i in range(n):
            out += put(car((i + seed) % 2), x + 26 * math.sin(2.3 * i + seed), y, 1.15, flip=(i + seed) % 2 == 0, turn=0.05 * math.sin(3 * i + seed)); y += 92 if i % 2 else 118
        return out
    s += heap(-760, 7, 0) + heap(-440, 4, 1) + heap(740, 6, 2)
    # the crane and its magnet, and one on its way
    s += line((-60, g), (-40, 340), w=7) + line((60, g), (40, 340), w=7) + many(line((-60 + 20 * i / 7, g + 122 * i), (60 - 20 * (i + 1) / 7, g + 122 * (i + 1)), w=4) + line((60 - 20 * i / 7, g + 122 * i), (-60 + 20 * (i + 1) / 7, g + 122 * (i + 1)), w=4) + line((-60 + 20 * i / 7, g + 122 * i), (60 - 20 * i / 7, g + 122 * i), w=4) for i in range(7)) + box(-90, 340, 90, 470, 6.4) + panes(0, 380, 74, 446, 2, 1) + put(man(0.1, HAUL, "cap"), -40, 344, 1.0)
    s += line((90, 440), (640, 720), w=6) + line((90, 370), (640, 700), w=6) + many(line((90 + 78 * i, 370 + 47 * i), (128 + 78 * i, 460 + 40 * i), (168 + 78 * i, 417 + 47 * i), w=3.8) for i in range(7)) + line((-90, 440), (-330, 560), w=6) + line((-90, 370), (-330, 520), w=5) + box(-390, 500, -320, 590, 6) + line((0, 470), (0, 640), w=6) + line((0, 640), (640, 712), w=3.6) + line((0, 640), (-340, 590), w=3.6)
    s += line((636, 700), (636, 480), w=4.4) + shape((560, 440), (580, 480), (692, 480), (712, 440), w=6.4) + many(soft((590 + 30 * i, 434), (582 + 30 * i, 424), (592 + 30 * i, 414), w=3.4) for i in range(4)) + put(car(1), 636, 296, 1.15, turn=0.16) + many(line((x, 292 - 6 * i), (x + 4, 262 - 12 * i), w=3.6) for i, x in enumerate((570, 640, 700)))
    # the crusher, the cubes, the conveyor
    s += box(180, g, 420, g + 60, 6) + box(170, g + 250, 430, g + 320, 6) + line((190, g + 60), (190, g + 250), w=6) + line((410, g + 60), (410, g + 250), w=6) + line((270, g + 250), (270, g + 200), w=6) + line((330, g + 250), (330, g + 200), w=6) + line((206, g + 200), (394, g + 200), w=8) + put(car(), 300, g + 64, 0.72) + many(box(470 + 58 * i, g, 522 + 58 * i, g + 52, 5) + line((474 + 58 * i, g + 20), (518 + 58 * i, g + 34), w=3.4) for i in range(3)) + many(box(498 + 58 * i, g + 54, 550 + 58 * i, g + 106, 5) for i in range(2)) + box(528, g + 108, 580, g + 160, 5)
    # the one somebody has made of it all, thirty feet high, with headlamps for eyes
    s += put(box(-60, 200, 60, 330, 6) + ringed(0, 268, 30, 5, 12) + rays(0, 268, 6, 28, 6, 3.4) + box(-44, 346, 44, 420, 6) + ringed(-20, 386, 13, 5, 9) + ringed(20, 386, 13, 5, 9) + line((-26, 362), (26, 362), w=4.4) + many(line((-20 + 10 * i, 356), (-20 + 10 * i, 368), w=3) for i in range(5)) + line((0, 420), (0, 456), w=4.4) + ringed(0, 464, 8, 4, 7) + line((0, 330), (0, 346), w=8) + line((60, 310), (120, 280), (110, 200), w=8) + line((-60, 310), (-124, 330), (-140, 420), w=8) + ringed(110, 180, 16, 5, 9) + many(line((-140, 424), (-140 + 18 * q, 452), w=5) for q in (-1, 0, 1)) + many(line((q * 34, 200), (q * 42, 110), (q * 36, 24), w=8) + box(q * 36 - 30, 0, q * 36 + 34, 24, 5) + ringed(q * 42, 110, 13, 4.6, 8) for q in (-1, 1)), -190, g + 4, 1.0)
    # the hut, the kettle, Princess, people looking for a wing mirror
    s += many(put(q, x, g + 3, k, flip=f) for q, x, k, f in ((dog(), 118, 1.0, True), (man(0.3, HAUL, "cap"), 440, 1.3, False), (man(0.1, UP), -330, 1.2, True), (man(0.4, OUT, "tall"), -610, 1.2, False), (cat(), -20, 1.0, False))) + soft((70, g + 90), (40, g + 20), (10, g + 8), (0, g + 110), w=3.4) + many(ringed(x, y, 26, 6, 12) + ringed(x, y, 12, 4, 8) for x, y in ((600, g + 28), (0, g + 240), (0, g + 292))) + put(bird(), -760, 210, 1.2) + put(bird(), 740, 80, 1.2, flip=True) + many(gull(x, y, k) for x, y, k in ((-560, 420, 1.2), (-660, 500, 1.0), (200, 260, 1.0), (260, 180, 0.8)))
    s += sunny(-700, 760, 56) + cloud(-360, 800, 1.3) + cloud(230, 830, 1.1) + cloud(820, 860, 1.0)
    # underneath: everything that has sunk: a bus, a bicycle, a bath, an aeroplane, somebody's piano; and roots
    b = -900; s += soft((-h, -610), (-500, -590), (-100, -616), (400, -590), (h, -610), w=5) + put(box(-150, 24, 150, 130, 6) + many(box(-134 + 46 * i, 70, -100 + 46 * i, 112, 4) for i in range(6)) + ringed(-90, 20, 22, 5, 10) + ringed(90, 20, 22, 5, 10) + line((-150, 60), (150, 60), w=4), -700, b + 40, 1.1, turn=0.1) + put(wheel(-50, 34, 34, 5) + wheel(56, 34, 34, 5) + line((-50, 34), (-20, 86), (40, 86), (56, 34), w=5) + line((-20, 86), (2, 34), (40, 86), w=5) + line((-50, 34), (2, 34), w=5) + line((-20, 86), (-24, 98), w=5) + line((-36, 98), (-12, 98), w=5) + line((40, 86), (44, 106), (62, 106), w=5), -370, b + 60, 1.1, turn=-0.12)
    s += put(soft((-140, 10), (-60, 40), (60, 40), (130, 20), (130, -6), (40, -24), (-60, -14), closed=True, w=6) + shape((-20, 40), (-50, 110), (-24, 110), (30, 40), w=5) + shape((-20, -18), (-60, -84), (-34, -84), (26, -20), w=5) + shape((-136, 14), (-160, 60), (-140, 60), (-110, 26), w=5) + ringed(76, 28, 12, 4, 8) + line((136, 44), (136, -34), w=5), 80, b + 120, 1.15, turn=-0.18) + put(soft((-80, 60), (-74, 10), (60, 6), (84, 60), closed=True, w=5.6) + line((-50, 6), (-54, -10), w=5) + line((40, 6), (46, -10), w=5) + line((-72, 60), (-72, 92), (-52, 92), w=5), 440, b + 50, 1.2, turn=0.2)
    s += put(shape((-90, 0), (-90, 130), (60, 130), (60, 80), (90, 80), (90, 60), (60, 56), (60, 0), w=6) + many(line((62 + 7 * i, 80), (62 + 7 * i, 64), w=2.6) for i in range(4)) + line((-80, 60), (50, 60), w=4), 740, b + 40, 1.0, turn=-0.14) + many(ringed(x, y, r, 4.4, 10) + ringed(x, y, r * 0.4, 3.4, 6) for x, y, r in ((-520, -680, 24), (260, -690, 26), (600, -690, 22), (-200, -860, 22), (880, -720, 24))) + many(cog(x, y, r, 9) for x, y, r in ((-240, -680, 26), (280, -870, 22), (620, -880, 28))) + put(mouse(), -560, b + 30, 1.0) + put(rabbit(), 900, b + 10, 0.8, flip=True)
    return tall(s, 4)


def balloon(x, y, r, n=7, look=0):
    """One balloon, its middle at (x, y), with whoever is in the basket."""
    s = soft((x - 0.16 * r, y - 1.12 * r), (x - 0.62 * r, y - 0.66 * r), (x - 0.98 * r, y), (x - 0.72 * r, y + 0.72 * r), (x, y + r), (x + 0.72 * r, y + 0.72 * r), (x + 0.98 * r, y), (x + 0.62 * r, y - 0.66 * r), (x + 0.16 * r, y - 1.12 * r), w=6.4) + line((x - 0.16 * r, y - 1.12 * r), (x + 0.16 * r, y - 1.12 * r), w=5)
    s += many(soft((x + 0.16 * r * q, y - 1.12 * r), (x + 0.62 * r * q, y - 0.66 * r), (x + 0.98 * r * q, y), (x + 0.72 * r * q, y + 0.72 * r), (x, y + r), w=3.8) for q in np.linspace(-1, 1, n)[1:-1])
    if look == 1:
        s += many(line(*[(x + r * 0.98 * u, y + v * r + (0.10 * r if i % 2 else 0)) for i, u in enumerate(np.linspace(-0.98, 0.98, 13))], w=4) for v in (-0.05, 0.14))
    if look == 2:
        s += many(line((x - 0.97 * r * c, y + v * r), (x + 0.97 * r * c, y + v * r), w=4.4) for v, c in ((-0.3, 0.88), (0.0, 1.0), (0.3, 0.96)))
    b = 0.24 * r; yb = y - 1.62 * r
    s += line((x - 0.16 * r, y - 1.12 * r), (x - b, yb + b), w=3.4) + line((x + 0.16 * r, y - 1.12 * r), (x + b, yb + b), w=3.4) + box(x - b, yb - 0.6 * b, x + b, yb + b, 5) + line((x - b, yb + 0.2 * b), (x + b, yb + 0.2 * b), w=3.4)
    return s + many(put(ringed(0, 14, 11, 4.4, 8) + line((-4, 2), (-4, -6), w=6) + (line((8, 0), (24, 22), w=4) if q else []), x + q0 * b * 0.5, yb + b + 2, r / 110) for q, q0 in ((0, -1), (1, 1))) + soft((x - 6, y - 1.24 * r), (x - 10, y - 1.16 * r), (x, y - 1.02 * r), (x + 10, y - 1.16 * r), (x + 6, y - 1.24 * r), w=4)


def balloonmorning():
    """They all went up at six, because of the air. One of them is a cow."""
    h = span(4) / 2; g = -470
    s = balloon(-470, 420, 230, 9, 1) + balloon(420, 560, 180, 7, 2) + balloon(0, 180, 130, 7) + balloon(760, 120, 140, 7, 1) + balloon(-850, 80, 84, 5, 2) + balloon(110, 720, 104, 5, 1) + balloon(-60, 540, 62, 5) + balloon(800, 780, 78, 5) + balloon(-800, 790, 88, 5) + balloon(-200, 830, 60, 5, 2) + balloon(560, 200, 56, 5) + balloon(-250, -30, 74, 5, 1)
    # the cow
    s += put(soft((-120, 40), (-130, 110), (-60, 150), (60, 150), (120, 120), (124, 50), (60, 20), (-60, 20), closed=True, w=6) + many(soft((x, 26), (x - 6, -20), (x + 14, -24), (x + 20, 24), w=5) for x in (-90, -50, 40, 80)) + ringed(150, 130, 40, 6, 14) + ringed(166, 116, 18, 4.6, 10, 0.7) + ringed(150, 142, 5, 4, 6) + line((126, 160), (116, 190), w=5) + line((164, 168), (176, 194), w=5) + soft((-70, 60), (-90, 100), (-50, 120), (-20, 90), closed=True, w=4.6) + soft((20, 80), (30, 120), (70, 116), (60, 76), closed=True, w=4.6) + soft((-122, 100), (-160, 90), (-156, 40), w=5) + soft((-10, 20), (0, 0), (16, 0), (24, 20), w=5), 300, 0, 0.95) + line((284, 6), (276, -50), w=3.4) + line((330, 6), (334, -50), w=3.4) + box(270, -92, 340, -50, 5) + put(ringed(0, 14, 11, 4.4, 8), 292, -46, 1) + put(ringed(0, 14, 11, 4.4, 8), 318, -46, 1)
    # the ground: hills, hedges, a church, one still being blown up, the crowd, the van that has to follow
    s += soft((-h, g + 210), (-600, g + 280), (-200, g + 200), (200, g + 270), (560, g + 190), (h, g + 210), w=6) + soft((-h, g + 80), (-560, g + 140), (-120, g + 90), (340, g + 150), (700, g + 90), (h, g + 80), w=6) + many(ringed(x, y, 15, 4, 8) for x, y in [(-900 + 34 * i, g + 220 + 10 * math.sin(i)) for i in range(9)] + [(220 + 34 * i, g + 256 - 9 * i) for i in range(9)]) + box(-420, g + 118, -330, g + 180, 5) + box(-330, g + 116, -290, g + 230, 5) + shape((-334, g + 230), (-310, g + 300), (-286, g + 230), w=5) + shape((-424, g + 180), (-376, g + 214), (-326, g + 180), w=5)
    s += line((-h, g), (h, g), w=8) + soft((-760, g + 20), (-740, g + 130), (-580, g + 176), (-380, g + 140), (-300, g + 70), (-380, g + 10), (-600, g + 6), closed=True, w=6.4) + many(soft((-310, g + 70), (-440, g + 70 + 80 * q), (-600, g + 74 + 90 * q), (-746, g + 74 + 40 * q), w=4) for q in (-0.6, 0.0, 0.6)) + put(box(-34, 0, 34, 50, 5), -230, g + 34, 1.0, turn=1.4) + soft((-250, g + 60), (-280, g + 84), (-300, g + 66), (-280, g + 54), w=5) + folk(g + 3, 1.4, (-820, 0.1, UP, "cap"), (-160, 0.1, HAUL, None, True), (-90, 0.2, UP), (20, 0.0, UP, "tall"), (90, 0.1, UP), (150, 0.1, OUT, None, True), (520, 0.3, UP, None, True), (590, 0.1, UP, "cone"), (840, 0.4, UP, None, True)) + folk(g + 3, 0.9, (55, 0.0, UP), (560, 0.0, UP))
    s += put(lorry(), 360, g + 3, 1.0) + put(dog(), 700, g + 3, 1.3) + put(tree(0, 0), 905, g + 3, 1.2)
    # under the hill: badgers in bed with the pillow over their ears, a fossil, an underground river with one very small boat
    b = -880; s += soft((-h, -640), (-600, -620), (-560, -720), (-300, -730), (-240, -600), (60, -580), (120, -720), (420, -730), (480, -620), (h, -640), w=6) + soft((-470, g), (-450, -540), (-430, -618), w=5) + soft((-410, g), (-400, -540), (-376, -618), w=5) + soft((-600, -620), (-420, -600), (-240, -600), w=5) + soft((60, -580), (300, -560), (480, -620), w=5)
    badger = soft((-60, 0), (-64, 30), (-10, 50), (44, 36), (60, 10), (40, 0), closed=True, w=5) + ringed(70, 22, 22, 5, 11, 0.8) + line((56, 34), (92, 22), w=3.6) + line((54, 16), (90, 14), w=3.6)
    s += put(badger, -450, -716, 1.15) + put(badger, -340, -722, 0.7, flip=True) + soft((-530, -712), (-470, -664), (-380, -664), w=4.4) + put(rabbit(), 200, -716, 1.0) + put(rabbit(), 330, -720, 1.0, flip=True) + table(266, -722, 60, 34) + many(ringed(x, -560 - 14 * (i % 2), 9, 4, 7) for i, x in enumerate(range(-860, -640, 44)))
    s += waves(-h, h, b + 40, 7, 10, 5.4) + put(shape((-60, 24), (-44, 0), (44, 0), (64, 26), w=5) + put(sitting(), -10, -8, 0.8) + line((20, 40), (50, -10), w=4), 0, b + 44, 1.0) + many(line((x, -760 + 20 * math.sin(x)), (x + 10, -810 + 30 * math.cos(x)), (x + 22, -758 + 20 * math.sin(x)), w=4.4) for x in range(-900, 900, 120)) + many(put(fish(), x, b + 6, 0.6) for x in (-600, -300, 380, 700)) + many(ringed(x, -650, r, 4.6, 12) + ringed(x, -650, r * 0.6, 3.8, 9) + ringed(x, -650, r * 0.25, 3.4, 6) for x, r in ((700, 40), (800, 26)))
    return tall(s, 4)


def musicfestival():
    """It has rained for two days. Nobody can hear the band and it is the best weekend of their lives."""
    h = span(4) / 2; g = -300
    # the stage
    s = line((-520, -60), (520, -60), w=8) + line((-520, -60), (-520, -160), w=6) + line((520, -60), (520, -160), w=6) + line((-520, -160), (520, -160), w=6) + many(line((-520 + 80 * i, -60), (-440 + 80 * i, -160), w=3.4) for i in range(13))
    s += many(line((x, -60), (x, 520), w=6) + line((x + 50 * q, -60), (x + 50 * q, 520), w=6) + many(line((x, -60 + 58 * i), (x + 50 * q, -2 + 58 * i), w=3.6) for i in range(10)) for x, q in ((-520, 1), (520, -1))) + soft((-580, 500), (-380, 640), (0, 700), (380, 640), (580, 500), w=8) + soft((-540, 500), (-360, 600), (0, 650), (360, 600), (540, 500), w=5) + many(line((-430 + 107 * i, 560 + 60 * math.sin(math.pi * (i + 0.7) / 9)), (-430 + 107 * i, 510), w=4) + shape((-450 + 107 * i, 470), (-410 + 107 * i, 470), (-420 + 107 * i, 510), (-440 + 107 * i, 510), w=4.6) for i in range(9))
    s += many(line((-430 + 107 * i, 462), (-430 + 107 * i + d, 250), w=3) for i, d in ((1, -60), (1, 20), (3, -50), (3, 40), (5, -40), (5, 50), (7, -20), (7, 60)))
    s += put(box(-150, 0, 150, 50, 5) + ringed(0, 90, 40, 6, 15) + ringed(-74, 104, 24, 5, 11, 0.7) + ringed(74, 104, 24, 5, 11, 0.7) + line((-110, 50), (-120, 160), w=4) + line((-150, 164), (-90, 156), w=5) + line((110, 50), (120, 160), w=4) + line((90, 156), (150, 164), w=5) + ringed(0, 176, 18, 5, 10) + line((-6, 150), (-60, 180), (-80, 136), w=5) + line((6, 150), (60, 190), (72, 230), w=5) + many(line((q * 8, 192), (q * 26, 214), w=4) for q in (-2, -1, 0, 1, 2)), 0, -56, 1.0)
    guitar = lambda x, y, k, f=False: put(man(0.7, ((8, 44), (24, 46))) + soft((-4, 26), (-16, 36), (-6, 48), (8, 40), (18, 46), (22, 34), (8, 28), closed=True, w=4.4) + line((16, 42), (56, 66), w=5) + soft((-10, 74), (-24, 60), (-20, 46), w=4) + soft((8, 88), (22, 78), (20, 62), w=4), x, y, k, flip=f)
    s += guitar(-300, -56, 1.9) + guitar(320, -56, 1.9, True) + put(man(0.3, UP), -110, -56, 1.9) + line((-60, -56), (-66, 90), w=4) + line((-66, 90), (-84, 104), w=6) + many(box(x, -60, x + 90, 40, 5) + ringed(x + 45, -12, 34, 5, 13) + box(x, 40, x + 90, 140, 5) + ringed(x + 45, 90, 34, 5, 13) + ringed(x + 45, 90, 12, 4, 8) + ringed(x + 45, -12, 12, 4, 8) for x in (-460, 370))
    # everybody, from behind, hands up; flags; one person on a pair of shoulders; the one in the horse's head
    rng = np.random.default_rng(5)
    for y, n, k in ((-230, 23, 0.95), (g - 10, 19, 1.2)):
        for i in range(n):
            x = -h + 2 * h * (i + 0.5) / n + rng.uniform(-10, 10); u = y + rng.uniform(0, 24)
            s += put(ringed(0, 60, 15, 4.6, 9) + soft((-26, 0), (-22, 36), (0, 44), (22, 36), (26, 0), w=5) + (line((-22, 32), (-34, 84), w=5) + line((22, 32), (30, 90), w=5) if i % 3 else line((22, 32), (36, 88), w=5)), x, u, k)
    s += put(man(0.2, UP), 170, -190, 1.1) + many(line((x, -260), (x + 14, 90 + d), w=4.4) + soft((x + 14, 90 + d), (x + 60, 104 + d), (x + 96, 86 + d), (x + 110, 40 + d), (x + 60, 50 + d), (x + 11, 34 + d), w=4.6) for x, d in ((-640, 60), (640, 120), (-760, -60), (780, 0)))
    # behind: the wheel, the tents, the queue, the rain
    s += ringed(760, 420, 150, 6, 30) + ringed(760, 420, 130, 4, 26) + many(line((760, 420), (760 + 150 * math.cos(a), 420 + 150 * math.sin(a)), w=3.6) + box(760 + 150 * math.cos(a) - 14, 420 + 150 * math.sin(a) - 34, 760 + 150 * math.cos(a) + 14, 420 + 150 * math.sin(a) - 8, 4) for a in np.arange(10) * TAU / 10) + line((760, 420), (690, 150), w=6) + line((760, 420), (830, 150), w=6)
    s += shape((-930, 170), (-930, 260), (-790, 400), (-650, 260), (-650, 170), w=6) + soft((-930, 260), (-896, 236), (-860, 260), (-826, 236), (-790, 260), (-756, 236), (-720, 260), (-686, 236), (-650, 260), w=5) + line((-790, 400), (-790, 450), w=5) + soft((-790, 450), (-764, 440), (-742, 450), (-744, 424), (-790, 424), w=4) + many(line((-790, 400), (x, 252), w=3.4) for x in (-860, -720)) + line((-h, 160), (-540, 150), w=5) + line((600, 150), (h, 160), w=5)
    s += cloud(-700, 760, 1.8) + cloud(-240, 850, 1.4) + cloud(260, 830, 1.6) + cloud(740, 800, 1.5) + many(line((x, y), (x - 14, y - 46), w=3.4) for x, y in [(-880 + 74 * i, 680 - 40 * (i % 3)) for i in range(5)] + [(-160 + 90 * i, 800 - 30 * (i % 2)) for i in range(4)] + [(640 + 60 * i, 710 - 36 * (i % 3)) for i in range(5)])
    # the field: tents as far as you like, mud, a tractor pulling a tractor, the lavatories, tea
    y = -580; s += soft((-h, y), (-600, y + 14), (-200, y - 12), (240, y + 14), (640, y - 10), (h, y), w=7)
    tent = lambda x, k, f=0: put(shape((-70, 0), (0, 96), (70, 0), w=5.4) + line((0, 96), (0, 0), w=4) + soft((0, 60), (-24, 20), (-30, 0), w=4) + line((-70, 0), (-92, -8), w=3) + line((70, 0), (92, -8), w=3), x, y + 4, k)
    dome = lambda x, k: put(soft((-80, 0), (-60, 64), (0, 88), (60, 64), (80, 0), w=5.4) + soft((-30, 0), (-20, 44), (0, 56), (20, 44), (30, 0), w=4.4) + soft((-60, 64), (0, 70), (60, 64), w=3.4), x, y + 4, k)
    s += tent(-840, 1.1) + dome(-660, 1.1) + tent(-500, 0.9) + dome(210, 1.0) + many(box(x, y + 2, x + 62, y + 140, 5) + box(x + 12, y + 2, x + 50, y + 112, 4) + soft((x, y + 140), (x + 31, y + 160), (x + 62, y + 140), w=5) for x in (400, 470, 540)) + folk(y + 4, 1.15, (640, 0.0, OUT, None, True), (690, 0.0, HAUL, None, True), (740, 0.1, OUT, "cone", True), (800, 0.0, OUT, None, True), (860, 0.1, UP, None, True), (-400, 0.9, UP), (-590, 0.1, UP))
    s += put(man(0.0, UP), -300, y - 10, 1.2, turn=1.3) + many(soft((x, y + 8), (x + 12, y + 40), (x + 24, y + 10), w=4) for x in (-330, -190)) + box(-130, y + 6, 90, y + 86, 5.4) + line((-150, y + 180), (110, y + 180), w=6) + line((-120, y + 86), (-120, y + 180), w=5) + line((80, y + 86), (80, y + 180), w=5) + many(soft((-150 + 52 * i, y + 180), (-124 + 52 * i, y + 158), (-98 + 52 * i, y + 180), w=4) for i in range(5)) + put(man(0.1, UP), -20, y + 40, 1.0) + many(ringed(-90 + 34 * i, y + 98, 9, 4, 7) for i in range(5) if i != 2)
    # and below the mud: wellingtons, a phone still ringing, the worms, who have their own opinion of the bass
    b = -890; s += soft((-h, -700), (-500, -684), (0, -712), (460, -688), (h, -700), w=5) + many(put(soft((-22, 90), (-20, 30), (-24, 0), (46, 0), (50, 20), (16, 34), (16, 90), closed=True, w=5) + line((-24, 10), (48, 10), w=3.6), x, yy, k, flip=f, turn=t) for x, yy, k, f, t in ((-780, -690, 0.9, False, 0.2), (-560, -680, 0.8, True, -0.4), (330, -690, 0.9, False, 0.5), (700, -690, 0.8, True, 0.1), (60, -690, 0.8, False, -0.2)))
    s += box(480, -680, 530, -600, 5) + box(488, -668, 522, -616, 3.6) + many(soft((544 + 16 * i, -668 + -4 * i), (556 + 18 * i, -640), (544 + 16 * i, -612 + 4 * i), w=3.8) for i in range(2)) + many(soft((x, yy), (x + 26, yy + 26), (x + 54, yy), (x + 82, yy + 24), (x + 110, yy + 6), w=8) + ringed(x + 118, yy + 12, 13, 5, 9) + line((x + 112, yy + 8), (x + 124, yy + 6), w=3) for x, yy in ((-860, -820), (-420, -800), (180, -830), (620, -800))) + many(soft((x + 126, yy + 26), (x + 140, yy + 50), (x + 160, yy + 40), w=4) for x, yy in ((-860, -820), (620, -800))) + line((-h, b), (h, b), w=6) + many(shape((x, b - 4), (x + 30, b + 26), (x + 70, b + 22), (x + 90, b - 4), w=4.4) for x in range(-900, 900, 300))
    s += guitar(-160, b + 3, 1.0) + put(soft((-44, 0), (-48, 40), (0, 56), (44, 34), (70, 16), (44, 0), closed=True, w=5) + ringed(44, 28, 9, 3.6, 7) + ringed(62, 30, 9, 3.6, 7), 20, b + 4, 1.1)
    return tall(s, 4)


BIGPICTURES = {"Highbridge": highbridge, "Drillrig": drillrig, "Giantskitchen": giantskitchen, "Cathedralworks": cathedralworks, "Colosseum": colosseum, "Templesteps": templesteps, "Allotments": allotments,
               "Scrapyard": scrapyard, "Balloonmorning": balloonmorning, "Musicfestival": musicfestival}
