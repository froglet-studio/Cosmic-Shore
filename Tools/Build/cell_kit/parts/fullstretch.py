"""Ten more tall pictures (see murals.py and headroom.py), each one big thing from the floor of a cell to its roof: a gramophone with dancers on the record, an
elephant on a ball, a scarecrow giving tea to the crows, an ostrich and where its head has got to, a juggler, a strong man, a Christmas tree with the star going on,
the cow going over the moon, a helter-skelter and a camel going through the eye of a needle."""
from __future__ import annotations

import math

import numpy as np

from .bigpictures import HAUL, dog, sunny
from .crosssections import many
from .excursions import OUT, UP, folk, tree
from .farafield import panes
from .friezes import TAU, bird, line, man, put, ringed, shape, soft, span
from .headroom import around, ground, ladder, note
from .insides import owl, rabbit
from .murals import cloud, fish, tall
from .outsides import gull, star
from .premises import lamp
from .storeys import box, chair
from .whereabouts import cat, hen, mouse

SIDES = (-1, 1)


def moon(x, y, r):
    """A full moon with a face on it."""
    return ringed(x, y, r, 11, 30) + many(ringed(x + q * r * .34, y + r * .2, r * .1, 7, 9) for q in SIDES) + soft((x - r * .42, y - r * .28), (x, y - r * .54), (x + r * .42, y - r * .28), w=8) + soft((x, y + r * .1), (x + r * .1, y - r * .12), (x - r * .04, y - r * .14), w=6)


def stillgoinground():
    """She put it on in nineteen twenty-six, for just the one dance."""
    h = span(4) / 2; s = []
    # the box, its drawer, the turntable, the record and its grooves
    s += box(-420, -700, 420, -330, 12) + box(-390, -670, 390, -360, 6) + line((-460, -330), (460, -330), w=11) + line((-460, -700), (460, -700), w=11) + many(line((q * 440, -700), (q * 470, -870), w=10) + line((q * 380, -700), (q * 400, -870), w=8) for q in SIDES)
    s += many(ringed(0, -270, r, w, 34, .16) for r, w in ((400, 10), (330, 5), (260, 5), (120, 7))) + line((-400, -272), (-396, -300), w=7) + line((400, -272), (396, -300), w=7) + line((420, -520), (560, -520), (560, -420), w=10) + ringed(560, -396, 24, 8, 10)
    # the arm and the horn: a great flower of a horn, up and over to the left
    s += line((330, -330), (380, -150), w=9) + soft((380, -150), (300, -100), (170, -180), (120, -250), w=9) + ringed(140, -240, 24, 7, 10) + soft((370, -150), (440, 30), (400, 200), (280, 300), w=11) + soft((410, -160), (490, 20), (470, 220), (330, 390), w=11)
    s += soft((280, 300), (200, 200), (85, 130), w=11) + soft((330, 390), (230, 590), (-40, 810), (-330, 902), w=11)
    q = [(-125 + 205 * math.cos(a), 515 + 385 * math.sin(a)) for a in np.linspace(0, TAU, 33)[:-1]]; q = [(x - .53 * (y - 515), y) for x, y in q]
    s += shape(*q, w=11) + many(soft((300, 345), ((300 + p[0]) / 2 + 20, (345 + p[1]) / 2 + 20), p, w=5) for p in q[1::4]) + shape(*[(-125 + .3 * (x + 125), 515 + .3 * (y - 515)) for x, y in q[::3]], w=7)
    # dancers going round on the record, one being sick of it, a small band on the lid
    for x, k, f in ((-300, 1.5, 0), (-190, 1.4, 1), (-60, 1.6, 0), (40, 1.5, 1), (225, 1.4, 0)): s += put(man(.2, OUT), x - 18, -262, k, flip=f) + put(man(.3, OUT), x + 30, -262, k * .94, flip=not f)
    # what comes out of it: notes, birds, a lady singing, somebody blown off his feet
    s += many(note(x, y, k, t) for x, y, k, t in ((-560, 760, 2.0, 1), (-740, 600, 1.7, 0), (-600, 420, 1.6, 0), (-800, 330, 1.5, 1), (-420, 880, 1.5, 0), (-660, 200, 1.4, 1), (-850, 840, 1.6, 0), (-520, 60, 1.3, 0))) + many(put(bird(1.0, i % 2), x, y, 1.6) for i, (x, y) in enumerate(((-700, 860), (-860, 480), (-640, 300)))) + put(man(.6, OUT), -800, -10, 2.2, turn=.7) + put(shape((-24, 0), (24, 0), (18, 40), (-18, 40), w=6) + line((-36, 0), (36, 0), w=6), -680, 90, 1.4, turn=-.6)
    # who winds it, who has heard it, the dog; a pile of records
    s += put(man(.4, HAUL), 640, -868, 3.3, flip=True) + put(dog(), -680, -868, 3.6) + many(ringed(826 + 6 * (i % 2), -850 + 24 * i, 96, 6, 18, .12) for i in range(9)) + put(cat(), 826, -646, 2.0) + put(chair(), 760, 60, 2.2, flip=True) + line((560, 58), (900, 58), w=9) + line((600, 58), (600, 0), w=7) + line((870, 58), (870, 0), w=7) + put(man(.1, UP), 720, 150, 2.4) + many(put(shape((0, 0), (40, 24), (40, -24), w=6), 560 + 90 * i, 640 + 70 * (i % 2), 1.3) for i in range(4))
    s += box(560, 440, 900, 580, 8) + many(panes(x, 460, x + 60, 560, 2, 2, 5) for x in (580, 660, 740, 820))
    return tall(s + ground(h), 4)


def elephant():
    """An elephant, sitting up: soles to the front, ears out, trunk in the air. About 600 wide and 900 tall from its seat at 0."""
    s = soft((-150, 420), (-240, 260), (-250, 90), (-150, 0), (150, 0), (250, 90), (240, 260), (150, 420), w=12) + many(ringed(q * 200, 20, 86, 10, 18) + many(ringed(q * 200 + d, 72 - abs(d) * .3, 16, 5, 7) for d in (-40, 0, 40)) for q in SIDES)
    s += soft((-150, 420), (-170, 600), (0, 700), (170, 600), (150, 420), w=12) + many(soft((q * 150, 640), (q * 330, 730), (q * 420, 560), (q * 340, 380), (q * 200, 380), (q * 156, 450), w=11) + soft((q * 180, 610), (q * 310, 660), (q * 360, 550), (q * 300, 440), w=6) + ringed(q * 80, 560, 17, 7, 9) + soft((q * 50, 596), (q * 84, 612), (q * 112, 592), w=6) + soft((q * 78, 430), (q * 120, 350), (q * 170, 350), w=9) for q in SIDES)
    return s + soft((-52, 520), (-70, 400), (-40, 320), (60, 320), (110, 420), w=10) + soft((52, 520), (40, 440), (20, 410), w=8) + many(soft((-58 + 4 * i, 480 - 40 * i), (-10, 468 - 40 * i), (36 - 5 * i, 484 - 38 * i), w=5) for i in range(4)) + soft((-120, 330), (0, 250), (120, 330), w=6)


