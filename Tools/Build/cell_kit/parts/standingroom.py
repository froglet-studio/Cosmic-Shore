"""Ten more tall pictures (see murals.py and tallstorey.py), each one big thing from the floor of a cell to its roof: an elephant up on a chair, a giraffe on the bus, an
octopus with its boots to do, a cat up a tree, a bear with a book for everybody's bedtime, a pig and its portrait, a cockerel who has slept in, a dog as long as the
stairs, a sheep who is knitting herself, and a hippopotamus on a wire."""
from __future__ import annotations

import math

import numpy as np

from .bigpictures import HAUL, dog, sunny
from .crosssections import many
from .excursions import OUT, UP
from .friezes import bird, line, man, put, ringed, shape, soft, span
from .headroom import ground, ladder
from .murals import cloud, fish, tall
from .outsides import gull, star
from .storeys import box
from .whereabouts import cat, hen, mouse

SIDES = (-1, 1)


def isitstillthere():
    """He knows how big it is. It is not to do with how big it is."""
    h = span(4) / 2; s = []
    # the chair, bending; the elephant on it with his feet together: back, belly, legs
    s += line((-330, -430), (260, -430), w=14) + line((-330, -390), (260, -390), w=10) + soft((-300, -430), (-350, -640), (-380, -868), w=13) + soft((230, -430), (300, -640), (330, -868), w=13) + line((-335, -600), (285, -600), w=9) + soft((-330, -390), (-420, 0), (-470, 260), w=13) + soft((-270, -390), (-350, 0), (-400, 260), w=10) + many(line((-452 + 22 * i, 180 - 130 * i), (-388 + 22 * i, 180 - 130 * i), w=8) for i in range(4))
    s += soft((-150, 420), (-330, 330), (-370, 80), (-290, -150), (-230, -240), w=14) + soft((-230, -240), (-250, -330), (-240, -386), (-60, -386), (-50, -300), (-40, -200), (0, -210), (20, -300), (20, -386), (200, -386), (210, -300), (190, -200), w=13) + soft((190, -200), (290, -40), (280, 180), (200, 330), w=14)
    s += many(soft((x + 26 * i, -384), (x + 26 * i + 12, -360), (x + 26 * i + 24, -384), w=6) for x in (-220, 60) for i in range(4)) + soft((-370, 60), (-450, 20), (-440, -100), (-470, -160), w=9)
    # his head, ears right out, tusks, eyes looking down; the trunk up over the lamp
    s += soft((-150, 420), (-190, 600), (-60, 740), (120, 740), (230, 600), (200, 330), w=14) + soft((-170, 660), (-390, 780), (-620, 640), (-600, 400), (-420, 330), (-180, 450), w=13) + soft((220, 660), (440, 780), (670, 640), (650, 400), (470, 330), (210, 420), w=13) + soft((-240, 650), (-400, 690), (-520, 590), (-500, 450), w=8) + soft((290, 650), (450, 690), (570, 590), (550, 450), w=8)
    s += many(ringed(x, 570, 40, 10, 13) + ringed(x + 4, 548, 15, 8, 8) + soft((x - 44, 640), (x, 664), (x + 44, 640), w=8) for x in (-60, 100)) + soft((-30, 470), (-40, 300), (60, 240), (190, 300), (330, 470), (400, 700), (520, 820), w=13) + soft((80, 470), (90, 390), (160, 420), (250, 560), (310, 760), (460, 880), w=13) + soft((520, 820), (500, 870), (460, 880), w=10) + many(soft((60 + 46 * i, 262 + 52 * i), (90 + 38 * i, 320 + 60 * i), (96 + 40 * i, 390 + 50 * i), w=6) for i in range(4))
    s += soft((-70, 460), (-120, 380), (-190, 370), (-170, 430), (-110, 480), w=9) + soft((130, 480), (190, 400), (250, 400), w=9)
    # his hands: one at his mouth, one holding up what would have been a skirt
    s += soft((-330, 250), (-480, 120), (-420, 40), (-270, 90), w=12) + soft((260, 200), (420, 100), (380, -60), (290, -60), w=12)
    # the mouse, not very big, with a piece of cheese, wondering what they are all looking at; its hole; its mother
    s += put(mouse(), 560, -868, 3.6, flip=True) + shape((420, -868), (500, -868), (500, -816), w=8) + soft((760, -868), (760, -760), (820, -720), (880, -760), (880, -868), w=11) + put(mouse(), 800, -862, 2.0, flip=True) + many(line((560 + 60 * math.cos(a), -700 + 40 * math.sin(a)), (560 + 100 * math.cos(a), -700 + 70 * math.sin(a)), w=6) for a in (.5, 1.2, 1.9, 2.6))
    # everybody else on something: a man on a table, a cat on the shelf, a lady on a pile of books, the lamp swinging
    s += line((-900, -560), (-620, -560), w=12) + line((-870, -560), (-880, -868), w=10) + line((-650, -560), (-640, -868), w=10) + put(man(.1, UP), -760, -556, 4.4) + line((620, -180), (920, -180), w=11) + many(line((x, -180), (x + 26, -240), w=8) for x in (660, 860)) + put(cat(), 740, -176, 3.4) + box(860, -176, 910, -70, 8) + many(box(-880 + 10 * (i % 2), 60 + 42 * i, -660 + 10 * (i % 3), 98 + 42 * i, 7) for i in range(4)) + line((-932, 56), (-600, 56), w=11) + put(hen(), -760, 232, 2.6)
    s += line((-60, 1000), (-120, 900), w=6) + shape((-190, 880), (-60, 900), (-90, 830), (-200, 810), w=9) + box(640, 180, 880, 460, 10) + soft((670, 220), (740, 300), (800, 260), (850, 330), w=7) + ringed(720, 380, 26, 7, 10) + many(soft((x, y), (x + 20, y + 20), (x + 40, y), w=6) for x, y in ((-900, 700), (-820, 840), (720, 860), (860, 740)))
    return tall(s + ground(h), 4)


