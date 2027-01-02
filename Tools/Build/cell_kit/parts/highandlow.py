"""Ten more tall pictures (see murals.py and standingroom.py), each one big thing from the floor of a cell to its roof: a dog on everything there is after a biscuit, a
toaster that has got it over the moon, a sandwich, an anteater with a straw, a rhinoceros on a pogo stick, a bottle that will not, an owl who can read the bottom
line, a wardrobe that has been opened, a tortoise's birthday cake, and a squirrel who did have a map."""
from __future__ import annotations

import math

import numpy as np

from .bigpictures import dog, sunny
from .crosssections import many
from .excursions import OUT, UP
from .friezes import bird, line, man, put, ringed, shape, soft, span
from .headroom import ground, ladder
from .murals import cloud, tall
from .outsides import gull, star
from .storeys import box
from .whereabouts import cat, hen, mouse

SIDES = (-1, 1)


def ripple(x0, x1, y, high, n, w=8):
    """A wavy line from x0 to x1."""
    return soft(*((x0 + (x1 - x0) * i / n, y + (high if i % 2 else -high)) for i in range(n + 1)), w=w)


def justtheonebiscuit():
    """She had put them where he could not possibly get at them. It took him until four."""
    h = span(4) / 2; s = []
    # what he has got it up on: a table, an armchair, a bath, a drum, three books
    s += line((-470, -520), (470, -520), w=14) + line((-470, -560), (470, -560), w=9) + line((-420, -560), (-440, -868), w=13) + line((420, -560), (440, -868), w=13) + soft((-430, -700), (0, -650), (430, -700), w=8)
    s += soft((-330, -516), (-350, -300), (-300, -230), (-250, -300), (-250, -400), (250, -400), (250, -300), (300, -230), (350, -300), (330, -516), w=13) + soft((-240, -290), (-230, -130), (0, -90), (230, -130), (240, -290), w=12) + line((-250, -330), (250, -330), w=8) + many(ringed(x, y, 9, 6, 7) for x, y in ((-110, -210), (0, -190), (110, -210), (-55, -260), (55, -260)))
    s += soft((-300, 110), (-270, -20), (-160, -74), (160, -74), (270, -20), (300, 110), w=13) + line((-330, 112), (330, 112), w=12) + soft((-200, -70), (-240, -96), (-250, -118), w=10) + soft((200, -70), (240, -96), (250, -118), w=10) + soft((250, 118), (260, 200), (330, 200), (330, 160), w=10)
    s += box(-170, 122, 170, 300, 12) + line((-170, 160), (170, 160), w=8) + line((-170, 262), (170, 262), w=8) + many(line((-170 + 68 * i, 164), (-136 + 68 * i, 258), (-102 + 68 * i, 164), w=7) for i in range(5)) + many(box(-150 + 24 * i, 306 + 40 * i, 130 - 14 * i, 342 + 40 * i, 9) for i in range(3))
    # the dog, stretched on his back toes, tail going, nose a finger under the shelf
    s += soft((-40, 440), (-110, 470), (-120, 560), (-80, 700), (-20, 800), (60, 850), w=14) + soft((70, 440), (110, 520), (130, 640), (180, 740), w=14) + soft((-40, 440), (-110, 424), (-20, 424), (-10, 470), w=11) + soft((70, 440), (10, 424), (110, 424), (118, 460), w=11) + soft((-120, 540), (-220, 560), (-260, 660), w=13) + many(soft((-300 - 24 * i, 600), (-310 - 24 * i, 660), (-290 - 24 * i, 710), w=6) for i in range(2))
    s += soft((60, 850), (110, 910), (210, 900), (320, 860), (330, 820), (260, 790), (180, 740), w=14) + ringed(326, 846, 17, 11, 9) + ringed(170, 860, 13, 9, 9) + soft((60, 850), (10, 830), (10, 740), (60, 760), w=11) + line((80, 750), (170, 700), w=11) + soft((190, 700), (300, 720), (390, 850), w=13) + soft((140, 640), (320, 650), (430, 840), w=13) + ringed(412, 858, 24, 9, 9)
    # the shelf with the jar on it, one biscuit in it; the cat beside the jar; who found the note
    s += line((420, 900), (900, 900), w=13) + many(line((x, 900), (x + 60, 830), w=9) for x in (520, 800)) + box(480, 906, 620, 1000, 10) + ringed(550, 940, 28, 8, 10) + put(cat(), 770, 906, .8, flip=True)
    s += put(man(.2, OUT), -760, -868, 4.4) + put(mouse(), 700, -862, 2.6, flip=True) + put(hen(), 760, 500, 2.2, flip=True) + line((640, 496), (900, 496), w=10) + many(line((x, 496), (x + 30, 440), w=8) for x in (680, 840)) + box(-900, 300, -640, 640, 11) + soft((-880, 350), (-800, 470), (-720, 400), (-660, 520), w=8) + ringed(-720, 570, 24, 7, 9)
    s += box(-880, -420, -700, -200, 9) + many(line((-860, -250 - 36 * i), (-720 - 30 * (i % 2), -250 - 36 * i), w=6) for i in range(4)) + many(ringed(x, y, 8, 6, 6) for x, y in ((500, 780), (470, 700), (560, 740), (610, -700), (560, -840))) + soft((600, 60), (700, 140), (820, 100), (900, 180), w=8) + box(580, -60, 900, 260, 11)
    return tall(s + ground(h), 4)


