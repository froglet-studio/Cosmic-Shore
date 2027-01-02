"""Ten more tall pictures (see murals.py and upanddown.py), each one big thing from the floor of a cell to its roof: a hen on an egg that cannot be hers, a frog and a fly,
a clockwork rabbit being wound, a sea serpent with a map, a yeti after the drier, a horse who has got off the roundabout, rabbits out of hats out of rabbits, a tuba with a good deal in
it, a shark who has called with flowers, and a carpet sweeper that has had the cat."""
from __future__ import annotations

import math

import numpy as np

from .bigpictures import dog
from .crosssections import many
from .excursions import OUT, UP
from .friezes import bird, line, man, put, ringed, shape, soft, span
from .headroom import ground, ladder
from .leanings import arc
from .murals import cloud, tall
from .outsides import gull, star
from .storeys import box
from .upanddown import TURN, duck
from .whereabouts import cat, hen, mouse


def shelaiditherself():
    """She says that it is hers and that she would thank people not to make remarks."""
    h = span(4) / 2; s = []
    # the egg, standing in straw, spots on it, a crack low down with one great scaly foot out through it and an eye at a hole
    s += soft((-180, -800), (-420, -640), (-530, -340), (-500, 0), (-370, 330), (-160, 520), (0, 560), (160, 520), (370, 330), (500, 0), (530, -340), (420, -640), (180, -800), w=16) + many(arc(x, y, r, 0, TURN, 13, 9) for x, y, r in ((-300, 60, 46), (-120, 330, 34), (240, 260, 52), (330, -40, 30), (-360, -180, 28), (60, 110, 40), (-60, -60, 24)))
    s += line((-440, -430), (-350, -380), (-300, -460), (-210, -390), (-140, -470), (-60, -400), (20, -480), (110, -400), (180, -460), (270, -390), (330, -470), (440, -410), w=11) + shape((-250, -300), (-160, -210), (-50, -230), (10, -300), (-60, -370), (-190, -370), w=11) + arc(-120, -298, 52, 0, TURN, 13, 10) + ringed(-106, -300, 20, 12, 9) + line((-190, -250), (-50, -262), w=10)
    s += soft((180, -470), (260, -560), (420, -600), (520, -690), w=14) + soft((90, -520), (220, -660), (400, -700), (480, -760), w=14) + many(soft((520, -690), (520 + 170 * math.cos(a), -700 + 120 * math.sin(a)), (520 + 220 * math.cos(a), -760 + 130 * math.sin(a)), (480, -760), w=13) for a in (.5, -.1, -.9)) + many(line((250 + 62 * i, -566 - 14 * i), (238 + 62 * i, -640 - 14 * i), w=8) for i in range(4))
    s += many(soft((x, -868), (x + 20 * math.sin(3 * x), -800), (x + 90 * math.sin(5 * x), -730 - 30 * (i % 3)), w=8) for i, x in enumerate(np.linspace(-620, 640, 22))) + soft((-700, -868), (-600, -770), (-420, -740), w=12) + soft((420, -790), (620, -780), (720, -868), w=12)
    # the hen on the top, not quite sitting, feathers out, very upright, with her knitting; what she has to say
    s += put(hen(1.0), -30, 520, 6.2) + soft((-190, 560), (-240, 640), (-330, 650), (-270, 720), (-340, 780), w=11) + line((150, 700), (260, 640), w=8) + line((170, 640), (280, 720), w=8) + soft((220, 670), (270, 560), (350, 480), (440, 420), (470, 250), (430, 180), w=11) + many(line((236 + 44 * i, 610 - 40 * i), (290 + 46 * i, 640 - 36 * i), w=7) for i in range(4))
    # a cock on a step ladder with a tape measure; three hens talking, one behind her wing; a farmer with an eggcup the size of a bath; the next door goose; a very small egg by itself
    s += line((-860, -868), (-720, -120), w=12) + line((-560, -868), (-690, -120), w=12) + many(line((-838 + 24 * i, -750 + 130 * i), (-582 - 22 * i, -750 + 130 * i), w=9) for i in range(5)) + line((-760, -120), (-650, -120), w=13) + put(hen(1.0), -716, -112, 3.0) + line((-700, 60), (-660, 130), (-690, 150), w=9) + line((-610, 60), (-440, 420), (0, 590), w=6) + many(line((-600 + 56 * i, 80 + 104 * i), (-630 + 56 * i, 92 + 104 * i), w=6) for i in range(3))
    s += put(man(.4, UP), 800, -868, 4.0, flip=True) + soft((650, -520), (670, -420), (760, -380), (850, -420), (870, -520), w=12) + line((640, -520), (880, -520), w=11)
    s += put(hen(1.0), -820, 300, 2.3) + put(hen(1.0), -640, 300, 2.0, flip=True) + line((-920, 300), (-520, 300), w=12) + line((-860, 300), (-860, 200), w=9) + line((-580, 300), (-580, 200), w=9) + line((760, 200), (760, -60), w=9) + line((640, 200), (900, 200), w=12) + put(hen(1.0), 770, 204, 2.6, flip=True) + soft((710, 420), (680, 520), (730, 560), w=7) + arc(700, 620, 30, 0, TURN, 9, 9) + many(cloud(x, y, k) for x, y, k in ((-640, 760, 2.0), (660, 800, 2.2)))
    return tall(s + ground(h), 4)