def roundandup():
    """The mouse says it is all in the ankles."""
    h = span(4) / 2; s = []
    # the ball with its stars, on a see-saw plank on a drum
    s += ringed(0, -400, 250, 13, 40) + many(soft((q * 90, -168), (q * 160, -400), (q * 90, -632), w=7) for q in SIDES) + star(0, -400, 88) + star(-190, -400, 34) + star(190, -400, 34) + line((-520, -656), (520, -656), w=12) + line((-520, -680), (520, -680), w=8) + shape((-190, -870), (190, -870), (150, -690), (-150, -690), w=11) + many(line((-180 + 72 * i, -866), (-144 + 58 * i, -694), w=6) for i in range(6))
    s += put(elephant(), 0, -160, 1.12)
    # the blanket, the hat, the trunk's end with a parasol, and on that a mouse on one toe
    s += soft((-90, 616), (0, 660), (90, 616), w=8) + shape((-60, 636), (60, 636), (0, 800), w=9) + ringed(0, 814, 17, 6, 9) + many(ringed(x, y, 10, 5, 7) for x, y in ((-20, 670), (22, 676), (0, 726)))
    s += line((128, 312), (420, 700), w=8) + soft((230, 700), (350, 880), (520, 790), (590, 560), w=10) + many(soft((230 + 90 * i, 700 - 35 * i), (290 + 90 * i, 700 - 36 * i), (320 + 90 * i, 665 - 35 * i), w=6) for i in range(4)) + line((420, 700), (350, 850), w=5) + line((420, 700), (500, 800), w=5) + put(mouse(), 440, 850, 1.8)
    # the plank's ends: plates spinning on sticks, a dog each; the ring and the crowd
    for q in SIDES: s += many(line((q * x, -652), (q * (x + d), y), w=6) + ringed(q * (x + d), y + 8, 62, 7, 13, .22) for x, d, y in ((330, 30, -290), (420, 60, -160), (500, 90, -340))) + put(dog(), q * 470, -652, 1.7, flip=q > 0)
    s += many(shape((-h + 156 * i + 6, -870), (-h + 156 * i + 146, -870), (-h + 156 * i + 146, -800), (-h + 156 * i + 6, -800), w=7) + star(-h + 156 * i + 76, -836, 22) for i in range(12) if abs(-h + 156 * i + 76) > 250) + folk(-796, 1.5, (-820, 0.0, UP), (-740, .1, OUT), (-660, 0.0, UP, "tall"), (640, 0.0, UP), (730, .1, OUT, None, True), (830, 0.0, UP, "tall", True))
    # the tent: poles, swags, two people on trapezes, lamps, flags
    for q in SIDES: s += line((q * 800, -640), (q * 800, 900), w=11) + many(line((q * 776, y), (q * 824, y + 40), w=6) for y in range(-600, 880, 130)) + soft((q * 940, 760), (q * 700, 700), (q * 480, 930), w=9) + soft((q * 940, 830), (q * 740, 790), (q * 600, 930), w=6) + line((q * 580, 930), (q * 640, 330), w=5) + line((q * 500, 930), (q * 560, 330), w=5) + line((q * 540, 330), (q * 660, 330), w=8) + put(man(.1, UP), q * 604, 190, 1.9, turn=q * .15) + lamp(q * 700, 560, 60) + many(shape((q * (930 - 44 * i), 60), (q * (900 - 44 * i), 60), (q * (915 - 44 * i), 10), w=5) for i in range(3)) + line((q * 940, 62), (q * 800, 62), w=5)
    s += line((-800, -40), (-560, -40), w=8) + put(man(.2, OUT), -690, -36, 2.0) + ladder(-900, -640, -870, -40, 12, 50) + put(man(0.0, UP), 660, -640, 2.6, flip=True) + soft((700, -500), (780, -430), (860, -520), (900, -440), w=5)
    return tall(s + ground(h), 4)


def crow(x, y, k=1.0, flip=False):
    return put(soft((0, 40), (30, 84), (78, 88), (96, 60), (70, 20), (10, -6), (-90, -20), (-40, 24), (0, 40), w=8) + shape((92, 74), (150, 58), (92, 52), w=6) + ringed(74, 66, 7, 5, 7) + line((20, -4), (16, -38), w=5) + line((46, 4), (44, -38), w=5) + soft((-20, 26), (20, 10), (-50, -8), w=5), x, y, k, flip)