def setittofour():
    """It says that three is golden brown and that four is not advised."""
    h = span(4) / 2; s = []
    # the toaster, as wide as a house, two slots, a lever, a dial, its flex
    s += soft((-560, -780), (-590, -500), (-560, -300), (-440, -230), (440, -230), (560, -300), (590, -500), (560, -780), (-560, -780), w=15) + line((-380, -230), (-340, -190), (340, -190), (380, -230), w=10) + line((-300, -210), (300, -210), w=8) + box(-440, -868, -340, -786, 10) + box(340, -868, 440, -786, 10)
    s += line((520, -340), (520, -640), w=8) + box(490, -640, 640, -590, 11) + ringed(330, -640, 74, 12, 18) + line((330, -640), (374, -590), w=10) + many(line((330 + 92 * math.cos(a), -640 + 92 * math.sin(a)), (330 + 116 * math.cos(a), -640 + 116 * math.sin(a)), w=7) for a in np.linspace(-.6, 3.7, 8)) + soft((-590, -720), (-660, -760), (-650, -850), (-560, -856), w=10) + soft((-460, -420), (-470, -330), (-380, -290), w=7) + soft((-400, -700), (-100, -640), (180, -700), w=8) + many(line((-380 + 90 * i, -560), (-350 + 90 * i, -420), w=8) for i in range(6))
    # the slices going up: one just out, one with somebody holding on, one past the birds, one with a bite the moon has had
    def slice_(x, y, k, turn):
        return put(soft((-110, -120), (-120, 20), (-150, 60), (-130, 130), (-60, 150), (60, 150), (130, 130), (150, 60), (120, 20), (110, -120), (-110, -120), w=13 / k) + soft((-84, -94), (-92, 20), (-112, 70), (-90, 108), (90, 108), (112, 70), (92, 20), (84, -94), (-84, -94), w=7 / k) + many(ringed(u, v, 7, 6 / k, 6) for u, v in ((-40, 40), (30, -10), (-20, -50), (50, 60))), x, y, k, turn=turn)
    s += slice_(-120, 0, 1.15, .12) + slice_(210, 240, 1.05, -.45) + slice_(-260, 480, .95, .75) + slice_(120, 700, .85, -.25)
    s += put(man(.6, UP), 250, 362, 2.6, flip=True) + many(line((x, y), (x + dx, y - 110), w=8) for x, y, dx in ((-260, -120, -8), (-120, -170, 0), (20, -120, 8), (130, 60, -20), (330, 90, 10), (-380, 330, -20), (-210, 300, 10), (60, 530, -8), (190, 540, 8)))
    # the moon with butter on it; birds who had been flying there; the knife stuck in the ceiling; jam
    s += soft((560, 960), (430, 900), (390, 760), (450, 620), (590, 570), (500, 680), (500, 830), (600, 930), (560, 960), w=14) + ringed(470, 780, 14, 8, 8) + soft((446, 700), (480, 690), (506, 712), w=8) + many(put(bird(1.0, 1), x, y, 2.0, flip=f) for x, y, f in ((-640, 220, False), (-760, 330, False), (620, 260, True))) + many(star(x, y, r) for x, y, r in ((-700, 860, 40), (-480, 760, 26), (800, 900, 34), (780, 520, 24), (-820, 620, 22)))
    s += soft((-560, 1000), (-590, 900), (-540, 860), (-520, 1000), w=9) + cloud(-600, 60, 1.5) + cloud(700, 60, 1.6)
    # the kitchen: a man with a plate held out, a dog who has worked it out, a pot of jam with its lid off
    s += put(man(.3, ((20, 44), (38, 46))), -800, -868, 4.6) + box(-680, -650, -560, -632, 7) + put(dog(), 800, -868, 2.6, flip=True) + box(680, -560, 860, -380, 11) + line((660, -560), (900, -560), w=11) + many(line((x, -560), (x, -640), w=8) for x in (690, 880)) + soft((690, -470), (740, -440), (800, -480), (850, -450), w=8) + ringed(770, -330, 40, 9, 12, .4)
    return tall(s + ground(h), 4)


def notsomuchmustard():
    """You start it at the edge, and somebody else starts it at the other edge."""
    h = span(4) / 2; s = []
    # from the plate up: bread, lettuce, tomato, cheese with holes, ham, egg, cucumber, a fish, bread, and a flag on a stick with an olive
    s += soft((-620, -790), (-560, -850), (560, -850), (620, -790), w=14) + line((-640, -788), (640, -788), w=11)
    s += soft((-430, -780), (-480, -700), (-430, -630), (430, -630), (480, -700), (430, -780), w=14) + many(ringed(x, y, 9, 6, 7) for x, y in ((-300, -710), (-120, -690), (60, -730), (220, -690), (340, -720)))
    s += ripple(-520, 520, -585, 24, 17, 12) + ripple(-510, 510, -548, 16, 15, 8)
    s += many(ringed(x, -480, 62, 12, 18, .72) + line((x - 40, -480), (x + 40, -480), w=7) + line((x, -510), (x, -450), w=7) for x in (-330, -110, 110, 330)) + line((-470, -416), (470, -400), (470, -340), (-470, -350), (-470, -416), w=13) + line((300, -345), (390, -440), (470, -400), w=11) + many(ringed(x, y, r, 8, 10) for x, y, r in ((-330, -384, 20), (-120, -378, 24), (90, -374, 18), (230, -370, 14)))
    s += soft((-500, -290), (-420, -240), (-300, -300), (-160, -240), (0, -300), (160, -240), (300, -300), (420, -240), (510, -290), w=14) + soft((-500, -250), (-420, -200), (-300, -256), (-160, -200), (0, -256), (160, -200), (300, -256), (420, -200), (510, -250), w=9)
    s += many(ringed(x, -110, 78, 12, 18, .72) + ringed(x + 8, -110, 34, 9, 12, .8) for x in (-300, -90, 120, 320)) + many(ringed(x, 0, 60, 10, 16, .62) + many(ringed(x + 24 * math.cos(a), 24 * .62 * math.sin(a), 6, 5, 5) for a in np.arange(5) * math.tau / 5) for x in (-390, -240, -90, 60, 210, 360))
    s += soft((-470, 110), (-300, 190), (100, 190), (330, 120), (450, 190), (430, 110), (450, 40), (330, 100), (100, 50), (-300, 50), (-470, 110), w=13) + ringed(-380, 124, 14, 9, 9) + soft((-310, 170), (-280, 120), (-310, 70), w=8) + many(soft((-200 + 90 * i, 150), (-180 + 90 * i, 120), (-200 + 90 * i, 90), w=7) for i in range(5))
    s += ripple(-520, 520, 236, 22, 15, 11) + soft((-440, 270), (-500, 350), (-420, 480), (-200, 540), (200, 540), (420, 480), (500, 350), (440, 270), (-440, 270), w=14) + many(ringed(x, y, 10, 6, 7, .6) for x, y in ((-300, 440), (-180, 490), (-60, 450), (70, 500), (190, 450), (300, 460), (10, 390)))
    s += line((0, 540), (0, 960), w=13) + ringed(0, 640, 62, 12, 16) + ringed(0, 640, 20, 8, 9) + shape((8, 950), (260, 900), (8, 830), w=12) + line((40, 890), (150, 898), w=8)
    # mustard down one side; a mouth of each kind at each edge of it
    s += soft((470, -350), (500, -420), (470, -500), (510, -560), w=11) + soft((-932, -120), (-800, -40), (-640, -110), (-560, -10), (-640, 40), (-560, 90), (-700, 150), (-860, 170), (-932, 260), w=14) + ringed(-790, 80, 22, 10, 11) + soft((-932, -420), (-780, -430), (-560, -330), (-640, -250), (-560, -170), (-700, -190), (-932, -180), w=14) + many(line((x, y), (x + 16, y + d), (x + 34, y), w=8) for x, y, d in ((-700, -106, -40), (-650, -104, -36), (-720, -196, 40), (-660, -196, 36)))
    s += put(dog(), 760, -868, 3.0, flip=True) + soft((690, -790), (660, -700), (690, -640), w=7) + ladder(580, -868, 640, 300, n=13) + put(man(.4, UP), 700, 200, 3.4, flip=True) + soft((520, 200), (600, 240), (640, 330), w=9) + many(put(bird(1.0, 0), x, y, 1.9, flip=f) for x, y, f in ((-260, 560, False), (300, 540, True)))
    s += put(mouse(), -820, -862, 2.4) + many(ringed(x, y, 9, 6, 6) for x, y in ((-760, -640), (-700, -720), (-600, -690), (640, -830))) + sunny(660, 760, 90) + cloud(-640, 700, 1.7) + cloud(-420, 880, 1.1)
    return tall(s + ground(h), 4)


