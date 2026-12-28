"""Ten more tall pictures (see murals.py and takenasread.py), each one big thing from the floor of a cell to its roof: a polar bear with a cornet, a walrus on the
chandelier, a bat with the paper, a hippopotamus whose bath has come through, a heron stood in the hall, a chest of drawers with somebody in every one, a stag whose
antlers have been let, a beaver with one bite to go, a thermometer that has been complained to, and an albatross who is taking passengers."""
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

BOTH = (-1, 1)


def penguin(x, y, k, d=1):
    """Upright on y, a hundred and sixty high at k = 1, looking along d."""
    q = lambda *v: tuple((x + d * k * a, y + k * b) for a, b in v)
    return (soft(*q((-38, 0), (-56, 70), (-34, 130), (0, 160), (34, 130), (56, 70), (38, 0)), w=11, closed=True) + line(*q((30, 134), (72, 124), (32, 114)), w=9)
            + soft(*q((-20, 6), (-26, 70), (4, 106), (32, 70), (24, 6)), w=8) + ringed(x + d * 12 * k, y + 132 * k, 6 * k, 7, 6) + many(line(*q((e * 20, 0), (e * 20 + 24, -8)), w=9) for e in BOTH))


def oneofeach():
    """He was asked which one, and he said that he did not like to choose."""
    h = span(4) / 2; s = []
    # the bear, sat on the pavement from behind the cornet: pear of a body, round ears, long nose turned up, both paws round the cone, soles of his feet to the front
    s += soft((-560, -840), (-660, -600), (-620, -300), (-500, -60), (-420, 40), w=16) + soft((-60, -840), (0, -640), (-30, -420), w=16) + line((-560, -840), (-60, -840), w=14)
    s += soft((-420, 40), (-470, 180), (-400, 320), (-250, 350), (-110, 300), (20, 270), (50, 200), (-20, 150), (-130, 120), (-170, 40), w=16) + arc(-410, 330, 62, .3, 4.2, 11, 13) + arc(-250, 366, 58, -.4, 3.4, 11, 13)
    s += ringed(-190, 254, 18, 11, 9) + ringed(26, 238, 26, 13, 9) + soft((-90, 150), (-60, 190), (0, 196), w=9) + soft((-330, 250), (-290, 210), (-300, 160), w=8)
    s += soft((-500, -80), (-400, -260), (-200, -330), (0, -300), (70, -250), w=15) + soft((-460, -230), (-340, -400), (-150, -440), (20, -410), (80, -360), w=15) + many(line((70, -262 - 30 * i), (150, -268 - 30 * i), w=8) for i in range(4))
    s += many(arc(x, -760, 100, 0, TURN, 15, 14) + ringed(x, -780, 40, 9, 9) + many(ringed(x + 60 * math.cos(a), -760 + 64 * math.sin(a), 14, 7, 7) for a in (.6, 1.57, 2.54)) for x in (-470, -150))
    # the cone and nine on it, one of each, leaning a little more each time, and what is on the top
    s += line((105, -90), (225, -640), w=15) + line((365, -90), (245, -640), w=15) + line((105, -90), (365, -90), w=13) + line((225, -640), (245, -640), w=13) + many(line((119 + 44 * i, -90), (187 + 24 * i, -460 - 40 * (i % 2)), w=7) for i in range(5)) + many(line((353 - 44 * i, -90), (285 - 24 * i, -460 - 40 * (i % 2)), w=7) for i in range(5))
    at = [(235 + 26 * math.sin(1.1 * i) + 11 * i, -50 + 112 * i) for i in range(9)]
    for i, (x, y) in enumerate(at):
        r = 142 - 6 * i; s += arc(x, y, r, -.35, math.pi + .35, 14, 14, .86) + many(soft((x - r + (j + .1) * r / 2.5, y - 34), (x - r + (j + .5) * r / 2.5, y - 62), (x - r + (j + .9) * r / 2.5, y - 34), w=9) for j in range(5))
        s += (many(ringed(x - 60 + 40 * j, y + 40 + 20 * (j % 2), 10, 7, 6) for j in range(4)) if i % 3 == 0 else many(line((x - 70 + 44 * j, y + 30 + 18 * (j % 2)), (x - 50 + 44 * j, y + 48 + 18 * (j % 2)), w=7) for j in range(4)) if i % 3 == 1 else soft((x - 80, y + 40), (x - 30, y + 66), (x + 20, y + 40), (x + 70, y + 66), w=7))
    s += ringed(at[-1][0] + 4, 970, 26, 11, 10) + soft((at[-1][0] + 8, 994), (at[-1][0] + 40, 1030), w=8)
    # the van, very small, and the man in it with his head on the counter; the queue, which was behind him; a gull who can wait; a drip with a bucket under it
    s += box(560, -800, 910, -480, 14) + box(620, -660, 860, -540, 11) + many(soft((590 + 60 * i, -480), (620 + 60 * i, -520), (650 + 60 * i, -480), w=9) for i in range(5)) + many(ringed(x, -816, 46, 12, 11) for x in (640, 830)) + ringed(700, -630, 26, 9, 9) + line((640, -660), (670, -640), w=8) + line((760, -480), (720, -390), w=8) + line((760, -480), (800, -390), w=8) + arc(760, -390, 44, 0, math.pi, 8, 9)
    s += put(man(.3, OUT), -860, -868, 3.6) + put(man(.6, OUT), -760, -868, 2.6) + gull(620, 560, 3.0) + gull(-660, 760, 2.6) + many(cloud(x, y, k) for x, y, k in ((-700, 560, 2.6), (740, 820, 2.2), (-200, 800, 2.4))) + put(bird(1.0), 700, -330, 2.6)
    s += soft((356, -40), (430, -160), (446, -330), w=9) + ringed(448, -370, 12, 8, 7) + ringed(450, -460, 12, 8, 7) + line((400, -700), (420, -840), w=11) + line((500, -700), (480, -840), w=11) + line((420, -840), (480, -840), w=11) + arc(450, -700, 50, 0, TURN, 11, 9, .3)
    s += many(line((720 + 80 * math.cos(a), 200 + 80 * math.sin(a)), (720 + 150 * math.cos(a), 200 + 150 * math.sin(a)), w=9) for a in np.arange(12) * TURN / 12) + ringed(720, 200, 62, 13, 14)
    return tall(s + ground(h), 4)


