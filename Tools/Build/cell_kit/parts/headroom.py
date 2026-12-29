"""Ten more tall pictures (see murals.py and fulllength.py), each one big thing from the floor of a cell to its roof: a cello with a player to every string, a
bottle that has just gone off, a heron on one leg, a mummy case being dusted, a seahorse with a rider, a piano coming down on a parachute, a zip with the daylight
behind it, a keyhole with somebody at it, a web with its table laid and a robot with its crew."""
from __future__ import annotations

import math

import numpy as np

from .bigpictures import HAUL, dog, sunny
from .crosssections import many, rays
from .excursions import OUT, UP, folk, tree
from .extralarge import boat
from .farafield import panes
from .friezes import TAU, bird, line, man, put, ringed, shape, soft, span
from .insides import owl, rabbit
from .murals import cloud, fish, tall
from .outsides import gull, star
from .premises import lamp
from .storeys import box, chair
from .whereabouts import cat, hen, mouse

SIDES = (-1, 1)


def ladder(x0, y0, x1, y1, n=11, w=70):
    """Two rails and n rungs."""
    return line((x0, y0), (x1, y1), w=7) + line((x0 + w, y0), (x1 + w, y1), w=7) + many(line((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t), (x0 + w + (x1 - x0) * t, y0 + (y1 - y0) * t), w=5) for t in np.linspace(.05, .95, n))


def around(n):
    return np.arange(n) * TAU / n


def ground(h, y=-870):
    return line((-h, y), (h, y), w=9) + line((-h, -940), (h, -940), w=6)


def note(x, y, k=1.0, two=False):
    o = ringed(-10, 0, 12, 6, 9, .75) + line((1, 2), (1, 58), w=5)
    return put(o + (ringed(34, 6, 12, 6, 9, .75) + line((45, 8), (45, 64), w=5) + line((1, 58), (45, 64), w=8) if two else soft((1, 58), (22, 44), (18, 26), w=5)), x, y, k)


def fourstrings():
    """They all stopped at the same moment, which had not happened before."""
    h = span(4) / 2; s = []
    # the body, its edge line, two f holes, the bridge, the tail, the spike
    for k, w in ((1.0, 12), (.92, 6)):
        s += many(soft((0, -230 + 370 * k), (q * 150 * k, -230 + 372 * k), (q * 262 * k, -230 + 300 * k), (q * 250 * k, -230 + 180 * k), (q * 176 * k, -230 + 90 * k), (q * 170 * k, -230), (q * 200 * k, -230 - 70 * k), (q * 330 * k, -230 - 180 * k), (q * 340 * k, -230 - 380 * k), (q * 210 * k, -230 - 510 * k), (0, -230 - 540 * k), w=w) for q in SIDES)
    s += many(soft((q * 104, -50), (q * 130, -60), (q * 122, -110), (q * 104, -190), (q * 124, -290), (q * 150, -330), (q * 166, -300), (q * 146, -280), w=8) + line((q * 96, -196), (q * 132, -186), w=5) for q in SIDES)
    s += shape((-78, -262), (78, -262), (62, -214), (-62, -214), w=8) + soft((-50, -262), (0, -236), (50, -262), w=5) + shape((-54, -440), (54, -440), (30, -700), (-30, -700), w=8) + line((0, -770), (0, -866), w=9)
    # the neck, the box, the pegs, the scroll
    s += line((-46, -30), (-30, 640), w=9) + line((46, -30), (30, 640), w=9) + line((-46, -30), (46, -30), w=8) + line((-34, 640), (34, 640), w=8) + line((-34, 640), (-26, 800), w=9) + line((34, 640), (26, 800), w=9)
    s += soft((-26, 800), (-70, 850), (-50, 920), (10, 930), (56, 890), (44, 840), (0, 834), (-14, 866), (8, 886), w=9) + many(line((q * 30, y), (q * 90, y + 8), w=7) + ringed(q * 112, y + 10, 22, 7, 10, .7) for q, y in ((-1, 680), (1, 716), (-1, 752), (1, 782)))
    s += many(line((x * 1.6, -440), (x, -214), (x * .62, 640), w=4.6) for x in (-30, -10, 10, 30))
    # four people at it: one plucks from a ladder, two haul the bow, one tightens a peg
    s += line((-700, -120), (700, -20), w=9) + line((-700, -146), (690, -46), w=5) + box(-740, -170, -690, -96, 8) + soft((690, -10), (740, 0), (730, -60), w=8) + many(line((-660 + 60 * i, -117 + 4.3 * i), (-660 + 60 * i, -143 + 4.3 * i), w=3.4) for i in range(6))
    s += line((-860, -300), (-520, -300), w=8) + many(line((x, -300), (x, -870), w=7) for x in (-840, -540)) + many(line((-840, y), (-540, y - 150), w=5) for y in (-340, -560)) + put(man(.4, HAUL), -770, -296, 2.1) + put(man(.2, HAUL), -650, -296, 2.1)
    s += line((520, -230), (860, -230), w=8) + many(line((x, -230), (x, -870), w=7) for x in (540, 840)) + many(line((540, y - 150), (840, y), w=5) for y in (-280, -500, -690)) + put(man(.5, HAUL), 800, -226, 2.1, flip=True) + put(dog(), 640, -226, 1.2, flip=True)
    s += ladder(-430, -870, -70, 330, 21) + put(man(.4, OUT), -190, 130, 1.9) + ladder(480, -160, 130, 660, 15) + put(man(.4, UP), 236, 560, 1.7, flip=True)
    # what it sounds like, who came, and somebody with a cushion on their head
    s += many(note(x, y, k, t) for x, y, k, t in ((-420, 560, 1.7, 0), (-620, 700, 1.5, 1), (-300, 820, 1.3, 1), (-790, 480, 1.3, 0), (460, 760, 1.6, 1), (660, 560, 1.5, 0), (800, 800, 1.4, 1), (-560, 330, 1.3, 1), (650, 300, 1.4, 0), (-830, 830, 1.2, 0)))
    s += many(put(chair(), x, -870, 1.0) + ringed(x - 4, -738, 16, 6, 9) + soft((x - 22, -780), (x - 18, -756), (x + 10, -756), (x + 14, -780), w=5) for x in (330, 410, 490)) + put(cat(), -700, -870, 2.0) + put(owl(), 700, -870, 1.6)
    return tall(s + ground(h), 4)


