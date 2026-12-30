"""Ten more tall pictures (see murals.py and overhead.py), each one big thing from the floor of a cell to its roof: a lobster choosing from the tank, a moose with
the washing out, a snowman too near the stove, a hedgehog with one balloon left, a machine that has kept the money, somebody out of a cannon, a tortoise with a
rocket on, mice at work on the moon, a chameleon on the wallpaper and a walrus having a shave."""
from __future__ import annotations

import math

import numpy as np

from .bigpictures import HAUL, dog, fir_, sunny
from .crosssections import many
from .excursions import OUT, UP
from .friezes import bird, line, man, put, ringed, shape, soft, span
from .headroom import ground, ladder
from .murals import cloud, fish, tall
from .outsides import gull, star
from .overhead import house
from .storeys import box
from .whereabouts import cat, hen, mouse

SIDES = (-1, 1)


def thatoneplease():
    """He always has the same thing. The same thing has started to recognise him."""
    h = span(4) / 2; s = []
    # him: the shell of his back, the head with its feelers and eyes on stalks, the napkin, the tail under the chair
    s += soft((-330, 420), (-470, 260), (-500, -20), (-430, -260), (-250, -330), (-70, -260), (-10, -20), (-50, 260), (-180, 420), closed=True, w=13) + many(soft((-486 + 8 * i, 150 - 120 * i), (-260, 90 - 120 * i), (-20 - 8 * i, 150 - 120 * i), w=8) for i in range(4))
    s += soft((-330, 420), (-360, 560), (-300, 680), (-200, 690), (-130, 570), (-180, 420), w=12) + many(line((x, 640), (x + q * 40, 740), w=9) + ringed(x + q * 44, 776, 36, 10, 14) + ringed(x + q * 44 + 12, 772, 12, 7, 7) for x, q in ((-300, -1), (-190, 1)))
    s += soft((-310, 690), (-460, 860), (-700, 920), (-880, 860), w=8) + soft((-190, 700), (-60, 880), (160, 940), (380, 900), w=8) + soft((-290, 540), (-250, 516), (-210, 540), w=8) + shape((-350, 440), (-160, 440), (-200, 250), (-255, 180), (-310, 250), w=10) + many(ringed(x, y, 10, 5, 6) for x, y in ((-280, 380), (-230, 350), (-262, 290)))
    # one claw with a fork, one claw pointing at the tank
    s += soft((-460, 260), (-640, 200), (-700, 340), w=12) + soft((-700, 340), (-830, 420), (-840, 600), (-760, 690), (-740, 560), (-690, 560), (-680, 680), (-600, 570), (-620, 420), (-700, 340), w=12) + line((-712, 575), (-712, 900), w=9) + many(line((-742 + 30 * i, 900), (-742 + 30 * i, 990), w=7) for i in range(3)) + line((-742, 900), (-682, 900), w=8)
    s += soft((-60, 250), (100, 170), (180, 270), w=12) + soft((180, 270), (200, 420), (330, 500), (450, 440), (340, 400), (330, 350), (450, 330), (360, 250), (180, 270), w=12)
    s += many(soft((-480 + 14 * i, 20 - 100 * i), (-600, -40 - 90 * i), (-640 + 20 * i, -200 - 70 * i), w=8) for i in range(3)) + soft((-330, -330), (-420, -520), (-560, -620), w=12) + soft((-170, -330), (-250, -560), (-420, -720), w=12) + many(soft((-560 + 45 * i, -620 - 34 * i), (-680 + 40 * i, -690 - 40 * i), (-600 + 40 * i, -790 - 10 * i), w=8) for i in range(4))
    s += box(-520, -400, -40, -360, 10) + line((-500, -400), (-540, -868), w=11) + line((-60, -400), (-20, -868), w=11)
    # the tank on its stand, the water, and the choice of people in it
    s += box(480, 60, 900, 640, 12) + soft((480, 570), (590, 590), (690, 560), (800, 586), (900, 566), w=8) + many(line((510 + 120 * i, 60), (510 + 120 * i, -868), w=9) for i in (0, 3)) + line((510, -300), (870, -300), w=8) + many(ringed(x, y, 11, 5, 7) for x, y in ((540, 520), (640, 480), (770, 530), (856, 470), (700, 400)))
    s += put(man(.3, UP), 560, 150, 3.0) + put(man(.1, OUT, "top"), 690, 90, 3.0) + put(man(.4, UP), 830, 230, 2.7, flip=True) + soft((560, 70), (600, 90), (650, 70), (760, 86), (880, 70), w=6)
    # the waiter with the lid, the table, the candle, the bill
    s += put(man(.2, UP), 330, -868, 5.0) + soft((370, -420), (450, -330), (540, -420), w=9) + line((350, -420), (560, -420), w=9) + ringed(455, -326, 12, 6, 7) + box(20, -420, 260, -396, 9) + line((140, -420), (140, -868), w=10) + line((60, -868), (220, -868), w=9) + box(120, -396, 160, -280, 8) + soft((140, -280), (118, -240), (140, -196), (160, -240), (140, -280), w=7)
    s += shape((-900, -868), (-740, -868), (-740, -600), (-900, -600), w=8) + many(line((-870, -650 - 44 * i), (-770, -650 - 44 * i), w=5) for i in range(4)) + put(cat(), 660, -868, 2.0) + soft((0, -340), (40, -300), (90, -330), w=7) + many(put(mouse(), x, -868, 1.5) for x in (760, 830))
    return tall(s + ground(h), 4)