def mindthecandles():
    """He says that it was the only seat left with a view, and has anybody got a match."""
    h = span(4) / 2; s = []
    # the chain, let down from the roof and beginning to go; the walrus sat in the middle of the great ring of it, hands folded, tusks, very calm
    s += many(ringed(0, 990 - 56 * i, 24, 10, 8, 1.3) for i in range(4)) + line((-40, 780), (40, 780), w=13) + line((-40, 780), (-640, 150), w=11) + line((40, 780), (640, 150), w=11)
    s += soft((-330, 130), (-380, 330), (-280, 520), (-170, 620), (-120, 720), (0, 760), (120, 720), (170, 620), (280, 520), (380, 330), (330, 130), w=16) + many(ringed(d * 54, 670, 13, 10, 8) for d in BOTH)
    s += many(soft((0, 600), (d * 60, 634), (d * 130, 590), (d * 120, 520), (d * 50, 506), (0, 540), w=12) + shape((d * 40, 508), (d * 84, 510), (d * 70, 330), w=11) + many(line((d * 90, 570 - 18 * i), (d * 210, 590 - 34 * i), w=7) for i in range(3)) for d in BOTH) + ringed(0, 612, 18, 11, 8)
    s += many(soft((d * 330, 400), (d * 260, 260), (d * 120, 220), (d * 20, 250), w=14) + soft((d * 150, 130), (d * 180, 30), (d * 300, -10), (d * 360, 40), (d * 290, 80), (d * 210, 130), w=13) for d in BOTH) + many(line((-60 + 40 * i, 440 - 20 * (i % 2)), (-40 + 40 * i, 450 - 20 * (i % 2)), w=7) for i in range(4))
    # the ring, its arms and candles, some of them out, drops of glass hanging off it all round and a second ring under
    s += arc(0, 130, 660, 0, TURN, 40, 15, .12) + arc(0, 96, 640, math.pi, TURN, 24, 11, .12) + arc(0, -110, 330, 0, TURN, 26, 13, .14) + many(line((d * 560, 60), (d * 300, -90), w=10) for d in BOTH)
    for i, x in enumerate((-640, -500, -400, 400, 500, 640)):
        y = 150; s += arc(x, y + 14, 44, math.pi, TURN, 7, 10, .6) + box(x - 18, y + 14, x + 18, y + 130, 9) + (soft((x, y + 130), (x - 24, y + 176), (x, y + 226), (x + 24, y + 176), (x, y + 130), w=9) if i not in (2, 4) else soft((x, y + 136), (x + 20, y + 180), (x - 12, y + 220), w=6))
    s += many(line((x, 130 - 80 * math.sqrt(max(0, 1 - (x / 660) ** 2)) - 14), (x, 40 - 80 * math.sqrt(max(0, 1 - (x / 660) ** 2))), w=6) + shape((x - 14, 34 - 80 * math.sqrt(max(0, 1 - (x / 660) ** 2))), (x, -10 - 80 * math.sqrt(max(0, 1 - (x / 660) ** 2))), (x + 14, 34 - 80 * math.sqrt(max(0, 1 - (x / 660) ** 2))), w=7) for x in np.linspace(-600, 600, 13))
    s += many(shape((x - 14, -150), (x, -210), (x + 14, -150), w=7) for x in np.linspace(-280, 280, 7)) + shape((-40, -160), (40, -160), (0, -300), w=11)
    # the ball below: two who are dancing and have not looked up, one who has, the band under the piano, a butler with a dust sheet, somebody with a net
    s += put(man(.5, OUT), -120, -868, 4.6) + put(man(.4, UP), 40, -868, 4.4, flip=True) + soft((0, -640), (-60, -760), (-90, -868), w=11) + soft((60, -640), (140, -760), (170, -868), w=11)
    s += soft((420, -640), (440, -540), (560, -520), (700, -560), (860, -560), (900, -640), w=14) + line((420, -640), (900, -640), w=14) + line((440, -640), (420, -868), w=12) + line((880, -640), (890, -868), w=12) + line((560, -530), (640, -360), (900, -400), w=12) + many(line((430 + 20 * i, -640), (430 + 20 * i, -670), w=6) for i in range(8)) + put(cat(1.0), 620, -868, 3.0) + put(mouse(1.0), 790, -868, 3.0)
    s += put(man(.6, UP), -760, -868, 4.6) + line((-690, -520), (-560, -330), w=11) + arc(-500, -290, 84, 0, TURN, 12, 11, .4) + soft((-580, -300), (-520, -440), (-420, -300), w=9) + put(man(.2, UP), 300, -868, 4.0) + line((-900, -560), (-900, -260), w=11) + soft((-900, -260), (-860, -330), (-900, -400), w=10)
    s += many(line((x, y), (x + 40, y - 14), (x + 14, y - 30), w=7) for x, y in ((-240, -420), (220, -360), (60, -470), (-520, -120), (540, -160))) + line((-920, 1000), (920, 1000), w=12)
    return tall(s + ground(h), 4)