def sitattheback():
    """He was told that there were seats upstairs. There were."""
    h = span(4) / 2; s = []
    # the bus, side on, two floors of windows, two wheels, the open platform and its pole
    s += soft((-800, -700), (-820, -300), (-800, 40), (-740, 110), (640, 110), (720, 40), (760, -300), (780, -700), w=14) + line((-800, -700), (-560, -700), w=13) + line((-240, -700), (380, -700), w=13) + line((690, -700), (780, -700), w=13) + line((-812, -300), (760, -300), w=11) + line((-816, -250), (756, -250), w=8)
    for x in (-400, 535):
        s += ringed(x, -720, 136, 14, 24) + ringed(x, -720, 60, 9, 14) + many(ringed(x + 34 * math.cos(a), -720 + 34 * math.sin(a), 8, 6, 6) for a in np.arange(5) * math.tau / 5)
    s += many(box(-740 + 212 * i, -200, -560 + 212 * i, 30, 9) for i in range(7) if i != 3) + many(box(-560 + 212 * i, -580, -390 + 212 * i, -350, 9) for i in range(5)) + box(-770, -680, -620, -350, 10) + line((-690, -680), (-690, -350), w=8) + box(-560, -290, 500, -262, 6)
    # who is in them: hats, a dog, somebody asleep, somebody reading, the driver
    s += many(ringed(x, y, 40, 9, 12) + soft((x - 60, y - 84), (x - 30, y - 50), (x + 30, y - 50), (x + 60, y - 84), w=8) for x, y in ((-650, -110), (-438, -110), (200, -110), (412, -120), (-470, -480), (170, -480), (380, -480))) + shape((-700, -70), (-600, -70), (-620, -30), (-680, -30), w=8) + soft((160, -70), (200, -30), (240, -70), w=9) + put(dog(), 604, -196, 1.3) + put(cat(), -260, -576, 2.2) + box(-90, -560, 20, -430, 8) + line((-35, -560), (-35, -430), w=6) + line((640, -380), (700, -450), w=8) + ringed(690, -430, 40, 9, 13)
    # the giraffe: a neck straight up through the skylight, patches, a face with a bus ticket in its mouth
    s += soft((-160, -200), (-110, 60), (-90, 400), (-70, 660), w=15) + soft((130, -200), (100, 60), (90, 400), (90, 620), w=15) + line((-150, 110), (-190, 170), w=10) + line((130, 110), (170, 170), w=10) + many(shape(*[(x + r * (1 + .16 * math.cos(3 * a + x)) * math.cos(a), y + r * math.sin(a)) for a in np.arange(6) * math.tau / 6], w=8) for x, y, r in ((-40, 20, 46), (50, -80, 40), (40, 120, 42), (-30, 200, 40), (38, 290, 38), (-26, 380, 38), (40, 470, 34), (-12, 560, 32)))
    s += soft((-70, 660), (-50, 800), (50, 880), (180, 860), (310, 770), (440, 720), (480, 660), (440, 600), (300, 600), (90, 620), w=14) + ringed(140, 770, 30, 10, 12) + ringed(150, 772, 11, 8, 7) + ringed(440, 678, 9, 7, 6) + soft((330, 640), (400, 630), (470, 644), w=8) + many(line((x, 870), (x - 14, 940), w=11) + ringed(x - 14, 958, 18, 9, 9) for x in (20, 90)) + soft((-50, 790), (-190, 850), (-240, 790), (-60, 730), w=11) + box(478, 600, 560, 650, 8)
    # the conductor up a ladder, wanting the fare; a queue at the stop; birds sitting along him; wires
    s += put(man(.2, OUT), -230, 116, 3.8) + box(-120, 260, -60, 310, 7) + line((830, -868), (830, -300), w=11) + ringed(830, -250, 50, 11, 14) + many(put(man(.1 * i, UP if i % 2 else OUT, "tall" if i == 1 else None), 800 + 62 * i, -868, 3.2, flip=True) for i in range(2)) + many(put(bird(1.0, 0), x, y, 1.8, flip=f) for x, y, f in ((-560, 114, False), (420, 114, True), (560, 114, True)))
    s += soft((-932, 560), (-560, 500), (-100, 560), w=7) + soft((100, 540), (540, 480), (932, 560), w=7) + cloud(-640, 800, 1.6) + cloud(720, 860, 1.5) + cloud(-420, 930, 1.0) + many(line((-920, -500 + 120 * i), (-850, -500 + 120 * i), w=7) for i in range(4)) + many(gull(x, y, 1.7) for x, y in ((-800, 380), (660, 320), (800, 640)))
    return tall(s + ground(h), 4)