def popped():
    """To the ship, they said, and then nobody could find the ship."""
    h = span(4) / 2; s = []
    s += line((-200, -860), (-200, -190), w=12) + line((200, -860), (200, -190), w=12) + soft((-200, -860), (0, -890), (200, -860), w=10) + many(soft((q * 200, -190), (q * 180, -60), (q * 80, 60), (q * 70, 180), (q * 66, 300), w=12) for q in SIDES) + line((-84, 300), (84, 300), w=9) + line((-84, 340), (84, 340), w=9) + line((-84, 300), (-84, 340), w=8) + line((84, 300), (84, 340), w=8) + soft((-140, -860), (0, -760), (140, -860), w=6)
    s += many(soft((q * 72, 200), (q * 30, 140), (0, 170), w=6) for q in SIDES) + many(line((-72 + 24 * i, 290), (-66 + 22 * i, 196), w=4) for i in range(1, 6))
    # the label: a coat of arms with a goose; somebody pasting it
    s += box(-170, -640, 170, -290, 8) + box(-154, -624, 154, -306, 4.6) + soft((-70, -340), (-76, -440), (0, -510), (76, -440), (70, -340), (0, -330), (-70, -340), w=7) + put(hen(), 0, -450, 1.3) + many(line((-120, y), (120, y), w=5) for y in (-540, -566)) + star(-112, -400, 24) + star(112, -400, 24) + line((-90, -596), (90, -596), w=8)
    # the cork, well up, and who is on it; the wire cage still on
    s += shape((-70, 640), (70, 640), (54, 520), (-54, 520), w=10) + soft((-70, 640), (-96, 690), (-60, 740), (60, 740), (96, 690), (70, 640), w=10) + line((-80, 690), (80, 690), w=5) + many(line((x, 536), (x * 1.2, 630), w=4) for x in (-30, 0, 30)) + put(man(0.0, UP), -30, 742, 2.0) + put(man(0.2, UP), 36, 742, 1.8, flip=True) + soft((-70, 520), (-120, 470), (-90, 430), w=5) + soft((60, 520), (110, 480), (100, 420), w=5)
    # the froth: up and over and down both sides, with people going along in it
    for q in SIDES:
        s += soft((q * 40, 344), (q * 80, 520), (q * 230, 640), (q * 420, 640), (q * 560, 500), (q * 640, 280), (q * 670, 20), w=9) + soft((q * 78, 344), (q * 170, 460), (q * 320, 480), (q * 430, 380), (q * 480, 200), (q * 500, 0), w=9) + soft((q * 60, 344), (q * 130, 500), (q * 300, 560), (q * 490, 440), (q * 560, 240), (q * 590, 20), w=5)
        s += many(ringed(q * x, y, r, 6, 12) for x, y, r in ((520, -20, 40), (600, -40, 48), (680, 0, 36), (470, -70, 28), (560, -110, 36), (650, -130, 42), (720, -80, 26), (500, -170, 22), (610, -210, 30), (700, -220, 22), (560, -280, 18), (660, -310, 24), (520, -360, 14), (720, -390, 16), (610, -420, 20)))
        s += put(boat(), q * 360, 660, .9, flip=q < 0) + many(ringed(q * x, y, r, 5, 9) for x, y, r in ((200, 720, 16), (520, 700, 20), (640, 560, 18), (740, 380, 16), (240, 820, 12), (600, 820, 14), (780, 640, 14), (420, 880, 12), (800, 200, 14)))
        s += put(man(.4, UP), q * 610, 250, 1.6, flip=q < 0, turn=-q * .4)
        # glasses held up
        s += many(shape((x - 50, y + 130), (x + 50, y + 130), (x + 8, y + 40), (x - 8, y + 40), w=7) + line((x, y + 40), (x, y), w=6) + line((x - 34, y), (x + 34, y), w=7) + line((x - 34, y + 100), (x + 34, y + 100), w=4) + many(ringed(x + d, y + 80 + 10 * d % 14, 5, 4, 6) for d in (-10, 8)) for x, y in ((q * 420, -590), (q * 800, -560)))
        s += line((q * 420, -590), (q * 440, -650), w=7) + line((q * 800, -560), (q * 780, -650), w=7) + put(man(0.0, UP), q * 470, -868, 3.0, flip=q > 0) + put(man(0.0, UP), q * 730, -868, 3.0, flip=q < 0)
    s += ladder(-310, -870, -220, -500, 8, 60) + put(man(.4, HAUL), -262, -560, 1.4) + put(dog(), 600, -870, 1.4) + put(cat(), -600, -870, 1.4) + many(star(x, y, r) for x, y, r in ((-190, 890, 26), (190, 890, 26), (-840, 820, 28), (850, 800, 28), (-860, 20, 20), (860, -10, 20)))
    return tall(s + ground(h), 4)


def oneleg():
    """The other leg is in there somewhere. It is a matter of trust."""
    h = span(4) / 2; s = []
    # the bird: neck in an S, bill, crest, body, tail, one long leg with its knee, the foot
    s += soft((-40, 330), (-150, 420), (-170, 540), (-60, 620), (40, 690), (30, 790), (-60, 840), (-150, 820), (-170, 760), w=11) + soft((110, 330), (30, 420), (-70, 470), (-60, 530), (50, 580), (130, 670), (130, 790), (60, 880), (-60, 905), (-150, 870), w=11)
    s += line((-150, 870), (-520, 760), w=10) + line((-170, 760), (-520, 760), w=10) + line((-160, 806), (-470, 764), w=5) + ringed(-80, 852, 20, 7, 12) + ringed(-84, 852, 7, 6, 7) + soft((40, 880), (170, 900), (330, 830), w=7) + soft((70, 868), (190, 860), (310, 770), w=7) + soft((-120, 880), (-40, 868), (60, 880), w=6)
    s += soft((-40, 330), (-150, 250), (-150, 110), (-30, 0), (180, -30), (380, 20), (560, -90), w=11) + soft((110, 330), (300, 310), (440, 200), (560, -90), w=11) + soft((-90, 250), (60, 290), (260, 230), (430, 60), w=7) + many(soft((-60 + 90 * i, 210 - 14 * i), (-10 + 90 * i, 130 - 14 * i), (80 + 90 * i, 100 - 22 * i), w=6) for i in range(4)) + many(soft((-90 + 80 * i, 120 - 10 * i), (-40 + 80 * i, 50 - 8 * i), (50 + 80 * i, 36 - 10 * i), w=6) for i in range(5)) + many(soft((-30 + 30 * i, 330 - 6 * i), (-60 + 34 * i, 250), (-40 + 34 * i, 190), w=5) for i in range(3))
    s += line((80, -20), (100, -400), w=9) + line((130, -24), (136, -400), w=9) + ringed(118, -422, 32, 8, 12) + line((104, -450), (100, -780), w=9) + line((134, -450), (130, -780), w=9) + many(line((117, -780), p, w=8) for p in ((-40, -840), (60, -860), (230, -840))) + soft((170, -26), (230, -90), (180, -130), w=8)
    # it is being used: a nest on its back, a ladder, somebody's washing, a boat tied to the leg
    s += soft((250, 300), (270, 350), (430, 350), (450, 240), w=7) + many(line((250 + 24 * i, 310 - 6 * i), (280 + 24 * i, 346), w=4) for i in range(7)) + many(put(bird(1.0, i % 2), 300 + 60 * i, 356, 1.3) for i in range(3)) + put(man(.2, UP), 180, 318, 1.6, flip=True)
    s += soft((134, -200), (330, -260), (560, -200), w=5) + line((560, -870), (560, -160), w=8) + many(put(shape((-34, 0), (34, 0), (30, -90), (-30, -90), w=6), x, y) for x, y in ((230, -236), (330, -254))) + put(shape((-40, 0), (40, 0), (34, -90), (6, -90), (0, -30), (-6, -90), (-34, -90), w=6), 440, -240)
    s += soft((98, -640), (-60, -690), (-230, -716), w=5) + put(boat(1.0), -340, -720, 1.6) + put(man(0.0, OUT), -400, -690, 1.4, flip=True) + line((-440, -630), (-600, -540), w=6) + line((-600, -540), (-610, -780), w=4)
    # the pool, the fish having a meeting, reeds, frogs, other herons a long way off
    s += many(soft((-h, y), (-h * .5, y + 14), (0, y - 6), (h * .5, y + 14), (h, y), w=6) for y in (-760, )) + many(put(fish(), x, y, k, flip=f) for x, y, k, f in ((-160, -830, 1.4, 0), (-330, -850, 1.3, 1), (330, -830, 1.4, 1), (480, -850, 1.2, 0), (-560, -840, 1.4, 0)))
    for x, d in ((-880, 0), (-800, 60), (-720, -30), (690, 40), (770, -20), (850, 80)): s += soft((x, -890), (x - 10, -500 + d), (x + 14, -140 + d), w=6) + soft((x - 2, -60 + d), (x - 16, -10 + d), (x + 2, 90 + d), (x + 24, 10 + d), (x + 14, -140 + d), (x - 2, -60 + d), w=7) + soft((x, -640), (x + 50, -480), (x + 90, -440), w=6)
    s += many(put(soft((-40, 0), (-50, 30), (-10, 60), (34, 56), (50, 20), (30, 0), closed=True, w=6) + ringed(24, 62, 12, 5, 8) + soft((-40, 6), (-70, 20), (-60, -4), w=5) + ringed(56, 24, 20, 4.6, 9), x, y, k, flip=f) for x, y, k, f in ((-660, -752, 1.3, 0), (680, -752, 1.4, 1)))
    s += sunny(-640, 480, 90) + many(cloud(x, y, k) for x, y, k in ((-480, 270, 1.2), (640, 760, 1.4), (-780, 780, 1.1), (740, 430, 1.2))) + many(gull(x, y, k) for x, y, k in ((-330, 60, 1.1), (-560, 110, 1.3), (520, 560, 1.2), (-800, 250, 1.0)))
    return tall(s + ground(h, -900), 4)