def nearlyhadit():
    """He has been at it since breakfast. It is not a fly, it is a mark on the ceiling."""
    h = span(4) / 2; s = []
    # the frog, sat square on a stool of a lily leaf at the bottom: wide mouth thrown open, eyes up, long folded legs, hands on his knees
    s += soft((-330, -560), (-420, -420), (-380, -270), (-230, -210), (0, -200), (230, -210), (380, -270), (420, -420), (330, -560), (0, -600), w=16, closed=True) + soft((-370, -330), (-230, -430), (0, -460), (230, -430), (370, -330), w=13) + many(arc(x, -170, 92, -.5, math.pi + .5, 13, 14) + ringed(x, -120, 26, 14, 10) for x in (-220, 220))
    s += many(soft((d * 330, -540), (d * 560, -470), (d * 690, -560), (d * 620, -700), (d * 380, -760), w=15) + soft((d * 250, -590), (d * 420, -640), (d * 480, -700), w=12) + soft((d * 380, -760), (d * 520, -800), (d * 640, -790), w=12) + soft((d * 380, -760), (d * 470, -830), (d * 600, -850), w=12) + soft((d * 380, -760), (d * 360, -830), (d * 440, -866), w=12) + soft((d * 180, -590), (d * 160, -700), (d * 110, -790), w=13) + many(line((d * 110, -790), (d * (60 + 60 * i), -856), w=10) for i in range(3)) for d in (-1, 1))
    s += many(ringed(x, y, r, 8, 9) for x, y, r in ((-300, -500, 26), (300, -480, 32), (-60, -540, 24), (110, -530, 18)))
    # the tongue: up out of him in loops all the way to the top, twice round a lamp, through a hoop, and flat against the ceiling a hand's breadth off the mark
    path = [(0, -430), (30, -250), (-60, -60), (-300, 60), (-420, 220), (-300, 360), (-80, 330), (40, 200), (250, 130), (430, 240), (430, 420), (250, 520), (20, 500), (-160, 600), (-120, 760), (60, 820), (200, 900)]
    p = np.array(path, float); n = np.gradient(p, axis=0); n = np.column_stack([-n[:, 1], n[:, 0]]) / np.linalg.norm(n, axis=1)[:, None]; w = np.linspace(58, 34, len(p))[:, None]
    s += soft(*(p + w * n), w=14) + soft(*(p - w * n), w=14) + soft(*p[1:-1], w=6) + soft((150, 900), (130, 960), (220, 990), (300, 960), (260, 890), w=13) + line((-920, 996), (920, 996), w=12)
    s += line((470, 930), (510, 970), w=9) + line((510, 930), (470, 970), w=9) + ringed(490, 950, 14, 8, 7) + soft((-640, 760), (-600, 800), (-560, 760), w=8) + ringed(-600, 730, 26, 10, 9) + many(soft((-600, 740), (-600 + d * 80, 800), (-600 + d * 90, 730), w=9) for d in (-1, 1)) + many(line((-600 + 16 * i, 706), (-600 + 26 * i, 676), w=6) for i in (-1, 0, 1)) + soft((-650, 640), (-760, 560), (-700, 480), (-800, 420), (-740, 330), w=6)
    # those who have got caught up in it: a bird sitting in a loop, a heron held round the neck, a clock; his mother with a rolled paper, a dragonfly with a score card, tadpoles in a jar
    s += put(bird(1.0), -290, 420, 4.0) + arc(-190, 170, 64, 0, TURN, 13, 11) + line((-190, 170), (-190, 214), w=8) + line((-190, 170), (-160, 160), w=8) + put(man(.4, UP), 760, -868, 4.4, flip=True) + line((690, -560), (560, -380), w=14) + line((720, -550), (590, -366), w=14) + line((560, -380), (590, -366), w=10)
    s += soft((690, 320), (740, 300), (860, 270), w=14) + many(soft((720, 310), (720 + 50 * d, 410), (780 + 60 * d, 420), (750, 300), w=9) for d in (-1, 1)) + ringed(670, 330, 26, 9, 9) + box(620, 120, 800, 220, 10) + line((660, 190), (660, 146), w=8) + line((700, 190), (740, 146), w=8) + line((740, 190), (700, 146), w=8) + line((710, 220), (720, 290), w=7)
    s += line((-860, -868), (-860, -600), w=12) + line((-640, -868), (-640, -600), w=12) + line((-880, -600), (-620, -600), w=13) + soft((-860, -650), (-750, -664), (-640, -650), w=8) + many(ringed(x, y, 20, 9, 8) + soft((x + 20, y), (x + 50, y + 14), (x + 80, y - 6), w=7) for x, y in ((-820, -710), (-750, -790), (-800, -826))) + many(soft((x, -868), (x + 20, -700), (x - 10, -520 + 60 * (i % 2)), w=9) + shape((x - 26, -520 + 60 * (i % 2)), (x + 10, -520 + 60 * (i % 2)), (x + 10, -400 + 60 * (i % 2)), (x - 26, -400 + 60 * (i % 2)), w=10) for i, x in enumerate((880, 560, -560)))
    return tall(s + ground(h), 4)


def threeturnsandstop():
    """Three turns, it says, and stop. Nobody has read as far as stop."""
    h = span(4) / 2; s = []
    # the rabbit, tin, upright: tall ears with a dent in one, round cheeks, a seam and bolts, a drum on his front and two sticks, square feet on wheels
    s += soft((-250, 420), (-270, 560), (-190, 660), (0, 690), (130, 660), (210, 560), (190, 420), (90, 350), (-30, 330), (-160, 350), w=15, closed=True) + soft((-160, 660), (-240, 800), (-250, 960), (-180, 1000), (-120, 930), (-80, 690), w=14) + soft((40, 690), (80, 860), (170, 930), (300, 880), (240, 800), (150, 780), (120, 670), w=14) + soft((-150, 730), (-196, 850), (-190, 940), w=8)
    s += many(arc(x, 540, 44, 0, TURN, 12, 12) + ringed(x + 10, 540, 14, 10, 8) for x in (-120, 60)) + shape((-60, 470), (0, 470), (-30, 440), w=10) + line((-30, 440), (-30, 410), w=8) + line((-66, 410), (6, 410), (6, 366), (-66, 366), (-66, 410), w=9) + line((-30, 410), (-30, 366), w=7) + many(line((d * 60 - 30, 440 + 12 * i), (d * 190 - 30, 420 + 34 * i), w=6) for d in (-1, 1) for i in range(3)) + many(ringed(x, 400, 30, 8, 9) for x in (-190, 130))
    s += soft((-190, 340), (-330, 120), (-360, -160), (-300, -430), (-180, -520), w=15) + soft((130, 340), (270, 140), (300, -160), (240, -430), (130, -520), w=15) + line((-180, -520), (130, -520), w=14) + many(ringed(x, y, 13, 8, 7) for x, y in ((-280, 80), (-316, -60), (220, 100), (252, -40), (-250, -440), (190, -440)))
    s += arc(-30, -150, 250, -.35, math.pi + .35, 18, 12) + line((-265, -236), (-240, -400), w=13) + line((205, -236), (180, -400), w=13) + soft((-265, -236), (-30, -300), (205, -236), w=13) + soft((-265, -236), (-30, -180), (205, -236), w=11) + soft((-240, -400), (-30, -460), (180, -400), w=13) + line(*((-258 + 65 * i, (-262 if i % 2 == 0 else -412) - 24 * math.sin(math.pi * i / 7)) for i in range(8)), w=7)
    s += soft((-300, 180), (-460, 60), (-420, -60), (-330, -30), w=14) + line((-330, -30), (-90, -200), w=10) + ringed(-86, -204, 18, 10, 8) + soft((240, 180), (400, 100), (420, 260), (340, 330), w=14) + line((340, 330), (160, 80), w=10) + ringed(154, 74, 18, 10, 8)
    s += many(shape((x - 110, -650), (x + 80, -650), (x + 140, -760), (x - 110, -760), w=13) + line((x - 50, -520), (x - 50, -650), w=12) + line((x + 30, -520), (x + 30, -650), w=12) + many(ringed(x + a, -812, 48, 11, 11) + ringed(x + a, -812, 12, 7, 6) for a in (-60, 80)) for x in (-150, 130))
    # the key in the side of him as big as a gate, and mice going round with it like sailors, singing; the one who beats time; the last of the box he came in
    s += line((290, 0), (520, 0), w=14) + line((290, -50), (520, -50), w=14) + soft((520, -50), (560, -230), (700, -260), (740, -130), (640, -24), (740, 90), (700, 220), (560, 180), (520, 0), w=15) + arc(640, -140, 46, 0, TURN, 11, 10) + arc(640, 96, 46, 0, TURN, 11, 10)
    s += many(put(mouse(1.0), x, y, k, flip=f) for x, y, k, f in ((660, 226, 2.2, False), (560, 196, 2.0, True))) + line((740, -130), (830, -400), w=8) + many(put(mouse(1.0), 820 + 10 * i, -470 - 90 * i, 2.0, flip=bool(i % 2)) for i in range(4)) + line((830, -400), (850, -800), w=8) + put(mouse(1.0), 420, 14, 2.0) + line((470, 60), (520, 150), w=7)
    s += shape((-900, -868), (-520, -868), (-520, -380), (-900, -380), w=13) + shape((-860, -780), (-560, -780), (-560, -440), (-860, -440), w=9) + line((-900, -380), (-840, -270), (-470, -270), (-520, -380), w=12) + soft((-790, -700), (-800, -560), (-740, -500), (-720, -600), (-690, -500), (-640, -560), (-650, -700), w=9) + line((-840, -735), (-580, -735), w=8) + put(mouse(1.0), -730, -270, 3.0) + line((-660, -220), (-600, -120), w=8)
    s += many(star(x, y, r) for x, y, r in ((-560, 420, 50), (-700, 200, 38), (520, 520, 52), (680, 700, 40), (-480, 760, 44), (-740, 640, 34), (820, 460, 32))) + many(soft((x, y), (x + 40, y + 30), (x + 10, y + 60), (x + 60, y + 90), w=9) for x, y in ((-560, 20), (420, 380), (-460, 260)))
    return tall(s + ground(h), 4)