def threemoretogo():
    """That is five. He has only got the one shoelace, but it is the same one."""
    h = span(4) / 2; s = []
    # the head, tilted, a school cap, eyes on the job, tongue out
    s += soft((-210, 260), (-300, 460), (-260, 720), (-60, 860), (160, 820), (290, 640), (270, 420), (190, 260), w=15) + many(ringed(x, 480, 62, 12, 16) + ringed(x - 6, 452, 24, 9, 10) + soft((x - 66, 560), (x, 594), (x + 66, 556), w=9) for x in (-110, 110)) + soft((-70, 340), (0, 316), (80, 344), w=10) + soft((20, 326), (40, 270), (84, 290), (70, 336), w=9) + soft((-190, 740), (-60, 950), (150, 930), (260, 720), w=13) + soft((-190, 740), (20, 780), (260, 720), w=11) + soft((-190, 740), (-340, 700), (-380, 730), (-230, 800), w=10) + ringed(50, 948, 16, 8, 8) + ringed(30, 850, 30, 8, 10)
    # eight arms, in pairs of lines, each ending over a boot; suckers on the near ones
    arms_ = (((-200, 290), (-460, 330), (-700, 180), (-760, -60), (-740, -300)), ((-160, 220), (-380, 160), (-520, -40), (-520, -300), (-520, -520)), ((-90, 180), (-240, 20), (-270, -260), (-250, -560)), ((-10, 180), (-40, -40), (0, -280), (10, -500)), ((70, 180), (180, 0), (240, -260), (250, -560)), ((150, 210), (370, 130), (500, -80), (500, -300), (500, -540)), ((190, 280), (450, 330), (690, 190), (760, -40), (740, -280)))
    for j, a in enumerate(arms_):
        p = soft(*a, n=4)[0][0]; d = np.gradient(p, axis=0); m = np.column_stack([-d[:, 1], d[:, 0]]) / np.linalg.norm(d, axis=1)[:, None]; w = np.linspace(58, 26, len(p))[:, None]
        s += line(*(p + m * w), w=12) + line(*(p - m * w), w=12) + many(ringed(*(p[i] + (.35 if j < 4 else -.35) * m[i] * w[i]), 11 - .4 * i, 6, 7) for i in range(3, len(p) - 2, 2))
    # the boots: five on and laced, one half on, and one that is a flipper
    boot = lambda x, y, f=1: put(shape((-54, 200), (54, 200), (50, 80), (120, 60), (150, 0), (-60, 0), w=11) + line((-60, 26), (146, 26), w=8) + many(line((-30, 170 - 32 * i), (46, 156 - 32 * i), w=6) for i in range(3)), x, y, 1.0, flip=f < 0)
    s += boot(-760, -500, -1) + boot(-520, -740, -1) + boot(-260, -780, -1) + boot(250, -780) + boot(500, -760) + many(line((x, y), (x, -868), w=6) for x, y in ((-760, -500), (-520, -740), (500, -760))) + line((-880, -504), (-640, -504), w=10) + line((-870, -504), (-870, -868), w=9) + line((-650, -504), (-650, -868), w=9)
    s += shape((-40, -520), (60, -520), (40, -600), (140, -840), (-130, -840), (-20, -600), w=11) + many(line((-10 + 10 * i, -620), (-70 + 70 * i, -830), w=6) for i in range(3))
    # the last arm up with a shoe horn, a string of lace, the ones not done yet in a row; a crab with a brush; the shop's boxes
    s += soft((250, 420), (470, 520), (600, 700), (560, 900), w=13) + soft((280, 520), (430, 620), (500, 760), (500, 880), w=13) + soft((500, 880), (440, 980), (560, 990), (570, 900), w=11) + soft((700, -400), (800, -470), (880, -380), (800, -320), (700, -340), (640, -440), w=7) + boot(790, -868)
    s += many(box(620 + 14 * (i % 2), 340 + 92 * i, 900 + 14 * (i % 2), 424 + 92 * i, 9) + line((620 + 14 * (i % 2), 396 + 92 * i), (900 + 14 * (i % 2), 396 + 92 * i), w=5) for i in range(6)) + line((590, 334), (932, 334), w=11)
    s += soft((-900, -120), (-932, 40), w=6) + many(ringed(x, y, r, 6, 9) for x, y, r in ((-480, 700, 22), (-540, 820, 34), (-420, 900, 18), (-700, 640, 26), (-800, 860, 30), (-640, 480, 16), (-860, 500, 20), (380, 220, 16))) + put(fish(), -700, 380, 2.0) + put(fish(), -520, 560, 1.4, flip=True)
    s += soft((560, -868), (520, -820), (580, -780), (660, -790), (690, -830), (650, -868), closed=True, w=9) + many(line((580 + 30 * i, -784), (576 + 34 * i, -744), w=6) + ringed(576 + 34 * i, -734, 10, 6, 7) for i in range(2)) + soft((-140, -868), (-120, -850), (-80, -868), w=7)
    return tall(s + ground(h), 4)


def shewentupherself():
    """She went up by herself. It was very quick. It was the last quick part."""
    h = span(4) / 2; s = []
    # the tree: a trunk with bark, boughs, leaves in lumps
    s += soft((-160, -868), (-90, -500), (-110, -200), (-70, 40), w=14) + soft((170, -868), (90, -500), (110, -200), (80, 40), w=14) + many(soft((-50 + 30 * (i % 3), -760 + 110 * i), (-20 + 30 * (i % 3), -720 + 110 * i), (-40 + 30 * (i % 3), -680 + 110 * i), w=6) for i in range(7)) + soft((-100, -240), (-300, -200), (-460, -80), w=12) + soft((-100, -320), (-320, -300), (-500, -160), w=10) + soft((105, -100), (300, -60), (440, 60), w=12) + soft((105, -190), (330, -160), (490, -20), w=10)
    for x, y, r in ((-560, -40, 150), (-330, 130, 130), (560, 110, 150), (340, 230, 130)):
        s += soft(*[(x + r * (1 + .12 * (i % 2)) * math.cos(i * math.tau / 14), y + .86 * r * (1 + .12 * (i % 2)) * math.sin(i * math.tau / 14)) for i in range(14)], closed=True, w=11, n=2) + many(soft((x + dx, y + dy), (x + dx + 20, y + dy + 18), (x + dx + 40, y + dy), w=6) for dx, dy in ((-80, 20), (10, 50), (-20, -50), (50, -30)))
    # the cat, sitting on the very top, much too big for it, all her fur up, looking down
    s += soft((-190, 40), (-270, 220), (-210, 440), (-120, 540), w=15) + soft((190, 40), (270, 220), (210, 440), (120, 540), w=15) + soft((-190, 40), (-100, 10), (0, 40), (100, 10), (190, 40), w=13) + many(soft((x, 280), (x - 14, 160), (x, 60), w=10) for x in (-70, 70)) + many(line((x + d, 34), (x + d, 74), w=6) for x in (-90, 90) for d in (-20, 6, 30))
    s += many(line((q * 262, 200 + 70 * i), (q * 330, 230 + 74 * i), (q * 250, 250 + 66 * i), w=9) for q in SIDES for i in range(4)) + soft((-120, 540), (-230, 620), (-220, 760), (-110, 830), (110, 830), (220, 760), (230, 620), (120, 540), (0, 510), (-120, 540), w=14) + shape((-216, 760), (-230, 940), (-90, 840), w=13) + shape((216, 760), (230, 940), (90, 840), w=13)
    s += many(ringed(x, 690, 56, 11, 15) + ringed(x, 658, 22, 9, 10) for x in (-92, 92)) + shape((-22, 620), (22, 620), (0, 594), w=9) + soft((0, 594), (-10, 566), (-60, 570), w=8) + soft((0, 594), (10, 566), (60, 570), w=8) + many(line((q * 70, 610 - 12 * i), (q * 270, 640 - 44 * i), w=5) for q in SIDES for i in range(3))
    s += soft((230, 130), (420, 340), (440, 600), (560, 760), (700, 760), w=14) + soft((250, 230), (350, 400), (360, 640), (500, 850), (700, 830), w=14) + soft((700, 760), (750, 790), (700, 830), w=12) + many(line((372 + 24 * i, 470 + 90 * i), (330 + 28 * i, 500 + 96 * i), w=8) for i in range(4))
    # the ladder that comes to half way, a man at the top of it with a saucer; the engine; an old lady; a dog with nothing to say
    s += ladder(-560, -700, -330, -260, 11, 60) + put(man(.2, UP), -330, -330, 3.8) + line((-250, -100), (-190, -100), w=9) + soft((-262, -90), (-220, -70), (-178, -90), w=8)
    s += box(-900, -800, -420, -640, 13) + box(-900, -640, -760, -520, 11) + box(-880, -620, -780, -550, 8) + many(ringed(x, -806, 58, 12, 15) + ringed(x, -806, 18, 7, 8) for x in (-820, -510)) + line((-740, -600), (-430, -600), w=8) + many(line((-700 + 70 * i, -640), (-700 + 70 * i, -600), w=6) for i in range(4)) + ringed(-830, -500, 18, 8, 9)
    s += put(man(.1, UP, "cone"), 380, -868, 4.6, flip=True) + put(man(.3, HAUL), 560, -868, 4.4, flip=True) + put(dog(), 740, -868, 3.0, flip=True) + soft((300, -430), (430, -470), (560, -430), w=9) + many(line((x, -430), (x, -540), w=6) for x in (300, 560)) + soft((-932, 560), (-760, 600), (-600, 560), w=6) + many(put(bird(1.0, 1), x, y, 2.0, flip=f) for x, y, f in ((-640, 420, False), (-800, 660, False), (640, 460, True), (-520, 740, False))) + sunny(770, 880, 50) + cloud(-740, 900, 1.6) + cloud(640, 620, 1.0)
    return tall(s + ground(h), 4)