def nolongertired():
    """He has asked twice what century it is and they have both times said Tuesday."""
    h = span(4) / 2; s = []
    # the case, its lid with a face, standing open
    for k, w in ((1.0, 12), (.88, 6)): s += many(soft((0, 800 * k), (q * 130 * k, 780 * k), (q * 170 * k, 660 * k), (q * 150 * k, 540 * k), (q * 270 * k, 450 * k), (q * 290 * k, 260 * k), (q * 220 * k, -200 * k), (q * 150 * k, -640 * k), (q * 170 * k, -780 * k), (0, -800 * k), w=w) for q in SIDES)
    x0 = 560; s += many(put(many(soft((0, 800), (q * 120, 780), (q * 156, 660), (q * 140, 540), (q * 236, 450), (q * 250, 260), (q * 190, -200), (q * 130, -640), (q * 146, -780), (0, -800), w=11) for q in SIDES), x0, 0, k) for k in (1.0,))
    s += many(soft((x0 + q * 96, 730), (x0 + q * 104, 620), (x0 + q * 90, 470), (x0 + q * 40, 450), (x0 + q * 60, 570), w=8) + many(line((x0 + q * (62 + 2 * i), 700 - 50 * i), (x0 + q * 100, 706 - 50 * i), w=5) for i in range(5)) + soft((x0 + q * 14, 660), (x0 + q * 32, 674), (x0 + q * 54, 658), (x0 + q * 32, 650), (x0 + q * 14, 660), w=5) + line((x0 + q * 54, 658), (x0 + q * 70, 652), w=4) + soft((x0 + q * 190, 360), (x0 + q * 80, 260), (x0 - q * 30, 330), w=9) for q in SIDES)
    s += soft((x0 - 60, 730), (x0 - 66, 620), (x0, 550), (x0 + 66, 620), (x0 + 60, 730), w=7) + line((x0, 640), (x0, 606), w=5) + soft((x0 - 20, 588), (x0, 580), (x0 + 20, 588), w=5) + line((x0 - 14, 550), (x0 - 10, 480), (x0 + 10, 480), (x0 + 14, 550), w=6) + soft((x0 - 60, 730), (x0, 760), (x0 + 60, 730), w=7) + soft((x0, 760), (x0 + 10, 820), (x0 - 16, 850), w=6)
    s += many(soft((x0 - w_, y), (x0, y - 12), (x0 + w_, y), w=6) for y, w_ in ((200, 236), (90, 220), (-30, 204), (-150, 184), (-270, 168), (-390, 154), (-510, 140), (-630, 126))) + many(put(g, x0, y, k) for g, y, k in ((soft((-60, 0), (0, 40), (60, 0), (0, -20), (-60, 0), w=6) + ringed(0, 10, 16, 6, 9), 120, 1.4), (bird(1.0, 1), 20, 1.6), (cat(), -138, .9), (line((-60, 0), (60, 0), w=6) + soft((0, 0), (-34, 40), (0, 70), (34, 40), (0, 0), w=6) + line((0, 0), (0, -40), w=6), -210, .9), (fish(), -330, 1.5), (soft((-60, 0), (-30, 20), (0, 0), (30, -20), (60, 0), (80, 20), w=8), -450, 1.0), (star(0, 0, 40), -570, 1.0)))
    # him: bandaged, yawning, an arm out, a length of it loose
    s += soft((-60, 640), (-74, 560), (-40, 490), (40, 490), (74, 560), (60, 640), (0, 680), closed=True, w=9) + many(soft((-70 + 6 * (i % 2), 520 + 40 * i), (0, 506 + 40 * i), (70 - 6 * (i % 2), 526 + 40 * i), w=5) for i in range(4)) + many(ringed(q * 26, 602, 13, 6, 9) for q in SIDES) + ringed(0, 546, 22, 7, 11, 1.2)
    s += many(soft((q * 40, 480), (q * 150, 440), (q * 160, 300), (q * 130, 40), (q * 96, -200), w=9) + line((q * 96, -200), (q * 84, -640), w=9) + line((q * 10, -220), (q * 14, -640), w=8) + soft((q * 14, -640), (q * 10, -690), (q * 110, -690), (q * 84, -640), w=8) for q in SIDES) + many(soft((-150 + 5 * i, 400 - 70 * i), (0, 370 - 70 * i + 30 * (-1) ** i), (150 - 5 * i, 410 - 70 * i), w=5) for i in range(9)) + many(line((q * 90, -260 - 60 * i), (q * 14, -290 - 60 * i + 20 * (i % 2)), w=5) for q in SIDES for i in range(6))
    s += soft((-150, 420), (-330, 480), (-440, 640), w=9) + soft((-150, 330), (-370, 400), (-500, 620), w=9) + many(line((-440 - 20 * i, 640 - 6 * i), (-450 - 26 * i, 700 - 6 * i), w=6) for i in range(4)) + many(line((-200 - 60 * i, 436 + 26 * i + 14 * i * i / 4), (-220 - 60 * i, 350 + 20 * i + 12 * i * i / 4), w=5) for i in range(4)) + soft((-370, 420), (-420, 260), (-330, 140), (-430, 0), (-370, -160), (-460, -300), w=7) + soft((-390, 420), (-444, 260), (-356, 140), (-456, 0), (-396, -160), (-484, -300), w=7)
    # two people with dusters on a scaffold, jars with heads for lids, a cat who is owed something, a wall of small signs
    s += line((-860, -310), (-400, -310), w=9) + many(line((x, -310), (x, -870), w=8) for x in (-840, -420)) + many(line((-840, y), (-420, y - 200), w=5) + line((-420, y), (-840, y - 200), w=5) for y in (-340, -600)) + put(man(.2, UP), -560, -306, 2.3) + put(man(.4, HAUL), -730, -306, 2.3) + soft((-520, -140), (-500, -100), (-460, -110), (-480, -150), w=6)
    s += many(soft((x - 44, -866), (x - 56, -780), (x - 36, -720), (x + 36, -720), (x + 56, -780), (x + 44, -866), w=8) + line((x - 48, -800), (x + 48, -800), w=5) + g for x, g in ((-740, put(owl(), -740, -720, .8)), (-620, put(cat(), -620, -720, .9)), (-500, put(dog(), -500, -720, .7)), (290, put(rabbit(), 290, -720, .9)))) + put(cat(), -290, -868, 2.4) + put(man(.2, HAUL), 830, -868, 2.0, flip=True)
    signs = (lambda x, y: put(bird(1.0, 0), x, y, 1.2), lambda x, y: ringed(x, y + 10, 26, 6, 11) + ringed(x, y + 10, 8, 5, 7), lambda x, y: many(soft((x - 40, y + d), (x - 14, y + 14 + d), (x + 14, y + d), (x + 40, y + 14 + d), w=5) for d in (-10, 14)), lambda x, y: put(fish(), x, y + 6, .9), lambda x, y: box(x - 30, y - 16, x + 30, y + 30, 6) + line((x, y - 16), (x, y + 30), w=5), lambda x, y: soft((x - 34, y - 14), (x - 10, y + 40), (x + 20, y + 30), (x + 34, y - 14), w=6) + line((x - 34, y - 14), (x + 34, y - 14), w=6))
    s += many(signs[(3 * i + j) % 6](-800 + 120 * i, 240 + 110 * j) for i in range(3) for j in range(6)) + many(line((-870 + 120 * i, 190), (-870 + 120 * i, 880), w=5) for i in range(4)) + many(signs[(2 * j + 1) % 6](880, -480 + 130 * j) for j in range(10)) + lamp(-350, 860, 60)
    return tall(s + ground(h), 4)


