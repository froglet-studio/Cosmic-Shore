"""Ten more tall pictures (see murals.py and fullstretch.py), each one big thing from the floor of a cell to its roof: a watering can over a town, a rabbit with a
magician out of a hat, a kangaroo with a removal firm in the pocket, a guitar with a road up it, a plant that has had the gardener, a penguin with everybody's fish,
a lion at the hairdresser, a pencil that is drawing the rest of itself, a giraffe in a telephone box and a man asleep under eleven hats."""
from __future__ import annotations

import math

import numpy as np

from .bigpictures import HAUL, dog, sunny
from .crosssections import many
from .excursions import OUT, UP, folk, tree
from .friezes import bird, line, man, put, ringed, shape, soft, span
from .headroom import ground, ladder, note
from .murals import cloud, fish, tall
from .outsides import gull, star
from .storeys import box, chair
from .whereabouts import cat, hen, mouse

SIDES = (-1, 1)


def house(x, y, w=110, h=90, k=1.0):
    """A front, a roof, a door and two windows, standing on y."""
    w, h = w * k, h * k
    return box(x - w / 2, y, x + w / 2, y + h, 7) + shape((x - .62 * w, y + h), (x + .62 * w, y + h), (x, y + 1.7 * h), w=7) + box(x - .1 * w, y, x + .1 * w, y + .5 * h, 5) + many(box(x + q * .3 * w - .1 * w, y + .5 * h, x + q * .3 * w + .1 * w, y + .78 * h, 5) for q in SIDES)


def onlyashower():
    """It said scattered. It did not say who by."""
    h = span(4) / 2; s = []
    # the can, tipped: body, hoops, handle over the top, the spout and its rose, the hand
    c = shape((-150, -210), (190, -210), (150, 190), (-120, 190), w=12) + line((-146, -170), (186, -170), w=6) + line((-122, 150), (153, 150), w=6) + soft((-120, 190), (-60, 250), (90, 250), (150, 190), w=9) + soft((150, 170), (330, 230), (370, 20), (184, -130), w=12) + soft((158, 120), (280, 160), (310, 20), (180, -80), w=8)
    c += line((-146, -160), (-430, 150), w=12) + line((-134, -40), (-380, 210), w=12) + shape((-470, 120), (-350, 250), (-420, 320), (-560, 190), w=11) + ringed(-490, 256, 86, 8, 16, .5) + soft((-60, 60), (0, 110), (70, 60), w=7) + soft((-90, -20), (10, -80), (110, -20), w=7) + many(ringed(x, 10, 13, 5, 7) for x in (-40, 60))
    s += put(c, 190, 470, 1.0, turn=.34)
    s += soft((h, 700), (800, 720), (640, 690), (560, 600), w=11) + soft((h, 560), (800, 540), (690, 500), (610, 470), w=11) + many(soft((560 + 10 * i, 600 - 38 * i), (510 + 8 * i, 590 - 38 * i), (520 + 8 * i, 560 - 38 * i), w=7) for i in range(4)) + line((840, 740), (820, 520), w=7)
    # the rain, some of it cats and dogs
    s += many(line((-430 + 52 * i - 24 * j, 300 - 110 * j - 30 * (i % 3)), (-444 + 52 * i - 24 * j, 250 - 110 * j - 30 * (i % 3)), w=6) for j in range(6) for i in range(9) if (i * 3 + j * 5) % 7 > 1)
    s += put(cat(), -330, 60, 1.7, turn=.5) + put(dog(), -170, -80, 1.4, turn=-.4) + put(cat(), -60, 140, 1.4, turn=-.6) + put(fish(.6), -470, -130, 1.0, turn=1.2)
    # the town under it: roofs, somebody rowing down the street, umbrellas, a snail delighted; and a dry side with a queue to look
    s += many(house(x, -700, k=k) for x, k in ((-840, 1.2), (-690, 1.5), (-330, 1.3), (-20, 1.5), (150, 1.1))) + many(soft(*[(x, -716 - 34 * j + 9 * math.sin(x / 34 + j)) for x in np.linspace(-h, 290, 27)], w=6) for j in range(3))
    s += soft((-600, -690), (-560, -750), (-450, -750), (-410, -690), w=9) + line((-600, -690), (-410, -690), w=8) + put(man(0.0, HAUL), -510, -700, 1.6) + line((-470, -620), (-390, -740), w=6)
    for x, y in ((-840, -520), (-320, -505)): s += put(man(0.0, UP), x, y, 1.3) + soft((x - 70, y + 120), (x, y + 178), (x + 70, y + 120), w=8) + line((x - 70, y + 120), (x + 70, y + 120), w=6) + line((x, y + 120), (x + 12, y + 70), w=5)
    s += house(520, -868, k=2.3) + tree(760, -868, 1.7) + folk(-868, 2.3, (340, 0.0, OUT, None, True), (680, 0.0, UP, None, True), (880, .2, OUT, "tall", True)) + many(line((390 + 90 * i, -520 - 14 * (i % 2)), (390 + 90 * i, -600), w=6) + ringed(390 + 90 * i, -495 - 14 * (i % 2), 24, 6, 9) for i in (0, 4, 5))
    s += sunny(660, 120, 90) + many(cloud(x, y, k) for x, y, k in ((-700, 800, 1.5), (-420, 720, 1.1), (840, 260, 1.1), (480, -40, 1.0), (-820, 480, 1.2))) + many(gull(x, y, 1.4) for x, y in ((-640, 600), (820, -20), (560, -190), (-560, 420)))
    return tall(s + ground(h), 4)