def notscared():
    """It's his job, they know that, and nobody mentions it. One lump or two?"""
    h = span(4) / 2; s = []
    # the pole and the arms, the coat in rags, straw at the cuffs, the turnip head and the hat
    s += line((-22, -870), (-22, -560), w=9) + line((22, -870), (22, -560), w=9) + line((-760, 330), (-520, 330), w=9) + line((760, 330), (520, 330), w=9) + line((-760, 296), (-520, 296), w=9) + line((760, 296), (520, 296), w=9)
    for q in SIDES:
        s += soft((q * 90, 400), (q * 260, 390), (q * 540, 370), w=11) + soft((q * 210, 170), (q * 380, 210), (q * 540, 240), w=11) + line((q * 540, 370), (q * 550, 240), w=9) + many(line((q * 548, 250 + 24 * i), (q * (640 + 20 * (i % 2)), 232 + 32 * i), w=5) for i in range(5)) + soft((q * 210, 170), (q * 190, -100), (q * 260, -420), w=11) + line((q * 40, 380), (q * 30, 60), (q * 60, -390), w=8) + shape((q * 40, 380), (q * 130, 330), (q * 70, 210), w=8)
        s += line((q * 40, -420), (q * 60, -560), w=9) + line((q * 200, -440), (q * 180, -580), w=9) + many(line((q * (66 + 24 * i), -570), (q * (60 + 26 * i), -660 - 20 * (i % 2)), w=5) for i in range(5)) + line((q * 60, -560), (q * 180, -580), w=7) + box(q * 130 - 44, -180, q * 130 + 44, -80, 7) + many(line((q * 130 - 44 + 30 * i, -84), (q * 130 - 36 + 30 * i, -70), w=5) for i in range(3))
    s += line(*[(-260 + 52 * i, -420 - 44 * (i % 2)) for i in range(11)], w=9) + many(ringed(0, 140 - 120 * i, 15, 6, 8) for i in range(4)) + soft((-90, 400), (0, 350), (90, 400), w=8) + many(line((-60 + 30 * i, 396), (-76 + 38 * i, 340), w=5) for i in range(5))
    s += soft((-120, 660), (-150, 540), (-70, 430), (70, 430), (150, 540), (120, 660), w=11) + many(shape((q * 40, 570), (q * 90, 570), (q * 66, 616), w=7) for q in SIDES) + shape((-14, 540), (14, 540), (0, 570), w=6) + soft((-80, 510), (0, 470), (80, 510), w=8) + many(line((-60 + 30 * i, 506 - 8 * (2 - abs(i - 2))), (-60 + 30 * i, 480 - 8 * (2 - abs(i - 2))), w=5) for i in range(5)) + soft((-270, 640), (-100, 680), (100, 680), (270, 640), w=11) + soft((-270, 640), (0, 620), (270, 640), w=8) + soft((-140, 676), (-130, 830), (-30, 880), (60, 850), (130, 860), (140, 676), w=11) + soft((-138, 720), (0, 736), (140, 720), w=7) + soft((-138, 750), (0, 766), (140, 750), w=7)
    # who is up there: crows with cups, a pot, a cake, a cloth; one asleep in the hat, one doing his tie
    s += crow(-690, 374, 1.3) + crow(-330, 432, 1.3, True) + crow(660, 374, 1.3, True) + crow(350, 432, 1.2) + crow(30, 900, .9)
    s += line((-590, 384), (-450, 384), w=7) + many(ringed(x, 410, 20, 6, 9, .8) + soft((x + 18, 416), (x + 34, 410), (x + 18, 400), w=4) for x in (-560, -480)) + shape((440, 384), (560, 384), (550, 440), (450, 440), w=7) + line((446, 412), (554, 412), w=5) + soft((452, 440), (500, 470), (548, 440), w=6) + ringed(500, 474, 10, 5, 7) + crow(230, 40, 1.1, True)
    # the corn, a mouse in a pocket, a fox in the row, the farmer with a list; rooks at a table underneath
    for x in (-880, -790, -700, -610, 610, 700, 790, 880): s += soft((x, -870), (x + 10, -560), (x, -240), w=7) + many(soft((x, -760 + 150 * i), (x + q * 50, -660 + 150 * i), (x + q * 76, -720 + 150 * i), w=6) for i in range(3) for q in SIDES) + soft((x, -420), (x + 46, -380), (x + 50, -300), (x + 14, -290), (x, -420), w=6) + many(line((x - 2, -240), (x + d, -170), w=5) for d in (-30, 0, 30))
    s += put(mouse(), 130, -76, 1.2) + put(rabbit(), -520, -868, 1.8) + put(man(0.0, UP), 440, -868, 3.0, flip=True) + shape((370, -560), (430, -540), (410, -460), (350, -480), w=6) + line((-380, -720), (-220, -720), w=7) + line((-300, -720), (-300, -870), w=7) + crow(-420, -838, .8) + crow(-180, -838, .8, True) + ringed(-330, -704, 14, 5, 8) + ringed(-270, -704, 14, 5, 8)
    s += sunny(-620, 760, 80) + many(cloud(x, y, k) for x, y, k in ((560, 800, 1.5), (-820, 560, 1.1), (820, 590, 1.2), (-460, 60, 1.2), (500, 20, 1.1))) + many(gull(x, y, 1.4) for x, y in ((420, 640), (-420, 640), (-740, 100), (780, 120), (-700, -80)))
    return tall(s + ground(h), 4)


def ostrich(neck=True):
    """An ostrich bending down to the left, feet at 0: its neck goes to (-330, 0)."""
    s = soft((-140, 560), (-60, 700), (140, 720), (280, 600), (250, 480), (80, 420), (-90, 450), (-140, 560), w=12) + many(soft((160 + 30 * i, 690 - 40 * i), (330 + 20 * i, 780 - 60 * i), (390 + 6 * i, 690 - 70 * i), (250, 590 - 20 * i), w=7) for i in range(4)) + many(soft((-70 + 50 * i, 640 - 6 * i), (10 + 40 * i, 540 - 10 * i), (220 + 10 * i, 600 - 40 * i), w=6) for i in range(3)) + soft((-20, 460), (60, 500), (150, 470), w=6)
    s += many(line((x, 440), (x - 40, 230), (x + 10, 20), w=9) + line((x + 40, 430), (x - 4, 236), (x + 40, 20), w=9) + line((x + 26, 20), (x - 70, 0), w=9) + line((x + 26, 20), (x + 90, 0), w=9) for x in (-30, 120))
    return s + (soft((-140, 580), (-250, 560), (-330, 380), (-350, 0), w=10) + soft((-96, 470), (-200, 470), (-280, 330), (-296, 0), w=10) if neck else [])


def headinthesand():
    """Do shut the hole after you. You are letting the outside in."""
    h = span(4) / 2; s = []; g = 90
    # above: her, the dunes, two more, palms, a tourist with a camera, a lion being ignored
    s += put(ostrich(), 60, g, 1.05) + put(ostrich(), 640, g, .5) + put(ostrich(), -700, g, .46, flip=True)
    s += many(line((a, g), (b, g), w=11) for a, b in ((-h, -590), (-520, -330), (-230, 420), (490, h))) + many(soft((a, g - 34), ((a + b) / 2, g - 50), (b, g - 30), w=5) for a, b in ((-900, -640), (-200, 100), (150, 400), (560, 900)))
    s += put(man(.3, OUT), -420, g + 4, 1.8) + box(-372, g + 100, -336, g + 126, 6) + soft((-h, 330), (-700, 420), (-420, 340), w=6) + soft((420, 440), (700, 520), (h, 400), w=6) + sunny(-660, 740, 100) + put(tree(0, 0, .9), 860, g) + many(cloud(x, y, k) for x, y, k in ((620, 820, 1.4), (-300, 850, 1.2), (840, 660, 1.0))) + many(gull(x, y, 1.3) for x, y in ((-440, 660), (-820, 520), (480, 700)))
    # below: a neck down through the roof, and a head with something to say
    x0, x1 = -308, -252
    s += line((x0, g), (x0 + 6, -190), w=10) + line((x1, g), (x1 - 2, -170), w=10) + soft((x0 + 6, -190), (-340, -250), (-300, -330), (-200, -320), (-170, -260), (-200, -190), (x1 - 2, -170), w=11) + shape((-184, -230), (-60, -280), (-190, -310), w=9) + line((-184, -270), (-60, -280), w=6) + ringed(-250, -240, 24, 7, 11) + ringed(-244, -240, 8, 5, 7) + many(line((-262 + 14 * i, -212), (-272 + 18 * i, -180), w=5) for i in range(4)) + many(soft((x0 - 20, y), (-280, y - 24), (x1 + 20, y), w=6) for y in (-110, -80))
    for x, f in ((455, 1), (-555, 0)):
        q = -1 if f else 1
        s += line((x - 16, g), (x - 12, -330), w=8) + line((x + 16, g), (x + 12, -330), w=8) + put(soft((-12, 0), (-30, -40), (0, -80), (50, -70), (60, -30), (40, 0), (12, 0), w=8) + shape((56, -30), (124, -50), (54, -66), w=7) + ringed(22, -34, 13, 5, 8), x, -330, 1.1, flip=f) + line((x + q * 30, -300), (x + q * 40, -290), w=5)
    # the room: a table with cards, a lamp, a sofa, pictures of holes, a kettle, a shelf, and the ones who lived there first
    s += box(-880, -870, 880, -10, 10) + line((-880, -40), (880, -40), w=6) + line((-330, -560), (330, -560), w=10) + line((-250, -560), (-250, -870), w=8) + line((250, -560), (250, -870), w=8) + many(shape((x, -550), (x + 44, -550), (x + 60, -500), (x + 16, -500), w=6) for x in (-240, -160, 90, 170)) + lamp(60, -60, 110) + soft((-20, -550), (-30, -490), (30, -490), (20, -550), w=6) + line((0, -490), (0, -460), w=5)
    s += box(560, -870, 850, -700, 9) + soft((560, -700), (560, -560), (850, -560), (850, -700), w=9) + put(cat(), 700, -696, 1.8) + many(box(x, y, x + 110, y + 90, 7) + ringed(x + 55, y + 34, 32, 6, 11, .4) for x, y in ((-840, -200), (-160, -180), (620, -200), (740, -330))) + line((-860, -620), (-620, -620), w=8) + many(box(-850 + 38 * i, -616, -822 + 38 * i, -540 + 14 * (i % 3), 5) for i in range(6)) + put(rabbit(), -740, -868, 2.6) + put(rabbit(), -540, -868, 2.2, flip=True) + put(mouse(), 0, -868, 2.0) + soft((300, -868), (320, -760), (400, -740), (460, -800), (470, -868), w=8) + shape((455, -800), (520, -830), (462, -846), w=6) + ringed(424, -790, 7, 5, 7)
    return tall(s + ground(h, -880), 4)