def onemorechapter():
    """One more chapter. There have been four one more chapters."""
    h = span(4) / 2; s = []
    # the bear in the armchair: chair back, wings, arms; ears, muzzle, spectacles, a dressing gown
    s += soft((-420, -640), (-470, -200), (-430, 300), (-340, 640), (-100, 760), (180, 760), (420, 640), (510, 300), (550, -200), (500, -640), w=14) + soft((-470, -200), (-600, -160), (-640, -300), (-600, -640), w=13) + soft((550, -200), (680, -160), (720, -300), (680, -640), w=13) + line((-600, -640), (680, -640), w=13) + many(line((x, -640), (x, -868), w=13) for x in (-560, 640)) + many(ringed(x, y, 10, 6, 7) for x, y in ((-330, 500), (-150, 660), (40, 700), (230, 660), (410, 500), (-400, 260), (480, 260)))
    s += soft((-140, 240), (-190, 400), (-120, 560), (40, 610), (200, 560), (270, 400), (220, 240), w=14) + many(ringed(x, 570, 56, 12, 14) + ringed(x, 566, 26, 8, 10) for x in (-140, 220)) + ringed(40, 330, 82, 12, 18, .78) + soft((10, 372), (40, 384), (70, 372), (40, 344), closed=True, w=9) + soft((40, 344), (40, 318), (0, 304), w=8) + soft((40, 318), (80, 304), w=8) + many(ringed(x, 440, 48, 10, 14) + ringed(x, 432, 13, 8, 8) for x in (-34, 114)) + line((14, 440), (66, 440), w=9)
    s += soft((-140, 240), (-330, 140), (-380, -120), (-280, -300), w=13) + soft((220, 240), (410, 140), (460, -120), (360, -300), w=13) + soft((-90, 220), (40, 60), (170, 220), w=10) + soft((-330, -420), (-380, -560), (-420, -800), (-250, -868), (-120, -800), (-100, -560), w=13) + soft((180, -560), (200, -800), (330, -868), (500, -800), (460, -560), (410, -420), w=13)
    # the book, very wide, with a picture in it
    s += soft((40, -60), (-140, 0), (-360, -30), w=13) + soft((40, -60), (220, 0), (440, -30), w=13) + line((-360, -30), (-400, -380), w=12) + line((440, -30), (480, -380), w=12) + soft((-400, -380), (-180, -330), (40, -400), w=12) + soft((480, -380), (260, -330), (40, -400), w=12) + line((40, -60), (40, -400), w=9) + many(ringed(x, -210, 34, 9, 9) for x in (-392, 472))
    s += many(line((-320, -90 - 38 * i), (-40, -70 - 38 * i - 6 * (i % 2)), w=6) for i in range(7)) + soft((110, -300), (200, -180), (270, -260), (340, -150), (420, -300), w=8) + ringed(350, -90, 26, 7, 10) + box(150, -300, 210, -250, 6)
    # small beds in a row along the floor and one on each arm: a fox, a mouse, an owl who is not tired; a lamp; slippers; the moon in the window
    for x, who in ((-760, 0), (-20, 1), (170, 2), (840, 3)):
        w = 90 if who in (1, 2) else 84
        s += box(x - w, -800, x + w, -740, 9) + many(line((x + q * w, -868), (x + q * w, -640), w=8) for q in SIDES) + soft((x - w, -740), (x - .3 * w, -680), (x + .5 * w, -690), (x + w, -740), w=8) + ringed(x - .55 * w, -664, 24, 8, 10) + many(line((x - .55 * w + q * 14, -644), (x - .55 * w + q * 22, -612), w=6) for q in SIDES)
    s += put(mouse(), -610, -160, 2.8) + put(mouse(), 620, -160, 2.8, flip=True) + soft((740, 40), (700, 160), (740, 260), (810, 270), (860, 180), (840, 40), closed=True, w=11) + many(ringed(x, 196, 25, 8, 10) for x in (762, 822)) + line((680, 30), (932, 30), w=11) + many(line((x, 30), (x, -30), w=7) for x in (770, 820)) + shape((784, 170), (802, 170), (793, 150), w=7)
    s += line((-800, -560), (-800, 260), w=11) + shape((-920, 260), (-680, 260), (-730, 470), (-870, 470), w=13) + line((-740, 250), (-740, 170), w=6) + ringed(-740, 160, 10, 6, 7) + box(-900, 640, -480, 980, 11) + line((-690, 640), (-690, 980), w=8) + line((-900, 810), (-480, 810), w=8) + soft((-600, 900), (-560, 940), (-590, 860), (-540, 850), (-600, 900), w=8) + star(-800, 900, 22) + star(-820, 720, 16) + star(-560, 720, 18)
    s += many(soft((640, 560 + 80 * i), (700, 590 + 80 * i), (660, 620 + 80 * i), (730, 650 + 80 * i), w=7) for i in range(0, 5, 2)) + line((560, 420), (932, 420), w=10) + many(box(600 + 48 * i, 424, 642 + 48 * i, 520 + 22 * (i % 3), 7) for i in range(6))
    return tall(s + ground(h), 4)


