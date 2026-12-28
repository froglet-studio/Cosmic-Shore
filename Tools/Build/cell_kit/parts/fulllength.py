"""Ten more tall pictures (see murals.py and outsize.py), each one big thing from the floor of a cell to its roof: a lamp with every moth in the parish round it, a
birdcage with the door open, a lady with snakes for hair, a jack out of its box, a teapot pouring for everybody, a bat asleep, a sword in a stone and the queue
for it, a suit of armour with a family living in it, an hourglass with a beach in the top and a wig with a ship in it."""
from __future__ import annotations

import math

import numpy as np

from .bigpictures import HAUL, dog, sunny
from .crosssections import many, rays
from .excursions import OUT, UP, folk, tree
from .extralarge import boat
from .farafield import panes
from .friezes import TAU, bird, horse, line, man, put, ringed, shape, soft, span
from .insides import owl, rabbit
from .murals import cloud, fish, tall
from .outsides import gull, star
from .outsize import round_
from .premises import lamp
from .storeys import box, chair
from .talltales import crab
from .whereabouts import cat, hen, mouse


def moth(k=1.0, look=0):
    """A moth from above, with one of three patterns on its wings."""
    s = soft((0, 40), (-16, 10), (0, -60), (16, 10), closed=True, w=6) + many(soft((q * 5, 40), (q * 20, 66), (q * 44, 74), w=4) for q in (-1, 1))
    for q in (-1, 1):
        s += soft((q * 12, 26), (q * 70, 70), (q * 124, 56), (q * 96, -4), (q * 14, 0), w=6) + soft((q * 14, -4), (q * 76, -16), (q * 70, -70), (q * 24, -66), (q * 8, -34), w=6)
        s += ringed(q * 76, 34, 14, 4.6, 8) if look == 0 else line((q * 40, 40), (q * 60, 6), w=4.6) + line((q * 74, 52), (q * 88, 10), w=4.6) if look == 1 else soft((q * 30, 30), (q * 70, 26), (q * 106, 36), w=4.6) + ringed(q * 48, -40, 9, 4, 7)
    return put(s, 0, 0, k)


