"""Ten more tall pictures (see murals.py and premises.py): an ocean liner, an airport, a chocolate works, a doll's house, what is under the street, a water park,
an airship, a city at the bottom of the sea, a sorting office and a market up a hill."""
from __future__ import annotations

import math

import numpy as np

from .crosssections import many, rays
from .cutaways import cog
from .friezes import TAU, bird, horse, line, man, put, ringed, shape, soft, span, wheel
from .murals import cloud, fish, tall, waves
from .outsides import bed, gull
from .premises import lamp, rungs
from .storeys import box, chair, sitting
from .whereabouts import cat, mouse

UP = ((14, 60), (26, 74))
OUT = ((14, 44), (30, 46))


def folk(y, k, *who):
    """People along a floor: (x, step, arms, hat, facing left)."""
    return many(put(man(q[1] if len(q) > 1 else 0.3, q[2] if len(q) > 2 and q[2] else ((10, 34), (18, 44)), q[3] if len(q) > 3 else None), q[0], y, k, flip=len(q) > 4 and q[4]) for q in who)


def tree(x, y, k=1.0):
    return put(line((-6, 0), (-6, 70), w=5) + line((6, 0), (6, 70), w=5) + soft((-10, 70), (-60, 80), (-66, 130), (-30, 170), (20, 176), (62, 140), (56, 84), (10, 70), closed=True, w=5), x, y, k)


def table(x, y, w=80, h=46):
    return line((x - w / 2, y + h), (x + w / 2, y + h), w=5) + line((x - w / 2 + 10, y + h), (x - w / 2 + 10, y), w=4) + line((x + w / 2 - 10, y + h), (x + w / 2 - 10, y), w=4)


def oceanliner():
    """A great ship with her side off: the ballroom, the engine, the swimming bath that leans, and somebody who has come without a ticket."""
    h = span(4) / 2
    s = line((-820, 180), (-700, -330), (640, -330), (860, 200), w=9) + line((-820, 180), (860, 200), w=8) + many(line((x0, y), (x1, y), w=6) for x0, x1, y in ((-790, 815, 50), (-760, 770, -80), (-728, 710, -205)))
    s += line((-640, 184), (-600, 330), (520, 330), (560, 194), w=7) + line((-560, 330), (-530, 450), (420, 450), (450, 330), w=7)
    for x in (-380, -100, 180):                                        # three funnels
        s += line((x - 60, 450), (x - 84, 760), (x + 44, 760), (x + 68, 450), w=8) + line((x - 80, 700), (x + 48, 700), w=6) + soft((x - 30, 780), (x - 90, 830), (x - 60, 880), (x - 160, 930), w=6) + soft((x + 10, 780), (x - 30, 840), (x + 10, 900), (x - 70, 950), w=6)
    s += line((640, 190), (640, 760), w=6) + line((640, 760), (330, 452), w=3.6) + line((640, 760), (850, 206), w=3.6) + many(shape((640 + 0.62 * d, 760 - 0.98 * d - 6), (640 + 0.62 * d + 30, 760 - 0.98 * d - 44), (640 + 0.62 * d + 2, 760 - 0.98 * d - 56), w=4) for d in range(40, 480, 90))
    # sun deck, ballroom, cabins
    s += many(put(line((-40, 0), (-20, 26), (30, 22), (58, 56), w=5) + line((-10, 26), (-14, 0), w=4) + line((34, 24), (44, 0), w=4) + ringed(62, 72, 11, 4.6, 9) + line((-34, 14), (40, 40), w=5), x, 330, 1.0) for x in (-460, -320, 330)) + folk(330, 1.3, (-200, 0.4, UP), (-60, 0.2, OUT, "tall"), (70, 0.4), (200, 0.3, None, None, True))
    s += folk(188, 1.4, (-520, 0.2, OUT), (-468, 0.2, OUT, None, True), (-360, 0.5, UP), (-306, 0.5, UP, None, True), (-190, 0.2, OUT, "tall"), (-138, 0.2, OUT, None, True)) + lamp(-410, 328, 26) + lamp(-160, 328, 26) + put(shape((-50, 0), (-50, 74), (10, 74), (56, 50), (56, 40), (-50, 40), w=5) + line((-44, 40), (-44, 0), w=4) + line((46, 40), (46, 0), w=4) + line((-50, 74), (30, 130), w=4.4), 100, 190, 1.0) + put(sitting(), 0, 190, 1.0) + folk(190, 1.3, (220, 0.1, ((10, 60), (30, 50))), (290, 0.1, ((10, 60), (30, 40))), (360, 0.1, ((14, 34), (24, 60))))
    s += many(line((x, -80), (x, 50), w=5) for x in (-560, -330, -100, 130, 360, 590)) + many(put(bed(), x, -78, 1.0) for x in (-450, -215, 245)) + put(cat(), 20, -78, 0.9) + folk(-78, 1.25, (-660, 0.4, OUT, "cap"), (450, 0.1, UP), (510, 0.1, OUT, None, True), (690, 0.5, None, "cap"))
    # the bath, the kitchen, the engine, the hold
    s += line((-660, -92), (-660, -190), (-330, -190), (-330, -92), w=6) + line((-650, -108), (-340, -142), w=5) + put(soft((-40, 0), (0, 10), (40, 6), w=5) + ringed(52, 12, 11, 4.6, 9) + line((20, 8), (50, 36), w=4.4), -500, -130, 1.0) + folk(-202, 1.3, (-250, 0.2, UP, "cap"), (-120, 0.3, OUT, "cap"), (30, 0.4, OUT, "cap", True)) + table(-185, -204, 90, 50) + table(-40, -204, 100, 50) + many(put(soft((-16, 0), (-20, 26), (20, 26), (16, 0), closed=True, w=4.4) + soft((-6, 34), (4, 46), (-6, 58), w=3.6), x, -152, 1.0) for x in (-200, -60, -20))
    s += put(cog(0, 0, 44, 11), 200, -142, 1.0) + put(cog(0, 0, 32, 9, 0.3), 282, -150, 1.0) + line((60, -204), (60, -82), w=5) + folk(-203, 1.25, (370, 0.2, OUT, "cap"), (440, 0.6, OUT, None, True)) + shape((500, -204), (500, -110), (600, -110), (600, -204), w=5) + rays(550, -160, 10, 34, 8, 4)
    s += many(box(x, -328, x + 74, -328 + v, 5) + line((x, -328), (x + 74, -328 + v), w=3.6) for x, v in ((-640, 84), (-550, 60), (-460, 90), (300, 80), (390, 62))) + put(sitting(), -310, -328, 0.9) + many(put(mouse(), x, -326, 1.0) for x in (-220, -140)) + put(shape((-110, 0), (-110, 40), (-50, 50), (-20, 84), (60, 84), (90, 48), (130, 40), (130, 0), w=5) + ringed(-60, 0, 22, 5, 11) + ringed(78, 0, 22, 5, 11), 40, -304, 1.0)
    s += waves(-h, -764, -60, 11, 1.5, 7, 13) + waves(752, h, -60, 11, 1.5, 7, 13) + many(put(gull(0, 0), x, y, 1.1) for x, y in ((-760, 420), (-840, 560), (780, 880), (-640, 640)))
    # underneath: a whale who has been here before, and a very small fish with a very small ticket
    s += put(soft((-420, 30), (-300, 120), (0, 150), (270, 90), (330, 10), (240, -60), (0, -90), (-260, -40), closed=True, w=8) + soft((-420, 30), (-500, 110), (-560, 100), (-500, 40), (-560, -30), (-490, -20), (-420, 30), w=7) + soft((330, 0), (220, 10), (120, -40), (60, -86), w=5) + ringed(236, 50, 9, 5, 8) + soft((60, -70), (20, -150), (-50, -160), (-30, -80), w=6) + many(soft((150 - 50 * i, -28 - 14 * i), (110 - 50 * i, -52 - 10 * i), (70 - 50 * i, -72 - 6 * i), w=3.6) for i in range(3)), -120, -640, 1.0) + many(put(fish(), x, y, k, flip=f) for x, y, k, f in ((520, -560, 1.2, True), (660, -620, 1.2, True), (590, -690, 1.2, True), (780, -760, 1.0, True), (-760, -830, 1.4, False), (-560, -880, 1.1, False)))
    s += soft((-h, -940), (-500, -920), (0, -945), (500, -915), (h, -940), w=6) + many(soft((x, -935), (x + 24, -870), (x - 16, -810), (x + 10, -760), w=5) for x in (-880, -300, 380, 440, 860))
    return tall(s, 4)


