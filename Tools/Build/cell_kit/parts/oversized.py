"""Ten more tall pictures (see murals.py and farfetched.py), each one big thing from the floor of a cell to its roof: an old tree with a face, giraffes and
what they need, an owl that wants to know who it is, the biggest snowman, a town under one umbrella, a fish and a bigger fish, a palace on an elephant, a
bear made of stars, a village in the palm of a hand and the people who mend the clouds."""
from __future__ import annotations

import math

import numpy as np

from .bigpictures import HAUL, dog, lorry, sunny
from .crosssections import many, rays
from .excursions import OUT, UP, folk, table, tree
from .farafield import hatter, panes
from .farfetched import along
from .friezes import TAU, bird, horse, line, man, put, ringed, shape, soft, span
from .insides import owl, rabbit
from .murals import cloud, fish, tall, waves
from .outsides import gull, star
from .premises import lamp, rungs
from .storeys import box, chair, sitting
from .tallorders import house
from .talltales import crab, spear
from .whereabouts import cat, cow, hen, mouse, pig


def leaf(x, y, r, a, w=4.4):
    """A leaf from its stalk at x, y, r long, pointing along a."""
    return put(soft((0, 0), (r * .45, r * .26), (r, 0), (r * .45, -r * .26), closed=True, w=w) + line((0, 0), (r * .8, 0), w=3), x, y, 1.0, turn=a)