def nineintheair():
    """He was only asked to hold the teapot."""
    h = span(4) / 2; s = []
    # the wheel, its post, him: legs, a striped jersey, arms out, a face looking up
    s += ringed(0, -640, 226, 12, 36) + ringed(0, -640, 200, 6, 30) + many(line((0, -640), (200 * math.cos(a), -640 + 200 * math.sin(a)), w=5) for a in around(12)) + ringed(0, -640, 26, 8, 10) + line((-14, -616), (-14, -230), w=9) + line((14, -616), (14, -230), w=9) + soft((-90, -220), (0, -250), (90, -220), (0, -196), (-90, -220), w=9)
    s += line((0, -640), (110, -560), w=8) + line((0, -640), (-110, -720), w=8) + soft((60, -200), (260, -330), (150, -550), w=12) + soft((-30, -220), (150, -330), (80, -550), w=11) + soft((80, -550), (100, -576), (210, -576), (150, -550), w=9) + soft((-70, -200), (-250, -420), (-160, -700), w=12) + soft((-20, -230), (-170, -430), (-90, -700), w=11) + soft((-160, -700), (-180, -730), (-40, -730), (-90, -700), w=9)
    s += soft((-90, -200), (-130, 0), (-120, 190), w=12) + soft((90, -200), (130, 0), (120, 190), w=12) + many(soft((-116 - 8 * (i == 2), -140 + 70 * i), (0, -160 + 70 * i), (116 + 8 * (i == 2), -140 + 70 * i), w=7) for i in range(5)) + soft((-120, 190), (0, 230), (120, 190), w=8)
    for q in SIDES: s += soft((q * 120, 190), (q * 330, 60), (q * 400, 200), (q * 430, 290), w=11) + soft((q * 122, 90), (q * 340, -40), (q * 460, 160), (q * 480, 280), w=11) + many(line((q * (430 + 16 * i), 290), (q * (410 + 34 * i), 350), w=7) for i in range(4))
    s += soft((-70, 230), (-110, 320), (-60, 430), (60, 430), (110, 320), (70, 230), (0, 210), (-70, 230), w=11) + many(ringed(q * 38, 366, 20, 7, 10) + ringed(q * 38, 374, 7, 5, 7) for q in SIDES) + ringed(0, 326, 18, 6, 9) + soft((-44, 280), (0, 262), (44, 280), w=7) + many(soft((q * 90, 400), (q * 150, 440), (q * 160, 340), (q * 104, 320), w=7) for q in SIDES) + shape((-60, 430), (60, 430), (40, 510), (-40, 510), w=8) + line((-90, 430), (90, 430), w=8)
    # what is in the air, round an arch: a teapot, a cat, a fish in its bowl, a chair, a lit candle, a clock, a cello, a hen, a small aunt
    P = [(a, 640 * math.cos(a), 330 + 480 * math.sin(a)) for a in np.linspace(.12, math.pi - .12, 9)]
    pot = ringed(0, 0, 60, 8, 14, .8) + soft((56, 0), (100, 10), (110, 50), w=8) + soft((-56, 20), (-110, 20), (-60, -24), w=7) + line((-30, 48), (30, 48), w=6) + ringed(0, 62, 10, 5, 7)
    clock = ringed(0, 0, 62, 9, 16) + line((0, 0), (0, 40), w=6) + line((0, 0), (30, -10), w=6) + many(ringed(q * 44, 66, 20, 6, 9) for q in SIDES) + many(line((q * 34, -54), (q * 54, -84), w=6) for q in SIDES)
    bowl = soft((-40, 60), (-80, 10), (-50, -50), (50, -50), (80, 10), (40, 60), w=8) + ringed(0, 60, 42, 6, 11, .2) + put(fish(), 0, 0, .7)
    candle = box(-14, -60, 14, 30, 7) + soft((0, 36), (-16, 60), (0, 96), (16, 60), (0, 36), w=6) + line((-44, -60), (44, -60), w=7)
    T = [pot, put(cat(), 0, -40, 1.7), bowl, put(chair(), 0, -50, 1.4), put(man(.1, UP), 0, -70, 2.0) + shape((-28, -30), (28, -30), (0, 40), w=6), clock, candle, put(hen(), 0, -20, 2.0), put(dog(), 0, -30, 1.6)]
    s += many(put(g, x, y, 1.15, turn=(-1) ** i * .3) for i, (g, (_, x, y)) in enumerate(zip(T, P))) + many(soft((x * .78, 330 + (y - 330) * .8), (x * .74 - 20 * math.copysign(1, x), 330 + (y - 330) * .68), w=5) for _, x, y in P)
    # the crowd: hands up under each, an aunt's sister, a hat with not much in it, a policeman
    s += folk(-868, 3.0, (-780, 0.0, UP), (-620, .1, UP), (-450, .1, UP), (450, .1, UP, None, True), (620, 0.0, UP, "tall", True), (790, .1, UP, None, True)) + soft((300, -868), (290, -820), (350, -800), (410, -820), (400, -868), w=7) + ringed(350, -812, 62, 6, 12, .2) + put(dog(), -330, -868, 1.6)
    s += many(box(q * 800 - 110, -430, q * 800 + 110, 160, 9) + shape((q * 800 - 130, 160), (q * 800 + 130, 160), (q * 800, 280), w=9) + many(panes(q * 800 + x, y, q * 800 + x + 70, y + 100, 2, 2, 5) for x in (-85, 15) for y in (-390, -220, -50)) for q in SIDES) + many(put(man(0.0, UP), q * 745, -60 - 170 * (q > 0), 1.0) for q in SIDES)
    s += many(cloud(x, y, k) for x, y, k in ((-800, 840, 1.2), (810, 830, 1.2))) + star(-240, 610, 24) + star(250, 600, 24)
    return tall(s + ground(h), 4)