def thisisyourcard():
    """The rabbit would like a volunteer. The rabbit is looking at you."""
    h = span(4) / 2; s = []
    # the table, its cloth, the hat
    s += line((-460, -560), (460, -560), w=12) + soft(*[(-460 + 46 * i, -690 - 26 * (i % 2)) for i in range(21)], w=7) + line((-460, -560), (-460, -690), w=8) + line((460, -560), (460, -690), w=8) + many(line((q * 360, -720), (q * 390, -870), w=10) for q in SIDES) + many(star(x, -630, 26) for x in (-340, -120, 120, 340))
    s += ringed(0, -180, 320, 12, 36, .17) + line((-210, -180), (-190, -540), w=12) + line((210, -180), (190, -540), w=12) + soft((-190, -540), (0, -566), (190, -540), w=9) + soft((-206, -250), (0, -276), (206, -250), w=8) + soft((-202, -310), (0, -336), (202, -310), w=8)
    # the rabbit, coming up out of it: chest, waistcoat, head, two long ears, teeth
    s += soft((-170, -165), (-210, 60), (-130, 230), w=12) + soft((170, -165), (210, 60), (130, 230), w=12) + soft((-130, 230), (-190, 330), (-150, 470), (0, 520), (150, 470), (190, 330), (130, 230), (0, 180), (-130, 230), w=12) + soft((-60, 190), (0, -60), (60, 190), w=8) + many(ringed(0, y, 11, 5, 7) for y in (-90, -140))
    s += many(soft((q * 110, 490), (q * 170, 700), (q * 130, 900), (q * 60, 890), (q * 30, 700), (q * 30, 516), w=11) + soft((q * 88, 540), (q * 124, 700), (q * 102, 830), (q * 70, 700), (q * 60, 540), w=6) + ringed(q * 74, 370, 27, 8, 11) + ringed(q * 70, 366, 9, 6, 7) + soft((q * 40, 430), (q * 78, 446), (q * 116, 424), w=7) + many(line((q * 60, 290 - 14 * i), (q * 250, 310 - 34 * i), w=5) for i in range(3)) for q in SIDES)
    s += shape((-24, 316), (24, 316), (0, 290), w=7) + soft((-56, 258), (0, 290), (56, 258), w=7) + box(-22, 210, 0, 262, 6) + box(0, 210, 22, 262, 6) + shape((-20, 176), (-90, 210), (-90, 130), w=8) + shape((20, 176), (90, 210), (90, 130), w=8)
    # one arm up with the magician by the back of the coat, the other with a fan of cards
    s += soft((200, 60), (330, 40), (440, 180), (470, 330), w=12) + soft((190, -40), (380, -60), (520, 130), (540, 320), w=12) + ringed(506, 356, 52, 10, 14) + line((520, 330), (560, 280), w=8) + put(man(.35, OUT), 590, 60, 3.4) + line((560, 290), (500, 130), (540, 110), w=8) + line((650, 280), (690, 130), (640, 110), w=8) + put(line((-26, 0), (26, 0), w=7) + box(-17, 0, 17, 40, 6), 760, 330, 1.8, turn=-.5)
    s += soft((-200, 60), (-340, 20), (-440, 130), w=12) + soft((-190, -40), (-380, -90), (-520, 90), w=12) + ringed(-490, 140, 52, 10, 14) + many(put(box(-46, 0, 46, 140, 8) + (star(0, 70, 26) if i % 2 else shape((0, 100), (26, 70), (0, 40), (-26, 70), w=6)), -500 + 44 * (i - 2), 170 - 10 * abs(i - 2), 1.0, turn=-.32 * (i - 2)) for i in range(5))
    # doves, a saw and a box with somebody in two minds, the assistant bowing, the front row
    s += many(put(bird(1.0, i % 2), x, y, 2.0) for i, (x, y) in enumerate(((-420, 640), (-640, 760), (360, 760), (-800, 560), (780, 700)))) + many(star(x, y, r) for x, y, r in ((-330, 800, 26), (300, 560, 24), (-740, 380, 28), (860, 480, 26), (480, 860, 22), (-860, 820, 22)))
    s += box(-880, -640, -760, -520, 8) + box(-690, -640, -570, -520, 8) + line((-900, -650), (-550, -650), w=9) + line((-860, -650), (-860, -870), w=8) + line((-590, -650), (-590, -870), w=8) + ringed(-800, -470, 34, 8, 12) + line((-800, -505), (-800, -520), w=7) + many(line((-570, -560 - 40 * i), (-520, -556 - 40 * i), w=8) for i in range(2)) + line((-725, -400), (-725, -600), w=8)
    s += put(man(0.0, OUT), 720, -868, 3.6, flip=True) + soft((560, -300), (740, -200), (890, -330), w=7) + line((600, -120), (880, -120), w=9) + many(put(man(0.0, UP), x, -116, 1.5) for x in (640, 740, 840)) + soft((-h, 60), (-760, 0), (-660, -160), (-700, -360), w=9)
    return tall(s + ground(h), 4)


def mindthepiano():
    """Upstairs please, and the lamp goes in last."""
    h = span(4) / 2; s = []
    # her, side on and facing right: tail, haunch, long foot, back, neck, head, ears
    s += soft((-250, -300), (-500, -560), (-760, -800), (-900, -840), w=12) + soft((-190, -500), (-430, -760), (-700, -866), (-900, -840), w=12) + soft((-250, -300), (-330, -80), (-240, 180), (-70, 400), (20, 560), w=12) + soft((-190, -500), (-150, -640), (-20, -700), (130, -660), w=11) + soft((-230, -330), (-90, -210), (70, -330), (90, -520), (-20, -700), w=10)
    s += line((-60, -700), (-90, -800), w=11) + line((130, -660), (70, -760), w=11) + soft((-90, -800), (-140, -870), (200, -870), (340, -850), (330, -806), (70, -776), w=11)
    s += soft((20, 560), (10, 700), (90, 760), (200, 740), (330, 660), (350, 610), (300, 580), (190, 580), (150, 480), w=12) + ringed(160, 684, 17, 7, 9) + ringed(334, 634, 14, 6, 8) + soft((230, 610), (280, 616), (320, 604), w=6) + many(soft((40 + 70 * i, 740), (-20 + 90 * i, 880), (40 + 90 * i, 930), (110 + 70 * i, 850), (110 + 60 * i, 756), w=10) for i in range(2))
    s += soft((150, 480), (196, 400), (238, 270), w=12) + soft((300, -330), (260, -520), (130, -660), w=12) + soft((120, 330), (250, 330), (330, 420), (420, 410), w=10) + soft((130, 260), (270, 260), (350, 350), (420, 370), w=10) + many(line((420, 412 - 20 * i), (460, 420 - 26 * i), w=6) for i in range(3))
    # the pocket, with a sofa, a lamp, a clock, plants and a child's head sticking out of it
    s += soft((70, 60), (190, 20), (420, 60), w=12) + soft((70, 60), (60, -200), (180, -350), (340, -300), (430, -110), (420, 60), w=12) + soft((90, 20), (200, -16), (406, 22), w=6) + many(line((110 + 60 * i, -60 - 16 * (i % 2)), (126 + 60 * i, -70 - 16 * (i % 2)), w=5) for i in range(5))
    s += line((330, 50), (330, 250), w=7) + shape((270, 250), (390, 250), (366, 330), (294, 330), w=8) + soft((110, 46), (104, 160), (150, 180), (190, 150), (230, 160), (236, 40), w=9) + line((110, 100), (230, 96), w=6) + ringed(400, 120, 34, 7, 12) + line((400, 120), (400, 144), w=5) + line((400, 120), (416, 112), w=5) + line((400, 86), (400, 60), w=6)
    # the van, the ladder, the men, the piano on a rope from her paw
    s += line((440, 396), (620, 240), w=6) + line((440, 396), (820, 240), w=6) + soft((580, 240), (860, 240), (860, 160), (760, 130), (730, 20), (580, 20), (580, 240), w=11) + line((580, 90), (730, 90), w=7) + many(line((594 + 18 * i, 90), (594 + 18 * i, 50), w=5) for i in range(8)) + many(line((x, 20), (x, -60), w=8) for x in (600, 710)) + put(cat(), 700, 244, 1.5)
    s += box(520, -820, 880, -560, 10) + line((520, -620), (880, -620), w=6) + shape((400, -820), (520, -820), (520, -640), (440, -640), (400, -730), w=9) + many(ringed(x, -834, 36, 9, 13) for x in (460, 610, 800)) + shape((452, -720), (506, -720), (506, -664), (464, -664), w=6) + put(chair(), 640, -560, 1.9) + box(740, -560, 850, -470, 7) + ladder(400, -560, 330, -330, 8, 60) + put(man(.1, UP), 380, -470, 1.9) + put(man(.2, UP), 560, -330, 2.0) + line((500, -334), (640, -334), w=7) + line((520, -334), (520, -560), w=6)
    s += folk(-868, 2.4, (-420, .2, OUT, "tall"), (-840, 0.0, UP))
    s += sunny(-640, 660, 110) + many(cloud(x, y, k) for x, y, k in ((-380, 800, 1.3), (640, 780, 1.6), (-820, 380, 1.2), (560, 560, 1.0), (-520, 260, 1.1))) + many(gull(x, y, 1.5) for x, y in ((-700, 160), (-480, 480), (820, 560), (-820, -40), (760, 420)))
    s += soft((-h, -330), (-760, -220), (-560, -330), w=8) + soft((-660, -290), (-480, -200), (-330, -260), w=8) + put(man(0.0, OUT), -760, -226, 1.2)
    return tall(s + ground(h), 4)