def withastraw():
    """He does not need the straw. They were quite cross about it, so he holds the straw."""
    h = span(4) / 2; s = []
    # the glass, ribbed, on its foot, the milk half way, a ball of ice cream, a wafer, a cherry
    s += line((80, -868), (500, -868), w=12) + soft((80, -866), (200, -800), (250, -720), (250, -640), w=13) + soft((500, -866), (380, -800), (330, -720), (330, -640), w=13) + soft((250, -640), (140, -500), (90, -100), (30, 380), w=15) + soft((330, -640), (440, -500), (490, -100), (550, 380), w=15) + ringed(290, 384, 262, 12, 30, .15) + many(soft((290 + 40 * i, -600), (290 + 66 * i, -200), (290 + 88 * i, 80), w=8) for i in (-1.4, 0, 1.4)) + ripple(76, 504, 110, 14, 8, 11)
    s += soft((60, 420), (90, 600), (240, 660), (340, 600), (360, 440), w=14) + soft((330, 560), (440, 590), (520, 500), (524, 420), w=13) + ringed(250, 712, 44, 12, 14) + soft((262, 752), (290, 850), (360, 890), w=9) + shape((400, 580), (560, 860), (650, 800), (480, 530), w=11) + line((450, 640), (520, 590), w=7) + line((490, 710), (570, 660), w=7) + line((530, 780), (610, 730), w=7) + many(ringed(x, y, 10, 7, 7) for x, y in ((210, 0), (330, -60), (260, -160), (360, 30), (230, -300), (310, -380)))
    # the straw, striped, held out of the way; the nose going over the rim and all of the way down
    s += line((420, 240), (700, 930), w=11) + line((470, 230), (750, 910), w=11) + many(line((590 + 36 * i, 650 + 90 * i), (640 + 34 * i, 690 + 84 * i), w=7) for i in range(3))
    s += soft((-560, 560), (-440, 690), (-280, 700), (-120, 620), (40, 470), (150, 260), (200, 20), (240, -240), w=15) + soft((-520, 380), (-380, 440), (-220, 480), (-80, 410), (30, 250), (110, 20), (190, -240), w=15) + soft((190, -240), (210, -270), (240, -240), w=10) + soft((215, -270), (230, -400), (300, -470), (270, -560), w=8) + ringed(-360, 590, 20, 11, 10) + soft((-560, 560), (-640, 680), (-570, 740), (-490, 650), w=12)
    # the rest of him, on a stool: a sloping back, a bib of dark, big claws, a tail like a broom
    s += soft((-560, 560), (-740, 380), (-820, 60), (-780, -220), w=15) + soft((-520, 380), (-420, 180), (-400, -100), (-430, -240), w=15) + soft((-740, 340), (-600, 200), (-420, 180), w=9) + soft((-780, 220), (-620, 60), (-410, 40), w=9) + soft((-780, -220), (-640, -270), (-430, -240), w=12) + line((-820, -270), (-380, -270), w=13) + line((-780, -270), (-840, -868), w=11) + line((-420, -270), (-360, -868), w=11) + line((-810, -580), (-390, -580), w=9)
    s += soft((-460, 260), (-240, 180), (0, 200), w=13) + soft((-430, 160), (-240, 90), (10, 130), w=13) + many(soft((0, 194 - 22 * i), (60, 190 - 26 * i), (78, 160 - 28 * i), w=9) for i in range(3)) + soft((-440, -250), (-260, -290), (-200, -440), w=13) + soft((-500, -272), (-330, -360), (-290, -470), w=13) + many(soft((-290 + 30 * i, -470), (-240 + 34 * i, -500), (-226 + 34 * i, -540), w=8) for i in range(3))
    s += soft((-800, -120), (-920, -300), (-900, -560), (-860, -700), w=13) + many(soft((-880, -360 - 60 * i), (-930, -420 - 60 * i), (-926, -470 - 60 * i), w=7) for i in range(5))
    # the counter behind: somebody in a paper hat with the bill, a row of ants along the rim with straws of their own
    s += put(man(.1, OUT), 700, -868, 4.4, flip=True) + shape((640, -520), (760, -520), (740, -470), (660, -470), w=8) + box(590, -690, 650, -600, 7) + ringed(500, 424, 9, 7, 6) + ringed(520, 428, 12, 7, 7) + line((524, 440), (536, 470), w=5) + many(ringed(-120 + 74 * i, -846, 12, 7, 7) + ringed(-142 + 74 * i, -844, 9, 6, 6) + line((-120 + 74 * i, -834), (-110 + 74 * i, -770), w=6) for i in range(3))
    s += box(-300, 800, 80, 960, 11) + many(line((-270, 926 - 36 * i), (-60 - 40 * (i % 2), 926 - 36 * i), w=6) + line((0, 926 - 36 * i), (50, 926 - 36 * i), w=6) for i in range(4)) + star(-700, 880, 40) + star(840, 520, 30) + star(-840, 720, 22)
    return tall(s + ground(h), 4)