def airport():
    """An airport: the tower, the queue, a bag that has been going round since Tuesday, and a man running."""
    h = span(4) / 2; g = -40
    s = line((-h, g), (h, g), w=7) + line((-h, 330), (-120, 330), (-60, 380), (h, 380), w=8) + line((-120, 330), (-120, g), w=5)
    plane = soft((-300, 20), (-260, 58), (-100, 66), (180, 62), (270, 36), (290, 10), (240, -16), (0, -26), (-200, -10), closed=True, w=8) + line((-250, 52), (-330, 150), (-270, 150), (-180, 64), w=7) + shape((20, 4), (-120, -96), (-60, -96), (100, 0), w=7) + many(ringed(x, 34, 9, 4.4, 8) for x in range(-150, 200, 38)) + line((222, 56), (236, 34), (276, 34), w=5)
    s += put(plane, -470, 780, 1.0, turn=0.24) + put(plane, 520, 640, 0.72, flip=True, turn=-0.05) + many(cloud(x, y, k) for x, y, k in ((60, 900, 1.2), (-800, 560, 1.0), (840, 860, 0.9), (180, 700, 0.8)))
    # the tower
    s += line((-760, g), (-740, 360), w=8) + line((-620, g), (-640, 360), w=8) + shape((-800, 360), (-840, 480), (-540, 480), (-580, 360), w=7) + shape((-850, 480), (-820, 510), (-560, 510), (-530, 480), w=6) + line((-690, 510), (-690, 600), w=5) + soft((-740, 590), (-690, 560), (-640, 590), w=5) + folk(364, 1.1, (-760, 0.1, UP, "cap"), (-690, 0.1, OUT), (-620, 0.1, UP, None, True))
    # upstairs: the shops, the queue, the machine that looks through you, the man who is late
    s += line((-120, 170), (h, 170), w=6) + folk(172, 1.35, (-60, 0.2, UP), (10, 0.3), (72, 0.2), (130, 0.3, OUT), (188, 0.2, None, "cap"), (246, 0.3)) + many(box(x, 172, x + 26, 206, 4) for x in (-92, 40, 100, 158)) + line((300, 172), (300, 290), (384, 290), (384, 172), w=6) + folk(172, 1.35, (340, 0.1, ((12, 74), (22, 92)))) + box(430, 200, 590, 270, 6) + line((400, 222), (640, 222), w=5) + put(ringed(0, 0, 16, 4.4, 9) + line((0, -16), (0, -34), w=4.4), 470, 248, 0.8) + put(cat(), 610, 224, 0.5) + folk(172, 1.4, (720, 1.4, ((20, 66), (40, 60)))) + box(742, 230, 790, 268, 4.6) + many(line((670 - 22 * i, 200 + 18 * i), (640 - 22 * i, 200 + 18 * i), w=4) for i in range(3))
    s += box(-80, 290, 230, 366, 5) + many(line((-60, y), (90, y), w=4) + line((120, y), (210, y), w=4) for y in (308, 328, 348))
    # downstairs: the bag going round
    t = np.arange(24) * TAU / 24
    s += line((-120, g + 6), (h, g + 6), w=4) + [(np.column_stack([260 + 300 * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** 0.6, g + 62 + 34 * np.sin(t)]), True, 6.0), (np.column_stack([260 + 210 * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** 0.6, g + 66 + 12 * np.sin(t)]), True, 4.6)]
    s += put(box(-36, 0, 36, 46, 5) + line((-14, 46), (-14, 60), (14, 60), (14, 46), w=4) + line((-36, 24), (36, 24), w=3.6), 60, g + 78, 1.0) + put(soft((-20, 0), (-26, 50), (0, 60), (26, 50), (20, 0), closed=True, w=5), 420, g + 78, 1.0) + folk(g + 6, 1.4, (-60, 0.1, OUT), (620, 0.1, ((12, 34), (10, 60)), None, True), (700, 0.1, OUT, "cap", True)) + put(sitting(), 800, g + 6, 1.2) + put(sitting(), 880, g + 6, 1.2, flip=True)
    # the field: a plane with its stairs, the little lorry, a rabbit, a hare
    s += put(plane, -330, -330, 1.5) + ringed(-470, -400, 26, 6, 12) + ringed(-60, -392, 22, 6, 12) + line((-470, -374), (-470, -350), w=5) + line((-60, -370), (-60, -350), w=5) + line((-20, -420), (60, -330), (80, -330), (80, -420), w=6) + many(line((-20 + 20 * i, -420 + 22 * i), (-4 + 20 * i, -420 + 22 * i), w=4) for i in range(4)) + folk(-420, 1.35, (130, 0.4, UP), (190, 0.4), (246, 0.4, None, "tall", True))
    s += line((-h, -426), (h, -426), w=7) + many(shape((x, -418), (x, -360), (x + 86, -360), (x + 86, -418), w=5) + ringed(x + 20, -416, 12, 4.6, 9) + ringed(x + 66, -416, 12, 4.6, 9) + many(box(x + 10 + 34 * j, -360, x + 38 + 34 * j, -334, 4) for j in range(2)) for x in (480, 590, 700)) + shape((810, -418), (810, -350), (850, -350), (860, -384), (900, -384), (900, -418), w=5) + ringed(830, -416, 14, 5, 9) + ringed(884, -416, 14, 5, 9)
    s += many(line((x, -500), (x + 90, -500), w=7) for x in range(-900, 900, 180)) + line((-h, -580), (h, -580), w=6) + put(plane, 380, -700, 0.9) + line((230, -740), (230, -768), w=5) + line((480, -734), (480, -768), w=5) + ringed(230, -782, 14, 5, 9) + ringed(480, -782, 14, 5, 9) + line((-h, -798), (h, -798), w=6)
    windsock = line((0, 0), (0, 150), w=5) + shape((0, 150), (110, 126), (110, 100), (0, 104), w=5) + line((40, 142), (40, 104), w=4) + line((76, 134), (76, 102), w=4)
    s += put(windsock, -640, -798, 1.1) + put(soft((-30, 0), (-44, 40), (-10, 56), (18, 50), (30, 66), (46, 60), (40, 36), (24, 0), closed=True, w=5) + soft((26, 64), (10, 120), (36, 70), w=4.4) + soft((36, 66), (40, 126), (46, 64), w=4.4) + ringed(-44, 20, 9, 4, 7), -360, -796, 1.0) + folk(-796, 1.4, (-820, 0.1, ((16, 74), (30, 96)), "cap"), (-150, 0.3, UP)) + many(soft((x, -798), (x + 6, -770), (x + 16, -760), w=4) + soft((x + 4, -798), (x - 2, -776), (x - 14, -766), w=4) for x in range(-880, 900, 160)) + many(soft((x, -880), (x + 50, -870), (x + 100, -884), w=5) for x in range(-860, 860, 210))
    return tall(s, 4)