def whereistherestofme():
    """He came up to ask the way, and by then the rest of him had gone somewhere else."""
    h = span(4) / 2; s = []
    # the serpent: a neck up out of the sea to the roof, a soft long face with glasses on, frills, a map held in front of it by two small gulls
    s += soft((-330, -520), (-380, -200), (-330, 120), (-190, 420), (-150, 640), (-230, 800), (-180, 930), (0, 980), (160, 940), (330, 860), (420, 760), (380, 680), (200, 660), (40, 620), w=16) + soft((40, 620), (60, 420), (-60, 120), (-90, -200), (-40, -520), w=16) + soft((400, 750), (250, 730), (120, 750), (60, 800), w=11) + ringed(376, 800, 13, 9, 8)
    s += arc(60, 870, 52, 0, TURN, 13, 11) + arc(200, 850, 52, 0, TURN, 13, 11) + line((112, 866), (148, 858), w=9) + line((10, 880), (-110, 900), w=9) + ringed(80, 860, 14, 10, 8) + ringed(216, 840, 14, 10, 8) + many(line((-190 - 160 * math.exp(-((y - 60) / 420) ** 2), y + 60), (-300 - 170 * math.exp(-((y - 60) / 420) ** 2), y + 20), (-200 - 165 * math.exp(-((y - 60) / 420) ** 2), y - 40), w=11) for y in np.linspace(-380, 660, 9)) + soft((-180, 930), (-260, 980), (-240, 890), (-330, 880), (-226, 820), w=11)
    s += many(soft((-370 + 0.00055 * (y + 200) ** 2 * (y > -200), y), (-230 + 0.0004 * (y + 200) ** 2 * (y > -200), y - 50), (-90 + 0.0003 * (y + 200) ** 2 * (y > -200), y), w=8) for y in (-440, -320, -200, -80, 40, 160, 280))
    s += shape((330, 420), (520, 470), (680, 420), (860, 470), (860, 180), (680, 130), (520, 180), (330, 130), w=12) + line((520, 470), (520, 180), w=8) + line((680, 420), (680, 130), w=8) + soft((370, 200), (470, 300), (580, 250), (640, 380), (760, 330), w=9) + line((780, 380), (824, 336), w=10) + line((824, 380), (780, 336), w=10) + gull(330, 490, 2.2) + gull(860, 540, 2.2, flip=True)
    # hoops of him in the sea beyond, one with a rowing boat under it, one with washing on, and the tail with a bow, which is pointing the other way
    sea = lambda x: -520 + 16 * math.sin(.02 * x); s += many(soft(*((x, sea(x) - d) for x in np.linspace(a, b, max(6, int((b - a) / 60)))), w=10) for a, b, d in ((-920, -400, 0), (20, 160, 0), (520, 700, 0), (-920, 920, 110), (-920, 920, 220)))
    s += arc(340, -520, 230, 0, math.pi, 16, 15) + arc(340, -520, 110, 0, math.pi, 12, 14) + many(line((340 + 232 * math.cos(a), -520 + 232 * math.sin(a)), (340 + 290 * math.cos(a), -520 + 290 * math.sin(a)), (340 + 232 * math.cos(a - .22), -520 + 232 * math.sin(a - .22)), w=10) for a in np.linspace(.4, 2.8, 7)) + soft((700, -520), (720, -340), (800, -230), (900, -260), w=14) + soft((830, -520), (820, -400), (850, -320), (900, -260), w=13) + shape((900, -260), (960, -170), (880, -190), (840, -110), (830, -230), w=11)
    s += soft((-760, -500), (-700, -590), (-520, -590), (-460, -500), w=13) + line((-780, -500), (-440, -500), w=12) + put(man(.4, UP), -650, -500, 3.2) + put(man(.6, OUT), -540, -500, 3.0, flip=True) + line((-600, -400), (-800, -620), w=9) + soft((270, -500), (300, -560), (390, -560), (420, -500), w=10) + line((250, -500), (430, -500), w=10) + put(man(.4, OUT), 340, -500, 1.4)
    # underneath: a crab with a signpost, three fish reading it, a wreck; above, clouds, and a sun that does not know either
    s += line((-700, -868), (-700, -640), w=11) + shape((-700, -660), (-560, -660), (-520, -690), (-560, -720), (-700, -720), w=10) + shape((-700, -740), (-840, -740), (-880, -770), (-840, -800), (-700, -800), w=10) + many(soft((x, y), (x + 50 * k, y + 34 * k), (x + 110 * k, y), (x + 50 * k, y - 34 * k), (x, y), w=9) + line((x + 108 * k, y), (x + 150 * k, y + 30 * k), (x + 150 * k, y - 30 * k), (x + 108 * k, y), w=8) + ringed(x + 30 * k, y + 6, 6, 6, 6) for x, y, k in ((-420, -700, 1.0), (-300, -790, .9), (-120, -720, .8), (520, -760, 1.1)))
    s += arc(160, -820, 46, 0, TURN, 12, 11, .62) + many(line((160 + d * 40, -830), (160 + d * 90, -868), w=8) + ringed(160 + d * 84, -780, 20, 9, 8) + ringed(160 + d * 20, -776, 8, 7, 6) for d in (-1, 1)) + many(cloud(x, y, k) for x, y, k in ((-640, 560, 2.8), (-740, 180, 2.0), (640, 760, 2.4))) + arc(-680, 860, 70, 0, TURN, 14, 12) + many(line((-680 + 90 * math.cos(a), 860 + 90 * math.sin(a)), (-680 + 124 * math.cos(a), 860 + 124 * math.sin(a)), w=8) for a in np.arange(10) * TURN / 10)
    return tall(s + ground(h), 4)