def therightwayup():
    """He says that everybody else has theirs upside down, and he has written in about it."""
    h = span(4) / 2; s = []
    # the bat, hung from the beam by his toes: feet at the top, round body, head at the bottom with great ears that point down, spectacles, the wings brought round to hold the paper
    s += line((-920, 960), (920, 960), w=15) + line((-920, 900), (920, 900), w=13) + many(soft((x - 40, 960), (x - 46, 880), (x - 20, 870), w=11) + soft((x, 966), (x, 870), w=11) + soft((x + 40, 960), (x + 46, 880), (x + 20, 870), w=11) + line((x, 900), (x + d * 20, 700), w=14) for x, d in ((-130, 1), (130, -1)))
    s += soft((-120, 720), (-250, 560), (-290, 300), (-230, 60), (-150, -30), w=16) + soft((120, 720), (250, 560), (290, 300), (230, 60), (150, -30), w=16) + soft((-120, 720), (0, 750), (120, 720), w=14) + many(soft((x, y), (x + 14, y - 30), (x + 28, y), w=7) for x, y in ((-90, 600), (20, 620), (-40, 520), (70, 520), (-110, 430), (30, 430)))
    s += soft((-150, -30), (-200, -130), (-190, -250), (-120, -330), w=15) + soft((150, -30), (200, -130), (190, -250), (120, -330), w=15) + soft((-40, -350), (0, -356), (40, -350), w=14) + many(soft((d * 196, -210), (d * 260, -420), (d * 230, -600), (d * 130, -500), (d * 40, -350), w=15) + soft((d * 180, -300), (d * 214, -480), (d * 110, -400), w=9) for d in BOTH)
    s += many(arc(d * 84, -210, 62, 0, TURN, 13, 12) + ringed(d * 84, -196, 16, 10, 8) for d in BOTH) + line((-22, -210), (22, -210), w=9) + many(line((d * 146, -210), (d * 190, -190), w=8) for d in BOTH) + soft((-26, -130), (0, -160), (26, -130), (0, -116), (-26, -130), w=9) + soft((-80, -70), (0, -96), (80, -70), w=11) + many(shape((d * 50, -80), (d * 28, -88), (d * 38, -128), w=7) for d in BOTH)
    # the wings: up from the shoulder, out, and round to the front; the paper between them, which is the wrong way up for anybody else
    s += many(soft((d * 220, 60), (d * 480, 330), (d * 700, 560), (d * 800, 640), w=15) + soft((d * 800, 640), (d * 840, 380), (d * 760, 160), (d * 640, 60), w=14) + soft((d * 800, 640), (d * 640, 420), (d * 520, 180), w=10) + soft((d * 800, 640), (d * 860, 560), (d * 900, 640), w=11) + soft((d * 760, 160), (d * 680, 170), (d * 640, 60), (d * 560, 130), (d * 470, 40), (d * 400, 110), (d * 300, -10), w=12) for d in BOTH)
    s += shape((-560, 360), (0, 320), (0, -10), (-560, 40), w=14) + shape((560, 360), (0, 320), (0, -10), (560, 40), w=14) + many(line((d * 60, 40 + 34 * i), (d * 270, 58 + 34 * i), w=7) + line((d * 310, 62 + 34 * i), (d * 510, 82 + 34 * i), w=7) for d in BOTH for i in range(4)) + many(line((d * 60, 200), (d * 500, 236), w=13) for d in BOTH) + shape((-500, 340), (-300, 322), (-300, 256), (-500, 272), w=8) + line((60, 270), (500, 310), w=9)
    # the others, along the beam: two asleep, wrapped up; one with a cup, and the tea falling out of it; below, a cat with an umbrella, somebody with a lamp who has come up to see, a trunk, a rocking horse
    s += many(line((x, 900), (x, 850), w=10) + soft((x, 850), (x - 60, 760), (x - 66, 620), (x - 30, 540), (x + 30, 540), (x + 66, 620), (x + 60, 760), (x, 850), w=13) + soft((x - 40, 820), (x + 10, 700), (x + 6, 560), w=9) + many(shape((x + e * 12, 540), (x + e * 44, 550), (x + e * 40, 470), w=9) for e in BOTH) for x in (-560, -420, 450))
    s += put(man(.4, UP), 700, -868, 4.4, flip=True) + shape((560, -420), (640, -420), (660, -540), (540, -540), w=10) + arc(600, -420, 34, 0, math.pi, 8, 8) + many(line((600 + 80 * math.cos(a), -480 + 80 * math.sin(a)), (600 + 130 * math.cos(a), -480 + 130 * math.sin(a)), w=7) for a in np.arange(8) * TURN / 8)
    s += put(cat(1.0), -300, -868, 3.4) + soft((-420, -560), (-300, -460), (-160, -560), w=12) + many(soft((-420 + 86 * i, -560), (-377 + 86 * i, -530), (-334 + 86 * i, -560), w=8) for i in range(3)) + line((-292, -468), (-292, -760), w=9)
    s += box(-880, -868, -520, -640, 14) + soft((-880, -640), (-860, -560), (-700, -540), (-540, -560), (-520, -640), w=13) + many(line((x, -868), (x, -640), w=9) for x in (-790, -610)) + box(-724, -690, -676, -630, 9) + put(mouse(1.0), -700, -546, 2.6) + ladder(840, -868, 840, -300, 7, 60) + many(star(x, y, 30) for x, y in ((-760, 0), (740, -120), (-560, -260), (430, -260)))
    return tall(s + ground(h), 4)


def isthatyours():
    """The people downstairs have been up to ask whether it was theirs. It was theirs."""
    h = span(4) / 2; s = []
    # the bath, through the ceiling as far as its feet, on the slant; the hippopotamus still in it, cap on, back brush up, not getting out for anybody
    s += soft((-520, 260), (-500, 40), (-380, -110), (-160, -170), (140, -170), (360, -110), (480, 40), (520, 260), w=16) + soft((-560, 280), (-540, 310), (540, 310), (560, 280), (540, 254), (-540, 254), (-560, 280), w=12) + many(soft((d * 330, -130), (d * 420, -220), (d * 360, -310), (d * 300, -270), w=14) + arc(d * 352, -300, 34, math.pi, TURN, 7, 10) for d in BOTH)
    s += soft((-360, 310), (-400, 480), (-300, 640), (-240, 690), w=16) + soft((-240, 690), (-160, 780), (-20, 790), (60, 730), (180, 690), (250, 600), (220, 500), (110, 460), (-20, 480), (-120, 440), w=16) + soft((-120, 440), (0, 400), (180, 420), (280, 360), (300, 310), w=15)
    s += many(ringed(x, 676, 14, 9, 8) for x in (150, 206)) + ringed(-60, 690, 15, 11, 9) + soft((-120, 520), (20, 530), (160, 510), w=10) + soft((-250, 710), (-290, 860), (-130, 920), (20, 880), (30, 790), w=14) + soft((-262, 740), (-130, 830), (20, 800), w=9) + many(ringed(x, y, 14, 7, 7) for x, y in ((-200, 850), (-120, 880), (-60, 840)))
    s += soft((-340, 560), (-480, 640), (-520, 780), w=14) + line((-560, 700), (-440, 920), w=12) + shape((-460, 930), (-390, 890), (-360, 950), (-430, 990), w=11) + many(line((-400 + 18 * i, 896 + 26 * i), (-370 + 18 * i, 880 + 26 * i), w=7) for i in range(3))
    s += many(ringed(x, y, r, 9, 9) for x, y, r in ((-470, 350, 42), (-400, 380, 30), (360, 360, 50), (440, 370, 38), (490, 340, 26), (320, 440, 24), (430, 470, 20), (560, 520, 26), (620, 640, 18))) + put(duck(0, 0, 1.0, 1), 240, 330, 1.8)
    # the floor that it came through: boards broken either side, a pipe bent over and spraying; the plaster below; drips
    s += many(line((d * 920, 130), (d * 560, 130), (d * 600, 90), (d * 540, 70), w=14) + line((d * 920, 40), (d * 600, 40), (d * 640, 0), (d * 570, -20), w=13) + many(line((d * (650 + 90 * i), 130), (d * (650 + 90 * i), 40), w=8) for i in range(3)) for d in BOTH) + line((720, 130), (720, 420), (620, 480), w=13) + line((770, 130), (770, 440), (640, 520), w=13) + many(soft((610, 510), (560 - 20 * i, 560 + 50 * i), (470 - 30 * i, 540 + 60 * i), w=8) for i in range(2))
    s += many(shape((x, y), (x + 60, y + 10), (x + 40, y - 40), w=9) for x, y in ((-620, -130), (520, -150), (-460, -330), (430, -390), (-60, -300))) + many(soft((x, y), (x - 12, y - 34), (x, y - 46), (x + 12, y - 34), (x, y), w=8) for x, y in ((-240, -230), (-120, -260), (40, -230), (180, -280), (-180, -400), (120, -430)))
    # the dinner it has come to: table laid for six, a lid lifted to see, a man with his soup over his head, somebody with an umbrella up, a dog under it; upstairs, a door, and one slipper
    s += line((-460, -600), (420, -600), w=15) + line((-400, -600), (-420, -868), w=13) + line((360, -600), (380, -868), w=13) + many(soft((-460 + 110 * i, -600), (-405 + 110 * i, -660), (-350 + 110 * i, -600), w=9) for i in range(8)) + many(arc(x, -580, 50, math.pi, TURN, 7, 9, .5) for x in (-330, 230)) + line((-60, -600), (-60, -500), w=9) + arc(-60, -500, 40, math.pi, TURN, 7, 9) + line((-20, -590), (100, -590), w=11) + arc(40, -588, 58, 0, math.pi, 10, 11)
    s += put(man(.2, UP), -660, -868, 4.4) + soft((-780, -420), (-660, -340), (-540, -420), (-780, -420), w=11) + put(man(.4, UP), 620, -868, 4.4, flip=True) + soft((460, -330), (620, -200), (790, -330), w=13) + many(soft((460 + 82.5 * i, -330), (501 + 82.5 * i, -300), (542 + 82.5 * i, -330), w=8) for i in range(4)) + line((640, -206), (560, -560), w=9) + put(dog(1.0), -60, -868, 2.6)
    s += box(-880, 130, -640, 700, 13) + ringed(-690, 400, 16, 9, 7) + soft((620, 138), (650, 180), (690, 170), (700, 138), w=9) + line((-920, -200), (-760, -200), w=8) + box(-890, -520, -780, -340, 10) + box(800, -600, 910, -420, 10)
    return tall(s + ground(h), 4)