def mindthecarpet():
    """It was on the box that it takes up to sixty kilos. He had thought that it meant at a time."""
    h = span(4) / 2; s = []
    # the stick: a foot, a spring squashed as flat as it goes, a bar for the feet, up between the knees to the handles
    s += line((-60, -868), (60, -868), w=14) + line((-26, -860), (-26, -760), w=10) + line((26, -860), (26, -760), w=10) + many(soft((-80, -748 + 44 * i), (0, -774 + 44 * i), (80, -748 + 44 * i), (0, -722 + 44 * i), (-80, -748 + 44 * i), w=10) for i in range(7)) + line((-110, -440), (110, -440), w=13) + line((-250, -400), (250, -400), w=15) + line((-22, -400), (-22, 190), w=11) + line((22, -400), (22, 190), w=11) + line((-300, 210), (300, 210), w=15) + many(line((e * 300, 190), (e * 300, 232), w=11) for e in SIDES)
    # the rhinoceros from the front: feet on the bar, knees out, a belly, arms out to the handles, a face that is all horn
    s += many(soft((e * 60, -390), (e * 250, -390), (e * 260, -310), (e * 210, -270), w=13) + soft((e * 210, -290), (e * 420, -160), (e * 380, 60), w=15) + soft((e * 60, -380), (e * 90, -250), (e * 230, -120), (e * 170, -40), w=12) + many(soft((e * (90 + 54 * i), -390), (e * (116 + 54 * i), -362), (e * (142 + 54 * i), -390), w=7) for i in range(3)) for e in SIDES)
    s += many(soft((e * 380, 60), (e * 430, 260), (e * 380, 440), (e * 260, 540), w=15) + soft((e * 400, 350), (e * 560, 300), (e * 500, 160), (e * 320, 170), w=13) + soft((e * 380, 250), (e * 450, 260), (e * 420, 230), (e * 320, 246), w=10) for e in SIDES) + soft((-330, 40), (-150, -40), (150, -40), (330, 40), w=9) + many(soft((-300, 330 - 70 * i), (-200, 300 - 70 * i), (-120, 320 - 70 * i), w=7) + soft((300, 330 - 70 * i), (200, 300 - 70 * i), (120, 320 - 70 * i), w=7) for i in range(2))
    s += soft((-260, 540), (-280, 720), (-160, 860), (0, 890), (160, 860), (280, 720), (260, 540), (180, 420), (0, 370), (-180, 420), (-260, 540), w=15) + soft((-70, 560), (-50, 700), (0, 900), (50, 700), (70, 560), w=14) + soft((-40, 700), (0, 690), (40, 700), w=8) + soft((-50, 740), (0, 800), (50, 740), w=9) + many(ringed(e * 160, 690, 30, 10, 12) + ringed(e * 160, 678, 11, 8, 7) + line((e * 110, 760), (e * 220, 742), w=9) + ringed(e * 84, 460, 20, 9, 9) + soft((e * 210, 830), (e * 250, 980), (e * 350, 960), (e * 300, 800), w=13) + soft((e * 250, 850), (e * 280, 920), (e * 310, 880), w=7) for e in SIDES) + soft((-90, 410), (0, 390), (90, 410), w=9)
    # where he has been: holes in the floor, a hole in the ceiling, plaster, the chandelier; those downstairs with a broom
    s += many(soft((x - 90, -868), (x - 50, -900), (x + 40, -896), (x + 90, -868), w=9) + line((x - 90, -868), (x - 120, -830), w=7) + line((x + 90, -868), (x + 130, -826), w=7) for x in (-640, -340, 420)) + many(soft((x0, -850), (0.5 * (x0 + x1), top), (x1, -850), w=6) for x0, x1, top in ((-640, -350, -500), (-330, -80, -620)))
    s += line((-932, 960), (-420, 960), (-380, 900), (-340, 990), w=11) + line((932, 960), (480, 960), (440, 890), (400, 990), w=11) + many(shape((x, y), (x + 40, y + 16), (x + 26, y - 26), w=8) for x, y in ((-460, 760), (-520, 560), (440, 720), (520, 520), (-560, 860))) + soft((680, 960), (690, 800), w=8) + soft((560, 720), (690, 640), (820, 720), w=11) + many(line((x, y), (x, y + 70), w=9) + soft((x - 14, y + 76), (x, y + 116), (x + 14, y + 76), w=7) for x, y in ((566, 730), (650, 660), (730, 660), (814, 730))) + ringed(690, 800, 26, 8, 10)
    s += put(cat(), -760, 330, 2.6) + line((-920, 326), (-620, 326), w=11) + many(line((x, 326), (x + 26, 270), w=8) for x in (-880, -690)) + put(man(.3, UP), 760, -868, 4.4, flip=True) + put(mouse(), -820, -862, 2.4) + box(-900, -420, -680, -120, 11) + soft((-870, -360), (-800, -240), (-720, -320), w=8) + many(soft((x, y), (x + 26, y + 40), (x, y + 80), w=7) for x, y in ((-600, 100), (-570, 100), (590, 60), (620, 60))) + star(680, -60, 34) + star(-660, 640, 24)
    return tall(s + ground(h), 4)