def agoodlikeness():
    """It is a very good likeness. Nobody has asked of what."""
    h = span(4) / 2; s = []
    # the easel, and the picture on it: a swan
    s += box(-20, -260, 720, 640, 14) + box(20, -220, 680, 600, 7) + line((80, -260), (-60, -868), w=13) + line((620, -260), (760, -868), w=13) + line((350, 640), (350, 860), w=12) + line((-60, -300), (760, -300), w=13) + line((350, -300), (350, -700), w=9)
    s += soft((120, -60), (180, 60), (340, 70), (500, 40), (600, 130), (560, -40), (460, -120), (260, -130), (120, -60), w=12) + soft((130, -50), (80, 120), (210, 230), (260, 340), (200, 440), (120, 420), (90, 370), w=12) + soft((200, 20), (180, 140), (290, 240), (340, 360), (260, 500), (130, 500), (90, 430), w=12) + shape((92, 430), (92, 372), (30, 380), w=9) + ringed(160, 456, 11, 7, 7) + soft((260, 40), (380, 60), (500, 0), w=9) + soft((280, 0), (380, 10), (470, -40), w=8) + soft((50, -160), (200, -180), (350, -160), (500, -180), (650, -160), w=8) + ringed(560, 480, 56, 9, 14)
    # the pig: a beret, one eye shut, thumb out, the brush, a smock; round behind
    s += soft((-360, 300), (-470, 420), (-440, 600), (-280, 680), (-130, 620), (-90, 480), (-170, 340), (-360, 300), w=14) + ringed(-150, 430, 74, 13, 16, .86) + many(ringed(x, 432, 15, 8, 8) for x in (-178, -122)) + ringed(-250, 560, 28, 10, 11) + ringed(-242, 562, 11, 8, 7) + soft((-180, 570), (-150, 588), (-116, 574), w=9) + soft((-320, 330), (-260, 300), (-200, 330), w=9) + soft((-440, 580), (-560, 620), (-560, 500), (-450, 480), w=12)
    s += soft((-480, 640), (-560, 760), (-380, 860), (-160, 800), (-120, 680), (-280, 700), (-480, 640), w=13) + soft((-350, 836), (-340, 890), (-310, 884), w=9) + soft((-420, 320), (-620, 160), (-760, -180), (-720, -520), w=14) + soft((-240, 290), (-160, 60), (-130, -240), (-180, -520), w=14) + soft((-720, -520), (-600, -560), (-450, -530), (-300, -560), (-180, -520), w=13) + soft((-740, -340), (-840, -330), (-850, -420), (-780, -420), (-800, -360), (-900, -390), w=10)
    s += many(line((x, -540), (x + 6, -780), w=13) + line((x + 120, -540), (x + 114, -780), w=13) + shape((x - 10, -780), (x + 124, -780), (x + 140, -868), (x - 20, -868), w=11) for x in (-640, -400)) + soft((-300, 260), (-240, 200), (-340, 180), (-300, 260), w=9) + soft((-330, 250), (-420, 190), (-340, 180), w=9)
    s += soft((-200, 160), (-60, 120), (40, 240), w=13) + soft((-160, 60), (-20, 30), (80, 200), w=13) + line((20, 180), (130, 330), w=10) + soft((130, 330), (128, 376), (156, 352), (130, 330), w=8) + soft((-560, 60), (-420, -40), (-280, -20), w=12) + soft((-300, -120), (-420, -20), (-300, 90), (-120, 70), (-70, -40), (-180, -130), closed=True, w=12) + many(ringed(x, y, 20, 8, 9) for x, y in ((-300, 20), (-230, 40), (-160, 0), (-260, -60)))
    # what he is looking at: himself in a glass on the wall, and a swan going past the window who has not been asked
    s += ringed(-770, 760, 130, 13, 20, 1.2) + ringed(-770, 740, 66, 9, 14) + ringed(-756, 720, 26, 7, 9) + many(ringed(x, 756, 7, 6, 6) for x in (-796, -744)) + many(shape((-770 + q * 60, 780), (-770 + q * 70, 830), (-770 + q * 30, 802), w=7) for q in SIDES)
    s += put(man(.1, OUT, "tall"), 850, -868, 4.4, flip=True) + put(cat(), 520, -868, 3.0, flip=True) + many(box(140 + 60 * i, -868, 190 + 60 * i, -800 + 16 * (i % 2), 8) for i in range(3)) + soft((-932, 280), (-860, 320), (-840, 240), w=7) + many(soft((x, y), (x + 14, y + 26), (x + 34, y + 10), w=6) for x, y in ((820, 200), (860, 400), (800, 620), (-860, 60), (-620, 360))) + box(780, 700, 920, 940, 9) + line((790, 760), (910, 760), w=6) + sunny(850, 860, 26) + line((420, 860), (440, 980), w=6) + many(put(mouse(), x, 646, 1.9, flip=f) for x, f in ((120, False), (560, True)))
    return tall(s + ground(h), 4)