def itwasonlydamp():
    """He had got his feet wet, that was all, and somebody said come in and we will soon have you dry."""
    h = span(4) / 2; s = []
    # the yeti: one great ball of fluff, floor to roof, two flat feet at the bottom, two hands somewhere at the sides, and a small worried face in the middle
    a = np.arange(46) * TURN / 46; r = lambda t: (500 + (46 if int(round(t * 46 / TURN)) % 2 else -14)); s += line(*((-60 + r(t) * math.cos(t), 160 + 1.42 * r(t) * math.sin(t)) for t in np.append(a, 0)), w=15)
    s += many(soft((-60 + q * math.cos(t), 160 + 1.4 * q * math.sin(t)), (-60 + (q + 50) * math.cos(t + .05), 160 + 1.4 * (q + 50) * math.sin(t + .05)), (-60 + (q + 90) * math.cos(t - .05), 160 + 1.4 * (q + 90) * math.sin(t - .05)), w=8) for q, k in ((240, 12), (350, 18)) for t in (np.arange(k) + .5 * (q > 300)) * TURN / k)
    s += soft((-230, 240), (-250, 360), (-160, 440), (-60, 420), (40, 440), (130, 360), (110, 240), (20, 160), (-60, 150), (-140, 160), w=13, closed=True) + many(arc(x, 320, 44, 0, TURN, 12, 11) + ringed(x, 312, 14, 10, 8) for x in (-130, 10)) + soft((-110, 214), (-60, 240), (-10, 214), w=11) + arc(-60, 268, 24, 0, TURN, 9, 10) + line((-184, 400), (-110, 384), w=9) + line((64, 400), (-10, 384), w=9)
    s += many(soft((x - 60, -540), (x - 90, -760), (x - 130, -840), (x + 120, -840), (x + 90, -760), (x + 60, -540), w=14) + many(soft((x - 120 + 60 * i, -840), (x - 96 + 60 * i, -800), (x - 66 + 60 * i, -840), w=8) for i in range(4)) for x in (-250, 130)) + many(soft((x, y), (x + d * 80, y + 40), (x + d * 120, y - 10), (x + d * 90, y - 60), (x + d * 10, y - 60), w=12) for x, y, d in ((-560, 60, -1), (440, 60, 1)))
    s += line((-150, 930), (-60, 880), (30, 930), (30, 990), (-60, 940), (-150, 990), (-150, 930), w=11)
    # the drier, on a stand of its own, as big as a cannon, with a penguin at the switch; warm air; another going up with a comb; a hairnet that is not going to be enough
    s += shape((860, -240), (640, -160), (640, -400), (860, -360), w=14) + arc(860, -300, 74, -1.2, 1.2, 9, 13) + line((800, -386), (780, -600), (730, -600), (740, -390), w=13) + line((755, -600), (755, -868), w=11) + line((660, -868), (850, -868), w=13) + line((640, -160), (600, -130), (600, -430), (640, -400), w=11)
    s += many(soft((570, -220 - 50 * i), (500, -200 - 50 * i), (450, -240 - 50 * i), (390, -210 - 50 * i), w=9) for i in range(4))
    pen = lambda x, y, k, d=1: soft((x - 40 * k, y), (x - 56 * k, y + 70 * k), (x - 34 * k, y + 130 * k), (x, y + 160 * k), (x + 34 * k, y + 130 * k), (x + 56 * k, y + 70 * k), (x + 40 * k, y), w=11, closed=True) + soft((x + d * 14 * k, y + 142 * k), (x + d * 60 * k, y + 130 * k), (x + d * 16 * k, y + 120 * k), w=9) + ringed(x + d * 10 * k, y + 136 * k, 4, 6, 6) + soft((x - 24 * k, y + 6 * k), (x - 30 * k, y + 70 * k), (x, y + 104 * k), (x + 30 * k, y + 70 * k), (x + 24 * k, y + 6 * k), w=7) + line((x - d * 50 * k, y + 96 * k), (x - d * 80 * k, y + 40 * k), w=9)
    s += pen(900, -868, 1.3, -1) + line((850, -760), (790, -600), w=9) + ladder(-900, -868, -700, 300, 9, 110) + pen(-740, 130, 1.2, 1) + line((-680, 230), (-560, 330), w=10) + box(-600, 330, -480, 360, 9) + many(line((-590 + 20 * i, 330), (-590 + 20 * i, 280), w=6) for i in range(6)) + pen(-560, -868, 1.0, 1) + pen(500, -868, .9, -1)
    # up at the ceiling and about: loose fluff, the lamp pushed over to one side
    s += many(put(soft((-20, 0), (0, 24), (30, 10), (14, -16), (-10, -10), w=8), x, y, 1.6) for x, y in ((560, 560), (700, 380), (620, 760), (-720, 620), (-820, 480), (800, 640))) + line((760, 1000), (840, 880), w=9) + shape((840, 900), (770, 780), (930, 820), w=11)
    return tall(s + ground(h), 4)