def middleoftheroad():
    """Second fret, then left, and mind the hole."""
    h = span(4) / 2; s = []
    # the guitar: body, hole, bridge, neck, head and its pegs
    s += soft((-96, -90), (-250, -60), (-310, -200), (-230, -330), (-300, -450), (-390, -650), (-250, -840), (0, -866), (250, -840), (390, -650), (300, -450), (230, -330), (310, -200), (250, -60), (96, -90), w=13)
    s += ringed(0, -330, 112, 11, 26) + ringed(0, -330, 136, 6, 28) + box(-150, -700, 150, -650, 10) + many(ringed(-100 + 40 * i, -676, 9, 5, 6) for i in range(6)) + soft((160, -300), (240, -430), (180, -560), (130, -440), w=7)
    s += line((-80, -218), (-64, 620), w=11) + line((80, -218), (64, 620), w=11) + many(line((-78 + .019 * (y + 90), y), (78 - .019 * (y + 90), y), w=6) for y in [620 - 740 * (1 - .84 ** i) / (1 - .84 ** 13) for i in range(1, 14)])
    s += shape((-64, 620), (-110, 680), (-96, 910), (0, 880), (96, 910), (110, 680), (64, 620), w=12) + many(line((q * 104, y), (q * 150, y), w=7) + ringed(q * 176, y, 27, 8, 10, .7) + ringed(q * 52, y, 13, 5, 8) for q in SIDES for y in (700, 770, 840))
    # the road up it, white line, cars, a lorry stuck at the third fret, a man with a flag
    s += many(line((0, -210 + 78 * i), (0, -170 + 78 * i), w=6) for i in range(11)) + many(put(soft((-34, 0), (-34, 24), (-18, 28), (-10, 46), (16, 46), (24, 26), (36, 22), (36, 0), (-34, 0), w=6) + ringed(-18, -2, 9, 5, 7) + ringed(20, -2, 9, 5, 7), x, y, .82) for x, y in ((-36, -150), (36, 30), (-34, 190), (32, 330), (-30, 470)))
    # strings, plucked by people in the hole; somebody sunbathing on the body, tents, a picnic
    s += many(soft((-50 + 20 * i, -650), (-50 + 20 * i + (14 if i == 2 else 0), -440), (-46 + 18 * i, -210), w=4) for i in range(6)) + put(man(0.0, UP), -70, -430, 1.3) + put(man(0.0, UP), 60, -430, 1.3, flip=True)
    s += many(shape((x - 60, y), (x + 60, y), (x, y + 84), w=8) + line((x, y + 84), (x - 10, y), w=5) for x, y in ((-220, -590), (-150, -810), (210, -800))) + put(man(.2, OUT), -190, -230, 1.3) + put(dog(), 150, -210, .9) + put(cat(), 250, -640, 1.2)
    # what comes off it: notes, birds, hills at either side with towns, a crowd with its arms up
    s += many(note(x, y, k, t) for x, y, k, t in ((-330, 420, 2.2, 1), (330, 520, 2.0, 0), (-460, 100, 1.8, 0), (450, 180, 2.2, 1), (-560, 640, 1.8, 0), (560, 760, 1.8, 0), (-300, 760, 1.6, 1), (700, 420, 1.6, 0), (-760, 330, 1.7, 1)))
    s += soft((-h, -330), (-760, -240), (-560, -330), (-400, -480), w=9) + soft((h, -300), (780, -210), (560, -320), (400, -470), w=9) + many(house(x, y, k=k) for x, y, k in ((-820, -270, 1.0), (-680, -262, 1.2), (690, -250, 1.1), (840, -262, 1.0))) + folk(-868, 2.0, (-860, 0.0, UP), (-760, .1, UP, "tall"), (-660, 0.0, UP), (-560, .1, UP), (-460, 0.0, UP, None, True), (460, 0.0, UP), (560, .1, UP), (660, 0.0, UP, "tall", True), (760, .1, UP), (860, 0.0, UP))
    s += box(-890, -560, -700, -420, 8) + ringed(-795, -490, 50, 8, 16) + ringed(-795, -490, 18, 6, 9) + box(700, -560, 890, -420, 8) + ringed(795, -490, 50, 8, 16) + ringed(795, -490, 18, 6, 9) + many(line((q * 795, -560), (q * 795, -640), w=7) for q in SIDES)
    s += many(cloud(x, y, k) for x, y, k in ((-780, 780, 1.4), (820, 640, 1.2), (-640, -60, 1.1), (660, 20, 1.2))) + many(put(bird(1.0, i % 2), x, y, 1.7) for i, (x, y) in enumerate(((-820, 560), (560, 340), (820, 860), (-440, 860))))
    return tall(s + ground(h), 4)