def onearm():
    """Both ends say it is the other end that is heavy."""
    h = span(4) / 2; s = []
    # him: feet apart, leopard skin, a moustache, two great arms up
    for q in SIDES:
        s += soft((q * 50, -350), (q * 100, -560), (q * 150, -800), w=11) + soft((q * 190, -330), (q * 290, -560), (q * 240, -800), w=12) + soft((q * 150, -800), (q * 160, -860), (q * 330, -866), (q * 240, -800), w=10) + line((q * 150, -760), (q * 246, -760), w=6)
        s += soft((q * 190, -330), (q * 180, -180), (q * 260, 60), w=12) + soft((q * 260, 60), (q * 400, 100), (q * 470, 240), (q * 400, 420), (q * 410, 560), w=12) + soft((q * 150, 170), (q * 290, 230), (q * 310, 380), (q * 330, 560), w=11) + soft((q * 330, 300), (q * 390, 330), (q * 430, 290), w=6) + soft((q * 320, 560), (q * 310, 640), (q * 430, 640), (q * 420, 560), closed=True, w=9) + many(line((q * (340 + 24 * i), 636), (q * (340 + 24 * i), 600), w=5) for i in range(4))
        s += soft((q * 16, 96), (q * 80, 110), (q * 130, 80), (q * 160, 130), w=10) + soft((q * 16, 86), (q * 70, 70), (q * 120, 60), (q * 160, 130), w=8) + ringed(q * 40, 176, 13, 7, 8) + line((q * 20, 210), (q * 66, 204), w=8) + soft((q * 88, 190), (q * 124, 200), (q * 118, 140), (q * 86, 140), w=7)
    s += soft((-80, 70), (-96, 180), (-60, 280), (0, 300), (60, 280), (96, 180), (80, 70), (0, 20), closed=True, w=11) + ringed(0, 140, 15, 6, 9) + soft((-22, 62), (0, 52), (22, 62), w=6) + soft((-20, 298), (0, 330), (30, 310), w=6)
    s += line((-150, 60), (190, -330), w=9) + soft((-190, -330), (0, -370), (190, -330), w=10) + soft((-190, -270), (0, -310), (160, -280), w=8) + ringed(0, -300, 30, 7, 11) + many(ringed(x, y, 20, 6, 9, .8) for x, y in ((-110, -200), (-40, -140), (-120, -90), (30, -230), (-60, -20), (-130, 0), (-30, -240))) + soft((40, 20), (120, -40), (190, -20), w=6) + soft((-50, -350), (0, -400), (50, -350), w=7)
    # the bar, and at one end a village and at the other an elephant and a whale in a tub
    s += line((-880, 624), (-440, 624), w=10) + line((-310, 624), (310, 624), w=10) + line((440, 624), (880, 624), w=10) + line((-880, 594), (-440, 594), w=10) + line((-310, 594), (310, 594), w=10) + line((440, 594), (880, 594), w=10)
    s += many(box(x, 640, x + w, t, 8) + shape((x - 12, t), (x + w + 12, t), (x + w / 2, t + 80), w=8) + panes(x + 20, t - 60, x + w - 20, t - 14, 2, 1, 5) for x, w, t in ((-890, 100, 740), (-770, 90, 780), (-600, 100, 730))) + box(-670, 640, -610, 820, 8) + shape((-680, 820), (-600, 820), (-640, 930), w=8) + put(man(0.0, UP), -480, 632, 1.4) + put(hen(), -435, 640, .8)
    s += put(elephant(), 720, 650, .36) + put(soft((-90, 0), (-104, 60), (90, 60), (76, 0), closed=True, w=7) + soft((-70, 62), (-40, 120), (40, 110), (70, 62), w=7) + soft((66, 70), (100, 110), (80, 140), w=6) + ringed(-34, 86, 7, 5, 7), 510, 640, .9)
    # the rest of it: weights he had this morning, a judge, a small boy with a feather, the lady with the bell
    s += many(ringed(x - 90, -790, 74, 10, 17) + ringed(x + 90, -790, 74, 10, 17) + line((x - 20, -780), (x + 20, -780), w=8) + line((x - 20, -800), (x + 20, -800), w=8) for x in (-640,)) + shape((420, -870), (580, -870), (550, -740), (450, -740), w=10) + ringed(500, -712, 30, 8, 11) + line((460, -800), (540, -800), w=6)
    s += put(man(0.0, UP), 720, -868, 3.6, flip=True) + soft((640, -530), (600, -470), (650, -420), (680, -500), w=7) + line((640, -530), (650, -430), w=4) + line((-880, -340), (-440, -340), w=10) + many(line((x, -340), (x, -870), w=8) for x in (-860, -430)) + many(put(man(.1, OUT), x, -336, 2.4) for x in (-800, -660, -520)) + many(box(x - 30, -176, x + 40, -110, 6) for x in (-800, -660, -520)) + many(line((x - 8, -160), (x - 8 + 20 * (x == -660), -124), w=6) for x in (-800, -660, -520))
    s += many(put(shape((0, 0), (64, 0), (32, -70), w=6), -900 + 80 * i, 480 - 40 * math.sin(math.pi * i / 6)) for i in range(5)) + many(put(shape((0, 0), (64, 0), (32, -70), w=6), 540 + 80 * i, 460 + 30 * math.sin(math.pi * i / 4)) for i in range(5)) + star(0, 780, 60) + star(-150, 760, 34) + star(150, 760, 34) + star(620, 200, 40) + star(790, 60, 30) + star(-640, 220, 40) + star(-800, 90, 30)
    return tall(s + ground(h), 4)


