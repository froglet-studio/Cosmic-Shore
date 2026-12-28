"""Ten more tall pictures (see murals.py and oversized.py), each one big thing from the floor of a cell to its roof: a sea captain with the sea in his beard,
a dragon going up through the clouds, eight animals on one another's backs, an octopus who is the whole band, the moon being wound up, a lady in a hat with a
garden on it, a jellyfish over a wreck, a hotel in a cactus, somebody on eleven chairs and a giant who has sat down for a minute."""
from __future__ import annotations

import math

import numpy as np

from .bigpictures import HAUL, dog, sunny
from .crosssections import many, rays
from .excursions import OUT, UP, folk, tree
from .farafield import panes
from .farfetched import along
from .friezes import TAU, bird, line, man, put, ringed, shape, soft, span
from .insides import rabbit
from .murals import cloud, fish, tall, waves
from .outsides import gull, star
from .oversized import leaf
from .premises import lamp, rungs
from .storeys import box, chair, sitting
from .tallorders import house
from .talltales import crab
from .whereabouts import cat, cow, hen, mouse, pig


def boat(w=1.0):
    """A small sailing boat, its waterline at 0."""
    return soft((-90, 24), (-70, -20), (60, -20), (100, 30), w=6) + line((-90, 24), (100, 30), w=6) + line((0, 26), (0, 190), w=5) + soft((8, 180), (70, 110), (84, 44), w=5) + line((8, 44), (84, 44), w=5) + soft((-8, 160), (-56, 100), (-62, 44), w=5) + line((-8, 44), (-62, 44), w=5)