def giveitabang():
    """There is plenty left in it. There has been plenty left in it since the spring."""
    h = span(4) / 2; s = []
    # the bottle, upside down, neck to a plate of chips: shoulders, a label the wrong way up, ridges, the foot of it in the clouds
    s += line((-80, -420), (-80, -260), w=14) + line((80, -420), (80, -260), w=14) + soft((-80, -260), (-100, -140), (-250, -40), (-290, 120), w=15) + soft((80, -260), (100, -140), (250, -40), (290, 120), w=15) + line((-290, 120), (-290, 800), w=15) + line((290, 120), (290, 800), w=15) + soft((-290, 800), (-280, 870), (-220, 880), (220, 880), (280, 870), (290, 800), w=14) + line((-96, -420), (96, -420), w=13) + line((-90, -380), (90, -380), w=9) + line((-90, -300), (90, -300), w=9) + many(line((x, -10), (x, 90), w=7) for x in (-180, -90, 0, 90, 180))
    s += box(-250, 200, 250, 640, 12) + box(-220, 230, 220, 610, 7) + ringed(0, 420, 110, 13, 22) + soft((-30, 316), (-50, 280), (0, 296), (50, 280), (30, 316), w=9) + soft((-70, 460), (0, 500), (70, 460), w=8) + many(line((-190 + 30 * (i % 2), 588 - 24 * i), (190 - 30 * (i % 2), 588 - 24 * i), w=6) for i in range(2)) + line((-150, 262), (150, 262), w=8) + soft((-286, 720), (-120, 700), (80, 740), (286, 716), w=9)
    s += soft((-40, -424), (-44, -470), (0, -500), (44, -470), (40, -424), w=12)
    # the plate, the chips, a fish that has been waiting
    s += soft((-420, -760), (-340, -850), (340, -850), (420, -760), w=14) + line((-450, -756), (450, -756), w=11) + many(shape((x, y), (x + dx, y + 170), (x + dx + 34, y + 164), (x + 34, y - 4), w=9) for x, y, dx in ((-280, -748, -60), (-210, -748, 30), (-130, -748, -40), (-60, -748, 50), (30, -748, -30), (120, -748, 60), (190, -748, -20), (240, -748, 70))) + soft((-200, -600), (-60, -560), (60, -590), (190, -560), w=8)
    # them: one with a hammer on top, one with a shoulder to it, one up inside the neck with a knife, one asleep, a dog with a napkin
    s += put(man(.4, UP), -120, 886, 1.6) + line((-70, 1004), (-20, 1010), w=10) + put(man(.4, ((20, 44), (34, 60))), -400, 340, 3.8) + ladder(-440, -868, -440, 330, n=13, w=90) + ladder(420, -868, 340, 560, n=15, w=80) + put(man(.3, OUT), 440, 420, 3.6, flip=True) + line((340, 580), (300, 600), w=9)
    s += put(man(0, UP), 190, -510, 2.4, flip=True) + line((130, -340), (70, -430), w=9) + line((160, -512), (360, -512), w=10) + put(dog(), -780, -868, 2.8) + shape((-700, -740), (-660, -760), (-720, -800), w=8) + put(man(.1, OUT), 800, -868, 4.0, flip=True) + soft((740, -620), (700, -560), (740, -500), w=7)
    s += many(soft((x, y), (x + 30, y + 34), (x + 6, y + 70), w=7) for x, y in ((-350, 640), (330, 680), (-360, 760), (340, 800))) + box(640, 640, 900, 900, 12) + line((770, 640), (770, 900), w=8) + line((640, 770), (900, 770), w=8) + cloud(-660, 800, 1.6) + put(cat(), -760, 246, 2.4) + line((-920, 242), (-620, 242), w=11) + many(line((x, 242), (x + 26, 186), w=8) for x in (-880, -690)) + ringed(740, 130, 90, 11, 18) + line((740, 130), (740, 190), w=9) + line((740, 130), (790, 110), w=9) + many(line((740 + 76 * math.cos(a), 130 + 76 * math.sin(a)), (740 + 64 * math.cos(a), 130 + 64 * math.sin(a)), w=6) for a in np.arange(12) * math.tau / 12)
    return tall(s + ground(h), 4)