def hehasnotsaid():
    """He came about the frogs. That was in March, and somebody hung a hat on him."""
    h = span(4) / 2; s = []
    # the heron, stood quite still: a leg like a post and one tucked up, body, long neck in its bend, crest, bill
    s += line((-60, -868), (-50, -480), w=14) + line((-10, -868), (-10, -480), w=14) + ringed(-32, -600, 40, 11, 9) + many(line((-36, -856), (-36 + a, -868), w=12) for a in (-150, 150, 60)) + soft((60, -400), (160, -540), (60, -600), (-20, -560), w=13)
    s += soft((-160, 200), (-300, 60), (-340, -180), (-260, -380), (-110, -480), (60, -470), (190, -340), (230, -100), (170, 80), w=16) + soft((-260, -380), (-420, -540), (-330, -380), w=13) + soft((-300, -300), (-460, -430), (-340, -260), w=12) + many(soft((-240 + 60 * i, -60 - 40 * i), (-180 + 60 * i, -160 - 50 * i), (-100 + 60 * i, -60 - 40 * i), w=9) for i in range(4))
    s += soft((-160, 200), (-60, 320), (30, 420), (-20, 560), (-80, 680), (-40, 790), (40, 830), w=15) + soft((170, 80), (150, 220), (170, 400), (120, 540), (70, 660), (90, 700), w=15) + soft((40, 830), (130, 820), (180, 780), w=15) + line((180, 780), (560, 730), (120, 690), (90, 700), w=14) + line((170, 750), (520, 732), w=8) + ringed(80, 766, 20, 12, 9) + soft((-30, 800), (-180, 760), (-300, 660), w=12) + soft((-20, 780), (-150, 710), (-210, 620), w=11)
    # what has been hung on him: a topper, a bowler, a coat by its loop, a scarf round the neck, an umbrella over the bill, a bag, a dog lead with the dog
    s += line((-90, 850), (140, 838), w=13) + line((-50, 850), (-60, 1000), w=12) + line((90, 842), (100, 996), w=12) + line((-60, 1000), (100, 996), w=12) + line((-54, 884), (92, 876), w=9)
    s += soft((-60, 610), (40, 570), (130, 600), w=12) + soft((-50, 560), (50, 520), (140, 550), w=12) + soft((130, 600), (230, 520), (210, 300), w=12) + soft((140, 550), (170, 480), (150, 300), w=12) + line((150, 300), (210, 300), w=10) + many(line((156 + 16 * i, 300), (156 + 16 * i, 256), w=6) for i in range(4))
    s += soft((420, 720), (440, 690), (430, 620), w=11) + line((430, 620), (430, 280), w=10) + soft((430, 600), (380, 450), (400, 320), (430, 280), (460, 320), (480, 450), (430, 600), w=11) + soft((300, 736), (270, 800), (330, 830), (350, 740), w=10) + arc(330, 834, 66, 0, math.pi, 10, 11) + line((240, 834), (420, 834), w=11)
    s += soft((-330, -180), (-480, -200), (-560, -300), w=12) + line((-560, -300), (-690, -420), (-740, -840), (-400, -840), (-430, -420), (-560, -300), w=13) + line((-570, -330), (-560, -840), w=9) + many(ringed(-536, -460 - 90 * i, 11, 8, 6) for i in range(4)) + soft((-690, -420), (-800, -560), (-820, -720), (-750, -720), w=12)
    s += soft((200, -200), (300, -260), (310, -330), w=10) + box(240, -500, 400, -350, 12) + arc(320, -350, 40, 0, math.pi, 8, 10) + soft((60, -560), (260, -640), (420, -740), w=8) + put(dog(1.0), 480, -868, 3.4)
    # the hall: the stairs, a clock, a letter box with an eye at it; the lady of the house handing him a parcel; three frogs who have a view of the matter, in the umbrella stand
    s += line((560, -140), (920, -140), w=13) + line((560, -140), (560, 40), (680, 40), (680, 160), (800, 160), (800, 280), (920, 280), w=13) + line((540, 300), (900, 640), w=11) + many(line((620 + 120 * i, 40 + 120 * i), (620 + 120 * i, 376 + 114 * i), w=8) for i in range(3)) + put(cat(1.0), 740, -134, 3.0)
    s += put(man(.4, UP), 800, -868, 4.4, flip=True) + box(620, -560, 740, -450, 10) + line((620, -505), (740, -505), w=7) + line((680, -560), (680, -450), w=7) + arc(-640, 420, 130, 0, TURN, 18, 14) + line((-640, 420), (-640, 510), w=10) + line((-640, 420), (-580, 390), w=10) + line((-740, 336), (-740, 60), (-540, 60), (-540, 336), w=12) + line((-640, 220), (-610, 120), w=9) + ringed(-606, 110, 26, 10, 9)
    s += line((-240, -868), (-230, -720), w=11) + line((-130, -868), (-140, -720), w=11) + arc(-185, -720, 50, 0, TURN, 10, 10, .4) + many(soft((-185 + a - 26, -710 + b), (-185 + a - 20, -670 + b), (-185 + a + 20, -670 + b), (-185 + a + 26, -710 + b), w=8) + many(ringed(-185 + a + e * 14, -660 + b, 9, 7, 6) for e in BOTH) for a, b in ((-26, 0), (24, 24)))
    return tall(s + ground(h), 4)