def ithasbeenfed():
    """The gardener was here a minute ago. His hat still is."""
    h = span(4) / 2; s = []
    # the pot and its saucer, the stem, leaves like arms
    s += shape((-230, -480), (230, -480), (180, -830), (-180, -830), w=12) + box(-260, -480, 260, -410, 11) + soft((-250, -850), (0, -820), (250, -850), w=9) + many(line((-190 + 76 * i, -500), (-152 + 76 * i, -560), (-114 + 76 * i, -500), w=6) for i in range(5)) + ringed(0, -680, 46, 7, 14)
    s += soft((-40, -410), (-110, -200), (30, 0), (-20, 230), w=12) + soft((40, -410), (-20, -200), (120, 0), (66, 210), w=12)
    for q in SIDES: s += soft((q * 60, -300), (q * 260, -120), (q * 470, -160), (q * 600, -330), (q * 420, -340), (q * 230, -300), (q * 60, -340), w=11) + soft((q * 80, -320), (q * 300, -230), (q * 560, -320), w=6) + many(line((q * (220 + 90 * i), -262 - 4 * i), (q * (250 + 90 * i), -180 - 20 * i), w=5) for i in range(3))
    # the head: two lobes with a fringe of teeth, a boot sticking out, a very satisfied mouth
    s += soft((-20, 230), (-250, 220), (-400, 360), (-420, 520), w=13) + soft((66, 210), (270, 210), (400, 350), (430, 510), w=13) + soft((-420, 520), (-330, 780), (0, 890), (330, 780), (430, 510), w=13) + soft((-420, 520), (-200, 460), (0, 446), (210, 460), (430, 510), w=9) + soft((-420, 520), (-210, 580), (0, 600), (220, 576), (430, 510), w=9)
    s += many(shape((x - 26, 566 + 26 * math.cos(x / 260)), (x + 26, 566 + 26 * math.cos(x / 260)), (x + 4, 486), w=7) for x in range(-310, 330, 78)) + many(shape((x - 26, 488 - 30 * math.cos(x / 260)), (x + 26, 488 - 30 * math.cos(x / 260)), (x, 548), w=7) for x in range(-270, 300, 78)) + many(ringed(x, y, r, 7, 12) for x, y, r in ((-200, 700, 36), (60, 760, 44), (230, 680, 30), (-60, 330, 34), (200, 330, 28), (-240, 380, 24)))
    s += line((390, 530), (560, 600), w=10) + line((370, 490), (570, 540), w=10) + soft((560, 610), (660, 700), (700, 640), (640, 560), (570, 530), w=10) + many(line((580 + 22 * i, 560 + 12 * i), (572 + 22 * i, 590 + 14 * i), w=5) for i in range(3))
    # the hat, the spade, the can; two more in smaller pots learning; flies; a cat keeping well back; the wife with a pie for it
    s += line((-420, -850), (-260, -850), w=8) + soft((-390, -850), (-380, -780), (-300, -780), (-290, -850), w=8) + line((330, -870), (420, -560), w=9) + shape((300, -870), (360, -870), (370, -780), (322, -770), w=8) + line((396, -560), (446, -570), w=8)
    for x, y in ((-650, -470), (660, -470)): s += shape((x - 80, y), (x + 80, y), (x + 60, y - 110), (x - 60, y - 110), w=9) + soft((x, y), (x + 20, y + 90), (x - 10, y + 160), w=9) + soft((x - 10, y + 160), (x - 100, y + 190), (x - 120, y + 260), (x - 10, y + 240), w=9) + soft((x - 10, y + 160), (x + 90, y + 180), (x + 110, y + 330), (x - 10, y + 240), w=9) + many(line((x + 20 * i - 40, y + 236 + 4 * i), (x + 20 * i - 34, y + 266 + 4 * i), w=5) for i in range(5)) + line((x - 130, y - 118), (x + 130, y - 118), w=10) + many(line((x + q * 100, y - 118), (x + q * 100, -870), w=8) for q in SIDES)
    s += put(cat(), -800, -868, 2.4) + put(man(0.0, OUT), 830, -868, 3.0, flip=True) + soft((700, -700), (740, -660), (780, -700), w=7) + line((690, -704), (790, -704), w=7) + many(ringed(x, y, 9, 6, 6) + soft((x, y + 8), (x - 26, y + 34), (x - 34, y + 10), (x, y + 8), w=4) + soft((x, y + 8), (x + 26, y + 34), (x + 34, y + 10), (x, y + 8), w=4) for x, y in ((-520, 640), (-600, 460), (540, 340), (-480, 820), (640, 200), (-560, 200), (480, 850)))
    # the glasshouse round it all
    s += many(line((q * 890, -870), (q * 890, 480), (q * 560, 930), w=10) + many(line((q * 890, y), (q * 730, y), w=6) for y in (-100, 160, 420)) + line((q * 730, -80), (q * 730, 660), w=6) + put(soft((0, 0), (30, -60), (-10, -120), w=6) + many(ringed(10 * (-1) ** i, -40 * i - 20, 17, 5, 7) for i in range(3)), q * 800, 160, 1.0) for q in SIDES)
    return tall(s + ground(h), 4)