def straightenthestar():
    """Left a bit. No, your left. No, that was the cat."""
    h = span(4) / 2; s = []
    # the tree in five skirts, its pot, its star
    T = [(-560, -260, 620), (-300, 20, 500), (-20, 270, 390), (240, 490, 280), (460, 690, 170)]
    for i, (a, b, w) in enumerate(T):
        n = 5 - i // 2; top = 40 + 24 * (4 - i)
        for q in SIDES: s += soft((q * top, b), (q * (top + w) * .46, (a + b) / 2 - 30), (q * w, a), w=11) + many(soft((q * w * (1 - j / n), a - 24 * (j % 2) - 6 * j), (q * w * (1 - (j + .5) / n), a - 52 - 6 * j), (q * w * (1 - (j + 1) / n), a - 24 * ((j + 1) % 2) - 6 * j), w=9) for j in range(n))
        s += soft((-w * .7, (a * .7 + b * .3) - 10), (0, a + 10), (w * .62, a + (b - a) * .42), w=6)
        s += many(ringed(w * x, a + (b - a) * .3 + d, 24, 7, 11) + line((w * x, a + (b - a) * .3 + d + 24), (w * x, a + (b - a) * .3 + d + 44), w=5) for x, d in ((-.55, -30), (.1, 34), (.5, 0)) if i < 4)
    s += star(0, 800, 104) + star(0, 800, 50) + line((0, 690), (0, 716), w=7) + line((-60, -600), (-60, -690), w=10) + line((60, -600), (60, -690), w=10) + shape((-170, -690), (170, -690), (130, -870), (-130, -870), w=11) + soft((-160, -740), (0, -770), (160, -740), w=7)
    # what is hung on it: a fish, a boot, a drum, a small horse, a robin, candles, and the cat
    s += put(cat(), 170, 110, 1.6) + put(fish(), -110, -120, 1.3) + put(owl(), -150, 320, 1.1) + put(bird(1.0, 1), 70, 560, 1.5) + put(hen(), 260, -170, 1.0) + put(rabbit(), -330, -420, 1.2) + put(line((-20, 40), (-20, 0), (30, 0), (30, 14), (6, 20), (6, 40), (-20, 40), w=6), 30, -420, 1.6) + many(line((x, y), (x, y + 34), w=8) + soft((x, y + 40), (x - 9, y + 54), (x, y + 74), (x + 9, y + 54), (x, y + 40), w=5) for x, y in ((-560, -240), (560, -240), (-450, 40), (450, 40), (-350, 290), (350, 290), (-240, 510), (240, 510)))
    # two ladders, a man at the star, a crane made of uncles, somebody up on somebody's shoulders with a string of lights
    s += ladder(-760, -870, -190, 640, 25, 70) + put(man(.4, OUT), -160, 660, 2.0) + put(man(.4, HAUL), -470, -110, 2.0) + ladder(700, -870, 470, -80, 14, 70) + put(man(.4, HAUL), 560, -230, 2.2, flip=True)
    s += many(put(man(0.0, UP), 800, -868 + 176 * i, 2.4, flip=i % 2) for i in range(4)) + soft((800, -160), (720, 60), (560, -100), w=5) + many(ringed(x, y, 11, 5, 7) for x, y in ((790, -90), (755, 10), (690, 24), (630, -30)))
    # parcels, a train going round, a grandfather asleep, the window with snow, and somebody very late on the roof
    s += many(box(x, -870, x + w, t, 8) + line((x + w / 2, -870), (x + w / 2, t), w=6) + many(soft((x + w / 2, t), (x + w / 2 + q * 40, t + 44), (x + w / 2 + q * 50, t + 8), (x + w / 2, t), w=6) for q in SIDES) for x, w, t in ((-560, 150, -740), (-380, 110, -790), (240, 170, -760), (450, 120, -700))) + put(mouse(), 330, -756, 1.6) + put(dog(), -640, -868, 1.7)
    s += box(-880, 120, -560, 560, 9) + line((-720, 120), (-720, 560), w=7) + line((-880, 340), (-560, 340), w=7) + many(star(x, y, 13) for x, y in ((-820, 500), (-770, 420), (-660, 510), (-610, 400), (-810, 260), (-640, 250), (-680, 180), (-760, 200))) + soft((-880, 140), (-800, 190), (-720, 150), w=7) + soft((-720, 150), (-640, 184), (-560, 140), w=7)
    s += box(560, 360, 880, 420, 8) + line((600, 360), (600, 160), w=8) + line((840, 360), (840, 160), w=8) + many(soft((640 + 80 * i, 356), (630 + 80 * i, 260), (650 + 80 * i, 230), (694 + 80 * i, 240), (670 + 80 * i, 280), (672 + 80 * i, 356), w=7) for i in range(2)) + many(put(g, x, 424, 1.2) for g, x in ((line((-10, 0), (-10, 60), (10, 60), (10, 0), w=6), 600), (ringed(0, 34, 30, 7, 12), 720), (line((-10, 0), (-10, 60), (10, 60), (10, 0), w=6), 840)))
    s += many(star(x, y, r) for x, y, r in ((-420, 840, 26), (-640, 760, 22), (420, 830, 26), (640, 720, 24), (840, 840, 24), (-850, 860, 22)))
    return tall(s + ground(h), 4)