def lasttoleave():
    """They have all been told it isn't the moon. They say that's what a lamp would say."""
    h = span(4) / 2; s = []
    # the lamp: a round foot, a turned stem, a wide shade with a fringe, the bulb
    s += soft((-250, -860), (-230, -800), (-70, -760), (-46, -690), w=10) + soft((250, -860), (230, -800), (70, -760), (46, -690), w=10) + line((-270, -860), (270, -860), w=10) + soft((-230, -800), (0, -826), (230, -800), w=6)
    for y, r in ((-660, 66), (-560, 38), (-440, 84), (-300, 44), (-190, 60)): s += ringed(0, y, r, 9, 18, 0.8 if r > 50 else 1.0) + (ringed(0, y, r * .55, 5, 12, 0.8) if r > 50 else [])
    s += many(line((q * 20, a), (q * 20, b), w=8) for q in (-1, 1) for a, b in ((-610, -596), (-524, -506), (-374, -342), (-258, -236), (-144, -20)))
    s += line((-190, 470), (-480, 0), w=11) + line((190, 470), (480, 0), w=11) + soft((-190, 470), (0, 440), (190, 470), w=8) + soft((-190, 470), (0, 500), (190, 470), w=8) + soft((-480, 0), (0, -70), (480, 0), w=10) + many(line((x * .4, 446 + abs(x) * .05), (x, -58 + 56 * (x / 480) ** 2), w=5) for x in (-320, -160, 0, 160, 320))
    s += many(line((x, -62 + 60 * (x / 480) ** 2), (x, -112 + 60 * (x / 480) ** 2), w=5) + ringed(x, -124 + 60 * (x / 480) ** 2, 10, 4.6, 7) for x in range(-460, 470, 46)) + line((300, -30), (300, -270), w=4) + ringed(300, -288, 16, 6, 9) + many(soft((-240 + 160 * i, 190), (-200 + 160 * i, 240), (-160 + 160 * i, 190), (-200 + 160 * i, 130), closed=True, w=5) + ringed(-200 + 160 * i, 188, 14, 4.6, 8) for i in range(4))
    s += rays(0, 200, 560, 640, 9, 6, .35, 2.8) + rays(0, 200, 700, 740, 14, 5, .3, 2.84)
    # all of them
    at = [(-640, 560, 1.7, 0, -.9), (-420, 760, 1.5, 1, -.5), (-90, 850, 1.3, 2, -.1), (260, 800, 1.6, 0, .4), (560, 640, 1.8, 2, .8), (760, 380, 1.3, 1, 1.2), (690, 90, 1.6, 0, 1.6), (-780, 260, 1.4, 2, -1.3), (-690, -40, 1.6, 1, -1.7), (820, -200, 1.2, 2, 2.0), (-820, -290, 1.2, 0, -2.0), (560, -280, 1.3, 1, 2.3), (-520, -330, 1.3, 2, -2.3), (860, 820, 1.0, 1, .8), (-850, 840, 1.0, 0, -.8)]
    s += many(put(moth(look=l), x, y, .72 * k, turn=-t + math.pi) for x, y, k, l, t in at) + put(moth(look=0), -210, 330, 1.0, turn=.5) + put(moth(look=2), 230, 60, .9, turn=-.6)
    # the table, somebody reading by it, a cat who has been counting, cocoa
    s += put(cat(), -700, -860, 3.2) + many(soft((-640, -560 + 40 * i), (-600 + 10 * i, -540 + 40 * i), (-580, -500 + 40 * i), w=4) for i in range(2)) + soft((520, -600), (500, -500), (560, -440), (720, -440), (800, -480), (820, -620), w=9) + line((500, -860), (520, -600), w=9) + line((840, -860), (820, -620), w=9) + soft((520, -640), (670, -690), (820, -640), w=7) + ringed(660, -520, 50, 8, 16) + soft((612, -500), (640, -450), (700, -456), (712, -510), w=6) + many(line((x - 10, -524), (x + 10, -524), w=5) for x in (642, 680)) + soft((560, -640), (600, -590), (720, -590), (770, -640), w=8) + shape((570, -700), (660, -676), (750, -700), (750, -600), (660, -580), (570, -600), w=7) + line((660, -676), (660, -580), w=5) + many(line((590, -690 + 26 * i), (640, -676 + 26 * i), w=3.8) + line((680, -676 + 26 * i), (732, -690 + 26 * i), w=3.8) for i in range(3))
    s += box(360, -860, 440, -790, 6) + soft((360, -806), (330, -810), (330, -846), (360, -846), w=5) + many(soft((380 + 30 * i, -776), (370 + 30 * i, -750), (390 + 30 * i, -720), w=4) for i in range(2)) + many(box(-460, -860 + 34 * i, -310 + 8 * (i % 2), -830 + 34 * i, 5) for i in range(4))
    s += line((-h, -860), (h, -860), w=9) + many(soft((x, -880), (x + 40, -900), (x + 90, -884), w=4) for x in range(-920, 900, 130)) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def doorwasopen():
    """It has been open since April. She likes the view."""
    h = span(4) / 2; s = []
    # the cage: a ring to hang by, a dome, bars, bands, a door standing open
    s += ringed(0, 880, 44, 9, 16) + line((0, 836), (0, 780), w=9) + ringed(0, 762, 24, 7, 11)
    for i, c in enumerate(np.linspace(-1, 1, 11)):
        w = 7 if 0 < i < 10 else 11; x = 560 * c
        s += soft((x * .06, 740), (x * .55, 690), (x * .88, 540), (x, 330), w=w)
        s += line((x, 330), (x, 60), w=w) + line((x, 60), (x, -560), w=w) if not 6 <= i <= 8 else line((x, 330), (x, 90), w=w) + line((x, -330), (x, -560), w=w)
    s += many(soft((-560, y), (0, y - d), (560, y), w=9) for y, d in ((330, 40), (-560, 50))) + soft((-548, 390), (0, 356), (548, 390), w=6) + many(soft((-560 + 112 * i, 326 - 38 * math.sin(math.pi * i / 10)), (-504 + 112 * i, 270 - 38 * math.sin(math.pi * (i + .5) / 10)), (-448 + 112 * i, 326 - 38 * math.sin(math.pi * (i + 1) / 10)), w=5) for i in range(10))
    s += soft((-590, -560), (-600, -640), (0, -700), (600, -640), (590, -560), w=10) + many(ringed(-480 + 160 * i, -626 - 30 * math.sin(math.pi * (.5 + i) / 7), 22, 5, 10) for i in range(7))
    s += box(224, -330, 448, 90, 9) + shape((448, 90), (640, 170), (640, -250), (448, -330), w=9) + many(line((448 + 48 * i, 90 + 20 * i), (448 + 48 * i, -330 + 20 * i), w=6) for i in (1, 2, 3)) + line((448, -120), (640, -40), w=6) + ringed(622, -50, 14, 5, 8)
    # her, on the swing, large, in her slippers; the room she has made of it
    s += line((-300, 610), (-280, -60), w=5) + line((40, 712), (20, -60), w=5) + line((-320, -60), (60, -60), w=11)
    s += soft((-130, 270), (-210, 230), (-230, 60), (-170, -40), (-60, -50), (10, 40), (0, 180), (-40, 260), w=10) + ringed(-80, 310, 76, 9, 20) + shape((-14, 330), (54, 300), (-12, 280), w=8) + ringed(-56, 326, 14, 6, 9) + soft((-120, 372), (-150, 440), (-110, 430), (-90, 470), (-70, 384), w=7) + soft((-180, 190), (-250, 60), (-220, -110), (-150, 0), (-110, 130), w=8) + many(soft((-206 + 14 * i, 60 - 40 * i), (-180 + 14 * i, 40 - 40 * i), (-150 + 14 * i, 60 - 40 * i), w=5) for i in range(3)) + soft((-160, -40), (-220, -200), (-180, -330), (-130, -200), (-100, -50), w=8) + many(line((x, -50), (x, -84), w=7) + soft((x - 22, -84), (x, -72), (x + 26, -88), w=6) for x in (-70, -20))
    s += lamp(-420, 200, 60) + box(-520, -560, -330, -390, 7) + ringed(-424, -474, 40, 6, 14) + line((-424, -474), (-424, -446), w=5) + line((-424, -474), (-404, -474), w=5) + soft((-480, -390), (-490, -340), (-430, -310), (-370, -340), (-380, -390), w=6) + put(chair(), 60, -566, 1.6) + box(150, -590, 260, -480, 6) + soft((170, -480), (170, -430), (240, -430), (240, -480), w=6) + many(soft((190 + 24 * i, -416), (184 + 24 * i, -390), (198 + 24 * i, -366), w=4) for i in range(2)) + shape((-300, -430), (-300, -300), (-210, -300), (-210, -430), w=6) + ringed(-255, -350, 20, 5, 9) + soft((-286, -424), (-255, -384), (-224, -424), w=5)
    # visitors outside, coming up a ladder with a cake; a cat who has read the sign; the garden
    s += line((520, -870), (600, -310), w=7) + line((590, -870), (670, -310), w=7) + many(line((520 + 80 * t, -870 + 560 * t), (590 + 80 * t, -870 + 560 * t), w=5) for t in np.linspace(.06, .94, 11)) + put(man(.4, HAUL), 590, -560, 1.5) + put(bird(1.4, 0), 700, 330, 1.5) + put(bird(1.4, 1), -760, 520, 1.5) + put(bird(1.4, 0), 770, 610, 1.2, flip=True) + put(bird(1.2, 1), -700, 720, 1.2)
    s += put(cat(), -740, -870, 2.8) + line((-560, -870), (-560, -740), w=6) + box(-640, -740, -480, -660, 6) + many(line((-620, -684 - 20 * i), (-500 - 30 * i, -684 - 20 * i), w=4) for i in range(3)) + folk(-870, 1.5, (-330, 0.0, UP), (-200, 0.0, UP, "tall"), (330, 0.0, UP, None, True)) + put(dog(), 0, -870, 1.4) + many(soft((x, -870), (x - 12, -760 - 14 * (i % 3)), (x + 6, -700 - 14 * (i % 3)), w=5) + many(ringed(x + 6 + 26 * math.cos(t), -676 - 14 * (i % 3) + 26 * math.sin(t), 13, 4.4, 7) for t in np.arange(5) * TAU / 5) for i, x in enumerate((760, 820, 880, -890, -840)))
    s += many(soft((x, -200 + d), (x + 50, 40 + d), (x - 30, 300 + d), (x + 20, 520 + d), w=5) + many(soft((x + 14, -160 + d + 90 * i), (x + (-1) ** i * 60, -130 + d + 90 * i), (x + (-1) ** i * 40, -90 + d + 90 * i), (x + 14, -160 + d + 90 * i), w=4.6) for i in range(7)) for x, d in ((-840, -60), (860, -120))) + many(cloud(x, y, k) for x, y, k in ((-430, 800, 1.1), (460, 800, 1.3)))
    s += line((-h, -870), (h, -870), w=8) + many(soft((x, -870), (x - 8, -846), w=4) for x in range(-920, 940, 60)) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def nothingtowear():
    """She has asked people to look at her when they talk to her. It has not helped."""
    h = span(4) / 2; s = []
    # the face
    s += soft((-230, 330), (-260, 160), (-220, -20), (-110, -160), (0, -200), (110, -160), (220, -20), (260, 160), (230, 330), w=11) + soft((-230, 330), (-120, 390), (0, 400), (120, 390), (230, 330), w=9)
    for q in (-1, 1): s += soft((q * 40, 190), (q * 110, 240), (q * 190, 200), (q * 110, 160), (q * 40, 190), w=8) + ringed(q * 114, 200, 28, 7, 12) + line((q * 114, 222), (q * 114, 178), w=7) + soft((q * 30, 250), (q * 110, 304), (q * 206, 260), w=9) + soft((q * 240, 80), (q * 286, 20), (q * 250, -30), w=7) + ringed(q * 262, -66, 24, 6, 11)
    s += soft((-14, 180), (-26, 70), (-40, 30), (0, 14), (40, 30), w=7) + soft((-80, -60), (-30, -36), (0, -48), (30, -36), (80, -60), (0, -100), (-80, -60), w=8) + soft((-80, -60), (0, -66), (80, -60), w=5)
    # and the hair: each one long, looped, with a face of its own
    def snake(points, k=1.0, tongue=True):
        p = np.array([q for q, _, _ in soft(*points, w=1)[0:1]][0]); d = np.gradient(p, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); n = np.stack([-d[:, 1], d[:, 0]], 1); r = np.linspace(34, 20, len(p))[:, None] * k
        o = line(*map(tuple, p + n * r), w=7) + line(*map(tuple, p - n * r), w=7) + many(line(tuple(p[i] + n[i] * r[i] * .7), tuple(p[i] - n[i] * r[i] * .7), w=4.4) for i in range(2, len(p) - 1, 2))
        e, u = p[-1], d[-1]; a = math.atan2(u[1], u[0]); f = lambda x, y: (e[0] + (x * math.cos(a) - y * math.sin(a)) * k, e[1] + (x * math.sin(a) + y * math.cos(a)) * k)
        o += soft(f(-6, 20), f(26, 42), f(76, 30), f(104, 0), f(76, -30), f(26, -42), f(-6, -20), w=7) + many(ringed(*f(44, q * 18), 7 * k, 5, 7) for q in (-1, 1))
        return o + (line(f(104, 0), f(140, 0), f(164, 14), w=4.6) + line(f(140, 0), f(164, -14), w=4.6) if tongue else [])
    for q in (-1, 1):
        s += snake([(q * 40, 400), (q * 20, 520), (q * 120, 600), (q * 80, 720), (q * 170, 800)]) + snake([(q * 110, 392), (q * 200, 500), (q * 330, 480), (q * 380, 600), (q * 500, 620)]) + snake([(q * 180, 364), (q * 330, 380), (q * 430, 270), (q * 560, 330), (q * 660, 280)])
        s += snake([(q * 230, 300), (q * 350, 220), (q * 380, 80), (q * 520, 60), (q * 600, -20)]) + snake([(q * 250, 190), (q * 330, 60), (q * 330, -120), (q * 450, -190), (q * 470, -290)]) + snake([(q * 240, 60), (q * 260, -120), (q * 220, -260), (q * 290, -370), (q * 240, -440)], .9)
    # neck, shoulders with a pin, a hand mirror she has cracked
    s += line((-90, -176), (-96, -330), w=10) + line((90, -176), (96, -330), w=10) + soft((-96, -330), (-300, -520), (-520, -560), (-600, -700), (-610, -860), w=10) + soft((96, -330), (300, -520), (520, -560), (600, -700), (610, -860), w=10) + soft((-330, -530), (-160, -640), (0, -660), (160, -640), (330, -530), w=8) + many(soft((-300 + 40 * i, -560 - 24 * i), (-340 + 60 * i, -700), (-330 + 70 * i, -860), w=5) for i in range(10)) + many(ringed(q * 390, -550, 34, 7, 13) + ringed(q * 390, -550, 14, 5, 8) for q in (-1, 1))
    # everybody who looked, and one who had thought about it
    s += many(box(x - 60, -870, x + 60, -820, 6) + put(man(0.0, a, t), x, -816, 2.0, flip=f) + many(line((x - 30 + 20 * j, -760 + 34 * j), (x - 16 + 20 * j, -742 + 34 * j), w=4) for j in range(3)) for x, a, t, f in ((-840, UP, None, False), (-700, OUT, "tall", False), (840, HAUL, None, True))) + put(gull(0, 0, 1.0), -760, -470, 1.2) + put(man(.4, OUT), 700, -870, 2.0, flip=True) + ringed(630, -700, 50, 8, 18) + ringed(630, -700, 34, 5, 14) + line((612, -716), (640, -684), w=5)
    s += many(line((x - 46, 940), (x - 46, 560), w=5) + line((x, 940), (x, 560), w=5) + line((x + 46, 940), (x + 46, 560), w=5) + line((x - 70, 556), (x + 70, 556), w=8) + soft((x - 70, 556), (x - 100, 520), (x - 60, 500), w=6) + soft((x + 70, 556), (x + 100, 520), (x + 60, 500), w=6) + line((x - 60, 500), (x + 60, 500), w=7) for x in (-820, 820)) + many(line((x + d, 500), (x + d, -400), w=6) for x in (-820, 820) for d in (-54, -18, 18, 54)) + many(line((x - 80, -400), (x + 80, -400), w=8) for x in (-820, 820))
    s += line((-h, -870), (h, -870), w=8) + many(line((x, -870), (x, -940), w=4) for x in range(-900, 940, 120)) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def lidwasloose():
    """It has been in there since the last house. It has had time to think."""
    h = span(4) / 2; s = []
    # the box, lid back, with letters on; the handle
    s += box(-330, -870, 330, -400, 11) + box(-290, -830, 290, -440, 6) + shape((-330, -400), (-430, -330), (430, -330), (330, -400), w=9) + shape((-430, -330), (-560, 30), (-500, 60), (-370, -300), w=9) + line((330, -640), (430, -640), w=10) + line((430, -640), (430, -520), w=10) + ringed(430, -496, 26, 8, 12)
    s += soft((-200, -540), (-160, -500), (-100, -520), (-110, -600), (-180, -640), (-190, -740), (-120, -770), (-80, -720), w=9) + star(20, -640, 100) + ringed(20, -640, 34, 6, 12) + many(ringed(x, y, 20, 6, 10) for x in (-250, 250) for y in (-480, -790)) + shape((130, -540), (230, -540), (180, -720), w=8)
    # the spring
    p = [(210 * math.cos(t) * (1 - .3 * i / 60) + 40 * math.sin(i / 60 * 5), -350 + 10 * i + 46 * math.sin(t)) for i, t in enumerate(np.linspace(0, TAU * 6, 61))]
    s += soft(*p, w=10) + soft(*((x, y + 30) for x, y in p), w=6)
    # him: a ruff, arms out, a grin, a hat in three with bells
    s += many(soft((X, 250), (X + 26, 190), (X + 52, 250), w=7) for X in range(-234, 234, 52)) + soft((-240, 250), (0, 300), (240, 250), w=8) + soft((-160, 280), (-200, 380), (-190, 500), (-120, 590), w=10) + soft((160, 280), (200, 380), (190, 500), (120, 590), w=10) + soft((-160, 280), (0, 220), (160, 280), w=8) + many(soft((q * 40, 480), (q * 80, 520), (q * 120, 480), w=8) + soft((q * 40, 480), (q * 80, 450), (q * 120, 480), w=6) + ringed(q * 80, 482, 14, 7, 9) + line((q * 80, 536), (q * 80, 560), w=5) + line((q * 80, 436), (q * 80, 416), w=5) for q in (-1, 1)) + ringed(0, 430, 36, 8, 14) + soft((-130, 390), (-70, 330), (0, 316), (70, 330), (130, 390), w=9) + soft((-130, 390), (0, 350), (130, 390), w=6) + many(line((x, 372 - 12 * (1 - (x / 130) ** 2)), (x, 340 - 20 * (1 - (x / 100) ** 2)), w=4.6) for x in (-80, -40, 0, 40, 80))
    s += soft((-170, 560), (0, 610), (170, 560), w=9) + soft((-170, 560), (-260, 740), (-400, 740), (-460, 600), w=10) + soft((-460, 600), (-360, 660), (-250, 600), (-90, 740), w=9) + soft((170, 560), (260, 740), (400, 740), (460, 600), w=10) + soft((460, 600), (360, 660), (250, 600), (90, 740), w=9) + soft((-90, 740), (-60, 880), (30, 920), (90, 740), w=10) + many(ringed(x, y, 30, 7, 12) + line((x - 16, y), (x + 16, y), w=5) for x, y in ((-466, 566), (466, 566), (40, 930 - 30)))
    for q in (-1, 1): s += soft((q * 160, 230), (q * 330, 190), (q * 470, 260), (q * 560, 380), w=10) + soft((q * 130, 170), (q * 330, 100), (q * 520, 180), (q * 630, 340), w=10) + shape((q * 540, 390), (q * 570, 420), (q * 660, 350), (q * 640, 320), w=7) + many(line((q * (590 + 22 * i), 400 - 18 * i), (q * (600 + 44 * i), 500 - 34 * i), w=8) for i in range(4))
    # what it did to the nursery: everything in the air, a bear, a doll, soldiers, a train off its line
    s += put(ringed(0, 60, 54, 7, 16) + many(ringed(q * 44, 108, 20, 6, 10) + soft((q * 40, 10), (q * 110, 30), (q * 90, -20), (q * 40, -20), w=6) + soft((q * 20, -90), (q * 70, -150), (q * 100, -110), (q * 56, -60), w=6) + ringed(q * 18, 70, 6, 5, 7) for q in (-1, 1)) + ringed(0, -40, 62, 7, 17) + ringed(0, 46, 15, 5, 9), -720, 120, 1.4, turn=.5)
    s += many(put(man(.4, UP, "tall"), x, y, 1.4, turn=t) for x, y, t in ((680, 700, -.6), (800, 520, 1.0), (640, -120, .4))) + many(put(box(-50, -50, 50, 50, 7) + g, x, y, 1.1, turn=t) for g, x, y, t in ((shape((-24, -28), (0, 30), (24, -28), w=6), -780, 700, .4), (ringed(0, 0, 26, 7, 12), -620, 480, -.3), (line((-22, 26), (-22, -26), (22, -26), w=6), 760, 160, .7), (star(0, 0, 32), 640, 90, -.4)))
    s += put(box(-100, 0, 40, 70, 7) + box(40, 0, 100, 130, 7) + box(-80, 70, -50, 110, 6) + many(ringed(x, -10, 24, 6, 11) for x in (-70, -10, 60)), 760, -330, 1.0, turn=-.5) + put(ringed(0, 0, 60, 8, 18) + soft((-56, 20), (0, 40), (56, 20), w=5) + soft((-56, -20), (0, -40), (56, -20), w=5), -640, 840, 1.0) + put(horse(1, False), -660, -390, 1.2, turn=.3)
    # and who opened it
    s += folk(-870, 1.9, (-720, 0.0, UP), (580, .5, OUT), (760, .5, UP, None)) + put(cat(), -500, -870, 1.8) + soft((-460, -760), (-440, -700), (-470, -660), w=4) + put(mouse(), 860, -870, 1.6)
    s += line((-h, -870), (h, -870), w=9) + many(line((x, -870), (x + 50, -940), w=4) for x in range(-930, 900, 110)) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def shallibemother():
    """Milk in first, he said, and that was the end of the picnic."""
    h = span(4) / 2; s = []
    # the pot, tipped, high up
    pot = soft((-230, 150), (-330, 60), (-330, -90), (-210, -190), (0, -215), (210, -190), (330, -90), (330, 60), (230, 150), w=11) + soft((-230, 150), (0, 120), (230, 150), w=8) + soft((-230, 150), (-120, 236), (0, 250), (120, 236), (230, 150), w=10) + ringed(0, 284, 34, 8, 13) + soft((-320, 70), (-440, 150), (-520, 60), (-470, -80), (-310, -110), w=11) + soft((-326, 30), (-420, 90), (-470, 40), (-430, -50), (-326, -70), w=8) + soft((320, -90), (430, -60), (450, 60), (560, 150), w=11) + soft((330, 40), (390, 80), (420, 170), (520, 200), w=11) + line((560, 150), (520, 200), w=9) + line((-150, -205), (-170, -240), (170, -240), (150, -205), w=8)
    pot += many(many(soft((x + 34 * math.cos(t), y + 34 * math.sin(t)), (x + 66 * math.cos(t + .3), y + 66 * math.sin(t + .3)), (x + 62 * math.cos(t - .3), y + 62 * math.sin(t - .3)), (x + 34 * math.cos(t), y + 34 * math.sin(t)), w=5) for t in np.arange(6) * TAU / 6) + ringed(x, y, 20, 6, 10) for x, y in ((-140, -20), (130, 0))) + soft((-60, -60), (0, -110), (60, -60), w=5) + many(line((x, 150 + 8), (x + 10, 190), w=4) for x in (-120, -60, 0, 60, 120)) + soft((-326, -20), (0, -70 - 90), (326, -20), w=4)
    s += put(pot, -300, 560, 1.12, turn=-.42)
    # the tea: a fall of it, into a cup as big as a harbour, with people on it
    x0, y0 = 330, 470
    s += many(soft((x0 + d * .4, y0 - 6 * i), (x0 + 60 + d, 300), (x0 + 74 + d, 0), (x0 + 74 + 1.1 * d, -330), w=8 if abs(d) > 40 else 5) for i, d in enumerate((-56, -30, -4, 24, 52))) + many(ringed(x, y, r, 5, 9) for x, y, r in ((300, 100, 14), (480, 60, 18), (500, -160, 13), (300, -200, 16)))
    s += soft((-330, -330), (-310, -560), (-160, -720), (100, -770), (360, -720), (510, -560), (530, -330), w=11) + soft((-330, -330), (100, -270), (530, -330), w=9) + soft((-330, -330), (100, -390), (530, -330), w=9) + soft((524, -400), (680, -380), (690, -560), (450, -640), w=11) + soft((516, -440), (630, -430), (630, -530), (480, -590), w=8) + soft((-420, -760), (-300, -830), (100, -850), (500, -830), (620, -760), w=10) + soft((-420, -760), (100, -800), (620, -760), w=8)
    s += many(soft((-300 + 14 * i + 100 * i, -500 - 60 * math.sin(math.pi * i / 6)), (-250 + 114 * i, -440 - 60 * math.sin(math.pi * (i + .5) / 6)), (-190 + 110 * i, -500 - 60 * math.sin(math.pi * (i + 1) / 6)), w=6) + ringed(-246 + 112 * i, -540 - 60 * math.sin(math.pi * (i + .5) / 6), 18, 5, 9) for i in range(6)) + put(boat(), -110, -330, .9) + put(boat(), 170, -352, .6, flip=True) + many(soft((404 - w, -326), (404, -306), (404 + w, -326), w=5) for w in (70, 110))
    # sugar being lowered in, a biscuit with divers on it, a slice of lemon, the rest of the cups
    s += line((-60, 230), (-60, 0), w=5) + box(-110, -100, -10, 0, 8) + line((-110, -30), (-60, 0), w=4) + many(ringed(x, y, 6, 4, 6) for x, y in ((-90, -70), (-60, -50), (-32, -76), (-84, -30))) + put(man(0.0, UP), -60, 0, 1.3) + soft((-760, -320), (-560, -300), (-420, -300), w=9) + ringed(-690, -190, 120, 9, 26) + ringed(-690, -190, 96, 5, 22) + many(ringed(-690 + 54 * math.cos(t), -190 + 54 * math.sin(t), 10, 4.6, 7) for t in np.arange(7) * TAU / 7) + put(man(.2, UP), -690, -70, 1.4) + line((-760, -320), (-760, -760), w=8) + line((-620, -304), (-620, -790), w=8) + many(line((-760, y), (-620, y + 12), w=5) for y in range(-700, -330, 74))
    s += many(put(soft((-90, 60), (-80, -10), (-40, -50), (40, -50), (80, -10), (90, 60), w=7) + soft((-90, 60), (0, 46), (90, 60), w=6) + soft((88, 40), (130, 40), (124, -10), (76, -6), w=6) + soft((-110, -60), (0, -76), (110, -60), w=6) + many(soft((x, 80), (x - 14, 110), (x + 8, 140), w=4) for x in (-30, 20)), x, y, k) for x, y, k in ((-800, 330, 1.0), (800, -40, 1.0), (760, 360, .8), (-560, 60, .8), (800, -790, .8)))
    s += many(line((x - 100 * k, y), (x + 110 * k, y), w=6) + many(line((x + q * 60 * k, y), (x + q * 40 * k, y - 26), w=5) for q in (-1, 1)) for x, y, k in ((-800, 252, 1.0), (800, -118, 1.0), (760, 298, .8), (-560, -2, .8))) + ringed(700, 760, 96, 8, 24) + ringed(700, 760, 78, 5, 20) + many(line((700, 760), round_(t, 700, 760, 74), w=5) for t in np.arange(8) * TAU / 8) + many(put(bird(1.2, i % 2), x, y, 1.1) for i, (x, y) in enumerate(((560, 580), (840, 560), (420, 860))))
    s += folk(-880, 1.3, (-560, 0.0, UP, "tall"), (680, 0.0, UP, None, True)) + put(rabbit(), -860, -880, 1.4) + put(mouse(), -480, -880, 1.4)
    s += line((-h, -880), (h, -880), w=8) + many(soft((x, -880), (x + 60, -926), (x + 120, -880), w=5) for x in range(-930, 900, 120)) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def wrongwayround():
    """From where he is, it's everybody else."""
    h = span(4) / 2; s = []
    # the beam and his feet, the wings folded, the face at the bottom
    s += line((-h, 880), (h, 880), w=11) + line((-h, 790), (h, 790), w=11) + many(soft((x, 860), (x + 60, 840), (x + 150, 850), w=5) for x in range(-900, 860, 180)) + many(ringed(x, 826, 14, 5, 9) for x in (-600, 200, 640))
    for q in (-1, 1): s += many(soft((q * 90 + d, 780), (q * 90 + d * 1.2, 840), (q * 90 + d * 1.1, 888), w=9) for d in (-34, 0, 34)) + line((q * 60, 780), (q * 70, 640), w=9) + line((q * 122, 780), (q * 120, 650), w=9)
    s += soft((-60, 650), (-200, 610), (-330, 420), (-370, 160), (-330, -120), (-200, -300), (-20, -336), w=12) + soft((60, 650), (200, 610), (330, 420), (370, 160), (330, -120), (200, -300), (60, -316), w=12) + soft((60, 650), (-60, 400), (-120, 100), (-60, -180), (60, -316), w=9) + soft((-60, 650), (0, 662), (60, 650), w=8)
    s += many(soft((-60 + 20 * i, 640 - 20 * i), (-210 + 34 * i, 300), (-190 + 40 * i, -30), (-60 + 30 * i, -310 + 10 * i), w=5) for i in range(3)) + many(soft((200, 600), (190 - 50 * i, 260 - 30 * i), (280 - 80 * i, -100 - 40 * i), w=6) for i in range(4)) + line((-330, 420), (-372, 470), (-350, 400), w=7) + line((330, 420), (372, 470), (350, 400), w=7)
    s += soft((-190, -340), (-250, -460), (-210, -590), (-90, -660), (0, -670), (90, -660), (210, -590), (250, -460), (190, -340), w=11)
    for q in (-1, 1): s += soft((q * 210, -590), (q * 290, -720), (q * 250, -850), (q * 150, -760), (q * 90, -660), w=10) + soft((q * 196, -640), (q * 244, -730), (q * 226, -800), (q * 160, -730), w=6) + soft((q * 50, -520), (q * 100, -490), (q * 150, -520), w=8) + many(line((q * (70 + 30 * i), -506), (q * (66 + 34 * i), -486), w=4.6) for i in range(3))
    s += soft((-46, -440), (-30, -474), (0, -462), (30, -474), (46, -440), (0, -420), closed=True, w=8) + soft((-80, -380), (0, -404), (80, -380), w=7) + many(shape((q * 36 - 12, -392), (q * 36, -352), (q * 36 + 12, -392), w=5) for q in (-1, 1))
    # the small ones, and one who is awake with a book
    def small(x, y, k, awake=False):
        o = many(line((q * 18, 70), (q * 18, 96), w=6) for q in (-1, 1)) + soft((-14, 70), (-60, 20), (-50, -60), (0, -100), w=7) + soft((14, 70), (60, 20), (50, -60), (0, -100), w=7) + soft((14, 70), (-20, 0), (0, -100), w=5) + ringed(0, -124, 34, 7, 13) + many(shape((q * 12, -152), (q * 32, -186), (q * 34, -140), w=6) for q in (-1, 1))
        return put(o + (many(ringed(q * 13, -124, 7, 5, 7) for q in (-1, 1)) if awake else many(line((q * 6, -122), (q * 20, -122), w=5) for q in (-1, 1))), x, y, k)
    s += many(small(x, y, k, a) for x, y, k, a in ((-780, 700, 1.0, False), (-590, 680, 1.2, False), (560, 672, 1.25, False), (770, 690, 1.05, True))) + shape((700, 470), (772, 490), (844, 470), (844, 540), (772, 556), (700, 540), w=7) + line((772, 490), (772, 556), w=5) + soft((-560, 480), (-520, 520), (-500, 500), w=4)
    # the attic he is asleep in: windows with the moon, trunks, a clothes dummy, a rocking chair, and people who came up for a suitcase
    s += many(soft((x - 100, 40), (x - 100, 260), (x, 340), (x + 100, 260), (x + 100, 40), (x - 100, 40), w=9) + line((x, 40), (x, 340), w=6) + line((x - 100, 170), (x + 100, 170), w=6) for x in (-680, 680)) + soft((-640, 290), (-690, 250), (-660, 200), (-620, 200), (-650, 240), closed=True, w=6) + star(-730, 110, 20) + star(720, 240, 24) + star(640, 110, 18)
    s += box(-900, -870, -620, -660, 8) + soft((-900, -660), (-880, -590), (-760, -570), (-640, -590), (-620, -660), w=8) + line((-900, -730), (-620, -730), w=5) + box(-780, -760, -740, -700, 5) + many(line((x, -870), (x, -660), w=5) for x in (-850, -670)) + box(-860, -560, -680, -470, 7) + line((-800, -470), (-800, -440), (-740, -440), (-740, -470), w=6)
    s += soft((660, -500), (610, -430), (640, -340), (700, -320), (760, -340), (790, -430), (740, -500), (780, -620), (620, -620), (660, -500), w=8) + line((700, -620), (700, -830), w=7) + many(line((700, -830), (700 + d, -870), w=7) for d in (-70, 0, 70)) + line((700, -320), (700, -280), w=7) + ringed(700, -266, 16, 6, 9) + many(line((x, y), (x + 40, y), w=4) for x, y in ((640, -420), (700, -460), (680, -560)))
    s += folk(-870, 1.8, (-470, 0.0, UP), (430, .4, HAUL, None, True)) + box(480, -820, 600, -730, 7) + line((520, -730), (520, -706), (560, -706), (560, -730), w=5) + lamp(-430, -520, 40) + many(soft((x, 780), (x + 40, 740), (x + 90, 780), w=4) + soft((x + 20, 780), (x + 40, 762), (x + 66, 780), w=3.8) + line((x + 40, 780), (x + 42, 730), w=3.8) for x in (-420, 350)) + put(mouse(), -350, -870, 1.4) + put(cat(), 860, -870, 1.5)
    s += line((-h, -870), (h, -870), w=9) + many(line((x, -870), (x, -940), w=4) for x in range(-900, 940, 140)) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def nextplease():
    """The dog went first. Nobody has liked to say anything."""
    h = span(4) / 2; s = []
    # the sword: a pommel, a grip, a guard with a face in it, a blade with writing on
    s += ringed(0, 850, 70, 10, 20) + star(0, 850, 40) + line((-34, 782), (-28, 540), w=10) + line((34, 782), (28, 540), w=10) + many(line((-32, 770 - 38 * i), (32, 746 - 38 * i), w=7) for i in range(6))
    s += soft((-30, 540), (-160, 560), (-330, 520), (-430, 570), (-450, 640), (-390, 660), (-370, 610), w=10) + soft((30, 540), (160, 560), (330, 520), (430, 570), (450, 640), (390, 660), (370, 610), w=10) + soft((-430, 570), (-400, 480), (-300, 450), (-90, 470), w=10) + soft((430, 570), (400, 480), (300, 450), (90, 470), w=10) + ringed(0, 506, 46, 8, 15) + ringed(0, 506, 22, 6, 10) + many(ringed(q * x, 512, 16, 6, 9) for q in (-1, 1) for x in (110, 210))
    s += line((-90, 470), (-90, -160), w=11) + line((90, 470), (90, -160), w=11) + line((-24, 440), (-24, -160), w=6) + line((24, 440), (24, -160), w=6) + many(box(-14, 360 - 90 * i, 14, 400 - 90 * i, 5) if i % 3 == 0 else ringed(0, 380 - 90 * i, 14, 5, 8) if i % 3 == 1 else line((-14, 360 - 90 * i), (0, 400 - 90 * i), (14, 360 - 90 * i), w=5) for i in range(6)) + rays(0, 300, 500, 580, 7, 6, -.4, .4) + rays(0, 300, 500, 580, 7, 6, math.pi - .4, math.pi + .4)
    # the stone, with steps worn in it, moss, and a door for the caretaker
    s += soft((-560, -870), (-540, -640), (-420, -400), (-330, -220), (-170, -130), (-90, -170), w=12) + soft((560, -870), (520, -620), (440, -420), (300, -200), (170, -140), (90, -170), w=12) + soft((-90, -170), (0, -200), (90, -170), w=9) + many(line(a, b, c, w=6) for a, b, c in (((-300, -260), (-200, -380), (-260, -500)), ((-200, -380), (-60, -420), (0, -560)), ((300, -260), (220, -400), (330, -540)), ((60, -240), (100, -340), (60, -430)), ((-460, -560), (-380, -640), (-420, -760))))
    s += soft((120, -870), (120, -700), (190, -650), (260, -700), (260, -870), w=9) + ringed(236, -770, 9, 5, 8) + ringed(190, -720, 20, 5, 10) + many(soft((x, y), (x + 16, y - 40), (x + 36, y), (x + 54, y - 34), (x + 76, y), w=5) for x, y in ((-520, -640), (-400, -400), (330, -300), (420, -480), (-180, -140)))
    # the one whose turn it is, the queue all the way round, and a dog being given a crown
    s += put(man(.5, HAUL), -196, -140, 2.1) + soft((-150, 0), (-110, 30), (-90, 60), w=6) + many(put(man(0.0, a, t), x, y, 1.6, flip=f) for x, y, a, t, f in ((-330, -230, UP, "tall", False), (-440, -420, HAUL, None, False), (-540, -640, UP, None, False))) + folk(-870, 1.7, (-880, 0.0, OUT), (-780, 0.0, HAUL, "tall"), (-680, 0.0, UP), (-600, 0.0, HAUL))
    s += box(620, -870, 860, -760, 8) + line((620, -800), (860, -800), w=5) + put(dog(), 740, -756, 2.8) + shape((770, -560), (760, -500), (786, -530), (806, -486), (826, -530), (852, -500), (842, -560), w=6) + put(man(0.0, UP), 910, -756, 1.4, flip=True) + put(man(0.0, UP), 590, -870, 1.5) + many(line((900 - 40 * i, -440), (890 - 40 * i, -410), w=4) for i in range(6))
    # tents with flags, a castle, clouds, birds
    s += many(shape((x - 90, y), (x - 110, y + 110), (x, y + 210), (x + 110, y + 110), (x + 90, y), w=7) + line((x - 110, y + 110), (x + 110, y + 110), w=5) + many(line((x + d, y + 110), (x + d * .8, y), w=4.6) for d in (-60, 60)) + line((x, y + 210), (x, y + 270), w=5) + shape((x, y + 270), (x + 60, y + 252), (x, y + 234), w=5) for x, y in ((720, -300), (-780, -330), (880, 40))) + soft((-h, -330), (-700, -330), (-560, -380), w=6) + soft((600, -290), (760, -310), (h, -300), w=6)
    s += many(box(x - 44, 60, x + 44, t, 7) + many(box(x - 44 + 32 * j, t, x - 24 + 32 * j, t + 26, 5) for j in range(3)) + box(x - 10, t - 90, x + 10, t - 40, 5) for x, t in ((-840, 300), (-640, 260), (-740, 400))) + line((-900, 60), (-580, 60), w=6) + many(cloud(x, y, k) for x, y, k in ((-680, 620, 1.4), (680, 420, 1.3), (780, 740, 1.2), (-520, 820, 1.1))) + many(put(bird(1.2, i % 2), x, y, 1.1) for i, (x, y) in enumerate(((-300, 760), (260, 820), (600, 600), (-470, 200), (440, 160))))
    s += line((-h, -870), (h, -870), w=9) + many(soft((x, -870), (x - 8, -840), w=4) for x in range(-920, 940, 70)) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def airyinhere():
    """Three floors, a good roof, and nobody has ever broken in."""
    h = span(4) / 2; s = []
    # the armour: plume, helmet with the visor up, shoulders, chest, skirt, legs
    s += soft((0, 800), (-60, 900), (-240, 930), (-330, 830), (-300, 760), (-230, 820), (-130, 800), (-60, 740), w=9) + many(soft((-40 - 60 * i, 830 + 10 * i), (-80 - 60 * i, 880), (-110 - 60 * i, 850), w=5) for i in range(4))
    s += soft((-150, 480), (-170, 640), (-110, 760), (0, 800), (110, 760), (170, 640), (150, 480), w=11) + line((-150, 480), (150, 480), w=9) + line((-160, 600), (160, 600), w=8) + shape((-160, 700), (-190, 640), (190, 640), (160, 700), w=8) + line((-160, 670), (160, 670), w=5) + soft((-190, 480), (-210, 420), (210, 420), (190, 480), w=9)
    for q in (-1, 1): s += soft((q * 200, 430), (q * 330, 430), (q * 410, 330), (q * 390, 210), (q * 250, 230), w=11) + soft((q * 230, 380), (q * 320, 360), (q * 360, 280), w=6) + soft((q * 390, 220), (q * 440, 60), (q * 430, -60), w=10) + soft((q * 270, 220), (q * 310, 60), (q * 310, -60), w=10) + ringed(q * 368, 60, 60, 8, 16) + line((q * 296, -60), (q * 446, -60), w=8) + soft((q * 300, -60), (q * 290, -170), (q * 350, -220), (q * 440, -170), (q * 446, -60), w=9) + many(line((q * (316 + 32 * i), -110), (q * (318 + 32 * i), -190), w=5) for i in range(4))
    s += soft((-250, 230), (-270, 60), (-200, -160), w=11) + soft((250, 230), (270, 60), (200, -160), w=11) + line((-210, -160), (210, -160), w=9) + soft((-200, -160), (-270, -270), (-280, -340), w=10) + soft((200, -160), (270, -270), (280, -340), w=10) + soft((-280, -340), (-140, -310), (0, -350), (140, -310), (280, -340), w=9)
    for q in (-1, 1): s += line((q * 230, -330), (q * 220, -540), w=10) + line((q * 40, -330), (q * 60, -540), w=10) + ringed(q * 140, -580, 76, 9, 18) + star(q * 140, -580, 36) + line((q * 210, -630), (q * 200, -800), w=10) + line((q * 74, -630), (q * 80, -800), w=10) + soft((q * 70, -800), (q * 60, -870), (q * 340, -870), (q * 310, -810), (q * 200, -790), w=10) + many(line((q * (120 + 60 * i), -806 - 6 * i), (q * (130 + 64 * i), -866), w=5) for i in range(3))
    # who lives in it: a bedroom in the head, a kitchen in the chest, a stair in one leg and a goat in the other
    s += box(-120, 494, -10, 530, 6) + soft((-20, 530), (-40, 556), (-110, 550), (-120, 530), w=6) + ringed(-100, 566, 17, 5, 9) + lamp(70, 596, 40) + put(mouse(), 70, 488, 1.2)
    s += many(soft((-262 + 6 * j, y), (0, y - 4), (262 - 6 * j, y), w=7) for j, y in enumerate((230, 30))) + box(-200, 34, -90, 120, 6) + soft((-170, 120), (-176, 156), (-114, 156), (-120, 120), w=6) + many(soft((-160 + 24 * i, 166), (-166 + 24 * i, 186), (-154 + 24 * i, 206), w=4) for i in range(2)) + put(man(.2, HAUL), -30, 36, 1.4, flip=True) + line((60, 90), (200, 90), w=7) + many(line((x, 90), (x, 34), w=5) for x in (76, 186)) + many(ringed(x, 104, 14, 4.6, 8, .6) for x in (100, 160)) + lamp(130, 220, 40) + many(ringed(-220 + 40 * i, 200, 11, 4.4, 7) for i in range(3))
    s += many(line((-160 + 80 * i, 226), (-160 + 80 * i, 236), w=4) for i in range(5)) + box(-190, -150, -60, -60, 6) + line((-190, -100), (-60, -100), w=4) + put(chair(), 20, -152, .9) + put(man(0.0, UP), 110, -154, 1.2) + soft((-230, 300), (-190, 330), (-140, 300), w=5) + panes(-70, 270, 70, 390, 2, 2, 6) + soft((-70, 390), (-90, 330), (-60, 280), w=5) + soft((70, 390), (90, 330), (60, 280), w=5)
    s += many(line((-212 + 30 * (i % 2), -340 - 34 * i), (-90 + 30 * (i % 2), -340 - 34 * i), w=5) for i in range(5)) + many(line((-196, -650 - 26 * i), (-86, -650 - 26 * i), w=5) for i in range(6)) + put(cat(), 140, -790, 1.2) + put(hen(), 140, -520, 1.2)
    # outside: washing from the elbow, a halberd with a cat's ladder, a letterbox, a hall with other suits and shields
    s += soft((430, -20), (620, -60), (800, 40), w=5) + many(put(g, x, y, 1.0) for g, x, y in ((shape((-40, 0), (40, 0), (34, -90), (6, -90), (0, -30), (-6, -90), (-34, -90), w=6), 540, -46), (shape((-50, 0), (50, 0), (50, -80), (-50, -80), w=6), 680, -30))) + line((800, 940), (800, -870), w=9) + soft((800, 640), (900, 720), (920, 540), (800, 480), w=8) + shape((800, 660), (720, 600), (800, 540), w=8) + shape((770, 700), (800, 900), (830, 700), w=8)
    s += line((-520, -870), (-430, -300), w=7) + line((-460, -870), (-370, -300), w=7) + many(line((-520 + 90 * t, -870 + 570 * t), (-460 + 90 * t, -870 + 570 * t), w=5) for t in np.linspace(.06, .94, 11)) + put(man(.4, UP), -470, -560, 1.4) + many(soft((x - 80, y + 90), (x, y + 70), (x + 80, y + 90), (x + 70, y - 30), (x, y - 110), (x - 70, y - 30), closed=True, w=8) + g for x, y, g in ((-720, 620, put(owl(), -720, 560, 1.4)), (-720, 260, line((-720, 334), (-720, 154), w=8) + line((-790, 264), (-650, 264), w=8)), (620, 640, star(620, 640, 50)), (610, 300, put(fish(), 610, 300, 1.2))))
    s += folk(-870, 1.8, (-820, 0.0, UP, "tall"), (-690, 0.0, UP), (520, 0.0, HAUL, None, True)) + put(dog(), 660, -870, 1.8, flip=True) + box(-860, -500, -580, -60, 9) + box(-830, -470, -610, -90, 5) + ringed(-720, -220, 56, 7, 16) + soft((-800, -460), (-790, -310), (-720, -290), (-650, -310), (-640, -460), w=7) + many(ringed(x, -214, 6, 5, 7) for x in (-740, -700)) + soft((-746, -250), (-720, -240), (-694, -250), w=5)
    s += line((-h, -870), (h, -870), w=9) + many(shape((x, -870), (x + 60, -905), (x, -940), (x - 60, -905), w=4) for x in range(-880, 940, 120)) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def onlysomuch():
    """The people in the top say it's the beach that is getting smaller."""
    h = span(4) / 2; s = []
    # the frame and the glass
    for y in (860, -860): s += box(-540, y - 36, 540, y + 36, 11) + line((-500, y), (500, y), w=5)
    for q in (-1, 1): s += line((q * 480, 820), (q * 480, -820), w=9) + line((q * 520, 820), (q * 520, -820), w=9) + many(ringed(q * 500, y, 44, 8, 14, .7) for y in (560, 0, -560))
    for q in (-1, 1): s += soft((q * 390, 820), (q * 420, 640), (q * 380, 420), (q * 200, 180), (q * 40, 60), (q * 24, 0), (q * 40, -60), (q * 200, -180), (q * 380, -420), (q * 420, -640), (q * 390, -820), w=12)
    # the top: a beach with a hole in the middle of it, the sea, the sun, chairs, umbrellas
    s += soft((-398, 480), (-240, 400), (-110, 330), (0, 210), (110, 330), (240, 410), (398, 480), w=9) + many(soft((q * 300, 370), (q * 180, 290), (q * 90, 190), (q * 20, 90), w=5) for q in (-1, 1)) + many(ringed(x, y, 5, 4, 6) for x, y in ((-240, 340), (-170, 320), (-120, 240), (-70, 220), (240, 350), (170, 300), (110, 250), (60, 180), (0, 150), (-20, 120))) + sunny(0, 700, 60) + many(gull(x, y, k) for x, y, k in ((-200, 740, 1.0), (180, 760, .9), (-120, 620, .8)))
    s += many(soft((x - 80, y), (x - 50, y + 60), (x, y + 78), (x + 50, y + 60), (x + 80, y), w=7) + line((x - 80, y), (x + 80, y), w=5) + line((x, y + 78), (x + d, y - 130), w=6) + soft((x - 30, y), (x - 16, y + 50), (x, y + 78), (x + 16, y + 50), (x + 30, y), w=4) for x, y, d in ((-290, 570, 20), (280, 580, -10))) + folk(420, 1.0, (-220, 0.0, UP), (180, 0.0, OUT, None, True)) + put(man(.4, UP), -90, 306, 1.1, turn=-.6) + put(man(.4, UP), 0, 214, 1.1, turn=3.0) + put(crab(), 330, 470, .8) + put(tree(0, 0, 1.0), -370, 490, .5)
    # the sand going through, and a town at the bottom that has got used to it
    s += line((-6, 60), (-6, -470), w=5) + line((6, 60), (6, -470), w=5) + many(ringed(d, y, 5, 4, 6) for d, y in ((-22, -120), (20, -200), (-18, -300), (24, -380), (-26, -430))) + soft((-404, -760), (-260, -700), (-120, -570), (0, -470), (120, -570), (260, -700), (404, -760), w=9) + many(ringed(x, y, 5, 4, 6) for x, y in ((-60, -580), (0, -540), (70, -590), (-140, -660), (-20, -650), (100, -680), (180, -700), (-220, -740), (20, -740), (-90, -740)))
    s += many(box(x - w, y, x + w, t, 7) + many(box(x - w + 14, v, x - w + 34, v + 26, 4.4) + box(x + w - 34, v, x + w - 14, v + 26, 4.4) for v in range(t - 50, y + 20, -56)) + g for x, y, t, w, g in ((-330, -730, -420, 44, shape((-374, -420), (-330, -340), (-286, -420), w=7)), (-226, -680, -330, 46, soft((-272, -330), (-226, -260), (-180, -330), w=7) + line((-226, -276), (-226, -220), w=5)), (230, -686, -360, 46, shape((184, -360), (230, -260), (276, -360), w=7)), (334, -734, -440, 42, box(312, -440, 356, -400, 6)))) + put(man(0.0, UP), -100, -566, 1.2) + put(man(.3, HAUL), 110, -574, 1.2, flip=True) + soft((60, -520), (90, -500), (130, -510), w=6)
    # the man who turns it over, on his ladder, waiting; people with places to be; a wall of smaller ones
    s += line((620, -870), (580, 120), w=7) + line((690, -870), (650, 120), w=7) + many(line((620 - 40 * t, -870 + 990 * t), (690 - 40 * t, -870 + 990 * t), w=5) for t in np.linspace(.04, .97, 17)) + put(man(0.0, HAUL, "tall"), 620, 130, 2.0, flip=True) + ringed(730, 260, 34, 6, 12) + line((730, 260), (730, 282), w=5) + line((730, 260), (746, 260), w=5)
    small = lambda x, y, k, f: put(line((-60, 100), (60, 100), w=8) + line((-60, -100), (60, -100), w=8) + soft((-46, 100), (-44, 50), (-6, 0), (-44, -50), (-46, -100), w=7) + soft((46, 100), (44, 50), (6, 0), (44, -50), (46, -100), w=7) + soft((-46 + 30 * f, 30 + 40 * (1 - f)), (0, 40 * (1 - f)), (46 - 30 * f, 30 + 40 * (1 - f)), w=5) + soft((-44, -90 + 10 * f), (0, -90 + 60 * f), (44, -90 + 10 * f), w=5) + line((0, 0), (0, -80 + 50 * f), w=4), x, y, k)
    s += many(small(x, y, 1.0, f) for x, y, f in ((-820, 700, .2), (-660, 700, .5), (-820, 370, .8), (-660, 370, .1), (-820, 40, .6), (-660, 40, .9), (820, 700, .4), (680, 700, .7))) + many(line((-900, y), (-580, y), w=8) for y in (590, 260, -70)) + line((600, 590), (900, 590), w=8)
    s += folk(-870, 1.9, (-840, .5, OUT), (-700, .5, HAUL, "tall"), (820, .5, OUT, None, True)) + put(dog(), -580, -870, 1.6) + many(cloud(x, y, k) for x, y, k in ((-740, -330, 1.3), (840, -300, 1.1), (850, 400, 1.0)))
    s += line((-h, -896), (h, -896), w=8) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def upforthewedding():
    """The ship was her mother's idea. The crew were nobody's."""
    h = span(4) / 2; s = []
    # her: a small calm face a long way down, a neck, a wide dress
    s += soft((-110, -330), (-126, -430), (-80, -540), (0, -576), (80, -540), (126, -430), (110, -330), w=10) + many(soft((q * 22, -420), (q * 52, -404), (q * 84, -420), w=7) + many(line((q * (40 + 16 * i), -412), (q * (44 + 20 * i), -430), w=4) for i in range(3)) + soft((q * 20, -376), (q * 54, -358), (q * 90, -376), w=5) + ringed(q * 66, -476, 15, 5, 9) + ringed(q * 136, -490, 13, 5, 8) for q in (-1, 1)) + soft((-8, -416), (-14, -460), (10, -462), w=5) + soft((-30, -506), (0, -496), (30, -506), (0, -526), closed=True, w=6) + ringed(44, -508, 5, 5, 6)
    s += line((-40, -566), (-46, -640), w=9) + line((40, -566), (46, -640), w=9) + many(ringed(x, -640 - 24 * (1 - (x / 80) ** 2), 11, 5, 8) for x in range(-66, 70, 22)) + soft((-46, -640), (-190, -680), (-250, -780), w=10) + soft((46, -640), (190, -680), (250, -780), w=10) + soft((-190, -690), (-80, -760), (0, -740), (80, -760), (190, -690), w=8) + soft((-250, -780), (-420, -800), (-560, -870), w=10) + soft((250, -780), (420, -800), (560, -870), w=10) + many(soft((-480 + 80 * i, -838 + 20 * (2 * abs(i - 6) < 6)), (-440 + 80 * i, -870), (-400 + 80 * i, -838 + 20 * (2 * abs(i - 5) < 6)), w=5) for i in range(12)) + many(soft((q * 10, -800), (q * 60, -770), (q * 60, -830), (q * 10, -800), w=6) for q in (-1, 1))
    # the hair: a great swept hill of it, rolls at the sides, curls on her shoulders
    s += soft((-110, -330), (-250, -240), (-340, 0), (-370, 240), (-300, 420), (-160, 480), w=12) + soft((110, -330), (250, -240), (340, 0), (370, 240), (300, 420), (160, 480), w=12) + soft((-160, 480), (0, 440), (160, 480), w=8) + many(soft((x * .3, -330), (x * .9, -150), (x, 120), (x * .72, 420), w=5) for x in (-250, -130, 0, 130, 250))
    for q in (-1, 1): s += many(ringed(q * x, y, 54, 9, 16) + ringed(q * x, y, 30, 6, 12) + ringed(q * x, y, 10, 5, 7) for x, y in ((300, -250), (380, -110), (420, 50), (420, 210))) + many(soft((q * 150 + q * 24 * math.cos(1.6 * i), -340 - 26 * i), (q * 170 + q * 24 * math.cos(1.6 * i + 1), -350 - 26 * i), (q * 160 + q * 24 * math.cos(1.6 * i + 2), -362 - 26 * i), w=7) for i in range(11))
    # the ship on the top of it, in full sail, on waves made of hair
    s += many(soft((-300 + 86 * i, 470 - 20 * abs(i - 3)), (-262 + 86 * i, 530 - 20 * abs(i - 3)), (-214 + 86 * i, 470 - 20 * abs(i - 3)), w=8) for i in range(7)) + soft((-250, 610), (-220, 530), (-120, 494), (120, 494), (210, 540), (280, 620), w=10) + line((-250, 610), (-160, 590), (190, 590), (280, 620), w=8) + many(ringed(x, 548, 12, 5, 8) for x in range(-150, 170, 60)) + many(line((x, 590), (x, t), w=7) + many(soft((x - w, y), (x, y - 14), (x + w, y), (x + w + 10, y + 74), (x, y + 84), (x - w + 10, y + 74), closed=True, w=6) for y, w in g) + shape((x, t), (x + 50, t - 14), (x, t - 28), w=5) for x, t, g in ((-130, 850, ((620, 60), (720, 46))), (20, 930, ((620, 74), (724, 58), (822, 40))), (160, 840, ((620, 56), (718, 42))))) + line((280, 620), (380, 690), w=7) + line((380, 690), (160, 836), w=4) + many(put(man(0.0, UP), x, 594, .7) for x in (-190, -50, 90, 220))
    # what else is in there: a nest, a mouse with a ladder, a birdcage, a small door, roses, people doing the back
    s += soft((-220, 270), (-200, 220), (-130, 206), (-60, 230), (-50, 280), w=7) + many(line((-210 + 30 * i, 262), (-180 + 30 * i, 226), w=4.4) for i in range(5)) + many(put(bird(1.0, 0), x, 300, 1.0) for x in (-170, -100)) + soft((90, 60), (90, 160), (140, 200), (190, 160), (190, 60), (90, 60), w=8) + line((140, 60), (140, 196), w=5) + ringed(154, 120, 6, 5, 7) + put(mouse(), 140, 214, 1.1) + many(soft((-190 + d, -40), (-190 + 1.0 * d, 40), (-190, 90), w=5) for d in (-50, -20, 20, 50)) + line((-244, -40), (-136, -40), w=7) + ringed(-190, 104, 13, 5, 8) + put(bird(.9, 0), -190, -10, .8)
    rose = lambda x, y, k: put(ringed(0, 0, 44, 7, 14) + soft((-24, 6), (0, 26), (22, 4), (0, -14), (-10, 4), (6, 10), w=5) + many(soft((40 * math.cos(t), 40 * math.sin(t)), (74 * math.cos(t + .3), 74 * math.sin(t + .3)), (40 * math.cos(t + .8), 40 * math.sin(t + .8)), w=6) for t in np.arange(5) * TAU / 5), x, y, k)
    s += rose(60, 340, 1.0) + rose(190, 330, .8) + rose(-30, -200, 1.0) + rose(110, -190, .8) + rose(-150, -210, .8) + rose(40, -40, .7)
    for x, f, top in ((-640, False, 330), (650, True, 120)): s += line((x - 90, -870), (x - 30, top), w=7) + line((x + 90, -870), (x + 30, top), w=7) + many(line((x - 88 + 60 * t, -870 + (top + 870) * t), (x + 88 - 60 * t, -870 + (top + 870) * t), w=5) for t in np.linspace(.05, 1, 14)) + put(man(0.0, HAUL), x, top, 2.0, flip=f)
    s += line((-560, 460), (-470, 400), w=7) + shape((-470, 430), (-400, 420), (-430, 370), w=6) + many(ringed(x, y, 9, 4.6, 7) for x, y in ((-400, 330), (-430, 300), (520, 280), (490, 240), (540, 330))) + ringed(550, 260, 34, 7, 12)
    # the family, a cat, gulls who have been told
    s += folk(-870, 1.8, (-830, 0.0, UP, "tall"), (820, 0.0, OUT, None, True)) + put(cat(), 440, -870, 1.7) + many(gull(x, y, k) for x, y, k in ((-480, 780, 1.4), (480, 800, 1.2), (-700, 620, 1.1), (620, 600, 1.3))) + many(cloud(x, y, k) for x, y, k in ((-800, 800, 1.2), (780, 780, 1.4), (-820, 60, 1.0), (850, 300, 1.1)))
    s += line((-h, -870), (h, -870), w=9) + many(shape((x, -870), (x + 60, -905), (x, -940), (x - 60, -905), w=4) for x in range(-880, 940, 120)) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


FULLLENGTH = {"Lasttoleave": lasttoleave, "Doorwasopen": doorwasopen, "Nothingtowear": nothingtowear, "Lidwasloose": lidwasloose, "Shallibemother": shallibemother, "Wrongwayround": wrongwayround, "Nextplease": nextplease, "Airyinhere": airyinhere, "Onlysomuch": onlysomuch, "Upforthewedding": upforthewedding}