def captainsbeard():
    """He has been at sea for so long that it has started to come home with him."""
    h = span(4) / 2; s = []
    # the cap
    s += soft((-430, 470), (-300, 400), (0, 370), (300, 400), (430, 470), (300, 450), (0, 430), (-300, 450), closed=True, w=9) + soft((-380, 470), (-560, 640), (-440, 800), (0, 860), (440, 800), (560, 640), (380, 470), w=11) + soft((-380, 470), (0, 440), (380, 470), w=7) + soft((-390, 560), (0, 530), (390, 560), w=7)
    s += line((0, 560), (0, 720), w=7) + ringed(0, 744, 22, 6, 11) + soft((-80, 640), (-70, 580), (0, 560), (70, 580), (80, 640), w=7) + line((-44, 700), (44, 700), w=6) + many(soft((q * 110, 590), (q * 170, 640), (q * 150, 720), w=5) + many(leaf(q * (112 + 20 * i), 600 + 36 * i, 44, (0.4 if q > 0 else 2.7), 4) for i in range(4)) for q in (-1, 1))
    # the face
    for q in (-1, 1):
        s += soft((q * 390, 440), (q * 420, 260), (q * 400, 80), w=9) + soft((q * 400, 270), (q * 480, 300), (q * 490, 180), (q * 406, 120), w=8) + soft((q * 70, 300), (q * 160, 350), (q * 290, 320), (q * 330, 270), (q * 200, 290), closed=True, w=7) + soft((q * 90, 220), (q * 170, 260), (q * 260, 210), (q * 170, 180), closed=True, w=7) + ringed(q * 172, 220, 26, 6, 11) + ringed(q * 180, 226, 9, 5, 7) + many(soft((q * 290, 230 - 18 * i), (q * 340, 240 - 34 * i), w=4) for i in range(3))
    s += soft((-40, 230), (-70, 110), (-110, 60), (-60, 20), (0, 34), (60, 20), (110, 60), (70, 110), (40, 230), w=9)
    s += soft((0, 10), (-120, 30), (-300, -20), (-420, 60), (-330, -90), (-150, -90), (0, -40), (150, -90), (330, -90), (420, 60), (300, -20), (120, 30), (0, 10), w=8) + soft((-90, -110), (0, -90), (90, -110), w=7)
    s += line((90, -112), (330, -170), w=8) + line((90, -130), (320, -190), w=8) + box(320, -200, 400, -100, 8) + many(ringed(x, y, r, 5, 12) for x, y, r in ((380, -50, 20), (440, 10, 28), (520, 70, 36), (600, 150, 44)))
    # the beard, which is the sea: rows of waves, ships on it and fish in it
    s += soft((-400, 80), (-520, -120), (-640, -400), (-700, -700), (-760, -900), w=10) + soft((400, 80), (560, -180), (650, -420), (700, -700), (760, -900), w=10)
    for j, y in enumerate(range(-230, -900, -84)):
        w = 440 + 0.42 * (-230 - y); s += soft(*((x, y + 20 * math.cos((x + 60 * (j % 2)) * TAU / 180)) for x in np.linspace(-w, w, 25)), w=6 if j % 2 else 7)
    s += put(boat(), -300, -410, 1.0) + put(boat(), 230, -430, 0.8, flip=True) + put(boat(), -80, -640, 1.0) + put(soft((-140, 0), (-120, 70), (-20, 100), (90, 70), (140, 10), w=7) + soft((140, 10), (190, 60), (240, 60), w=6) + soft((140, 10), (180, 40), (170, 100), w=6) + ringed(-80, 40, 8, 4.4, 7) + soft((-60, 104), (-70, 160), (-110, 170), w=4.4) + soft((-56, 104), (-50, 160), (-10, 170), w=4.4), 420, -690, 0.9)
    s += many(put(fish(), x, y, 0.9, flip=f) for x, y, f in ((-520, -350, False), (30, -360, True), (-420, -580, True), (180, -580, False), (-560, -760, False), (100, -780, True), (-240, -800, False))) + put(crab(), 560, -880, 1.0) + many(gull(x, y, k) for x, y, k in ((-700, 400, 1.3), (-800, 240, 1.0), (-640, 160, 0.9), (720, 420, 1.2), (830, 300, 0.9))) + put(bird(1.4, 0), -330, 830, 1.0)
    s += many(cloud(x, y, k) for x, y, k in ((-760, 760, 1.4), (760, 740, 1.5), (-820, 560, 0.9))) + many(waves(q * 860 - 82, q * 860 + 82, y, 12, 2, 5) for q in (-1, 1) for y in (-700, -790, -880)) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def skydragon():
    """It is on its way up to see about the rain. Somebody has got to."""
    h = span(4) / 2; s = []
    way = [(-560, -760), (-150, -800), (330, -700), (560, -480), (300, -260), (-200, -230), (-560, -40), (-480, 240), (-60, 330), (300, 400), (380, 560)]
    p, b, a = along(way, 16, 104, 6); n = len(p); keep = lambda c: [(c, False, 9.0)]
    s += keep(a) + keep(b)
    # scales along the back of it, belly bands inside, a crest outside
    for i in range(2, n - 1, 1):
        q, r = p[i], b[i] - a[i]; k = i / n; t = p[i + 1] - p[i - 1]; t = t / np.linalg.norm(t); u = r / np.linalg.norm(r); w = np.linalg.norm(r)
        s += soft(tuple(a[i]), tuple(q - .10 * w * u - 14 * t), tuple(q + 0.10 * w * u), w=4.4)
        s += soft(tuple(q + .16 * w * u - 22 * t), tuple(q + .28 * w * u + 8 * t), tuple(q + .40 * w * u - 22 * t), w=4.4)
        s += shape(tuple(b[i] - 20 * t), tuple(b[i] + (30 + 22 * k) * u - 18 * t), tuple(b[i] + 18 * t), w=6)
    # the tail and the legs
    s += many(soft((-560, -760), (-700, -740 + 60 * j), (-860, -750 + 110 * j), w=6) for j in (-1, 0, 1))
    for x, y, q, r in ((520, -640, 1, 1), (-590, 60, -1, 1), (60, -920 + 60, 1, 0), (120, 330, 1, 0)): s += soft((x, y), (x + q * 110, y - 60), (x + q * 90, y - 150), w=8) + soft((x - q * 20, y - 50), (x + q * 50, y - 80), (x + q * 40, y - 150), w=7) + many(soft((x + q * (40 + 16 * i), y - 150), (x + q * (20 + 40 * i), y - 190), (x + q * (30 + 44 * i), y - 220), w=5) for i in range(4)) if r else []
    # the head
    H = soft((-90, -60), (-140, 60), (-90, 170), (20, 210), (140, 180), (250, 190), (350, 150), (360, 90), (260, 70), (150, 60), w=9) + soft((150, 60), (230, 30), (310, 20), (320, -20), (220, -50), (100, -60), (20, -110), w=9) + soft((150, 60), (120, 30), (100, -60), w=6) + many(shape((x, 64 + 0.2 * (x - 180)), (x + 12, 30 + 0.2 * (x - 180)), (x + 26, 68 + 0.2 * (x - 180)), w=5) for x in (180, 230, 280)) + many(shape((x, 24), (x + 12, 56), (x + 24, 22), w=5) for x in (200, 256)) + soft((40, 130), (90, 160), (150, 130), (90, 110), closed=True, w=7) + ringed(98, 134, 12, 5, 8) + ringed(330, 140, 14, 5, 8) + soft((20, 170), (90, 210), (170, 170), w=7)
    H += many(soft((-30 + 60 * j, 200), (-90 + 40 * j, 300), (-190 + 40 * j, 340), w=8) + soft((-62 + 52 * j, 262), (-60 + 46 * j, 330), (-40 + 46 * j, 350), w=6) for j in (0, 1)) + many(soft((-110, 40 + 40 * j), (-210, 60 + 50 * j), (-270, 20 + 60 * j), w=6) for j in range(-2, 4)) + soft((340, 110), (460, 60), (430, -60), (520, -140), w=5) + soft((330, 96), (400, 20), (360, -90), (420, -180), w=5) + many(soft((60 + 30 * j, -84), (50 + 30 * j, -150), (76 + 30 * j, -190), w=5) for j in range(4))
    s += put(H, 330, 620, 0.98)
    # the pearl it is after, the clouds, a temple on its rock and everybody with a drum
    s += ringed(-330, 760, 70, 8, 22) + ringed(-330, 760, 46, 4.6, 16) + many(soft((-330 + 84 * math.cos(t), 760 + 84 * math.sin(t)), (-330 + 116 * math.cos(t + .2), 760 + 116 * math.sin(t + .2)), (-330 + 134 * math.cos(t - .1), 760 + 134 * math.sin(t - .1)), w=5) for t in np.arange(8) * TAU / 8)
    curl = lambda x, y, k, f=1: put(soft((-150, 0), (-170, 50), (-110, 80), (-70, 50), (-90, 24), w=6) + soft((-110, 80), (-60, 140), (20, 130), (40, 80), (10, 60), w=6) + soft((30, 120), (100, 120), (120, 60), (90, 36), w=6) + line((-150, 0), (170, 0), w=6) + soft((120, 60), (180, 50), (170, 0), w=6), x, y, k, flip=f < 0)
    s += curl(-760, 480, 1.1) + curl(-740, -330, 1.0, -1) + curl(780, 180, 1.1) + curl(60, 40, 0.9) + curl(780, -260, 0.8, -1) + curl(-780, 860, 0.8) + curl(60, 850, 0.7, -1) + curl(120, -500, 0.8)
    s += soft((640, -900), (680, -780), (800, -700), (900, -760), (h, -720), w=7) + box(740, -700, 860, -640, 6) + many(soft((700 + 16 * j, -640 + 56 * j), (740 + 12 * j, -616 + 56 * j), (800, -606 + 56 * j), (860 - 12 * j, -616 + 56 * j), (900 - 16 * j, -640 + 56 * j), w=6) + (box(760, -616 + 56 * j, 840, -584 + 56 * j, 5) if j < 2 else line((800, -494), (800, -440), w=5)) for j in range(3))
    s += many(folk(-900, 1.0, (x, 0.0, UP, None, f)) for x, f in ((-880, False), (-800, False), (-60, True), (480, True))) + many(line((x, y), (x - 10, y - 40), w=3.8) for x, y in ((-840, 420), (-780, 400), (-700, 430), (720, 110), (790, 90), (850, 120), (-820, -400), (-740, -390))) + line((-h, -900), (h, -900), w=7) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def onetopofanother():
    """The cow would like it known that this was not her idea."""
    h = span(4) / 2; s = []
    leg = lambda x, y, d, w=0.0, W=9: line((x, y), (x + w, y - d), w=W) + line((x + 44, y), (x + 40 + w, y - d), w=W) + line((x + w, y - d), (x + 40 + w, y - d), w=W)
    # an elephant to start with
    s += soft((-440, -640), (-470, -480), (-380, -380), (-100, -350), (180, -370), (300, -420), w=11) + many(line((x, -640), (x + 10, -880), w=10) + line((x + 130, -640), (x + 120, -880), w=10) + line((x + 10, -880), (x + 120, -880), w=10) + many(soft((x + 14 + 34 * i, -880), (x + 30 + 34 * i, -856), (x + 46 + 34 * i, -880), w=5) for i in range(3)) for x in (-440, 100)) + line((-310, -650), (100, -650), w=9) + soft((300, -420), (430, -430), (500, -520), (520, -660), (560, -760), (640, -760), (650, -700), w=11) + soft((230, -600), (380, -620), (430, -700), (480, -830), (620, -860), (710, -790), (700, -690), (650, -700), w=10) + soft((250, -400), (130, -480), (150, -640), (240, -660), (300, -540), w=9) + ringed(400, -520, 14, 5, 9) + soft((-460, -520), (-540, -620), (-530, -720), w=6) + soft((400, -640), (500, -690), (590, -640), w=7)
    # a cow, a pig, a sheep, a goose, a cat, a hen and a mouse
    s += soft((-300, -190), (-310, -80), (-240, -30), (0, -20), (170, -30), (220, -110), (180, -200), (-60, -216), closed=True, w=10) + leg(-280, -190, 160, 0) + leg(-190, -206, 145, 6) + leg(70, -210, 148, 0) + leg(140, -200, 176, 4) + soft((180, -60), (240, 10), (330, 0), (400, -70), (390, -120), (320, -130), (230, -100), w=9) + ringed(300, -40, 9, 5, 8) + many(ringed(x, y, 7, 4, 7) for x, y in ((374, -84), (366, -108))) + soft((250, 8), (240, 60), (280, 70), w=6) + soft((290, 6), (320, 56), (350, 50), w=6) + soft((220, -10), (160, 0), (170, -40), w=6) + many(soft(*c, closed=True, w=6) for c in (((-230, -60), (-150, -50), (-130, -120), (-210, -140)), ((-40, -40), (50, -50), (60, -110), (-20, -130)), ((90, -140), (140, -130), (130, -180), (80, -180)))) + soft((-304, -100), (-370, -140), (-370, -260), w=5) + soft((-80, -214), (-70, -244), (-40, -244), (-30, -214), w=5)
    s += soft((-200, 100), (-190, 190), (-60, 220), (90, 200), (120, 120), (60, 60), (-120, 56), closed=True, w=9) + many(leg(x, 66, 78, 0, 7) for x in (-170, -110, 10, 60)) + soft((110, 190), (170, 200), (220, 150), (210, 110), (130, 90), w=8) + ringed(226, 132, 24, 6, 10) + ringed(222, 132, 5, 4, 6) + ringed(172, 164, 8, 5, 7) + soft((120, 196), (130, 236), (164, 200), w=6) + soft((-200, 150), (-236, 170), (-226, 200), (-206, 186), w=5)
    s += soft(*((-40 + (124 + 12 * (-1) ** i) * math.cos(t), 336 + (74 + 10 * (-1) ** i) * math.sin(t)) for i, t in enumerate(np.arange(22) * TAU / 22)), closed=True, w=8) + many(line((x, 272), (x + 2, 214), w=8) for x in (-110, -80, 0, 30)) + soft((60, 380), (90, 430), (140, 420), (160, 370), (130, 340), (80, 340), closed=True, w=7) + ringed(122, 394, 7, 4.4, 7) + soft((72, 410), (40, 400), (50, 374), w=5) + many(soft((x, y), (x + 16, y + 14), (x + 32, y), w=4) for x, y in ((-120, 350), (-70, 370), (-80, 320), (-20, 340), (-30, 300), (-130, 310)))
    s += soft((-150, 500), (-110, 460), (0, 452), (50, 490), (54, 540), (40, 600), (56, 640), (100, 650), (120, 620), (96, 600), (84, 540), (80, 480), (40, 430), (-60, 416), (-120, 440), (-190, 520), closed=True, w=7) + shape((116, 634), (164, 622), (112, 612), w=6) + ringed(92, 630, 6, 4, 7) + soft((-110, 480), (-40, 440), (20, 480), w=5) + many(line((x, 418), (x, 404), w=5) for x in (-50, -20))
    s += put(cat(), -60, 500, 1.9) + put(hen(), -70, 690, 1.7) + put(mouse(), -80, 800, 1.4) + line((-60, 850), (-60, 930), w=5) + shape((-60, 930), (20, 910), (-60, 886), w=5)
    # what is up there: a window with a cake cooling on it
    s += line((h, 930), (h, -300), w=8) + line((420, 930), (h, 930), w=8) + line((420, 930), (420, 60), w=8) + box(500, 640, 780, 900, 8) + line((640, 640), (640, 900), w=5) + line((500, 780), (780, 780), w=5) + box(460, 610, 820, 640, 7) + box(560, 644, 700, 700, 6) + soft((556, 700), (590, 724), (630, 708), (670, 726), (704, 700), w=6) + ringed(630, 736, 12, 5, 8) + many(soft((600 + 40 * i, 750), (590 + 40 * i, 780), (610 + 40 * i, 806), w=4) for i in range(2)) + many(line((430 + (x % 2) * 0, y), (h, y), w=3.6) for x, y in enumerate((560, 480, 400, 320, 240, 160))) + many(line((x + 40 * (j % 2), 560 - 80 * j), (x + 40 * (j % 2), 480 - 80 * j), w=3.6) for j in range(5) for x in (500, 620, 740, 860))
    s += line((420, 60), (420, -300), w=8) + line((420, 60), (h, 60), w=5) + many(line((x, y), (x, y - 80), w=3.6) + line((430, y - 80), (h, y - 80), w=3.6) for y, x in ((60, 600), (-20, 700), (-100, 560), (-180, 760)))
    s += sunny(-720, 740, 80) + many(cloud(x, y, k) for x, y, k in ((-500, 860, 1.2), (-700, 480, 1.4), (-420, 620, 1.0), (300, 840, 1.0))) + many(put(bird(1.0, 0), x, y, 1.0) for x, y in ((-560, 560), (-640, 300))) + put(tree(0, 0, 1.2), -760, -880, 1.0) + put(tree(0, 0, 0.9), -620, -880, 1.0) + folk(-880, 1.1, (-900, 0.0, UP), (780, 0.0, UP, "tall", True), (860, 0.0, OUT, None, True)) + put(dog(), -560, -880, 1.0) + line((-h, -880), (h, -880), w=8) + many(soft((x, -880), (x - 8, -850), w=4) for x in range(-920, 940, 70)) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def eighthands():
    """Auditions for the band were quick. There was the one."""
    h = span(4) / 2; s = []
    s += soft((-230, 330), (-300, 520), (-270, 720), (-140, 830), (0, 850), (140, 830), (270, 720), (300, 520), (230, 330), w=11) + many(ringed(q * 100, 470, 58, 8, 18) + ringed(q * 92, 464, 24, 7, 11) + soft((q * 40, 560), (q * 110, 580), (q * 180, 540), w=8) for q in (-1, 1)) + soft((-60, 350), (0, 320), (60, 350), w=7) + many(ringed(x, y, r, 4.6, 9) for x, y, r in ((-170, 680, 24), (-90, 740, 16), (150, 700, 26), (70, 760, 14), (-200, 600, 14), (210, 610, 16)))
    s += put(line((-150, 0), (150, 0), w=8) + box(-90, 0, 90, 150, 8) + line((-90, 30), (90, 30), w=5), 0, 838, 0.62) + shape((-60, 290), (-60, 230), (60, 290), (60, 230), w=7)
    # the arms, each with its suckers and its instrument
    ways = [((-230, 330), (-420, 260), (-640, 420), (-700, 620)), ((230, 330), (420, 260), (640, 420), (700, 620)), ((-210, 300), (-440, 120), (-700, 160), (-760, -40)), ((210, 300), (440, 120), (700, 160), (760, -40)),
            ((-150, 270), (-330, -40), (-600, -160), (-520, -400)), ((150, 270), (330, -40), (600, -160), (520, -400)), ((-60, 250), (-150, -60), (-280, -330), (-160, -540)), ((60, 250), (150, -60), (280, -330), (160, -540))]
    for i, w in enumerate(ways):
        p, a, b = along(list(w), 58, 18, 8); s += [(a, False, 8.0), (b, False, 8.0)]; c = b if i in (0, 3, 5, 7) else a
        s += many(ringed(*(p[j] * .45 + c[j] * .55), 13 - .32 * j, 4, 7) for j in range(3, len(p) - 1, 2))
    # trumpet, violin, a cymbal each side, a big drum, a triangle, an accordion and a baton
    s += put(soft((-120, 8), (60, 14), (120, 60), w=7) + soft((-120, -8), (60, -14), (120, -60), w=7) + line((120, 60), (120, -60), w=7) + box(-60, -50, 20, 8, 5) + many(line((x, 12), (x, 46), w=5) for x in (-50, -20, 10)), -760, 700, 1.0, flip=True, turn=0.5)
    s += line((690, 600), (820, 860), w=7) + ringed(690, 600, 14, 5, 8) + many(soft((820 + 30 * math.cos(t), 860 + 30 * math.sin(t)), (820 + 56 * math.cos(t), 860 + 56 * math.sin(t)), w=4) for t in np.arange(7) * TAU / 7)
    s += put(soft((-60, 0), (-80, 60), (-44, 110), (-60, 170), (0, 210), (60, 170), (44, 110), (80, 60), (60, 0), (0, -20), closed=True, w=7) + line((-12, 200), (-12, 330), w=6) + line((12, 200), (12, 330), w=6) + ringed(0, 344, 16, 5, 9) + many(line((x, 40), (x, 320), w=3.4) for x in (-5, 5)) + soft((-34, 90), (-24, 60), (-34, 40), w=4) + soft((34, 90), (24, 60), (34, 40), w=4), -800, -330, 1.0, turn=0.25)
    s += shape((760, -40), (650, -230), (870, -230), w=8) + line((820, -250), (900, -330), w=6)
    s += put(many(line((-90 + 22 * i, -80 if i % 2 else -96), (-90 + 22 * i, 80 if i % 2 else 96), w=5) for i in range(9)) + many(line((-90 + 22 * i, q * (80 if i % 2 else 96)), (-68 + 22 * i, q * (96 if i % 2 else 80)), w=5) for i in range(8) for q in (-1, 1)) + box(-150, -100, -92, 100, 7) + box(92, -100, 150, 100, 7) + many(ringed(122, y, 8, 4, 7) for y in (-60, -20, 20, 60)), 520, -500, 1.0, turn=0.1)
    s += ringed(-10, -690, 170, 9, 28) + ringed(-10, -690, 142, 5, 24) + many(line((-10 + 142 * math.cos(t), -690 + 142 * math.sin(t)), (-10 + 170 * math.cos(t), -690 + 170 * math.sin(t)), w=4.4) for t in np.arange(16) * TAU / 16) + star(-10, -690, 60) + many(line((q * 160, -540), (q * 90 - 10, -600), w=6) + ringed(q * 86 - 10, -606, 16, 5, 9) for q in (-1, 1)) + line((-100, -840), (-140, -900), w=7) + line((80, -840), (120, -900), w=7)
    s += put(soft((-110, 0), (0, 26), (110, 0), (0, -26), closed=True, w=7) + line((0, 0), (0, -290), w=6) + line((0, -290), (-60, -340), w=6) + line((0, -290), (60, -340), w=6), -480, -560, 1.0) + line((-530, -400), (-450, -520), w=5)
    # notes going up, music on a stand, fish who have bought a ticket
    note = lambda x, y, k: put(ringed(0, 0, 18, 7, 9) + line((18, 4), (18, 100), w=6) + soft((18, 100), (50, 76), (46, 40), w=6), x, y, k)
    s += many(note(x, y, k) for x, y, k in ((-460, 640, 1.0), (-420, 800, 0.8), (440, 700, 1.1), (520, 860, 0.8), (-900, 300, 0.9), (900, 330, 1.0), (330, 900, 0.7), (-560, 900, 0.7))) + many(put(fish(), x, -850 - 40 * (i % 2), 1.0, flip=x > 0) for i, x in enumerate((-880, -790, -690, -590, -480, 400, 500, 610, 720, 830))) + many(ringed(x, y, r, 4, 8) for x, y, r in ((-560, 60, 12), (-540, 110, 9), (560, 20, 12), (590, 80, 8), (0, 60, 12), (20, 110, 9)))
    s += soft((-h, -900), (-400, -912), (0, -898), (400, -912), (h, -900), w=7) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def windingthemoon():
    """It is only the two of them on nights now. The sun has got a union."""
    h = span(4) / 2; s = []
    # the moon, with its hook, its face and somebody dusting it
    s += ringed(-180, 420, 380, 11, 44) + many(soft((-330 + 230 * i, 510), (-270 + 230 * i, 470), (-200 + 230 * i, 500), w=8) for i in (0, 1)) + soft((-190, 480), (-150, 400), (-200, 370), w=8) + soft((-330, 300), (-240, 220), (-110, 220), (-30, 300), w=9) + soft((-350, 320), (-326, 296), w=6) + soft((-10, 320), (-34, 296), w=6) + many(ringed(x, y, r, 5, 14) for x, y, r in ((-440, 380, 44), (-20, 620, 50), (60, 400, 34), (-380, 640, 30), (-180, 130, 34), (90, 300, 18), (-300, 740, 18))) + many(soft((x - 10, y - 10), (x, y - 16), (x + 12, y - 10), w=4) for x, y in ((-440, 380), (-20, 620)))
    s += line((-200, 800), (-160, 800), w=7) + ringed(-180, 840, 38, 8, 14)
    # the crane it hangs from
    s += line((-186, 878), (640, 878), w=6) + ringed(-180, 890, 26, 6, 12) + line((-220, 930), (760, 930), w=8) + line((-220, 930), (-220, 900), w=7) + many(line((-200 + 90 * i, 930), (-155 + 90 * i, 880), w=4) + line((-155 + 90 * i, 880), (-110 + 90 * i, 930), w=4) for i in range(9)) + line((620, 930), (620, -700), w=9) + line((760, 930), (760, -700), w=9) + many(line((620, y), (760, y + 100), w=5) + line((760, y), (620, y + 100), w=5) + line((620, y), (760, y), w=5) for y in range(-700, 860, 100)) + line((600, 900), (600, -620), w=4)
    # the winch, two people on the handle, a mug and a radio
    s += line((420, -700), (860, -700), w=8) + ringed(520, -610, 84, 9, 22) + ringed(520, -610, 30, 6, 12) + many(line((520 + 30 * math.cos(t), -610 + 30 * math.sin(t)), (520 + 80 * math.cos(t), -610 + 80 * math.sin(t)), w=5) for t in np.arange(8) * TAU / 8 + .2) + line((520, -610), (330, -560), w=8) + line((330, -560), (330, -500), w=8) + line((440, -700), (490, -620), w=7) + line((600, -700), (550, -620), w=7) + put(man(0.4, HAUL), 240, -700, 1.9) + put(man(0.5, HAUL), 130, -700, 1.9)
    s += line((60, -700), (420, -700), w=8) + line((60, -700), (100, -880), w=6) + line((840, -700), (820, -880), w=6) + line((300, -700), (300, -880), w=6) + line((560, -700), (560, -880), w=6) + many(line((60 + 250 * i, -700), (300 + 250 * i, -880), w=4.4) for i in range(3)) + box(790, -700, 850, -650, 5) + ringed(806, -676, 9, 4, 7) + line((840, -650), (870, -590), w=4) + rungs(330, -880, -700, 40, 30)
    # the ladder up to its face with the polish, a rope with a sign of the time, the stars waiting in a crate
    s += line((-640, -880), (-470, 180), w=7) + line((-590, -880), (-426, 176), w=7) + many(line((-640 + 170 * t, -880 + 1060 * t), (-590 + 164 * t, -880 + 1056 * t), w=4) for t in np.linspace(.03, .97, 28)) + put(man(0.0, HAUL), -450, 90, 1.7) + put(man(0.4, UP), -540, -420, 1.6) + ringed(-360, 212, 24, 5, 10)
    s += box(-360, -880, -80, -740, 7) + line((-360, -810), (-80, -810), w=4.4) + many(star(x, y, r) for x, y, r in ((-310, -712, 36), (-220, -700, 42), (-130, -714, 34), (-260, -640, 34), (-170, -630, 32))) + put(man(0.2, UP), 0, -880, 1.4, flip=True) + star(-20, -730, 30) + put(cat(), -800, -880, 1.4)
    s += many(star(x, y, r) for x, y, r in ((-820, 840, 30), (-700, 640, 22), (-860, 460, 26), (-740, 220, 20), (-880, 80, 26), (-780, -200, 22), (-860, -480, 26), (420, 720, 28), (380, 460, 20), (460, 200, 26), (340, -60, 22), (480, -300, 24), (180, -200, 20), (0, -400, 22), (-160, -160, 26), (-280, -420, 20), (860, 700, 22), (870, 300, 26), (850, -100, 20))) + many(cloud(x, y, k) for x, y, k in ((-180, -10, 1.4), (260, 120, 1.0))) + line((-h, -880), (h, -880), w=8) + many(house(x, -940, 50, 26, 16) for x in range(-900, 940, 120)) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def bighat():
    """It is a small hat, for her. You should have seen the one she wore to the wedding."""
    h = span(4) / 2; s = []
    # her: neck, chin, a face turned a little away, curls, pearls, a collar
    s += soft((-150, -420), (-230, -300), (-240, -120), (-200, 20), w=9) + soft((230, 20), (250, -100), (226, -170), (280, -240), (240, -262), (246, -300), (228, -330), (236, -380), (190, -440), (90, -450), (-20, -400), w=10) + soft((60, -100), (120, -70), (190, -90), w=7) + soft((80, -160), (130, -136), (184, -160), (130, -180), closed=True, w=6) + ringed(136, -158, 13, 5, 8) + many(line((90 + 24 * i, -146 + 4 * (i % 2)), (84 + 26 * i, -124), w=4) for i in range(4)) + soft((170, -330), (210, -316), (240, -326), (210, -350), closed=True, w=6) + ringed(110, -270, 26, 3.8, 10)
    s += many(ringed(x, y, r, 6, 13) + ringed(x, y, r * .5, 4.4, 9) for x, y, r in ((-200, -60, 50), (-240, -150, 54), (-230, -250, 54), (-190, -340, 48), (-120, -40, 44), (-150, -190, 44), (-130, -290, 40))) + ringed(-60, -260, 26, 5, 10) + line((-60, -286), (-60, -330), w=5) + ringed(-60, -346, 15, 6, 9)
    s += soft((-130, -400), (-140, -540), (-250, -640), (-520, -720), (-640, -900), w=10) + soft((90, -450), (90, -560), (190, -650), (460, -720), (600, -900), w=10) + many(ringed(-20 + 150 * math.cos(t), -540 + 90 * math.sin(t), 17, 5, 9) for t in np.linspace(math.pi * 1.04, math.pi * 1.96, 11)) + many(ringed(-20 + 210 * math.cos(t), -570 + 170 * math.sin(t), 18, 5, 9) for t in np.linspace(math.pi * 1.04, math.pi * 1.96, 15)) + soft((-330, -670), (-160, -860), (0, -900), (170, -860), (320, -680), w=7) + many(soft((-330 + 72 * i, -690 - 24 * (4.5 - abs(i - 4.5))), (-300 + 72 * i, -740 - 24 * (4.5 - abs(i - 4.5))), (-262 + 72 * i, -696 - 24 * (4.5 - abs(i - 4.5))), w=5) for i in range(9))
    # the hat: a brim the width of the wall and a garden on it
    s += soft((-820, 110), (-500, 0), (0, -10), (500, 20), (820, 130), (500, 150), (0, 130), (-500, 130), closed=True, w=11) + soft((-330, 130), (-310, 260), (0, 310), (320, 270), (340, 140), w=9) + soft((-324, 180), (0, 200), (334, 190), w=6)
    s += many(put(tree(0, 0, k), x, y, 1.0) for x, y, k in ((-640, 110, 1.2), (-520, 122, 0.8), (680, 130, 1.1), (-150, 290, 1.2), (190, 290, 1.4))) + box(-90, 300, 90, 330, 6) + soft((-70, 330), (-70, 480), w=6) + soft((70, 330), (70, 480), w=6) + shape((-110, 480), (0, 580), (110, 480), w=7) + ringed(0, 600, 14, 5, 8) + put(sitting(), 0, 372, 0.9) + line((-60, 366), (60, 366), w=5)
    flower = lambda x, y, k, n=7: put(ringed(0, 0, 20, 6, 10) + many(soft((22 * math.cos(t), 22 * math.sin(t)), (60 * math.cos(t - .28), 60 * math.sin(t - .28)), (74 * math.cos(t), 74 * math.sin(t)), (60 * math.cos(t + .28), 60 * math.sin(t + .28)), (22 * math.cos(t), 22 * math.sin(t)), w=5) for t in np.arange(n) * TAU / n), x, y, k)
    s += many(flower(x, y, k, n) + soft((x, y - 24 * k), (x + 10, (y + b) / 2), (x - 4, b), w=5) + leaf(x + 4, (y + b) / 2, 54, 0.5) for x, y, k, n, b in ((-420, 420, 1.2, 8, 130), (-280, 520, 1.0, 7, 250), (430, 460, 1.3, 9, 140), (320, 590, 1.0, 7, 260), (-560, 330, 0.8, 7, 130), (580, 330, 0.9, 7, 140)))
    s += soft((-250, 260), (-420, 640), (-700, 860), (-880, 760), (-800, 640), w=8) + soft((-250, 260), (-360, 560), (-560, 720), (-800, 640), w=6) + many(line((-300 - 58 * i, 400 + 52 * i - 2.4 * i * i), (-330 - 62 * i, 350 + 52 * i - 3.4 * i * i), w=4) for i in range(8)) + soft((820, 130), (900, 60), (860, -60), (920, -140), w=6) + soft((790, 120), (850, 40), (800, -80), (850, -180), w=6)
    s += many(put(bird(1.4, i % 2), x, y, 1.0, flip=f) for i, (x, y, f) in enumerate(((-60, 700, False), (120, 760, True), (560, 760, True), (700, 640, True), (-240, 820, False), (400, 860, True)))) + put(cat(), 510, 146, 1.4) + put(rabbit(), -740, 110, 1.2) + folk(120, 1.1, (-420, 0.4, HAUL), (560 + 30, 0.0, UP, "tall", True)) + many(ringed(x, y, 12, 4.4, 8) + soft((x - 12, y), (x - 36, y + 24), (x - 6, y + 14), w=4) + soft((x + 12, y), (x + 36, y + 24), (x + 6, y + 14), w=4) for x, y in ((-160, 640), (240, 700), (-460, 560), (460, 640)))
    s += folk(-900, 1.2, (-860, 0.0, UP), (-760, 0.0, UP), (720, 0.0, UP, "tall", True), (820, 0.0, UP, None, True)) + many(cloud(x, y, k) for x, y, k in ((760, 860, 1.3), (-500, 900, 0.9))) + line((-h, -900), (h, -900), w=8) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def bigjelly():
    """It has never had a thought in its life, and look how well it is doing."""
    h = span(4) / 2; s = []
    s += soft((-640, 330), (-660, 520), (-520, 760), (-240, 890), (0, 910), (240, 890), (520, 760), (660, 520), (640, 330), w=12) + soft((-600, 380), (-560, 560), (-420, 720), (-160, 820), w=5) + many(soft((-640 + 160 * i, 330), (-600 + 160 * i, 260), (-520 + 160 * i, 260), (-480 + 160 * i, 330), w=9) for i in range(8)) + many(soft((x * .16, 880), (x * .7, 700), (x, 330), w=5) for x in (-480, -320, -160, 0, 160, 320, 480))
    s += many(ringed(x, y, 70, 7, 18) + ringed(x, y, 44, 5, 14) for x, y in ((-200, 600), (0, 660), (200, 600), (0, 520)))
    # frilled arms in the middle, long thin ones at the edge
    for i, x in enumerate((-210, -70, 70, 210)):
        ys = np.linspace(290, -560 + 60 * (i % 2), 17); mid = [x * (1 + .3 * k / 16) + 46 * math.sin(.55 * k + i) for k in range(17)]
        s += soft(*zip([m - 40 + 2 * k + 22 * (-1) ** k * (1 - k / 20) for k, m in enumerate(mid)], ys), w=7) + soft(*zip([m + 40 - 2 * k + 22 * (-1) ** k * (1 - k / 20) for k, m in enumerate(mid)], ys), w=7) + soft(*zip(mid, ys), w=4)
    s += many(soft(*((x + (30 + 3 * k) * math.sin(.7 * k + i) + .02 * k * x, 300 - 82 * k) for k in range(9 + (i * 3) % 5)), w=5) for i, x in enumerate((-600, -520, -430, -340, 340, 430, 520, 600)))
    # the wreck, and the diver, and everybody who lives under it
    s += put(soft((-300, 170), (-260, 20), (-160, -40), (200, -40), (300, 90), w=9) + line((-300, 170), (-120, 130), (60, 110), (300, 90), w=8) + many(ringed(x, 40, 20, 6, 11) for x in (-160, -60, 40, 140)) + line((-60, 124), (-20, 420), w=7) + line((-150, 300), (90, 330), w=6) + soft((-150, 300), (-120, 220), (-140, 150), w=4) + line((140, 104), (190, 300), w=7) + shape((-20, 420), (70, 400), (-26, 380), w=5) + shape((80, 70), (150, 60), (120, 0), (90, 20), w=6), -330, -830, 1.0, turn=0.10)
    s += put(ringed(0, 150, 46, 7, 16) + ringed(8, 150, 24, 5, 11) + soft((-40, 110), (-56, 40), (-30, 0), (30, 0), (56, 40), (40, 110), w=7) + soft((-50, 80), (-110, 40), (-120, 90), w=7) + soft((50, 80), (100, 110), (140, 170), w=7) + line((-20, 0), (-30, -90), w=8) + line((20, 0), (30, -90), w=8) + line((-60, -92), (-14, -92), w=9) + line((14, -92), (60, -92), w=9), 480, -780, 1.0) + soft((480, -580), (620, -300), (760, 100), (820, 600), (840, 940), w=5) + many(ringed(x, y, r, 4.4, 9) for x, y, r in ((450, -540, 12), (430, -480, 16), (460, -410, 11), (440, -350, 18)))
    s += many(put(fish(), x, y, k, flip=f) for x, y, k, f in ((-820, 200, 1.2, False), (-740, 120, 1.0, False), (-840, 60, 1.1, False), (800, -100, 1.0, True), (850, -190, 1.1, True), (740, 760, 1.0, True), (820, 860, 1.1, True), (-780, 700, 1.0, False), (-840, 800, 1.2, False), (-700, -420, 1.0, False), (100, -760, 1.0, True), (180, -700, 0.9, True)))
    s += many(soft((x, -900), (x - 24, -780), (x + 20, -660), (x - 10, -560 + 60 * (i % 2)), w=6) + many(leaf(x + 4 * (-1) ** k, -860 + 66 * k, 48, 0.7 if k % 2 else 2.4) for k in range(4)) for i, x in enumerate((-880, -760, 700, 840, 900))) + put(crab(), 260, -900, 1.4) + star(620, -876, 36) + soft((-h, -900), (-400, -912), (0, -896), (400, -910), (h, -900), w=7) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def cactushotel():
    """All rooms have a view. Guests are asked not to lean."""
    h = span(4) / 2; s = []
    s += soft((-230, -860), (-250, -300), (-240, 300), (-200, 620), (-90, 760), (0, 780), (90, 760), (200, 620), (240, 300), (250, -300), (230, -860), w=12)
    s += soft((-244, -40), (-400, -60), (-520, 20), (-560, 200), (-550, 420), (-620, 500), (-700, 420), (-710, 160), (-640, -120), (-480, -230), (-250, -230), w=11) + soft((246, 160), (400, 130), (500, 210), (530, 380), (520, 560), (590, 640), (670, 560), (680, 330), (620, 100), (470, -20), (248, -20), w=11)
    # ribs and spines
    s += many(soft((x, -850), (x * 1.08, 0), (x * .9, 560), (x * .3, 740), w=4) for x in (-150, 150)) + many(line((q * (240 + 6 * (j % 2)), y), (q * 284, y + 26), w=4) + line((q * 244, y), (q * 288, y - 14), w=4) for q in (-1, 1) for j, y in enumerate(range(-800, 560, 90)) if not (q < 0 and -260 < y < 20) and not (q > 0 and -40 < y < 200)) + many(line((q * a, y), (q * (a + 40), y + 20), w=4) + line((q * a, y), (q * (a + 42), y - 14), w=4) for q, a, ys in ((-1, 706, (180, 270, 360)), (1, 676, (360, 440, 520))) for y in ys)
    # windows, a door with an awning, balconies, washing between the arms
    r = 0
    for j, y in enumerate(range(-640, 620, 140)):
        for x in (-150, 0, 150) if y < 480 else (-60, 60): r += 1; s += box(x - 36, y, x + 36, y + 80, 6) + line((x, y), (x, y + 80), w=4) + (line((x - 52, y - 8), (x + 52, y - 8), w=6) + many(line((x - 48 + 24 * i, y - 8), (x - 48 + 24 * i, y + 22), w=3.6) for i in range(5)) + line((x - 50, y + 22), (x + 50, y + 22), w=4) if r % 4 == 1 else []) + (put(man(0.0, UP), x, y - 0, 0.75) if r % 5 == 2 else [])
    s += soft((-70, -860), (-70, -750), (0, -710), (70, -750), (70, -860), w=8) + line((0, -860), (0, -716), w=4) + many(soft((-110 + 55 * i, -690), (-82 + 55 * i, -712), (-55 + 55 * i, -690), w=6) for i in range(4)) + line((-110, -690), (-90, -650), (90, -650), (110, -690), w=6)
    s += many(box(x - 26, y, x + 26, y + 60, 5) + line((x, y), (x, y + 60), w=3.6) for x, y in ((-636, 80), (-630, 210), (-625, 340), (600, 260), (604, 390), (-440, -170), (400, 40)))
    # the flowers on top, with a bar in one of them; a balloon; a sign; the sun; a camel train of guests
    s += many(put(many(soft((0, 0), (40 * math.cos(t - .2) , 90 * math.sin(t) * 1.0 + 10), (74 * math.cos(t), 120 * math.sin(t) + 6), w=6) for t in np.linspace(.35, math.pi - .35, 6)) + soft((-70, 50), (-30, 20), (30, 20), (70, 50), w=5), x, y, k) for x, y, k in ((0, 780, 1.1), (-625, 494, 0.9), (595, 634, 0.9)))
    s += soft((-550, 300), (-400, 240), (-242, 270), w=4.4) + many(shape((-510 + 74 * i, 270 - 14 * (2 - abs(i - 2))), (-470 + 74 * i, 266 - 14 * (2 - abs(i - 2))), (-474 + 74 * i, 200), (-506 + 74 * i, 200), w=4.4) for i in range(4))
    s += line((-440, -860), (-440, -560), w=7) + box(-560, -600, -320, -500, 6) + many(line((-540, y), (-540 + d, y), w=4.4) for y, d in ((-530, 190), (-560, 150), (-580, 200)))
    s += sunny(-660, 780, 90) + put(soft((0, 0), (-90, 70), (-90, 200), (0, 270), (90, 200), (90, 70), closed=True, w=7) + many(soft((0, 268), (d, 140), (d * .4, 2), w=4) for d in (-50, 50)) + box(-40, -120, 40, -66, 6) + line((-50, 20), (-34, -66), w=4) + line((50, 20), (34, -66), w=4) + put(man(0.0, UP), 0, -84, 0.9), 420, 700, 0.8)
    s += many(soft((x - 60, -860), (x - 64, -700 + t), (x, -640 + t), (x + 64, -700 + t), (x + 60, -860), w=8) + soft((x - 62, -760 + t), (x - 130, -770 + t), (x - 140, -680 + t), w=8) + soft((x + 62, -790 + t), (x + 120, -790 + t), (x + 126, -720 + t), w=8) + many(line((x - 20 + 40 * i, -840), (x - 20 + 40 * i, -700 + t), w=4) for i in (0, 1)) for x, t in ((-820, 80), (780, 140))) + folk(-860, 1.1, (-660, 0.0, UP), (-300, 0.4, OUT), (320, 0.5, OUT, "tall", True), (420, 0.5, HAUL, None, True)) + put(dog(), 520, -860, 0.9, flip=True) + many(put(bird(1.2, 0), x, y, 1.0) for x, y in ((-480, 60), (560, 160)))
    s += line((-h, -860), (h, -860), w=8) + many(ringed(x, -896, 14, 4, 8) for x in range(-880, 900, 160)) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def chairstack():
    """She has asked if there is another chair."""
    h = span(4) / 2; s = []
    def seat(a, x, y, k=1.0): return put(line((-70, 0), (-62, 92), w=8) + line((70, 0), (62, 92), w=8) + line((-40, 0), (-36, 92), w=6) + line((40, 0), (36, 92), w=6) + box(-74, 92, 74, 108, 8) + line((-66, 108), (-72, 232), w=8) + line((-30, 108), (-34, 232), w=6) + line((-74, 232), (-30, 232), w=8) + line((-70, 160), (-32, 160), w=5) + line((-72, 196), (-33, 196), w=5) + line((-62, 40), (62, 40), w=5), x, y, k, turn=a)
    # one on another, each a little less wise than the last; the table underneath
    s += line((-260, -700), (260, -700), w=10) + line((-260, -724), (260, -724), w=7) + many(line((q * 220, -724), (q * 240, -880), w=9) + line((q * 180, -724), (q * 196, -880), w=6) for q in (-1, 1))
    x, y, a = 0.0, -700.0, 0.0; turns = (0.0, 0.05, -0.07, 0.09, -0.10, 0.12, -0.13, 0.13, -0.10)
    for i, a in enumerate(turns):
        s += put(many(line((q * 70, 0), (q * 62, 92), w=8) + line((q * 40, 0), (q * 36, 92), w=6) for q in (-1, 1)) + box(-74, 92, 74, 108, 8), x, y, 1.06, turn=a) if i == 8 else seat(a, x, y, 1.06) if i % 2 == 0 else put(seat(-a, 0, 0, 1.06), x, y, 1.0, flip=True); y += 108 * 1.06 * math.cos(a); x += 108 * 1.06 * math.sin(-a) + (14 if i % 2 else -14)
    # her, on one hand, with a tray on her feet
    her = line((-6, 132), (26, 130), w=8) + line((-10, 126), (-40, 94), w=8) + line((20, 0), (14, 74), w=9) + line((14, 74), (-6, 132), w=9) + ringed(-56, 74, 26, 7, 12) + soft((-6, 130), (-60, 150), (-130, 120), w=7) + soft((-10, 132), (16, 210), (-4, 270), w=9) + soft((26, 130), (50, 210), (40, 270), w=9) + line((-4, 270), (40, 270), w=8) + soft((-4, 270), (-70, 300), (-60, 376), w=8) + soft((40, 270), (110, 300), (90, 376), w=8)
    s += put(her, x, y, 1.15)
    top = y
    s += line((-120 + x, top + 440), (150 + x, top + 440), w=7) + many(box(x - 96 + 70 * i, top + 444, x - 60 + 70 * i, top + 486, 5) for i in range(4))
    # the tent, the ropes, the trapeze, the band, the man who sold her the chairs
    s += many(soft((q * 60, 950), (q * 420, 780), (q * h, 640), w=8) + soft((q * 60, 950), (q * 700, 860), (q * h, 830), w=5) + many(soft((q * (h - 150 * i), 640 + 70 * i), (q * (h - 75 - 150 * i), 590 + 70 * i), (q * (h - 150 - 150 * i), 710 + 70 * i), w=6) for i in range(4)) for q in (-1, 1)) + many(line((q * 640, 710), (q * 600, -860), w=7) + line((q * 670, 700), (q * 630, -860), w=7) for q in (-1, 1)) + many(rungs(q * 650 - 15 - (0 if q > 0 else 0), -860, 400, 30, 34) for q in ())
    s += many(line((q * 640, 380), (q * 500, 380), w=7) + put(man(0.0, UP), q * 560, 380, 1.5, flip=q > 0) for q in (-1, 1)) + many(line((q * 330, 800), (q * 380, 470), w=4) + line((q * 420, 770), (q * 460, 466), w=4) + line((q * 370, 468), (q * 470, 466), w=7) for q in (-1, 1)) + put(man(0.0, UP), -420, 340, 1.4)
    s += folk(-860, 1.7, (-420, 0.0, UP, "tall"), (420, 0.3, HAUL, None, True)) + seat(0.0, 520, -860, 0.8) + seat(0.06, 524, -776, 0.8) + many(put(sitting(), xx, yy, 0.9, flip=xx > 0) + line((xx - 44, yy - 4), (xx + 44, yy - 4), w=5) for xx, yy in ((-860, -760), (-760, -760), (-880, -640), (-790, -640), (860, -760), (760, -760), (880, -640), (790, -640))) + many(line((q * h, y), (q * 710, y), w=5) for q in (-1, 1) for y in (-764, -644, -520)) + many(folk(-520, 0.9, (xx, 0.0, UP, None, xx > 0)) for xx in (-880, -790, 790, 880)) + put(dog(), -540, -860, 1.1)
    s += many(star(xx, yy, 24) for xx, yy in ((-420, 60), (-480, -300), (430, 100), (470, -260), (-300, 620), (300, 620), (380, -560), (-380, -580))) + many(soft((xx, -930), (xx + 40, -900), (xx + 80, -930), w=5) for xx in range(-900, 880, 110)) + line((-h, -880), (h, -880), w=8) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