def thirdonedown():
    """It is in the third one down, she told him. She did not say which side of the bed."""
    h = span(4) / 2; s = []
    # the chest: seven drawers, bow feet, a mirror at the top; each pulled out by a different amount, with a knob each side
    s += line((-420, -800), (-420, 700), w=16) + line((420, -800), (420, 700), w=16) + line((-460, 700), (460, 700), w=15) + line((-460, 740), (460, 740), w=13) + line((-460, 700), (-460, 740), w=11) + line((460, 700), (460, 740), w=11) + many(soft((d * 420, -800), (d * 470, -830), (d * 430, -868), w=13) for d in BOTH) + line((-420, -800), (420, -800), w=14)
    tops = []
    for i, out in enumerate((0, 60, 100, 30, 110, 70)):
        y = 690 - 248 * i; lo = y - 200 - .3 * out; a = 400 + .34 * out; b = y - .62 * out - 40
        s += shape((-a, b), (a, b), (a, lo), (-a, lo), w=14) + many(line((d * 400, y - 10), (d * a, b), w=10) + ringed(d * 200, .5 * (b + lo), 22, 11, 9) for d in BOTH) + soft((-40, .5 * (b + lo) - 6), (0, .5 * (b + lo) - 30), (40, .5 * (b + lo) - 6), w=8); tops.append(b)
    # who is in them, from the top: a cat, socks and a mouse, a goose with her eggs, a snake who has the ties, an aunt, a crocodile
    y = tops[1]; s += put(mouse(1.0), -230, y, 2.2) + soft((60, y), (70, y + 46), (110, y + 44), (112, y), w=9) + soft((170, y), (150, y + 50), (200, y + 60), (240, y), w=9) + soft((290, y), (300, y - 90), (350, y - 130), (390, y - 90), (330, y - 50), (330, y), w=10)
    y = tops[2]; s += put(hen(1.0), -170, y, 1.9) + many(arc(x, y, 34, 0, math.pi, 8, 9, 1.2) for x in (40, 120, 200)) + soft((330, y), (380, y - 60), (350, y - 120), w=9)
    y = tops[3]; s += many(soft((x, y), (x + 10, y + 50), (x + 50, y + 50), (x + 60, y), w=9) for x in (-330, -250)) + soft((-60, y), (-80, y + 70), (0, y + 86), (60, y + 60), (100, y), w=12) + ringed(-40, y + 56, 9, 8, 6) + line((-78, y + 40), (-120, y + 30), w=7) + soft((180, y), (250, y - 60), (240, y - 170), (300, y - 180), (320, y), w=11)
    y = tops[4]; s += ringed(-20, y + 60, 46, 11, 11) + soft((-80, y + 90), (-20, y + 130), (40, y + 90), w=11) + many(ringed(x, y + 64, 8, 7, 6) for x in (-36, -4)) + many(soft((-20 + d * 90, y - 60), (-20 + d * 80, y + 10), (-20 + d * 60, y + 6), (-20 + d * 60, y - 50), w=9) for d in BOTH)
    y = tops[5]; s += soft((-360, y), (-340, y + 60), (-240, y + 70), (-200, y + 40), (100, y + 36), (140, y + 10), (120, y), w=13) + ringed(-270, y + 52, 12, 9, 7) + many(shape((-180 + 50 * i, y + 34), (-140 + 50 * i, y + 34), (-160 + 50 * i, y + 4), w=7) for i in range(6)) + ringed(110, y + 44, 10, 8, 6)
    # the glass on the top, with a cat before it, and what she sees in it; a jug, a photograph; him on the ladder, looking in the wrong one; her with her coat on; a sock that has got as far as the door
    s += arc(0, 900, 140, 0, TURN, 18, 14, .74) + line((-150, 740), (-140, 890), w=11) + line((150, 740), (140, 890), w=11) + put(cat(1.0), -10, 744, 2.0) + soft((250, 740), (230, 800), (270, 850), (270, 880), (330, 880), (330, 850), (370, 800), (350, 740), w=11) + many(line((300, 880), (300 + a, 960), w=7) + ringed(300 + a, 970, 18, 8, 7) for a in (-50, 0, 50)) + box(-400, 744, -280, 880, 10) + ringed(-340, 820, 22, 8, 8) + arc(-340, 770, 34, 0, math.pi, 7, 8)
    s += ladder(-900, -868, -560, 330, 11, 80) + put(man(.4, UP), -640, -30, 4.0) + line((-560, 260), (-430, 200), w=9) + put(man(.3, OUT), 760, -868, 4.6, flip=True) + soft((660, -450), (760, -410), (880, -450), w=11) + ringed(640, -420, 18, 8, 7) + box(600, -160, 900, 300, 12) + line((750, -160), (750, 300), w=9) + line((600, 70), (900, 70), w=9) + arc(810, 200, 40, .6, 4.6, 9, 9)
    s += soft((520, -868), (540, -790), (580, -780), (580, -868), w=9) + ringed(556, -800, 7, 6, 6) + soft((-920, 560), (-760, 620), (-600, 560), w=9) + put(bird(1.0), 700, 420, 2.8) + line((560, 412), (900, 412), w=11) + soft((620, 412), (580, 330), (620, 312), w=9)
    return tall(s + ground(h), 4)