def hehasgotoff():
    """He would like to see somewhere that is not round."""
    h = span(4) / 2; s = []
    # the pole, twisted like barley sugar, floor to roof, with its brass knob; the horse still on it, walking off to the right with his chin up
    s += line((-150, 990), (-150, 330), w=13) + line((-90, 990), (-90, 330), w=13) + many(line((-150, y), (-90, y + 50), w=9) for y in range(340, 940, 66)) + line((-150, -250), (-150, -868), w=13) + line((-90, -250), (-90, -868), w=13) + many(line((-150, y), (-90, y + 50), w=9) for y in range(-840, -290, 66)) + ringed(-120, 960, 46, 12, 12)
    s += soft((-470, 130), (-420, 250), (-280, 300), (-120, 270), (40, 270), (170, 330), (250, 470), (290, 620), (360, 720), w=17) + soft((360, 720), (350, 800), (390, 820), (420, 750), (500, 720), (620, 600), (700, 500), (690, 430), (630, 420), (560, 470), (470, 490), (440, 420), (450, 280), (420, 80), (330, -80), (260, -150), w=17) + soft((-400, -120), (-240, -230), (-60, -250), (120, -220), (260, -150), w=16) + soft((-470, 130), (-500, 20), (-470, -80), (-400, -120), w=16)
    s += arc(480, 630, 26, 0, TURN, 12, 11) + ringed(486, 630, 9, 8, 6) + soft((450, 680), (490, 690), (526, 668), w=9) + ringed(650, 490, 12, 8, 7) + soft((640, 440), (600, 452), (580, 470), w=9) + many(soft((330 - 16 * i, 740 - 74 * i), (230 - 14 * i, 720 - 70 * i), (170 - 14 * i, 620 - 60 * i), (240 - 20 * i, 640 - 66 * i), w=11) for i in range(5))
    # his legs: two stepping, two behind, hoofs; his tail; his saddle, blanket and bridle, with roses on
    s += soft((330, -80), (470, -60), (620, -150), (640, -190), w=16) + soft((250, -160), (400, -170), (540, -240), w=15) + line((640, -190), (560, -420), w=15) + line((540, -240), (480, -400), w=15) + shape((470, -400), (570, -424), (590, -500), (450, -470), w=12) + soft((160, -200), (190, -420), (160, -780), w=16) + soft((60, -236), (80, -430), (70, -780), w=16) + shape((56, -780), (174, -780), (200, -868), (40, -868), w=13)
    s += soft((-440, -100), (-500, -260), (-420, -420), (-500, -780), w=16) + soft((-250, -226), (-350, -300), (-320, -430), (-410, -780), w=16) + shape((-510, -780), (-400, -780), (-380, -868), (-540, -868), w=13) + soft((-300, -220), (-230, -420), (-300, -560), (-280, -760), w=15) + soft((-190, -240), (-140, -420), (-210, -560), (-196, -760), w=15) + shape((-290, -760), (-186, -760), (-170, -840), (-310, -840), w=12)
    s += many(soft((-470, 130 - 20 * i), (-620 - 30 * i, 180 - 60 * i), (-700 - 10 * i, -20 - 60 * i), (-640 - 40 * i, -240 - 70 * i), w=12) for i in range(4)) + soft((-300, 296), (-290, 400), (-220, 380), (-40, 320), (30, 400), (60, 280), w=14) + soft((-300, 290), (-330, 60), (-260, -10), (0, -10), (70, 60), (60, 276), w=13) + many(soft((-300 + 60 * i, 10), (-270 + 60 * i, -34), (-240 + 60 * i, 10), w=9) for i in range(6)) + many(arc(x, 130, 40, 0, TURN, 12, 10) + ringed(x, 130, 14, 8, 7) for x in (-230, -10))
    s += line((400, 770), (560, 480), w=10) + line((356, 700), (450, 500), w=10) + soft((560, 480), (440, 380), (240, 300), (40, 330), w=10) + ringed(396, 700, 26, 9, 9) + soft((390, 400), (290, 230), (150, 60), (120, -216), w=10) + many(ringed(x, y, 26, 9, 9) for x, y in ((340, 300), (230, 160), (150, 30)))
    # the roundabout he has got off, still going, with a gap in it; the man with the money bag, who has only looked round; a girl holding out her penny; a hen on the next one along
    s += shape((-930, 640), (-600, 900), (-270, 640), w=14) + many(soft((-930 + 110 * i, 640), (-875 + 110 * i, 590), (-820 + 110 * i, 640), w=10) for i in range(6)) + many(line((-600, 900), (-930 + 110 * i, 640), w=7) for i in range(1, 6)) + many(line((x, 600), (x, 330), w=9) for x in (-860, -700, -520)) + line((-930, 330), (-400, 330), w=13) + line((-600, 900), (-600, 970), w=9) + shape((-600, 970), (-600, 930), (-530, 950), w=8)
    s += many(soft((x - 60, 440), (x - 40, 480), (x + 30, 476), (x + 50, 540), (x + 84, 520), (x + 50, 470), (x + 40, 420), (x - 40, 420), closed=True, w=9) + line((x - 36, 420), (x - 50, 364), w=8) + line((x + 30, 420), (x + 56, 370), w=8) for x in (-860, -700)) + put(hen(1.0), -520, 340, 2.0)
    s += put(man(.4, OUT), 760, -868, 5.2, flip=True) + box(700, -740, 790, -670, 10) + shape((690, -500), (820, -500), (800, -446), (712, -446), w=9) + put(man(.6, UP), -800, -868, 3.8) + soft((-840, -730), (-880, -850), (-740, -850), (-780, -730), w=9) + ringed(-690, -650, 17, 9, 8) + put(cat(1.0), 330, -868, 2.4)
    s += many(star(x, y, r) for x, y, r in ((780, 820, 38), (640, 920, 28), (120, 880, 32), (860, 620, 26), (-820, -300, 32), (820, 180, 34))) + many(cloud(x, y, k) for x, y, k in ((780, 320, 2.0), (180, 720, 1.6)))
    return tall(s + ground(h), 4)