def sittinggiant():
    """He sat down for a minute in about the year nine hundred. They have not liked to say."""
    h = span(4) / 2; s = []
    # head on his hand, elbow on his knee, woods for hair and a town in his lap
    s += soft((-170, 330), (-260, 440), (-270, 620), (-180, 760), (0, 800), (150, 740), (210, 610), (200, 520), (250, 440), (206, 410), (214, 370), (196, 340), (200, 290), (130, 250), w=11) + soft((60, 560), (110, 590), (180, 560), w=8) + soft((80, 510), (130, 530), (176, 506), (130, 490), closed=True, w=6) + ringed(136, 510, 11, 5, 8) + soft((140, 350), (176, 366), (204, 352), w=6) + soft((-120, 560), (-190, 590), (-190, 480), (-120, 470), w=8) + soft((-150, 550), (-164, 520), (-146, 500), w=5)
    s += many(put(tree(0, 0, k), x, y, 1.0, turn=t) for x, y, k, t in ((-250, 640, 0.9, 0.7), (-190, 740, 1.1, 0.4), (-90, 784, 1.2, 0.15), (20, 792, 1.0, 0.0), (110, 752, 0.9, -0.3), (-268, 540, 0.7, 1.1))) + many(soft((40 + 26 * i, 268 - 8 * i), (44 + 30 * i, 180 - 10 * (i % 2)), (30 + 34 * i, 110 + 20 * (i % 3)), w=5) for i in range(6))
    s += soft((-170, 330), (-380, 250), (-540, 60), (-600, -240), (-590, -520), (-520, -700), w=11)
    # the arm up to his chin, the knee, the shin
    s += soft((210, 280), (290, 290), (320, 230), (280, 170), (200, 180), w=9) + many(soft((214 + 6 * i, 274 - 26 * i), (262 + 8 * i, 280 - 28 * i), (290 + 4 * i, 262 - 26 * i), w=5) for i in range(3)) + soft((320, 230), (430, 60), (470, -110), w=10) + soft((230, 170), (320, 20), (330, -80), w=10) + soft((-60, -60), (140, -30), (340, -60), (500, -110), (580, -210), (560, -330), w=11) + soft((560, -330), (520, -560), (530, -760), w=11) + soft((-160, -330), (60, -310), (240, -330), (330, -400), (340, -560), (330, -760), w=10)
    s += soft((330, -760), (320, -860), w=9) + soft((530, -760), (640, -780), (740, -820), (740, -870), (320, -870), w=10) + many(soft((640 + 34 * i, -868), (650 + 34 * i, -840), (674 + 34 * i, -868), w=5) for i in range(3)) + soft((-520, -700), (-300, -760), (0, -740), (330, -740), w=9) + soft((-420, 60), (-440, -160), (-330, -300), (-160, -330), w=9) + soft((-160, -330), (-60, -340), (0, -290), (-40, -240), (-150, -250), w=8)
    # what has happened since: a village on the knee, a road up his shin, a church on his shoulder, sheep on his back, a waterfall, a door
    s += many(put(house(0, 0, w, t, r), x, y, 1.0, turn=a) for x, y, w, t, r, a in ((-20, -48, 70, 60, 36, 0.10), (70, -36, 70, 84, 40, 0.05), (166, -36, 70, 60, 36, -0.04))) + box(-440, 226, -380, 330, 6) + shape((-450, 330), (-410, 450), (-370, 330), w=6) + line((-410, 450), (-410, 490), w=5) + line((-424, 474), (-396, 474), w=5) + soft((-420, 226), (-420, 266), (-410, 280), (-400, 266), (-400, 226), w=4) + many(ringed(x, y, 20, 5, 9) + ringed(x + 22, y + 6, 9, 4, 7) + line((x - 8, y - 20), (x - 8, y - 34), w=4) + line((x + 8, y - 20), (x + 8, y - 34), w=4) for x, y in ((-520, 190), (-580, 70), (-560, 20 + 110)))
    s += soft((420, -870), (500, -780), (360, -680), (500, -590), (380, -500), (510, -400), (430, -300), (480, -200), w=5) + soft((440, -870), (520, -776), (384, -676), (520, -586), (404, -498), (530, -396), (450, -296), (500, -196), w=5) + many(folk(y, 0.8, (x, 0.3, OUT)) for x, y in ((440, -690), (430, -510), (470, -330), (540, -200))) + folk(-330, 0.8, (60, 0.0, UP), (140, 0.0, OUT, None, True)) + put(cow(), 200, -324, 0.6)
    s += soft((-250, -520), (-250, -400), (-200, -360), (-150, -400), (-150, -520), w=7) + ringed(-172, -450, 7, 4, 7) + line((-280, -520), (-120, -520), w=6) + line((-200, -520), (-200, -366), w=4) + soft((-280, -520), (-300, -640), (-240, -740), w=5) + soft((-120, -520), (-130, -640), (-90, -740), w=5) + rungs(-70, -740, -330, 40, 34) + put(man(0.3, UP), -50, -560, 1.0) + many(box(x, y, x + 44, y + 50, 5) + line((x + 22, y), (x + 22, y + 50), w=3.6) for x, y in ((-440, -480), (-440, -600), (30, -480), (130, -480), (30, -620), (130, -620), (-380, -420)))
    s += many(put(tree(0, 0, k), x, y, 1.0) for x, y, k in ((-820, -870, 1.4), (-700, -870, 1.1), (840, -870, 1.3), (-600, -870, 0.7))) + folk(-870, 1.0, (-460, 0.0, UP), (-380, 0.0, UP, "tall"), (180, 0.4, OUT), (900, 0.0, UP, None, True)) + put(dog(), -300, -870, 0.9) + many(cloud(x, y, k) for x, y, k in ((-700, 640, 1.6), (620, 560, 1.7), (460, 860, 1.2), (-560, 880, 1.1), (780, 120, 1.3))) + many(put(bird(1.1, i % 2), x, y, 1.0, flip=i % 2 == 0) for i, (x, y) in enumerate(((420, 420), (520, 340), (640, 380), (-760, 380), (-680, 320)))) + sunny(720, 800, 70) + soft((600, -300), (760, -420), (h, -380), w=6) + soft((-h, -330), (-760, -260), (-600, -380), w=6)
    s += line((-h, -870), (h, -870), w=8) + many(soft((x, -912), (x + 60, -896), (x + 120, -912), w=4) for x in range(-900, 860, 170)) + line((-h, -940), (h, -940), w=6)
    return tall(s, 4)


EXTRALARGE = {"Captainsbeard": captainsbeard, "Skydragon": skydragon, "Onetopofanother": onetopofanother, "Eighthands": eighthands, "Windingthemoon": windingthemoon, "Bighat": bighat, "Bigjelly": bigjelly, "Cactushotel": cactushotel, "Chairstack": chairstack,
              "Sittinggiant": sittinggiant}