def cleanover():
    """The dish has been back twice for its things. The spoon isn't mentioned."""
    h = span(4) / 2; s = []
    # the moon with a face, looking up; the cow over it, legs out, bell flying
    s += moon(40, 180, 330) + many(ringed(x, y, r, 6, 12) for x, y, r in ((-170, 330, 30), (250, 340, 24), (240, 40, 34), (-120, -10, 22)))
    c = soft((-330, 40), (-300, 150), (-60, 190), (170, 170), (260, 110), w=12) + soft((-330, 40), (-240, -30), (0, -50), (180, -20), (240, 10), w=12) + soft((260, 110), (320, 170), (430, 160), (500, 80), (520, 20), (460, -14), (360, 10), (240, 10), w=12) + soft((470, -8), (440, 40), (510, 70), w=7) + ringed(490, 20, 8, 5, 7) + ringed(390, 104, 13, 7, 9) + soft((340, 164), (330, 230), (370, 250), w=9) + soft((400, 160), (420, 226), (460, 226), w=9) + soft((300, 150), (230, 190), (220, 140), (290, 120), w=8)
    c += line((180, -16), (330, -110), (470, -90), w=11) + line((110, -36), (270, -150), (430, -140), w=11) + line((-300, -6), (-430, -110), (-580, -90), w=11) + line((-240, -34), (-400, -160), (-560, -150), w=11) + soft((-330, 60), (-460, 160), (-570, 130), (-620, 200), w=8) + many(line((-620, 200), p, w=6) for p in ((-670, 220), (-650, 250), (-610, 250)))
    c += soft((-200, 180), (-230, 90), (-130, 60), (-60, 110), (-80, 186), w=8) + soft((40, 180), (30, 110), (100, 80), (150, 130), (140, 170), w=8) + soft((-130, -44), (-100, 20), (-20, 10), (0, -50), w=8) + soft((-200, -38), (-190, -90), (-120, -90), (-110, -48), w=8) + many(line((x, -88), (x, -110), w=6) for x in (-180, -156, -130)) + line((250, 14), (290, -40), w=5) + shape((270, -50), (320, -40), (320, -100), (260, -104), w=7)
    s += put(c, -30, 680, 1.02, turn=.06)
    # below: the cat with a fiddle, the little dog laughing, the dish and the spoon already some way off
    s += put(cat(), -640, -870, 5.0) + put(soft((0, 60), (-34, 40), (-24, 0), (-40, -50), (0, -80), (40, -50), (24, 0), (34, 40), (0, 60), w=7) + line((0, 60), (0, 150), w=7) + line((-60, 20), (70, -40), w=5), -470, -560, 1.4, turn=-.8) + many(note(x, y, k, t) for x, y, k, t in ((-760, -260, 1.6, 1), (-560, -180, 1.4, 0), (-840, -60, 1.4, 0), (-660, 0, 1.3, 1)))
    s += put(dog(), -60, -870, 4.2, turn=.16) + many(line((200 + 34 * i, -560 + 30 * i), (230 + 42 * i, -530 + 34 * i), w=6) for i in range(3)) + many(soft((120 + 60 * i, -430 + 40 * i), (140 + 60 * i, -400 + 40 * i), (160 + 60 * i, -430 + 40 * i), w=6) for i in range(3))
    for q, x in ((-1, 560), (1, 780)): s += line((x - 20, -700), (x - 60, -780), (x - 40, -860), w=8) + line((x + 20, -700), (x + 70, -760), (x + 120, -790), w=8)
    s += ringed(560, -580, 126, 10, 26) + ringed(560, -580, 90, 6, 20) + many(ringed(560 + d, -550, 10, 5, 7) for d in (-26, 30)) + soft((520, -600), (564, -630), (606, -600), w=7) + soft((770, -700), (756, -560), (764, -490), w=9) + soft((790, -700), (800, -560), (790, -490), w=9) + soft((764, -490), (710, -420), (730, -330), (778, -300), (826, -330), (846, -420), (790, -490), w=10) + many(ringed(778 + d, -390, 9, 5, 7) for d in (-24, 24)) + soft((750, -430), (778, -446), (808, -430), w=6) + soft((680, -600), (720, -640), (766, -590), w=8) + box(836, -720, 910, -650, 7) + soft((850, -650), (872, -620), (896, -650), w=6)
    # the farm: a gate, a farmer with his hands up, more cows, one with its goggles on in a queue
    s += many(cloud(x, y, k) for x, y, k in ((-560, 260, 1.6), (620, 380, 1.6), (680, -60, 1.4), (-780, 480, 1.2), (-420, 460, 1.0))) + many(star(x, y, r) for x, y, r in ((-820, 860, 30), (-700, 640, 24), (760, 860, 30), (840, 620, 24), (640, 740, 20), (850, 180, 26), (-860, 200, 24), (560, 160, 18), (840, -220, 22), (-420, 80, 18), (-380, 900, 20), (300, 900, 20)))
    s += put(man(0.0, UP), 330, -868, 2.2, flip=True) + many(line((-380 + 34 * i, -870), (-380 + 34 * i, -790), w=6) for i in range(6)) + line((-390, -810), (-200, -810), w=6)
    return tall(s + ground(h), 4)


def matsatthebottom():
    """One turn, tuppence. He has been going round since the war."""
    h = span(4) / 2; s = []
    # the tower with its boards, a dome, a flag; the slide going round it in front, and behind, unseen
    X = lambda y: 250 - 90 * (y + 870) / 1400
    s += many(line((q * X(-870), -870), (q * X(530), 530), w=12) for q in SIDES)
    Y = [-760, -470, -190, 80, 330]
    for i, y in enumerate(Y):
        x = X(y)
        a, b = (-x - 170 + 14 * i, y + 150), (x + 170 - 14 * i, y - 10)
        s += soft(a, (-60, y + 20), b, w=11) + soft((a[0], a[1] + 60), (-60, y + 86), (b[0], b[1] + 62), w=9) + line(a, (a[0], a[1] + 60), w=7) + line(b, (b[0], b[1] + 62), w=7) + many(soft((q2 * (x + 0), y + 100 + 40 * (q2 < 0)), (q2 * (x + 130 - 10 * i), y + 90 + 60 * (q2 < 0) + 60 * (q2 > 0)), (q2 * (x + 166 - 14 * i), y + 150 * (q2 < 0) + 52 * (q2 > 0)), w=6) for q2 in SIDES)
        s += many(line((-x + 2 * x * t, y + 170 - 20 * t), (-X(y + 260) + 2 * X(y + 260) * t, y + 258), w=5) for t in np.linspace(.12, .88, 6) if i < 4)
    s += soft((250, -780), (420, -830), (560, -836), w=11) + soft((420, -708), (520, -760), (640, -780), w=9) + box(560, -870, 800, -830, 9) + box(590, -830, 780, -796, 7)
    s += line((-230, 530), (230, 530), w=11) + line((-230, 560), (230, 560), w=8) + many(line((x, 560), (x, 720), w=8) for x in (-190, -95, 0, 95, 190)) + line((-230, 720), (230, 720), w=10) + many(soft((-230 + 92 * i, 720), (-184 + 92 * i, 680), (-138 + 92 * i, 720), w=7) for i in range(5)) + soft((-230, 720), (-150, 830), (0, 870), (150, 830), (230, 720), w=11) + many(soft((q * 80, 720), (q * 70, 800), (0, 870), w=6) for q in SIDES) + line((0, 870), (0, 940), w=7) + shape((0, 940), (90, 916), (0, 892), w=7) + folk(562, 1.1, (-140, 0.0, UP), (140, 0.0, UP, None, True)) + put(owl(), 45, 562, 1.2)
    # people on mats, a dog, an uncle stuck, and the pile at the bottom
    s += many(put(man(.6, U), x, y, k, turn=t) + line((x - 40, y - 4), (x + 50, y - 14), w=7) for x, y, k, t, U in ((-60, -650, 2.0, .0, UP), (110, -388, 1.9, -.1, OUT), (-190, -30, 1.9, .3, UP), (60, 160, 1.8, 0.0, OUT), (-130, 420, 1.6, .1, UP))) + put(dog(), 210, -90, 1.3) + put(hen(), -240, -300, 1.3)
    s += many(put(man(.3, UP), x, y, 2.0, turn=t) for x, y, t in ((640, -780, .9), (720, -760, -.8), (690, -680, .2))) + shape((-60, -870), (60, -870), (60, -780), (-60, -780), w=8) + folk(-868, 2.0, (-330, 0.0, UP), (-430, .1, None, "tall"), (-530, .1), (-620, 0.0, UP), (-720, .1), (-820, .2, OUT)) + box(-900, -620, -640, -520, 8) + line((-880, -570), (-740, -570), w=7) + shape((-740, -540), (-680, -570), (-740, -600), w=7) + line((-770, -620), (-770, -700), w=7)
    # the fair round it: bunting, a big wheel, a coconut stall, a balloon seller, the sea
    s += ringed(620, 260, 220, 10, 34) + ringed(620, 260, 24, 7, 10) + many(line((620, 260), (620 + 220 * math.cos(a), 260 + 220 * math.sin(a)), w=5) + soft((594 + 220 * math.cos(a), 254 + 220 * math.sin(a)), (620 + 220 * math.cos(a), 206 + 220 * math.sin(a)), (646 + 220 * math.cos(a), 254 + 220 * math.sin(a)), closed=True, w=6) for a in around(8) + .2) + line((620, 260), (500, -330), w=9) + line((620, 260), (740, -330), w=9) + line((460, -330), (880, -330), w=9) + line((480, -330), (480, -590), w=8) + line((880, -330), (880, -870), w=8)
    s += many(ringed(x, y, 42, 7, 12, 1.2) + line((x, y - 50), (-660, -120), w=4) for x, y in ((-780, 180), (-690, 250), (-600, 190), (-540, 90), (-820, 60), (-680, 110))) + put(man(0.0, UP), -660, -290, 2.4) + line((-880, -296), (-440, -296), w=9) + many(line((x, -296), (x, -500), w=7) for x in (-860, -460))
    s += many(put(shape((0, 0), (54, 0), (27, -60), w=6), x, y) for x, y in ((-840, 640), (-740, 610), (-640, 600), (-540, 610), (-440, 640), (-340, 680), (300, 690), (400, 650), (500, 630), (600, 630), (700, 650), (800, 690))) + many(cloud(x, y, k) for x, y, k in ((-600, 830, 1.4), (620, 840, 1.4), (-720, 440, 1.1))) + many(gull(x, y, 1.3) for x, y in ((-440, 380), (400, 560), (-460, 180)))
    return tall(s + ground(h), 4)