def fiveminutesmore():
    """It has gone six. It has gone seven. They have sent the sheep in to have a word."""
    h = span(4) / 2; s = []
    # the bed, seen from its foot corner: brass rails, a quilt in squares over a long hill
    s += many(line((x, -868), (x, 260), w=12) + ringed(x, 286, 24, 10, 11) for x in (-820, -420)) + line((-820, 200), (-420, 200), w=11) + many(line((-740 + 80 * i, 200), (-740 + 80 * i, -200), w=8) for i in range(4)) + many(line((x, -868), (x, -200), w=12) + ringed(x, -174, 24, 10, 11) for x in (420, 760)) + line((420, -260), (760, -260), w=11) + line((-820, -600), (760, -600), w=12)
    s += soft((-440, -160), (-200, -60), (60, -100), (300, -40), (420, -200), w=14) + soft((-440, -160), (-470, -420), (-440, -560), w=12) + many(soft((-440, -290 - 110 * i), (-120, -210 - 110 * i), (160, -240 - 110 * i), (420, -300 - 100 * i), w=8) for i in range(3)) + many(soft((-300 + 130 * i, -110 + 20 * (i % 2)), (-310 + 130 * i, -330), (-290 + 130 * i, -590), w=8) for i in range(5)) + many(line((-440 + 80 * i, -600), (-420 + 80 * i, -660), (-400 + 80 * i, -600), w=7) for i in range(10))
    # the cockerel in it: comb flat under a nightcap, one eye shut, beak open, wing over the clock
    s += soft((-760, -170), (-820, 0), (-760, 110), (-560, 140), (-440, 60), (-420, -120), w=11) + soft((-440, -110), (-400, 180), (-460, 420), (-360, 600), (-160, 640), (-10, 540), (0, 380), (-90, 200), (-60, -70), w=15) + shape((0, 500), (170, 450), (10, 400), w=12) + shape((0, 390), (130, 350), (-20, 330), w=11) + soft((-150, 470), (-110, 446), (-60, 466), w=11) + many(line((-140 + 34 * i, 456), (-146 + 36 * i, 424), w=6) for i in range(3)) + soft((-60, 320), (-20, 220), (-90, 180), (-120, 300), w=11)
    s += soft((-440, 500), (-330, 760), (-100, 880), (160, 800), (300, 620), w=13) + soft((-10, 560), (60, 660), (160, 700), (300, 620), w=12) + soft((-440, 500), (-240, 580), (-10, 560), w=12) + ringed(310, 580, 44, 11, 13) + many(soft((-360 + 90 * i, 630 + 60 * i), (-300 + 90 * i, 560 + 60 * i), w=8) for i in range(3))
    s += soft((-40, 130), (170, 190), (400, 120), (560, 180), w=14) + soft((-40, 10), (160, 60), (380, 0), (520, 60), w=14) + many(soft((540 - 12 * i, 180 - 40 * i), (640 - 10 * i, 190 - 50 * i), (560 - 12 * i, 140 - 40 * i), w=10) for i in range(4))
    # the clock, two bells, jumping; the note of it all round
    s += ringed(700, 330, 130, 14, 22) + ringed(700, 330, 100, 7, 18) + line((700, 330), (700, 400), w=10) + line((700, 330), (640, 300), w=10) + many(soft((700 + q * 40, 470), (700 + q * 70, 540), (700 + q * 140, 500), (700 + q * 110, 430), w=11) + line((700 + q * 80, 230), (700 + q * 120, 180), w=11) for q in SIDES) + line((700, 460), (700, 560), w=9) + ringed(700, 572, 15, 8, 8) + many(line((700 + 190 * math.cos(a), 340 + 210 * math.sin(a)), (700 + 240 * math.cos(a), 340 + 260 * math.sin(a)), w=9) for a in (.2, .7, 1.2, 1.95, 2.45, 2.95)) + line((580, 170), (860, 170), w=10)
    # the sun, looking at its watch, only half way up; who has come in: a sheep, a cow at the window, hens on the rail
    sheep = soft((-60, 60), (-80, 100), (-40, 130), (0, 120), (40, 134), (76, 100), (66, 60), (20, 44), (-30, 44), closed=True, w=9) + soft((60, 110), (100, 120), (124, 90), (96, 66), (66, 80), w=8) + ringed(100, 98, 6, 5, 6) + many(line((x, 46), (x, 0), w=8) for x in (-40, -10, 30, 52))
    s += put(sheep, -640, -868, 1.9) + put(sheep, 580, -868, 1.7, flip=True) + put(sheep, -120, -868, 1.3) + many(put(hen(), x, y, 2.2, flip=f) for x, y, f in ((-690, 206, False), (590, -254, True))) + ringed(-700, 720, 130, 12, 20) + many(line((-700 + 160 * math.cos(a), 720 + 160 * math.sin(a)), (-700 + 210 * math.cos(a), 720 + 210 * math.sin(a)), w=9) for a in np.arange(12) * math.tau / 12) + many(ringed(x, 750, 13, 7, 8) for x in (-746, -660)) + soft((-740, 690), (-700, 676), (-656, 690), w=9)
    s += many(line((x, y), (x + 50 * k, y), (x, y - 56 * k), (x + 50 * k, y - 56 * k), w=9) for x, y, k in ((380, 800, .8), (500, 900, 1.1), (680, 980, 1.4)))
    return tall(s + ground(h), 4)


def halfofhimishome():
    """The front of him has been in for ten minutes. The back is still wiping its feet."""
    h = span(4) / 2; s = []
    # the stairs: four flights back and forth to the top, with a banister
    F = ((-640, -868, 480, -420), (480, -420, -480, 0), (-480, 0, 460, 400), (460, 400, -300, 720))
    for j, (x0, y0, x1, y1) in enumerate(F):
        n = 9; p = []
        for i in range(n):
            p += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * (i + 1) / n), (x0 + (x1 - x0) * (i + 1) / n, y0 + (y1 - y0) * (i + 1) / n)]
        s += line((x0, y0), *p, w=10) + line((x0 + (40 if x1 > x0 else -40), y0 - 34), (x1, y1 - 60), w=8)
    s += many(line((x0, y), (x1, y), w=11) + line((x0, y - 34), (x1, y - 34), w=7) for x0, x1, y in ((480, 760, -420), (-760, -480, 0), (460, 760, 400), (-760, -300, 720)))
    # the dog: one very long body lying up all of it, and a pair of legs now and then
    way = [(-880, -640), (-720, -690), (-560, -650), (-100, -470), (380, -270), (600, -230), (690, -130), (560, -40), (140, 130), (-360, 180), (-600, 200), (-680, 300), (-560, 390), (-100, 420), (340, 600), (580, 610), (660, 710), (540, 790), (180, 860), (-180, 900)]
    p = soft(*way, n=4)[0][0]; d = np.gradient(p, axis=0); m = np.column_stack([-d[:, 1], d[:, 0]]) / np.linalg.norm(d, axis=1)[:, None]
    s += line(*(p + 58 * m), w=15) + line(*(p - 58 * m), w=15)
    s += many(line(p[i] - np.array([0, 58]) + np.array([k, 0]), p[i] + np.array([k, -118]), p[i] + np.array([k + 26 * f, -122]), w=11) for i, f in ((10, 1), (17, 1), (36, -1), (54, 1), (68, -1)) for k in (-22, 22))
    # the coat: a tartan band half way, the tail on the mat, the face at the top with a lead in it
    s += many(line(p[i] + 58 * m[i], p[i] - 58 * m[i], w=8) for i in (30, 31, 33, 34, 44, 45, 47, 48)) + soft((-880, -590), (-930, -500), (-900, -380), (-850, -420), w=12) + soft((-880, -640), (-860, -740), (-800, -790), (-760, -868), w=13) + soft((-740, -740), (-730, -800), (-700, -868), w=13) + line((-810, -866), (-680, -866), w=9)
    s += soft((-180, 958), (-300, 990), (-430, 940), (-600, 900), (-680, 860), (-660, 800), (-520, 790), (-380, 800), (-260, 830), (-180, 842), w=14) + ringed(-668, 850, 24, 11, 10) + ringed(-440, 890, 19, 9, 9) + soft((-330, 960), (-240, 900), (-250, 780), (-330, 730), (-380, 800), (-350, 900), w=12) + soft((-620, 806), (-560, 770), (-500, 794), w=8) + soft((-600, 790), (-660, 700), (-560, 640), (-480, 700), w=7)
    # a man on the bottom step holding the door for the rest; a girl at the top with the towel; doors, a clock, pictures, a cat on a landing
    s += put(man(.2, OUT), 560, -868, 4.4, flip=True) + box(700, -868, 920, -480, 11) + ringed(736, -680, 12, 7, 8) + box(640, -868, 700, -850, 7) + put(man(.1, UP), -800, 726, 3.0) + box(-932, 726, -860, 980, 9) + put(cat(), -680, 4, 2.2) + put(mouse(), 700, 404, 2.2, flip=True)
    s += box(800, -340, 910, 60, 10) + ringed(855, 0, 38, 8, 12) + line((855, 0), (855, 24), w=6) + line((855, 0), (872, -8), w=6) + line((855, -90), (855, -220), w=6) + ringed(855, -240, 18, 7, 9) + many(box(x, y, x + 110, y + 130, 9) + ringed(x + 55, y + 74, 24, 6, 9) for x, y in ((-900, 260), (800, 560), (-900, -300), (-200, -300))) + many(soft((x, -866), (x + 20, -840), (x + 40, -866), w=6) for x in (-520, -460, -400)) + box(-932, -868, -660, -884, 6)
    return tall(s + ground(h), 4)