def dryingweather():
    """He stood still for a minute. It was a good drying day."""
    h = span(4) / 2; s = []
    # the moose: long face to the left, the dewlap, the hump, legs
    s += soft((-260, 250), (-420, 200), (-560, 40), (-590, -110), (-520, -190), (-400, -150), (-330, -30), (-200, 40), w=13) + ringed(-380, 130, 26, 9, 11) + ringed(-374, 132, 9, 6, 6) + ringed(-540, -60, 17, 8, 8) + soft((-560, -130), (-500, -110), (-440, -120), w=8) + soft((-350, -40), (-370, -180), (-330, -270), (-290, -160), (-260, 0), w=10)
    s += soft((-230, 240), (-60, 260), (90, 330), (330, 280), (600, 230), (720, 90), (730, -160), (650, -300), w=13) + soft((-200, 40), (-190, -160), (-80, -330), (200, -330), (480, -290), (650, -300), w=13) + soft((-190, 250), (-110, 330), (-100, 230), (-170, 200), w=10) + soft((720, 90), (790, 40), (770, -40), w=9)
    s += many(soft((x, -300), (x - 20, -560), (x + 6, -820), w=12) + soft((x + 90, -310), (x + 60, -560), (x + 70, -820), w=12) + shape((x - 10, -820), (x + 84, -820), (x + 90, -868), (x - 20, -868), w=10) for x in (-110, 60, 440, 580))
    # two antlers like open hands
    for q, x0 in ((-1, -250), (1, -190)):
        f = lambda *p: [(x0 + q * a, b) for a, b in p]
        s += soft(*f((-24, 236), (140, 330), (300, 400), (480, 420), (600, 520), (640, 680), (560, 600), (500, 760), (440, 620), (360, 800), (310, 630), (210, 780), (190, 600), (90, 690), (100, 500), (0, 400), (-30, 250)), w=13)
    # the washing between them, on the line, and more on the points
    s += soft((-740, 760), (-460, 690), (-220, 676), (30, 690), (310, 780), w=7)
    s += shape((-640, 730), (-520, 706), (-526, 600), (-560, 604), (-566, 440), (-620, 440), (-622, 610), (-650, 610), w=9) + shape((-420, 690), (-330, 680), (-330, 560), (-350, 460), (-384, 550), (-410, 460), (-426, 560), w=9) + shape((-180, 680), (-60, 686), (-60, 540), (-180, 530), w=9) + many(line((-180, 640 - 36 * i), (-60, 646 - 36 * i), w=5) for i in range(3)) + soft((60, 700), (60, 590), (110, 540), (140, 570), (110, 610), (110, 716), w=8) + soft((180, 730), (180, 620), (230, 570), (260, 600), (226, 640), (226, 750), w=8)
    s += many(line((x, y - 14), (x, y + 20), w=7) for x, y in ((-630, 742), (-530, 716), (-410, 696), (-340, 688), (-170, 688), (-70, 694), (70, 710), (190, 738)))
    # who is doing it: a woman on the steps with pegs in her mouth, a basket, a child on his back, birds on the points
    s += ladder(-860, -868, -700, 380, 16) + put(man(.3, UP), -716, 330, 3.0) + line((-660, 520), (-640, 720), w=7) + put(man(.1, UP), 300, 290, 2.8) + put(dog(), 500, 250, 2.4) + put(cat(), 110, 320, 2.0)
    s += shape((-600, -700), (-400, -700), (-430, -868), (-570, -868), w=10) + many(line((-592 + 8 * i, -740 - 40 * i), (-408 - 8 * i, -740 - 40 * i), w=6) for i in range(3)) + soft((-590, -700), (-540, -640), (-480, -680), (-430, -630), (-404, -700), w=8)
    s += many(put(bird(1.0, i % 2), x, y, 2.0, flip=i % 2 == 0) for i, (x, y) in enumerate(((-880, 700), (120, 820), (430, 690), (-560, 800)))) + sunny(780, 840, 70) + cloud(560, 640, 1.3) + many(fir_(x, -868, k) for x, k in ((860, 3.0), (780, 2.0), (-300, 1.8))) + put(hen(), 300, -868, 2.0)
    return tall(s + ground(h), 4)