def itgoesonlikethat():
    """It was one rabbit when they opened the doors. The management has asked where it stops."""
    h = span(4) / 2; s = []
    def pair(x, y, k, d):
        """A hat with a rabbit up out of it, waist to ears, holding up the next hat."""
        q = lambda *v: tuple((x + d * k * a, y + k * b) for a, b in v); w = 6 + 8 * k
        hat = soft(*q((-190, 230), (0, 200), (190, 230), (0, 262), (-190, 230)), w=w) + line(*q((-130, 210), (-110, 0)), w=w) + line(*q((130, 210), (110, 0)), w=w) + soft(*q((-110, 0), (0, -24), (110, 0)), w=w) + soft(*q((-124, 150), (0, 126), (124, 150)), w=.7 * w) + soft(*q((-120, 104), (0, 80), (120, 104)), w=.7 * w)
        rab = soft(*q((-90, 236), (-104, 320), (-80, 400), (-60, 420)), w=w) + soft(*q((90, 236), (104, 320), (80, 400), (60, 420)), w=w) + soft(*q((-60, 420), (-110, 480), (-90, 560), (0, 590), (90, 560), (110, 480), (60, 420), (0, 404), (-60, 420)), w=w) + many(soft(*q((e * 20, 580), (e * 50, 700), (e * 110, 740), (e * 130, 690), (e * 80, 566)), w=w) + soft(*q((e * 80, 380), (e * 180, 360), (e * 240, 470), (e * 206, 640), (e * 190, 740)), w=w) + ringed(x + d * k * e * 38, y + k * 510, 9 * k, .7 * w, 8) for e in (-1, 1))
        return hat + rab + shape(*q((-14, 476), (14, 476), (0, 458)), w=.6 * w) + box(*q((-14, 420),)[0], *q((14, 448),)[0], .6 * w) + many(line(*q((e * 24, 466), (e * 90, 462 + 16 * j)), w=.45 * w) for e in (-1, 1) for j in (-1, 1)) + soft(*q((-40, 330), (0, 270), (40, 330)), w=.6 * w)
    # four, one in the hat of the last, each smaller; the first hat is on a small table; the last hat has only a carrot in it
    y = -640; x = 0
    for i, k in enumerate((.8, .61, .46, .35)): s += pair(x, y, k, 1 if i % 2 == 0 else -1); y += 740 * k - 24 * k; x += (18, -14, 12, 0)[i]
    s += soft((x - 60, y + 74), (x, y + 60), (x + 60, y + 74), (x, y + 86), (x - 60, y + 74), w=8) + line((x - 42, y + 66), (x - 36, y), w=8) + line((x + 42, y + 66), (x + 36, y), w=8) + line((x - 36, y), (x + 36, y), w=8)
    s += line((-260, -668), (260, -668), w=15) + soft((-260, -668), (-200, -740), (-130, -668), (-60, -740), (0, -668), (70, -740), (130, -668), (200, -740), (260, -668), w=10) + line((-210, -700), (-240, -868), w=12) + line((210, -700), (240, -868), w=12)
    # the magician, who has sat down, with his wand; his assistant still with an arm up; curtains both sides; doves waiting to go on; one row of the front stalls
    s += put(man(.2, OUT), -560, -800, 5.0) + line((-470, -560), (-330, -470), w=11) + soft((-640, -450), (-560, -466), (-480, -450), w=11) + line((-610, -450), (-606, -350), (-510, -350), (-506, -450), w=11) + put(man(.6, UP), 560, -868, 5.0, flip=True) + soft((500, -720), (450, -860), (640, -860), (610, -720), w=10) + many(line((560 + 14 * j, -500), (560 + 40 * j, -430), w=8) for j in (-1, 0, 1))
    s += many(soft((d * 920, 990), (d * 760, 640), (d * 700, 260), (d * 800, -120), w=14) + soft((d * 800, -120), (d * 860, -500), (d * 840, -868), w=14) + soft((d * 880, 960), (d * 840, 560), (d * 800, 200), (d * 860, -100), w=9) + soft((d * 640, 990), (d * 600, 760), (d * 700, 520), w=10) + line((d * 740, -100), (d * 900, -150), w=13) + many(soft((d * (880 - 230 * j), 1000), (d * (780 - 230 * j), 880), (d * (650 - 230 * j), 1000), w=12) for j in range(2)) for d in (-1, 1))
    s += many(put(bird(1.0), u, v, 2.4, flip=f) for u, v, f in ((-560, 160, False), (-440, 160, False), (540, 220, True))) + line((-660, 150), (-360, 150), w=10) + line((430, 210), (660, 210), w=10) + many(star(u, v, r) for u, v, r in ((-420, 480, 40), (430, 560, 44), (-330, -120, 34), (380, -80, 38), (-540, 700, 32), (470, 820, 30), (-420, -300, 28)))
    return tall(s + ground(h), 4)