def straightfromthesheep():
    """It saves such a lot of time. She has nearly finished the back."""
    h = span(4) / 2; s = []
    # her, sitting: wool in curls down one side and at the top, bare on the other where it has gone
    curls = [(-380, -560), (-470, -430), (-500, -270), (-490, -110), (-440, 40), (-350, 160), (-240, 250)]
    s += sum((soft((x0, y0), (x0 - 90 + 20 * (i > 3), 0.5 * (y0 + y1) + (30 if i > 3 else 0)), (x1, y1), w=14) for i, ((x0, y0), (x1, y1)) in enumerate(zip(curls, curls[1:]))), []) + many(soft((x, y), (x + 34, y + 34), (x + 60, y), (x + 34, y - 20), (x + 14, y + 2), w=8) for x, y in ((-420, -400), (-330, -260), (-430, -200), (-330, -80), (-400, 0), (-250, 60), (-230, -340), (-240, -160), (-300, -480)))
    s += soft((130, 230), (210, 60), (200, -200), (150, -420), (120, -560), w=13) + many(soft((190 - 6 * i, 40 - 130 * i), (160, 10 - 130 * i), (190 - 6 * i, -20 - 130 * i), w=7) for i in range(4))
    # her face, spectacles, ears, a topknot; legs in striped stockings; the rocking chair
    s += soft((-190, 260), (-220, 440), (-150, 580), (0, 630), (130, 560), (170, 420), (120, 270), (-30, 190), (-190, 260), w=14) + many(ringed(x, 450, 50, 11, 15) + ringed(x + 2, 434, 14, 9, 8) for x in (-90, 60)) + line((-42, 450), (12, 450), w=9) + soft((-60, 320), (-20, 300), (20, 320), (-20, 344), closed=True, w=9) + soft((-20, 300), (-24, 262), (-70, 254), w=8) + many(soft((-20 + q * 160, 500), (-20 + q * 290, 540), (-20 + q * 330, 440), (-20 + q * 170, 440), w=12) for q in SIDES) + many(ringed(x, y, 46, 11, 12) for x, y in ((-110, 640), (-20, 680), (70, 640), (-60, 730), (30, 730)))
    s += many(soft((x, -560), (x + 60, -680), (x + 40, -800), w=13) + soft((x + 90, -540), (x + 150, -680), (x + 130, -800), w=13) + many(line((x + 40 + 12 * i, -620 - 50 * i), (x + 140 - 4 * i, -620 - 50 * i), w=8) for i in range(3)) + shape((x + 30, -800), (x + 136, -800), (x + 200, -840), (x + 20, -840), w=10) for x in (-240, 0))
    s += soft((-640, -780), (-400, -868), (0, -880), (360, -868), (580, -790), w=14) + line((-440, -560), (260, -560), w=13) + line((-440, -560), (-600, 420), w=12) + line((-380, -560), (-520, 420), w=9) + line((-610, 420), (-500, 420), w=11) + line((-460, -560), (-480, -826), w=12) + line((240, -560), (300, -840), w=12)
    # the needles, the thread straight off her back, the jumper coming down off them, longer than she is, over the floor and up
    s += line((180, 120), (560, 330), w=11) + line((620, 120), (240, 330), w=11) + ringed(566, 336, 16, 8, 8) + ringed(234, 336, 16, 8, 8) + soft((130, 100), (260, 60), (300, 150), w=13) + soft((150, -20), (320, -30), (370, 120), w=13) + soft((-240, 250), (-340, 420), (-420, 660), (-160, 860), (240, 780), (420, 420), (400, 250), w=7)
    s += soft((250, 160), (240, -120), (270, -420), (330, -640), (480, -720), w=13) + soft((560, 160), (570, -100), (590, -340), (660, -480), (820, -540), w=13) + many(soft((250 + 3 * i, 90 - 90 * i), (400, 70 - 90 * i), (566, 90 - 90 * i), w=7) for i in range(6)) + many(line((280 + 48 * i, 60 - 180 * j), (304 + 48 * i, 14 - 180 * j), (328 + 48 * i, 60 - 180 * j), w=7) for i in range(5) for j in range(3))
    s += soft((480, -720), (700, -760), (860, -700), (932, -640), w=13) + soft((820, -540), (880, -520), (932, -500), w=13) + many(line((640 + 90 * i, -746), (700 + 80 * i, -560 + 10 * i), w=7) for i in range(3))
    # those waiting to be told that it fits: three lambs in one jumper; a cat with the ball that there is not; a ram at the door, shorn, in a blanket
    lamb = soft((-60, 60), (-80, 100), (-40, 130), (0, 120), (40, 134), (76, 100), (66, 60), (20, 44), (-30, 44), closed=True, w=9) + soft((60, 110), (100, 120), (124, 90), (96, 66), (66, 80), w=8) + ringed(100, 98, 6, 5, 6) + many(line((x, 46), (x, 0), w=8) for x in (-40, -10, 30, 52))
    s += put(lamb, -800, -868, 1.5) + put(cat(), 760, -868, 2.6, flip=True) + box(620, 420, 910, 760, 11) + line((765, 420), (765, 760), w=7) + line((620, 590), (910, 590), w=7) + put(lamb, 760, 426, .9) + many(line((x, 980), (x + 30, 900), w=6) for x in (640, 760, 880))
    s += box(-900, 200, -680, 560, 10) + put(lamb, -800, 270, .8) + soft((-860, 460), (-790, 500), (-720, 460), w=7) + line((-932, -200), (-640, -200), w=11) + many(ringed(-880 + 92 * i, -150, 42, 9, 12) + soft((-906 + 92 * i, -160), (-880 + 92 * i, -130), (-850 + 92 * i, -146), w=5) for i in range(3)) + many(ringed(-834 + 92 * i, -76, 42, 9, 12) for i in range(2))
    s += many(soft((x, 940), (x + 60, 890), (x + 120, 940), w=8) for x in (-900, -780, -660, 380, 500))
    return tall(s + ground(h), 4)