def thebottomline():
    """He can read the bottom line, and the name of the printer, and what they are having downstairs."""
    h = span(4) / 2; s = []
    # the owl in the chair: tufts, a disc for each eye with a frame round it full of lenses, a beak, a front in scallops
    s += soft((-640, 520), (-760, 200), (-780, -200), (-640, -480), w=15) + soft((-60, 520), (60, 200), (80, -200), (-60, -480), w=15) + soft((-640, 520), (-700, 760), (-560, 680), (-350, 700), (-140, 680), (0, 760), (-60, 520), w=15)
    s += many(ringed(x, 480, 130, 14, 26) + ringed(x, 480, 96, 9, 20) + ringed(x + 16, 480, 46, 13, 14) + many(line((x + 104 * math.cos(a), 480 + 104 * math.sin(a)), (x + 122 * math.cos(a), 480 + 122 * math.sin(a)), w=6) for a in np.arange(14) * math.tau / 14) for x in (-490, -210)) + line((-370, 500), (-330, 500), w=12) + shape((-390, 390), (-310, 390), (-350, 280), w=13) + line((-610, 520), (-690, 560), w=10) + line((-90, 520), (-10, 560), w=10)
    s += many(soft((-610 + 104 * i + 52 * (j % 2), 180 - 92 * j), (-560 + 104 * i + 52 * (j % 2), 130 - 92 * j), (-506 + 104 * i + 52 * (j % 2), 180 - 92 * j), w=8) for j in range(6) for i in range(5 - j % 2)) + soft((-740, 240), (-690, -60), (-740, -380), w=10) + soft((40, 240), (-10, -60), (40, -380), w=10)
    s += many(line((x + 34 * i, -480), (x + 46 * i, -560), w=12) for x in (-480, -220) for i in (-1, 0, 1)) + line((-700, -566), (0, -566), w=14) + line((-350, -566), (-350, -790), w=16) + soft((-520, -868), (-460, -800), (-350, -790), (-240, -800), (-180, -868), w=13) + soft((-800, -300), (-880, -400), (-860, -566), (-700, -566), w=12) + soft((-60, -480), (120, -500), (130, -566), w=11)
    # the chart, from a letter as big as a door to a line for ants
    s += box(270, -330, 880, 940, 14) + box(300, -300, 850, 910, 7) + line((575, 940), (575, 1000), w=9) + line((500, 720), (500, 880), (650, 880), w=16) + line((500, 720), (650, 720), w=16) + line((500, 800), (620, 800), w=14)
    for y, k, n in ((560, 1.0, 2), (430, .72, 3), (320, .54, 5), (232, .40, 7), (164, .28, 9), (112, .19, 12)):
        for i in range(n):
            x = 575 + (i - (n - 1) / 2) * 460 / (n + .4); g = (line((-50, -50), (-50, 50), (30, 50), (44, 20), (20, 0), (-50, 0), w=1), line((-50, 50), (50, 50), w=1) + line((0, 50), (0, -50), w=1), line((-46, -50), (-46, 50), (46, -50), (46, 50), w=1), line((46, 50), (-46, 50), (-46, -50), (46, -50), w=1) + line((-46, 0), (30, 0), w=1), line((-50, 50), (0, -50), (50, 50), w=1))[(i * 3 + n) % 5]
            s += put([(p, c, w * max(6, 14 * k) / k * k) for p, c, w in g], x, y, k)
    s += many(line((330, 60 - 24 * i), (820 - 40 * (i % 3), 60 - 24 * i), w=5) for i in range(5)) + put(mouse(), 420, -230, 1.6) + many(ringed(x, -200, 7, 6, 6) for x in (560, 590, 620, 650, 680)) + line((330, -236), (820, -236), w=7)
    # the optician on steps with a pointer; a mole waiting, with a stick; the drawer of glasses
    s += put(man(.2, UP), 560, -868, 5.0, flip=True) + line((430, -498), (560, -380), w=8) + soft((790, -868), (760, -740), (800, -640), (870, -640), (900, -740), (880, -868), w=13) + shape((770, -690), (690, -700), (766, -720), w=9) + many(ringed(x, -676, 20, 8, 10) for x in (790, 836)) + line((740, -868), (700, -640), w=8)
    s += many(ringed(x - 34, y, 26, 8, 10) + ringed(x + 34, y, 26, 8, 10) + line((x - 8, y), (x + 8, y), w=7) for x, y in ((-840, 860), (-640, 900), (-440, 860), (-240, 900), (-40, 860))) + line((-920, 816), (120, 816), w=11) + star(150, 560, 26) + star(130, 0, 20) + star(-860, 640, 24) + star(170, -260, 18)
    return tall(s + ground(h), 4)


def shutitquickly():
    """She said hang your coat up in the wardrobe, and he said that he did not like to."""
    h = span(4) / 2; s = []
    # the wardrobe: a top with a curl on it, two doors thrown open, a drawer, round feet
    s += line((-440, -640), (-440, 700), w=15) + line((440, -640), (440, 700), w=15) + line((-500, 700), (500, 700), w=14) + line((-500, 740), (500, 740), w=10) + soft((-500, 744), (-300, 800), (-120, 780), (-60, 880), (0, 910), (60, 880), (120, 780), (300, 800), (500, 744), w=13) + ringed(0, 840, 28, 9, 11) + line((-440, -640), (440, -640), w=14) + line((-440, -800), (440, -800), w=14) + many(line((e * 440, -640), (e * 440, -800), w=14) + ringed(e * 200, -720, 24, 10, 10) + soft((e * 400, -800), (e * 440, -834), (e * 400, -868), (e * 340, -834), (e * 360, -800), w=11) for e in SIDES)
    s += many(shape((e * 440, 700), (e * 800, 790), (e * 800, -760), (e * 440, -640), w=14) + shape((e * 500, 620), (e * 740, 676), (e * 740, 160), (e * 500, 150), w=8) + shape((e * 500, 60), (e * 740, 64), (e * 740, -640), (e * 500, -560), w=8) + ringed(e * 770, 0, 18, 9, 9) for e in SIDES) + line((-430, 580), (430, 580), w=11)
    # what is in it: coats on hangers, a bear in one of them, a sailor, a lamp post in snow a long way back, eyes, an octopus' arm
    for x, k in ((-350, 1.0), (300, 1.0)):
        s += soft((x, 580), (x + 16, 610), (x - 10, 624), w=8) + line((x, 580), (x, 550), w=8) + line((x - 80, 500), (x, 550), (x + 80, 500), w=9) + line((x - 80, 500), (x - 90, 40), w=12) + line((x + 80, 500), (x + 90, 40), w=12) + ripple(x - 90, x + 90, 40, 10, 5, 10) + line((x, 550), (x, 50), w=7) + many(ringed(x + 18, 420 - 90 * i, 9, 6, 7) for i in range(4)) + soft((x - 80, 480), (x - 104, 330), (x - 88, 220), w=9)
    s += soft((-190, -630), (-220, -200), (-180, 120), (-120, 230), w=15) + soft((190, -630), (220, -200), (180, 120), (120, 230), w=15) + soft((-120, 230), (-170, 330), (-120, 450), (0, 490), (120, 450), (170, 330), (120, 230), (0, 180), (-120, 230), w=15) + many(ringed(e * 130, 460, 36, 11, 12) + ringed(e * 56, 370, 15, 10, 9) + soft((e * 180, 90), (e * 280, -60), (e * 200, -200), (e * 90, -160), w=13) + soft((e * 90, 210), (e * 60, 60), (0, -30), w=10) for e in SIDES) + ringed(0, 290, 66, 11, 16, .75) + ringed(0, 322, 22, 11, 9, .7) + line((0, 300), (0, 268), w=8) + line((0, -30), (0, -600), w=9) + many(ringed(34, -120 - 110 * i, 13, 8, 8) for i in range(4))
    s += line((-330, -634), (-330, -260), w=11) + shape((-370, -260), (-290, -260), (-276, -160), (-384, -160), w=9) + line((-390, -150), (-330, -110), (-270, -150), w=9) + many(ringed(x, y, 6, 5, 6) for x, y in ((-400, -60), (-280, -40), (-250, -320), (-400, -360), (-360, -440), (-260, -480))) + many(ringed(x, y, 14, 8, 8) for x, y in ((290, -120), (340, -120), (270, -340), (310, -340), (360, -480), (396, -480))) + soft((430, -560), (330, -600), (280, -500), (320, -440), w=11)
    # what has come out: a moth, a great many shoes, an umbrella, a skeleton key, the boy with his coat still on
    s += put(man(.3, OUT), -680, -868, 4.2) + many(soft((x, -868), (x + 4, -820), (x + 40, -820), (x + 60, -846), (x + 110, -850), (x + 112, -868), (x, -868), w=9) for x in (-420, -270, -100, 80, 250, 520)) + line((640, -868), (560, -620), w=9) + soft((560, -620), (600, -560), (680, -590), (690, -640), w=11) + shape((560, -620), (690, -640), (650, -860), w=9)
    s += put(soft((0, 0), (-90, 90), (-120, 20), (-60, -30), (0, 0), (60, -30), (120, 20), (90, 90), (0, 0), w=9) + soft((-6, 30), (0, 54), (0, -40), w=9) + line((0, 40), (-20, 86), w=6) + line((0, 40), (22, 86), w=6), 660, 900, 1.0) + put(cat(), 820, -868, 2.4, flip=True) + soft((-900, 860), (-820, 940), (-700, 900), w=8) + star(-820, 960, 22) + star(860, 860, 26) + ringed(-700, 900, 20, 8, 9)
    return tall(s + ground(h), 4)