def fishofthedayagain():
    """There is a choice. The choice is fish."""
    h = span(4) / 2; s = []
    # him: back, white front, feet, flippers, a bow tie, a beak in the air
    s += soft((-120, 420), (-300, 200), (-340, -200), (-250, -620), (-140, -780), w=13) + soft((120, 420), (300, 200), (340, -200), (250, -620), (140, -780), w=13) + soft((-140, -780), (0, -820), (140, -780), w=11) + soft((-90, 330), (-210, 100), (-230, -260), (-120, -660), (0, -720), (120, -660), (230, -260), (210, 100), (90, 330), w=8)
    s += soft((-120, 420), (-150, 560), (-80, 680), (60, 690), (150, 580), (120, 420), w=12) + shape((130, 640), (330, 720), (144, 570), w=10) + line((136, 606), (300, 700), w=6) + ringed(50, 610, 23, 8, 10) + soft((14, 652), (50, 666), (88, 648), w=6) + soft((-90, 450), (-40, 560), (-100, 640), w=7) + shape((-10, 380), (-100, 430), (-100, 330), w=9) + shape((10, 380), (100, 430), (100, 330), w=9) + ringed(0, 380, 18, 7, 9) + many(ringed(0, y, 12, 6, 7) for y in (200, 60, -80))
    s += many(soft((q * 60, -810), (q * 40, -866), (q * 250, -866), (q * 230, -820), (q * 140, -790), w=10) + many(line((q * (110 + 50 * i), -866), (q * (106 + 46 * i), -838), w=5) for i in range(3)) for q in SIDES)
    # one flipper up with a tray and a tower of covers and fish; the other with a cloth and the bill
    s += soft((270, 230), (400, 160), (520, 280), (560, 420), w=12) + soft((330, 20), (470, 0), (600, 220), (610, 420), w=12) + ringed(590, 450, 230, 11, 30, .13)
    s += many(put(fish(1.0), x, y, k, turn=t) for x, y, k, t in ((490, 520, 1.0, 0.0), (680, 520, 1.0, 3.14), (590, 590, 1.0, .1), (520, 660, .9, 3.1), (660, 670, .9, 0.0), (590, 740, .9, .2))) + soft((520, 790), (530, 870), (600, 900), (670, 870), (680, 790), w=10) + line((500, 788), (700, 788), w=9) + ringed(600, 916, 14, 6, 8)
    s += soft((-270, 230), (-420, 120), (-430, -60), (-330, -130), w=12) + soft((-330, 20), (-350, -10), (-320, -40), w=9) + shape((-470, 60), (-310, 20), (-330, -330), (-480, -290), w=9) + many(line((-464 + 4 * i, -200 - 26 * i), (-344 + 4 * i, -230 - 26 * i), w=5) for i in range(2)) + many(line((-456 + 40 * i, -290 - 10 * i), (-458 + 40 * i, -316 - 10 * i), w=5) for i in range(4))
    # tables at three heights: seals, a walrus with a napkin, a bear asking for something else; a chick with the bread; the kitchen hatch
    for x, y, f in ((-690, -640, 0), (690, -640, 1), (-700, 60, 0)):
        s += line((x - 150, y), (x + 150, y), w=10) + line((x, y), (x, y - 200), w=9) + line((x - 70, y - 206), (x + 70, y - 206), w=8) + soft((x - 150, y), (x - 140, y - 60), (x - 100, y - 20), (x - 60, y - 70), w=6) + ringed(x, y + 14, 44, 6, 14, .25) + put(fish(.5), x, y + 26, 1.0)
        for q in SIDES: s += put(soft((-40, -200), (-60, 0), (-30, 110), (20, 140), (50, 100), (40, 0), (60, -200), w=9) + ringed(14, 96, 9, 5, 7) + shape((44, 100), (70, 92), (44, 80), w=5) + many(line((40, 82 - 8 * i), (86, 90 - 20 * i), w=4) for i in range(2)), x - q * 190, y, .92, flip=q < 0)
    s += box(-890, 330, -500, 640, 10) + line((-900, 330), (-480, 330), w=11) + put(man(0.0, UP), -770, 336, 2.6) + soft((-800, 520), (-820, 600), (-770, 620), (-720, 600), (-740, 520), w=8) + put(fish(.8), -590, 430, 1.0, turn=1.2) + ringed(-590, 350, 60, 8, 14, .3) + many(soft((-690 + 40 * i, 660), (-710 + 40 * i, 720), (-680 + 40 * i, 780), w=6) for i in range(4))
    s += put(soft((-30, 0), (-46, 80), (-20, 140), (20, 140), (46, 80), (30, 0), (-30, 0), w=8) + ringed(12, 116, 7, 5, 7) + shape((26, 118), (50, 108), (26, 104), w=5) + line((-60, 156), (60, 156), w=7) + many(ringed(-30 + 30 * i, 172, 14, 5, 8) for i in range(3)), 420, -868, 1.7, flip=True) + many(star(x, y, r) for x, y, r in ((-300, 760, 28), (300, 860, 24), (-420, 880, 22), (860, 700, 24), (850, 300, 22), (360, 540, 18)))
    s += shape((640, -40), (760, 160), (880, -40), w=9) + soft((560, -40), (740, -70), (h, -40), w=8) + soft((700, 60), (740, 40), (780, 70), (816, 60), w=6)
    return tall(s + ground(h), 4)