def oldmanofthewood():
    """He was here first. He mentions it."""
    h = span(4) / 2; s = []
    # the trunk, opening into roots below and boughs above
    for q in (-1, 1):
        s += soft((q * 820, -860), (q * 560, -800), (q * 380, -690), (q * 290, -480), (q * 270, -120), (q * 300, 200), (q * 420, 420), (q * 640, 560), (q * 860, 600), w=10) + soft((q * 520, -870), (q * 330, -800), (q * 210, -720), w=7) + soft((q * 240, -880), (q * 160, -810), (q * 60, -790), w=6) + soft((q * 850, 690), (q * 620, 660), (q * 430, 560), (q * 330, 450), w=8) + soft((q * 330, 450), (q * 380, 640), (q * 480, 800), (q * 500, 880), w=8) + soft((q * 390, 890), (q * 300, 740), (q * 200, 560), (q * 90, 500), w=8) + soft((q * 90, 500), (q * 110, 680), (q * 60, 890), w=7)
        s += many(soft((q * (250 - 20 * i), -420 + 90 * i), (q * (235 - 18 * i), -300 + 90 * i), (q * (250 - 14 * i), -200 + 90 * i), w=4) for i in range(5)) + many(soft((q * (190 - 26 * i), -700), (q * (170 - 22 * i), -600), (q * (190 - 26 * i), -500 - 20 * i), w=4) for i in range(5))
    # the face
    for q in (-1, 1): s += soft((q * 40, 190), (q * 110, 240), (q * 210, 200), (q * 230, 160), w=9) + soft((q * 60, 120), (q * 120, 170), (q * 190, 120), (q * 120, 80), closed=True, w=7) + ringed(q * 116, 124, 26, 6, 11) + ringed(q * 112, 130, 9, 5, 7) + soft((q * 70, 60), (q * 130, 40), (q * 200, 70), w=4.6)
    s += soft((-20, 130), (-50, 0), (-80, -70), (0, -100), (80, -70), (50, 0), (20, 130), w=8) + soft((-150, -190), (-70, -160), (0, -176), (70, -160), (150, -190), (70, -240), (0, -250), (-70, -240), closed=True, w=8) + line((-130, -192), (130, -192), w=4) + many(soft((-170 + 38 * i, -150 + 6 * abs(i - 4.5)), (-190 + 42 * i, -260), (-150 + 34 * i, -400 - 30 * (4.5 - abs(i - 4.5))), w=5) for i in (0, 1, 8, 9)) + many(soft((-110 + 44 * i, -256), (-120 + 48 * i, -350), (-80 + 32 * i, -470 - 20 * (i % 2)), w=5) for i in range(6))
    # who lives in him: owls, a door at the bottom, washing between two boughs, a squirrel's window
    s += put(owl(), -560, 700, 1.0) + put(owl(), 660, 700, 0.9) + soft((-60, -850), (-60, -700), (0, -650), (60, -700), (60, -850), w=7) + ringed(36, -770, 6, 4, 7) + line((0, -850), (0, -656), w=3.6) + many(ringed(x, y, 28, 6, 12) + line((x - 28, y), (x + 28, y), w=3.6) + line((x, y - 28), (x, y + 28), w=3.6) for x, y in ((-210, 380), (220, 330)))
    s += rungs(300, -700, 60, 34, 32) + put(man(0.3, UP), 316, -260, 1.0) + folk(-860, 1.1, (110, 0.0, UP), (180, 0.4, OUT, None, True)) + put(rabbit(), -440, -900, 1.2) + put(mouse(), 420, -900, 1.4, flip=True) + put(bird(1.0, 1), -20, -100 + 14, 1.2)
    # leaves, all the way round, and toadstools
    r = np.random.default_rng(3)
    for x, y, n in ((-820, 700, 8), (-640, 840, 8), (-420, 880, 7), (-200, 800, 7), (0, 880, 7), (200, 800, 7), (420, 880, 7), (640, 840, 8), (820, 700, 8), (-760, 500, 6), (760, 500, 6)): s += many(leaf(x + 26 * math.cos(a), y + 26 * math.sin(a), float(r.uniform(56, 84)), a) for a in np.arange(n) * TAU / n + float(r.uniform(0, 1)))
    s += many(soft((x - 60 * k, y), (x - 50 * k, y + 46 * k), (x, y + 70 * k), (x + 50 * k, y + 46 * k), (x + 60 * k, y), closed=True, w=6) + line((x - 14 * k, y), (x - 18 * k, y - 80 * k), w=5) + line((x + 14 * k, y), (x + 18 * k, y - 80 * k), w=5) + many(ringed(x + a * k, y + b * k, 8 * k, 4, 7) for a, b in ((-24, 26), (10, 44), (28, 20))) for x, y, k in ((-800, -700, 1.6), (-660, -780, 1.0), (760, -720, 1.4), (890, -790, 0.9)))
    s += many(leaf(x, y, 56, a) for x, y, a in ((-560, 260, -2.0), (-700, 60, -1.2), (-520, -160, -2.4), (560, 220, -1.0), (720, -20, -2.2), (540, -240, -0.8), (-780, -320, -1.6), (820, -380, -1.3))) + soft((-h, -900), (-400, -910), (0, -890), (400, -910), (h, -900), w=6) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def viewfromuphere():
    """The one at the back can see the sea. Nobody has asked, so it has not said."""
    h = span(4) / 2; s = []
    def giraffe(lean, top, k=1.0):
        # feet at 0; the neck goes up to top and leans
        n = [(120, 420), (160 + lean * .3, 640), (170 + lean * .7, top - 260), (170 + lean, top - 60)]; p, a, b = along(n, 74, 34, 7)
        g = [(b, False, 8.0), (a, False, 8.0)] + soft((70, 500), (-60, 480), (-180, 440), (-230, 360), (-210, 270), (-60, 250), (100, 250), (180, 300), (196, 410), w=8)
        g += many(line((x, 270), (x - 6, 130), (x + 4, 0), w=8) + line((x + 40, 270), (x + 32, 130), (x + 36, 0), w=8) + line((x, 0), (x + 40, 0), w=8) for x in (-210, -130, 70, 140)) + soft((-230, 380), (-280, 300), (-270, 200), w=5) + ringed(-270, 186, 12, 4.4, 7)
        x, y = 170 + lean, top; g += soft((x - 36, y - 70), (x - 50, y - 6), (x - 10, y + 36), (x + 50, y + 26), (x + 130, y - 20), (x + 150, y - 52), (x + 110, y - 76), (x + 34, y - 66), w=8) + ringed(x + 24, y - 6, 9, 5, 8) + many(line((x - 10 + d, y + 34), (x - 18 + d, y + 84), w=6) + ringed(x - 18 + d, y + 94, 10, 5, 8) for d in (0, 36)) + soft((x - 44, y + 4), (x - 104, y + 30), (x - 96, y - 10), (x - 48, y - 16), w=6) + soft((x + 70, y - 52), (x + 110, y - 46), (x + 144, y - 56), w=4)
        g += many(put(shape((-26, -16), (-10, 22), (22, 18), (28, -12), (4, -26), w=5), float(p[i][0]), float(p[i][1]), 1.0 - .4 * i / len(p), turn=i) for i in range(3, len(p) - 1, 3)) + many(put(shape((-28, -18), (-10, 24), (24, 20), (30, -14), (4, -28), w=5), x, y, 1.0, turn=t) for x, y, t in ((-160, 380, 0), (-90, 430, 1), (-90, 330, 2), (-10, 390, 3), (40, 310, 1), (-160, 300, 2), (110, 370, 0)))
        return put(g, 0, 0, k)
    s += put(giraffe(60, 1660), -560, -860, 1.0) + put(giraffe(40, 1330), 620, -860, 1.0, flip=True) + put(giraffe(20, 900), 40, -860, 0.80)
    # what they need: a barber on a ladder, a scarf being knitted, a dentist by balloon
    s += rungs(-250, -860, 540, 50, 36) + put(man(0.0, HAUL), -224, 430, 1.4, flip=True) + rungs(300, -860, 150, 44, 34) + put(man(0.0, UP), 320, 60, 1.3)
    s += soft((-20, 560), (-70, 620), (-60, 720), (20, 760), (100, 720), (110, 620), (60, 560), closed=True, w=7) + many(soft((20, 758), (20 + d, 660), (20 + d * .5, 562), w=4) for d in (-44, 0, 44)) + box(-10, 440, 50, 490, 6) + line((-20, 566), (-8, 490), w=4) + line((60, 566), (48, 490), w=4) + put(man(0.0, OUT), 14, 470, 1.0) + many(cloud(x, y, k) for x, y, k in ((-800, 380, 1.3), (300, 560, 1.2), (820, 640, 1.0), (300, 860, 1.5), (-60, 880, 1.0)))
    # acacias, birds that like a high perch, and the others looking up
    for x, t, w in ((-860, -330, 150), (340, -460, 0), (880, -260, 130)):
        if w: s += soft((x - 14, -860), (x - 8, t - 120), (x - 70, t), w=7) + soft((x + 14, -860), (x + 10, t - 120), (x + 70, t), w=7) + soft((x - w, t), (x - w * .8, t + 60), (x, t + 90), (x + w * .8, t + 60), (x + w, t), closed=True, w=7)
    s += many(put(bird(1.0, i % 2), x, y, 1.0, flip=i % 2 == 0) for i, (x, y) in enumerate(((-700, 930), (-130, 600), (560, 640), (740, 420), (-880, 640), (140, 260)))) + sunny(-820, 800, 66) + folk(-860, 1.1, (-60, 0.0, UP), (380, 0.0, UP, None, True), (-440, 0.0, UP), (-900, 0.0, UP, "tall")) + put(dog(), 440, -860, 0.9, flip=True) + soft((-h, -520), (-700, -480), (-480, -530), (-300, -500), (0, -530), (300, -490), (h, -520), w=4.4)
    s += line((-h, -860), (h, -860), w=8) + many(soft((x, -858), (x - 10, -826), w=4) + soft((x + 8, -858), (x + 18, -830), w=4) for x in range(-920, 940, 84)) + many(put(q, x, -930, 1.0) for q, x in ((mouse(), -620), (hen(), -160), (mouse(), 240), (rabbit(), 700))) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def whosthere():
    """It has asked twice now. It has all night."""
    h = span(4) / 2; s = []
    # the owl: the whole of the wall
    s += soft((-560, -700), (-700, -300), (-700, 200), (-600, 560), (-560, 860), (-420, 740), (-200, 700), (0, 690), (200, 700), (420, 740), (560, 860), (600, 560), (700, 200), (700, -300), (560, -700), (280, -800), (0, -820), (-280, -800), closed=True, w=11)
    for q in (-1, 1):
        s += ringed(q * 250, 360, 210, 9, 30) + ringed(q * 250, 360, 150, 7, 26) + ringed(q * 250, 360, 70, 9, 18) + ringed(q * 226, 386, 18, 5, 9) + rays(q * 250, 360, 160, 200, 26, 4.4) + soft((q * 40, 520), (q * 220, 640), (q * 470, 740), w=8)
        s += soft((q * 640, 250), (q * 560, 100), (q * 480, -200), (q * 460, -520), (q * 540, -720), w=8) + many(soft((q * 650, 120 - 150 * i), (q * 580, 70 - 150 * i), (q * (500 - 6 * i), 60 - 150 * i), w=5) for i in range(5)) + many(soft((q * 670, 60 - 150 * i), (q * 590, 10 - 150 * i), (q * (490 - 6 * i), -10 - 150 * i), w=4) for i in range(5))
        s += many(soft((q * (110 + 62 * i), -790), (q * (96 + 66 * i), -860), (q * (130 + 62 * i), -884), (q * (160 + 60 * i), -850), (q * (156 + 56 * i), -790), w=6) for i in range(3))
    s += shape((-46, 300), (0, 120), (46, 300), (0, 340), w=9) + line((0, 340), (0, 140), w=4)
    # its breast: rows of feathers, and in some of them a lit window, because somebody has moved in
    for j in range(8):
        y = 20 - 98 * j; w = 430 - 6 * j
        for i in range(9):
            x = -w + (2 * w / 9) * (i + .5 + .5 * (j % 2)); lit = (i * 3 + j * 5) % 7 == 0
            if abs(x) > w - 10: continue
            s += soft((x - 44, y + 40), (x - 38, y - 20), (x, y - 50), (x + 38, y - 20), (x + 44, y + 40), w=5) + (box(x - 16, y - 14, x + 16, y + 24, 4.4) + line((x, y - 14), (x, y + 24), w=3.4) + line((x - 16, y + 5), (x + 16, y + 5), w=3.4) if lit else line((x, y + 16), (x, y - 30), w=3.4))
    # the bough it is on, the moon behind, and two mice who are nobody
    s += soft((-h, -880), (-600, -870), (-200, -890), (200, -880), (600, -900), (h, -880), w=8) + line((-h, -940), (h, -940), w=6) + many(leaf(x, -880, 70, a) for x, a in ((-880, 1.2), (-820, 0.6), (-740, 1.9), (740, 1.2), (820, 2.2), (890, 1.7))) + put(mouse(), -640, -866, 1.5) + put(mouse(), 720, -884, 1.4, flip=True)
    s += many(star(x, y, r) for x, y, r in ((-840, 760, 28), (-880, 420, 20), (-820, 80, 24), (-890, -280, 18), (-800, -560, 22), (840, 700, 26), (880, 360, 20), (820, 0, 24), (890, -320, 18), (790, -580, 22), (-300, 880, 22), (300, 890, 22), (0, 820, 26))) + many(put(bird(0.9, 1), x, y, 1.0, flip=f) for x, y, f in ((-820, 600, False), (830, 540, True))) + folk(712, 0.9, (-120, 0.0, None), (0, 0.0, UP), (90, 0.0, None, None, True))
    return tall(s, 4)