def makeawish():
    """He is a hundred and fifty. The first ones will have to be done again by the time they have lit the last."""
    h = span(4) / 2; s = []
    # the cake: five tiers, icing hanging off every one, candles standing round the edge of each
    Y = (-868, -520, -200, 100, 370, 600); W = (560, 450, 345, 245, 150)
    for i, w in enumerate(W):
        y0, y1 = Y[i], Y[i + 1]; n = 2 * (6 - i); s += line((-w, y0), (-w, y1), w=14) + line((w, y0), (w, y1), w=14) + line((-w, y1), (w, y1), w=13) + soft(*((-w + 2 * w * j / (2 * n), y1 - (18 if j % 2 == 0 else 74 + 14 * (j % 3))) for j in range(2 * n + 1)), w=11) + (soft(*((-w + 2 * w * j / 8, y0 + (76 if j % 2 == 0 else 44)) for j in range(9)), w=9) if i % 2 == 0 else many(ringed(-w + 2 * w * (j + .5) / 7, y0 + 60, 18, 8, 10) for j in range(7)))
        edge = [x for e in SIDES for x in np.linspace(e * (w - 24), e * ((W[i + 1] if i < 4 else 0) + 26), 3 if i < 4 else 2)]
        s += many(line((x - 9, y1), (x - 9, y1 + 92), (x + 9, y1 + 92), (x + 9, y1), w=6) + soft((x, y1 + 96), (x - 17, y1 + 124), (x, y1 + 160), (x + 17, y1 + 124), (x, y1 + 96), w=8) for x in edge)
    # the tortoise on top in a paper hat, breath already drawn, cheeks out
    s += soft((-116, 716), (-150, 780), (-90, 880), (20, 890), (90, 800), (96, 716), (-116, 716), w=14) + many(soft((x, 722), (x - 10, 800), (x + 6, 880), w=7) for x in (-50, 20)) + soft((-140, 780), (-20, 800), (94, 780), w=7) + soft((90, 740), (170, 760), (210, 850), w=12) + soft((90, 790), (140, 810), (160, 880), w=12) + soft((160, 880), (170, 940), (250, 940), (290, 890), (250, 850), (210, 850), w=13) + ringed(214, 904, 10, 8, 8) + shape((160, 940), (190, 1010), (240, 944), w=9) + many(line((310 + 14 * i, 890 - 30 * i), (400 + 20 * i, 880 - 60 * i), w=6) for i in range(3))
    # those who are lighting them: ladders each side, a fireman with a hose at the ready, everybody in hats, a present with air holes in it
    s += ladder(-860, -868, -600, 60, n=11, w=80) + put(man(.3, UP), -590, 60, 3.6) + line((-500, 330), (-470, 380), w=8) + ladder(800, -868, 520, -140, n=9, w=80) + put(man(.3, UP), 610, -140, 3.6, flip=True) + soft((560, 130), (520, 170), (470, 160), w=8)
    s += put(man(.2, OUT), 850, -868, 3.8, flip=True) + soft((740, -690), (690, -700), (660, -660), w=11) + put(hen(), -760, -868, 2.4) + shape((-722, -770), (-706, -700), (-680, -770), w=7) + box(620, -868, 760, -760, 10) + line((690, -868), (690, -760), w=7) + soft((690, -760), (650, -710), (690, -730), (730, -710), (690, -760), w=8) + many(ringed(x, y, 8, 5, 6) for x, y in ((650, -810), (730, -830), (655, -845), (725, -790)))
    s += many(soft((x, y), (x + d, y - 60), (x - d, y - 120), (x + d, y - 180), w=7) for x, y, d in ((-820, 960, 20), (-560, 980, -20), (560, 980, 20), (820, 960, -20))) + many(ringed(x, y, 44, 10, 14, 1.2) + soft((x, y - 54), (x + 14, y - 130), (x - 6, y - 210), w=6) for x, y in ((-720, 640), (-600, 740), (680, 640), (800, 520))) + put(cat(), 800, 40, 2.0, flip=True) + line((680, 36), (920, 36), w=10)
    return tall(s + ground(h), 4)