def holdthereins():
    """Second in the Derby. The first was a sofa, and there is an inquiry."""
    h = span(4) / 2; s = []
    # the seahorse, facing left: crest, snout, neck, belly in plates, a tail wound up on itself
    back = [(60, 840), (170, 780), (200, 660), (180, 540), (260, 400), (330, 220), (320, 20), (230, -160), (130, -300), (90, -440), (130, -580), (110, -700), (0, -760), (-110, -720), (-140, -620), (-80, -550), (0, -570), (10, -630)]
    front = [(-60, 800), (-120, 740), (-110, 700), (-360, 640), (-390, 590), (-350, 560), (-130, 590), (-20, 560), (20, 480), (-60, 380), (-130, 220), (-120, 40), (-40, -130), (10, -290), (0, -430), (40, -560), (40, -640), (0, -690), (-60, -670), (-80, -620)]
    s += soft(*back, w=12) + soft(*front, w=12) + soft((60, 840), (0, 860), (-60, 800), w=10) + many(shape((-40 + 40 * i, 838 - 4 * i * i), (-30 + 46 * i, 920 - 14 * i), (0 + 40 * i, 846 - 8 * i * i), w=7) for i in range(4)) + ringed(-40, 716, 42, 9, 16) + ringed(-46, 716, 16, 7, 9) + soft((-380, 600), (-300, 606), (-220, 616), w=5) + soft((60, 690), (100, 650), (80, 590), w=7)
    P = [(26, 470, 214, 470), (-36, 400, 256, 400), (-92, 310, 296, 310), (-128, 210, 326, 210), (-134, 110, 332, 110), (-116, 20, 318, 20), (-80, -60, 286, -70), (-36, -140, 240, -146), (-4, -220, 186, -226), (8, -300, 130, -300), (4, -370, 104, -370), (2, -440, 92, -440), (20, -510, 106, -520), (40, -580, 128, -590), (38, -650, 122, -672), (4, -690, 40, -746), (-50, -670, -80, -740), (-78, -620, -140, -630)]
    s += many(soft((a, b), ((a + c) / 2, (b + d) / 2 - 16), (c, d), w=6) + line((c, d), (c + 34, d + 12), w=6) for a, b, c, d in P[6:14]) + many(soft((a, b), (a + 34, b - 10), (a + 62, b - 14), w=6) + line((c, d), (c + 34, d + 12), w=6) for a, b, c, d in P[:6]) + many(line((a, b), (c, d), w=5) for a, b, c, d in P[14:])
    s += soft((250, 330), (420, 380), (500, 270), (470, 120), (330, 110), w=9) + many(line((300, 220), (470 + 20 * math.cos(a), 240 + 130 * math.sin(a)), w=5) for a in np.linspace(-1.2, 1.2, 6))
    # the rider, in silks, a number on, a saddle, reins; the bird who is the trainer
    s += soft((60, 250), (120, 210), (250, 220), (310, 280), w=9) + soft((160, 230), (90, 120), (80, 20), w=9) + soft((80, 20), (30, 10), (36, 40), w=8) + soft((190, 260), (120, 350), (90, 460), w=10) + soft((250, 260), (230, 380), (170, 470), w=10) + ringed(120, 520, 46, 9, 14) + soft((64, 530), (120, 600), (172, 530), w=9) + line((64, 530), (20, 520), w=8) + soft((110, 430), (0, 420), (-60, 470), w=9) + soft((-60, 470), (-160, 520), (-240, 570), w=6) + soft((-60, 470), (-140, 480), (-250, 560), w=5) + line((180, 380), (140, 330), w=6)
    # the course: posts with flags, a crowd of fish in hats, a diver with a watch, a sofa just ahead
    s += many(line((x, -860), (x, y), w=7) + shape((x, y), (x + 90, y - 34), (x, y - 70), w=7) for x, y in ((-820, -330), (-430, -420), (420, -440), (770, -330))) + soft((-820, -440), (-620, -520), (-430, -520), w=5) + soft((420, -540), (600, -580), (770, -440), w=5)
    for x, y, k, f, t in ((-700, 120, 2.0, 0, 1), (-820, -60, 1.8, 0, 0), (-600, -60, 1.7, 0, 2), (640, 420, 2.0, 1, 1), (790, 240, 1.8, 1, 0), (640, 40, 1.9, 1, 2), (820, -60, 1.6, 1, 1)): s += put(fish() + (box(-6, 14, 26, 44, 4) + line((-16, 14), (36, 14), w=4) if t == 1 else soft((-14, 16), (8, 38), (32, 14), w=4) + ringed(10, 40, 5, 3.4, 6) if t == 0 else soft((-6, -16), (-16, -34), (4, -30), w=4)), x, y, k, flip=bool(f))
    s += put(soft((-150, 0), (-180, 60), (-130, 90), (-110, 40), (110, 40), (130, 90), (180, 60), (150, 0), closed=True, w=9) + soft((-120, 84), (-100, 150), (100, 150), (120, 84), w=9) + line((0, 42), (0, 148), w=5) + line((-120, 0), (-126, -30), w=7) + line((120, 0), (126, -30), w=7), -650, 420, 1.0, turn=.2) + many(ringed(-440 + 30 * i, 420 - 26 * i, 9 + 3 * (i % 2), 5, 8) for i in range(4))
    s += put(man(0.0, OUT), 600, -868, 2.6, flip=True) + ringed(602, -704, 34, 7, 14) + ringed(500, -752, 20, 6, 10) + soft((640, -700), (740, -600), (900, -520), (920, -200), (926, 300), (920, 900), w=5)
    s += many(soft((x, -868), (x - 30, -780), (x + 24, -700), (x - 10, -620), w=6) + soft((x + 24, -868), (x + 10, -790), (x + 50, -730), w=6) for x in (-640, -300, 330, 860)) + many(ringed(x, y, r, 5, 9) for x, y, r in ((-420, 700, 14), (-450, 760, 20), (-410, 830, 12), (-470, 880, 16), (560, 700, 14), (600, 780, 20), (560, 860, 12))) + many(star(x, -838, 28) for x in (-520, 240)) + many(soft((-h, y), (-h * .5, y + 24), (0, y), (h * .5, y + 24), (h, y), w=6) for y in (960, ))
    return tall(s + ground(h), 4)