def onlyforaminute():
    """He came in to warm his hands."""
    h = span(4) / 2; s = []
    # him: three balls, the bottom one a good deal wider than it was; the hat, the carrot going down, the scarf
    s += ringed(-170, 520, 170, 13, 26) + soft((-290, 400), (-440, 300), (-490, 100), (-400, -80), (-170, -130), (60, -80), (150, 100), (100, 300), (-50, 400), w=13) + soft((-400, -80), (-600, -260), (-660, -520), (-620, -700), (-820, -780), (-880, -868), w=13) + soft((60, -80), (260, -260), (320, -520), (290, -700), (440, -760), (520, -868), w=13)
    s += soft((-340, 660), (-170, 690), (10, 650), w=11) + shape((-300, 680), (-40, 676), (-30, 900), (-290, 910), w=12) + line((-298, 730), (-38, 726), w=9) + soft((-250, 910), (-200, 980), (-160, 930), w=7) + many(ringed(x, 570, 20, 9, 9) for x in (-230, -110)) + soft((-190, 520), (-120, 500), (-20, 400), (-60, 420), (-190, 470), closed=True, w=10) + many(ringed(-260 + 44 * i, 430 - 18 * math.sin(i * math.pi / 4), 9, 6, 6) for i in range(5))
    s += soft((-330, 400), (-170, 340), (10, 390), w=12) + soft((-320, 350), (-170, 290), (0, 340), w=10) + soft((-20, 350), (40, 200), (10, 40), w=10) + soft((30, 380), (110, 220), (90, 60), w=10) + many(line((14 + 22 * i, 50), (10 + 24 * i, 6), w=6) for i in range(4)) + many(ringed(-170 + 6 * math.sin(i), 220 - 150 * i, 20, 9, 10) for i in range(5))
    # drips, puddle, a duck already on it
    s += many(soft((x, y + 40), (x - 16, y), (x, y - 18), (x + 16, y), (x, y + 40), w=6) for x, y in ((-520, -40), (230, -60), (-690, -600), (400, -560), (-440, 360), (110, 420), (-10, 330), (-560, -360))) + soft((-900, -840), (-760, -800), (-600, -820), w=6) + many(put(bird(1.1), x, -850, 2.2, flip=f) for x, f in ((-780, False), (-680, False)))
    # twig arms held out to the stove
    s += soft((110, 220), (330, 260), (480, 180), w=11) + line((400, 230), (440, 320), w=8) + line((480, 180), (560, 210), w=8) + line((480, 180), (550, 140), w=8) + soft((-470, 170), (-650, 220), (-760, 380), w=11) + line((-700, 290), (-800, 280), w=8) + line((-760, 380), (-820, 460), w=8) + line((-760, 380), (-740, 480), w=8)
    # the stove, its pipe going up to the roof, the kettle, the wood
    s += box(600, -640, 880, 60, 13) + box(640, -420, 840, -140, 10) + soft((670, -410), (650, -300), (710, -190), (740, -290), (780, -180), (830, -300), (800, -410), w=9) + many(line((660 + 60 * i, -420), (660 + 60 * i, -140), w=6) for i in range(4)) + line((620, -640), (600, -868), w=11) + line((860, -640), (880, -868), w=11) + box(570, 60, 910, 100, 10)
    s += line((760, 100), (760, 1000), w=11) + line((850, 100), (850, 1000), w=11) + many(line((750, y), (860, y), w=8) for y in (320, 560, 800)) + soft((600, 104), (590, 200), (650, 240), (710, 200), (700, 104), w=10) + soft((600, 230), (650, 320), (704, 230), w=8) + line((596, 160), (550, 210), w=8) + many(soft((530 - 20 * i, 240 + 60 * i), (510 - 20 * i, 280 + 60 * i), (530 - 20 * i, 310 + 60 * i), w=6) for i in range(4)) + many(ringed(x, y, 34, 8, 11) + ringed(x, y, 16, 5, 7) for x, y in ((650, -830), (720, -830), (790, -830), (690, -770), (760, -770)))
    # the children with a bucket each, the window with the weather he should be in, the cat who has moved
    s += put(man(.3, HAUL), -350, -868, 3.6) + shape((-250, -720), (-160, -720), (-176, -820), (-234, -820), w=8) + put(man(.2, UP), 60, -868, 3.4, flip=True) + put(cat(), 430, -868, 2.4)
    s += box(-900, 500, -520, 940, 11) + line((-710, 500), (-710, 940), w=8) + line((-900, 720), (-520, 720), w=8) + many(put(line((-14, 0), (14, 0), w=5) + line((0, -14), (0, 14), w=5), x, y, 1.0, turn=.4) for x, y in ((-840, 880), (-760, 800), (-650, 880), (-570, 790), (-820, 660), (-740, 570), (-640, 640), (-580, 550))) + fir_(-640, 506, 1.4) + soft((-900, 500), (-800, 540), (-700, 520), w=6)
    return tall(s + ground(h), 4)


def hewasinvited():
    """He was asked to hold them."""
    h = span(4) / 2; s = []
    # the hedgehog, standing: a dome of prickles, a pale face, a bow tie, feet
    spine = [(-330 + 470 * math.cos(a), -330 + 470 * math.sin(a)) for a in np.linspace(.12, 3.02, 19)]
    s += sum((line((x, y), (-330 + (570 + 40 * (i % 2)) * math.cos(a), -330 + (570 + 40 * (i % 2)) * math.sin(a)), (-330 + 470 * math.cos(a + .08), -330 + 470 * math.sin(a + .08)), w=9) for i, ((x, y), a) in enumerate(zip(spine, np.linspace(.12, 3.02, 19)))), [])
    s += many(line((-330 + r * math.cos(a), -330 + r * math.sin(a)), (-330 + (r + 80) * math.cos(a + .05), -330 + (r + 80) * math.sin(a + .05)), w=7) for r, n in ((340, 9), (420, 11)) for a in np.linspace(.5, 2.64, n))
    s += soft((140, -270), (170, -560), (60, -780), (-160, -850), (-480, -850), (-720, -770), (-820, -560), (-798, -270), w=13) + soft((-560, -40), (-640, -260), (-560, -500), (-330, -560), (-100, -500), (-20, -260), (-100, -40), (-330, 30), closed=True, w=12)
    s += many(ringed(x, -180, 30, 10, 12) + ringed(x + 8, -172, 11, 7, 7) for x in (-450, -210)) + ringed(-330, -290, 40, 12, 14) + soft((-330, -330), (-330, -380), (-420, -400), w=9) + soft((-330, -380), (-240, -400), w=9) + many(soft((q * 170 - 330, -110), (q * 120 - 330, -86), (q * 80 - 330, -110), w=8) for q in SIDES) + many(shape((-330, -590), (-330 + q * 90, -550), (-330 + q * 90, -640), w=10) for q in SIDES)
    s += many(soft((-330 + q * 60, -850), (-330 + q * 100, -800), (-330 + q * 200, -800), (-330 + q * 240, -866), (-330 + q * 60, -866), w=10) for q in SIDES)
    # his paws: one bunch of strings with nothing on them, one balloon
    s += soft((-30, -430), (180, -400), (260, -250), w=11) + many(soft((264, -250), (300 + 60 * i, -60 + 20 * i), (330 + 110 * i, -160 - 50 * i), (360 + 100 * i, -300 - 40 * i), w=5) + soft((360 + 100 * i, -300 - 40 * i), (340 + 100 * i, -350 - 40 * i), (380 + 100 * i, -370 - 40 * i), (390 + 100 * i, -320 - 40 * i), closed=True, w=7) for i in range(5))
    s += soft((264, -250), (300, 40), (240, 260), (300, 420), w=6) + soft((300, 440), (90, 560), (60, 800), (180, 950), (330, 980), (480, 940), (590, 790), (540, 560), closed=True, w=14) + shape((270, 440), (330, 440), (300, 474), w=8) + soft((150, 800), (180, 880), (250, 920), w=9) + soft((130, 700), (120, 660), (140, 630), w=7)
    # bangs, and the people who have turned round
    for x, y in ((-640, 560), (-240, 760), (780, 330)):
        s += shape(*[(x + (110 if i % 2 else 52) * math.cos(i * math.pi / 8), y + (110 if i % 2 else 52) * math.sin(i * math.pi / 8)) for i in range(16)], w=8) + many(soft((x + 24 * j, y - 14), (x + 24 * j + 12, y + 16), (x + 24 * j + 22, y - 8), w=5) for j in (-1, 0))
    s += put(man(.2, UP), 270, -868, 3.4) + put(man(.4, OUT), 420, -868, 3.8, flip=True) + put(mouse(), 560, -868, 2.6) + shape((400, -596), (446, -596), (424, -520), w=7) + shape((250, -626), (292, -626), (270, -554), w=7)
    # the cake on its table, the bunting, the presents, one of them prickly
    s += box(620, -640, 900, -610, 9) + line((650, -640), (650, -868), w=10) + line((870, -640), (870, -868), w=10) + box(660, -610, 860, -500, 10) + box(700, -500, 820, -410, 9) + many(line((720 + 40 * i, -410), (720 + 40 * i, -350), w=6) + ringed(720 + 40 * i, -334, 9, 5, 6) for i in range(3)) + soft((660, -540), (700, -570), (740, -540), (780, -570), (820, -540), (860, -570), w=7)
    s += soft((-900, 960), (-700, 890), (-420, 940), w=7) + many(shape((-860 + 100 * i, 938 - 14 * (i % 3)), (-800 + 100 * i, 920 - 8 * (i % 2)), (-834 + 100 * i, 840), w=7) for i in range(4)) + box(-900, -868, -790, -770, 9) + line((-845, -868), (-845, -770), w=7) + soft((-845, -770), (-890, -720), (-845, -770), (-800, -720), (-845, -770), w=7)
    s += many(soft((x, y), (x + 14, y + 20), (x + 30, y), (x + 44, y + 20), w=5) for x, y in ((-880, 250), (-60, 520), (620, 160), (-460, 420), (700, 640), (-860, 700)))
    return tall(s + ground(h), 4)