def itwasbyatree():
    """He has got it written down that it was by a tree."""
    h = span(4) / 2; s = []
    # the tail first, since it is most of him: up behind and over at the top in a curl
    s += soft((-250, -740), (-560, -700), (-780, -420), (-800, 0), (-700, 420), (-680, 700), (-540, 900), (-320, 920), (-200, 780), (-260, 640), (-380, 640), (-420, 720), w=15) + soft((-260, -420), (-420, -360), (-500, -100), (-420, 200), (-360, 400), (-260, 560), w=14) + many(soft((-500 - 16 * i, -560 + 210 * i), (-620, -440 + 210 * i), (-640 + 10 * i, -300 + 210 * i), w=8) for i in range(5)) + soft((-600, 700), (-500, 820), (-360, 850), w=8)
    # the squirrel, sitting: a back, a pale front, haunches, long feet; ears with brushes on, cheeks with something in them
    s += soft((-240, 380), (-300, 160), (-290, -200), (-330, -480), (-260, -760), w=15) + soft((160, 300), (230, 120), (210, -160), (250, -420), w=15) + soft((-60, 260), (-100, -40), (-80, -420), (-20, -620), w=9) + soft((-190, -300), (0, -260), (140, -420), (130, -640), (0, -780), w=14) + soft((250, -420), (330, -560), (280, -720), (180, -790), w=13) + soft((-280, -760), (-200, -868), (220, -868), (260, -830), (180, -790), (0, -780), w=13) + soft((180, -790), (320, -790), (440, -840), (420, -868), (220, -868), w=12)
    s += soft((-240, 380), (-280, 520), (-200, 700), (0, 760), (180, 680), (270, 520), (330, 470), (320, 400), (230, 360), (160, 300), (-60, 270), (-240, 380), w=15) + soft((-180, 700), (-230, 860), (-160, 960), (-90, 840), (-60, 750), w=13) + soft((40, 750), (60, 870), (130, 960), (160, 830), (130, 710), w=13) + many(line((x, y), (x + d, y + 50), w=7) for x, y, d in ((-160, 950, -26), (-156, 954, 4), (128, 950, -4), (132, 948, 26))) + ringed(90, 570, 42, 13, 14) + ringed(100, 576, 17, 11, 9) + soft((30, 650), (90, 680), (150, 650), w=9) + ringed(320, 440, 20, 12, 9) + soft((280, 380), (180, 350), (130, 400), (170, 460), w=10) + many(line((250, 430 - 12 * i), (400, 440 - 34 * i), w=5) for i in range(3))
    # the map, held open in both hands, and every tree on it is marked
    s += shape((250, 260), (430, 200), (610, 260), (800, 200), (800, -160), (610, -100), (430, -160), (250, -100), w=13) + line((430, 200), (430, -160), w=7) + line((610, 260), (610, -100), w=7) + many(ringed(x, y + 20, 17, 7, 8) + line((x, y + 4), (x, y - 16), w=6) for x, y in ((300, 150), (380, 90), (300, 10), (390, -60), (480, 130), (560, 70), (490, -20), (570, -60), (660, 160), (740, 100), (660, 30), (750, -20), (680, -80))) + line((520, 160), (560, 200), w=8) + line((560, 160), (520, 200), w=8)
    s += soft((200, 180), (330, 260), (300, 330), w=10) + soft((-190, 180), (0, 20), (230, 30), w=13) + soft((-160, 40), (0, -80), (230, -30), w=13) + many(soft((230, 26 - 18 * i), (280, 24 - 20 * i), (290, 0 - 20 * i), w=8) for i in range(3))
    # holes everywhere; a spade; the trees themselves, all alike; somebody underneath with a lamp, whose house it is
    s += many(soft((x - 70, -868), (x - 40, -910), (x + 40, -910), (x + 70, -868), w=9) + soft((x + 70, -868), (x + 110, -800), (x + 170, -868), w=9) for x in (-700, -480, 540, 760)) + line((640, -868), (700, -560), w=10) + shape((610, -868), (670, -868), (684, -770), (636, -764), w=9) + line((670, -556), (730, -566), w=10)
    s += many(line((x, y), (x, y + 90), w=10) + soft((x - 70, y + 90), (x - 80, y + 170), (x, y + 230), (x + 80, y + 170), (x + 70, y + 90), (x - 70, y + 90), w=11) for x, y in ((520, 560), (700, 660), (850, 540))) + soft((420, 560), (640, 580), (932, 530), w=9) + put(man(.2, OUT), 840, -868, 3.0, flip=True) + put(mouse(), -590, -862, 1.8) + many(soft((x - 24, y + 10), (x, y + 34), (x + 24, y + 10), (x - 24, y + 10), w=8) + soft((x - 20, y + 8), (x, y - 30), (x + 20, y + 8), w=8) for x, y in ((420, -440), (500, -540), (400, -640))) + cloud(560, 900, 1.4) + many(gull(x, y, 1.6) for x, y in ((420, 760), (820, 860)))
    return tall(s + ground(h), 4)


HIGHANDLOW = {
    "Justtheonebiscuit": justtheonebiscuit, "Setittofour": setittofour, "Notsomuchmustard": notsomuchmustard, "Withastraw": withastraw, "Mindthecarpet": mindthecarpet,
    "Giveitabang": giveitabang, "Thebottomline": thebottomline, "Shutitquickly": shutitquickly, "Makeawish": makeawish, "Itwasbyatree": itwasbyatree,
}