def biggestsnowman():
    """The council voted for a swimming pool. Then it snowed."""
    h = span(4) / 2; s = []
    s += soft((-180, -190), (-420, -340), (-500, -560), (-430, -800), (430, -800), (500, -560), (420, -340), (180, -190), w=10) + soft((-150, 250), (-310, 170), (-370, 0), (-320, -130), (-180, -190), w=10) + soft((150, 250), (310, 170), (370, 0), (320, -130), (180, -190), w=10) + soft((-130, 640), (-230, 540), (-250, 420), (-200, 300), (-150, 250), w=10) + soft((130, 640), (230, 540), (250, 420), (200, 300), (150, 250), w=10)
    s += line((-250, 640), (250, 640), w=9) + box(-160, 640, 160, 890, 9) + line((-160, 690), (160, 690), w=6) + line((-160, 672), (160, 672), w=4) + soft((140, 700), (200, 760), (190, 830), w=5) + many(ringed(q * 90, 510, 24, 7, 11) + ringed(q * 90, 510, 9, 4, 7) for q in (-1, 1)) + shape((-10, 470), (300, 430), (-6, 420), w=8) + many(line((40 + 50 * i, 463 - 8 * i), (46 + 50 * i, 428 + 2 * i), w=3.6) for i in range(4)) + many(ringed(x, y, 12, 5, 8) for x, y in ((-110, 390), (-70, 360), (-20, 346), (36, 350), (90, 372))) + many(ringed(0, y, 22, 7, 11) for y in (130, 20, -90))
    # the scarf, the arms made of whole trees
    s += soft((-200, 300), (-60, 240), (60, 240), (200, 300), w=8) + soft((-180, 240), (-60, 180), (60, 180), (180, 240), w=8) + line((90, 190), (130, -60), w=7) + line((170, 226), (210, -50), w=7) + line((130, -60), (210, -50), w=7) + many(line((132 + 18 * i, -58), (128 + 18 * i, -100), w=5) for i in range(5)) + many(line((104 + 8 * i, 100 - 50 * i), (188 + 8 * i, 108 - 50 * i), w=4) for i in range(3))
    for q in (-1, 1): s += line((q * 340, 80), (q * 560, 260), (q * 760, 420), w=9) + line((q * 350, 50), (q * 580, 230), (q * 780, 400), w=7) + line((q * 640, 310), (q * 660, 480), w=7) + line((q * 700, 370), (q * 860, 360), w=7) + line((q * 770, 410), (q * 850, 500), w=7)
    # the scaffolding and the people on it, a crane with the last button, a broom nobody will lend
    for y in (-600, -400, -200, 0, 200): s += line((-660, y), (-520 + (60 if y > -300 else 0), y), w=6) + line((660, y), (520 - (60 if y > -300 else 0), y), w=6)
    s += many(line((x, -800), (x, 250), w=5) for x in (-660, -560, 560, 660)) + many(line((q * 660, y), (q * 560, y + 200), w=3.8) for q in (-1, 1) for y in (-800, -600, -400, -200)) + many(folk(y, 0.9, (-610, 0.2, HAUL), (600, 0.3, HAUL, None, True)) for y in (-600, -200, 0)) + folk(-400, 0.9, (-600, 0.0, UP), (620, 0.0, UP, None, True)) + rungs(-740, -800, -600, 34, 30)
    s += line((800, -800), (800, 700), w=6) + line((850, -800), (850, 700), w=6) + many(line((800, y), (850, y + 60), w=3.8) + line((850, y), (800, y + 60), w=3.8) for y in range(-800, 640, 120)) + line((880, 700), (330, 760), w=7) + line((880, 740), (330, 790), w=5) + line((825, 740), (825, 840), (440, 780), w=4) + line((400, 756), (400, 660), w=4) + ringed(400, 636, 24, 6, 11) + many(folk(894, 0.7, (x, 0.0, UP)) for x in (-90, 40))
    # the village, its real snowmen, children on sledges, and more on the way
    s += many(house(x, -800, w, t, r) + soft((x - w / 2 - 14, -800 + t + 8), (x, -800 + t + r + 14), (x + w / 2 + 14, -800 + t + 8), w=4) for x, w, t, r in ((-870, 100, 110, 60),)) + many(ringed(x, y, r, 5, 12) for a, b in ((-560, -880),) for x, y, r in ((a, b, 34), (a, b + 50, 24), (a, b + 88, 17))) + folk(-884, 0.9, (-640, 0.0, HAUL), (-420, 0.8, OUT), (420, 0.8, OUT, None, True), (520, 0.0, UP), (640, 0.6, HAUL)) + line((680, -870), (790, -870), (806, -850), w=5) + line((690, -884), (800, -884), w=4) + put(sitting(), 740, -904, 0.6) + put(dog(), -300, -884, 0.9, flip=True) + put(dog(), 140, -884, 0.9)
    r = np.random.default_rng(8); s += many(line((x - 9, y), (x + 9, y), w=3.4) + line((x - 5, y - 8), (x + 5, y + 8), w=3.4) + line((x + 5, y - 8), (x - 5, y + 8), w=3.4) for x, y in zip(r.uniform(-920, 920, 90), r.uniform(-760, 920, 90)) if (abs(x) > 380 or y > 660) and not (abs(x) < 200 and y > 620)) + many(cloud(x, y, k) for x, y, k in ((-740, 760, 1.6), (-440, 860, 1.4), (-840, 560, 1.0)))
    s += line((-h, -800), (h, -800), w=8) + soft((-h, -890), (-500, -900), (0, -886), (500, -900), (h, -890), w=5) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def oneumbrella():
    """There is only the one. They have had to be sensible about it."""
    h = span(4) / 2; s = []
    s += soft((-860, 260), (-800, 480), (-560, 690), (-260, 800), (0, 830), (260, 800), (560, 690), (800, 480), (860, 260), w=11) + many(soft((-860 + 344 * i, 260), (-774 + 344 * i, 330), (-688 + 344 * i, 340), (-602 + 344 * i, 330), (-516 + 344 * i, 260), w=9) for i in range(5)) + many(soft((0, 830), (x * .62, 690), (x, 262), w=6) for x in (-516, -172, 172, 516)) + line((-10, 830), (-10, 900), w=7) + line((10, 830), (10, 900), w=7) + ringed(0, 912, 14, 6, 9)
    # the stick, with a ladder up it, and the handle somebody has hung a swing on
    s += line((-18, 330), (-18, -640), w=9) + line((18, 330), (18, -640), w=9) + soft((-18, -640), (-10, -800), (90, -860), (200, -800), (210, -700), w=9) + soft((18, -640), (30, -760), (96, -806), (164, -770), (170, -700), w=9) + line((170, -700), (210, -700), w=8) + many(line((-18, y), (18, y), w=4) for y in range(-600, 320, 40)) + put(man(0.4, UP), 0, -60, 1.2) + put(man(0.2, UP), 0, 170, 1.1)
    for q in (-1, 1): s += line((q * 18, 120), (q * 300, 480), w=6) + line((q * 18, 120), (q * 150, 560), w=5)
    # hung from the ribs: lamps, washing, a hammock, a basket of cats
    s += many(lamp(x, y, 130) for x, y in ((-516, 262), (516, 262), (-172, 262), (172, 262))) + soft((-690, 330), (-600, 60), (-430, 20), (-344, 330), w=4) + put(man(), -560, 24, 1.0, turn=1.45) + line((344, 330), (400, 60), w=4) + line((688, 330), (600, 60), w=4) + shape((390, 60), (610, 60), (570, -30), (430, -30), w=7) + put(cat(), 450, 62, 0.9) + put(cat(), 540, 62, 0.8, flip=True) + line((-860, 262), (-840, 0), w=4) + line((860, 262), (840, 0), w=4) + many(line((q * 840, 0), (q * 700, 0), w=5) + sitting_ for q, sitting_ in ((-1, put(sitting(), -770, -34, 0.9)), (1, put(sitting(), 770, -34, 0.9, flip=True))))
    # the town under it, which is keeping its feet in
    s += many(house(x, -640, w, t, r) for x, w, t, r in ((-700, 120, 170, 70), (-560, 110, 120, 60), (-420, 110, 210, 70), (-280, 110, 130, 60), (300, 110, 140, 60), (430, 110, 220, 70), (570, 110, 130, 60), (700, 120, 180, 70))) + box(-190, -640, -80, -400, 7) + shape((-200, -400), (-135, -280), (-70, -400), w=7) + ringed(-135, -450, 26, 5, 12) + line((-135, -450), (-135, -432), w=4) + line((-135, -450), (-120, -454), w=4) + soft((-160, -640), (-160, -580), (-135, -560), (-110, -580), (-110, -640), w=5) + put(tree(0, 0, 0.9), 210, -640, 1.0)
    s += line((-800, -640), (800, -640), w=8) + soft((-800, -640), (-840, -720), (-760, -790), w=7) + soft((800, -640), (840, -720), (760, -790), w=7) + folk(-640, 1.0, (-640, 0.4, OUT), (-350, 0.0, UP), (-20, 0.0, OUT), (60, 0.0, UP, None, True), (370, 0.5, OUT), (640, 0.0, UP, "tall")) + folk(-774, 1.0, (-300, 0.0, UP), (-240, 0.0, UP, None, True), (420, 0.6, OUT)) + put(dog(), -180, -774, 0.9) + soft((-760, -790), (-400, -776), (0, -900), (300, -876), (420, -776), (760, -790), w=5)
    # and everywhere else it is raining
    r = np.random.default_rng(4)
    for x, y in zip(r.uniform(-930, 930, 150), r.uniform(-880, 930, 150)):
        roof = 830 - 570 * (abs(x) / 860) ** 2.6
        if y > roof + 50 or (abs(x) > 880): s += line((x, y), (x - 12, y - 44), w=3.8)
    s += many(cloud(x, 880, k) for x, k in ((-760, 1.7), (-420, 1.2), (440, 1.3), (780, 1.6))) + many(soft((x, -900), (x + 50, -884), (x + 100, -900), (x + 50, -916), closed=True, w=4.4) for x in (-900, -700, -500, 500, 660, 820)) + put(fish(), 580, -850, 0.9) + many(put(bird(1.0, 0), x, y, 1.0) for x, y in ((-300, 806), (330, 790))) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def alwaysabigger():
    """The small one is not worried. It has not looked round."""
    h = span(4) / 2; s = []
    def big(k, open_=0.34, teeth=9):
        # a fish 1,000 long pointing right with its mouth open; the hinge of the jaw at 200, 0
        up, lo = [(470, 210), (330, 130), (200, 0)], [(200, 0), (330, -120), (460, -190)]
        f = soft((-330, 40), (-200, 190), (0, 290), (250, 310), (420, 270), (470, 210), w=10) + soft((-330, -40), (-200, -180), (0, -270), (240, -290), (400, -250), (460, -190), w=10) + soft(*up, w=8) + soft(*lo, w=8)
        f += soft((-330, 40), (-440, 170), (-530, 250), (-490, 60), (-500, -60), (-540, -250), (-430, -160), (-330, -40), w=9) + many(line((-370 - 14 * i, 60 + 24 * i), (-480 - 6 * i, 120 + 34 * i), w=4) + line((-370 - 14 * i, -60 - 24 * i), (-480 - 6 * i, -120 - 34 * i), w=4) for i in range(3)) + ringed(230, 210, 44, 7, 16) + ringed(240, 212, 18, 6, 10) + soft((180, 262), (236, 276), (290, 256), w=6)
        f += soft((60, 250), (10, 120), (10, -100), (60, -240), w=7) + soft((-100, 254), (-60, 380), (60, 430), (160, 400), (150, 310), w=8) + many(line((-60 + 50 * i, 290 + 6 * i), (-20 + 50 * i, 390 + 8 * i), w=4) for i in range(4)) + soft((-20, -40), (-130, -90), (-170, -30), (-120, 30), (-20, 20), w=7)
        f += many(soft((-60 - 80 * i, 130 - 74 * j), (-86 - 80 * i, 100 - 74 * j), (-60 - 80 * i, 70 - 74 * j), w=5) for i in range(3) for j in range(4) if not (i == 0 and j in (1, 2)))
        for t in np.linspace(.12, .92, teeth):
            for (a, b, c), q in ((up[::-1], -1), (lo, 1)):
                a, b, c = map(np.array, (a, b, c)); u = (1 - t) ** 2 * a + 2 * t * (1 - t) * (2 * b - .5 * (a + c)) + t * t * c; f += line(tuple(u + (-13, 0)), tuple(u + (8, 34 * q)), tuple(u + (14, 5)), w=5)
        return put(f, 0, 0, k)
    s += put(big(1.42), -280, 380, 1.0, turn=-0.24) + put(big(0.70), 440, 60, 1.0, turn=-0.75) + put(big(0.36), 690, -360, 1.0, turn=-1.45) + put(big(0.17, teeth=5), 676, -640, 1.0, turn=-2.0) + put(fish(), 596, -790, 0.9, turn=-2.4)
    # the bottom: weeds, an anchor, a chest, somebody with a rod who has no idea
    s += many(soft((x, -900), (x - 26, -780), (x + 20, -660), (x - 14, -540 + 40 * (i % 3)), w=6) + many(leaf(x + 4 * (-1) ** k, -860 + 70 * k, 50, 0.7 if k % 2 else 2.4) for k in range(4)) for i, x in enumerate((-880, -780, -330, 260, 890))) + line((-600, -880), (-560, -560), w=7) + soft((-720, -700), (-690, -840), (-600, -890), (-500, -850), (-440, -730), w=8) + line((-640, -590), (-480, -570), w=7) + ringed(-554, -530, 24, 6, 11) + box(-160, -900, 60, -800, 7) + soft((-160, -800), (-130, -730), (30, -730), (60, -800), w=7) + many(ringed(x, -790, 12, 4, 8) for x in (-120, -90, -56, -20, 16)) + put(crab(), 140, -900, 1.2)
    s += many(put(fish(), x, y, k, flip=f) for x, y, k, f in ((-840, -240, 1.0, True), (-740, -320, 0.9, True), (-860, -400, 1.1, True), (-280, -480, 1.0, False), (-160, -560, 0.9, False), (-40, -440, 1.0, False), (120, -600, 0.9, False), (240, -500, 0.8, False), (820, 420, 0.9, False), (860, 300, 0.8, False)))
    s += many(ringed(x, y, r, 4.4, 9) for x, y, r in ((560, 560, 16), (600, 640, 20), (540, 700, 12), (780, 60, 12), (800, 130, 15), (820, -260, 9), (816, -210, 11), (380, -360, 12), (350, -300, 9), (-420, -200, 14), (-460, -130, 18))) + waves(-h, h, 850, 18, 7, 8) + waves(-h, h, 808, 14, 8, 4.6, late=1.3) + put(soft((-120, 30), (-90, -24), (90, -24), (130, 36), w=7) + line((-120, 30), (130, 36), w=6) + put(sitting(), -10, 0, 0.9) + line((24, 50), (170, 100), w=5) + line((170, 100), (170, -320), w=3.4), 560, 868, 0.8)
    s += soft((-h, -900), (-400, -910), (0, -896), (400, -912), (h, -900), w=7) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def palacebyelephant():
    """The queen does not like the garden here. They are trying the next one."""
    h = span(4) / 2; s = []
    E = soft((-480, 60), (-440, 220), (-260, 300), (0, 310), (220, 290), (330, 330), (470, 340), (590, 260), (620, 130), (590, 30), w=11) + soft((-480, 60), (-500, -100), (-470, -240), w=10) + soft((420, -30), (380, -140), (330, -200), (-220, -220), w=10)
    for x0, x1, y in ((-470, -300, -240), (-230, -90, -220), (170, 320, -205)): E += line((x0, y), (x0 + 16, -520), w=10) + line((x1, y + 14), (x1 - 6, -520), w=10) + soft((x0 + 16, -520), (x0 - 6, -580), (x1 + 16, -580), (x1 - 6, -520), w=9) + many(soft((x0 + 14 + 42 * i, -574), (x0 + 30 + 42 * i, -546), (x0 + 48 + 42 * i, -574), w=5) for i in range(3)) + many(soft((x0 + 14, v), ((x0 + x1) / 2, v - 16), (x1 - 4, v), w=4) for v in (-330, -400, -460))
    E += soft((620, 130), (700, 0), (720, -200), (690, -380), (740, -480), (820, -470), (840, -410), w=10) + soft((500, -40), (580, -140), (600, -280), (590, -420), (640, -560), (780, -590), (870, -520), (880, -430), (840, -410), w=10) + many(soft((636 - 4 * i, -10 - 90 * i), (670, -34 - 90 * i), (704 - 4 * i, -14 - 90 * i), w=4.6) for i in range(5)) + soft((540, 0), (660, -110), (790, -80), (850, 10), w=9) + soft((520, -40), (650, -160), (800, -120), (850, 10), w=9)
    E += soft((400, 330), (250, 260), (190, 90), (230, -90), (330, -120), (410, 0), (450, 160), w=9) + soft((360, 270), (280, 180), (260, 60), (300, -40), w=5) + ringed(530, 180, 17, 6, 10) + soft((490, 220), (530, 234), (570, 214), w=6) + soft((-470, 120), (-560, 20), (-570, -140), w=7) + many(line((-570, -140), (-590 + 14 * i, -200), w=4.4) for i in range(4)) + soft((320, 340), (420, 400), (540, 330), (600, 240), w=7) + many(ringed(x, y, 14, 5, 8) for x, y in ((410, 376), (480, 360), (548, 316)))
    # the cloth on its back
    E += line((-340, 280), (-370, -120), (180, -110), (200, 292), w=8) + line((-366, -70), (182, -60), w=5) + many(shape((-366 + 55 * i, -120), (-340 + 55 * i, -170), (-312 + 55 * i, -118), w=5) for i in range(10)) + many(soft((x, 120), (x + 44, 60), (x, 0), (x - 44, 60), closed=True, w=6) + ringed(x, 60, 14, 4.6, 8) for x in (-270, -150, -30, 90))
    s += put(E, 0, -280, 1.0)
    # the palace: gate, towers with onion roofs, the queen at the top, flags
    onion = lambda x, y, w, t=1.0: soft((x - w * .8, y), (x - w * 1.15, y + w * .6), (x - w * .4, y + w * 1.4), (x, y + w * 2.0), (x + w * .4, y + w * 1.4), (x + w * 1.15, y + w * .6), (x + w * .8, y), closed=True, w=7) + line((x, y + w * 2), (x, y + w * 2 + 50), w=5) + ringed(x, y + w * 2 + 58, 9, 4.6, 8)
    s += box(-420, 10, 260, 70, 8) + box(-380, 70, 220, 300, 8) + soft((-140, 70), (-140, 190), (-80, 250), (-20, 190), (-20, 70), w=8) + many(soft((x - 24, 100), (x - 24, 170), (x, 200), (x + 24, 170), (x + 24, 100), closed=True, w=5) for x in (-310, -220, 60, 150)) + many(line((-380 + 50 * i, 300), (-380 + 50 * i, 330), (-350 + 50 * i, 330), (-350 + 50 * i, 300), w=5) for i in range(12)) + line((-380, 270), (220, 270), w=4.4)
    s += many(box(x - w, y0, x + w, y1, 7) + soft((x - w * .4, y1 - 90), (x - w * .4, y1 - 50), (x, y1 - 30), (x + w * .4, y1 - 50), (x + w * .4, y1 - 90), closed=True, w=5) + onion(x, y1, w * 1.15) for x, y0, y1, w in ((-330, 330, 500, 44), (170, 330, 500, 44), (-80, 330, 600, 100))) + many(box(x - 26, 520, x + 26, 580, 4.4) for x in (-140, -20)) + many(shape((x, y), (x + 60, y - 14), (x, y - 30), w=4.4) for x, y in ((-330, 650), (170, 650), (-80, 890))) + line((-180, 440), (20, 440), w=6) + many(line((-180 + 20 * i, 440), (-180 + 20 * i, 410), w=3.6) for i in range(11)) + put(man(0.0, UP), -80, 440, 1.2) + shape((-94, 530), (-98, 552), (-86, 540), (-79, 556), (-72, 540), (-60, 552), (-64, 530), w=4)
    # who walks with it, and what they are leaving
    s += put(sitting(), 400, 40, 1.0) + line((436, 100), (520, 60), w=5) + folk(-860, 1.3, (-820, 0.6, HAUL), (-720, 0.7, HAUL), (-600, 0.5, OUT), (-30, 0.6, OUT), (420, 0.7, UP), (540, 0.6, OUT, "tall"), (860, 0.8, UP)) + many(line((x + 36, -776), (x + 36, -560), w=5) + shape((x + 36, -560), (x + 110, -590), (x + 36, -620), w=5) for x in (-820, -720)) + rungs(-70, -400, 10, 36, 30) + put(man(0.3, UP), -52, -300, 1.0)
    for x, t in ((-820, -200), (820, 60)): s += soft((x - 14, -860), (x - 26, (t - 860) / 2), (x - 4, t), w=6) + soft((x + 14, -860), (x + 6, (t - 860) / 2), (x + 12, t), w=6) + many(soft((x, t), (x + 90 * math.cos(a), t + 80 * math.sin(a) + 30), (x + 150 * math.cos(a), t + 100 * math.sin(a) - 40), w=6) for a in np.linspace(-0.3, math.pi + .3, 7))
    s += sunny(700, 700, 90) + many(cloud(x, y, k) for x, y, k in ((-720, 640, 1.6), (-640, 260, 1.2), (480, 520, 1.2), (560, 890, 1.0))) + many(put(bird(1.0, i % 2), x, y, 1.0, flip=i % 2 == 0) for i, (x, y) in enumerate(((-560, 460), (-480, 520), (400, 700), (320, 820)))) + line((-h, -860), (h, -860), w=8) + many(soft((x, -900), (x + 60, -884), (x + 120, -900), w=4) for x in range(-900, 860, 170)) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def starbear():
    """It is only seven stars. Somebody drew the rest of it on, and it has got used to that."""
    h = span(4) / 2; s = []
    # the bear, walking over the mountains, with its stars in the joints
    B = soft((-520, 120), (-560, 260), (-470, 400), (-260, 470), (0, 450), (200, 480), (330, 560), (420, 640), (520, 650), (600, 590), (720, 540), (770, 480), (740, 430), (620, 420), (520, 370), (450, 260), w=10) + soft((380, 612), (350, 690), (400, 740), (460, 716), (462, 652), w=9) + soft((400, 640), (390, 690), (430, 690), w=5) + soft((490, 654), (510, 720), (560, 710), (560, 630), w=8) + ringed(760, 486, 14, 6, 9) + ringed(610, 540, 11, 5, 8) + soft((640, 450), (700, 452), (744, 440), w=5) + soft((-556, 280), (-600, 300), (-590, 250), w=7)
    for x0, x1, xf, top, bot in ((-545, -300, -40, 150, -440), (-290, -110, 50, -60, -400), (150, 320, 30, -70, -420), (290, 480, 70, 270, -360)): B += soft((x0, top), (x0 - 10 + xf * .3, (top + bot) / 2), (x0 + xf, bot + 60), (x0 + xf, bot), w=9) + soft((x1, min(top, 0) - 20), (x1 + xf * .5, (top + bot) / 2 - 60), (x1 + xf - 10, bot + 70), (x1 + xf + 60, bot + 30), (x1 + xf + 64, bot), w=9) + line((x0 + xf, bot), (x1 + xf + 64, bot), w=9) + many(line((x1 + xf + 62 - 26 * i, bot), (x1 + xf + 70 - 26 * i, bot + 30), w=4.4) for i in range(4))
    B += soft((-110, -80), (20, -120), (150, -90), w=9) + soft((500, 360), (500, 200), (470, 60), w=6) + many(line((x, y), (x - 26, y - 34), w=4.4) for x, y in ((-440, 340), (-360, 390), (-250, 400), (-140, 380), (-40, 400), (80, 390), (280, 480), (-460, 220), (-360, 260), (-260, 250), (-140, 260), (0, 270), (120, 260), (340, 380), (-280, 130), (40, 150), (360, 200), (-80, 60), (80, 30), (-240, 0), (0, -20), (180, 60), (400, 300), (-420, -40), (330, 60)))
    J = [(-470, 380), (-200, 430), (-160, 160), (-430, 90), (-470, 380), (-640, 560), (-790, 620)]; B += line(*J, w=5) + many(star(x, y, 40) for x, y in J[:4] + J[5:]) + line((-200, 430), (200, 460), (430, 600), (700, 500), w=5) + line((200, 460), (250, 130), (240, -300), w=5) + line((-430, 90), (-560, -330), w=5) + many(star(x, y, 30) for x, y in ((200, 460), (430, 600), (700, 500), (250, 130), (240, -300), (-560, -330)))
    s += put(B, 0, 200, 0.98)
    # the small bear behind, going round the one star that keeps still
    s += put(soft((-120, 20), (-100, 90), (0, 110), (90, 120), (140, 160), (200, 140), (210, 100), (150, 80), (120, 20), w=7) + ringed(136, 168, 16, 5, 9) + many(line((x, 20), (x + 6, -70), (x + 44, -70), (x + 40, 30), w=7) for x in (-120, -50, 70)) + line((-100, 90), (-190, 140), (-260, 130), w=5) + many(star(x, y, 18) for x, y in ((-100, 90), (0, 104), (120, 60), (-90, 30))) + star(-280, 130, 34), 80, 790, 0.9)
    s += many(star(x, y, r) for x, y, r in ((-860, 300, 18), (-760, 100, 22), (-880, -80, 16), (860, 820, 22), (640, 880, 18), (420, 900, 16), (-500, 860, 18), (-860, 900, 20), (840, 200, 20), (760, 0, 16), (880, -120, 18), (-640, 880, 14), (560, 100, 14), (-60, 40, 12), (640, -100, 16))) + line((560, 330), (900, 250), w=5) + many(line((900, 250), (560 + 40 * i, 346 + 20 * i), w=3.4) for i in (1, 2))
    # the mountains, a lake with a boat, an observatory and tents, and everybody out looking
    s += line((-h, -330), (-820, -190), (-700, -320), (-560, -160), (-400, -360), w=7) + line((-h, -560), (-760, -380), (-600, -540), (-420, -340), (-180, -560), (60, -380), (300, -560), (560, -360), (760, -540), (h, -420), w=8) + many(line((x - 46, y - 44), (x - 20, y - 60), (x, y - 40), (x + 24, y - 62), (x + 46, y - 44), w=4) for x, y in ((-760, -380), (-420, -340), (60, -380), (560, -360)))
    s += box(500, -780, 700, -660, 7) + soft((500, -660), (520, -580), (600, -540), (680, -580), (700, -660), w=8) + line((570, -560), (500, -470), w=7) + line((600, -548), (530, -456), w=7) + line((500, -470), (530, -456), w=6) + box(580, -780, 620, -710, 5) + many(shape((x - 60, -780), (x, -690), (x + 60, -780), w=6) + line((x, -780), (x, -690), w=4) for x in (-760, -600)) + soft((-460, -780), (-470, -740), (-440, -700), (-420, -744), (-430, -780), w=5) + line((-480, -784), (-400, -770), w=6)
    s += folk(-780, 1.0, (-680, 0.0, UP), (-520, 0.0, UP), (-360, 0.0, UP, None, True), (-120, 0.0, UP), (-60, 0.0, UP), (100, 0.0, UP, "tall"), (420, 0.0, UP, None, True), (780, 0.0, UP), (860, 0.0, UP, None, True)) + many(put(tree(0, 0, 0.6), x, -782, 1.0) for x in (-860, 200, 300, 900)) + put(dog(), 0, -780, 0.8) + line((-h, -780), (h, -780), w=8) + waves(-h, h, -836, 8, 9, 5) + many(line((x - w, y), (x + w, y), w=4) for x, y, w in ((-500, -870, 60), (0, -880, 90), (500, -866, 70), (-760, -900, 50), (300, -906, 60), (780, -896, 60))) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def inthepalm():
    """It is very quiet here, they say, and you hardly notice it breathing."""
    h = span(4) / 2; s = []
    # the hand, coming up from the floor, open
    s += soft((-300, -940), (-290, -760), (-370, -600), (-520, -440), (-690, -330), (-800, -200), (-830, -60), (-760, -20), (-640, -90), (-520, -190), (-440, -230), w=11)
    s += soft((300, -940), (290, -780), (360, -620), (440, -430), (470, -220), w=11) + soft((470, -220), (460, -190), (430, -186), (394, -226), w=10)
    for x, w, t, a in ((330, 62, 430, 0.14), (140, 66, 560, 0.03), (-60, 64, 520, -0.07)):
        s += put(soft((-w, 0), (-w * 1.02, t * .5), (-w * .86, t * .88), (0, t), (w * .86, t * .88), (w * 1.02, t * .5), (w, 0), w=10) + soft((-w * .9, t * .36), (0, t * .33), (w * .9, t * .36), w=5) + soft((-w * .86, t * .64), (0, t * .61), (w * .86, t * .64), w=5) + soft((-w * .5, t * .93), (-w * .46, t * .80), (0, t * .76), (w * .46, t * .80), (w * .5, t * .93), w=5), x, -230, 1.0, turn=-a)
    s += put(soft((-58, 0), (-62, 220), (-48, 380), (0, 440), (48, 380), (62, 220), (58, 0), w=10) + soft((-54, 170), (0, 160), (54, 170), w=5) + soft((-52, 290), (0, 280), (52, 290), w=5), -260, -240, 1.0, turn=0.2)
    s += soft((-420, -260), (-200, -470), (0, -500), (220, -420), w=6) + soft((-330, -560), (-130, -600), (100, -520), (320, -470), w=6) + soft((-180, -780), (-240, -600), (-180, -420), (-60, -330), w=6) + many(soft((-240, -860 + 26 * i), (0, -880 + 26 * i), (240, -860 + 26 * i), w=4.4) for i in range(2)) + many(soft((-250 + 20 * i, -700 + 30 * i), (-160 + 16 * i, -730 + 20 * i), w=4) for i in range(3))
    # the village that is in it, on the mound of the palm, with its road and its duck pond
    s += many(put(house(0, 0, w, t, r), x, y, 1.0, turn=a) for x, y, w, t, r, a in ((-330, -330, 90, 80, 50, 0.1), (-210, -380, 90, 100, 54, 0.05), (210, -370, 90, 90, 50, -0.04), (330, -330, 86, 80, 46, -0.1))) + box(-60, -400, 40, -210, 7) + shape((-72, -210), (-10, -40), (52, -210), w=7) + line((-10, -40), (-10, 10), w=5) + line((-26, -8), (6, -8), w=5) + soft((-30, -400), (-30, -350), (-10, -332), (10, -350), (10, -400), w=5) + ringed(-10, -270, 20, 5, 11) + put(tree(0, 0, 0.8), 120, -390, 1.0) + put(tree(0, 0, 0.7), -120, -396, 1.0) + soft((-140, -540), (-40, -500), (80, -530), (-20, -570), closed=True, w=6) + many(put(bird(0.7, 0), x, -536, 1.0) for x in (-60, 10)) + folk(-460, 0.9, (-160, 0.4, OUT), (160, 0.0, UP), (260, 0.5, OUT, None, True)) + put(cow(), -260, -520, 0.7) + put(cow(), 210, -580, 0.7, flip=True)
    # on the fingers: a lighthouse, a kite, somebody painting the nails, a rope bridge to the thumb
    s += put(box(-24, 0, 24, 110, 6) + shape((-32, 110), (0, 160), (32, 110), w=6) + many(line((-24, y), (24, y), w=4) for y in (36, 72)), 160, 330, 1.0) + line((184, 420), (330, 470), w=4) + line((184, 410), (340, 400), w=4) + rungs(-60, 60, 300, 30, 30) + put(man(0.0, HAUL), -104, 290, 1.1) + put(man(0.0, UP), 390, 200, 1.1) + line((416, 270), (600, 640), w=3.4) + shape((560, 640), (610, 740), (660, 640), (610, 580), w=6) + line((610, 740), (610, 580), w=4) + line((560, 640), (660, 640), w=4) + soft((610, 580), (580, 530), (620, 490), (590, 440), w=4.4)
    s += soft((-760, -10), (-600, 40), (-420, 110), (-320, 150), w=6) + soft((-750, 40), (-590, 86), (-420, 160), (-326, 196), w=4.4) + many(line((-740 + 60 * i, -4 + 23 * i), (-736 + 60 * i, 42 + 23 * i), w=4) for i in range(8)) + put(man(0.6, OUT), -540, 60, 1.0) + folk(-10, 1.0, (-800, 0.0, UP)) + put(cat(), 60, -470, 0.8) + put(soft((0, 0), (-90, 70), (-90, 200), (0, 270), (90, 200), (90, 70), closed=True, w=7) + many(soft((0, 268), (d, 140), (d * .4, 2), w=4) for d in (-50, 50)) + box(-40, -120, 40, -66, 6) + line((-50, 20), (-34, -66), w=4) + line((50, 20), (34, -66), w=4) + put(man(0.0, UP), 0, -84, 0.9), 700, 20, 1.2) + put(gull(0, 0, 1.0), 560, -120, 1.0) + put(gull(0, 0, 0.8), 860, -220, 1.0)
    # the sky they have, the stars, and the other hand's shadow, which is weather
    s += sunny(-700, 690, 80) + many(cloud(x, y, k) for x, y, k in ((-420, 560, 1.7), (-260, 780, 1.4), (300, 780, 1.8), (800, 460, 1.3), (-820, 380, 1.2), (780, 830, 1.2))) + many(put(bird(1.0, i % 2), x, y, 1.0, flip=i % 2 == 0) for i, (x, y) in enumerate(((-560, 420), (-480, 380), (480, 560), (0, 640), (60, 690)))) + many(line((x, y), (x - 8, y - 34), w=3.6) for x, y in ((760, 430), (800, 420), (850, 436), (780, 370), (830, 360)))
    s += many(soft((q * h, -700), (q * 800, -660), (q * 640, -760), (q * 500, -900), w=6) + soft((q * h, -800), (q * 820, -780), (q * 700, -860), w=5) for q in (-1, 1)) + many(put(tree(0, 0, 0.6), x, y, 1.0) for x, y in ((-860, -680), (-760, -690), (820, -672), (900, -690))) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def cloudrepairs():
    """It is mostly patching. You would be amazed what gets put through them."""
    h = span(4) / 2; s = []
    # the big cloud, with its patches, stitches, a seam and a leak
    s += soft((-820, 520), (-900, 640), (-780, 760), (-600, 760), (-480, 880), (-240, 900), (-60, 820), (120, 900), (380, 900), (520, 790), (700, 800), (860, 700), (840, 560), (700, 500), (300, 480), (-200, 470), (-600, 490), closed=True, w=11)
    s += many(put(shape((-70, -54), (-60, 56), (66, 50), (72, -50), w=6) + many(line((-86 + 0 * i, -30 + 28 * i), (-54, -28 + 28 * i), w=4) + line((56, -30 + 28 * i), (88, -28 + 28 * i), w=4) for i in range(3)) + many(line((-40 + 40 * i, 40), (-38 + 40 * i, 72), w=4) + line((-40 + 40 * i, -38), (-38 + 40 * i, -70), w=4) for i in range(3)), x, y, k, turn=a) for x, y, k, a in ((-600, 640, 1.0, 0.1), (-240, 720, 1.1, -0.2), (330, 700, 1.0, 0.15), (650, 640, 0.9, -0.1))) + soft((-60, 560), (40, 620), (140, 590), (240, 640), w=6) + many(line((-50 + 34 * i, 556 + 8 * i + 16 * (i % 2)), (-34 + 34 * i, 600 + 4 * i), w=4) for i in range(8))
    s += many(soft((x, y), (x - 14, y - 30), (x, y - 44), (x + 14, y - 30), closed=True, w=4.6) for x, y in ((470, 450), (470, 340), (470, 210), (470, 60), (470, -100))) + shape((420, -300), (440, -380), (500, -380), (520, -300), w=6)
    # the ladders, and everybody on them
    for x0, x1, y1 in ((-700, -560, 500), (-300, -240, 480), (60, 20, 480), (760, 640, 500)):
        a, b = np.array((x0, -780.)), np.array((x1, y1), float); n = np.array((24., 0)); s += line(tuple(a - n), tuple(b - n), w=6) + line(tuple(a + n), tuple(b + n), w=6) + many(line(tuple(a + (b - a) * t - n), tuple(a + (b - a) * t + n), w=4) for t in np.linspace(.02, .98, 32)) + many(put(man(0.4 * (i % 2), UP if i % 2 else HAUL), *(a + (b - a) * t), 1.25, flip=i % 2 == 0) for i, t in enumerate((.18 + .0002 * (x0 % 7), .52, .88)))
    # the rainbow, half painted, with its scaffolding; the balloon with more thread; the sun waiting for its polish
    s += [(np.array([(410 + (330 - 26 * i) * math.cos(a), -780 + (620 - 40 * i) * math.sin(a)) for a in np.linspace(math.pi, math.pi * (.32 + .06 * i), 22)]), False, 6.0) for i in range(5)] + many(shape((x, -780), (x - 6, -720), (x + 46, -720), (x + 40, -780), w=5) for x in (560, 640)) + put(man(0.0, HAUL), 600, -340, 1.2, flip=True) + line((540, -340), (690, -340), w=6) + line((560, -340), (560, -720), w=5) + line((676, -340), (676, -780), w=5) + many(line((560, y), (676, y + 110), w=3.8) for y in (-700, -580, -460))
    s += soft((-470, 60), (-560, 130), (-560, 260), (-470, 330), (-380, 260), (-380, 130), closed=True, w=7) + many(soft((-470, 328), (-470 + d, 200), (-470 + d * .4, 62), w=4) for d in (-50, 50)) + box(-510, -60, -430, -6, 6) + line((-520, 80), (-504, -6), w=4) + line((-420, 80), (-436, -6), w=4) + ringed(-490, 6, 16, 5, 9) + ringed(-452, 6, 16, 5, 9) + put(man(0.0, UP), -470, -20, 0.8) + soft((-430, 10), (-340, 60), (-330, 260), (-240, 470), w=3.6)
    s += sunny(-140, 180, 90) + soft((-190, 210), (-160, 240), (-120, 236), w=5) + ringed(-170, 190, 8, 4.4, 7) + ringed(-112, 190, 8, 4.4, 7) + soft((-180, 150), (-140, 130), (-100, 150), w=5) + many(gull(x, y, k) for x, y, k in ((-820, 280, 1.2), (-740, 160, 0.9), (240, 300, 1.0), (330, 200, 0.8), (840, 260, 1.1), (300, -20, 0.9)))
    # the yard on the ground: bales of wool, the sheep it comes from, the van, small clouds waiting their turn
    s += many(cloud(x, y, k) + shape((x + 40 * k, y + 4), (x + 90 * k, y - 26 * k), (x + 70 * k, y - 50 * k), (x + 22 * k, y - 18 * k), w=4) for x, y, k in ((-560, -640, 1.1), (-140, -560, 1.0))) + line((-560, -640), (-560, -780), w=4) + line((-140, -560), (-140, -780), w=4) + many(soft((x - 60, -760), (x - 70, -720), (x - 30, -690), (x + 20, -690), (x + 56, -716), (x + 50, -756), closed=True, w=6) + ringed(x + 70, -706, 18, 5, 10) + many(line((x + d, -758), (x + d, -782), w=5) for d in (-40, -14, 14, 36)) for x in (-420, 180)) + put(lorry(), 330, -782, 0.9) + many(ringed(x, y, 30, 5, 12) + soft((x - 24, y - 8), (x, y + 8), (x + 24, y - 8), w=4) + soft((x - 20, y - 20), (x, y - 6), (x + 22, y - 18), w=4) for x, y in ((-880, -750), (-816, -750), (-848, -694), (880, -750)))
    s += folk(-780, 1.0, (-620, 0.0, UP), (-240, 0.0, UP), (100, 0.4, HAUL), (840, 0.0, UP, None, True)) + put(dog(), -340, -780, 0.8) + line((-h, -780), (h, -780), w=8) + many(soft((x, -860), (x + 90, -840), (x + 180, -860), w=4.4) for x in range(-920, 800, 210)) + many(put(q, x, -930, 1.0) for q, x in ((rabbit(), -700), (hen(), -240), (pig(), 260), (mouse(), 700))) + line((-h, -940), (h, -940), w=6) + many(cloud(x, y, k) for x, y, k in ((-820, 0, 1.0), (840, 40, 0.9)))
    return tall(s, 4)


OVERSIZED = {"Oldmanofthewood": oldmanofthewood, "Viewfromuphere": viewfromuphere, "Whosthere": whosthere, "Biggestsnowman": biggestsnowman, "Oneumbrella": oneumbrella, "Alwaysabigger": alwaysabigger, "Palacebyelephant": palacebyelephant, "Starbear": starbear, "Inthepalm": inthepalm,
             "Cloudrepairs": cloudrepairs}