def chocolateworks():
    """A chocolate works: beans in at the top, boxes out at the bottom, and one person in the middle whose job is to taste it."""
    h = span(4) / 2
    s = line((-640, -640), (-640, 520), w=9) + line((640, -640), (640, 520), w=9) + many(line((-640, y), (640, y), w=7) for y in (520, 250, -20, -320, -640)) + line((-h, -640), (h, -640), w=7)
    s += many(line((-640 + 213 * i, 520), (-640 + 213 * i, 640), (-640 + 213 * (i + 1), 520), w=7) for i in range(6)) + line((420, 580), (420, 830), w=8) + line((520, 540), (520, 830), w=8) + line((400, 830), (540, 830), w=7) + many(soft((470 + 40 * i, 850 + 40 * i), (440 + 40 * i, 890 + 40 * i), (490 + 50 * i, 920 + 34 * i), (530 + 50 * i, 880 + 40 * i), closed=True, w=5) for i in range(2))
    pod = soft((-60, 0), (-30, 26), (20, 26), (60, 0), (20, -26), (-30, -26), closed=True, w=5) + soft((-56, 0), (0, 10), (56, 0), w=3.8) + soft((-56, 0), (0, -10), (56, 0), w=3.8)
    s += many(put(pod, x, y, k, turn=t) for x, y, k, t in ((-800, 700, 1.1, 1.3), (-740, 560, 1.0, 1.8), (-860, 520, 0.9, 1.5))) + soft((-900, 960), (-840, 860), (-800, 780), w=7) + soft((-840, 860), (-760, 740), (-740, 630), w=5) + soft((-860, 900), (-900, 760), (-860, 590), w=5) + many(put(soft((0, 0), (60, 30), (120, 0), (60, -30), closed=True, w=5) + line((0, 0), (100, 0), w=3.6), x, y, 1.0, turn=t) for x, y, t in ((-840, 870, 0.4), (-820, 830, -0.3)))
    # the top floor: sacks, the roaster, the grinder
    sack = soft((-30, 0), (-40, 40), (-20, 70), (-26, 86), (24, 86), (18, 70), (38, 40), (30, 0), closed=True, w=5) + line((-20, 68), (18, 68), w=4)
    s += many(put(sack, x, y, 1.0) for x, y in ((-580, 254), (-500, 254), (-420, 254), (-540, 340), (-460, 340))) + folk(254, 1.4, (-320, 0.4, ((20, 66), (30, 80)))) + put(sack, -262, 330, 0.7, turn=0.4) + shape((-230, 440), (-90, 440), (-140, 360), (-180, 360), w=6) + ringed(-160, 320, 48, 7, 16) + rays(-160, 320, 0, 46, 6, 4) + many(soft((-190 + 30 * i, 256), (-200 + 30 * i, 270), (-180 + 30 * i, 282), w=4.4) for i in range(3)) + line((-110, 320), (0, 320), (0, 290), w=6) + ringed(60, 300, 44, 7, 14, 0.6) + ringed(60, 340, 44, 7, 14, 0.6) + put(cog(0, 0, 44, 11), 200, 330, 1.0) + put(cog(0, 0, 58, 13, 0.2), 296, 374, 1.0) + folk(254, 1.4, (420, 0.2, UP, "cap"), (520, 0.5, OUT, None, True)) + box(566, 260, 620, 330, 5)
    # the great vat, with somebody stirring and somebody tasting
    s += soft((-560, 200), (-560, 40), (-440, 0), (-160, 0), (-40, 40), (-40, 200), w=8) + soft((-560, 200), (-300, 222), (-40, 200), (-300, 178), closed=True, w=6) + waves(-540, -60, 150, 9, 4, 5) + line((-300, 330 - 90), (-330, 60), w=6) + many(ringed(x, y, r, 4.6, 9) for x, y, r in ((-440, 100, 14), (-380, 60, 10), (-200, 110, 16), (-130, 70, 11))) + soft((60, 250), (60, 160), (54, 120), w=8) + soft((90, 250), (90, 160), (96, 120), w=8) + shape((20, 110), (130, 110), (110, 0), (40, 0), w=5) + put(sitting(), 250, -16, 1.6) + put(line((0, 0), (40, 14), w=4.4) + ringed(50, 20, 12, 4.6, 8, 0.6), 306, 76, 1.0) + box(360, -16, 480, 60, 5) + many(box(372 + 36 * i, 62, 398 + 36 * i, 86, 4.4) for i in range(3)) + folk(-16, 1.5, (560, 0.1, ((14, 34), (24, 62)), None, True))
    # the line: moulds, rabbits, a machine that puts the nut on, a gap in the rabbits
    rabbit = soft((-26, 0), (-34, 40), (-14, 64), (14, 64), (32, 40), (26, 0), closed=True, w=5) + ringed(0, 82, 20, 4.8, 10) + soft((-10, 98), (-22, 144), (-2, 102), w=4.6) + soft((10, 98), (22, 144), (2, 102), w=4.6)
    s += line((-600, -190), (600, -190), w=6) + many(ringed(x, -206, 13, 4.6, 8) for x in range(-580, 600, 96)) + many(put(rabbit, x, -186, 0.72) for x in (-540, -450, -360, -180, 0, 90, 180)) + shape((-140, -24), (-40, -24), (-60, -70), (-120, -70), w=5) + ringed(-90, -94, 9, 4.6, 8) + folk(-318, 1.4, (-480, 0.1, UP), (-300, 0.1, UP, "cap"), (60, 0.1, UP), (260, 0.1, UP, "cap")) + shape((330, -186), (330, -40), (470, -40), (470, -186), w=6) + ringed(400, -110, 34, 5, 12) + line((400, -110), (420, -84), w=4.4) + many(box(500 + 44 * i, -186, 536 + 44 * i, -156, 4.4) for i in range(2))
    # packing, and the van; outside, everybody who can smell it
    heart = soft((0, -30), (40, 10), (28, 36), (0, 20), (-28, 36), (-40, 10), closed=True, w=5)
    s += many(box(-600 + 90 * i, -636 + 62 * j, -520 + 90 * i, -578 + 62 * j, 5) + put(heart, -560 + 90 * i, -606 + 62 * j, 0.5) for j in range(3) for i in range(4 - j)) + folk(-636, 1.45, (-180, 0.3, ((20, 60), (34, 60))), (-20, 0.2, UP, "cap", True)) + box(-150, -560, -100, -520, 4.6) + shape((90, -606), (90, -440), (330, -440), (330, -606), w=7) + shape((330, -606), (330, -480), (400, -480), (430, -540), (430, -606), w=6) + ringed(150, -612, 28, 6, 12) + ringed(370, -612, 28, 6, 12) + put(heart, 210, -520, 1.4) + put(mouse(), 540, -636, 1.3)
    nose = lambda x, k, f=False, hat=None: put(man(0.1, ((8, 40), (14, 34)), hat), x, -638, k, flip=f) + soft((x + (-30 if f else 30), -500), (x + (-60 if f else 60), -470), (x + (-40 if f else 40), -440), w=4)
    s += nose(-880, 1.4) + nose(-800, 0.8) + nose(-720, 1.5, hat="tall") + nose(740, 1.4, True) + nose(810, 0.8, True) + nose(880, 1.5, True, "cap")
    s += line((-h, -760), (h, -760), w=6) + many(line((x, -760), (x + 70, -760), w=8) for x in range(-880, 880, 176)) + many(put(rabbit, x, -930 + 26 * (i % 2), 0.9, flip=i % 2 == 0) for i, x in enumerate(range(-800, 840, 200))) + soft((-h, -940), (0, -950), (h, -940), w=5)
    s += cloud(60, 850, 1.1) + cloud(-420, 800, 0.9) + put(gull(0, 0), 760, 760, 1.2)
    return tall(s, 4)


def dollshouse():
    """A doll's house with the front open. Everybody is where they were put, except one."""
    s = line((-560, -520), (-560, 420), w=9) + line((560, -520), (560, 420), w=9) + shape((-640, 420), (0, 860), (640, 420), w=9) + many(line((-560, y), (560, y), w=7) for y in (110, -210)) + line((-600, -520), (600, -520), w=9) + line((0, -520), (0, 420), w=6) + line((260, 602), (260, 800), (350, 800), (350, 540), w=7)
    s += line((-560, 420), (-900, 480), (-900, -590), (-560, -520), w=8) + line((560, 420), (900, 480), (900, -590), (560, -520), w=8) + many(shape((e * 610, y), (e * 730, y + 12 * u), (e * 730, y + 170 + 16 * u), (e * 610, y + 170), w=5) + line((e * 670, y + 4 * u), (e * 670, y + 174 + 6 * u), w=4) + line((e * 610, y + 85), (e * 730, y + 95 + 6 * u), w=4) for e in (-1, 1) for y, u in ((190, 1), (-120, 0), (-440, -1))) + many(ringed(e * 820, y, 26, 5, 10) + soft((e * 820, y - 26), (e * 836, y - 90), (e * 810, y - 160), w=4.4) for e in (-1, 1) for y in (340, 20, -300))
    # the attic: a trunk, a horse, a ghost
    s += put(shape((-60, 0), (-60, 50), (60, 50), (60, 0), w=5) + soft((-60, 50), (-50, 84), (50, 84), (60, 50), w=5) + box(-10, 40, 10, 60, 4), -240, 424, 1.0) + put(horse(1), 60, 440, 0.95) + soft((-30, 440), (60, 420), (150, 440), w=6) + put(soft((-40, 0), (-44, 90), (0, 130), (44, 90), (40, 0), (24, 16), (8, 0), (-8, 16), (-24, 0), closed=True, w=5) + ringed(-14, 90, 6, 4, 7) + ringed(14, 90, 6, 4, 7) + ringed(0, 66, 8, 4, 7), 0, 650, 0.9) + ringed(-130, 560, 30, 5, 12) + line((-160, 560), (-100, 560), w=4) + line((-130, 530), (-130, 590), w=4)
    peg = lambda dress=True, arms=1: ringed(0, 128, 24, 5, 12) + many(ringed(e * 9, 130, 2.6, 3.4, 5) for e in (-1, 1)) + soft((-8, 118), (0, 113), (8, 118), w=3.6) + (shape((-14, 104), (14, 104), (46, 24), (-46, 24), w=5) if dress else box(-20, 40, 20, 104, 5)) + line((-14, 24 if dress else 40), (-14, 0), w=5) + line((14, 24 if dress else 40), (14, 0), w=5) + line((-16, 98), (-50, 98 - 30 * arms), w=5) + line((16, 98), (50, 98 - 30 * arms), w=5)
    # bedroom, bathroom
    s += put(bed(), -420, 114, 1.7) + many(line((x, 116), (x, 330), w=5) for x in (-524, -316)) + soft((-534, 330), (-420, 370), (-306, 330), w=6) + put(peg(), -150, 114, 1.1) + box(-90, 114, -20, 250, 5) + ringed(-55, 300, 34, 5, 12) + put(soft((-110, 90), (-100, 20), (-70, 0), (70, 0), (100, 20), (110, 90), w=6) + line((-120, 90), (120, 90), w=6) + line((-70, 0), (-84, -22), w=5) + line((70, 0), (84, -22), w=5) + ringed(-60, 124, 22, 5, 11) + many(ringed(x, y, r, 4.4, 8) for x, y, r in ((0, 104, 14), (30, 118, 18), (60, 104, 12), (20, 150, 10), (50, 170, 8))), 170, 138, 1.0) + put(shape((-34, 0), (-24, 60), (24, 60), (34, 0), w=5) + box(-34, 70, 34, 150, 5) + soft((-40, 60), (0, 74), (40, 60), w=5), 420, 114, 1.0) + lamp(160, 418, 40) + lamp(-200, 418, 40)
    # the sitting room, the dining room
    s += box(-520, -204, -400, -90, 6) + soft((-490, -200), (-460, -120), (-430, -200), w=5) + line((-540, -84), (-380, -84), w=6) + box(-500, -60, -420, 20, 5) + put(soft((-80, 0), (-90, 70), (-60, 80), (-56, 40), (56, 40), (60, 80), (90, 70), (80, 0), closed=True, w=5.4) + soft((-60, 80), (-50, 120), (50, 120), (60, 80), w=5.4), -230, -204, 1.0) + put(peg(False), -230, -150, 0.85) + put(cat(), -100, -204, 1.0) + lamp(-230, 108, 50) + table(280, -204, 260, 84) + many(put(chair(), x, -204, 1.35, flip=f) for x, f in ((110, False), (450, True))) + put(peg(), 110, -154, 0.85) + put(peg(False), 450, -154, 0.85) + put(soft((-60, 0), (-50, 40), (0, 56), (50, 40), (60, 0), w=5) + line((-76, 0), (76, 0), w=5), 280, -118, 1.0) + rays(280, 40, 16, 50, 8, 4.4) + line((280, 108), (280, 58), w=4)
    # the kitchen, the hall with the stairs, and the one who is not where he was put
    s += box(-530, -516, -410, -390, 6) + many(ringed(x, -372, 16, 5, 9, 0.5) for x in (-500, -440)) + box(-516, -500, -424, -430, 5) + many(line((-370 + 60 * i, -330), (-370 + 60 * i, -300), w=4) + ringed(-370 + 60 * i, -350, 18, 4.8, 9) for i in range(3)) + line((-400, -300), (-210, -300), w=5) + put(peg(), -290, -516, 1.1) + table(-120, -516, 150, 70) + put(soft((-30, 0), (-40, 26), (0, 40), (40, 26), (30, 0), closed=True, w=5), -120, -444, 1.0)
    s += line((20, -516), (60, -516), (60, -466), (110, -466), (110, -416), (160, -416), (160, -366), (210, -366), (210, -316), (260, -316), (260, -266), (310, -266), (310, -212), w=6) + line((60, -390), (300, -150 - 70), w=5) + box(400, -516, 520, -290, 6) + ringed(500, -410, 7, 4.4, 7)
    s += put(line((0, 0), (0, 420), w=5) + line((44, 0), (44, 420), w=5) + many(line((0, y), (44, y), w=4) for y in range(30, 420, 42)), 700, -940, 1.0) + put(peg(False, -1.4), 722, -800, 1.0)
    # the floor of the room it stands in: bricks, a ball, a train, a real cat's paw
    s += line((-900, -940), (640, -940), w=7) + line((-520, -520), (-520, -640), w=6) + line((520, -520), (520, -640), w=6) + line((-600, -640), (600, -640), w=7) + line((-560, -640), (-560, -940), w=7) + line((560, -640), (560, -940), w=7) + many(box(x, y, x + 74, y + 74, 5) for x, y in ((-470, -936), (-390, -936), (-430, -858))) + ringed(-433, -899, 16, 5, 3) + ringed(-353, -899, 18, 5, 10) + ringed(-160, -870, 66, 6, 18) + soft((-226, -870), (-160, -846), (-94, -870), w=5) + soft((-160, -804), (-136, -870), (-160, -936), w=5)
    s += put(shape((-60, 24), (-60, 60), (0, 60), (0, 90), (50, 90), (50, 24), w=5) + line((-44, 60), (-44, 84), w=6) + many(ringed(x, 14, 14, 4.8, 9) for x in (-44, -6, 34)), 90, -938, 1.1) + many(put(box(-44, 24, 44, 66, 5) + ringed(-24, 14, 14, 4.8, 9) + ringed(24, 14, 14, 4.8, 9), x, -938, 1.1) for x in (212, 330)) + soft((900, -760), (820, -800), (800, -850), (830, -880), (880, -870), w=7) + many(line((812 + 16 * i, -862 - 5 * i), (806 + 16 * i, -884 - 5 * i), w=4.4) for i in range(3))
    return tall(s, 4)