def justthefringe():
    """He has asked for it to look natural."""
    h = span(4) / 2; s = []
    # the lion from the front, in the chair: face, muzzle, eyes, a mane done up in rollers all the way round
    s += soft((-190, 420), (-210, 250), (-120, 90), (0, 60), (120, 90), (210, 250), (190, 420), (90, 520), (-90, 520), (-190, 420), w=12) + shape((-50, 270), (50, 270), (0, 214), w=9) + soft((0, 214), (-20, 160), (-90, 166), w=8) + soft((0, 214), (20, 160), (90, 166), w=8) + soft((-60, 130), (0, 104), (60, 130), w=8)
    s += many(ringed(q * 90, 356, 27, 8, 11) + ringed(q * 84, 350, 9, 6, 7) + soft((q * 50, 410), (q * 94, 430), (q * 140, 404), w=8) + many(line((q * 70, 196 - 14 * i), (q * 230, 216 - 34 * i), w=5) for i in range(3)) + many(ringed(q * (50 + 22 * i), 190 - 8 * (i % 2), 5, 4, 5) for i in range(3)) for q in SIDES)
    for j, (n, r) in enumerate(((13, 300), (18, 410))):
        for i in range(n):
            t = -.36 * math.pi + 1.72 * math.pi * (i + .5) / n; x, y = r * .98 * math.cos(t), 290 + r * math.sin(t)
            s += put(box(-46, -26, 46, 26, 8) + ringed(-46, 0, 26, 6, 9, 1.0) + line((-20, -26), (-20, 26), w=5) + line((14, -26), (14, 26), w=5), x, y, .96, turn=t + math.pi / 2)
    # the cape, two paws out from under it, the chair and its pump
    s += soft((-130, 60), (-330, -80), (-420, -420), (-400, -560), w=12) + soft((130, 60), (330, -80), (420, -420), (400, -560), w=12) + soft(*[(-400 + 50 * i, -560 - 30 * (i % 2)) for i in range(17)], w=9) + many(soft((q * 70, 20), (q * 130, -240), (q * 170, -540), w=6) for q in SIDES) + many(ringed(q * 230, -610, 62, 10, 15, .8) + many(line((q * 230 + d, -640), (q * 230 + d, -590), w=6) for d in (-24, 0, 24)) for q in SIDES)
    s += box(-90, -800, 90, -640, 9) + ringed(0, -840, 200, 10, 26, .13) + line((90, -740), (190, -700), w=8) + soft((400, -500), (560, -640), (520, -800), (600, -830), w=9) + ringed(612, -808, 28, 8, 10)
    # the staff: one on a ladder with a dryer, one with a comb as big as she is, one with a magazine for him, sweeping up
    s += ladder(-640, -870, -560, 200, 17, 80) + put(man(.1, UP), -590, 100, 2.9) + put(soft((-20, 0), (0, 50), (60, 60), (120, 80), (120, 10), (60, 20), (20, 20), (10, -30), w=8), -540, 300, 1.0) + many(line((-400 - 10 * i, 350 + 24 * i), (-360 - 10 * i, 350 + 28 * i), w=5) for i in range(3))
    s += ladder(700, -870, 590, 260, 18, 80) + put(man(.1, UP), 610, 150, 2.9, flip=True) + line((470, 440), (640, 340), w=10) + many(line((480 + 24 * i, 434 - 14 * i), (464 + 24 * i, 396 - 14 * i), w=5) for i in range(7)) + folk(-868, 2.7, (-820, .2, HAUL), (800, 0.0, OUT, None, True)) + line((-760, -700), (-700, -868), w=7) + many(line((-700, -830), (-730 + 15 * i, -870), w=5) for i in range(5)) + many(soft((-540 + 40 * i, -860), (-520 + 40 * i, -830), (-500 + 40 * i, -860), w=5) for i in range(4))
    # mirrors with bulbs, a zebra under a dryer having gone plain, a shelf of bottles, a price list
    for q in SIDES: s += box(q * 790 - 100, 440, q * 790 + 100, 760, 9) + many(ringed(q * 790 + dx, y, 14, 5, 8) for dx in (-122, 122) for y in (470, 560, 650, 740)) + soft((q * 790 - 50, 480), (q * 790 - 60, 620), (q * 790, 700), (q * 790 + 60, 620), (q * 790 + 50, 480), w=6) + line((q * 890, 400), (q * 690, 400), w=9)
    s += many(box(x, -20, x + 34, 40 + 14 * (i % 3), 6) + box(x + 9, 40 + 14 * (i % 3), x + 25, 58 + 14 * (i % 3), 5) for i, x in enumerate((-890, -840, -790, -740, 700, 760, 820, 870))) + line((-h, -20), (-690, -20), w=9) + line((690, -20), (h, -20), w=9) + many(line((q * 860, -120 - 40 * i), (q * 740, -120 - 40 * i), w=6) for q in SIDES for i in range(4)) + many(box(q * 800 - 90, -290, q * 800 + 90, -80, 8) for q in SIDES)
    s += many(star(x, y, r) for x, y, r in ((-560, 860, 26), (560, 860, 26), (-890, 860, 22), (880, 880, 22))) + put(mouse(), -300, -868, 1.9) + put(mouse(), 330, -868, 1.9, flip=True)
    return tall(s + ground(h), 4)


def stilldrawingit():
    """It will know when it has finished. It has got as far as the feet."""
    h = span(4) / 2; s = []
    # the pencil, bending over to its own point: rubber, ferrule, six sides, sharpened end
    a = np.array([(-520, 560), (-330, 800), (0, 850), (280, 700), (380, 380), (330, 60), (200, -230)], float); n = 60; t = np.linspace(0, 1, n); u = np.linspace(0, 1, len(a)); mid = np.column_stack([np.interp(t, u, a[:, i]) for i in (0, 1)])
    for _ in range(9): mid[1:-1] = (mid[:-2] + 2 * mid[1:-1] + mid[2:]) / 4
    d = np.gradient(mid, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); o = np.column_stack([-d[:, 1], d[:, 0]]); off = lambda w: [tuple(p) for p in (mid + w * o)[::4]] + [tuple(mid[-1] + w * o[-1])]
    s += soft(*off(84), w=12) + soft(*off(-84), w=12) + soft(*off(30), w=7) + soft(*off(-30), w=7)
    e, f, g = mid[-1], d[-1], o[-1]; tip = e + 290 * f; s += line(tuple(e + 84 * g), tuple(tip), w=12) + line(tuple(e - 84 * g), tuple(tip), w=12) + soft(tuple(e + 84 * g), tuple(e + 57 * g + 44 * f), tuple(e + 30 * g), tuple(e + 50 * f), tuple(e - 30 * g), tuple(e - 57 * g + 44 * f), tuple(e - 84 * g), w=8) + line(tuple(e + 200 * f + 27 * g), tuple(e + 200 * f - 27 * g), w=8)
    e, f, g = mid[0], -d[0], o[0]; s += many(line(tuple(e + k * f + 90 * g), tuple(e + k * f - 90 * g), w=8) for k in (0, 26, 52, 78)) + line(tuple(e + 84 * g), tuple(e + 78 * f + 84 * g), w=10) + line(tuple(e - 84 * g), tuple(e + 78 * f - 84 * g), w=10) + soft(tuple(e + 78 * f + 80 * g), tuple(e + 190 * f + 70 * g), tuple(e + 226 * f), tuple(e + 190 * f - 70 * g), tuple(e + 78 * f - 80 * g), w=11)
    # what it is drawing: itself again, small, as far as the feet, and a line running off along the floor
    q = tuple(tip); s += soft(q, (40, -560), (-120, -600), (-230, -520), (-250, -330), (-330, -170), (-450, -190), w=9) + soft((-460, -260), (-370, -260), (-320, -360), (-300, -540), (-190, -670), (-20, -650), w=9) + line((-450, -190), (-500, -200), (-510, -250), (-460, -260), w=8) + many(line((x, -650), (x - 10, -790), (x + 40, -796), w=8) for x in (-190, -110)) + ringed(-384, -214, 11, 5, 7) + soft((-430, -236), (-410, -248), (-386, -240), w=5)
    s += soft((-900, -830), (-700, -810), (-480, -836), (-240, -812), (60, -838), (400, -812), (h, -834), w=7)
    # who is helping: people holding the paper flat, one rubbing out the sun, one sharpening, shavings like fans; things it did earlier
    s += folk(-868, 2.6, (-820, 0.0, HAUL), (560, 0.0, UP), (760, .1, OUT, "tall", True)) + many(soft(*[(x + r * math.cos(v), y + r * .8 * math.sin(v)) for v, r in zip(np.linspace(0, 4.6, 12), np.linspace(24, 86, 12))], w=7) + many(line((x + 30 * math.cos(v), y + 24 * math.sin(v)), (x + 66 * math.cos(v), y + 52 * math.sin(v)), w=5) for v in np.linspace(.4, 4.0, 6)) for x, y in ((620, -420), (820, -560), (-760, -500)))
    s += house(-740, 40, k=2.0) + soft((-690, 250), (-650, 300), (-700, 350), (-650, 410), w=6) + sunny(720, 640, 100) + line((840, 800), (600, 500), w=7) + box(-900, 420, -700, 560, 7) + many(line((-880 + 34 * i, 440), (-880 + 34 * i, 540), w=5) for i in range(6)) + put(cat(), 640, 60, 3.0) + put(hen(), 830, 70, 2.4, flip=True) + line((540, 56), (h, 56), w=8)
    s += put(man(0.0, OUT), -40, 330, 3.4) + soft((-150, 326), (0, 310), (140, 326), w=7) + many(cloud(x, y, k) for x, y, k in ((-820, 780, 1.4), (560, 860, 1.1), (-560, 340, 1.0), (830, 340, 1.1))) + many(star(x, y, 24) for x, y in ((-140, 560), (120, 600), (-250, 470)))
    return tall(s + ground(h), 4)