def mindbelow():
    """The removal men said it would be down in no time, and to be fair to them."""
    h = span(4) / 2; s = []
    n = 9; e = np.linspace(-1, 1, n)
    s += soft((-700, 380), (-660, 640), (-420, 850), (0, 920), (420, 850), (660, 640), (700, 380), w=12) + many(soft((0, 920), (560 * c, 760), (700 * c, 380), w=6) for c in e[1:-1]) + many(soft((700 * a, 380), (350 * (a + b), 430), (700 * b, 380), w=9) for a, b in zip(e, e[1:]))
    s += many(put(g, 700 * (e[i] + e[i + 1]) / 2 * .86, 610 - 70 * abs(e[i] + e[i + 1]), 1.0) for i, g in enumerate((star(0, 0, 40), ringed(0, 0, 34, 7, 12), star(0, 0, 46), ringed(0, 0, 40, 7, 12), star(0, 60, 46), ringed(0, 0, 40, 7, 12), star(0, 0, 46), ringed(0, 0, 34, 7, 12))))
    s += many(line((700 * c, 380), (190 * c, -10), w=4.6) for c in e)
    # the piano, its player who has decided to carry on, a vase that has not
    s += soft((-300, -190), (-300, -60), (-180, -40), (-60, -60), (80, -20), (240, -20), (300, -90), (300, -190), closed=True, w=11) + line((-300, -130), (300, -130), w=7) + soft((-150, -44), (60, 180), (290, 120), (250, -20), w=9) + line((60, -24), (110, 130), w=6) + many(line((x, -150 - 40), (x + q * 14, -350), w=9) + ringed(x + q * 16, -366, 15, 6, 9) for x, q in ((-240, -1), (60, 0), (250, 1))) + line((-40, -190), (-50, -290), (10, -290), w=6) + box(-330, -160, -240, -128, 7) + many(line((-330 + 11 * i, -132), (-330 + 11 * i, -156), w=3.4) for i in range(1, 8))
    s += line((-460, -240), (-380, -240), w=9) + line((-450, -240), (-464, -350), w=7) + line((-390, -240), (-376, -350), w=7) + soft((-440, -230), (-456, -120), (-420, -40), w=10) + soft((-400, -230), (-390, -130), (-420, -40), w=10) + ringed(-416, 6, 34, 8, 13) + soft((-440, 34), (-470, 80), (-420, 60), (-390, 90), (-392, 34), w=6) + soft((-410, -90), (-360, -120), (-316, -110), w=8) + soft((-400, -236), (-340, -260), (-336, -350), w=9) + line((-336, -350), (-300, -354), w=8) + soft((-438, -160), (-520, -250), (-500, -340), w=6)
    s += many(note(x, y, k, t) for x, y, k, t in ((-600, 130, 1.4, 1), (-700, -40, 1.2, 0), (-540, 280, 1.1, 0), (440, 60, 1.3, 1), (560, 200, 1.2, 0), (640, -20, 1.4, 1))) + put(soft((-24, 0), (-40, 40), (-14, 70), (-20, 90), (20, 90), (14, 70), (40, 40), (24, 0), closed=True, w=6) + many(line((0, 90), (d, 140), w=4) + ringed(d, 150, 10, 4.6, 7) for d in (-26, 0, 26)), 440, -260, 1.0, turn=2.2)
    # below: a street, everybody moving, one with an umbrella, one with a cushion, a man with a clipboard
    for x, w, t, k in ((-900, 200, -480, 0), (-690, 170, -560, 1), (700, 200, -500, 1), (520, 170, -590, 0)): s += box(x, -870, x + w, t, 8) + (shape((x - 16, t), (x + w / 2, t + 110), (x + w + 16, t), w=8) if k else line((x - 14, t + 16), (x + w + 14, t + 16), w=8) + box(x + 20, t + 16, x + 54, t + 80, 6)) + many(panes(x + 26 + j * (w - 90), t - 90 - 110 * i, x + 64 + j * (w - 90), t - 30 - 110 * i, 2, 2, 5) for i in range(2) for j in range(2)) + box(x + w / 2 - 24, -870, x + w / 2 + 24, -780, 6)
    s += folk(-868, 1.9, (-430, .6, UP, None, True), (-330, .5, OUT, "tall", True), (330, .6, UP), (430, .5, HAUL)) + put(man(0.0, UP), -10, -868, 2.4) + soft((-130, -660), (-60, -600), (20, -580), (100, -600), (170, -660), w=8) + many(soft((-130 + 60 * i, -660), (-100 + 60 * i, -640), (-70 + 60 * i, -660), w=5) for i in range(5)) + line((40, -690), (22, -580), w=5) + put(dog(), 200, -868, 1.5) + many(line((x, -430), (x, -530), w=4.6) for x in (-160, -60, 60, 170))
    s += many(cloud(x, y, k) for x, y, k in ((-800, 800, 1.2), (800, 820, 1.2), (-830, 260, 1.1), (840, 260, 1.1), (760, -280, 1.0), (-780, -260, 1.0))) + many(put(bird(1.4, 1), x, y, 1.3, flip=f) for x, y, f in ((-560, -430, 0), (560, -420, 1), (820, 560, 1), (-840, 560, 0)))
    return tall(s + ground(h), 4)