def blowintothisend():
    """You blow into this end, they told him, and it comes out of that end. They did not say what."""
    h = span(4) / 2; s = []
    # the tuba: a great bell at the roof, tube down one side, round the bottom, up and round again, three valves
    s += soft((-520, 900), (-330, 700), (-240, 420), (-230, 80), (-230, -300), w=16) + soft((330, 900), (140, 700), (50, 420), (40, 80), (40, -300), w=16) + arc(-95, 900, 426, 0, TURN, 30, 15, .16) + arc(-95, 904, 250, math.pi, TURN, 14, 10, .16)
    s += soft((-230, -300), (-220, -560), (-60, -740), (180, -760), (400, -640), (460, -420), (460, 0), w=16) + soft((40, -300), (50, -440), (130, -530), (230, -510), (270, -400), (270, 0), w=16) + soft((460, 0), (450, 180), (340, 280), (200, 250), (150, 130), (150, -180), w=13) + soft((270, 0), (260, 90), (230, 100), (226, 60), (226, -180), w=12) + line((40, -60), (150, -60), w=11) + line((40, 60), (150, 60), w=11)
    s += many(box(120 + 78 * i - 20, -330, 176 + 78 * i - 20, -160, 11) + line((128 + 78 * i, -160), (128 + 78 * i, -90 + 26 * (i % 2)), w=9) + soft((104 + 78 * i, -84 + 26 * (i % 2)), (128 + 78 * i, -74 + 26 * (i % 2)), (152 + 78 * i, -84 + 26 * (i % 2)), w=9) for i in range(3)) + many(soft((-232, y), (-95, y - 34), (40, y), w=9) for y in (300, 270, -200, -230)) + soft((-180, 640), (-150, 420), (-150, 100), w=7)
    # the mouse at the mouthpiece on a stack of books, cheeks out, in a bandsman's cap; the pipe comes down to him
    s += soft((460, -300), (600, -260), (640, -400), (600, -470), w=12) + line((620, -440), (580, -500), w=16) + soft((590, -760), (580, -600), (640, -540), (740, -530), (800, -620), (790, -760), w=13) + arc(680, -470, 84, 0, TURN, 15, 13) + arc(618, -500, 36, 1.2, 5.4, 9, 10) + many(arc(x, y, 46, 0, TURN, 12, 11) for x, y in ((790, -400), (730, -370))) + ringed(660, -452, 9, 8, 8) + soft((610, -410), (680, -366), (760, -410), w=11) + soft((630, -400), (640, -330), (740, -330), (750, -400), w=10) + soft((800, -720), (900, -700), (880, -600), (920, -540), w=9)
    s += many(box(560 + 14 * (i % 2), -868 + 36 * i, 840 + 10 * (i % 3), -832 + 36 * i, 9) for i in range(3)) + soft((640, -600), (560, -560), (520, -600), w=11)
    # what is coming out: a sock, a hat, a duck, an umbrella, last year's tuba player; a cat on a shelf, a dog, a music stand
    s += soft((-620, 640), (-560, 760), (-500, 740), (-540, 620), (-640, 540), (-700, 580), (-620, 640), w=11) + line((-566, 750), (-508, 730), w=8) + soft((440, 760), (520, 860), (640, 850), (700, 740), (440, 760), w=12) + soft((440, 760), (480, 720), (510, 752), (550, 712), (590, 748), (640, 706), (700, 740), w=9) + soft((570, 740), (600, 600), (560, 560), (530, 600), w=9)
    s += put(man(1.0, UP), 640, 480, 3.6, turn=-.9) + line((-860, 740), (-720, 740), w=10) + soft((-840, 740), (-830, 830), (-750, 830), (-740, 740), w=10) + put(duck(0, 0, 1.0, -1), -760, 360, 2.0) + many(soft((x, y), (x + 60, y + 24), (x + 120, y - 10), w=8) for x, y in ((-900, 620), (-460, 480), (380, 600), (780, 760), (300, 420), (780, 260)))
    s += line((-700, -868), (-700, -420), w=11) + line((-820, -868), (-700, -760), (-580, -868), w=10) + shape((-840, -420), (-560, -420), (-540, -200), (-860, -200), w=12) + many(line((-820, -380 + 40 * i), (-580, -380 + 40 * i), w=5) for i in range(4)) + many(ringed(-790 + 66 * i, -370 + 30 * (i % 3), 13, 8, 7) + line((-778 + 66 * i, -368 + 30 * (i % 3)), (-778 + 66 * i, -290 + 30 * (i % 3)), w=7) for i in range(4)) + put(dog(1.0), -440, -868, 2.4)
    s += put(cat(1.0), -760, -10, 3.0) + line((-900, -14), (-560, -14), w=12) + line((-860, -14), (-860, -110), w=9) + line((-600, -14), (-600, -110), w=9)
    return tall(s + ground(h), 4)


def goodevening():
    """Good evening, he said. He understood that there was a room."""
    h = span(4) / 2; s = []
    # the shark, upright, nose to the roof, in a collar and a bow tie, a hat held to his chest, smiling as hard as he can; flowers behind his back
    s += soft((-20, 990), (-190, 860), (-300, 640), (-350, 360), (-350, 0), (-290, -340), (-190, -600), (-130, -720), w=16) + soft((-20, 990), (120, 900), (200, 740), (180, 660), w=16) + soft((90, 460), (190, 200), (210, -60), (150, -340), (60, -580), (10, -720), w=16) + soft((180, 660), (60, 640), (-60, 580), (-130, 500), w=14) + soft((90, 460), (0, 450), (-90, 470), (-130, 500), w=14)
    s += many(line((150 - 52 * i, 652 - 24 * i), (122 - 52 * i, 584 - 14 * i), (98 - 52 * i, 634 - 26 * i), w=9) for i in range(5)) + many(line((70 - 52 * i, 454), (40 - 52 * i, 512), (18 - 52 * i, 456), w=9) for i in range(3)) + arc(30, 800, 34, 0, TURN, 11, 12) + ringed(42, 800, 12, 9, 8) + line((-20, 850), (80, 848), w=9) + many(soft((-330 + 40 * i, 420), (-300 + 40 * i, 350), (-330 + 40 * i, 280), w=9) for i in range(3)) + ringed(130, 860, 8, 7, 7)
    s += soft((-340, 300), (-560, 180), (-640, 20), (-520, 60), (-346, 100), w=14) + soft((-130, -720), (-330, -800), (-460, -868), w=14) + soft((10, -720), (160, -800), (330, -868), w=14) + soft((-460, -868), (-200, -820), (-60, -840), (100, -820), (330, -868), w=13)
    s += line((-70, 300), (-70, 380), (30, 320), (130, 384), (130, 296), (30, 330), (-70, 300), w=12) + ringed(30, 328, 18, 9, 8) + line((-150, 400), (-90, 330), (0, 400), w=10) + soft((200, 180), (330, 60), (300, -60), (150, -40), w=13) + soft((60, -60), (180, -84), (300, -60), w=11) + line((90, -70), (100, -180), (250, -180), (264, -66), w=11) + line((94, -110), (258, -108), w=7)
    s += soft((-340, -80), (-480, -140), (-520, -260), (-440, -330), w=13) + line((-440, -330), (-500, -480), w=9) + many(soft((-470, -300), (-560 - 40 * i, -120 + 60 * i), (-640 + 60 * i, -40 + 40 * i), w=6) for i in range(3)) + many(ringed(u, v, 28, 9, 9) + many(ringed(u + 38 * math.cos(t), v + 38 * math.sin(t), 17, 7, 7) for t in np.arange(5) * TURN / 5) for u, v in ((-660, -30), (-590, -150), (-760, -130), (-700, -260)))
    # the house he has called at: a small front door, open as far as the chain, one eye at it; a step, a mat, a bell with his fin on it, a card in the window; upstairs a fish behind the curtain
    s += line((420, -868), (420, 520), w=15) + line((420, 520), (920, 520), w=13) + line((380, 520), (660, 840), (920, 660), w=15) + line((380, 520), (420, 520), w=13) + box(520, -820, 820, -240, 14) + box(560, -780, 780, -540, 9) + box(560, -480, 780, -280, 9) + line((520, -820), (470, -850), (470, -250), (520, -240), w=11) + line((470, -520), (540, -500), w=7) + arc(500, -420, 20, 0, TURN, 9, 9) + box(440, -868, 900, -824, 11) + soft((520, -240), (670, -130), (820, -240), w=12) + line((670, -240), (670, -150), w=8)
    s += arc(470, -120, 22, 0, TURN, 9, 9) + ringed(470, -120, 6, 6, 6) + box(520, 60, 800, 360, 13) + line((520, 210), (800, 210), w=8) + soft((520, 360), (600, 250), (530, 60), w=9) + soft((800, 360), (720, 250), (790, 60), w=9) + soft((590, 300), (650, 340), (720, 290), (650, 250), (590, 300), w=9) + ringed(626, 300, 8, 7, 7) + box(590, 80, 730, 170, 9) + many(line((610, 104 + 22 * i), (710, 104 + 22 * i), w=6) for i in range(3)) + box(740, 700, 820, 860, 12)
    # a lamp with a cat up it, the moon
    s += line((-760, -868), (-760, 420), w=13) + line((-820, -868), (-700, -868), w=14) + shape((-830, 420), (-690, 420), (-660, 560), (-860, 560), w=12) + line((-870, 560), (-760, 640), (-650, 560), w=12) + put(cat(1.0), -765, 640, 2.6) + arc(-560, 860, 80, .7, 5.6, 14, 12) + soft((-500, 910), (-560, 860), (-498, 808), w=11) + many(star(u, v, r) for u, v, r in ((-380, 940, 26), (-820, 900, 30), (340, 900, 30), (-420, 620, 28), (300, 640, 26)))
    return tall(s + ground(h), 4)


