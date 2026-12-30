"""Ten more tall pictures (see murals.py and extralarge.py), each one big thing from the floor of a cell to its roof: twenty mattresses and a pea, a colossus with
ships between its feet, the north wind blowing a town's washing away, a peacock with a picture in every eye, a grandfather clock with mice up it, a frog who is
a king, an ice cream with climbers on it, a snail with a town on its shell, a mermaid doing her hair and a machine that sells animals."""
from __future__ import annotations

import math

import numpy as np

from .bigpictures import HAUL, dog, sunny
from .crosssections import many, rays
from .excursions import OUT, UP, folk, tree
from .extralarge import boat
from .farafield import panes
from .farfetched import along
from .friezes import TAU, bird, line, man, put, ringed, shape, soft, span
from .insides import owl, rabbit
from .murals import cloud, fish, tall, waves
from .outsides import gull, star
from .oversized import leaf
from .premises import lamp
from .storeys import box, chair, sitting
from .tallorders import house
from .talltales import crab
from .whereabouts import cat, cow, hen, mouse, pig


def round_(t, x, y, r, squash=1.0):
    """The point at the angle t on a ring."""
    return x + r * math.cos(t), y + r * squash * math.sin(t)


def twentymattresses():
    """She slept very badly, thank you for asking."""
    h = span(4) / 2; s = []
    # the bed: posts, a canopy with curtains, and the pile
    for q in (-1, 1): s += line((q * 520, -880), (q * 520, 800), w=8) + line((q * 556, -880), (q * 556, 800), w=8) + ringed(q * 538, 836, 34, 7, 12) + many(ringed(q * 538, y, 30, 5, 10, 0.5) for y in range(-780, 800, 200)) + soft((q * 510, 740), (q * 400, 620), (q * 440, 420), (q * 500, 300), w=7) + soft((q * 440, 744), (q * 370, 640), (q * 400, 450), (q * 490, 316), w=5) + ringed(q * 494, 296, 22, 5, 9)
    s += line((-560, 800), (560, 800), w=8) + line((-560, 748), (560, 748), w=6) + many(soft((-520 + 104 * i, 748), (-468 + 104 * i, 690), (-416 + 104 * i, 748), w=6) for i in range(10)) + many(ringed(-468 + 104 * i, 688, 9, 4, 7) for i in range(10))
    y = -800
    for i in range(20):
        t = 58 if i % 3 else 50; d = 14 * math.sin(1.7 * i); a, b = -470 + d, 470 + d
        s += soft((a + 20, y), (a - 12, y + t / 2), (a + 20, y + t - 6), w=7) + soft((b - 20, y), (b + 12, y + t / 2), (b - 20, y + t - 6), w=7) + soft((a + 20, y), (d, y - 5), (b - 20, y), w=6)
        k = i % 5; m = y + t / 2 - 3
        if k == 0: s += many(line((x + d, y + 6), (x + d, y + t - 12), w=4) for x in range(-400, 420, 80))
        elif k == 1: s += many(ringed(x + d, m, 9, 4, 7) for x in range(-400, 420, 100))
        elif k == 2: s += line(*((x + d, m + 12 * (-1) ** j) for j, x in enumerate(range(-430, 440, 43))), w=4)
        elif k == 3: s += many(line((x + d - 12, m - 12), (x + d + 12, m + 12), w=4) + line((x + d - 12, m + 12), (x + d + 12, m - 12), w=4) for x in range(-400, 420, 114))
        else: s += soft(*((x + d, m + 13 * math.sin(x / 34)) for x in range(-430, 440, 24)), w=4)
        y += t
    # her, sitting up on the top of it and not asleep, with a candle; the pea, at the bottom, glowing
    s += soft((-420, y + 6), (-440, y + 70), (-330, y + 100), (-220, y + 70), (-230, y + 6), w=7) + soft((-250, y + 6), (-60, y + 90), (160, y + 60), (400, y + 50), (440, y + 4), w=8) + many(soft((-120 + 120 * i, y + 80 - 8 * i), (-100 + 120 * i, y + 40), (-130 + 120 * i, y + 8), w=4) for i in range(5))
    s += ringed(-150, y + 214, 52, 7, 16) + soft((-196, y + 234), (-240, y + 160), (-220, y + 90), w=6) + soft((-110, y + 246), (-60, y + 170), (-80, y + 100), w=6) + soft((-180, y + 160), (-190, y + 110), (-170, y + 70), w=7) + soft((-124, y + 160), (-100, y + 110), (-110, y + 84), w=7) + shape((-190, y + 260), (-200, y + 310), (-172, y + 284), (-150, y + 320), (-128, y + 284), (-100, y + 310), (-110, y + 260), w=6) + many(line((x - 12, y + 214), (x + 12, y + 210), w=5) for x in (-172, -128)) + soft((-172, y + 184), (-150, y + 194), (-128, y + 184), w=5) + soft((-110, y + 140), (-40, y + 120), (10, y + 160), w=7)
    s += ringed(0, -834, 20, 8, 12) + rays(0, -834, 30, 58, 9, 5, 0.2)
    # the ladder, the prince, the queen who put it there, her cat and a clock that says what time it is
    s += line((640, -880), (572, y + 60), w=7) + line((700, -880), (632, y + 60), w=7) + many(line((640 - 68 * t, -880 + (y + 940) * t), (700 - 68 * t, -880 + (y + 940) * t), w=4.4) for t in np.linspace(.03, .97, 26)) + put(man(0.4, HAUL), 636, 60, 1.7)
    s += folk(-880, 1.7, (-760, 0.0, UP), (820, 0.0, OUT, "tall", True)) + put(cat(), -660, -880, 1.5) + ringed(-760, 460, 90, 8, 24) + line((-760, 460), (-760, 520), w=6) + line((-760, 460), (-716, 440), w=6) + many(line(round_(t, -760, 460, 72), round_(t, -760, 460, 86), w=5) for t in np.arange(12) * TAU / 12) + box(-790, 220, -730, 370, 6) + line((-760, 340), (-760, 270), w=4) + ringed(-760, 258, 14, 5, 9)
    s += panes(700, 260, 880, 620, 2, 3, 6) + star(760, 700, 26) + soft((820, 560), (790, 520), (820, 470), (850, 460), (826, 510), closed=True, w=5) + box(-880, -220, -640, 60, 7) + put(man(0.0, UP), -760, -190, 1.9) + soft((-860, -200), (-760, -160), (-660, -200), w=4)
    s += line((-h, -880), (h, -880), w=8) + many(line((x, -880), (x - 30, -940), w=4) for x in range(-900, 940, 90)) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def astride():
    """He was only meant to stand there until they had finished the bridge."""
    h = span(4) / 2; s = []
    # the man himself: legs across the harbour mouth, a kilt, a chest, one arm up with the fire in it
    for q in (-1, 1): s += soft((q * 60, -200), (q * 190, -420), (q * 330, -640), (q * 380, -740), w=10) + soft((q * 250, -170), (q * 400, -400), (q * 440, -560), (q * 480, -740), w=10) + soft((q * 380, -740), (q * 370, -790), (q * 600, -790), (q * 590, -750), (q * 480, -720), w=9) + soft((q * 300, -470), (q * 350, -440), (q * 400, -480), w=6) + many(line((q * (330 + 14 * i), -600 - 34 * i), (q * (446 + 8 * i), -590 - 34 * i), w=4.4) for i in range(4))
    s += soft((-250, 60), (-290, -90), (-280, -230), w=9) + soft((250, 60), (290, -90), (280, -230), w=9) + line((-280, -230), (280, -230), w=7) + many(line((x, -230), (x * .86, 40), w=4.6) for x in range(-220, 240, 55)) + box(-254, 40, 254, 90, 7) + ringed(0, 65, 24, 5, 10)
    s += soft((-240, 90), (-250, 220), (-310, 380), (-270, 470), (-90, 500), w=10) + soft((240, 90), (250, 220), (300, 340), w=10) + soft((90, 500), (240, 480), (290, 460), w=10) + soft((-200, 370), (-90, 330), (0, 360), (90, 330), (200, 370), w=6) + line((0, 360), (0, 110), w=5) + many(soft((-90, y), (-46, y - 14), (0, y), (46, y - 14), (90, y), w=4.6) for y in (290, 230, 170))
    s += soft((-300, 420), (-430, 320), (-440, 140), (-270, 60), w=10) + soft((-240, 330), (-350, 270), (-350, 170), (-250, 110), w=9)
    s += soft((290, 460), (420, 520), (470, 650), (450, 720), w=10) + soft((300, 340), (520, 430), (560, 620), (530, 720), w=10) + soft((450, 720), (430, 760), (490, 780), (560, 760), (530, 720), w=8) + shape((470, 690), (440, 820), (570, 820), (510, 690), w=7) + soft((440, 820), (430, 880), (500, 925), (590, 880), (570, 820), w=7) + soft((480, 824), (470, 870), (510, 900), (540, 860), (530, 824), w=5) + rays(505, 860, 110, 160, 9, 5, 0.3, 2.6)
    s += line((-60, 500), (-60, 560), w=8) + line((60, 500), (60, 560), w=8) + soft((-60, 560), (-110, 600), (-120, 720), (-80, 790), (0, 810), (80, 790), (120, 720), (110, 600), (60, 560), (0, 545), (-60, 560), w=9) + many(line(round_(t, 0, 740, 110, .7), round_(t, 0, 740, 180, .8), w=7) for t in np.linspace(.35, math.pi - .35, 7)) + many(soft((q * 22, 700), (q * 52, 716), (q * 84, 700), w=6) + ringed(q * 52, 682, 12, 5, 8) for q in (-1, 1)) + soft((-10, 690), (-20, 640), (14, 640), w=6) + soft((-44, 602), (0, 592), (44, 602), w=6)
    # the two ends of the harbour wall, with a town on each, and people cleaning him
    for q in (-1, 1): s += line((q * 330, -790), (q * h, -790), w=8) + line((q * 330, -790), (q * 330, -930), w=8) + many(line((q * (330 + 70 * i + 35 * (j % 2)), -790 - 46 * j), (q * (330 + 70 * i + 35 * (j % 2)), -836 - 46 * j), w=4) for j in range(3) for i in range(8)) + many(line((q * 330, -790 - 46 * j), (q * h, -790 - 46 * j), w=4) for j in (1, 2))
    s += many(house(x, y, w, g, 44) for x, y, w, g in ((-900, -790, 110, 120), (-780, -790, 90, 170), (700, -790, 100, 150), (810, -790, 110, 100))) + folk(-790, 1.1, (-680, 0.0, UP), (660, 0.0, UP, None, True)) + put(dog(), -640, -790, 0.9)
    s += many(line((x, 90), (x, -520), w=3.6) for x in (-560, -440)) + line((-580, -520), (-420, -520), w=7) + put(man(0.0, HAUL), -500, -516, 1.5) + ringed(-440, -502, 14, 4, 8) + put(man(0.3, OUT), -170, 492, 1.1) + put(man(0.0, UP), 190, 494, 1.1) + many(put(bird(1.1, i % 2), x, y, 1.0) for i, (x, y) in enumerate(((-230, 540), (-20, 860), (330, 560))))
    # what is going under him, and the sea
    s += put(boat(), -40, -760, 1.7) + put(boat(), 190, -800, 1.0, flip=True) + put(boat(), -230, -820, 0.9) + many(waves(-326, 326, y, 13, 3, 6) for y in (-800, -850, -900)) + put(fish(), -60, -880, 0.9) + put(fish(), 120, -890, 0.9, flip=True)
    s += sunny(-720, 700, 90) + many(cloud(x, y, k) for x, y, k in ((-480, 780, 1.3), (780, 480, 1.4), (-760, 380, 1.1), (740, 160, 1.0), (-700, -60, 1.2), (700, -300, 1.0))) + many(gull(x, y, k) for x, y, k in ((-560, 560, 1.2), (-640, 240, 1.0), (640, 300, 1.2), (560, -60, 1.0), (-600, -300, 1.1), (800, 760, 1.0))) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def northwind():
    """It has been told about this. It says it was only breathing."""
    h = span(4) / 2; s = []
    # the face in the cloud: brow, cheek, a mouth pushed out
    s += soft((-880, 200), (-930, 340), (-860, 460), (-880, 600), (-760, 700), (-620, 700), (-520, 800), (-340, 800), (-230, 700), (-90, 700), (-20, 590), (-60, 500), w=12) + soft((-880, 200), (-800, 90), (-660, 110), (-560, 20), (-400, 40), (-300, 110), (-200, 100), w=12)
    s += soft((-60, 500), (-90, 440), (10, 400), (20, 360), (-50, 340), w=9) + soft((-50, 340), (-30, 300), (50, 300), (60, 260), (30, 240), w=9) + soft((30, 240), (60, 210), (40, 180), (-30, 190), (-60, 150), (-200, 100), w=9) + ringed(36, 240, 22, 6, 10)
    s += soft((-330, 520), (-240, 580), (-130, 530), w=10) + soft((-300, 460), (-220, 500), (-140, 450), (-220, 430), closed=True, w=7) + ringed(-196, 462, 16, 6, 9) + soft((-330, 420), (-260, 390), (-190, 400), w=5) + soft((-280, 330), (-370, 300), (-400, 200), (-310, 130), (-200, 150), (-140, 230), (-170, 310), w=8) + soft((-330, 260), (-350, 210), (-310, 170), w=5)
    s += many(soft((-560 - 40 * i, 620 - 90 * i), (-640 - 20 * i, 560 - 90 * i), (-560 - 30 * i, 500 - 90 * i), (-500 - 40 * i, 560 - 90 * i), (-540 - 40 * i, 580 - 90 * i), w=6) for i in range(4)) + soft((-460, 720), (-420, 650), (-340, 680), (-360, 730), w=6)
    # the breath, in long curls
    way = lambda y, a, b, k: soft(*((x, y + a * math.sin((x - 80) / 150 + b) - k * (x - 80)) for x in np.linspace(90, 860, 13)), w=7)
    for y, a, b, k in ((300, 20, 0.0, -0.36), (260, 26, 0.6, -0.12), (220, 30, 1.2, 0.16), (180, 28, 1.7, 0.42), (150, 24, 2.3, 0.56)):
        s += way(y, a, b, k); e = y + a * math.sin(780 / 150 + b) - k * 780
        s += soft((860, e), (920, e + 30), (900, e + 80), (850, e + 70), (856, e + 36), w=6)
    # what it has got hold of: washing, hats, a kite with somebody on it, an umbrella, a goose going backwards
    s += many(put(m, x, y, k, turn=t) for m, x, y, k, t in ((shape((-40, 60), (40, 60), (60, 20), (34, 10), (34, -60), (-34, -60), (-34, 10), (-60, 20), w=6), 330, 520, 1.2, 0.5), (shape((-40, 60), (40, 60), (46, -70), (8, -70), (0, 10), (-8, -70), (-46, -70), w=6), 560, 260, 1.2, -0.6), (soft((-40, 0), (-34, 60), (34, 60), (40, 0), w=6) + line((-70, 0), (70, 0), w=7) + line((-36, 14), (36, 14), w=5), 720, 640, 1.2, 0.4), (soft((-26, 60), (-20, -10), (-60, -50), (-20, -70), (30, -20), (26, 60), closed=True, w=6), 480, 20, 1.2, 0.8)))
    s += shape((640, 860), (720, 930), (800, 850), (710, 740), w=7) + line((720, 930), (710, 740), w=4) + line((640, 860), (800, 850), w=4) + soft((710, 740), (640, 660), (560, 640), (440, 660), w=4) + put(man(0.5, UP), 420, 590, 1.1, turn=0.5)
    s += put(soft((-90, 0), (-70, 70), (0, 100), (70, 70), (90, 0), w=7) + many(soft((-90 + 45 * i, 0), (-68 + 45 * i, 18), (-45 + 45 * i, 0), w=5) for i in range(4)) + line((0, 100), (0, -110), w=6) + soft((0, -110), (14, -134), (30, -112), w=6), 260, -80, 1.0, turn=-0.7) + put(man(0.4, UP), 220, -270, 1.2, turn=-0.4) + many(put(bird(1.5, i % 2), x, y, 1.0, turn=0.5) for i, (x, y) in enumerate(((180, 640), (300, 760), (620, 480))))
    s += many(put(leaf(0, 0, 50, 0.4), x, y, 1.0, turn=t) for x, y, t in ((150, 60, 1.0), (380, -40, 2.0), (640, 60, 0.3), (820, -60, 1.4), (90, -140, 2.6), (560, -150, 0.8), (720, -230, 1.8)))
    # the town under it: trees bent flat, a mill going too fast, a lady with a line and nothing on it
    s += soft((-h, -640), (-700, -560), (-420, -620), (-100, -700), (240, -660), (600, -560), (h, -640), w=8)
    s += many(house(x, y, w, g, r) for x, y, w, g, r in ((-880, -606, 130, 130, 80), (-300, -664, 120, 120, 70), (-150, -694, 100, 190, 70), (300, -650, 130, 120, 80), (460, -604, 100, 180, 70))) + many(soft((x, y), (x + 20, y + 90), (x + 110, y + 170), w=7) + soft((x + 60, y + 110), (x + 60, y + 200), (x + 200, y + 260), (x + 310, y + 200), (x + 220, y + 130), closed=True, w=7) + many(soft((x + 120 + 40 * i, y + 160 + 8 * i), (x + 180 + 40 * i, y + 200), (x + 220 + 40 * i, y + 180), w=4) for i in range(3)) for x, y in ((-680, -560), (0, -696)))
    s += shape((700, -576), (720, -380), (800, -380), (820, -576), w=7) + soft((716, -380), (760, -330), (804, -380), w=6) + ringed(760, -370, 14, 5, 8) + many(line((760, -370), round_(t, 760, -370, 150), w=6) + shape(round_(t, 760, -370, 40), round_(t + .16, 760, -370, 44), round_(t + .22, 760, -370, 150), round_(t, 760, -370, 150), w=5) for t in np.arange(4) * TAU / 4 + .5) + many(soft(round_(t, 760, -370, 172), round_(t + .25, 760, -370, 176), round_(t + .5, 760, -370, 172), w=4) for t in np.arange(4) * TAU / 4 + .8)
    s += line((-480, -620), (-480, -450), w=6) + line((-360, -640), (-360, -470), w=6) + soft((-480, -456), (-420, -490), (-360, -476), w=4) + many(line((-450 + 20 * i, -476), (-448 + 20 * i, -456), w=4) for i in range(4)) + put(man(0.2, UP), -420, -636, 1.2) + put(cow(), 560, -760, 1.6) + put(hen(), 180, -730, 1.3) + folk(-840, 1.3, (-760, 0.5, HAUL, None, True), (-640, 0.5, HAUL, "tall", True), (-520, 0.5, HAUL, None, True))
    s += many(soft((x, -860), (x + 20, -826), (x + 54, -814), w=4) for x in range(-900, 900, 66)) + line((-h, -860), (h, -860), w=7) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def everyeye():
    """Every one of them is looking at you, and one of them is a fish."""
    h = span(4) / 2; s = []; X, Y = 0, -330
    egg = lambda x, y, t, k, what: put(soft((0, -150), (-84, -10), (-70, 80), (0, 116), (70, 80), (84, -10), (0, -150), w=7) + ringed(0, 24, 60, 6, 18) + many(soft((q * (30 + 14 * i), -100 + 40 * i), (q * (70 + 12 * i), -96 + 44 * i), (q * (92 + 8 * i), -60 + 48 * i), w=3.8) for q in (-1, 1) for i in range(2)), x, y, k, turn=t) + put(what, x, y + 18, k)
    small = [star(0, 0, 36), put(fish(), 0, 0, 1.0), put(cat(), 0, -34, 1.0), put(boat(), 0, -36, 0.4), ringed(0, 0, 30, 5, 14) + rays(0, 0, 36, 50, 8, 4), put(owl(), 0, -40, 0.9), put(tree(0, 0, .62), 0, -44, 1.0), soft((0, -34), (-44, 10), (-24, 40), (0, 20), (24, 40), (44, 10), (0, -34), w=6), put(man(0, UP), 0, -40, 1.0), soft((14, 40), (-30, 24), (-30, -24), (14, -40), (-6, 0), (14, 40), w=6), put(rabbit(), 0, -36, 0.9), shape((-30, -30), (-30, 10), (0, 40), (30, 10), (30, -30), w=6), put(hen(), 0, -34, 1.0), put(mouse(), 0, -20, 1.1), ringed(0, 0, 34, 6, 14) + ringed(0, 0, 14, 7, 9)]
    m = 0
    for r, n, k, a, b in ((1130, 9, 1.05, .15, math.pi - .15), (800, 7, .95, .2, math.pi - .2), (520, 4, .8, .5, math.pi - .5)):
        for t in np.linspace(a, b, n):
            x, y = X + r * .77 * math.cos(t), Y + r * math.sin(t); s += egg(x, y, t - math.pi / 2, k, small[(m * 4) % 15]) + line((x - 150 * k * math.cos(t), y - 150 * k * math.sin(t)), (X + 170 * math.cos(t), Y + 210 * math.sin(t)), w=4); m += 1
    # the bird: a small head with a crown, a long neck, a body like a pear
    s += soft((-46, 80), (-60, 180), (-40, 250), (20, 270), (64, 230), (60, 180), (40, 110), (70, 0), (150, -140), (190, -320), (130, -500), (0, -560), (-130, -500), (-190, -320), (-150, -140), (-70, 0), (-46, 80), w=11) + shape((62, 220), (136, 196), (62, 188), w=7) + ringed(20, 214, 13, 6, 9) + soft((-10, 232), (20, 244), (48, 228), w=5) + many(line((-10 + 10 * i, 268), (-60 + 34 * i, 350), w=4.4) + ringed(-62 + 34 * i, 362, 12, 5, 8) for i in range(5))
    s += many(soft((x - 22, y + 8), (x, y - 16), (x + 22, y + 8), w=4.6) for j, y in enumerate(range(-90, -480, -52)) for x in np.arange(-(1 + j // 2), 1.1 + j // 2) * 46 + (23 if j % 2 else 0) if abs(x) < 150)
    s += soft((-150, -170), (-260, -300), (-230, -470), (-110, -500), w=8) + soft((150, -170), (260, -300), (230, -470), (110, -500), w=8) + many(soft((q * (180 - 8 * i), -230 - 60 * i), (q * (236 - 8 * i), -300 - 50 * i), (q * (200 - 10 * i), -360 - 36 * i), w=4.6) for q in (-1, 1) for i in range(3))
    for q in (-1, 1): s += line((q * 60, -550), (q * 70, -800), w=8) + many(line((q * 70, -800), (q * 70 + d, -850), w=7) for d in (-50, 0, 50)) + line((q * 70, -800), (q * 70 - q * 40, -770), w=6)
    # the lawn, a wall with urns, visitors, and a hen who can see nothing in it
    s += line((-h, -640), (-280, -640), w=7) + line((280, -640), (h, -640), w=7) + many(box(x - 60, -850, x + 60, -640, 6) + many(line((x - 60, -640 - 52 * j), (x + 60, -640 - 52 * j), w=3.8) for j in range(1, 4)) + soft((x - 40, -640), (x - 60, -570), (x + 60, -570), (x + 40, -640), w=6) + many(soft((x, -570), (x + d, -530), (x + 1.6 * d, -480), w=5) for d in (-34, -12, 12, 34)) for x in (-860, -380, 380, 860)) + many(line((x, -640), (x, -850), w=4) for x in (*range(-770, -460, 50), *range(490, 790, 50)))
    s += folk(-850, 1.6, (-640, 0.0, UP), (-540, 0.0, UP, "tall"), (560, 0.0, HAUL, None, True), (680, 0.0, UP, None, True)) + put(hen(), 220, -850, 1.9) + put(cat(), -240, -850, 1.5) + many(soft((x, -850), (x - 8, -824), w=4) for x in range(-920, 940, 60)) + line((-h, -850), (h, -850), w=8) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def ranuptheclock():
    """The clock struck one. The others have put in a complaint."""
    h = span(4) / 2; s = []
    # the hood: a curved top, balls, the face, the moon in the arch
    s += soft((-330, 700), (-300, 800), (-170, 800), (-120, 900), (0, 930), (120, 900), (170, 800), (300, 800), (330, 700), w=9) + many(ringed(x, y, 26, 6, 11) for x, y in ((-310, 826), (310, 826))) + line((-350, 700), (350, 700), w=9) + line((-330, 670), (330, 670), w=6) + line((-300, 670), (-300, 180), w=9) + line((300, 670), (300, 180), w=9) + many(line((q * 262, 660), (q * 262, 190), w=5) for q in (-1, 1)) + line((-340, 180), (340, 180), w=9) + line((-330, 146), (330, 146), w=6)
    s += ringed(0, 420, 222, 10, 36) + ringed(0, 420, 170, 5, 30) + many(line(round_(t, 0, 420, 178), round_(t, 0, 420, 214), w=8 if i % 3 == 0 else 5) for i, t in enumerate(np.arange(12) * TAU / 12)) + line((0, 420), round_(math.pi / 3, 0, 420, 104), w=9) + line((0, 420), (0, 578), w=7) + ringed(0, 420, 16, 6, 9) + many(ringed(q * 60, 370, 15, 5, 8) for q in (-1, 1)) + soft((-70, 330), (0, 300), (70, 330), w=6) + soft((-90, 700), (0, 840), (90, 700), w=6) + ringed(-20, 760, 34, 5, 12) + star(50, 740, 18)
    # the case with its door open, the weights, the pendulum, a mouse's flat in the bottom
    s += line((-240, 146), (-240, -520), w=9) + line((240, 146), (240, -520), w=9) + box(-180, -470, 180, 100, 6) + many(line((x, 96), (x, y), w=3.8) + box(x - 26, y - 110, x + 26, y, 6) + line((x - 26, y - 30), (x + 26, y - 30), w=4) + line((x - 26, y - 80), (x + 26, y - 80), w=4) for x, y in ((-120, -40), (120, -170))) + line((6, 96), (50, -300), w=6) + ringed(57, -360, 60, 8, 18) + ringed(57, -360, 36, 4.6, 13)
    s += line((-300, -520), (300, -520), w=8) + line((-330, -550), (330, -550), w=6) + line((-310, -550), (-310, -860), w=9) + line((310, -550), (310, -860), w=9) + line((-350, -860), (350, -860), w=8) + many(line((x, -550), (x, -860), w=5) for x in (-100, 100)) + line((-310, -710), (-100, -710), w=5) + line((100, -710), (310, -710), w=5)
    s += box(-270, -700, -160, -650, 5) + put(mouse(), -210, -650, 0.9) + put(chair(), 200, -706, 0.7) + put(mouse(), 200, -664, 0.9, flip=True) + lamp(-60, -560, 40) + box(-80, -800, 80, -780, 5) + line((-60, -800), (-60, -856), w=5) + line((60, -800), (60, -856), w=5) + shape((-30, -780), (30, -780), (30, -740), w=6) + many(put(mouse(), x, -856, 1.0, flip=x > 0) for x in (-40, 30)) + soft((-270, -856), (-270, -780), (-230, -760), (-190, -780), (-190, -856), w=6) + box(140, -850, 280, -800, 5) + line((140, -826), (280, -826), w=4) + ringed(160, -790, 14, 4, 8)
    # mice, all the way up both sides, on strings and on one another
    s += many(put(mouse(), x, y, k, flip=f, turn=t) for x, y, k, f, t in ((-262, -420, 1.6, False, 1.5), (-262, -240, 1.6, False, 1.5), (-262, -60, 1.6, False, 1.5), (-322, 280, 1.6, False, 1.5), (-322, 470, 1.6, False, 1.5), (262, -330, 1.6, True, -1.5), (262, -110, 1.6, True, -1.5), (322, 360, 1.6, True, -1.5), (-230, 830, 1.5, False, 0.4), (200, 840, 1.5, True, -0.4)))
    s += put(mouse(), -10, 584, 1.4) + put(mouse(), 100, -300, 1.2, flip=True) + soft((340, 700), (520, 660), (560, 400), (560, -120), w=4) + many(put(mouse(), 560, y, 1.5, turn=1.5) for y in (420, 220, 20)) + soft((560, -120), (550, -240), (580, -300), w=4)
    # the room: a cat with a book about it, a chair, a picture of an earlier cat, a fire, a stair
    s += put(cat(), -640, -860, 4.0) + box(-800, 360, -480, 760, 8) + box(-770, 390, -510, 730, 5) + put(cat(), -640, 420, 2.8) + line((-640, 760), (-640, 830), w=4) + line((-800, 330), (-480, 330), w=5) + many(line((-560 + 20 * i, -330), (-560 + 20 * i, -230 - 14 * (i % 3)), w=5) for i in range(7)) + line((-820, -330), (-430, -330), w=7) + ringed(-760, -290, 38, 5, 13) + line((-760, -290), (-760, -264), w=4) + soft((-690, -326), (-710, -260), (-660, -230), (-640, -290), (-660, -326), w=6)
    s += many(line((430 + 100 * i, -860 + 120 * i), (530 + 100 * i, -860 + 120 * i), w=7) + line((530 + 100 * i, -860 + 120 * i), (530 + 100 * i, -740 + 120 * i), w=7) + line((480 + 100 * i, -860 + 120 * i), (480 + 100 * i, -600 + 120 * i), w=5) for i in range(5)) + line((430, -650), (930, -50), w=7) + put(man(0.0, UP), 780, -500, 2.0, flip=True) + ringed(700, -330, 24, 5, 10) + rays(700, -330, 32, 58, 8, 4) + panes(660, 260, 880, 700, 2, 3, 6) + soft((800, 640), (760, 600), (790, 540), (820, 536), (800, 590), closed=True, w=5) + star(720, 440, 22)
    s += line((-h, -860), (h, -860), w=8) + many(line((x, -860), (x + 40, -940), w=4) for x in range(-900, 940, 110)) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def kingofthepond():
    """Several people have kissed him. He keeps a list."""
    h = span(4) / 2; s = []
    # him: eyes, a very wide mouth, a chest, folded legs, long fingers
    s += soft((-480, 180), (-540, 300), (-500, 420), (-400, 450), (-330, 400), (-200, 440), (0, 450), (200, 440), (330, 400), (400, 450), (500, 420), (540, 300), (480, 180), w=12) + many(ringed(q * 420, 340, 84, 8, 22) + soft((q * 360, 344), (q * 420, 372), (q * 480, 344), (q * 420, 316), closed=True, w=8) for q in (-1, 1)) + soft((-500, 200), (-440, 130), (-200, 70), (0, 56), (200, 70), (440, 130), (500, 200), w=10) + soft((-440, 100), (-300, 10), (0, -30), (300, 10), (440, 100), w=8) + many(ringed(q * 44, 220, 9, 6, 8) for q in (-1, 1))
    s += soft((-440, 100), (-520, -80), (-500, -300), (-400, -500), w=11) + soft((440, 100), (520, -80), (500, -300), (400, -500), w=11) + soft((-300, -10), (-350, -200), (-300, -420), (0, -520), (300, -420), (350, -200), (300, -10), w=6) + many(soft((-300 + 14 * i, -90 - 90 * i), (0, -130 - 92 * i), (300 - 14 * i, -90 - 90 * i), w=4.6) for i in range(4))
    for q in (-1, 1):
        s += soft((q * 500, -240), (q * 680, -180), (q * 800, -320), (q * 760, -500), (q * 560, -560), (q * 420, -520), w=11) + soft((q * 560, -560), (q * 700, -620), (q * 840, -600), w=9) + many(line((q * 700, -616), (q * (640 + 100 * i), -690), w=8) + ringed(q * (640 + 100 * i), -700, 18, 6, 9) for i in range(4))
        s += soft((q * 390, -260), (q * 330, -400), (q * 230, -600), w=9) + soft((q * 300, -300), (q * 250, -430), (q * 150, -600), w=9) + many(line((q * 190, -600), (q * (90 + 70 * i), -690), w=7) + ringed(q * (90 + 70 * i), -700, 15, 6, 9) for i in range(4))
        s += many(ringed(q * x, y, r, 5, 11) for x, y, r in ((640, -280, 34), (700, -400, 26), (580, -420, 22), (450, 20, 20), (470, -120, 26), (590, -510, 16)))
    # his crown, his court, a tongue with something on the end of it
    s += shape((-190, 450), (-240, 700), (-130, 570), (-90, 760), (0, 590), (90, 760), (130, 570), (240, 700), (190, 450), w=10) + soft((-190, 450), (0, 480), (190, 450), w=7) + soft((-206, 520), (0, 550), (206, 520), w=6) + many(ringed(x, y, 22, 6, 10) for x, y in ((-242, 724), (-90, 784), (90, 784), (242, 724))) + many(ringed(x, y, 15, 5, 8) for x, y in ((-120, 508), (-40, 518), (40, 518), (120, 508)))
    s += soft((60, 60), (240, 20), (560, 130), (680, 420), (640, 620), w=8) + soft((110, 62), (250, 60), (520, 170), (630, 420), (600, 600), w=7) + soft((640, 620), (680, 670), (620, 720), (570, 670), (600, 600), w=8) + put(ringed(0, 0, 26, 6, 11) + ringed(30, 8, 14, 5, 9) + soft((0, 24), (-50, 80), (-10, 90), (6, 26), w=5) + soft((6, 24), (30, 90), (60, 70), (14, 20), w=5), 626, 740, 1.2)
    # his pad, the lilies, dragonflies, small ones who will not be told, a lady with a list
    s += soft((-900, -720), (-600, -760), (0, -774), (600, -760), (900, -720), (600, -690), w=8) + soft((-900, -720), (-700, -690), w=8)
    lily = lambda x, y, k: put(many(soft((0, 0), (60 * math.cos(t) - 14 * math.sin(t), 70 * math.sin(t) + 10), (100 * math.cos(t), 120 * math.sin(t)), (60 * math.cos(t) + 14 * math.sin(t), 70 * math.sin(t) - 6), (0, 0), w=5) for t in np.linspace(.3, math.pi - .3, 6)) + soft((-110, 0), (0, -24), (110, 0), w=6), x, y, k)
    s += lily(-760, -640, 1.0) + lily(800, -830, 0.9) + lily(-420, -850, 0.8)
    fly = lambda x, y, k, t: put(line((-70, 0), (40, 0), w=7) + ringed(54, 0, 14, 6, 9) + many(soft((20, 0), (d - 10, q * 60), (d + 30, q * 90), (d + 40, q * 50), (24, 0), w=5) for d in (-30, 20) for q in (-1, 1)), x, y, k, turn=t)
    s += fly(-660, 560, 1.3, 0.4) + fly(780, 180, 1.0, 2.6) + fly(-760, 60, 1.1, -0.3) + fly(360, 860, 0.9, 0.2)
    frog = lambda x, y, k, f=False: put(soft((-60, 0), (-70, 60), (-20, 90), (40, 90), (70, 60), (60, 0), closed=True, w=6) + ringed(-26, 96, 17, 5, 9) + ringed(30, 96, 17, 5, 9) + soft((-40, 50), (0, 36), (44, 50), w=5) + line((-56, 6), (-90, -10), w=5) + line((56, 6), (90, -10), w=5), x, y, k, flip=f)
    s += frog(-640, -190, 0.8) + frog(640, -190, 0.8, True) + frog(420, 440, 0.6) + frog(-60, -850, 0.9) + frog(300, -870, 0.7, True) + frog(-250, -745, 0.7) + put(man(0.0, UP), 860, -716, 1.8, flip=True) + soft((770, -590), (764, -660), (780, -740), (740, -770), w=5)
    s += many(soft((x, -900), (x + l, -300), (x + 2 * l, y), w=6) + soft((x + 2 * l - 14, y), (x + 2 * l - 16, y + 100), (x + 2 * l, y + 124), (x + 2 * l + 16, y + 100), (x + 2 * l + 14, y), closed=True, w=6) for x, l, y in ((-900, -4, 300), (-840, 10, 460), (880, 4, 420), (900, -10, 620))) + ringed(-700, 800, 60, 7, 18) + many(waves(-930, 930, y, 9, 9, 5) for y in (-800, -900)) + many(put(fish(), x, -870, 0.9, flip=x > 0) for x in (-620, 520)) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def longspoon():
    """The second party has set out from the wafer and expects to reach the cherry by dark."""
    h = span(4) / 2; s = []
    # the glass: a foot, a stem, a tall bell with a rim
    s += soft((-300, -880), (-240, -840), (-40, -800), (-34, -700), (-120, -640), w=10) + soft((300, -880), (240, -840), (40, -800), (34, -700), (120, -640), w=10) + ringed(0, -752, 48, 6, 14, 0.5) + soft((-120, -640), (-250, -400), (-330, -60), (-380, 200), w=11) + soft((120, -640), (250, -400), (330, -60), (380, 200), w=11) + soft((-380, 200), (-200, 170), (0, 162), (200, 170), (380, 200), w=8) + soft((-120, -640), (0, -660), (120, -640), w=8) + many(line((x, -630), (x * 2.6, 150), w=3.8) for x in (-90, 90))
    # the layers in it: jelly with things in it, fruit, custard, sponge, more
    edge = lambda y: float(np.interp(y, (-640, -400, -60, 200), (116, 246, 326, 376)))
    for j, y in enumerate((-520, -390, -250, -100, 50)): s += soft(*((x, y + (18 if j % 2 else 10) * math.sin(x / (22 + 6 * j))) for x in np.linspace(-edge(y), edge(y), 21)), w=7)
    s += many(ringed(x, y, 20, 5, 10) + line((x, y + 20), (x + 10, y + 36), w=4) for x, y in ((-90, -450), (10, -470), (100, -440), (-30, -420))) + many(soft((x - 30, y), (x, y + 34), (x + 30, y), (x, y - 14), closed=True, w=5) for x, y in ((-170, -320), (-60, -330), (50, -310), (160, -330))) + many(line((x, y), (x + 26, y + 14), w=4) for x, y in ((-230, -200), (-140, -160), (-40, -190), (60, -150), (150, -190), (230, -160), (-90, -210), (110, -220))) + many(ringed(x, y, 7, 4, 7) for x, y in ((-240, -40), (-160, 0), (-80, -50), (10, -10), (90, -50), (180, -10), (250, -40))) + many(soft((x, 80), (x + 30, 130), (x + 60, 80), w=5) for x in range(-330, 300, 90))
    # the scoops, the sauce, the cream and the cherry
    s += soft((-370, 200), (-420, 330), (-340, 450), (-200, 460), (-110, 390), w=10) + soft((370, 200), (420, 330), (340, 450), (200, 460), (110, 390), w=10) + soft((-190, 230), (-210, 330), (-110, 410), (0, 420), (110, 410), (210, 330), (190, 230), w=9) + soft((-230, 460), (-250, 560), (-130, 660), (0, 676), (130, 660), (250, 560), (230, 460), w=10)
    s += soft((-226, 600), (-216, 500), (-180, 490), (-160, 560), (-120, 540), (-104, 440), (-70, 440), (-50, 540), (0, 520), (30, 460), (60, 470), (80, 550), (130, 540), (150, 480), (190, 490), (200, 590), w=7) + many(line((x, y), (x + 18, y + 8), w=5) for x, y in ((-340, 320), (-290, 390), (-370, 270), (300, 340), (340, 280), (270, 400), (-60, 340), (40, 300), (110, 350), (-120, 300)))
    s += soft((-150, 650), (-180, 710), (-90, 740), (0, 724), (90, 744), (180, 710), (150, 650), w=8) + soft((-120, 734), (-100, 790), (0, 780), (100, 790), (120, 734), w=8) + soft((-70, 788), (-30, 840), (30, 840), (70, 788), w=7) + ringed(0, 872, 40, 8, 14) + soft((10, 908), (30, 930), (80, 936), w=5) + soft((-24, 876), (-14, 896), (4, 900), w=4)
    # a wafer, a spoon, a paper umbrella, a sparkler
    s += shape((-300, 440), (-560, 830), (-460, 890), (-200, 520), w=8) + many(line((-326 - 52 * i, 480 + 78 * i), (-232 - 52 * i, 548 + 74 * i), w=4) for i in range(5)) + many(line((-300 - 50 * i, 440 + 78 * i), (-280 - 45 * i, 636 + 64 * i), w=4) for i in range(4))
    s += line((300, 440), (620, 800), w=7) + line((330, 420), (650, 776), w=7) + soft((620, 800), (640, 900), (740, 930), (780, 840), (720, 760), (650, 776), w=9) + soft((660, 830), (690, 880), (740, 870), w=5)
    s += line((170, 640), (400, 840), w=5) + soft((270, 900), (330, 930), (450, 890), (500, 800), (500, 740), w=7) + line((270, 900), (500, 740), w=6) + many(line((398, 858), (270 + 58 * i, 900 - 40 * i), w=4) for i in range(5))
    # the climbers, on a rope; base camp; somebody skiing down the sauce
    pts = [(-430, 300), (-380, 470), (-260, 600), (-190, 720), (-110, 800)]
    s += soft(*((x, y + 30) for x, y in pts), w=3.8) + many(put(man(0.4, HAUL if i % 2 else UP), x - 6, y - 10, 1.05) for i, (x, y) in enumerate(pts)) + line((60, 840), (60, 930), w=5) + shape((60, 930), (120, 910), (60, 890), w=5) + put(man(0.5, OUT), 250, 590, 1.1, turn=-0.5) + line((200, 610), (310, 560), w=5)
    s += many(shape((x - 60, -880), (x, -780), (x + 60, -880), w=7) + line((x, -780), (x + 4, -880), w=4) for x in (-470, -360)) + line((-415, -880), (-415, -700), w=5) + shape((-415, -700), (-335, -726), (-415, -752), w=5) + folk(-880, 1.3, (-880, 0.0, UP), (-300, 0.4, OUT), (430, 0.4, HAUL, None, True)) + put(dog(), 520, -880, 1.2, flip=True)
    # the table it is on: a menu, a straw, a cup, other parties on other puddings a long way off
    s += box(640, -880, 860, -480, 8) + line((680, -550), (820, -550), w=6) + many(line((680, y), (680 + d, y), w=4.4) for y, d in ((-610, 130), (-650, 100), (-690, 130), (-730, 80), (-770, 120), (-810, 100))) + many(soft((x - 34, -480), (x - 40, -400), (x - 20, -360), (x + 20, -360), (x + 40, -400), (x + 34, -480), w=6) + line((x - 36, -400), (x + 36, -400), w=5) + many(ringed(x + d, -376, 4, 4, 6) for d in (-10, 10)) for x in (700, 800))
    s += soft((-880, -60), (-860, -190), (-740, -250), (-640, -250), (-520, -190), (-500, -60), w=8) + line((-900, -60), (-480, -60), w=7) + soft((-500, -90), (-420, -90), (-430, -190), (-540, -180), w=7) + soft((-900, -260), (-690, -300), (-480, -260), w=6) + many(soft((-760 + 70 * i, -30), (-780 + 70 * i, 40), (-740 + 70 * i, 100), (-760 + 70 * i, 170), w=5) for i in range(3)) + ringed(-690, -330, 26, 6, 11) + line((-704, -354), (-712, -820), w=7) + line((-676, -354), (-668, -820), w=7) + soft((-712, -820), (-800, -850), (-830, -880), w=7) + soft((-668, -820), (-580, -850), (-550, -880), w=7)
    s += many(cloud(x, y, k) for x, y, k in ((-760, 560, 1.4), (720, 520, 1.3), (640, 160, 1.5), (-720, 330, 1.0), (840, -100, 1.1))) + many(put(bird(1.3, i % 2), x, y, 1.0) for i, (x, y) in enumerate(((-700, 760), (560, 340), (800, 330)))) + sunny(860, 700, 50) + many(waves(-930, 930, y, 6, 9, 3.8) for y in (-910,)) + line((-h, -880), (h, -880), w=8) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def slowtown():
    """The view changes, but you have to be patient with it."""
    h = span(4) / 2; s = []; X, Y = -230, -50
    # the shell, a spiral street with a town built all along it: the houses stand on one turn and point at the next
    E = 5 * math.pi; whorl = lambda t: np.array(round_(E - .5 - t, X, Y, 713 * math.exp(.13 * (t - E))))
    s += [(np.array([whorl(t) for t in np.linspace(1.2, E, 90)]), False, 11.0)]
    t = TAU + .1
    while t < E - .1:
        a, b = whorl(t - TAU), whorl(t); d = b - a; r = np.linalg.norm(d); u = d / r; n = np.array((-u[1], u[0])); w = .17 * r; g = r * (.42 + .1 * (int(t * 37) % 4)); q = int(t * 53) % 3
        P = lambda x, y: tuple(a + n * x + u * y)
        s += line(P(-w, 0), P(-w, g), P(w, g), P(w, 0), w=5) + (line(P(-w * 1.25, g), P(0, g + .22 * r), P(w * 1.25, g), w=5) if q else soft(P(-w, g), P(-.7 * w, g + .16 * r), P(0, g + .24 * r), P(.7 * w, g + .16 * r), P(w, g), w=5))
        if r > 110: s += line(P(-.3 * w, 0), P(-.3 * w, .2 * r), P(.3 * w, .2 * r), P(.3 * w, 0), w=4) + many(line(P(e * w - .22 * w, .62 * g), P(e * w + .22 * w, .62 * g), P(e * w + .22 * w, .84 * g), P(e * w - .22 * w, .84 * g), P(e * w - .22 * w, .62 * g), w=4) for e in (-.45, .45))
        t += 2.5 * w / np.linalg.norm(a - (X, Y)) if np.linalg.norm(a - (X, Y)) > 2.5 * w else .5
    s += ringed(X, Y, 40, 6, 12) + star(X, Y, 26)
    # the snail: a long foot, a neck, two eyes on stalks, a patient sort of mouth
    s += soft((-900, -850), (-700, -740), (-480, -560), (-300, -440), w=11) + soft((396, -400), (520, -300), (560, -60), (600, 140), (700, 230), (820, 200), (880, 90), (850, -60), (790, -300), (770, -560), (820, -760), (780, -840), (600, -860), (-880, -860), w=12)
    s += many(soft((x, 220), (x + d, 420), (x + 1.5 * d, 560), w=9) + soft((x + 40, 214), (x + d + 34, 410), (x + 1.5 * d + 26, 550), w=9) + ringed(x + 1.5 * d + 14, 604, 54, 8, 16) + ringed(x + 1.5 * d + 26, 600, 20, 7, 10) for x, d in ((660, -44), (760, 50))) + soft((780, 60), (830, 40), (866, 66), w=8) + ringed(790, 130, 9, 6, 8) + soft((840, 20), (900, -10), (910, -60), w=6) + soft((800, 10), (850, -40), (850, -90), w=6)
    s += many(soft((-760 + 130 * i, -800 + 6 * (i % 2)), (-700 + 130 * i, -826), (-650 + 130 * i, -800), w=5) for i in range(11)) + many(soft((-560 + 150 * i, -700 + 40 * (i % 2)), (-520 + 150 * i, -676 + 40 * (i % 2)), (-480 + 150 * i, -700 + 40 * (i % 2)), w=5) for i in range(8)) + many(ringed(x, y, r, 4.6, 9) for x, y, r in ((640, -100, 22), (700, -200, 28), (620, -280, 18), (710, -380, 24), (600, -480, 26), (690, -620, 30), (560, -640, 18), (740, 20, 16)))
    # reins, a driver's seat, a bus stop with people who have stopped looking at their watches
    s += box(440, -300, 560, -260, 6) + put(sitting(), 500, -262, 1.7) + soft((540, -130), (700, -60), (850, 60), w=4) + shape((400, -300), (400, -80), (440, -80), (440, -300), w=6) + line((560, -260), (600, -40), w=5) + lamp(604, 40, 60)
    s += line((-840, -690), (-840, -480), w=6) + ringed(-840, -430, 50, 7, 16) + line((-880, -430), (-800, -430), w=6) + many(put(man(0.0, UP), x, -800 + d, 1.4) for x, d in ((-900, -56), (-780, 10)))
    # its shining road, small ones who follow, a race it is winning against a stone, flags on top
    s += many(put(soft((-70, 0), (60, 0), (84, 30), (70, 60), (50, 50), (46, 14), (-20, 12), w=6) + ringed(-6, 42, 34, 6, 13) + ringed(-6, 42, 15, 5, 9) + line((74, 58), (90, 88), w=4) + line((66, 60), (66, 92), w=4), x, y, k) for x, y, k in ((-640, -866, 0.8), (-330, 496, 1.2), (30, 480, 1.0)))
    s += line((X + 100, 484), (X + 100, 860), w=7) + shape((X + 100, 860), (X + 340, 790), (X + 100, 720), w=7) + star(X + 160, 788, 30) + many(put(bird(1.4, i % 2), x, y, 1.0) for i, (x, y) in enumerate(((-560, 760), (-700, 640), (330, 800), (500, 740)))) + many(cloud(x, y, k) for x, y, k in ((-760, 840, 1.4), (300, 680, 1.1), (-840, 380, 1.1), (820, 850, 1.2), (560, 860, 0.9)))
    s += many(soft((x, -880), (x + l, -700), (x + 2.4 * l, y), w=6) + leaf(x + l, -700, 90, 0.7 if l > 0 else 2.4) for x, l, y in ((880, 8, -480), (910, 14, -400), (-900, -10, -620))) + line((-h, -880), (h, -880), w=8) + many(soft((x, -904), (x + 40, -912), (x + 80, -904), w=4) for x in range(-900, 860, 130)) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def hundredstrokes():
    """The ships can wait. She has got as far as seventy-one."""
    h = span(4) / 2; s = []
    # her rock
    s += soft((-760, -760), (-640, -560), (-460, -500), (-370, -370), w=11) + soft((280, -360), (380, -420), (560, -480), (700, -640), (820, -760), w=11) + many(soft(*p, w=5) for p in (((-460, -500), (-400, -600), (-440, -720)), ((380, -420), (330, -560), (390, -700)), ((-300, -400), (-260, -520)), ((200, -330), (240, -460), (190, -600))))
    # her: a head on one side, a long back, an arm up with the comb and one with the glass
    s += soft((-70, 480), (-100, 560), (-70, 650), (0, 680), (76, 650), (100, 560), (70, 470), (20, 430), (-30, 440), closed=True, w=9) + many(soft((q * 20 + 4, 570), (q * 44 + 4, 582), (q * 68 + 4, 568), w=6) for q in (-1, 1)) + soft((4, 560), (-6, 520), (12, 516), w=5) + soft((-26, 486), (4, 474), (36, 488), w=6)
    s += soft((-30, 440), (-40, 380), (-140, 340), (-190, 250), w=9) + soft((40, 440), (44, 380), (130, 350), (170, 280), w=9) + soft((-120, 230), (-130, 90), (-100, -30), (-160, -160), (-150, -260), w=9) + soft((120, 230), (120, 90), (110, -20), (190, -130), (240, -240), w=9) + soft((-120, 210), (-60, 150), (0, 200), (60, 150), (120, 210), (60, 270), (0, 220), (-60, 270), closed=True, w=6) + ringed(0, 40, 6, 4, 6)
    s += soft((-190, 250), (-330, 330), (-300, 520), (-180, 620), w=9) + soft((-140, 270), (-250, 350), (-230, 500), (-150, 580), w=8) + put(line((-70, 0), (70, 0), w=8) + many(line((-66 + 19 * i, 0), (-66 + 19 * i, -56), w=5) for i in range(8)), -160, 660, 1.0, turn=0.9) + soft((170, 280), (300, 160), (420, 260), (470, 370), w=9) + soft((120, 230), (290, 80), (450, 220), (500, 340), w=8) + soft((470, 370), (500, 390), (520, 350), w=7)
    s += line((490, 370), (520, 460), w=8) + ringed(552, 560, 100, 9, 24) + ringed(552, 560, 80, 5, 20) + soft((510, 540), (500, 600), (560, 630), (600, 590), (596, 530), w=5) + many(soft((x - 12, 576), (x, 582), (x + 12, 576), w=4) for x in (534, 570)) + soft((536, 540), (552, 532), (570, 540), w=4)
    # hair, down one side to the rock and out over the sea
    for i in range(8): s += soft((-60 + 18 * i, 676 - 6 * abs(i - 4)), (140 + 12 * i, 640 - 20 * i), (190 + 10 * i, 420 - 36 * i), (150 + 12 * i, 200 - 30 * i), (230 + 26 * i, 0 - 26 * i), (200 + 44 * i, -200 - 20 * i), (300 + 70 * i, -300 - 30 * i), w=5) if i % 2 == 0 else soft((-60 + 18 * i, 676 - 6 * abs(i - 4)), (-150 - 4 * i, 580 - 10 * i), (-170 - 14 * i, 400), (-240 - 10 * i, 180), (-210 - 20 * i, -20), (-290 - 26 * i, -200), w=5)
    s += star(60, 690, 40) + many(ringed(x, y, 8, 4, 7) for x, y in ((-40, 390), (-14, 380), (14, 380), (40, 390)))
    # the tail, over the edge of the rock and up again, with scales on it
    p, a, b = along([(45, -200), (20, -370), (-110, -520), (-330, -600), (-590, -490), (-720, -220)], 185, 26, 6); s += [(a, False, 10.0), (b, False, 10.0)]
    for i in range(2, len(p) - 1):
        d = b[i] - a[i]; r = np.linalg.norm(d); u = d / r; v = np.array((u[1], -u[0])); v = v if np.dot(v, p[min(i + 1, len(p) - 1)] - p[i - 1]) > 0 else -v; n = max(2, round(r / 50)); g = r / n
        for j in range(n): c = a[i] + u * g * (j + .5); s += soft(tuple(c - u * .5 * g), tuple(c + v * 24), tuple(c + u * .5 * g), w=4)
    s += soft((-712, -230), (-880, -130), (-900, 60), (-790, -20), (-716, -80), (-660, 0), (-560, 90), (-560, -80), (-690, -230), w=9) + many(soft((-710, -210), (-770 - 30 * i, -110), (-790 - 40 * i, 0 + 14 * i), w=4) + soft((-700, -210), (-650 + 24 * i, -110), (-630 + 24 * i, -10 + 24 * i), w=4) for i in range(3))
    # ships going onto things, a seal who has heard it all, gulls, crabs, the fish holding the pins
    s += put(boat(), -640, 380, 1.3, turn=0.2) + put(boat(), -780, 640, 0.8) + put(boat(), 800, 60, 1.2, flip=True, turn=-0.25) + many(waves(-930, x, y, 10, k, 5) for x, y, k in ((-440, 340, 3), (-560, 620, 2))) + waves(560, 930, 20, 10, 2, 5) + soft((560, -470), (530, -330), (590, -240), (660, -250), (670, -300), (640, -340), (700, -440), (790, -520), (840, -480), w=8) + ringed(630, -274, 7, 5, 7) + many(line((664, -290), (720, -280 - 16 * i), w=3.8) for i in range(3))
    s += many(gull(x, y, k) for x, y, k in ((-420, 800, 1.3), (-560, 860, 1.0), (300, 840, 1.2), (700, 800, 1.1), (820, 420, 1.0), (-880, 200, 0.9))) + many(cloud(x, y, k) for x, y, k in ((-800, 860, 1.2), (780, 700, 1.0), (120, 860, 1.0))) + put(crab(), -500, -500, 0.9) + put(crab(), 420, -900, 1.1) + star(-250, -760, 32) + star(300, -780, 36) + many(put(fish(), x, y, 1.2, flip=f) for x, y, f in ((-820, -870, False), (-600, -850, False), (-60, -860, True), (120, -820, True), (640, -840, True), (860, -880, False)))
    s += many(waves(a, b, y, 14, k, 7) for a, b, y, k in ((-930, -700, -640, 1), (740, 930, -640, 1), (-930, 930, -780, 8), (-930, 930, -910, 9))) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def exactchange():
    """B4 is the owl. It takes a minute to drop, and it will want to know who pressed it."""
    h = span(4) / 2; s = []
    # the machine: a lit sign, a window with shelves, a keypad and a flap
    s += box(-520, -820, 520, 900, 12) + box(-480, 730, 480, 870, 7) + line((-500, 700), (500, 700), w=6) + box(-480, -560, 240, 670, 8) + box(290, -560, 480, 670, 7) + box(-440, -780, 200, -610, 8) + line((-440, -650), (200, -650), w=5) + many(line((x, -820), (x, -870), w=10) + line((x - 30, -870), (x + 30, -870), w=8) for x in (-440, 440))
    s += many(star(x, 800, 40) for x in (-400, 400)) + put(cat(), -220, 750, 1.4) + put(hen(), -90, 750, 1.5) + put(rabbit(), 40, 750, 1.4) + put(pig(), 200, 750, 1.3)
    beasts = [(put(cat(), 0, 0, 1.7),), (put(hen(), 0, 0, 1.8),), (put(rabbit(), 0, 0, 1.7),), (put(owl(), 0, 0, 1.8),), (put(mouse(), 0, 0, 1.9),), (put(pig(), 0, 0, 1.5),), (put(dog(), 0, 0, 1.6),), (put(fish(), 0, 50, 1.3) + soft((-60, 0), (-76, 60), (-50, 104), (50, 104), (76, 60), (60, 0), closed=True, w=5),), (put(crab(), 0, 0, 1.2),)]
    order = ((0, 0, 0, 0), (3, 3, None, 3), (4, 4, 4, 4), (7, 7, 7, 7), (1, None, 1, 1), (2, 2, 2, 2))
    for j, y in enumerate(range(490, -570, -204)):
        s += line((-480, y), (240, y), w=7) + line((-480, y - 26), (240, y - 26), w=4)
        for i, x in enumerate((-396, -216, -36, 144)):
            if j < 6 and order[j][i] is not None: s += put(beasts[order[j][i]][0], x, y + 4, 1.0, flip=(i + j) % 2 == 1)
            s += soft((x - 60, y + 2), (x - 40, y + 26), (x - 20, y + 2), w=3.8) + soft((x + 20, y + 2), (x + 40, y + 26), (x + 60, y + 2), w=3.8) + box(x - 24, y - 24, x + 24, y - 4, 3.8)
    # one stuck, one fallen, one looking out of the flap
    s += put(owl(), -30, 380, 1.8, turn=0.9) + put(rabbit(), -140, -780, 1.5) + soft((-440, -650), (-120, -600), (200, -650), w=5) + put(mouse(), 100, -774, 1.4, flip=True)
    s += box(316, 480, 454, 620, 6) + many(line((334, y), (334 + d, y), w=5) for y, d in ((580, 100), (550, 70), (520, 90))) + many(box(x - 20, y - 20, x + 20, y + 20, 5) for y in (430, 376, 322, 268) for x in (336, 385, 434)) + box(330, 130, 440, 170, 6) + line((346, 150), (424, 150), w=7) + ringed(385, 60, 34, 7, 14) + line((385, 36), (385, 84), w=7) + box(326, -200, 444, -80, 6) + soft((326, -130), (385, -160), (444, -130), w=5) + many(line((320, y), (450, y), w=4.4) for y in range(-520, -240, 40))
    # the queue, with its coins; somebody with an arm up the flap; one who has bought a pig; a bin; the plug
    s += put(man(0.0, UP), 620, -870, 3.2, flip=True) + ringed(560, -560, 26, 6, 11) + folk(-870, 2.4, (740, 0.0, OUT, "tall", True), (860, 0.0, UP, None, True)) + put(dog(), 660, -870, 1.4, flip=True)
    s += put(man(0.3, HAUL), -640, -870, 2.8) + put(man(0.4, OUT), -840, -870, 2.6, flip=True) + put(pig(), -880, -660, 1.0) + soft((-520, 300), (-600, 260), (-580, 100), (-700, 60), (-720, -40), w=6) + box(-770, -120, -670, -40, 6) + many(ringed(x, -80, 7, 4, 7) for x in (-740, -700))
    # the wall of the station behind it, a clock, a poster, a train time that has been and gone
    s += ringed(-720, 640, 110, 9, 26) + many(line(round_(t, -720, 640, 88), round_(t, -720, 640, 104), w=5) for t in np.arange(12) * TAU / 12) + line((-720, 640), (-720, 720), w=6) + line((-720, 640), (-770, 610), w=7) + line((-720, 750), (-720, 930), w=6) + box(-880, 210, -580, 420, 7) + many(line((-850, y), (-850 + d, y), w=5) for y, d in ((370, 230), (320, 180), (270, 220)))
    s += box(600, 60, 880, 480, 8) + soft((600, 200), (680, 300), (740, 240), (800, 330), (880, 220), w=6) + sunny(810, 420, 26) + many(line((640, y), (840, y), w=4.6) for y in (150, 110)) + line((570, 760), (h, 760), w=7) + many(line((x, 760), (x, 640), w=4.4) + ringed(x, 610, 30, 6, 11) for x in (660, 820)) + many(line((x, -200), (x, -330), w=3.8) + line((x - 45, -200), (x + 45, -200), w=3.8) + line((x + 45, -200), (x + 45, -70), w=3.8) for x in (620, 710, 800, 890))
    s += line((-h, -870), (h, -870), w=8) + many(line((x, -870), (x, -940), w=4) for x in range(-880, 940, 110)) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


OUTSIZE = {"Twentymattresses": twentymattresses, "Astride": astride, "Northwind": northwind, "Everyeye": everyeye, "Ranuptheclock": ranuptheclock, "Kingofthepond": kingofthepond, "Longspoon": longspoon, "Slowtown": slowtown, "Hundredstrokes": hundredstrokes, "Exactchange": exactchange}