def topfloorfront():
    """There are eleven rooms, all with a view, and guests are asked to wait until he has finished walking."""
    h = span(4) / 2; s = []
    # the stag's head and neck, from the front: ears out, long face, patient eyes, a card in his mouth that says there are vacancies
    s += soft((-130, -190), (-170, -330), (-130, -520), (-90, -640), (0, -680), (90, -640), (130, -520), (170, -330), (130, -190), (0, -150), (-130, -190), w=16) + many(soft((d * 160, -240), (d * 330, -160), (d * 420, -220), (d * 330, -310), (d * 168, -330), w=14) + ringed(d * 92, -350, 26, 12, 9) + soft((d * 50, -310), (d * 92, -290), (d * 134, -320), w=9) + ringed(d * 36, -600, 14, 9, 7) + soft((d * 130, -560), (d * 220, -700), (d * 260, -868), w=16) for d in BOTH)
    s += soft((-60, -646), (0, -624), (60, -646), w=10) + many(soft((-110 + 60 * i, -760 - 30 * (i % 2)), (-80 + 60 * i, -820 - 20 * (i % 2)), (-50 + 60 * i, -760 - 30 * (i % 2)), w=9) for i in range(4)) + box(-150, -740, 150, -690, 10) + many(line((-120 + 44 * i, -725), (-120 + 44 * i, -705), w=7) for i in range(6))
    # the antlers: two great trees of them, up to the roof
    beam = [(70, -170), (190, -20), (380, 130), (520, 330), (520, 560), (430, 760), (360, 940)]; tines = [((190, -20), (90, 120), (110, 280)), ((380, 130), (560, 170), (720, 130), (840, 210)), ((520, 330), (680, 400), (800, 420), (860, 540)), ((520, 560), (660, 680), (760, 860)), ((500, 440), (360, 470), (270, 580)), ((430, 760), (300, 780), (210, 900))]
    for d in BOTH:
        m = lambda q, o=0.0: [(d * (x + o), y - o) for x, y in q]
        s += soft(*m(beam), w=15) + soft(*m(beam, 40), w=15) + many(soft(*m(t), w=14) + soft(*m(t, 24), w=12) for t in tines)
    # who has taken them: small houses with lit windows on the tines, a nest, washing, a man smoking at a window, a ladder up, a basket on a rope, a lodger with his bag being told
    def flat(x, y, k, n=2):
        q = lambda *v: tuple((x + k * a, y + k * b) for a, b in v)
        return line(*q((-60, 0), (-60, 90), (60, 90), (60, 0), (-60, 0)), w=11) + line(*q((-78, 84), (0, 150), (78, 84)), w=12) + (box(*q((-14, 0),)[0], *q((14, 46),)[0], 8)) + many(box(*q((-46 + 62 * i, 50),)[0], *q((-16 + 62 * i, 78),)[0], 7) for i in range(n)) + line(*q((30, 126), (30, 158), (46, 158), (46, 110)), w=8)
    s += flat(740, 156, .9) + flat(-740, 156, .9) + flat(780, 440, .8) + flat(-790, 440, .8) + flat(300, 510, .8) + flat(-300, 510, .8) + flat(620, 680, .8) + flat(-620, 680, .8) + flat(120, 280, .8) + flat(-250, 830, .8)
    s += arc(240, 850, 70, math.pi, TURN, 9, 12, .6) + line((166, 850), (314, 850), w=10) + many(ringed(x, 876, 20, 8, 7) + line((x, 890), (x + 10, 914), w=6) for x in (206, 250, 290)) + line((-110, 260), (-10, 220), (100, 250), w=7) + many(shape((x, 236), (x + 34, 230), (x + 34, 170), (x, 176), w=8) for x in (-80, -36, 20)) + soft((0, 480), (16, 520), (-10, 560), (14, 600), w=7)
    s += ladder(-520, -868, -400, 60, 10, 64) + put(man(.6, UP), -430, -520, 3.0) + line((820, 180), (820, -520), w=7) + soft((770, -520), (780, -590), (860, -590), (870, -520), w=11) + line((770, -520), (870, -520), w=10) + put(cat(1.0), 820, -540, 1.4) + put(man(.3, UP), 560, -868, 4.4, flip=True) + put(man(.3, OUT), 760, -868, 4.0, flip=True) + box(840, -780, 920, -690, 10) + put(dog(1.0), -800, -868, 3.0)
    s += many(star(x, y, 30) for x, y in ((0, 760), (-60, 940), (900, 820), (-880, 860), (-880, -60), (0, 420))) + put(bird(1.0), -300, -120, 2.4)
    return tall(s + ground(h), 4)


def justthelastbit():
    """He has been told that it is bad luck to stop half way. He has also been told about standing there."""
    h = span(4) / 2; s = []
    # the tree: a great trunk up out of the top, bark, chewed away to a waist no thicker than an arm, chips all over the floor
    s += soft((-250, 1000), (-270, 600), (-280, 200), (-290, -60), (-240, -180), (-90, -330), (-34, -400), (-90, -480), (-250, -600), (-330, -700), (-400, -868), w=16) + soft((290, 1000), (300, 600), (300, 200), (300, -60), (240, -180), (100, -330), (40, -400), (100, -480), (260, -600), (330, -700), (420, -868), w=16)
    s += many(line((x, y), (.45 * x, y - 80), w=9) for x, y in ((-240, -190), (-150, -230), (150, -230), (240, -190))) + many(line((x, y), (.45 * x, y + 76), w=9) for x, y in ((-240, -580), (-140, -540), (140, -540), (240, -580))) + many(soft((x, y), (x + 16, y + 90), (x - 10, y + 190), w=9) for x, y in ((-200, 40), (-60, -60), (90, 40), (210, -40), (-140, 320), (40, 420), (200, 330), (-190, 620), (-40, 740), (140, 700), (240, 560)))
    s += many(line((x, y), (x + 34, y + 14), (x + 26, y - 12), w=7) for x, y in ((-500, -850), (-180, -800), (-60, -850), (60, -810), (180, -850), (500, -840), (-120, -700), (120, -680), (440, -780)))
    # the beaver, stood up to it: round back, flat tail with its squares, hard hat, two great teeth and a pencil behind the ear
    s += soft((560, -868), (440, -800), (400, -640), (430, -500), (420, -420), w=15) + soft((560, -868), (740, -840), (790, -680), (740, -500), (640, -380), w=15) + soft((420, -420), (300, -400), (240, -350), (290, -270), (420, -200), (560, -210), (640, -290), (640, -380), w=15) + ringed(430, -290, 17, 11, 8) + ringed(244, -350, 20, 11, 8) + box(256, -440, 306, -396, 10) + line((281, -440), (281, -396), w=7)
    s += soft((360, -210), (400, -110), (530, -90), (620, -190), (650, -280), w=14) + line((320, -226), (680, -290), w=12) + soft((480, -96), (490, -150), (480, -240), w=9) + line((600, -330), (700, -250), w=9) + soft((430, -540), (300, -560), (200, -520), w=13) + soft((440, -620), (310, -640), (230, -600), w=13) + many(line((x, -868), (x - 90, -868), w=12) for x in (540, 700))
    s += soft((760, -780), (880, -700), (930, -480), (880, -330), (800, -420), (780, -600), w=14) + many(line((792 + 6 * i, -480 - 80 * i), (916 - 10 * i, -430 - 80 * i), w=7) for i in range(4)) + many(line((840 + 34 * i, -400 - 30 * i), (800 + 40 * i, -680 + 20 * i), w=7) for i in range(3))
    # those who live in it, going: an owl with a case at a hole, squirrels passing down a wardrobe, a woodpecker who has not been told, a nest let down on a string
    s += arc(0, 170, 130, 0, TURN, 17, 14, 1.15) + soft((-70, 70), (-84, 190), (-60, 270), (0, 250), (60, 270), (84, 190), (70, 70), w=12) + many(ringed(d * 32, 200, 26, 9, 9) + ringed(d * 32, 200, 8, 7, 6) for d in BOTH) + shape((-14, 176), (14, 176), (0, 150), w=8) + box(110, 60, 220, 140, 11) + arc(165, 140, 24, 0, math.pi, 6, 9)
    s += many(soft((x, y), (x - 24, y + 56), (x, y + 96), (x + 24, y + 56), (x, y), w=10) + ringed(x + 10, y + 116, 24, 9, 8) + soft((x - 14, y + 10), (x - 74, y + 40), (x - 60, y + 130), (x - 100, y + 150), w=11) for x, y in ((-420, 520), (-420, 100))) + box(-460, 270, -330, 460, 11) + line((-395, 270), (-395, 460), w=8) + line((-560, 500), (-270, 520), w=12) + line((-560, 90), (-280, 100), w=12)
    s += line((300, 640), (620, 760), w=12) + line((560, 736), (560, 380), w=7) + arc(560, 380, 74, math.pi, TURN, 9, 11, .7) + line((486, 380), (634, 380), w=9) + many(ringed(x, 400, 20, 8, 7) for x in (530, 590)) + put(bird(1.0), 370, 460, 3.0, flip=True) + many(line((306 + 18 * i, 540 + 12 * i), (330 + 24 * i, 560 + 20 * i), w=7) for i in range(3))
    s += put(man(.7, UP), -700, -868, 4.6) + line((-650, -530), (-540, -430), w=9) + line((-910, -868), (-910, -520), w=11) + shape((-920, -440), (-800, -440), (-740, -500), (-800, -560), (-920, -560), w=11) + many(soft((x, 960), (x + 60, 860), (x + 140, 900), (x + 210, 840), (x + 290, 960), w=12) for x in (-900, -620, 340, 620)) + many(cloud(x, y, 2.0) for x, y in ((-760, 700), (800, 220)))
    return tall(s + ground(h), 4)