def itisforyou():
    """He only came in to get out of the rain. Now there is a queue."""
    h = span(4) / 2; s = []
    # the box: plinth, posts, a sign, a domed top with a hole made in it, small panes
    s += box(-310, -870, 310, -810, 11) + line((-280, -810), (-280, 430), w=13) + line((280, -810), (280, 430), w=13) + line((-236, -800), (-236, 320), w=7) + line((236, -800), (236, 320), w=7) + box(-300, 330, 300, 430, 11) + many(line((-200 + 58 * i, 356), (-200 + 58 * i, 404), w=7) + line((-200 + 58 * i, 404 if i % 2 else 356), (-164 + 58 * i, 404 if i % 2 else 356), w=7) for i in range(8)) + soft((-300, 430), (-230, 510), (-90, 540), w=12) + soft((300, 430), (230, 510), (90, 540), w=12)
    s += many(line((q * 236, y), (q * 196, y), w=6) for q in SIDES for y in range(-740, 320, 130)) + line((-236, -640), (-90, -640), w=6) + line((90, -640), (236, -640), w=6)
    # the giraffe, folded: legs in every corner, body, a neck out through the roof and down again to the receiver
    s += soft((-190, -260), (-220, -60), (-120, 60), (110, 60), (210, -60), (180, -260), (0, -320), (-190, -260), w=12) + many(ringed(x, y, r, 6, 7, .9) for x, y, r in ((-120, -60, 40), (0, -140, 44), (110, -50, 38), (-60, -230, 32), (100, -200, 34), (-10, -10, 28)))
    for q in SIDES: s += soft((q * 150, -270), (q * 214, -420), (q * 70, -560), (q * 130, -790), w=10) + soft((q * 90, -300), (q * 140, -420), (q * 10, -560), (q * 70, -790), w=10) + shape((q * 60, -800), (q * 140, -800), (q * 136, -760), (q * 66, -760), w=8)
    s += soft((-70, 60), (-100, 300), (-60, 640), (60, 860), (260, 890), (420, 780), (440, 560), w=12) + soft((70, 60), (40, 300), (60, 600), (140, 740), (250, 770), (320, 690), (330, 570), w=12) + many(ringed(x, y, r, 6, 7, .9) for x, y, r in ((-20, 190, 30), (-20, 580, 32), (50, 720, 30), (190, 826, 32), (330, 790, 28), (385, 670, 28)))
    s += soft((440, 560), (500, 520), (480, 420), (420, 330), (350, 330), (330, 420), (330, 570), w=11) + many(ringed(x, 372, 10, 5, 7) for x in (380, 424)) + ringed(446, 480, 16, 7, 9) + soft((364, 344), (390, 330), (416, 346), w=5) + soft((480, 540), (580, 590), (590, 540), (490, 500), w=9) + many(line((x, 580), (x + 10, 640), w=8) + ringed(x + 12, 652, 13, 6, 8) for x in (380, 420))
    s += put(soft((-16, 60), (-40, 40), (-40, -40), (-16, -60), w=11) + box(-30, 34, 14, 70, 8) + box(-30, -70, 14, -34, 8), 540, 420, 1.25) + soft((500, 360), (580, 280), (420, 200), (540, 120), (300, 40), w=6) + ringed(300, 40, 12, 5, 7)
    # the rain and the queue: umbrellas, a hippopotamus with a coin, a dog; a lamp post; a tall building with one lit window
    s += many(line((x, y), (x - 16, y - 50), w=5) for x, y in ((-820, 640), (-700, 520), (-580, 700), (-460, 560), (-360, 760), (-860, 300), (-620, 260), (-420, 280), (640, 700), (760, 560), (860, 720), (700, 330), (860, 260), (820, 440), (-760, 860), (-540, 880), (640, 880)))
    for x, k, q in ((-440, 2.6, 0), (-600, 2.3, 0), (460, 2.6, 1), (620, 2.3, 1)): s += put(man(0.0, UP), x, -868, k, flip=q) + soft((x - 88, -868 + 96 * k), (x, -868 + 136 * k), (x + 88, -868 + 96 * k), w=9) + line((x - 88, -868 + 96 * k), (x + 88, -868 + 96 * k), w=6) + line((x, -868 + 96 * k), (x + (10 if q else -10), -868 + 50 * k), w=5)
    s += put(soft((-120, 0), (-140, 150), (-80, 250), (60, 260), (130, 210), (180, 200), (200, 130), (140, 100), (120, 0), w=10) + ringed(120, 200, 9, 5, 7) + ringed(186, 160, 8, 5, 6) + many(ringed(x, 270, 14, 6, 8) for x in (50, 90)) + line((-60, 0), (-60, 70), w=7) + line((60, 0), (60, 70), w=7), -790, -868, 1.0) + put(dog(), 800, -868, 2.0, flip=True)
    s += line((-700, -590), (-700, 60), w=10) + soft((-700, 60), (-690, 130), (-610, 130), w=9) + shape((-650, 120), (-570, 120), (-590, 60), (-630, 60), w=8) + many(line((-650 + 40 * i, 40), (-680 + 70 * i, -40), w=5) for i in range(3)) + box(690, -500, 890, 180, 9) + many(box(716 + 92 * i, -440 + 150 * j, 772 + 92 * i, -350 + 150 * j, 6) for i in range(2) for j in range(4)) + many(cloud(x, y, k) for x, y, k in ((-740, 760, 1.5), (-460, 440, 1.1), (760, 820, 1.4), (-840, 460, 1.1)))
    return tall(s + ground(h), 4)