def comesundone():
    """It was always there. Somebody had to find the end of it."""
    h = span(4) / 2; s = []
    # the opening: two edges that part toward the roof, teeth on both, the slider with its pull
    W = lambda y: 480 * max((y + 330) / 1230, 0) ** .8
    ys = np.linspace(-330, 900, 30)
    for q in SIDES:
        s += line(*((q * W(y), y) for y in ys), w=11) + line(*((q * (W(y) + 56), y) for y in ys), w=6) + many(shape((q * W(y), y - 9), (q * W(y) - q * 30, y - 9), (q * W(y) - q * 30, y + 9), (q * W(y), y + 9), w=5) for y in ys[2:]) + many(line((q * (W(y) + 70), y), (q * (W(y) + 84), y + 14), w=4) for y in ys[::2])
        s += line((q * 56, -330), (q * 56, -900), w=6)
    s += many(shape((-24 + 8 * (i % 2), -470 - 22 * i), (16 + 8 * (i % 2), -470 - 22 * i), (16 + 8 * (i % 2), -456 - 22 * i), (-24 + 8 * (i % 2), -456 - 22 * i), w=4.6) for i in range(19)) + soft((-70, -330), (-84, -400), (-40, -460), (40, -460), (84, -400), (70, -330), (0, -300), closed=True, w=11) + box(-22, -420, 22, -340, 7)
    s += soft((-30, -410), (-50, -520), (-40, -640), (0, -670), (40, -640), (50, -520), (30, -410), w=10) + ringed(0, -620, 20, 6, 10) + line((-14, -640), (-150, -780), w=6)
    # five people hauling on it
    s += line((-150, -780), (-760, -800), w=6) + many(put(man(.5, HAUL), -230 - 130 * i, -868, 1.7) for i in range(4)) + put(dog(), -790, -868, 1.2) + put(man(0.0, UP), 210, -868, 2.0, flip=True) + put(cat(), 330, -868, 1.7)
    # what is behind: morning, with a hill, a house, cows and a kite
    s += sunny(-60, 640, 74) + soft((-270, 270), (-100, 330), (60, 280), (290, 330), w=8) + soft((-180, 90), (0, 190), (190, 110), w=8) + box(20, 300, 120, 390, 7) + shape((8, 390), (70, 450), (132, 390), w=7) + panes(34, 330, 64, 364, 2, 2, 4) + box(82, 300, 106, 350, 5) + tree(-120, 316, .8) + tree(190, 306, .7) + put(bird(1.3, 1), 190, 640, 1.2) + put(bird(1.3, 0), 240, 720, 1.0) + cloud(180, 800, .9) + cloud(-250, 790, .9) + put(rabbit(), 0, 176, .9) + put(man(.4, UP), -70, 150, .9) + soft((-46, 214), (-120, 420), (-190, 500), w=3.6) + shape((-190, 500), (-160, 540), (-190, 600), (-220, 540), w=6) + soft((-60, 60), (0, 0), (-20, -100), (10, -200), w=6) + soft((50, 60), (30, 0), (14, -100), (10, -200), w=6)
    # and in front: the night, sewn on, with a patch and a label with washing instructions
    s += many(star(x, y, r) for x, y, r in ((-800, 820, 34), (-660, 620, 26), (-850, 440, 28), (-560, 400, 22), (-720, 200, 30), (-460, 60, 24), (-860, -30, 24), (-340, -150, 26), (800, 780, 30), (640, 500, 26), (560, 270, 24), (440, -40, 26), (860, 300, 22), (320, -240, 22), (700, 40, 28)))
    s += many(soft(*((780 + r * math.cos(t), 560 + r * math.sin(t)) for t in np.linspace(a, b, 9)), w=8) for r, a, b in ((96, .8, 5.4), )) + soft((847, 629), (770, 600), (770, 520), (841, 486), w=8)
    s += box(-800, -420, -520, -180, 8) + many(line((-800 + 40 * i, -432), (-800 + 40 * i, -408), w=4) + line((-800 + 40 * i, -192), (-800 + 40 * i, -168), w=4) for i in range(8)) + many(line((x - 12, -400 + 40 * i), (x + 12, -400 + 40 * i), w=4) for x in (-800, -520) for i in range(6)) + many(ringed(-740 + 80 * i, -240 - 100 * j, 20, 5, 9) for i in range(3) for j in range(2)) + soft((-560, -168), (-500, -60), (-420, -90), w=4) + line((-420, -90), (-360, -60), w=7) + put(man(0.0, UP), -480, -170, 1.4)
    s += box(480, -640, 860, -300, 9) + many(line((520 + 60 * i, -290), (500 + 60 * i, -260), w=4) for i in range(6)) + soft((520, -430), (530, -490), (630, -490), (640, -430), w=7) + soft((520, -430), (550, -414), (580, -430), (610, -414), (640, -430), w=5) + line((520, -400), (640, -500), w=6) + ringed(740, -460, 44, 7, 14) + line((690, -510), (790, -410), w=6) + line((690, -410), (790, -510), w=6) + shape((540, -600), (560, -550), (620, -550), (640, -600), w=7) + many(line((700, -560 - 26 * i), (820 - 30 * i, -560 - 26 * i), w=5) for i in range(3))
    return tall(s + ground(h), 4)


def somebodythere():
    """It has been looking since a quarter past. So have you."""
    h = span(4) / 2; s = []
    # the plate, its screws and scrolls, the hole, the eye
    s += soft((0, 900), (200, 860), (330, 900), (400, 760), (360, 500), (400, 200), (360, -100), (400, -420), (330, -560), (200, -520), (0, -580), (-200, -520), (-330, -560), (-400, -420), (-360, -100), (-400, 200), (-360, 500), (-400, 760), (-330, 900), (-200, 860), closed=True, w=12) + many(ringed(q * 300, y, 34, 8, 12) + line((q * 300 - 20, y - 12), (q * 300 + 20, y + 12), w=6) for q in SIDES for y in (780, -440))
    s += many(soft((q * 60, 790), (q * 150, 800), (q * 190, 740), (q * 150, 700), (q * 120, 730), w=7) + soft((q * 60, -460), (q * 150, -470), (q * 190, -410), (q * 150, -370), (q * 120, -400), w=7) + soft((q * 300, 640), (q * 330, 500), (q * 290, 400), (q * 320, 260), (q * 290, 140), (q * 320, 0), (q * 290, -140), (q * 310, -290), w=6) + many(soft((q * 306, 560 - 170 * i), (q * 262, 580 - 170 * i), (q * 268, 530 - 170 * i), (q * 306, 520 - 170 * i), w=5) for i in range(5)) for q in SIDES)
    t = np.linspace(-.95, math.pi + .95, 20); s += line(*((230 * math.cos(a), 380 + 230 * math.sin(a)) for a in t), w=12) + many(line((q * 134, 194), (q * 190, -300), w=12) for q in SIDES) + line((-190, -300), (190, -300), w=12)
    s += soft((-200, 370), (-100, 470), (0, 500), (100, 470), (200, 370), w=9) + soft((-200, 370), (-100, 300), (0, 280), (100, 300), (200, 370), w=9) + ringed(0, 388, 92, 9, 24) + ringed(0, 388, 42, 9, 16) + ringed(18, 412, 13, 5, 8) + rays(0, 388, 50, 84, 18, 4) + many(line((180 * c, 388 + 116 * math.sqrt(1 - .8 * c * c)), (216 * c, 420 + 140 * math.sqrt(1 - .8 * c * c)), w=6) for c in np.linspace(-.85, .85, 9)) + soft((-180, 490), (0, 580), (180, 490), w=8)
    s += soft((-60, 230), (-90, 60), (-110, -60), (-60, -110), (0, -90), (60, -110), (110, -60), (90, 60), (60, 230), w=8) + many(ringed(q * 54, -76, 17, 6, 9, .7) for q in SIDES) + soft((-110, -200), (0, -230), (110, -200), w=8) + soft((-110, -200), (0, -170), (110, -200), w=8)
    # the key, on its string, and people getting it up there
    s += put(ringed(0, 150, 70, 11, 18) + ringed(0, 150, 38, 7, 13) + many(ringed(q * 90, 150, 24, 7, 10) for q in SIDES) + ringed(0, 244, 24, 7, 10) + line((-15, 80), (-15, -230), w=9) + line((15, 80), (15, -230), w=9) + line((-15, -230), (15, -230), w=8) + line((-24, 60), (24, 60), w=8) + shape((15, -210), (84, -210), (84, -180), (54, -180), (54, -150), (84, -150), (84, -110), (15, -110), w=8), 650, 120, 1.0, turn=-.15) + soft((690, 384), (640, 640), (700, 940), w=5) + ladder(560, -870, 640, -130, 15) + put(man(.4, UP), 650, -330, 1.8) + put(man(.2, HAUL), 830, -868, 2.0, flip=True)
    # everybody else in the queue to look back, one on a box, one with a sign; a mouse at a much smaller door
    s += folk(-868, 2.0, (-440, 0.0, UP), (-560, .2), (-680, .2, None, "tall"), (-800, .1)) + box(-240, -870, -120, -780, 8) + box(-220, -780, -140, -700, 7) + put(man(0.0, UP), -180, -698, 1.7) + put(cat(), 200, -868, 2.0) + soft((380, -868), (380, -780), (430, -750), (480, -780), (480, -868), w=8) + put(mouse(), 420, -868, 1.4) + ringed(466, -816, 5, 4, 6)
    s += box(-880, -120, -500, 780, 8) + box(-840, -80, -540, 300, 7) + box(-840, 350, -540, 740, 7) + box(-810, -50, -570, 270, 4.6) + box(-810, 380, -570, 710, 4.6) + put(tree(0, 0, 1.4), -690, 400) + put(owl(), -690, -30, 2.2) + line((-900, -200), (-480, -200), w=9) + many(line((-880 + 100 * i, -560), (-880 + 100 * i, -230), w=6) for i in range(5)) + line((-900, -230), (-480, -230), w=6) + line((-900, -560), (-480, -560), w=8) + box(780, 480, 920, 700, 7) + ringed(850, 590, 44, 6, 13) + line((850, 590), (850, 622), w=5) + line((850, 590), (872, 580), w=5)
    s += many(line((x, -900), (x + 80, -900), w=4) for x in range(-900, 900, 160))
    return tall(s + ground(h), 4)