def couldyouturnitdown():
    """There has been a letter from the bottom about the top, and a letter from the top about the bottom."""
    h = span(4) / 2; s = []
    # the glass: a tube to the roof, a great bulb at the foot, a wooden back with a hook, the red up as far as it goes, and the marks
    s += line((-90, -420), (-90, 850), w=15) + line((90, -420), (90, 850), w=15) + arc(0, 850, 90, 0, math.pi, 11, 14) + arc(0, -600, 200, 2.04, 2.04 + 5.34, 24, 16) + arc(0, -600, 140, 2.0, 2.0 + 5.42, 20, 11) + line((-44, -470), (-44, 560), w=11) + line((44, -470), (44, 560), w=11) + soft((-44, 560), (0, 590), (44, 560), w=11) + many(line((-30, -420 + 90 * i), (30, -400 + 90 * i), w=7) for i in range(11))
    s += line((-250, -330), (-250, 930), (-160, 1000), (160, 1000), (250, 930), (250, -330), w=13) + many(line((110, -340 + 58 * i), (150 + 44 * (i % 5 == 0), -340 + 58 * i), w=8) for i in range(20)) + many(line((-110, -340 + 116 * i), (-160, -340 + 116 * i), w=8) for i in range(10)) + many(line((-120 + 50 * math.cos(a), -560 + 40 * math.sin(a)), (-120 + 20 * math.cos(a), -560 + 14 * math.sin(a)), w=7) for a in (2.4, 3.2))
    # the penguin who has gone up it on a rope to push the red back down, with others holding the ladder
    s += penguin(330, 430, 1.5, -1) + line((250, 560), (120, 600), w=12) + line((250, 610), (120, 640), w=12) + ladder(300, -760, 270, 400, 13, 90) + soft((330, 670), (300, 860), (170, 960), w=8) + penguin(520, -868, 1.5, -1) + penguin(680, -868, 1.3, -1) + penguin(820, -868, 1.05, -1) + line((440, -740), (400, -700), w=10) + penguin(230, -868, 1.1, 1)
    # their half: a block of ice melting, an ice hole; the notice
    s += line((430, -330), (900, -330), w=12) + line((450, -330), (450, -110), (560, 0), (900, 0), w=12) + line((450, -110), (780, -110), (900, 0), w=10) + line((780, -110), (780, -330), w=10) + many(soft((x, -330), (x + 14, -400), (x, -430), (x - 14, -400), (x, -330), w=9) for x in (500, 610, 720, 840)) + soft((430, -560), (520, -520), (660, -560), (800, -520), (920, -560), w=10) + penguin(660, 4, 1.0, 1)
    s += many(line((700 + 70 * math.cos(a), 640 + 70 * math.sin(a)), (700, 640), w=9) + line((700 + 46 * math.cos(a), 640 + 46 * math.sin(a)), (700 + 66 * math.cos(a + .4), 640 + 66 * math.sin(a + .4)), w=7) for a in np.arange(6) * TURN / 6) + many(line((x + 34 * math.cos(a), y + 34 * math.sin(a)), (x - 34 * math.cos(a), y - 34 * math.sin(a)), w=7) for x, y in ((560, 360), (840, 420), (820, 840), (520, 860)) for a in (0, 1.05, 2.1))
    # the other half: a camel in dark glasses, wrapped in a blanket and holding a hot water bottle; a cactus with ear muffs; a lizard on a stone who would like it turned up; the sun
    s += soft((-860, -868), (-850, -600), (-880, -440), (-800, -340), (-740, -440), (-690, -350), (-620, -300), (-560, -400), (-520, -520), w=15) + soft((-520, -520), (-460, -560), (-420, -440), (-440, -260), (-400, -190), (-330, -190), (-280, -250), (-300, -300), (-370, -310), w=15) + soft((-370, -310), (-370, -480), (-420, -640), (-520, -680), w=15) + many(line((x, -660), (x + 6, -868), w=13) for x in (-760, -700, -540, -480)) + many(ringed(x, -236, 24, 12, 8) for x in (-376, -322)) + line((-430, -200), (-460, -140), (-410, -180), w=10)
    s += soft((-800, -340), (-760, -560), (-560, -560), (-520, -520), w=11) + many(line((-770 + 60 * i, -556), (-770 + 60 * i, -600), w=7) for i in range(5)) + soft((-720, 60), (-730, 330), (-680, 400), (-620, 330), (-620, 60), w=14) + soft((-730, 180), (-830, 180), (-840, 290), w=13) + soft((-620, 140), (-520, 150), (-510, 270), w=13) + line((-900, 60), (-440, 60), w=12) + soft((-740, 330), (-680, 440), (-610, 330), w=9) + many(ringed(x, 330, 30, 11, 9) for x in (-740, -610))
    s += ringed(-640, 740, 110, 14, 16) + many(line((-640 + 140 * math.cos(a), 740 + 140 * math.sin(a)), (-640 + 210 * math.cos(a), 740 + 210 * math.sin(a)), w=10) for a in np.arange(12) * TURN / 12) + many(ringed(x, 764, 12, 9, 7) for x in (-680, -600)) + soft((-690, 700), (-640, 670), (-590, 700), w=10) + many(soft((-560 + 40 * i, 66), (-546 + 40 * i, 90), (-530 + 40 * i, 66), w=7) for i in range(2))
    return tall(s + ground(h), 4)