def elevenofthem():
    """All sizes. Please ask. Please ask quietly."""
    h = span(4) / 2; s = []
    # him, asleep against nothing: boots, a long coat, folded hands, a chin on a chest
    s += soft((-150, -200), (-250, -420), (-300, -640), w=12) + soft((150, -200), (250, -420), (300, -640), w=12) + line((-300, -640), (300, -640), w=10) + line((0, -260), (0, -640), w=7) + many(soft((q * 90, -640), (q * 80, -780), (q * 60, -866), w=10) + line((q * 190, -640), (q * 180, -780), w=10) + soft((q * 60, -866), (q * 330, -866), (q * 320, -800), (q * 180, -780), w=11) for q in SIDES)
    s += many(soft((q * 150, -200), (q * 260, -300), (q * 210, -450), (q * 40, -470), w=11) + soft((q * 130, -330), (q * 150, -400), (q * 40, -410), w=9) for q in SIDES) + many(ringed(0, y, 11, 6, 7) for y in (-300, -360, -540, -600)) + soft((-46, -470), (0, -500), (46, -470), (46, -408), (0, -392), (-46, -408), (-46, -470), w=8)
    s += soft((-130, -40), (-140, -160), (-70, -240), (70, -240), (140, -160), (130, -40), w=12) + many(soft((q * 28, -100), (q * 62, -120), (q * 96, -100), w=8) + soft((q * 8, -174), (q * 60, -160), (q * 116, -200), w=9) for q in SIDES) + soft((-14, -90), (-30, -146), (20, -146), w=7) + soft((-30, -206), (0, -214), (30, -206), w=6)
    # eleven hats, one on another, no two alike
    rows = ((-40, 330, 120, 96, 0), (56, 240, 130, 70, 1), (126, 300, 90, 60, 2), (186, 190, 104, 110, 0), (296, 270, 120, 50, 1), (346, 170, 96, 84, 2), (430, 230, 84, 60, 0), (490, 160, 90, 76, 1), (566, 200, 74, 56, 2), (622, 130, 66, 90, 0), (712, 160, 60, 70, 3))
    for i, (y, b, w, k, kind) in enumerate(rows):
        x = 26 * math.sin(1.7 * i); s += ringed(x, y, b, 10, 24, .10)
        if kind == 0: s += line((x - w, y), (x - .94 * w, y + k), w=10) + line((x + w, y), (x + .94 * w, y + k), w=10) + line((x - .94 * w, y + k), (x + .94 * w, y + k), w=8) + line((x - w, y + 24), (x + w, y + 24), w=6)
        elif kind == 1: s += soft((x - w, y), (x - .9 * w, y + .9 * k), (x, y + 1.05 * k), (x + .9 * w, y + .9 * k), (x + w, y), w=10) + soft((x - w, y + 18), (x, y + 10), (x + w, y + 18), w=6) + ringed(x + .7 * w, y + 24, 14, 6, 8)
        elif kind == 2: s += many(soft((x + w * (-1 + .5 * j), y + 4), (x + w * (-.86 + .5 * j), y + k), (x + w * (-.5 + .5 * j), y + 4), w=8) for j in range(4))
        else: s += line((x - w, y), (x, y + 190), w=10) + line((x + w, y), (x, y + 190), w=10) + star(x, y + 70, 24) + ringed(x, y + 204, 16, 7, 9)
    # monkeys in the trees on either side, every one in a hat that was his
    monkey = lambda x, y, k, f=False: put(ringed(0, 90, 34, 8, 12) + ringed(0, 80, 18, 6, 9, .8) + many(ringed(q * 40, 96, 11, 6, 8) + ringed(q * 11, 102, 5, 5, 6) + soft((q * 20, 50), (q * 70, 40), (q * 60, 104), (q * 34, 124), w=7) + soft((q * 14, -10), (q * 60, -10), (q * 34, -56), w=7) for q in SIDES) + soft((-26, 58), (-34, 0), (0, -22), (34, 0), (26, 58), w=8) + soft((-20, -10), (-80, -30), (-90, 30), (-64, 34), w=6) + line((-56, 122), (56, 122), w=8) + soft((-32, 122), (-28, 162), (28, 162), (32, 122), w=8), x, y, k, f)
    for q in SIDES: s += soft((q * 900, -870), (q * 860, -400), (q * 890, 200), (q * 840, 900), w=13) + soft((q * 780, -870), (q * 760, -400), (q * 790, 200), (q * 750, 880), w=13) + many(soft((q * 770, y), (q * 600, y + 30), (q * 420, y - 10), w=11) + soft((q * 770, y - 40), (q * 600, y - 6), (q * 420, y - 10), w=8) for y in (-250, 180, 560)) + many(put(soft((0, 0), (40, 40), (100, 30), (120, 0), (80, -20), (0, 0), w=7) + line((0, 0), (110, 2), w=4), q * x, y, 1.0, flip=q < 0) for x, y in ((380, 170), (400, 560), (430, -260), (620, 220), (560, 600), (640, -210)))
    s += monkey(-600, -160, 1.25) + monkey(590, -160, 1.25, True) + monkey(-560, 270, 1.3) + monkey(570, 270, 1.3, True) + monkey(-590, 660, 1.1) + monkey(580, 660, 1.1, True)
    s += put(soft((-100, 0), (-70, 130), (70, 130), (100, 0), (-100, 0), w=9) + many(line((-60 + 40 * i, 6), (-50 + 34 * i, 124), w=5) for i in range(4)), -520, -868, 1.2) + put(dog(), 440, -868, 2.2, flip=True) + many(put(line((-10, 0), (30, 0), (-10, -40), (30, -40), w=8), 230 + 70 * i, 0 + 80 * i, 1.0 + .3 * i) for i in range(2))
    s += put(man(.3, OUT), -660, -868, 2.6) + many(put(bird(1.0, i % 2), x, y, 1.6) for i, (x, y) in enumerate(((-340, 820), (330, 840), (-300, 480), (330, 440))))
    return tall(s + ground(h), 4)


OVERHEAD = {"Onlyashower": onlyashower, "Thisisyourcard": thisisyourcard, "Mindthepiano": mindthepiano, "Middleoftheroad": middleoftheroad, "Ithasbeenfed": ithasbeenfed, "Fishofthedayagain": fishofthedayagain, "Justthefringe": justthefringe, "Stilldrawingit": stilldrawingit, "Itisforyou": itisforyou, "Elevenofthem": elevenofthem}