def throughtheeye():
    """It can be done. It wants butter, and everybody to breathe in."""
    h = span(4) / 2; s = []
    # the needle: point down in a cork, the eye very tall, a groove
    s += many(soft((q * 30, -800), (q * 62, -500), (q * 200, -300), (q * 270, 60), (q * 270, 420), (q * 210, 760), (0, 920), w=13) for q in SIDES) + soft((-170, -180), (-206, 80), (-206, 420), (-150, 690), (0, 800), (150, 690), (206, 420), (206, 80), (170, -180), (0, -260), closed=True, w=12) + many(line((q * 16, -380), (q * 8, -760), w=6) for q in SIDES) + soft((-130, -870), (-160, -800), (160, -800), (130, -870), w=11) + many(line((-120 + 60 * i, -868), (-126 + 64 * i, -804), w=5) for i in range(5))
    # the camel, half through: its front out of the right, its back still on the left, holding its breath
    s += soft((206, 260), (330, 270), (420, 200), (480, 230), (520, 400), (560, 500), w=12) + soft((206, -60), (320, -80), (440, -20), (560, 90), (600, 250), (630, 390), w=12) + soft((560, 500), (600, 570), (700, 570), (800, 500), (830, 440), (780, 400), (700, 410), (630, 390), w=12) + soft((830, 440), (780, 446), (740, 430), w=7) + ringed(690, 510, 15, 7, 9) + soft((664, 536), (694, 550), (724, 530), w=6) + ringed(806, 474, 7, 5, 7) + soft((580, 550), (560, 610), (600, 620), (616, 570), w=8) + many(ringed(830 + 22 * i, 380 - 26 * i, 10 + 3 * i, 5, 8) for i in range(3))
    s += line((270, -70), (300, -300), (250, -500), w=11) + line((340, -70), (366, -300), (316, -500), w=11) + soft((250, -500), (230, -540), (350, -540), (316, -500), w=9) + line((410, -30), (470, -270), (440, -500), w=11) + line((470, 10), (530, -270), (500, -500), w=11) + soft((440, -500), (420, -540), (540, -540), (500, -500), w=9)
    s += soft((-206, 270), (-290, 330), (-350, 520), (-430, 560), (-500, 420), (-590, 330), (-690, 200), (-700, 20), (-650, -70), w=12) + soft((-206, -60), (-340, -90), (-460, -70), w=12) + line((-650, -70), (-600, -290), (-660, -500), w=11) + line((-560, -70), (-520, -290), (-586, -500), w=11) + soft((-660, -500), (-690, -540), (-560, -540), (-586, -500), w=9) + line((-450, -70), (-400, -290), (-440, -500), w=11) + line((-370, -86), (-330, -290), (-370, -500), w=11) + soft((-440, -500), (-470, -540), (-340, -540), (-370, -500), w=9) + soft((-690, 190), (-760, 100), (-750, -20), w=8) + many(line((-750, -20), (-750 + d, -70), w=5) for d in (-20, 0, 20))
    s += soft((-206, 180), (-100, 140), (0, 150), (110, 140), (206, 180), w=9) + soft((-206, 20), (-100, 60), (0, 40), (110, 60), (206, 20), w=9) + many(soft((-180 + 90 * i, 150), (-170 + 90 * i, 100), (-180 + 90 * i, 50), w=5) for i in range(5))
    # planks for it to walk on; those who push, those who pull, one with the butter, one with a book that says it can't be done
    s += line((-900, -548), (-200, -548), w=10) + line((200, -548), (900, -548), w=10) + many(line((x, -548), (x, -870), w=8) for x in (-860, -540, -240, 240, 540, 860)) + many(line((a, -560), (b, -860), w=5) for a, b in ((-860, -540), (-240, -540), (240, 540), (860, 540)))
    s += put(man(.5, HAUL), -800, -544, 3.4) + put(man(.5, HAUL), -890, -544, 3.0) + soft((560, 180), (720, 60), (850, -250), w=6) + put(man(-.4, HAUL), 790, -544, 3.4, flip=True) + put(man(-.4, HAUL), 890, -544, 3.0, flip=True) + put(man(0.0, UP), 640, -868, 2.6, flip=True) + box(690, -700, 760, -640, 6) + line((725, -700), (725, -640), w=5) + put(man(.2, OUT), -400, -868, 2.6) + box(-330, -740, -250, -690, 7) + put(cat(), 380, -868, 2.4) + put(dog(), -700, -868, 1.8)
    # the thread, which was here first, and the next camels
    s += soft((0, 700), (-300, 760), (-520, 880), (-760, 800), (-880, 900), w=8) + soft((0, 670), (-300, 730), (-520, 850), (-760, 770), (-890, 860), w=8) + soft((0, 700), (200, 800), (420, 900), (640, 790), (900, 860), w=8) + soft((0, 670), (200, 770), (420, 870), (640, 760), (900, 830), w=8)
    s += many(star(x, y, r) for x, y, r in ((-600, 680, 24), (-820, 620, 28), (-780, 400, 22), (400, 700, 24), (860, 680, 28), (420, 480, 18)))
    return tall(s + ground(h), 4)


FULLSTRETCH = {"Stillgoinground": stillgoinground, "Roundandup": roundandup, "Notscared": notscared, "Headinthesand": headinthesand, "Nineintheair": nineintheair, "Bothends": onearm, "Straightenthestar": straightenthestar, "Cleanover": cleanover, "Matsatthebottom": matsatthebottom, "Throughtheeye": throughtheeye}