def guestsfordinner():
    """Do come in. Everybody says it is hard to get away."""
    h = span(4) / 2; s = []; c = (0, 200)
    A = np.linspace(0, TAU, 14, endpoint=False) + .1; R = lambda a: min(690 / max(abs(math.sin(a)), .1), 860 / max(abs(math.cos(a)), .1), 860)
    clear = lambda a: 150 if math.sin(a) < .2 else 230 + 160 * math.sin(a) ** 2                                 # she is in front of it
    down = lambda a: min(R(a), 430 / max(-math.sin(a), .1))                                                    # and so is the table
    s += many(line((clear(a) * math.cos(a), 200 + clear(a) * math.sin(a)), (down(a) * math.cos(a), 200 + down(a) * math.sin(a)), w=6) for a in A)
    for k in (.17, .30, .43, .56, .69, .82):
        q = [(c[0] + 720 * k * math.cos(a), c[1] + 680 * k * math.sin(a)) for a in A]
        s += many(soft(p, ((p[0] + r[0]) / 2 * .93 + c[0] * .07, (p[1] + r[1]) / 2 * .93 + c[1] * .07), r, w=5) for p, r in zip(q, q[1:] + q[:1]) if min(p[1], r[1]) > -240 and ((p[0] + r[0]) / 400) ** 2 + ((p[1] + r[1] - 700) / 540) ** 2 > 1)
    # her: big, in an apron, eight elbows, one hand on a teapot, one with a bell
    s += soft((-150, 330), (-170, 470), (0, 570), (170, 470), (150, 330), (0, 250), closed=True, w=12) + many(soft((-150 + 14 * i, 360 + 44 * i), (0, 330 + 50 * i), (150 - 14 * i, 360 + 44 * i), w=6) for i in range(4)) + ringed(0, 170, 86, 11, 20) + many(ringed(x, y, r, 6, 9) for x, y, r in ((-34, 196, 20), (34, 196, 20), (-66, 226, 11), (66, 226, 11))) + many(ringed(q * 34, 192, 7, 5, 7) for q in SIDES) + soft((-34, 130), (0, 112), (34, 130), w=7) + many(line((q * 14, 118), (q * 12, 90), w=6) for q in SIDES) + soft((-60, 110), (-30, 40), (30, 40), (60, 110), w=7) + many(soft((q * 64, 100), (q * 110, 90), (q * 90, 60), w=6) for q in SIDES)
    for q in SIDES: s += many(soft((q * 120, a), (q * b, d), (q * e, f), w=10) + soft((q * 124, a - 16), (q * (b - 14), d - 34), (q * (e - 8), f - 4), w=6) for a, b, d, e, f in ((420, 380, 640, 600, 520), (380, 420, 480, 640, 260), (300, 400, 240, 560, -40), (250, 280, 60, 360, -190)))
    # the table, laid; the guests, who are wrapped; one who came as himself
    s += line((-560, -330), (560, -330), w=11) + many(soft((-560 + 140 * i, -330), (-490 + 140 * i, -400), (-420 + 140 * i, -330), w=6) for i in range(8)) + line((-440, -350), (-440, -870), w=9) + line((440, -350), (440, -870), w=9) + many(ringed(x, -318, 40, 6, 13, .3) for x in (-420, -210, 210, 420)) + soft((-60, -326), (-80, -250), (0, -214), (80, -250), (60, -326), w=8) + line((0, -214), (0, -190), w=6) + soft((78, -270), (120, -260), (136, -220), w=7) + soft((-78, -270), (-120, -250), (-76, -230), w=6) + many(line((x, -324), (x, -250), w=6) + soft((x - 8, -240), (x, -218), (x + 8, -240), w=5) for x in (-310, 310))
    s += many(soft((x - 40, -500), (x - 56, -620), (x - 40, -760), (x, -800), (x + 40, -760), (x + 56, -620), (x + 40, -500), (x, -470), closed=True, w=8) + many(soft((x - 52, -540 - 46 * i), (x, -556 - 46 * i + 24 * (-1) ** i), (x + 52, -540 - 46 * i), w=4.6) for i in range(5)) + many(ringed(x + q * 16, -512, 7, 5, 7) for q in SIDES) + line((x, -470), (x, -400), w=4) for x in (-280, 0, 280))
    s += put(man(0.0, UP), 700, -868, 3.0, flip=True) + put(soft((-20, 0), (-10, 34), (0, 20), (10, 34), (20, 0), w=5) + many(ringed(d, 44, 9, 4, 7) for d in (-14, 6)) , 620, -640, 1.4) + put(man(.6, OUT), -720, -868, 2.6, flip=True) + put(mouse(), -560, -868, 1.6)
    # things on the web already: an umbrella, a kite, a bicycle, a hat, flies in bow ties
    s += put(soft((-90, 0), (0, 90), (90, 0), w=8) + many(soft((-90 + 60 * i, 0), (-60 + 60 * i, 16), (-30 + 60 * i, 0), w=5) for i in range(3)) + line((0, 90), (0, -90), w=6) + soft((0, -90), (20, -110), (34, -86), w=6), -560, 700, 1.1, turn=.6) + put(ringed(-60, 0, 46, 7, 14) + ringed(60, 0, 46, 7, 14) + line((-60, 0), (-20, 60), (44, 60), (0, 0), (-60, 0), w=7) + line((0, 0), (-26, 74), w=6) + line((60, 0), (40, 84), (64, 90), w=6), 600, 690, 1.1, turn=-.5)
    s += many(put(ringed(0, 0, 22, 7, 10) + ringed(28, 0, 12, 6, 8) + many(soft((-6, q * 18), (-50, q * 60), (-60, q * 24), (-10, q * 10), w=5) for q in SIDES) + many(line((d, q * 20), (d + 8, q * 38), w=4) for d in (-8, 8) for q in SIDES) + shape((40, -12), (40, 12), (62, -12), (62, 12), w=4.6), x, y, 1.3, turn=t) for x, y, t in ((-760, 330, .4), (-660, 20, 2.0), (740, 380, 2.6), (690, 60, 1.0), (-330, 830, -.6), (330, 850, 3.6)))
    s += many(soft((q * 920, -870), (q * 860, -400), (q * 910, 0), (q * 850, 420), (q * 910, 900), w=9) + many(soft((q * (886), y), (q * 800, y + 50), (q * 780, y + 110), w=6) for y in (-640, -180, 560)) for q in SIDES)
    return tall(s + ground(h), 4)