def itpicksupeverything():
    """It picks up everything, the man said, and put his foot out to show them."""
    h = span(4) / 2; s = []
    # the bag: hung from the roof, swollen, tied at the top, patched; the shapes of what has gone in standing out in it: the cat, a chair, a lamp, a bicycle, an aunt in a hat
    s += soft((-60, 940), (-200, 880), (-420, 700), (-520, 400), (-500, 60), (-360, -220), (-160, -330), (-30, -380), w=16) + soft((60, 940), (220, 880), (430, 700), (520, 400), (500, 60), (360, -220), (180, -330), (110, -380), w=16) + soft((-60, 940), (0, 900), (60, 940), w=12) + soft((-60, 940), (-100, 1000), w=11) + soft((60, 940), (100, 1000), w=11) + line((-80, 924), (80, 924), w=13)
    s += put(cat(1.0), -290, 400, 3.0) + line((-60, 560), (-60, 760), (-76, 780), w=11) + line((-60, 640), (80, 640), (80, 560), w=11) + line((-60, 640), (-60, 560), w=11) + soft((180, 520), (240, 700), (330, 700), (380, 520), (180, 520), w=11) + line((280, 520), (280, 400), w=10) + line((220, 396), (340, 396), w=11) + many(arc(u, 90, 92, 0, TURN, 16, 11) for u in (-280, -20)) + line((-280, 90), (-200, 210), (-60, 210), (-150, 90), (-280, 90), w=9) + line((-20, 90), (-70, 240), (-30, 256), w=9) + line((-200, 210), (-210, 240), w=9) + line((-240, 244), (-180, 244), w=9) + line((-150, 90), (-60, 210), w=9)
    s += put(man(.4, OUT), 270, 60, 3.6) + soft((190, 300), (274, 280), (360, 300), w=11) + soft((220, 296), (230, 350), (310, 350), (330, 296), w=10) + shape((-440, 560), (-340, 620), (-300, 540), (-400, 480), w=9) + many(line((-440 + 26 * i, 574 + 14 * i), (-452 + 26 * i, 600 + 14 * i), w=6) for i in range(4)) + soft((-120, -120), (0, -60), (130, -130), (60, -200), (-70, -200), (-120, -120), w=9) + ringed(-70, -130, 8, 7, 7) + line((130, -130), (190, -90), (184, -170), (130, -130), w=8)
    # the works at the foot of it: a motor with a lamp and vents, wheels; the head going along the carpet with somebody's shoes just going in; the carpet coming up with them
    s += line((-30, -380), (-50, -470), w=14) + line((110, -380), (130, -470), w=14) + soft((-190, -640), (-170, -500), (-50, -460), (130, -460), (240, -510), (270, -640), w=15) + line((-190, -640), (270, -640), w=13) + many(line((-60 + 50 * i, -520), (-60 + 50 * i, -590), w=9) for i in range(5)) + arc(-120, -560, 34, 0, TURN, 10, 10) + many(arc(u, -800, 66, 0, TURN, 14, 13) + ringed(u, -800, 16, 9, 8) for u in (-120, 200)) + line((-190, -640), (-430, -800), (-430, -862), w=14) + line((-430, -800), (-700, -800), (-740, -862), w=13) + line((270, -640), (280, -800), w=12)
    s += many(line((-520 - 60 * i, -812), (-540 - 60 * i, -850), w=8) for i in range(3)) + soft((250, -540), (420, -470), (560, -340), (640, -60), (700, 160), w=15) + soft((700, 160), (770, 200), (830, 150), w=14) + many(soft((x, -868), (x + 40, -840 + 30 * (i % 2)), (x + 80, -868), w=9) for i, x in enumerate(range(-900, -740, 80)))
    # the salesman on the handle with both feet off the floor; the lady of the house up on the table with the bill; curtains going; a budgerigar in a cage, leaning away; a mouse at its door, tied to it
    s += put(man(1.0, UP), 760, -170, 4.0, turn=.5) + line((480, -620), (900, -620), w=14) + line((540, -620), (520, -868), w=12) + line((850, -620), (870, -868), w=12) + put(man(.3, UP), 700, -612, 3.6, flip=True) + soft((660, -500), (610, -606), (780, -606), (740, -500), w=9)
    s += line((-920, 760), (-560, 760), w=13) + many(soft((-880 + 90 * i, 760), (-850 + 100 * i, 500), (-760 + 90 * i, 280), (-620 + 60 * i, 120 + 60 * i), w=11) for i in range(3)) + soft((-880, 760), (-800, 700), (-700, 760), w=8) + line((740, 1000), (740, 860), w=8) + soft((620, 600), (620, 780), (740, 860), (860, 780), (860, 600), w=12) + line((620, 600), (860, 600), w=12) + many(line((660 + 40 * i, 600), (670 + 36 * i, 820), w=7) for i in range(5)) + put(bird(1.0), 700, 660, 2.0, flip=True)
    s += put(mouse(1.0), -700, -640, 3.0) + line((-900, -660), (-560, -660), w=12) + soft((-740, -620), (-820, -560), (-900, -600), w=8) + soft((-880, -660), (-880, -540), (-900, -500), w=10)
    return tall(s + ground(h), 4)


TAKENASREAD = {"Shelaiditherself": shelaiditherself, "Nearlyhadit": nearlyhadit, "Threeturnsandstop": threeturnsandstop, "Whereistherestofme": whereistherestofme, "Itwasonlydamp": itwasonlydamp,
               "Hehasgotoff": hehasgotoff, "Itgoesonlikethat": itgoesonlikethat, "Blowintothisend": blowintothisend, "Goodevening": goodevening, "Itpicksupeverything": itpicksupeverything}