def doorstomanual():
    """There is a trolley, and it is fish."""
    h = span(4) / 2; s = []
    # the albatross, stood on the runway with one wing right up to the roof: head and long hooked bill, breast, back, tail, two big feet; windows along him with those who have sat down
    s += soft((-560, -60), (-420, 90), (-200, 160), (40, 180), (180, 260), (230, 380), (240, 520), (310, 600), (420, 610), (500, 540), (510, 450), (460, 330), (440, 120), (380, -120), (220, -300), (-60, -370), (-300, -300), (-560, -60), w=17) + soft((500, 540), (640, 530), (760, 480), (800, 420), (770, 370), (740, 430), (640, 460), (508, 470), w=15) + line((520, 500), (740, 460), w=9) + arc(410, 530, 30, 0, TURN, 12, 11) + ringed(418, 530, 10, 8, 6) + soft((370, 580), (410, 574), (446, 580), w=10)
    s += shape((-540, -50), (-800, 60), (-860, 0), (-780, -40), (-840, -100), (-700, -120), (-460, -160), w=14) + many(arc(-300 + 116 * i, -40 + 12 * i, 40, 0, TURN, 13, 11) + ringed(-300 + 116 * i, -50 + 12 * i, 18, 9, 8) for i in range(5)) + many(line((x, -350 + abs(x - 40) * .12), (x, -826), w=13) + soft((x - 100, -868), (x, -820), (x + 120, -868), (x + 60, -856), (x, -868), (x - 50, -856), (x - 100, -868), w=11) for x in (-60, 150))
    s += soft((-330, 130), (-420, 340), (-560, 600), (-760, 860), (-890, 980), w=16) + soft((60, 180), (0, 380), (-140, 620), (-420, 850), (-890, 980), w=16) + many(soft((-390 - 78 * i, 270 + 118 * i), (-290 - 74 * i, 280 + 116 * i), (-70 - 78 * i, 330 + 100 * i), w=10) for i in range(5)) + many(line((-660 + 60 * i, 860 - 20 * i), (-560 + 56 * i, 640 - 40 * i), w=8) for i in range(4))
    # the door in his side, open, with a penguin in a cap at the top of the steps; the steps, and everybody on them; a cap on him with a badge
    s += box(262, -90, 372, 130, 12) + line((372, 130), (440, 160), (440, -70), (372, -90), w=10) + line((250, -96), (420, -96), (900, -820), w=14) + line((330, -130), (820, -868), w=12) + many(line((420 + 53 * i, -96 - 80 * i), (366 + 53 * i, -180 - 80 * i), w=9) for i in range(9)) + line((440, 40), (930, -690), w=9) + many(line((x, y), (x, y - 134), w=8) for x, y in ((560, -140), (700, -350), (840, -556)))
    s += many(put(man(.2, OUT), x, y, 3.0, flip=True) + e for x, y, e in ((500, -216, box(520, -212, 590, -150, 9)), (640, -426, line((620, -200), (660, -190), (640, -170), w=8)), (780, -640, box(800, -636, 880, -560, 9)))) + put(cat(1.0), 316, -90, 1.8)
    s += soft((300, 604), (300, 670), (420, 710), (520, 670), (500, 590), w=12) + line((290, 612), (560, 590), w=11) + star(410, 652, 24)
    # those on the ground: a man with two bats who is bringing him on, a windsock, a mouse with a very small case who is late, luggage going up on a belt, a small gull doing it too; the sun, clouds
    s += put(man(.7, UP), -760, -868, 5.0) + many(line((x, y), (x + dx, y + 90), w=12) for x, y, dx in ((-670, -650, 50), (-690, -690, -10))) + line((-880, -300), (-880, -868), w=11) + shape((-880, -300), (-660, -330), (-660, -390), (-880, -400), w=11) + many(line((x, -306 - .13 * (x + 880)), (x, -398 + .04 * (x + 880)), w=8) for x in (-810, -740)) + put(mouse(1.0), -420, -868, 2.4) + box(-340, -868, -280, -820, 8)
    s += line((-560, -868), (-250, -330), w=11) + line((-500, -868), (-200, -348), w=11) + many(box(x, y, x + 84, y + 60, 9) + soft((x + 26, y + 60), (x + 42, y + 82), (x + 58, y + 60), w=7) for x, y in ((-560, -720), (-470, -560), (-380, -400))) + put(gull(0, 0, 2.6), 700, 780) + gull(480, 880, 2.0) + ringed(200, 820, 70, 13, 13) + many(line((200 + 92 * math.cos(a), 820 + 92 * math.sin(a)), (200 + 136 * math.cos(a), 820 + 136 * math.sin(a)), w=9) for a in np.arange(9) * TURN / 9) + many(cloud(x, y, k) for x, y, k in ((760, 180, 2.0), (-200, 900, 1.8), (-780, 420, 1.8)))
    return tall(s + ground(h), 4)


ROOMFORONEMORE = {"Oneofeach": oneofeach, "Mindthecandles": mindthecandles, "Therightwayup": therightwayup, "Isthatyours": isthatyours, "Hehasnotsaid": hehasnotsaid,
                  "Thirdonedown": thirdonedown, "Topfloorfront": topfloorfront, "Justthelastbit": justthelastbit, "Couldyouturnitdown": couldyouturnitdown, "Doorstomanual": doorstomanual}