def sewers():
    """What is under the street, all the way down: pipes, a train, a river, and somebody's lost ring."""
    h = span(4) / 2; g = 420
    s = line((-h, g), (-130, g), w=8) + line((-40, g), (h, g), w=8) + line((-130, g), (-130, -20), w=6) + line((-40, g), (-40, -20), w=6) + rungs(-105, -20, g, 40, 30) + soft((-150, g + 26), (-40, g + 60), (30, g + 30), w=6) + put(man(0, ((14, 60), (22, 76)), "cap"), -88, 210, 1.3)
    # the street
    for x, w, t in ((-900, 170, 380), (-710, 150, 300), (240, 190, 430), (450, 160, 330), (630, 220, 400)):
        s += box(x, g, x + w, g + t, 6) + many(box(x + 22 + 48 * i, g + 90 + 78 * j, x + 48 + 48 * i, g + 134 + 78 * j, 4.4) for i in range(int((w - 30) // 48)) for j in range(int((t - 110) // 78)))
    s += line((-530, g), (-530, g + 170), (-480, g + 190), w=5) + ringed(-474, g + 176, 14, 5, 9) + put(shape((-150, 24), (-150, 70), (-90, 76), (-60, 120), (50, 120), (90, 74), (140, 66), (140, 24), w=6) + ringed(-86, 24, 26, 6, 12) + ringed(86, 24, 26, 6, 12) + line((0, 120), (0, 74), w=4) + line((-80, 74), (84, 74), w=4), -330, g, 1.1) + folk(g, 1.4, (20, 0.4, OUT), (90, 0.4, None, "tall"), (160, 0.3, None, None, True)) + many(cloud(x, y, k) for x, y, k in ((-420, 850, 1.0), (40, 900, 1.2))) + ringed(-160, 860, 50, 6, 16)
    # pipes and wires, the dog's bone, the cellar with a party in it
    s += many(line((-h, y), (-130, y), w=w) + line((-40, y), (h, y), w=w) for y, w in ((340, 5), (300, 7), (276, 7))) + line((330, 300), (330, 200), (520, 200), w=7) + line((354, 276), (354, 224), (520, 224), w=7) + many(ringed(x, 288, 20, 5, 10) for x in (-600, 180, 700)) + soft((-700, 276), (-690, 240), (-700, 224), (-712, 240), (-700, 276), w=4) + many(soft((-700, 200 - 40 * i), (-706, 186 - 40 * i), (-700, 176 - 40 * i), (-694, 186 - 40 * i), closed=True, w=4) for i in range(3))
    s += put(ringed(-34, 8, 11, 4.6, 8) + ringed(-34, -8, 11, 4.6, 8) + ringed(34, 8, 11, 4.6, 8) + ringed(34, -8, 11, 4.6, 8) + line((-26, 6), (26, 6), w=4) + line((-26, -6), (26, -6), w=4), 90, 370, 0.9) + box(540, 60, 880, 250, 6) + folk(62, 1.3, (600, 0.5, UP), (660, 0.5, UP, None, True), (740, 0.5, UP), (820, 0.5, UP, "cone", True)) + many(line((x, 250), (x + 24, 226), (x + 48, 250), w=4) for x in range(560, 860, 56))
    # the brick arch and the river, with a boat on it and what lives there
    s += line((-h, -20), (-130, -20), w=6) + line((-40, -20), (h, -20), w=6)
    s += many(soft((x - 280, -330), (x - 280, -170), (x - 150, -60), (x + 150, -60), (x + 280, -170), (x + 280, -330), w=8) for x in (-560, 90, 740)) + waves(-h, h, -300, 9, 12, 6) + line((-h, -370), (h, -370), w=7)
    rat = soft((-34, 0), (-40, 24), (-10, 38), (24, 28), (52, 6), (36, 0), closed=True, w=4.8) + ringed(18, 36, 10, 4.2, 8) + soft((-36, 6), (-70, 0), (-96, 20), w=4) + ringed(34, 14, 2.6, 3.4, 5)
    s += put(soft((-120, 40), (-80, 0), (80, 0), (120, 40), closed=True, w=6), -560, -310, 1.0) + folk(-296, 1.35, (-590, 0.1, ((14, 60), (30, 80)), "cap")) + line((-550, -190), (-480, -330), w=5) + put(lamp(0, 0, 10), -470, -150, 0.7) + put(sitting(), -520, -300, 0.7) + put(soft((-190, 0), (-100, 30), (40, 34), (110, 24), (200, 40), (210, 20), (120, 0), (40, -4), closed=True, w=6) + many(shape((-120 + 40 * i, 30), (-100 + 40 * i, 56), (-80 + 40 * i, 32), w=4.4) for i in range(5)) + ringed(130, 38, 9, 4.4, 8) + many(shape((130 + 18 * i, 18), (138 + 18 * i, 4), (146 + 18 * i, 20), w=3.6) for i in range(4)), 90, -290, 1.0) + many(put(rat, x, y, 1.0, flip=f) for x, y, f in ((680, -200, False), (800, -200, True))) + line((620, -204), (870, -204), w=5) + ringed(740, -180, 18, 4.6, 5)
    # the underground train
    s += soft((-h, -400), (-600, -396), (0, -404), (600, -396), (h, -400), w=6) + put(shape((-820, 0), (-820, 170), (640, 170), (720, 120), (740, 0), w=7) + many(box(-790 + 160 * i, 70, -690 + 160 * i, 140, 5) for i in range(9)) + many(ringed(x, -6, 22, 5, 10) for x in (-740, -640, -260, -160, 240, 340, 640)) + many(line((x, 0), (x, 170), w=5) for x in (-340, 150)), 40, -590, 1.0) + many(put(ringed(0, 0, 18, 4.8, 9), x, -480, 1.0) for x in (-700, -540, -380, -60, 100, 260, 420)) + line((-h, -620), (h, -620), w=7) + line((-h, -640), (h, -640), w=4)
    # and then clay, old things, and older things
    s += many(soft((-h, y), (-500, y + a), (0, y - a), (500, y + a), (h, y), w=5) for y, a in ((-700, 12), (-870, -14))) + put(ringed(0, 0, 30, 5.4, 13) + ringed(0, 0, 21, 4, 11) + shape((-14, 30), (0, 54), (14, 30), (0, 22), w=4.6), 560, -770, 1.0) + rays(560, -760, 64, 86, 8, 4) + put(soft((-26, 0), (-44, 60), (-14, 90), (-18, 116), (18, 116), (14, 90), (44, 60), (26, 0), closed=True, w=5) + line((-40, 54), (40, 54), w=4), -700, -840, 1.0) + put(ringed(0, 60, 36, 5.4, 13) + ringed(-13, 64, 8, 4.4, 8) + ringed(13, 64, 8, 4.4, 8) + box(-18, 10, 18, 28, 4.4), -420, -850, 1.0) + put(line((-10, 0), (0, 130), (10, 0), w=5) + line((-28, 0), (28, 0), w=5) + line((0, 0), (0, -34), w=6), -160, -800, 0.9, turn=2.2)
    t = np.linspace(0, 4.6 * math.pi, 34)
    s += line(*[(250 + 74 * math.exp(-0.13 * a) * math.cos(a), -800 + 74 * math.exp(-0.13 * a) * math.sin(a)) for a in t], w=5) + many(put(ringed(0, 0, 13, 4.4, 5), x, -930, 1.0) for x in (-800, -520, -240, 60, 340, 620, 860)) + many(put(rat, x, -696, 0.8, flip=f) for x, f in ((-40, False), (760, True)))
    return tall(s, 4)


def waterpark():
    """A water park: six ways down, one way up, and the man who has been told not to dive."""
    h = span(4) / 2
    s = many(line((x, -420), (x, 800), w=7) for x in (-90, 90)) + many(line((-90, y), (90, y + 110), w=5) + line((90, y + 110), (-90, y + 220), w=5) for y in range(-420, 660, 220)) + line((-150, 800), (150, 800), w=8) + many(line((x, 800), (x, 860), w=4.4) for x in range(-140, 150, 40)) + line((-150, 860), (150, 860), w=5) + shape((-170, 890), (0, 980), (170, 890), w=6)
    s += folk(804, 1.2, (-80, 0.1, UP), (0, 0.2), (70, 0.2, UP)) + many(put(man(0.8), -40 + 80 * (i % 2), y + 30, 1.0, flip=i % 2 == 1) for i, y in enumerate(range(-380, 700, 120)))
    # the big curly one on the left, the straight one, the wavy one, the bowl
    t = np.linspace(0, 1, 90)
    def flume(x, y, w=44):
        p = np.column_stack([x, y]); d = np.gradient(p, axis=0); n = np.column_stack([-d[:, 1], d[:, 0]]); n /= np.linalg.norm(n, axis=1, keepdims=True)
        return [(p + n * w / 2, False, 6.0), (p - n * w / 2, False, 6.0)], p
    curl, p = flume(-150 - 420 * t - 170 * np.sin(TAU * 3 * t), 780 - 1130 * t - 60 * np.sin(TAU * 3 * t + math.pi / 2) + 60)
    s += curl + many(put(ringed(16, 26, 10, 4.4, 9) + line((14, 16), (-6, 2), (-40, 8), w=5) + line((10, 14), (30, 40), w=4), p[i][0], p[i][1], 1.0, flip=True) for i in (14, 40, 66))
    drop, p = flume(150 + 230 * t ** 0.8 + 120 * t ** 6, 790 - 1150 * (1 - (1 - t) ** 1.5), 40); s += drop + put(ringed(0, 60, 11, 4.6, 9) + line((0, 48), (0, 0), (-6, -40), w=5) + line((0, 40), (-26, 70), w=4.4) + line((0, 40), (26, 70), w=4.4), p[40][0], p[40][1], 1.0)
    wavy, p = flume(120 + 640 * t, 560 - 880 * t + 60 * np.sin(TAU * 3 * t), 46); s += wavy + many(ringed(p[i][0], p[i][1] + 14, 24, 5, 11, 0.6) + ringed(p[i][0], p[i][1] + 40, 10, 4.4, 8) for i in (20, 48, 76)) + many(line((p[i][0], p[i][1] - 40), (p[i][0], -420), w=5) for i in (30, 60))
    s += many(line((x, y), (x, -420), w=5) for x, y in ((-330, 330), (-560, 60)))
    # the pool: lengths, a ring, a crocodile that is only a crocodile full of air
    s += line((-900, -420), (-860, -420), (-860, -790), (-300, -790), (0, -640), (860, -640), (860, -420), (900, -420), w=9) + waves(-856, 856, -440, 9, 12, 6) + many(ringed(x, -432, 34, 6, 13, 0.5) + ringed(x, -392, 13, 4.8, 9) + line((x - 12, -408), (x - 34, -430), w=4.4) + line((x + 12, -408), (x + 34, -430), w=4.4) for x in (180, 660)) + put(soft((-190, 0), (-100, 30), (40, 34), (110, 24), (200, 40), (210, 20), (120, 0), (40, -4), closed=True, w=6) + ringed(130, 38, 9, 4.4, 8) + many(shape((-120 + 40 * i, 30), (-100 + 40 * i, 56), (-80 + 40 * i, 32), w=4.4) for i in range(5)), 410, -436, 0.9) + put(man(0.2, UP), 400, -410, 1.0)
    swim = soft((-60, 0), (-20, 8), (20, 4), w=6) + ringed(38, 10, 12, 4.8, 9) + line((16, 6), (40, 34), (66, 20), w=4.8) + line((-60, 0), (-92, 14), w=4.8) + line((-60, 0), (-90, -14), w=4.8)
    s += many(put(swim, x, y, k, flip=f) for x, y, k, f in ((-640, -520, 1.2, False), (-420, -600, 1.2, True), (-660, -690, 1.2, False), (240, -550, 1.1, True))) + many(ringed(x, y, r, 4, 7) for x, y, r in ((-560, -480, 9), (-740, -650, 9), (-730, -620, 12), (120, -500, 9))) + many(line((x, -786), (x + 50, -786), w=8) for x in range(-820, -320, 90))
    # who has been told
    s += line((-900, -420), (-900, -180), w=7) + line((-900, -180), (-760, -180), w=8) + put(man(0, ((14, 60), (24, 86))), -780, -176, 1.4) + put(chair(), 880, -418, 2.2, flip=True) + put(sitting(), 876, -390, 1.5, flip=True) + soft((806, -270), (780, -250), (756, -262), w=5) + many(line((740, -250 + 14 * i), (706, -250 + 24 * i), w=4) for i in (-1, 0, 1))
    s += ringed(720, 780, 66, 7, 18) + rays(720, 780, 84, 130, 12, 5) + cloud(-640, 880, 1.1) + many(put(gull(0, 0), x, y, 1.1) for x, y in ((420, 860), (520, 720)))
    s += line((-h, -880), (h, -880), w=6) + many(put(line((0, 0), (0, 6), w=4) + soft((-20, 0), (-24, 30), (20, 30), (16, 0), closed=True, w=4.6), x, -878, 1.0) for x in (-840, 300)) + put(shape((-60, 0), (60, 0), (50, 46), (-50, 46), w=5) + line((-40, 46), (-40, 110), w=4.4) + line((40, 46), (40, 110), w=4.4) + shape((-70, 110), (0, 150), (70, 110), w=5), -40, -878, 1.0) + folk(-878, 1.2, (-600, 0.4, UP), (-540, 0.3), (60, 0.2, OUT, None, True), (130, 0.3), (190, 0.2, None, None, False), (560, 0.5, UP), (620, 0.5, UP, None, True)) + many(line((x, -940), (x + 60, -940), w=6) for x in range(-880, 880, 130))
    return tall(s, 4)


def airship():
    """An airship on a Thursday: the cells, the cat-walk, dinner, and the world going by underneath."""
    h = span(4) / 2; c = 420
    a = np.linspace(0, TAU, 45)[:-1]
    hull = [(np.column_stack([880 * np.cos(a), c + 330 * np.sin(a) * (1 - 0.12 * np.cos(a))]), True, 9.0)]
    s = hull + many(soft((x, c + 0.99 * 330 * math.sqrt(1 - (x / 880) ** 2) * (1 - 0.12 * x / 880)), (x + 34, c), (x, c - 0.99 * 330 * math.sqrt(1 - (x / 880) ** 2) * (1 - 0.12 * x / 880)), w=5, n=5) for x in (-640, -400, -160, 80, 320, 560)) + line((-830, c - 130), (820, c - 130), w=6) + line((-800, c - 170), (790, c - 170), w=6) + many(line((x, c - 170), (x + 40, c - 130), (x + 80, c - 170), w=3.8) for x in range(-780, 740, 80))
    s += shape((-800, c + 130), (-930, c + 330), (-760, c + 330), (-600, c + 240), w=7) + shape((-800, c - 130), (-930, c - 330), (-760, c - 330), (-600, c - 240), w=7) + line((-845, c + 90), (-930, c + 60), (-930, c - 60), (-845, c - 90), w=7)
    s += many(ringed(x, c + 60, r, 6, 20) for x, r in ((-520, 86), (-280, 98), (-40, 104), (200, 98), (440, 90))) + folk(c - 128, 1.25, (-560, 0.4, UP, "cap"), (-140, 0.4, OUT, "cap"), (100, 0.6), (380, 0.4, UP, "cap", True)) + rungs(620, c - 130, c + 160, 40, 28)
    # the cabin underneath
    s += shape((-440, 108), (-400, -190), (380, -190), (480, -70), (470, 112), w=8) + line((-420, -40), (474, -40), w=6) + many(line((x, -190), (x, -40), w=5) for x in (-180, 90)) + many(line((x, -40), (x, 106), w=5) for x in (-120, 240))
    s += put(sitting(), -340, -36, 1.2) + table(-270, -38, 70, 60) + put(sitting(), -196, -36, 1.2, flip=True) + ringed(-270, 44, 12, 4.4, 8, 0.6) + folk(-37, 1.3, (-70, 0.4, ((16, 64), (28, 72)), "tall")) + ringed(-30, 66, 20, 4.6, 10, 0.4) + put(sitting(), 40, -36, 1.2) + table(110, -38, 70, 60) + put(sitting(), 184, -36, 1.2, flip=True) + folk(-37, 1.35, (300, 0.1, OUT, "cap")) + ringed(372, 20, 32, 5, 12) + rays(372, 20, 0, 40, 8, 4) + line((372, -12), (372, -38), w=5)
    s += put(bed(), -320, -186, 1.1) + put(cat(), -220, -186, 0.7) + folk(-187, 1.25, (-120, 0.2, UP, "cap"), (10, 0.3, OUT, "cap", True)) + table(-50, -188, 90, 50) + soft((-70, -136), (-60, -110), (-40, -110), (-30, -136), closed=True, w=4.6) + put(sitting(), 180, -186, 1.1) + many(ringed(x, -110, 20, 4.8, 9) for x in (290, 350))
    s += many(put(soft((-60, 0), (-40, 26), (30, 26), (54, 0), (30, -26), (-40, -26), closed=True, w=6) + line((60, 60), (60, -60), w=6) + line((-10, 26), (0, 90), w=5), x, y, 1.0) for x, y in ((-620, 60), (640, 70)))
    s += put(gull(0, 0), 760, -60, 1.1) + put(gull(0, 0), 850, -130, 1.0) + many(cloud(x, y, k) for x, y, k in ((-760, -120, 1.1), (720, -260, 1.2), (-560, -310, 0.9), (560, 880, 1.0), (-300, 900, 1.2)))
    s += put(line((0, 0), (0, -200), w=4) + shape((-34, -200), (34, -200), (34, -160), (-34, -160), w=5) + ringed(0, -140, 11, 4.4, 8), 100, -192, 1.0)
    # underneath: a town, a church, a river, a field of cows looking up
    g = -640
    s += soft((-h, g + 10), (-560, g + 50), (-200, g), (200, g + 10), (600, g + 60), (h, g + 10), w=8)
    for x, w, t in ((-420, 90, 90), (-310, 80, 120), (-60, 90, 100), (50, 80, 80), (150, 90, 124)):
        s += box(x, g, x + w, g + t, 5) + shape((x - 10, g + t), (x + w / 2, g + t + 54), (x + w + 10, g + t), w=5) + box(x + 18, g + 40, x + 38, g + 64, 4) + box(x + w - 38, g + 40, x + w - 18, g + 64, 4)
    s += box(-210, g, -130, g + 130, 6) + shape((-216, g + 130), (-170, g + 290), (-124, g + 130), w=6) + line((-170, g + 290), (-170, g + 320), w=4.4) + line((-182, g + 306), (-158, g + 306), w=4.4)
    cow = soft((-60, 40), (-56, 76), (0, 80), (50, 78), (54, 42), closed=True, w=5) + soft((50, 74), (66, 110), (86, 118), (96, 104), (74, 84), closed=True, w=4.8) + many(line((x, 42), (x, 0), w=5) for x in (-50, -34, 30, 46)) + ringed(-14, 60, 13, 4.4, 8) + soft((-60, 70), (-76, 50), (-72, 24), w=4)
    s += many(put(cow, x, y, 0.95, flip=f) for x, y, f in ((-820, g + 26, False), (-640, g + 44, False), (560, g + 56, True), (740, g + 42, True))) + many(tree(x, y, 0.7) for x, y in ((-520, g + 40), (320, g + 24), (430, g + 40), (890, g + 16)))
    s += soft((-h, -760), (-500, -730), (0, -790), (500, -750), (h, -760), w=6) + soft((-h, -870), (-500, -840), (0, -900), (500, -860), (h, -870), w=6) + put(soft((-90, 30), (-60, 0), (60, 0), (90, 30), closed=True, w=5) + line((0, 30), (0, 130), w=4.4) + shape((6, 40), (6, 126), (70, 44), w=4.6), 260, -810, 1.0) + many(put(fish(), x, y, 0.9, flip=f) for x, y, f in ((-600, -800, False), (-260, -830, True), (640, -810, False))) + soft((-h, -940), (0, -960), (h, -940), w=5)
    return tall(s, 4)


def sunkencity():
    """A city that went down all at once, and the people who live there now, who think it was always like this."""
    h = span(4) / 2; g = -560
    s = waves(-h, h, 880, 14, 8, 7) + soft((-h, g), (-600, g + 10), (0, g - 6), (600, g + 12), (h, g), w=8)
    # the temple, with a whale going through where the roof was
    s += many(line((-420, y), (420, y), w=6) for y in (g + 30, g + 60)) + many(line((x - 26, g + 60), (x - 20, 60), w=5) + line((x + 26, g + 60), (x + 20, 60), w=5) + line((x, g + 70), (x, 50), w=3.6) + box(x - 36, 60, x + 36, 86, 5) for x in (-360, -220, 80, 220, 360)) + line((-80 - 26, g + 60), (-80 - 22, -230), (-96, -200), (-80, -240), (-62, -206), (-80 + 24, -230), (-80 + 26, g + 60), w=5) + shape((-430, 90), (-430, 130), (-150, 130), (-120, 90), w=6) + shape((40, 90), (60, 130), (430, 130), (430, 90), w=6) + line((-430, 130), (-190, 260), (-150, 216), w=7) + line((430, 130), (110, 290), (80, 246), w=7)
    whale = soft((-420, 30), (-300, 120), (0, 150), (270, 90), (330, 10), (240, -60), (0, -90), (-260, -40), closed=True, w=8) + soft((-420, 30), (-500, 110), (-560, 100), (-500, 40), (-560, -30), (-490, -20), (-420, 30), w=7) + soft((330, 0), (220, 10), (120, -40), (60, -86), w=5) + ringed(236, 50, 9, 5, 8) + soft((60, -70), (20, -150), (-50, -160), (-30, -80), w=6)
    s += put(whale, 100, 560, 1.0, turn=0.12)
    # inside: the statue, somebody with a tail polishing it, an octopus on the throne
    mer = lambda arms=((16, 60), (32, 78)): ringed(1, 84, 12, 4.8, 10) + soft((-10, 92), (-24, 70), (-20, 50), w=5) + line((0, 70), (-2, 42), w=6) + soft((-10, 44), (-16, 10), (10, -20), (0, -50), w=5) + soft((10, 44), (14, 14), (30, -10), (12, -44), w=5) + soft((6, -46), (-26, -64), (-6, -72), (10, -56), (30, -74), (44, -60), (6, -46), w=4.6) + line((0, 68), *arms, w=4.6)
    s += box(100, g + 60, 200, g + 130, 5) + put(line((-14, 0), (-10, 60), w=6) + line((14, 0), (10, 60), w=6) + soft((-24, 60), (-30, 130), (30, 130), (24, 60), closed=True, w=5) + ringed(0, 160, 24, 5.4, 12) + line((28, 124), (60, 180), (50, 230), w=6) + line((-28, 124), (-50, 80), w=6), 150, g + 130, 1.0) + put(mer(), 290, -290, 1.2, flip=True) + put(shape((-60, 0), (-60, 180), (60, 180), (60, 0), w=5), -290, g + 60, 1.0) + put(soft((-44, 40), (-50, 100), (0, 140), (50, 100), (44, 40), w=6) + ringed(-16, 84, 8, 4.4, 8) + ringed(16, 84, 8, 4.4, 8) + many(soft((-40 + 16 * i, 40), (-60 + 24 * i, 0), (-50 + 20 * i, -30), w=5) for i in range(6)) + shape((-30, 134), (-38, 170), (-14, 152), (0, 178), (14, 152), (38, 170), (30, 134), w=4.8), -290, g + 110, 1.0)
    # towers either side, windows with faces, a street of shells
    for x, w, t, dome in ((-880, 150, 620, 1), (-690, 130, 420, 0), (560, 140, 480, 0), (730, 160, 700, 1)):
        s += box(x, g + 6, x + w, g + t, 6) + (soft((x - 8, g + t), (x + 10, g + t + 80), (x + w / 2, g + t + 120), (x + w - 10, g + t + 80), (x + w + 8, g + t), w=6) + line((x + w / 2, g + t + 120), (x + w / 2, g + t + 170), w=4.4) if dome else many(box(x + (w / 3) * i, g + t, x + (w / 3) * (i + 0.55), g + t + 26, 5) for i in range(3)))
        s += many(soft((x + 24 + 56 * i, g + 90 + 110 * j), (x + 24 + 56 * i, g + 130 + 110 * j), (x + 40 + 56 * i, g + 148 + 110 * j), (x + 56 + 56 * i, g + 130 + 110 * j), (x + 56 + 56 * i, g + 90 + 110 * j), closed=True, w=4.4) for i in range(2) for j in range(int((t - 60) // 110)))
    s += many(put(fish(), x, y, 0.8, flip=f) for x, y, f in ((-800, -320, False), (800, -240, True), (630, -290, False), (-620, -240, True))) + put(mer(((16, 60), (30, 84))), -570, 180, 1.4) + put(mer(((16, 60), (30, 84))), 610, 270, 1.3, flip=True) + put(mer(), -700, 420, 1.0) + put(fish(), -560, 420, 1.2) + soft((-672, 480), (-640, 500), (-600, 440), w=4) + many(put(fish(), x + 70 * i, y + 40 * (i % 2), 0.9) for x, y in ((560, 640),) for i in range(4)) + many(ringed(x, y, r, 4.4, 8) for x, y, r in ((-420, 640, 12), (-400, 690, 16), (-430, 740, 10), (480, 420, 11), (500, 470, 15)))
    s += many(put(shape((-46, 0), (-50, 40), (50, 40), (46, 0), w=5) + ringed(-28, 0, 14, 4.8, 9) + ringed(28, 0, 14, 4.8, 9) + soft((60, 24), (90, 60), (110, 56), (112, 36), (96, 30), (100, 8), (112, 0), w=5) + soft((50, 30), (76, 34), w=4), x, g + 20, 1.1) for x in (460,)) + many(soft((x, g), (x + 22, g + 60), (x - 14, g + 120), (x + 10, g + 180), w=5) for x in (-500, -470, 900, -930))
    # further down: anchors, amphorae, a chest and a very old eel
    s += many(soft((-h, y), (-400, y + 14), (0, y - 10), (500, y + 14), (h, y), w=5) for y in (-720, -930)) + put(line((0, 0), (0, 130), w=6) + ringed(0, 146, 14, 5, 9) + line((-34, 108), (34, 108), w=5) + soft((-60, 40), (-40, 6), (0, -6), (40, 6), (60, 40), w=6), -600, -860, 1.0, turn=0.4) + many(put(soft((-14, 0), (-40, 60), (-16, 100), (-20, 126), (20, 126), (16, 100), (40, 60), (14, 0), closed=True, w=5) + soft((-18, 118), (-44, 104), (-34, 74), w=4) + soft((18, 118), (44, 104), (34, 74), w=4), x, -900, 1.0, turn=t) for x, t in ((-340, 0.0), (-220, 0.3), (-60, 1.35))) + put(box(-70, 0, 70, 60, 5) + soft((-70, 74), (-60, 120), (60, 120), (70, 74), closed=True, w=5) + many(ringed(-44 + 30 * i, 66, 12, 4, 8) for i in range(4)), 280, -900, 1.0) + soft((480, -820), (560, -770), (640, -830), (720, -780), (800, -810), (850, -790), w=8) + soft((490, -850), (560, -806), (640, -866), (720, -814), (800, -840), (850, -790), w=6) + ringed(818, -806, 5, 4, 6)
    return tall(s, 4)


def postroom():
    """The sorting office at Christmas: everything arrives at once, some of it is moving, and one letter is only addressed to the sea."""
    h = span(4) / 2
    s = line((-700, -640), (-700, 560), w=9) + line((700, -640), (700, 560), w=9) + many(line((-700, y), (700, y), w=7) for y in (560, 280, -20, -330, -640)) + line((-h, -640), (h, -640), w=7) + shape((-740, 560), (-740, 600), (740, 600), (740, 560), w=6)
    letter = box(-34, -22, 34, 22, 4.8) + line((-34, 22), (0, -4), (34, 22), w=4)
    s += put(soft((-80, 0), (-86, 110), (86, 110), (80, 0), closed=True, w=6) + line((-60, 70), (60, 70), w=6) + box(-60, 20, 60, 50, 4.4), 0, 602, 1.3) + many(put(letter, x, y, 1.0, turn=t) for x, y, t in ((-120, 800, 0.4), (-40, 840, -0.3), (60, 820, 0.5), (140, 880, -0.2), (20, 930, 0.2), (-190, 900, 0.1)))
    # the roof: a pigeon with a letter, a sleigh too many
    s += many(put(bird(), x, 604, 1.3, flip=f) for x, f in ((-560, False), (-460, True), (420, False))) + put(letter, 480, 640, 0.6) + put(bird(1, 1), -560, 860, 1.6) + put(letter, -500, 830, 0.8) + many(cloud(x, y, 1.0) for x, y in ((560, 860), (-800, 720)))
    # chutes from floor to floor
    s += many(soft((x, y + 60), (x + 60 * e, y - 30), (x + 90 * e, y - 170), w=6) + soft((x + 50, y + 60), (x + 50 + 60 * e, y - 30), (x + 50 + 90 * e, y - 170), w=6) + put(letter, x + 80 * e + 20, y - 80, 0.8, turn=1.0 * e) for x, y, e in ((420, 280, 1), (-540, -20, -1), (380, -330, 1)))
    # pigeonholes with, in one, a pigeon
    s += many(line((-660, y), (-60, y), w=4.6) for y in (320, 390, 460, 530)) + many(line((x, 320), (x, 530), w=4.6) for x in range(-660, -50, 75)) + many(put(letter, -622 + 75 * i, 342 + 70 * j, 0.66) for i, j in ((0, 0), (1, 0), (3, 0), (4, 1), (6, 0), (0, 2), (2, 1), (5, 2), (7, 2), (6, 1))) + put(bird(), -400, 468, 0.95) + folk(284, 1.5, (0, 0.2, UP, "cap", True), (110, 0.4, ((20, 60), (30, 64)))) + box(136, 350, 220, 400, 5) + line((178, 400), (178, 350), w=4) + folk(284, 1.5, (330, 0.3, OUT, "cap"), (600, 0.1, UP, "cap", True))
    # the belt, with a cello, a tree, something with feet and something with a tail
    s += line((-460, 90), (640, 90), w=6) + many(ringed(x, 74, 13, 4.6, 8) for x in range(-440, 640, 90)) + line((-440, 60), (-440, -18), w=5) + line((620, 60), (620, -18), w=5)
    s += put(soft((-30, 0), (-44, 40), (-24, 66), (-34, 96), (-10, 116), (-8, 190), (8, 190), (10, 116), (34, 96), (24, 66), (44, 40), (30, 0), closed=True, w=5), -380, 96, 0.85) + put(box(-60, 14, 60, 90, 5) + line((-60, 52), (60, 52), w=4) + line((0, 14), (0, 90), w=4) + many(line((x, 14), (x, 0), (x + 14, 0), w=4.6) for x in (-36, 26)), -220, 94, 1.0) + put(shape((-50, 0), (0, 130), (50, 0), w=5) + many(line((-40 + 12 * i, 26 + 32 * i), (40 - 12 * i, 40 + 32 * i), w=4) for i in range(3)), -60, 96, 1.0) + put(box(-54, 0, 54, 64, 5) + soft((54, 30), (90, 40), (96, 80), (80, 92), w=5) + shape((-54, 64), (-60, 84), (-40, 70), w=4), 90, 94, 1.0) + put(ringed(0, 40, 40, 5.4, 13) + soft((-40, 40), (0, 54), (40, 40), w=4), 240, 94, 1.0) + many(box(x, 94, x + w, 94 + v, 5) + line((x + w / 2, 94), (x + w / 2, 94 + v), w=4) for x, w, v in ((330, 70, 50), (420, 90, 74), (530, 56, 90))) + folk(-18, 1.3, (-330, 0.1, UP), (-120, 0.1, UP, "cap"), (160, 0.1, UP, "cap"), (400, 0.1, UP))
    # stamping, and the desk for letters nobody can read
    s += table(-440, -326, 260, 80) + put(shape((-26, 0), (26, 0), (26, 20), (8, 26), (8, 60), (-8, 60), (-8, 26), (-26, 20), w=5), -470, -200, 1.0) + many(line((-500 + 30 * i, -228), (-506 + 34 * i, -212), w=4) for i in range(3)) + folk(-328, 1.5, (-600, 0.1, ((14, 70), (34, 80)), "cap")) + many(put(letter, -400 + 4 * (i % 2), -236 + 12 * i, 0.9) for i in range(5)) + put(sitting(), -190, -328, 1.7) + table(-70, -326, 180, 90) + put(ringed(0, 0, 26, 5, 12) + line((18, -18), (40, -40), w=5.4), -90, -170, 1.0) + put(letter, -60, -214, 1.0) + lamp(-70, -24, 30) + box(80, -300, 330, -60, 5) + waves(100, 310, -230, 8, 3, 5) + put(fish(), 200, -262, 0.9) + line((206, -206), (206, -140), w=4.4) + shape((212, -200), (212, -146), (252, -200), w=4.4) + put(soft((-50, 10), (-30, 0), (30, 0), (50, 10), closed=True, w=4.6), 206, -218, 1.0) + folk(-328, 1.5, (620, 0.2, ((14, 60), (30, 70)), "cap", True))
    # the yard: sacks, a van, bicycles, a dog that is waiting
    sack = soft((-40, 0), (-52, 56), (-26, 96), (-32, 116), (32, 116), (26, 96), (52, 56), (40, 0), closed=True, w=5) + line((-26, 94), (26, 94), w=4)
    s += many(put(sack, x, y, 1.0) for x, y in ((-630, -636), (-520, -636), (-410, -636), (-575, -530))) + folk(-638, 1.5, (-290, 0.5, ((16, 60), (34, 66)), "cap", True)) + shape((-180, -606), (-180, -420), (90, -420), (90, -606), w=7) + shape((90, -606), (90, -470), (160, -470), (196, -536), (196, -606), w=6) + ringed(-110, -612, 30, 6, 12) + ringed(130, -612, 30, 6, 12) + put(letter, -46, -510, 1.5) + many(put(wheel(-50, 34, 34, 6) + wheel(56, 34, 34, 6) + line((-50, 34), (-14, 78), (40, 78), (4, 34), (-14, 78), w=5) + line((4, 34), (-50, 34), w=5) + line((56, 34), (36, 96), (56, 102), w=5) + line((-14, 78), (-20, 92), w=5) + box(60, 60, 100, 94, 4.4), x, -638, 1.0) for x in (330, 520))
    dog = soft((-20, 0), (-32, 40), (-12, 76), (14, 70), (22, 0), closed=True, w=5) + ringed(12, 96, 20, 5, 11) + soft((28, 96), (50, 90), (30, 82), w=4.6) + soft((-4, 108), (-16, 90), (-2, 80), w=4.6) + soft((-26, 6), (-54, 14), (-60, 40), w=4.8)
    s += put(dog, 830, -638, 1.2, flip=True) + box(-880, -638, -790, -500, 6) + soft((-880, -500), (-870, -460), (-800, -460), (-790, -500), w=6) + line((-866, -530), (-804, -530), w=6) + put(letter, -760, -470, 0.8, turn=0.5) + folk(-638, 0.9, (-740, 0.1, UP))
    s += line((-h, -770), (h, -770), w=6) + many(put(letter, x, -850 + 24 * (i % 2), 1.3, turn=0.16 * (-1) ** i) for i, x in enumerate(range(-820, 850, 182))) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def bazaar():
    """A market that goes all the way up a hill: carpets, lamps, spice, a parrot with a price, and a camel who will not move."""
    h = span(4) / 2; s = []
    steps = ((-640, -h, h), (-330, -760, h), (-30, -h, 700), (270, -620, 620))
    s += line((-h, -640), (h, -640), w=8) + line((-760, -640), (-760, -330), (h, -330), w=8) + line((-h, -30), (700, -30), (700, -330), w=8) + line((-620, -30), (-620, 270), (620, 270), (620, -30), w=8)
    def stall(x, y, w, k=0):                                           # a striped awning on two poles
        n = max(3, int(w // 44)); d = w / n
        q = line((x, y), (x, y + 190), w=5) + line((x + w, y), (x + w, y + 190), w=5) + line((x - 10, y + 230), (x + w + 10, y + 230), w=6) + many(line((x + d * i, y + 230), (x + d * i, y + 186), w=4) for i in range(n + 1)) + many(soft((x + d * i, y + 186), (x + d * (i + 0.5), y + 166), (x + d * (i + 1), y + 186), w=5) for i in range(n))
        return q + line((x, y + 70), (x + w, y + 70), w=6)
    jar = soft((-16, 0), (-32, 30), (-14, 56), (-18, 66), (18, 66), (14, 56), (32, 30), (16, 0), closed=True, w=4.8)
    cone_ = lambda x, y: shape((x - 30, y), (x, y + 52), (x + 30, y), w=5)
    # the bottom street: the camel, the carpets, the snake
    camel = soft((-80, 90), (-84, 120), (-56, 170), (-34, 130), (-10, 130), (14, 172), (40, 124), (60, 112), (88, 140), (96, 186), (120, 196), (150, 184), (146, 172), (120, 170), (112, 120), (80, 80), (-40, 76), closed=True, w=6) + many(line((x, 80), (x + d, 40), (x, 0), (x + 12, 0), w=5.4) for x, d in ((-70, -6), (-50, 6), (40, -6), (62, 6))) + soft((-82, 116), (-104, 90), (-98, 60), w=4.6) + ringed(124, 186, 3, 3.4, 5)
    s += put(camel, -540, -638, 1.25) + folk(-638, 1.5, (-290, 0.1, ((16, 64), (-10, 74)))) + line((-352, -414), (-300, -540), w=4) + line((-300, -540), (-270, -560), w=4) + stall(-180, -638, 300) + many(soft((-170 + 70 * i, -566), (-176 + 70 * i, -520), (-120 + 70 * i, -520), (-114 + 70 * i, -566), closed=True, w=4.8) + ringed(-146 + 70 * i, -520, 14, 4.4, 9, 0.5) for i in range(4)) + folk(-638, 1.45, (-30, 0.1, UP)) + put(soft((-50, 0), (-60, 50), (60, 50), (50, 0), closed=True, w=5) + soft((0, 50), (-30, 90), (30, 130), (-20, 170), (10, 200), w=6) + ringed(16, 206, 10, 4.6, 8), 330, -638, 1.0) + put(sitting(), 240, -660, 1.2) + line((284, -574), (320, -556), w=5) + folk(-638, 1.45, (470, 0.1, None, None, True), (540, 0.1, None, "cap", True)) + stall(620, -638, 260) + many(ringed(650 + 40 * i, -552, 18, 4.6, 9) for i in range(6)) + many(ringed(670 + 40 * i, -522, 18, 4.6, 9) for i in range(5))
    # carpets on the line, one of them leaving
    rug = lambda x, y, k=1.0: put(box(-50, 0, 50, 140, 5) + box(-34, 16, 34, 124, 4) + shape((0, 36), (22, 70), (0, 104), (-22, 70), w=4.4) + many(line((-46 + 23 * i, 0), (-46 + 23 * i, -14), w=3.6) for i in range(5)), x, y, k)
    s += line((-740, -130), (-250, -110), w=4) + many(rug(x, -270) for x in (-670, -540, -410, -300)) + folk(-328, 1.4, (-200, 0.2, UP), (-140, 0.2, OUT, None, True)) + stall(-60, -328, 260) + many(cone_(x, -258) for x in (-26, 40, 106, 168)) + folk(-328, 1.4, (260, 0.3), (60, 0.0, UP)) + stall(360, -328, 280) + many(put(jar, x, -258, 0.9) for x in (400, 470, 540, 610)) + rungs(690, -328, -34, 44, 32)
    # lamps, the parrot, the coffee
    lantern = line((0, 0), (0, -30), w=4) + soft((0, -30), (-26, -60), (-18, -96), (0, -110), (18, -96), (26, -60), closed=True, w=5) + line((-24, -64), (24, -64), w=4)
    s += line((-900, 200), (-640, 190), w=4) + many(put(lantern, x, 196, k) for x, k in ((-870, 1.0), (-800, 1.3), (-730, 0.9), (-670, 1.2))) + folk(-28, 1.4, (-840, 0.1, UP), (-740, 0.2, UP, None, True)) + stall(-560, -28, 260) + put(line((0, 0), (0, 60), w=4) + line((-30, 60), (30, 60), w=5) + soft((-16, 62), (-20, 100), (4, 122), (22, 104), (12, 70), closed=True, w=4.8) + soft((20, 112), (38, 104), (24, 98), w=4.4) + soft((-14, 66), (-26, 20), (-6, 58), w=4.4), -480, 44, 1.0) + many(box(x, 44, x + 50, 100, 4.6) + many(line((x + 12 * i, 44), (x + 12 * i, 100), w=3.4) for i in range(1, 4)) + put(bird(), x + 24, 60, 0.6) for x in (-420, -350)) + folk(-28, 1.4, (-250, 0.3, UP, None, True))
    s += many(put(sitting(), x, -28, 1.1, flip=f) for x, f in ((-120, False), (60, True), (190, False), (370, True))) + table(-30, -28, 80, 56) + table(280, -28, 80, 56) + many(put(soft((-10, 0), (-16, 20), (-6, 34), (-8, 50), (8, 50), (6, 34), (16, 20), (10, 0), closed=True, w=4.4) + soft((14, 24), (30, 36), w=4), x, 30, 1.0) for x in (-30, 280)) + stall(440, -28, 220) + many(put(shape((-20, 0), (-30, 34), (30, 34), (20, 0), w=4.6) + ringed(0, 44, 24, 4.4, 9, 0.5), x, 44, 0.9) for x in (480, 550, 620)) + folk(-28, 0.9, (400, 0.8, UP))
    # the top street: the well, the baker, the palace
    s += stall(-590, 272, 240) + many(soft((-560 + 52 * i, 344), (-550 + 52 * i, 372), (-520 + 52 * i, 372), (-512 + 52 * i, 344), closed=True, w=4.6) for i in range(4)) + folk(272, 1.35, (-300, 0.4, ((6, 70), (2, 84)))) + put(jar, -300, 390, 0.7) + stall(-230, 272, 170) + many(put(fish(), -190 + 62 * i, 362, 0.6) for i in range(3)) + folk(272, 1.35, (30, 0.4, ((6, 70), (2, 84)), None, True)) + put(jar, 30, 390, 0.7)
    s += box(120, 270, 560, 560, 7) + soft((240, 270), (240, 400), (340, 480), (440, 400), (440, 270), w=6) + soft((150, 560), (140, 650), (210, 720), (340, 800), (470, 720), (540, 650), (530, 560), w=7) + line((340, 800), (340, 860), w=5) + soft((326, 890), (346, 872), (366, 892), (344, 912), (326, 890), w=4.6) + many(line((x - 22, 270), (x - 22, 740), w=6) + line((x + 22, 270), (x + 22, 740), w=6) + soft((x - 34, 740), (x - 30, 790), (x, 830), (x + 30, 790), (x + 34, 740), closed=True, w=5.4) + line((x, 830), (x, 870), w=4.4) for x in (90, 590)) + folk(272, 1.3, (300, 0.1, ((14, 34), (24, 62)), "cap"), (380, 0.1, ((14, 34), (24, 62)), "cap", True))
    # and up there, the carpet that left
    s += put(soft((-110, 0), (-50, 22), (20, -6), (100, 20), w=7) + soft((-110, -16), (-50, 6), (20, -22), (100, 4), w=5) + many(line((-110, -8 * i), (-130, -4 - 8 * i), w=3.6) for i in range(3)) + put(sitting(), -20, -20, 1.1), -420, 730, 1.3) + put(gull(0, 0), -100, 860, 1.1) + cloud(-740, 860, 1.0) + ringed(760, 760, 60, 6, 18) + soft((790, 812), (740, 790), (734, 730), (780, 706), w=5)
    s += many(line((x, -640), (x, -720), w=4.6) for x in range(-880, 900, 160)) + line((-h, -720), (h, -720), w=5) + many(line((x + 80, -720), (x + 80, -800), w=4.6) for x in range(-880, 860, 160)) + line((-h, -800), (h, -800), w=5) + many(put(cat(), x, -930, 1.0, flip=f) for x, f in ((-560, False), (560, True))) + many(put(mouse(), x, -930, 1.2, flip=f) for x, f in ((-60, False), (90, True))) + line((-h, -934), (h, -934), w=6)
    return tall(s, 4)


EXCURSIONS = {"Oceanliner": oceanliner, "Airport": airport, "Chocolateworks": chocolateworks, "Dollshouse": dollshouse, "Sewers": sewers, "Waterpark": waterpark, "Airship": airship,
              "Sunkencity": sunkencity, "Postroom": postroom, "Bazaar": bazaar}