def dontclapyet():
    """You may clap at the end. She has asked people not to breathe out all at once, either."""
    h = span(4) / 2; s = []
    # two poles, their platforms and guys, and the wire, with a deep bend in it
    s += many(line((q * 800, -868), (q * 800, 330), w=14) + line((q * 740, -868), (q * 740, 330), w=9) + many(line((q * 740, -800 + 110 * i), (q * 800, -800 + 110 * i), w=7) for i in range(10)) + line((q * 660, 330), (q * 900, 330), w=13) + line((q * 800, 330), (q * 800, 480), w=10) + line((q * 900, 330), (q * 932, -500), w=6) for q in SIDES)
    s += soft((-740, 340), (-420, 60), (-90, -165), (90, -165), (420, 60), (740, 340), w=11)
    # her: round, a frill about the middle, on the tips of two feet; a face with nothing on it but the end of the wire
    s += soft((-250, 330), (-340, 200), (-300, 40), (-150, -10), (0, 10), (150, -10), (300, 40), (340, 200), (250, 330), w=15) + soft((-320, 100), (-460, 60), (-400, 30), (-470, -30), (-360, -20), (-340, -90), (-240, -50), (-160, -110), (-80, -60), (0, -116), (80, -60), (160, -110), (240, -50), (340, -90), (360, -20), (470, -30), (400, 30), (460, 60), (320, 100), w=12)
    s += soft((-130, -70), (-120, -150), (-60, -160), (-40, -60), w=11) + soft((40, -60), (60, -160), (120, -150), (130, -70), w=11)
    s += soft((-250, 330), (-260, 460), (-200, 600), (-90, 680), (90, 680), (200, 600), (260, 460), (250, 330), w=15) + soft((-250, 420), (-330, 330), (-240, 220), (0, 190), (240, 220), (330, 330), (250, 420), (0, 470), closed=True, w=14) + many(ringed(x, 370, 26, 11, 10) for x in (-100, 100)) + many(ringed(x, 570, 32, 10, 12) + ringed(x + 10, 570, 12, 8, 7) + soft((x - 40, 620), (x, 640), (x + 40, 618), w=8) for x in (-90, 90)) + many(soft((q * 150, 660), (q * 210, 760), (q * 260, 640), w=12) for q in SIDES) + soft((-130, 262), (0, 236), (130, 262), w=10) + many(box(x - 20, 222, x + 20, 252, 7) for x in (-60, 60))
    # a parasol in one hand, a long pole across in the other, a plume
    s += soft((300, 220), (440, 250), (520, 380), w=14) + soft((-300, 220), (-420, 190), (-500, 130), w=14) + line((500, 330), (620, 760), w=10) + soft((400, 760), (430, 900), (590, 980), (760, 900), (820, 700), w=13) + soft((400, 760), (470, 780), (520, 740), (600, 770), (670, 720), (750, 750), (820, 700), w=11) + soft((590, 980), (540, 880), (520, 740), w=8) + soft((590, 980), (660, 880), (670, 720), w=8) + line((590, 980), (598, 1000), w=8)
    s += soft((0, 690), (-60, 860), (-190, 900), (-240, 820), (-160, 800), (-60, 860), w=11) + many(line((-90 - 34 * i, 868 + 8 * i), (-96 - 40 * i, 800 + 14 * i), w=6) for i in range(3))
    # below: a man with a very small cushion, a band that has stopped, everybody looking up, a mouse on the far platform sawing
    s += put(man(.4, UP), 40, -868, 4.8) + box(-20, -500, 200, -440, 10) + soft((-20, -470), (90, -430), (200, -470), w=6) + put(man(.1, OUT, "tall"), -440, -868, 4.6) + put(man(.2, HAUL, "cone"), 380, -868, 4.4, flip=True) + many(ringed(x, y, 34, 9, 10) + many(ringed(x + d, y + 6, 7, 5, 6) for d in (-10, 12)) + ringed(x, y - 16, 9, 5, 7) + soft((x - 54, y - 80), (x, y - 38), (x + 54, y - 80), w=8) for x, y in ((-640, -780), (-540, -780), (-300, -780), (-200, -780), (240, -780), (520, -780), (620, -780)))
    s += put(mouse(), 700, 336, 2.6, flip=True) + shape((560, 372), (660, 420), (664, 398), (572, 352), w=7) + put(man(.1, UP), -780, 336, 2.6) + many(star(x, y, r) for x, y, r in ((-640, 800, 34), (-420, 920, 24), (-860, 640, 26), (-500, 660, 20), (860, 560, 24), (300, 860, 22)))
    s += soft((-932, 900), (-700, 960), (-500, 1000), w=8) + soft((932, 860), (860, 940), (780, 1000), w=8) + many(line((-560, -640 + 60 * i), (-540, -620 + 60 * i), w=6) for i in range(3)) + many(soft((x, -560), (x + 14, -530), (x + 30, -556), w=6) for x in (-260, 300, 560))
    return tall(s + ground(h), 4)


STANDINGROOM = {
    "Isitstillthere": isitstillthere, "Sitattheback": sitattheback, "Threemoretogo": threemoretogo, "Shewentupherself": shewentupherself, "Onemorechapter": onemorechapter,
    "Agoodlikeness": agoodlikeness, "Fiveminutesmore": fiveminutesmore, "Halfofhimishome": halfofhimishome, "Straightfromthesheep": straightfromthesheep, "Dontclapyet": dontclapyet,
}