def ithasmymoney():
    """B7. It said B7. Everybody saw it go to B7."""
    h = span(4) / 2; s = []
    # the machine, as big as a house: case, glass, the shelves on their coils
    s += box(-620, -868, 560, 960, 14) + box(-560, -420, 250, 860, 11) + many(line((-560, y), (250, y), w=9) for y in (600, 340, 80, -180)) + line((-560, 900), (500, 900), w=7)
    for j, y in enumerate((600, 340, 80, -180)):
        s += many(soft((-520 + 195 * i, y + 12), (-500 + 195 * i, y + 40), (-470 + 195 * i, y + 12), (-450 + 195 * i, y + 40), (-420 + 195 * i, y + 12), w=5) for i in range(4))
    # what there is: crisps, a tin, a fish, an aeroplane, a cow in a packet, a house, a moon
    bag = lambda x, y: shape((x - 54, y), (x + 54, y), (x + 60, y + 150), (x - 60, y + 150), w=8) + line((x - 58, y + 130), (x + 58, y + 130), w=6)
    s += bag(-470, 644) + ringed(-470, 710, 28, 6, 10) + box(-316, 644, -230, 790, 8) + line((-316, 760), (-230, 760), w=6) + bag(-80, 644) + put(fish(), -80, 710, 1.3) + bag(116, 644) + star(116, 716, 34)
    s += house(-470, 384, 90, 80) + bag(-275, 384) + put(hen(), -275, 420, 1.3) + ringed(-80, 460, 62, 9, 16) + ringed(-100, 480, 14, 6, 8) + ringed(-60, 436, 18, 6, 8) + box(70, 384, 160, 540, 8) + line((70, 510), (160, 510), w=6)
    s += bag(-470, 124) + bag(-80, 124) + put(cat(), -80, 150, 1.4) + put(man(.2, UP), -275, 124, 1.9) + box(60, 124, 170, 230, 8) + line((60, 180), (170, 180), w=6) + bag(-470, -136) + put(mouse(), -470, -110, 1.6) + bag(116, -136) + ringed(116, -66, 26, 6, 9)
    # the one that is stuck, half off its shelf, leaning on the glass
    s += put(bag(0, 0), -110, -330, 1.25, turn=-.75) + many(line((-240 + 26 * i, -210 - 16 * i), (-260 + 20 * i, -260 - 20 * i), w=6) for i in range(2)) + many(line((30 + 24 * i, -230 + 10 * i), (60 + 30 * i, -200 + 14 * i), w=6) for i in range(2))
    # buttons, the slot, the flap with somebody most of the way in
    s += many(box(310 + 70 * (i % 3), 560 - 80 * (i // 3), 360 + 70 * (i % 3), 610 - 80 * (i // 3), 7) for i in range(9)) + box(310, 660, 500, 780, 9) + soft((330, 720), (360, 750), (390, 700), (420, 740), (470, 710), w=7) + box(420, 200, 460, 310, 9) + line((440, 220), (440, 290), w=8) + ringed(390, 60, 34, 9, 12)
    s += box(-500, -760, 190, -520, 11) + soft((-420, -600), (-200, -560), (120, -600), w=7) + soft((-240, -640), (-300, -700), (-280, -868), w=10) + soft((-120, -640), (-60, -700), (-90, -868), w=10) + soft((-280, -866), (-340, -868), w=9) + soft((-90, -866), (-30, -868), w=9)
    # the rest of the queue: one kicking it, one with a hammer on a ladder, one with a coin on a string, a fisherman on the roof
    s += put(man(.5, UP), 690, -868, 4.6, flip=True) + line((640, -760), (570, -700), w=9) + ladder(760, -868, 700, 300, 18) + put(man(.3, HAUL), 706, 290, 3.0, flip=True) + line((610, 470), (560, 560), w=9) + box(520, 556, 600, 610, 9)
    s += put(man(.2, OUT, "top"), -760, -868, 4.8) + soft((-600, -640), (-560, -500), (-640, -380), w=6) + ringed(-640, -350, 30, 8, 11)
    s += soft((-620, 960), (-760, 990), (-800, 700), (-800, 200), w=6) + soft((-800, 200), (-770, 160), (-810, 140), (-830, 180), w=8) + many(ringed(x, y, 13, 6, 7) for x, y in ((-840, 500), (-740, 330), (800, 700), (860, 540))) + many(put(shape((-20, 0), (20, 0), (0, 60), w=7) + ringed(0, -26, 9, 6, 6), x, y, 1.0) for x, y in ((760, 780), (840, 800)))
    return tall(s + ground(h), 4)


def thistimeanet():
    """The net is new. The net was his idea."""
    h = span(4) / 2; s = []
    # the cannon on its wheel, stars down the barrel, smoke
    s += shape((-840, -560), (-700, -740), (-190, -250), (-330, -90), w=14) + soft((-840, -560), (-900, -660), (-820, -770), (-700, -740), w=13) + many(star(x, y, 46) for x, y in ((-690, -580), (-540, -430), (-390, -290))) + ringed(-560, -720, 146, 13, 26) + ringed(-560, -720, 34, 9, 12) + many(line((-560 + 34 * math.cos(a), -720 + 34 * math.sin(a)), (-560 + 140 * math.cos(a), -720 + 140 * math.sin(a)), w=8) for a in np.arange(8) * math.pi / 4) + soft((-880, -700), (-920, -640), (-890, -590), w=7)
    s += many(cloud(x, y, k) for x, y, k in ((-150, -60, 1.5), (-260, 60, 1.2), (-40, 40, 1.0)))
    # the way he has gone, and him: big, cape, helmet, arms out
    s += many(line((-60 + 46 * i, 130 + 100 * i - 3.6 * i * i), (-36 + 46 * i, 178 + 100 * i - 3.6 * (i + .5) ** 2), w=6) for i in range(4))
    s += put(ringed(0, 220, 92, 13, 20) + soft((-92, 236), (0, 270), (92, 236), w=9) + many(ringed(x, 206, 13, 7, 7) for x in (-34, 34)) + soft((-30, 160), (0, 146), (30, 160), w=8) + soft((-90, 110), (-110, -60), (-80, -200), (80, -200), (110, -60), (90, 110), closed=True, w=13) + star(0, 0, 50) + soft((-90, 90), (-250, 170), (-330, 320), w=13) + soft((90, 90), (250, 170), (330, 320), w=13)
             + soft((-60, -200), (-90, -360), (-60, -470), w=13) + soft((60, -200), (90, -360), (60, -470), w=13) + many(shape((x - 36, -470), (x + 36, -470), (x + 26, -540), (x - 26, -540), w=10) for x in (-60, 60)) + soft((-90, 110), (-300, -160), (-260, -420), (-150, -330), w=9) + soft((90, 110), (300, -160), (270, -430), (150, -330), w=9), 330, 560, 1.0, turn=-.85)
    # the net, a long way below and not under him; the two men holding it, looking at one another
    s += soft((330, -420), (480, -520), (640, -520), (800, -420), w=10) + many(soft((360 + 70 * i, -440 - 40 * math.sin(i / 6 * math.pi)), (400 + 58 * i, -480 - 30 * math.sin(i / 6 * math.pi)), (440 + 46 * i, -512), w=5) for i in range(7)) + many(line((x, -420), (x, -868), w=11) for x in (330, 800)) + many(line((x, -420), (x + q * 90, -868), w=6) for x, q in ((330, -1), (800, 1))) + put(man(.2, HAUL), 480, -868, 3.8) + put(man(.4, UP), 660, -868, 3.8, flip=True)
    # the ringmaster with his ears covered, the seal, the tent over all of it, the crowd
    s += put(man(.1, UP, "top"), -250, -868, 5.0) + soft((-40, -868), (-60, -700), (10, -560), (70, -600), (40, -680), (90, -868), w=11) + ringed(66, -540, 44, 9, 14) + soft((90, -868), (170, -830), (190, -868), w=9) + ringed(24, -610, 8, 6, 6)
    s += soft((-932, 700), (-600, 800), (-300, 900), (-60, 1000), w=9) + soft((932, 700), (600, 800), (300, 920), (-60, 1000), w=9) + many(soft((-932 + 233 * i, 700), (-816 + 233 * i, 640), (-699 + 233 * i, 700), w=8) for i in range(8)) + line((-932, 560), (-440, 520), w=6) + line((-440, 520), (-60, 800), w=5) + line((-900, 560), (-900, -500), w=9) + put(man(.3, OUT), -640, 540, 2.2)
    s += many(ringed(-880 + 62 * i, -20 + 24 * (i % 2), 22, 6, 8) for i in range(9)) + line((-932, -60), (-360, -60), w=7) + many(ringed(-880 + 62 * i, 170 + 24 * (i % 2), 22, 6, 8) for i in range(8)) + line((-932, 130), (-420, 130), w=7) + soft((-880, 210), (-860, 270), (-840, 210), w=6)
    return tall(s + ground(h), 4)


def firstclasspost():
    """It was going to be a slow job. They have thought about that."""
    h = span(4) / 2; s = []
    # him, going up the wall of the world: head on a long neck, goggles, the cap, a letter in his mouth
    big = soft((-420, -60), (-380, 180), (-160, 330), (100, 330), (320, 180), (380, -60), w=14) + soft((-460, -60), (-420, -130), (400, -130), (430, -60), (-460, -60), w=12)
    big += many(shape(*[(x + r * math.cos(i * math.tau / 6), y + r * math.sin(i * math.tau / 6)) for i in range(6)], w=9) for x, y, r in ((-30, 110, 92), (-220, 70, 74), (160, 70, 74), (-120, 240, 44), (70, 240, 44)))
    big += soft((390, -70), (520, 20), (600, 170), w=13) + soft((370, -130), (560, -60), (680, 80), w=13) + soft((600, 170), (590, 300), (680, 380), (800, 340), (840, 230), (780, 130), (680, 80), w=13) + ringed(700, 270, 48, 11, 14) + ringed(712, 274, 15, 7, 8) + soft((652, 280), (610, 300), (590, 290), w=9) + soft((760, 170), (800, 190), (836, 210), w=8) + soft((620, 350), (640, 440), (760, 440), (800, 340), w=11) + line((760, 360), (880, 350), w=10)
    big += shape((820, 110), (960, 130), (950, 230), (810, 210), w=9) + line((820, 112), (880, 180), (956, 134), w=6)
    big += many(soft((x, -130), (x - 20, -230), (x + 90, -230), (x + 80, -130), w=11) for x in (-300, 210)) + soft((-440, -80), (-530, -110), (-560, -60), w=10)
    # the board, wheels, the rocket on his back with a man lighting it
    big += line((-460, -240), (450, -240), w=14) + soft((-460, -240), (-540, -220), (-580, -170), w=12) + many(ringed(x, -300, 52, 11, 15) + ringed(x, -300, 15, 7, 8) for x in (-330, 320)) + shape((-440, 360), (140, 360), (260, 430), (140, 500), (-440, 500), w=13) + shape((-440, 480), (-560, 560), (-520, 430), (-560, 300), (-440, 380), w=11) + line((-180, 330), (-180, 500), w=9) + line((20, 330), (20, 500), w=9) + ringed(110, 430, 26, 8, 10)
    s += put(big, 60, 30, .82, turn=.62)
    # the flame, the smoke down to the floor
    s += soft((-560, 40), (-700, -40), (-640, -110), (-780, -200), (-640, -190), (-620, -290), (-540, -180), (-470, -210), (-480, -80), w=10) + many(cloud(x, y, k) for x, y, k in ((-740, -330, 1.8), (-600, -440, 1.6), (-800, -560, 2.0), (-620, -660, 1.8), (-800, -780, 1.9))) + many(line((-880 + 70 * i, 300 + 60 * i), (-780 + 70 * i, 370 + 60 * i), w=6) for i in range(3))
    # the hare on the ground with a letter of his own, asleep on a milestone; the pillar box; the postmaster with a watch; a snail in a side car
    s += box(60, -868, 200, -600, 11) + soft((60, -600), (130, -540), (200, -600), w=11) + box(90, -670, 170, -640, 8) + many(line((90, -720 - 30 * i), (170, -720 - 30 * i), w=5) for i in range(3)) + put(man(.2, UP, "top"), 330, -868, 5.0) + ringed(452, -560, 34, 8, 12) + line((452, -560), (452, -536), w=5)
    s += box(620, -868, 740, -680, 10) + soft((740, -868), (900, -840), (900, -700), (790, -640), (720, -680), w=11) + soft((720, -680), (650, -640), (610, -560), (690, -500), (770, -540), (790, -640), w=11) + soft((700, -500), (790, -440), (900, -480), (840, -540), (760, -530), w=9) + soft((640, -580), (660, -596), (684, -580), w=7) + many(line((800 + 30 * i, -400 + 50 * i), (830 + 30 * i, -400 + 50 * i), (800 + 30 * i, -430 + 50 * i), (830 + 30 * i, -430 + 50 * i), w=5) for i in range(3))
    s += many(gull(x, y, 1.7) for x, y in ((-300, 860), (-620, 760), (-420, 620), (780, -100), (600, -260))) + cloud(760, 60, 1.4) + cloud(-740, 900, 1.6) + many(star(x, y, 22) for x, y in ((120, 940), (330, 900), (-120, 960)))
    return tall(s + ground(h), 4)


def halfofitsgone():
    """It is only a quarter tonight. They have been told about overtime."""
    h = span(4) / 2; s = []
    # the moon, with a bite of it dug out in steps, and holes in it
    s += soft(*[(-60 + 640 * math.cos(a), 170 + 640 * math.sin(a)) for a in np.linspace(1.15, 5.35, 22)], w=15) + line((202, 754), (120, 640), (230, 560), (90, 440), (210, 350), (60, 230), (190, 130), (50, 10), (180, -80), (80, -190), (250, -250), (330, -340), w=13)
    s += many(ringed(x, y, r, 10, 16) + soft((x - .6 * r, y - .2 * r), (x - .1 * r, y - .6 * r), (x + .5 * r, y - .4 * r), w=6) for x, y, r in ((-440, 360, 100), (-200, 560, 72), (-180, 210, 60), (-420, 10, 74), (-160, -90, 88), (-400, -250, 56), (-90, -330, 60), (-60, 400, 36), (-560, 160, 34)))
    # mice all down the face of it: picks, barrows, a foreman, one eating
    for i, (x, y, f) in enumerate(((250, 566, True), (230, 356, True), (220, 136, True), (240, -74, True), (290, -246, True), (110, 446, True), (80, 236, True))):
        s += put(mouse(), x, y, 2.6, flip=f) + (line((x - 30, y + 60), (x - 90, y + 130), w=8) + soft((x - 140, y + 90), (x - 90, y + 134), (x - 40, y + 150), w=9) if i % 2 == 0 else [])
    # scaffolding and lifts up the open side, a hoist with a wedge on it, a lamp or two
    s += many(line((x, -868), (x, 860), w=10) for x in (420, 640)) + many(line((400, y), (660, y), w=9) for y in range(-700, 900, 260)) + many(line((420, y), (640, y + 260), w=6) for y in range(-700, 700, 520)) + ladder(700, -868, 700, 600, 18) + many(put(mouse(), x, y + 6, 2.2, flip=x > 540) for x, y in ((480, -440), (570, -180), (490, 80), (580, 340), (500, 600)))
    s += line((330, 960), (900, 900), w=11) + line((420, 860), (480, 944), w=9) + line((640, 860), (600, 930), w=9) + line((850, 906), (850, 430), w=6) + shape((760, 280), (920, 280), (900, 430), (800, 430), w=11) + many(ringed(x, y, 16, 6, 8) for x, y in ((810, 340), (870, 380), (860, 310)))
    # the dairy underneath: a row of wedges under glass, a cart going off, a cat dressed as an inspector
    s += many(shape((x, -868), (x + 180, -868), (x + 180, -740), w=11) + ringed(x + 130, -820, 17, 6, 8) + ringed(x + 156, -780, 10, 5, 7) for x in (-880, -660)) + soft((-440, -868), (-430, -700), (-350, -640), (-260, -700), (-250, -868), w=9) + ringed(-346, -626, 13, 7, 7) + shape((-410, -868), (-280, -868), (-280, -770), w=9)
    s += put(cat(), 170, -868, 3.2, flip=True) + line((110, -690), (200, -690), w=9) + box(125, -690, 185, -646, 8) + box(270, -780, 350, -660, 8) + many(line((284, -690 - 24 * i), (336, -690 - 24 * i), w=5) for i in range(3)) + shape((760, -760), (930, -760), (910, -850), (780, -850), w=10) + ringed(845, -850, 20, 8, 9) + shape((790, -760), (900, -760), (900, -680), w=9)
    s += many(star(x, y, r) for x, y, r in ((-800, 860, 40), (-600, 940, 24), (-860, 560, 24), (-300, 960, 22), (30, 960, 30), (-860, -420, 26), (-720, -560, 22))) + many(shape((x, y), (x + 26, y + 6), (x + 10, y + 26), w=6) for x, y in ((340, 420), (330, 220), (350, 20), (340, -160), (150, -460), (60, -560), (-20, -480)))
    return tall(s + ground(h), 4)


def youcantseehim():
    """He is very good. The people who chose the wallpaper came to say so."""
    h = span(4) / 2; s = []
    # the wallpaper: stripes with a flower in every other one, and all of it going on across him
    for i in range(15):
        x = -900 + 128 * i
        s += line((x, 980), (x, -560), w=5)
        s += many(put(many(ringed(17 * math.cos(a), 17 * math.sin(a), 11, 5, 6) for a in np.arange(5) * math.tau / 5) + line((0, -28), (0, -62), w=5), x + 64, y, 1.0) for y in ((820, 460, 100, -260) if i % 2 else (640, 280, -80, -440)) if x + 64 < 900 and not (-760 < x + 64 < -340 and 160 < y < 640))
    s += line((-932, -560), (932, -560), w=10) + line((-932, -600), (932, -600), w=8)
    # him, along a picture rail: back, belly, the crest, the eye in its cone, the tail in a coil
    s += soft((-420, 560), (-300, 440), (-60, 520), (200, 500), (440, 340), (560, 120), w=15) + soft((-430, 200), (-260, 130), (0, 90), (260, 90), (430, 20), w=15) + soft((-420, 560), (-520, 640), (-640, 560), (-800, 380), (-830, 280), (-700, 220), (-430, 200), w=15) + soft((-820, 320), (-700, 330), (-560, 290), w=11)
    s += ringed(-600, 430, 84, 13, 20) + ringed(-616, 424, 46, 9, 14) + ringed(-626, 420, 17, 8, 8) + ringed(-786, 380, 8, 6, 6)
    s += soft((560, 120), (660, -80), (700, -300), (560, -430), (400, -360), (400, -220), (510, -170), (580, -250), (510, -300), w=14) + soft((430, 20), (540, -120), (590, -180), w=10)
    s += line((-932, -40), (932, -40), w=13) + line((-932, -76), (932, -76), w=9)
    for x in (-300, 260):
        s += soft((x, 130), (x - 90, 60), (x - 20, -30), w=13) + soft((x + 90, 110), (x + 20, 50), (x + 60, -30), w=13) + soft((x - 40, -30), (x - 50, -110), (x, -120), w=10) + soft((x + 70, -30), (x + 90, -110), (x + 50, -124), w=10)
    # the tongue, a long way out and round a corner after the only fly in the house
    s += soft((-820, 300), (-890, 420), (-860, 720), (-600, 860), (-200, 820), (60, 700), w=11) + ringed(84, 690, 30, 11, 11) + ringed(170, 640, 16, 7, 8) + many(soft((170, 654), (170 + q * 40, 700), (170 + q * 14, 656), w=6) for q in SIDES)
    # the room below: the couple with the roll and the paste, the sofa, a standard lamp, the dog, who can see him
    s += ladder(-700, -868, -640, -330, 8) + put(man(.3, UP), -640, -500, 3.0) + shape((-560, -300), (-440, -300), (-440, -560), (-560, -560), w=9) + ringed(-440, -300, 20, 7, 9) + put(man(.1, OUT, "top"), -330, -868, 4.6) + put(dog(), 60, -868, 4.0, flip=True) + many(line((40 - 26 * i, -620 + 20 * i), (30 - 30 * i, -570 + 24 * i), w=6) for i in range(3))
    s += soft((300, -868), (290, -700), (360, -660), (400, -740), (720, -740), (760, -660), (830, -700), (820, -868), w=12) + soft((380, -700), (380, -500), (560, -470), (740, -500), (740, -700), w=11) + put(cat(), 560, -740, 2.4) + shape((-180, -640), (-120, -640), (-110, -740), (-190, -740), w=8)
    return tall(s + ground(h), 4)


def closeshave():
    """Round the corners is the difficult part."""
    h = span(4) / 2; s = []
    # him: the head, a lot of neck, whiskers, foam on one side, two tusks, a towel
    s += soft((-560, -300), (-590, 60), (-520, 420), (-360, 680), (-130, 780), (110, 700), (270, 440), (340, 80), (320, -300), w=15) + many(ringed(x, 500, 34, 11, 13) + ringed(x + 10, 508, 12, 7, 7) for x in (-290, 40)) + many(soft((x - 50, 570), (x, 600), (x + 50, 570), w=8) for x in (-290, 40)) + ringed(-125, 400, 46, 10, 14, .6)
    s += soft((-125, 370), (-200, 290), (-370, 280), (-440, 150), (-330, 40), (-170, 70), (-125, 150), (-80, 70), (80, 40), (190, 150), (120, 280), (-50, 290), (-125, 370), w=13) + many(ringed(x, y, 7, 5, 5) for x, y in ((-60, 200), (0, 160), (60, 210), (110, 150), (20, 230)))
    s += many(soft((60 + 40 * i, 130 - 14 * i), (170 + 40 * i, 60 - 20 * i), (250 + 34 * i, -60 - 10 * i), w=6) for i in range(4)) + many(soft((x, 60), (x - 14, -120), (x + 24, -300), (x + 50, -120), (x + 70, 60), w=12) for x in (-290, -30))
    # the lather: one side of him, the chin, one tusk
    s += many(soft(*[(x + 58 * math.cos(a), y + 48 * math.sin(a)) for a in np.arange(7) * math.tau / 7], closed=True, w=9) for x, y in ((-470, 200), (-400, 110), (-490, 90), (-430, 0), (-500, -30), (-350, 210), (-380, -90), (-460, -130)))
    # the razor in one flipper, the brush in the other
    s += soft((330, -160), (560, -120), (640, 60), (540, 130), (480, 20), (330, -20), w=13) + line((560, 100), (420, 270), w=13) + shape((350, 250), (450, 350), (420, 380), (320, 280), w=10) + soft((-570, -120), (-760, -60), (-840, 140), (-740, 190), (-660, 60), (-580, 40), w=13) + line((-790, 160), (-810, 270), w=13) + soft((-860, 270), (-880, 400), (-810, 460), (-740, 400), (-760, 270), closed=True, w=11) + many(line((-845 + 24 * i, 290), (-850 + 28 * i, 390), w=6) for i in range(4))
    # the towel round him, the basin, taps, a gull on the edge of it, a fish in the tooth mug
    s += soft((-620, -290), (-300, -360), (60, -360), (400, -290), w=13) + soft((-620, -290), (-660, -480), (-600, -520), w=11) + soft((400, -290), (430, -480), (370, -520), w=11) + many(line((-560 + 100 * i, -330 - 24 * math.sin(i / 9 * math.pi)), (-566 + 102 * i, -500), w=6) for i in range(10))
    s += soft((-840, -520), (-770, -700), (-520, -790), (520, -790), (770, -700), (840, -520), w=14) + line((-880, -520), (880, -520), w=14) + box(-130, -868, 130, -790, 12) + many(soft((q * 620, -520), (q * 620, -440), (q * 540, -430), (q * 530, -470), w=11) + line((q * 670, -420), (q * 570, -420), w=10) for q in SIDES) + gull(730, -470, 2.2) + box(480, -520, 580, -390, 9) + put(fish(), 530, -340, 1.5, turn=1.3)
    # the mirror over all of it with the penguin who holds it, bubbles, bits of blotting paper
    s += soft((560, 420), (520, 640), (600, 880), (740, 940), (870, 860), (910, 640), (860, 420), (710, 360), closed=True, w=13) + soft((590, 460), (570, 640), (630, 830), (740, 880), (840, 810), (860, 640), (820, 460), (710, 410), closed=True, w=7) + ringed(690, 640, 78, 8, 16) + many(ringed(x, 670, 9, 6, 6) for x in (665, 715)) + many(line((x, 610), (x + 4, 520), w=8) for x in (670, 706))
    s += line((710, 360), (710, 250), w=12) + soft((650, 250), (610, 60), (650, -110), (770, -110), (810, 60), (770, 250), closed=True, w=12) + many(ringed(x, 190, 9, 6, 6) for x in (690, 736)) + shape((700, 170), (730, 170), (714, 140), w=7) + soft((666, 160), (650, 40), (680, -100), w=7) + soft((760, 160), (780, 40), (750, -100), w=7) + line((650, -110), (640, -140), w=8) + line((770, -110), (780, -140), w=8) + line((600, -140), (860, -140), w=10) + line((730, -140), (730, -380), w=9)
    s += many(ringed(x, y, r, 6, 14) + soft((x - .6 * r, y + .2 * r), (x - .4 * r, y + .6 * r), (x, y + .7 * r), w=4) for x, y, r in ((-740, 640, 46), (-620, 780, 34), (-840, 820, 40), (-440, 880, 36), (-240, 930, 26), (330, 860, 40), (420, 720, 28), (-700, 520, 24), (160, 920, 28))) + many(put(man(.2, UP), x, -868, 1.5) for x in (-760, -680)) + put(mouse(), 720, -868, 2.0) + ladder(880, -868, 880, -540, 7, 50)
    return tall(s + ground(h), 4)


TALLSTOREY = {
    "Thatoneplease": thatoneplease, "Dryingweather": dryingweather, "Onlyforaminute": onlyforaminute, "Hewasinvited": hewasinvited, "Ithasmymoney": ithasmymoney,
    "Thistimeanet": thistimeanet, "Firstclasspost": firstclasspost, "Halfofitsgone": halfofitsgone, "Youcantseehim": youcantseehim, "Closeshave": closeshave,
}