def crewoftwelve():
    """Left leg would like it known that it was right leg."""
    h = span(4) / 2; s = []
    # the shell: head with its aerials, jaw, neck, chest, arms with elbows, hips, legs, feet
    s += box(-170, 560, 170, 820, 11) + soft((-170, 820), (0, 870), (170, 820), w=9) + line((-90, 846), (-120, 920), w=6) + ringed(-122, 934, 12, 6, 8) + line((90, 846), (120, 920), w=6) + ringed(122, 934, 12, 6, 8) + many(box(q * 200 - 24, 640, q * 200 + 24, 740, 8) for q in SIDES) + line((-60, 560), (-60, 510), w=8) + line((60, 560), (60, 510), w=8)
    s += shape((-330, 510), (330, 510), (270, -90), (-270, -90), w=12) + many(ringed(q * 390, 440, 74, 10, 18) + ringed(q * 390, 440, 34, 7, 12) for q in SIDES) + line((-250, 210), (250, 210), w=8) + line((-296, 210), (296, 210), w=8) + shape((-220, -90), (220, -90), (180, -190), (-180, -190), w=10)
    s += line((-440, 380), (-560, 150), w=10) + line((-350, 380), (-470, 120), w=10) + ringed(-520, 100, 54, 9, 15) + line((-560, 60), (-600, -160), w=10) + line((-480, 60), (-510, -160), w=10) + line((-620, -160), (-490, -160), w=9) + soft((-610, -160), (-650, -240), (-600, -310), w=10) + soft((-500, -160), (-460, -240), (-510, -310), w=10)
    s += line((440, 390), (610, 540), w=10) + line((420, 480), (560, 610), w=10) + ringed(620, 610, 54, 9, 15) + line((590, 660), (600, 800), w=10) + line((670, 640), (690, 800), w=10) + line((580, 800), (710, 800), w=9) + soft((590, 800), (560, 870), (610, 930), w=10) + soft((700, 800), (740, 870), (690, 930), w=10)
    for q in SIDES: s += line((q * 180, -190), (q * 190, -440), w=10) + line((q * 50, -190), (q * 60, -440), w=10) + ringed(q * 124, -480, 62, 9, 16) + line((q * 190, -520), (q * 210, -780), w=10) + line((q * 66, -520), (q * 70, -780), w=10) + shape((q * 40, -870), (q * 300, -870), (q * 250, -780), (q * 50, -780), w=10)
    # inside: two at the eyes with a wheel, one on the jaw, the engine room, a canteen, a pedaller in each leg, one asleep
    s += many(ringed(q * 82, 726, 46, 9, 15) for q in SIDES) + put(man(0.0, HAUL), -96, 584, 1.25) + put(man(0.0, HAUL), 70, 584, 1.25) + ringed(-10, 640, 34, 6, 12) + rays(-10, 640, 0, 34, 6, 4) + line((-10, 606), (-10, 566), w=5) + line((-160, 582), (160, 582), w=6)
    s += many(line((-60 + 120 * i, 505), (-60 + 120 * i, 470), w=5) for i in range(2)) + ladder(-26, 214, -26, 550, 9, 52) + ringed(-150, 330, 70, 8, 18) + many(shape(*(((-150 + 88 * math.cos(a + d)), (330 + 88 * math.sin(a + d))) for d in (-.13, .13)), (-150 + 70 * math.cos(a + .16), 330 + 70 * math.sin(a + .16)), (-150 + 70 * math.cos(a - .16), 330 + 70 * math.sin(a - .16)), w=4.6) for a in around(10)) + ringed(-150, 330, 20, 6, 9) + ringed(-228, 440, 38, 6, 13) + rays(-228, 440, 38, 50, 9, 5) + put(man(.4, HAUL), -230, 214, 1.2) + box(110, 214, 270, 400, 7) + many(ringed(150 + 40 * i, 360, 14, 5, 8) for i in range(3)) + many(line((140, 320 - 24 * i), (240, 320 - 24 * i), w=5) for i in range(3)) + soft((230, 400), (230, 450), (280, 460), w=6) + put(man(.2, UP), 80, 214, 1.2)
    s += line((-190, 30), (-30, 30), w=7) + many(line((x, 30), (x, -80), w=5) for x in (-180, -40)) + many(put(man(0.0, OUT), x, -84, 1.3, flip=f) for x, f in ((-220, 0), (0, 1))) + many(ringed(x, 44, 14, 5, 8, .6) for x in (-150, -80)) + lamp(-110, 200, 40) + box(90, -60, 250, -30, 6) + soft((90, -30), (130, 10), (230, 0), (250, -30), w=6) + ringed(236, 20, 15, 5, 9) + many(line((180 + 24 * i, 70 + 34 * i), (204 + 24 * i, 70 + 34 * i), (180 + 24 * i, 48 + 34 * i), (204 + 24 * i, 48 + 34 * i), w=4.6) for i in range(3))
    s += many(put(man(.5, OUT), q * 124 - 10, -330, 1.1, flip=q < 0) + ringed(q * 124, -350, 26, 6, 10) + many(line((q * (72 + 2 * i), -560 - 40 * i), (q * (196 + 3 * i), -560 - 40 * i), w=5) for i in range(5)) for q in SIDES)
    # outside: it is only getting a cat down from a tree; the owner; a street a long way down
    s += tree(-700, -870, 3.0) + put(cat(), -570, -350, 1.3) + put(man(0.0, UP), -480, -868, 1.7, flip=True) + put(bird(1.3, 1), -760, -190, 1.4) + many(box(x, -870, x + w, t, 8) + many(panes(x + 20, t - 80 - 100 * i, x + 60, t - 30 - 100 * i, 2, 2, 5) + panes(x + w - 60, t - 80 - 100 * i, x + w - 20, t - 30 - 100 * i, 2, 2, 5) for i in range(int((t + 780) // 100))) for x, w, t in ((390, 170, -420), (580, 150, -250), (750, 170, -370))) + shape((370, -420), (475, -330), (580, -420), w=8) + box(610, -250, 650, -190, 6) + folk(-868, 1.3, (340, .4, UP, None, True))
    s += many(cloud(x, y, k) for x, y, k in ((-520, 760, 1.4), (-780, 560, 1.2), (420, 900, 1.0), (850, 420, 1.2), (560, 40, 1.4))) + many(gull(x, y, 1.2) for x, y in ((-760, 330), (-820, 60), (760, 160), (430, 700))) + sunny(-780, 860, 46)
    return tall(s + ground(h), 4)


HEADROOM = {"Fourstrings": fourstrings, "Popped": popped, "Oneleg": oneleg, "Nolongertired": nolongertired, "Holdthereins": holdthereins, "Mindbelow": mindbelow, "Comesundone": comesundone, "Somebodythere": somebodythere, "Guestsfordinner": guestsfordinner, "Crewoftwelve": crewoftwelve}
