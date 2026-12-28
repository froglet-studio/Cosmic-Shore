"""Ten more tall pictures (see murals.py and overhead.py), each one big thing from the floor of a cell to its roof: a crocodile at the dentist, a whale in the bath, a
baby in a high chair with a town for toys, a snake and everything it has had, a flamingo knitting for the other leg, a tap that nobody has turned off, somebody
putting the second coat on the night, a balance with a hippopotamus on it, a sock with a great deal to say and a bear who has found a deckchair."""
from __future__ import annotations

import math

import numpy as np

from .bigpictures import HAUL, dog, sunny
from .crosssections import many
from .excursions import OUT, UP, folk
from .friezes import bird, line, man, put, ringed, shape, soft, span
from .headroom import ground, ladder, note
from .murals import cloud, fish, tall
from .outsides import gull, star
from .overhead import house
from .storeys import box, chair
from .whereabouts import cat, hen, mouse

SIDES = (-1, 1)


def thiswonthurt():
    """The dentist has done this before. The dentist used to have an assistant."""
    h = span(4) / 2; s = []
    # him, sitting up with his head back: tail, belly, back with its ridge, the arm on the chair
    s += soft((-120, -640), (-420, -700), (-700, -800), (-900, -780), w=12) + soft((-60, -800), (-420, -850), (-740, -866), (-900, -780), w=12)
    s += soft((-120, -640), (-250, -380), (-260, -100), (-190, 110), w=12) + soft((230, -760), (280, -420), (220, -120), (130, 60), w=12) + many(line((-60 + 14 * i, -640 + 118 * i), (214 + 6 * math.sin(i), -660 + 118 * i), w=6) for i in range(6))
    s += many(shape((-236 - 20 * math.sin(.6 * i), -560 + 104 * i), (-330 - 20 * math.sin(.6 * i), -500 + 104 * i), (-250 - 20 * math.sin(.6 * i), -470 + 104 * i), w=8) for i in range(6)) + many(shape((-300 - 110 * i, -668 - 34 * i), (-360 - 110 * i, -590 - 34 * i), (-390 - 110 * i, -690 - 32 * i), w=8) for i in range(5))
    # the two jaws, wide open, and every tooth
    s += soft((-190, 110), (-300, 300), (-420, 620), (-440, 860), w=12) + soft((-440, 860), (-370, 910), (-310, 850), w=12) + line((-310, 850), (-60, 230), w=11) + soft((130, 60), (330, 160), (640, 330), (800, 470), w=12) + soft((800, 470), (800, 540), (720, 540), w=12) + line((720, 540), (-60, 230), w=11)
    s += many(shape((-300 + 34 * i, 826 - 84 * i), (-286 + 34 * i, 792 - 84 * i), (-216 + 34 * i, 836 - 84 * i), w=8) for i in range(7)) + many(shape((700 - 96 * i, 530 - 38 * i), (650 - 96 * i, 510 - 38 * i), (640 - 96 * i, 592 - 38 * i), w=8) for i in range(7))
    s += ringed(-330, 470, 46, 9, 14) + ringed(-322, 470, 17, 8, 8) + soft((-400, 520), (-350, 556), (-290, 520), w=8) + ringed(-440, 820, 13, 6, 7) + soft((-40, 260), (150, 370), (340, 440), (470, 480), w=8)
    # the dentist, standing on the tongue with a lamp on; the nurse on the ladder with a bucket; the string and the door
    s += put(man(.2, UP), 190, 390, 2.9, flip=True) + ringed(188, 592, 17, 6, 9) + line((112, 610), (30, 680), w=8) + ringed(12, 696, 20, 7, 9) + ladder(520, -868, 520, 380, 17) + put(man(.3, HAUL), 548, 40, 2.4, flip=True) + shape((400, 170), (480, 170), (468, 90), (412, 90), w=8)
    s += soft((250, -330), (380, -250), (430, -330), w=11) + soft((262, -430), (400, -380), (470, -330), w=11) + many(line((440 + 14 * i, -330 - 8 * i), (460 + 18 * i, -366 - 8 * i), w=7) for i in range(3)) + soft((230, -760), (330, -850), (440, -860), w=12) + many(line((400 + 20 * i, -840), (424 + 20 * i, -866), w=7) for i in range(3))
    # the lamp over all of it, the certificate, the waiting room: a hippopotamus's worth of nerves
    s += line((900, 900), (700, 800), w=9) + line((700, 800), (560, 830), w=9) + shape((590, 860), (520, 810), (440, 760), (560, 740), w=10) + many(line((470 - 40 * i, 730 - 6 * i), (430 - 56 * i, 660 - 8 * i), w=6) for i in range(4))
    s += box(-860, 480, -620, 660, 8) + line((-830, 610), (-650, 610), w=6) + line((-830, 570), (-690, 570), w=6) + ringed(-680, 520, 18, 6, 9) + soft((-880, 170), (-800, 250), (-690, 240), (-640, 150), (-680, 40), (-740, 120), (-790, 30), (-870, 90), closed=True, w=9) + ringed(-790, 190, 9, 6, 7) + ringed(-730, 190, 9, 6, 7) + soft((-790, 150), (-760, 132), (-726, 150), w=6)
    s += many(put(chair(), x, -868, 2.2) for x in (680, 790, 890)) + put(cat(), 690, -790, 1.3) + put(hen(), 790, -790, 1.4) + put(mouse(), 892, -790, 1.4) + many(put(shape((-20, 26), (0, 14), (20, 26), (14, -26), (4, -4), (-4, -4), (-14, -26), w=6), x, y, 1.0, turn=t) for x, y, t in ((-620, -300, .4), (-760, -180, -.3), (-480, -480, .9), (-820, -420, 1.4)))
    return tall(s + ground(h), 4)


def neverputmuchin():
    """The bath was the right size when it was ordered."""
    h = span(4) / 2; s = []
    # the bath on its feet, the taps
    s += soft((-760, -330), (-700, -640), (-560, -760), (540, -760), (690, -640), (760, -330), w=12) + soft((-800, -330), (-790, -290), (790, -290), (800, -330), (-800, -330), w=11) + many(soft((q * 500, -760), (q * 610, -800), (q * 560, -866), (q * 460, -860), w=11) for q in SIDES)
    s += line((800, -300), (840, 40), w=11) + line((800, 40), (720, 40), w=11) + line((720, 40), (720, -30), w=11) + line((840, 40), (840, 90), w=9) + line((800, 90), (880, 90), w=10) + many(soft((700 + 16 * i, -40), (704 + 14 * i, -160), (690 + 20 * i, -286), w=6) for i in range(3))
    # her: standing on her tail in it, back, belly pleats, jaw, eye, flippers
    s += soft((-360, -290), (-470, 60), (-430, 420), (-240, 690), (60, 780), (330, 700), (420, 560), w=13) + soft((420, 560), (240, 500), (40, 520), (-90, 610), w=10) + soft((420, 560), (440, 420), (400, 160), (330, -80), (340, -290), w=13)
    s += many(soft((40 + 66 * i, 514 - 2 * i), (-10 + 74 * i, 260), (-40 + 76 * i, -30), (-60 + 82 * i, -286), w=6) for i in range(5)) + ringed(-140, 520, 34, 9, 13) + ringed(-134, 520, 12, 7, 7) + soft((-200, 570), (-140, 590), (-90, 560), w=8)
    s += soft((-300, 240), (-560, 330), (-700, 520), (-640, 540), (-470, 440), (-260, 380), w=11) + soft((390, 200), (560, 60), (640, 100), (610, 220), (420, 330), w=11)
    # the brush in one flipper, the cap, the spout with a duck on top of it
    s += line((-690, 470), (-560, 760), w=11) + soft((-600, 720), (-540, 700), (-490, 800), (-540, 850), (-600, 800), closed=True, w=9) + many(line((-500 + 6 * i, 716 + 30 * i), (-460 + 6 * i, 700 + 30 * i), w=6) for i in range(4))
    s += soft((60, 780), (70, 860), (20, 920), (-60, 910), w=9) + soft((60, 780), (90, 860), (150, 920), (230, 900), w=9) + soft((20, 940), (60, 900), (130, 900), (160, 940), (230, 960), w=8) + soft((60, 955), (50, 1000), (100, 1010), (110, 970), w=8)
    # suds, bubbles, the ducks, the overflow and who is in it
    s += many(soft(*[(x + 62 * math.cos(a), y + 50 * math.sin(a)) for a in np.arange(7) * math.tau / 7], closed=True, w=7) for x, y in ((-640, -230), (-520, -200), (-560, -120), (-420, -230), (450, -230), (560, -200), (640, -240), (510, -120)))
    s += many(ringed(x, y, r, 6, 14) + soft((x - .6 * r, y + .2 * r), (x - .4 * r, y + .6 * r), (x, y + .7 * r), w=4) for x, y, r in ((-760, 120, 44), (-620, 40, 30), (-820, 320, 34), (620, 430, 46), (760, 560, 36), (560, 640, 28), (840, 330, 28), (-820, 700, 42), (700, 780, 44), (480, 860, 30), (-330, 860, 32)))
    s += many(put(soft((-40, 0), (-54, 34), (-20, 26), (6, 30), (10, 60), (30, 70), (46, 52), (40, 30), (44, 6), (20, -10), closed=True, w=5) + line((44, 56), (64, 48), (44, 42), w=5) + ringed(28, 54, 3, 4, 5), x, y, k) for x, y, k in ((-690, -280, 1.2), (610, -90, 1.3), (-110, 800, 1.1)))
    s += many(soft((q * 790, -330), (q * 830, -460), (q * 810, -620), (q * 850, -780), w=7) for q in SIDES) + many(soft(*[(x, -826 - 24 * j + 9 * math.sin(x / 40 + j)) for x in np.linspace(-h, h, 41)], w=6) for j in range(2))
    s += put(man(.2, UP), 760, -826, 2.1, flip=True) + soft((670, -800), (690, -840), (840, -840), (860, -800), w=8) + put(cat(), -780, -290, 1.2) + put(man(.3, OUT), -820, -826, 2.1) + line((-770, -730), (-700, -640), w=8) + shape((-700, -640), (-640, -650), (-660, -580), w=8)
    return tall(s + ground(h), 4)


def onemorespoonful():
    """The town was here before the baby was. It is mostly still here."""
    h = span(4) / 2; s = []
    # the chair and its tray
    s += many(line((q * 300, -230), (q * 420, -868), w=12) + line((q * 230, -230), (q * 300, -868), w=10) for q in SIDES) + line((-376, -640), (376, -640), w=10) + box(-560, -240, 560, -180, 11) + many(line((q * 330, -180), (q * 340, 330), w=11) for q in SIDES) + soft((-340, 330), (-250, 440), (250, 440), (340, 330), w=8)
    # the baby: head, one curl, ears, cheeks, one tooth, bib, arms
    s += ringed(0, 460, 270, 13, 30, .92) + soft((0, 706), (-40, 800), (50, 830), (70, 760), (10, 760), w=9) + many(soft((q * 262, 500), (q * 330, 520), (q * 320, 400), (q * 254, 420), w=10) + ringed(q * 96, 490, 32, 9, 12) + ringed(q * 90, 494, 12, 7, 7) + soft((q * 60, 560), (q * 100, 580), (q * 140, 556), w=8) + ringed(q * 170, 400, 38, 6, 12) for q in SIDES)
    s += soft((-110, 370), (-60, 300), (60, 300), (110, 370), (-110, 370), w=10) + box(-16, 340, 16, 372, 7) + soft((-16, 430), (0, 414), (18, 430), w=8) + soft((-150, 226), (-170, 40), (0, -60), (170, 40), (150, 226), w=10) + shape((-60, 90), (-60, 150), (0, 190), (60, 150), (60, 90), w=7) + line((-22, 90), (-22, 130), (22, 130), (22, 90), w=6)
    s += soft((-200, 200), (-400, 100), (-520, 240), (-560, 420), w=12) + soft((-180, 60), (-420, -20), (-630, 180), (-650, 400), w=12) + ringed(-606, 450, 62, 10, 15) + soft((200, 200), (400, 120), (560, 200), w=12) + soft((180, 60), (420, 10), (600, 110), w=12) + ringed(610, 170, 60, 10, 15)
    # the spoon with a bus in it, a tower in the other hand with somebody on top
    s += line((-650, 510), (-770, 720), w=11) + soft((-770, 720), (-880, 760), (-880, 880), (-790, 900), (-720, 830), (-740, 740), w=10) + box(-870, 790, -740, 860, 8) + many(box(-860 + 40 * i, 822, -834 + 40 * i, 850, 5) for i in range(3)) + many(ringed(x, 788, 14, 6, 8) for x in (-838, -770))
    s += shape((540, 230), (680, 230), (660, 620), (560, 620), w=11) + many(box(576 + 46 * i, 270 + 82 * j, 604 + 46 * i, 310 + 82 * j, 5) for i in range(2) for j in range(4)) + shape((548, 620), (672, 620), (610, 720), w=9) + put(man(0.0, UP), 610, 720, 1.8) + many(line((x, 600), (x + 30, 540), w=6) for x in (700, 740))
    # the tray: peas, a bowl with a church upside down in it, a bitten car
    s += soft((-150, -180), (-190, -90), (190, -90), (150, -180), w=9) + many(ringed(x, -160, 13, 5, 8) for x in (-500, -460, -420, -380, 240, 280, 470)) + shape((-90, -90), (-50, -20), (-10, -90), w=7) + box(330, -170, 440, -120, 7) + soft((345, -120), (365, -80), (405, -80), (425, -120), w=6)
    # legs under the tray, one sock; the town: houses, one with no roof, a policeman, everybody with a pea
    s += many(soft((q * 90, -240), (q * 110, -420), (q * 60, -470), w=11) + soft((q * 200, -240), (q * 220, -420), (q * 230, -470), w=11) + soft((q * 60, -470), (q * 90, -560), (q * 210, -560), (q * 230, -470), w=11) for q in SIDES) + many(line((66, -430 + 24 * i), (222, -424 + 24 * i), w=5) for i in range(3))
    s += many(house(x, -868, k=k) for x, k in ((-840, 1.6), (-640, 1.9), (560, 1.7), (850, 1.5))) + box(660, -868, 770, -720, 8) + line((650, -720), (690, -700), (710, -730), (740, -690), (780, -720), w=7) + folk(-868, 1.7, (-500, .2, OUT, "tall"), (-160, .3, UP, None), (0, .3, UP, None, True), (150, .2, OUT, None, True), (490, .3, UP, None, True)) + ringed(-60, -830, 34, 8, 13) + ringed(170, -760, 30, 7, 12)
    s += many(cloud(x, y, k) for x, y, k in ((-420, 820, 1.2), (330, 850, 1.1), (840, 440, 1.0), (-830, 200, 1.1), (820, -60, 1.1), (-790, -120, 1.0))) + many(gull(x, y, 1.3) for x, y in ((820, 720), (-840, 480), (-700, -330), (720, -330)))
    return tall(s + ground(h), 4)


def itwasallverynice():
    """It is not hungry. It would not say no to a biscuit."""
    h = span(4) / 2; s = []
    # a tree with no leaves on it to speak of
    s += line((-60, -868), (-40, 860), w=12) + line((80, -868), (50, 860), w=12) + soft((-46, 420), (-260, 560), (-420, 800), w=11) + soft((-44, 330), (-300, 470), (-520, 730), w=11) + soft((56, 520), (300, 640), (480, 860), w=11) + soft((60, 430), (340, 540), (560, 790), w=11) + many(soft((x, y), (x + a, y + 50), (x + b, y + 110), w=8) for x, y, a, b in ((-420, 800, 10, -30), (-520, 730, -60, -80), (480, 860, 10, 20), (560, 790, 50, 70)))
    # the snake: down across the trunk in four great swags, as thick as a street, head at the bottom right
    P = [(-560, 640), (-300, 560), (120, 520), (520, 420), (660, 240), (480, 90), (60, 60), (-420, 20), (-640, -150), (-480, -320), (-40, -350), (380, -390), (620, -540)]
    q = soft(*P, w=1, n=6)[0][0]; t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; m = np.column_stack([-t[:, 1], t[:, 0]]); u = np.linspace(0, 1, len(q))
    fat = 20 + 60 * np.minimum(1, u * 7) + 60 * np.exp(-((u - .27) / .05) ** 2) + 66 * np.exp(-((u - .56) / .05) ** 2) + 50 * np.exp(-((u - .83) / .04) ** 2) - 22 * np.maximum(0, (u - .93) / .07)
    s += line(*(q + m * fat[:, None]), w=12) + line(*(q - m * fat[:, None]), w=12) + many(line(tuple(q[i] + m[i] * fat[i]), tuple(q[i] - m[i] * fat[i]), w=6) for i in range(5, len(q) - 3, 5) if min(abs(u[i] - c) for c in (.27, .56, .83)) > .05)
    s += soft((560, -470), (700, -420), (850, -520), (880, -620), (780, -680), (640, -650), (570, -610), w=12) + ringed(740, -530, 24, 9, 11) + ringed(746, -530, 8, 6, 6) + soft((660, -610), (760, -600), (850, -570), w=8) + line((880, -620), (920, -680), w=7) + line((920, -680), (906, -730), w=6) + line((920, -680), (940, -720), w=6)
    # what is in it: a bicycle, an armchair with a lamp, a tuba's worth of trouble
    a, b, c = (q[int(v * (len(q) - 1))] for v in (.27, .56, .83))
    s += put(ringed(-50, -20, 38, 7, 13) + ringed(56, -20, 38, 7, 13) + line((-50, -20), (-14, 36), (40, 36), (56, -20), w=6) + line((-50, -20), (10, -20), (40, 36), w=6) + line((-24, 36), (-24, 52), w=6) + line((40, 36), (46, 58), (66, 56), w=6), a[0], a[1], 1.15)
    s += put(soft((-60, -50), (-66, 20), (-40, 24), (-36, 70), (30, 72), (36, 24), (62, 20), (58, -50), closed=True, w=8) + line((-36, 0), (36, 0), w=6) + line((86, -50), (86, 40), w=6) + shape((64, 40), (108, 40), (98, 74), (76, 74), w=6), b[0] - 10, b[1], 1.05)
    s += put(ringed(0, 0, 58, 8, 18) + line((0, 0), (0, 40), w=7) + line((0, 0), (26, -10), w=7) + many(ringed(k * 34, 62, 17, 7, 9) for k in SIDES) + many(line((k * 30, -50), (k * 44, -72), w=7) for k in SIDES), c[0], c[1], 1.0)
    # who has noticed: a bird on a branch, somebody up a ladder listening to it with a doctor's tube, mice with a plate, an empty tea
    s += put(bird(1.0), -300, 850, 2.4) + put(bird(1.0, 1), 690, 640, 2.2) + ladder(-860, -868, -700, -160, 11) + put(man(.2, OUT), -810, -130, 2.6) + soft((-730, 0), (-690, -20), (-650, -60), w=7) + ringed(-640, -76, 17, 7, 9)
    s += line((-360, -640), (-120, -640), w=9) + line((-330, -640), (-330, -868), w=8) + line((-150, -640), (-150, -868), w=8) + ringed(-240, -620, 60, 7, 14, .25) + put(mouse(), -270, -612, 1.0) + put(folk(0, 2.0, (0, .2, UP, None, True), (110, .2, UP, "tall", True)), 300, -868) + put(chair(), -480, -868, 2.2) + many(ringed(210 + 18 * i, -850 + 8 * (i % 2), 7, 5, 6) for i in range(3))
    s += many(soft((x, y), (x + 26, y + 40), (x + 8, y + 74), (x - 18, y + 40), closed=True, w=6) for x, y in ((-700, 420), (240, 260), (-230, 240), (800, 60), (760, -240), (-830, 620), (840, 420), (230, -160), (-240, -170)))
    return tall(s + ground(h), 4)


def onelegtogo():
    """The other leg is not cold. The other leg is being held in reserve."""
    h = span(4) / 2; s = []
    # her: the one leg, the other folded, body, tail, the neck in its S, the beak
    s += line((30, -190), (50, -520), (30, -860), w=12) + line((70, -200), (90, -520), (74, -860), w=12) + ringed(70, -520, 34, 8, 12) + many(line((52, -860), (x, -868 - 14 * (x > 0)), w=11) for x in (-70, 190)) + line((-60, -190), (-160, -430), (60, -360), w=11)
    s += soft((250, 40), (150, 190), (-120, 220), (-360, 110), (-520, -40), (-300, -130), (0, -200), (200, -130), closed=True, w=13) + soft((120, 90), (-80, 120), (-280, 40), (-460, -30), w=8) + soft((110, 20), (-80, 40), (-260, -20), w=8) + soft((100, -50), (-60, -40), (-200, -80), w=8) + many(line((-500, -20 - 14 * i), (-620, -30 - 34 * i), w=9) for i in range(3))
    s += soft((250, 40), (420, 200), (380, 380), (200, 480), (130, 640), (220, 800), (380, 820), w=12) + soft((150, 170), (300, 250), (280, 330), (110, 420), (30, 640), (140, 860), (340, 910), (470, 850), w=12)
    s += soft((470, 850), (560, 780), (560, 660), (500, 590), (450, 640), (440, 740), (380, 820), w=11) + soft((540, 730), (490, 720), (450, 700), w=8) + ringed(364, 850, 14, 8, 9) + ringed(360, 850, 40, 6, 12) + ringed(452, 830, 34, 6, 12)
    # the stocking she has on, in rings, and the one on the needles, held in a wing
    s += many(line((26 - 2 * i, -580 - 34 * i), (104 - 3 * i, -574 - 34 * i), w=9) for i in range(8)) + soft((120, -20), (330, -110), (500, -60), (590, 40), w=11) + soft((150, -120), (360, -210), (560, -150), (660, 0), w=11) + many(line((590 + 24 * i, 40 - 14 * i), (620 + 28 * i, 90 - 10 * i), w=8) for i in range(3))
    s += line((420, 120), (820, 20), w=10) + line((460, -30), (800, 160), w=10) + ringed(828, 18, 15, 7, 8) + ringed(810, 168, 15, 7, 8) + shape((560, 60), (720, 60), (700, -500), (820, -580), (800, -640), (620, -600), (590, -500), w=10) + many(soft(*[(572 + 6 * j + x, 10 - 76 * j + 13 * (i % 2)) for i, x in enumerate(np.linspace(0, 130 - 6 * j, 9))], w=6) for j in range(7))
    # the wool: down, along, and a cat who has the rest of it
    s += soft((560, 60), (440, -300), (330, -640), (120, -800), (-200, -760), (-420, -820), w=7) + ringed(-560, -780, 86, 10, 20) + many(soft((-630, -780 + 34 * i), (-560, -750 + 34 * i), (-490, -790 + 34 * i), w=6) for i in range(-1, 2)) + soft((-600, -710), (-540, -780), (-580, -850), w=6) + put(cat(), -740, -868, 3.0) + soft((-500, -720), (-560, -640), (-640, -560), (-700, -600), w=6)
    # reeds, a lake, the others with cold knees, the pattern on a stand, frogs with one sock each
    s += many(soft((x, -868), (x + 10, -640), (x + 26, -470 + 60 * (i % 2)), w=7) + soft((x + 14, -470 + 60 * (i % 2)), (x + 26, -390 + 60 * (i % 2)), (x + 40, -470 + 60 * (i % 2)), (x + 26, -500 + 60 * (i % 2)), closed=True, w=7) for i, x in enumerate((-900, -850, -440, -390, 860, 900)))
    mate = soft((30, 0), (10, 40), (-40, 40), (-80, 10), (-30, -14), closed=True, w=6) + line((-20, -10), (-16, -150), w=6) + line((-20, -10), (-50, -70), (-10, -60), w=5) + soft((26, 10), (66, 40), (30, 90), (50, 130), (80, 124), (84, 96), w=6)
    s += put(mate, -720, 60, 1.9) + put(mate, -640, 560, 1.7, flip=True) + put(mate, -280, 470, 1.5) + many(line((x - 90, y), (x + 90, y), w=6) for x, y in ((-750, -230), (-610, 300), (-300, 240))) + line((330, -868), (380, -640), w=8) + line((480, -868), (430, -640), w=8) + box(320, -640, 500, -460, 8) + many(line((344, -500 - 32 * i), (476 - 30 * (i % 2), -500 - 32 * i), w=5) for i in range(4))
    s += sunny(-420, 790, 70) + many(cloud(x, y, k) for x, y, k in ((-830, 850, 1.2), (760, 560, 1.2), (820, 820, 1.0), (-100, 860, 1.0), (760, 330, 1.0)))
    return tall(s + ground(h), 4)


def whosturnisit():
    """Everybody thought somebody else had."""
    h = span(4) / 2; s = []
    # the tap: a pipe out of the wall, its body, the cross on top, the spout
    s += line((-h, 470), (-420, 470), w=13) + line((-h, 250), (-420, 250), w=13) + box(-470, 210, -410, 510, 11) + soft((-410, 470), (-260, 520), (60, 520), (330, 440), (400, 240), (400, 90), w=13) + soft((-410, 250), (-260, 210), (40, 250), (150, 200), (170, 90), w=13) + soft((150, 90), (170, 40), (400, 40), (420, 90), (150, 90), w=11)
    s += line((-170, 514), (-150, 640), w=12) + line((-10, 522), (-30, 640), w=12) + soft((-180, 640), (-90, 690), (0, 640), w=10) + line((-120, 676), (-120, 740), w=10) + line((-60, 676), (-60, 740), w=10) + soft((-120, 720), (-320, 700), (-360, 760), (-310, 810), (-110, 780), w=11) + soft((-60, 720), (140, 700), (180, 760), (130, 810), (-70, 780), w=11) + ringed(-90, 830, 60, 10, 16, .6) + ringed(-90, 830, 24, 6, 9, .6)
    # the drip, with a fish in it, and the two before
    for y, k in ((-90, 1.5), (-420, 1.0)): s += put(soft((0, 110), (-30, 50), (-72, -20), (-40, -84), (40, -84), (72, -20), (30, 50), closed=True, w=9), 285, y, k)
    s += put(fish(1.0), 285, -122, 1.7) + soft((250, 40), (270, 0), (300, 0), (320, 40), w=8)
    # the basin, full, with weather in it: a boat, somebody bailing, a shark, a lighthouse on the soap
    s += soft((-880, -420), (-820, -640), (-560, -760), (0, -790), (560, -760), (820, -640), (880, -420), w=13) + line((-930, -420), (-850, -420), w=11) + line((850, -420), (930, -420), w=11) + line((-150, -788), (-190, -868), w=11) + line((150, -788), (190, -868), w=11)
    s += many(soft(*[(x, -480 - 46 * j + 13 * math.sin(x / 50 + 1.4 * j)) for x in np.linspace(-850 + 14 * j, 850 - 14 * j, 45)], w=7) for j in range(3)) + many(soft((285 - r, -470), (285, -470 + .3 * r), (285 + r, -470), w=6) for r in (90, 150))
    s += soft((-620, -430), (-580, -500), (-330, -500), (-270, -410), w=11) + line((-620, -430), (-270, -410), w=10) + line((-450, -420), (-450, -110), w=9) + soft((-440, -120), (-300, -230), (-290, -370), w=9) + line((-440, -380), (-290, -370), w=8) + put(man(.1, HAUL), -540, -430, 2.2, flip=True) + shape((-680, -270), (-620, -270), (-630, -320), (-670, -320), w=7) + soft((-690, -260), (-740, -230), (-760, -320), w=6)
    s += shape((20, -450), (90, -330), (110, -450), w=10) + soft((540, -430), (560, -370), (780, -370), (800, -430), w=10) + shape((620, -370), (720, -370), (700, -150), (640, -150), w=9) + line((630, -300), (710, -300), w=6) + line((634, -230), (706, -230), w=6) + box(646, -150, 694, -100, 7) + shape((636, -100), (704, -100), (670, -60), w=7) + many(line((x, -124), (x + q * 90, -124 + 30 * q * j), w=6) for q, x in ((-1, 636), (1, 704)) for j in (-1, 1))
    # the plug on its chain, a spider at the overflow, the row of toothbrushes on their shelf, and who came to look
    s += many(ringed(-700 + 12 * math.sin(i), 180 - 44 * i, 15, 6, 8) for i in range(9)) + soft((-760, -210), (-750, -260), (-640, -260), (-630, -210), (-760, -210), w=9) + line((480, 330), (930, 330), w=11) + shape((540, 330), (700, 330), (720, 520), (520, 520), w=10) + many(line((x, 500), (x + t, 760), w=9) + box(x + t - 34, 740, x + t + 8, 840, 7) + many(line((x + t - 34, 756 + 24 * i), (x + t - 70, 756 + 24 * i), w=5) for i in range(4)) for x, t in ((570, -40), (620, 10), (670, 70)))
    s += put(cat(), 830, 336, 1.7, flip=True) + put(mouse(), -330, 532, 1.9) + line((-880, 250), (-880, 60), w=5) + ringed(-880, 34, 26, 7, 10) + many(soft((-880 + q * 20, 36 + 14 * j), (-880 + q * 56, 60 + 16 * j), (-880 + q * 70, 10 + 16 * j), w=5) for q in SIDES for j in (-1, 0, 1)) + many(gull(x, y, 1.4) for x, y in ((-160, -260), (560, 60), (720, 160), (-420, 60), (60, -120)))
    s += folk(-868, 1.6, (-760, .2, UP, None), (-640, .2, UP, "tall"), (640, .2, UP, None, True), (760, .3, OUT, None, True)) + soft((-300, -790), (-420, -850), (-520, -850), w=7)
    return tall(s + ground(h), 4)


def secondcoat():
    """They ran out of blue on Tuesday. That is what stars are."""
    h = span(4) / 2; s = []
    # the steps, both sides, and the plank off them
    s += line((-60, 330), (-356, -868), w=12) + line((40, 330), (-210, -868), w=12) + many(line((-60 - 296 * t, 330 - 1198 * t), (40 - 250 * t, 330 - 1198 * t), w=9) for t in np.linspace(.06, .95, 12)) + line((40, 330), (330, -868), w=11) + line((90, 330), (420, -868), w=11) + box(-110, 330, 130, 366, 10) + soft((-186, -200), (0, -240), (206, -200), w=6)
    # the decorator: overalls, paper hat, the long pole and the roller
    s += put(man(.1, ((16, 58), (30, 64))), 0, 366, 5.2) + shape((-46, 712), (60, 712), (40, 780), (-30, 780), w=9) + line((10, 610), (430, 860), w=11) + line((430, 860), (420, 900), (500, 940), w=9) + shape((440, 960), (640, 860), (610, 810), (412, 906), w=11)
    # what is done: the night, in strokes, with a clean edge; what is not: the pencil lines for it
    s += many(soft((470 + 70 * i, 790 - 28 * i), (520 + 66 * i, 560 - 20 * i), (500 + 70 * i, 330 - 30 * i + 60 * (i % 2)), w=8) for i in range(6)) + many(star(x, y, r) for x, y, r in ((560, 660, 34), (700, 560, 28), (620, 440, 26), (810, 690, 34), (780, 380, 30), (890, 520, 24), (700, 760, 22), (880, 280, 26), (690, 240, 26)))
    s += soft((830, 160), (740, 130), (700, 40), (750, -60), (850, -80), (790, -10), (780, 80), closed=True, w=11) + many(line((-880 + 90 * i, 900), (-880 + 90 * i, 840), w=5) for i in range(8)) + many(put(line((-20, 0), (20, 0), w=5) + line((0, -20), (0, 20), w=5), x, y, 1.0) for x, y in ((-800, 700), (-640, 780), (-480, 660), (-720, 520), (-860, 380), (-380, 820), (-560, 440)))
    s += many(line(a, b, w=5) for a, b in (((-800, 700), (-640, 780)), ((-640, 780), (-480, 660)), ((-480, 660), (-560, 440)), ((-560, 440), (-720, 520)), ((-720, 520), (-800, 700))))
    # the drips, pots with names on, a dust sheet with somebody under it, the radio, tea on a step
    s += many(soft((x, y), (x + 4, y - 60), (x - 10, y - 90), (x + 8, y - 96), (x + 4, y - 60), w=6) for x, y in ((540, 180), (620, 20), (500, -110), (600, -260))) + many(shape((x - 70 * k, -868), (x + 70 * k, -868), (x + 76 * k, -868 + 130 * k), (x - 76 * k, -868 + 130 * k), w=9) + soft((x - 76 * k, -868 + 130 * k), (x, -868 + 220 * k), (x + 76 * k, -868 + 130 * k), w=6) + star(x, -868 + 62 * k, 32 * k) for x, k in ((560, 1.0), (760, 1.4), (660, .8)))
    s += soft((-900, -868), (-880, -640), (-800, -520), (-700, -540), (-600, -700), (-520, -868), w=11) + soft((-820, -560), (-840, -700), (-800, -860), w=7) + soft((-700, -560), (-680, -700), (-640, -860), w=7) + ringed(-790, -620, 11, 7, 7) + ringed(-735, -624, 11, 7, 7) + box(-560, -870, -430, -790, 8) + ringed(-520, -830, 22, 5, 9) + line((-440, -790), (-390, -690), w=6) + note(-460, -650, 1.3) + note(-380, -560, 1.1, True)
    s += box(-250, -548, -190, -490, 7) + ringed(-262, -520, 16, 6, 8) + soft((-230, -470), (-216, -440), (-232, -410), w=5) + put(cat(), 230, -868, 2.0) + many(put(soft((0, 0), (-8, 18), (8, 18), closed=True, w=5) + many(ringed(d, 26, 5, 4, 5) for d in (-10, 0, 10)), x, y, 1.2) for x, y in ((340, -830), (420, -760), (490, -680), (440, -600), (510, -520)))
    # an owl waiting to start, the sun on a trolley being taken away
    s += ringed(-700, 60, 120, 10, 26) + many(line((-700 + 140 * math.cos(a), 60 + 140 * math.sin(a)), (-700 + 186 * math.cos(a), 60 + 186 * math.sin(a)), w=7) for a in np.arange(12) * math.tau / 12 + .2) + soft((-740, 40), (-700, 20), (-660, 40), w=7) + line((-740, 84), (-716, 84), w=7) + line((-684, 84), (-660, 84), w=7) + line((-880, -160), (-520, -160), (-440, 20), w=10) + many(ringed(x, -196, 32, 8, 11) for x in (-820, -590)) + put(man(.5, OUT), -400, -232, 3.0, flip=True) + line((-h, -232), (-300, -232), w=8)
    return tall(s + ground(h), 4)


def fairsfair():
    """One hippopotamus, or the same in buns."""
    h = span(4) / 2; s = []
    # the stand, the pointer, the beam leaning
    s += soft((-230, -868), (-200, -790), (-60, -760), (-34, -700), w=12) + soft((230, -868), (200, -790), (60, -760), (34, -700), w=12) + line((-34, -700), (-26, 640), w=12) + line((34, -700), (26, 640), w=12) + ringed(0, 700, 62, 11, 18) + ringed(0, 700, 22, 8, 9) + many(ringed(0, y, 50, 8, 14, .4) for y in (-560, -100, 300))
    s += line((-660, 560), (640, 850), w=13) + line((-654, 526), (646, 816), w=9) + ringed(-680, 540, 30, 9, 12) + ringed(664, 846, 30, 9, 12) + line((0, 640), (40, 380), w=8) + soft((-120, 420), (0, 380), (120, 420), w=8) + many(line((-120 + 40 * i, 420 - 14 * math.sin(i / 6 * math.pi) * 3), (-124 + 41 * i, 444 - 14 * math.sin(i / 6 * math.pi) * 3), w=5) for i in range(7))
    # the low pan and him in it, very calm
    s += many(line((-680, 510), (x, -330), w=7) for x in (-900, -460)) + soft((-930, -330), (-860, -440), (-500, -440), (-430, -330), (-930, -330), w=12)
    s += soft((-880, -330), (-900, -180), (-840, -40), (-690, -20), (-560, -60), (-470, -180), (-480, -330), w=12) + soft((-760, -20), (-770, 130), (-700, 200), (-600, 190), (-540, 110), (-430, 90), (-390, 10), (-430, -60), (-560, -60), w=12) + many(ringed(x, y, 20, 7, 9) for x, y in ((-740, 210), (-650, 222))) + ringed(-650, 130, 13, 8, 8) + many(ringed(x, 60, 10, 6, 7) for x in (-440, -480)) + soft((-600, 10), (-500, 0), (-410, 10), w=8) + box(-520, -30, -490, 0, 6)
    s += soft((-760, -160), (-690, -260), (-600, -220), w=10) + many(line((-880 + 90 * i, -330), (-860 + 90 * i, -300), w=6) for i in range(5)) + soft((-880, -240), (-930, -220), (-916, -170), w=8)
    # the high pan: buns by the hundred, and people adding one
    s += many(line((664, 816), (x, 70), w=7) for x in (450, 880)) + soft((420, 70), (490, -40), (840, -40), (910, 70), (420, 70), w=12) + many(soft((x - 34, y), (x - 26, y + 40), (x + 26, y + 40), (x + 34, y), closed=True, w=7) + ringed(x, y + 44, 8, 5, 6) for x, y in [(500 + 74 * i, 76) for i in range(5)] + [(537 + 74 * i, 134) for i in range(4)] + [(574 + 74 * i, 192) for i in range(3)] + [(611 + 74 * i, 250) for i in range(2)])
    s += ladder(300, -868, 390, 10, 13) + many(put(man(.4, UP), 336 + 21 * i, -700 + 230 * i, 2.3) + soft((388 + 21 * i, -524 + 230 * i), (394 + 21 * i, -494 + 230 * i), (430 + 21 * i, -494 + 230 * i), (436 + 21 * i, -524 + 230 * i), closed=True, w=6) for i in range(3))
    # the baker's, with an open door and no buns; a cart; somebody writing it all down; mice with the crumbs; the feather everybody has forgotten
    s += house(790, -868, k=2.2) + folk(-868, 2.2, (560, .4, UP, None, True), (-300, .1, OUT, "tall", True), (-520, .2, UP, None, True)) + box(-430, -760, -370, -680, 6) + many(line((-420, -740 + 20 * i), (-382, -740 + 20 * i), w=4) for i in range(3)) + many(put(mouse(), x, -868, 1.5) for x in (150, 440)) + many(ringed(x, -856, 7, 4, 6) for x in (210, 230, 470, 520))
    s += soft((-200, 160), (-150, 60), (-170, -60), (-230, -130), (-260, -20), (-250, 90), closed=True, w=8) + line((-190, 200), (-240, -170), w=6) + many(line((-200, 90 - 50 * i), (-160 - 4 * i, 110 - 50 * i), w=5) for i in range(4)) + put(folk(0, 1.9, (0, .2, UP, None)), -760, -868) + put(dog(), -640, -868, 1.6)
    s += many(cloud(x, y, k) for x, y, k in ((-300, 860, 1.2), (330, 520, 1.0), (-820, 760, 1.2), (260, 260, .9))) + many(gull(x, y, 1.4) for x, y in ((860, 560), (-880, 420), (-300, 330), (840, 380)))
    return tall(s + ground(h), 4)


def nobodysaidanything():
    """The sock does the talking. The arm is only visiting."""
    h = span(4) / 2; s = []
    # the arm up out of the theatre, the sock with its ribs, heel and two jaws
    s += line((-190, -400), (-230, 160), w=12) + line((130, -400), (110, 140), w=12) + soft((-230, 160), (-260, 460), (-150, 720), (90, 830), (360, 760), (560, 600), (570, 520), (420, 500), (200, 480), w=13) + soft((110, 140), (150, 190), (300, 210), (500, 270), (560, 350), (500, 410), (340, 420), (200, 480), w=13)
    s += many(soft((-190 - 8 * i, -330 + 62 * i), (-40, -350 + 62 * i), (128 - 3 * i, -330 + 62 * i), w=6) for i in range(7)) + soft((-246, 520), (-150, 480), (-120, 330), (-240, 260), w=8) + many(line((-226, 300 + 60 * i), (-160, 320 + 50 * i), w=5) for i in range(3)) + soft((200, 480), (360, 470), (470, 440), w=9) + soft((300, 470), (400, 380), (520, 400), (500, 460), closed=True, w=8)
    # button eyes, one hanging, wool hair, a bow tie, a patch
    s += ringed(210, 690, 66, 10, 18) + many(ringed(x, y, 9, 6, 7) for x, y in ((190, 670), (230, 670), (190, 712), (230, 712))) + ringed(420, 640, 54, 9, 16) + many(ringed(x, y, 8, 6, 7) for x, y in ((406, 626), (436, 626), (406, 656), (436, 656))) + many(soft((-60 + 46 * i, 780 + 14 * i - 5 * i * i), (-90 + 50 * i, 870), (-50 + 50 * i, 930), (-20 + 56 * i, 890), w=8) for i in range(6))
    s += shape((-60, 160), (-220, 240), (-220, 80), w=11) + shape((-20, 160), (140, 240), (140, 80), w=11) + ringed(-40, 160, 28, 9, 11) + box(-120, -180, -10, -70, 8) + many(line((-120 + 28 * i, -58), (-114 + 28 * i, -84), w=5) for i in range(5)) + many(line((-120 + 28 * i, -166), (-114 + 28 * i, -192), w=5) for i in range(5))
    # the theatre: stage, curtains, its sign, the arm's owner's boots under the cloth
    s += box(-640, -470, 580, -400, 12) + many(line((x, -470), (x, -868), w=11) for x in (-620, 560)) + many(soft((-600 + 100 * i, -470), (-590 + 100 * i, -640), (-604 + 100 * i, -800), w=7) for i in range(12)) + soft(*[(-620 + 59 * i, -800 - 22 * (i % 2)) for i in range(21)], w=8) + many(soft((q * 60 - 30 + q * 30, -868), (q * 60 - 30 + q * 30, -820), (q * 60 + 40 + q * 30, -820), (q * 60 + 70 + q * 40, -868), w=9) for q in SIDES)
    s += line((-640, -400), (-640, 720), w=11) + soft((-630, 700), (-500, 400), (-610, 120), (-550, -390), w=9) + soft((-630, 700), (-570, 380), (-630, 100), w=7) + line((-640, 130), (-530, 110), w=8) + line((-640, 720), (-300, 720), w=11) + many(soft((-640 + 85 * i, 720), (-600 + 85 * i, 640), (-555 + 85 * i, 720), w=8) for i in range(4))
    # what it is saying, in a balloon: nothing, twice; a string of sausages and a crocodile glove who disagrees
    s += soft((640, 640), (640, 860), (780, 920), (900, 860), (910, 660), (800, 600), closed=True, w=10) + line((670, 640), (590, 560), (720, 610), w=8) + many(ringed(710 + 60 * i, 760, 15, 8, 9) for i in range(3))
    s += line((640, -400), (650, -60), w=11) + line((800, -470), (790, -80), w=11) + soft((650, -60), (560, -20), (440, 20), (440, 70), (620, 60), (720, 90), (800, 60), (820, -20), (790, -80), w=11) + soft((620, 60), (520, 130), (470, 190), (530, 210), (650, 180), (760, 130), (800, 60), w=11) + many(shape((470 + 40 * i, 66), (490 + 40 * i, 62), (478 + 40 * i, 92), w=5) for i in range(3)) + ringed(720, 190, 22, 8, 10) + soft((330, -390), (360, -330), (420, -330), (450, -390), closed=True, w=7) + many(ringed(-560 + 92 * i, -370, 40, 7, 13, .5) for i in range(4))
    # the front rows, from behind, and one dog who believes it
    s += many(put(chair(), x, -868, 2.0) for x in (-880, -760)) + put(man(0.0, UP), -860, -800, 2.0) + put(man(0.0, OUT), -740, -800, 2.0) + put(dog(), 690, -868, 2.0, flip=True) + put(man(.1, UP), 850, -868, 2.4, flip=True) + many(put(star(0, 0, 26), x, y, 1.0) for x, y in ((-820, 640), (-780, 300), (-840, -60), (-460, 860), (860, 420), (760, 330), (-760, -330), (880, -260)))
    return tall(s + ground(h), 4)


def abitoverdressed():
    """He was told it would be warm. He was not told he could not take it off."""
    h = span(4) / 2; s = []
    # him, lying back: head, ears, dark glasses, belly, legs up, arms
    s += ringed(-330, 470, 210, 13, 28, .92) + many(ringed(x, y, 52, 10, 14) for x, y in ((-500, 640), (-200, 680))) + ringed(-250, 400, 90, 10, 18, .7) + soft((-290, 440), (-250, 470), (-206, 440), (-250, 410), closed=True, w=9) + soft((-310, 376), (-250, 346), (-190, 380), w=8)
    s += shape((-470, 540), (-350, 520), (-370, 440), (-450, 450), w=11) + shape((-320, 520), (-200, 530), (-220, 460), (-300, 450), w=11) + line((-350, 510), (-320, 510), w=9) + line((-470, 530), (-530, 520), w=8) + many(line((-450 + 30 * i, 520), (-430 + 30 * i, 470), w=5) for i in range(3))
    s += soft((-480, 330), (-560, 100), (-480, -200), (-240, -420), (80, -420), w=13) + soft((-190, 310), (60, 300), (250, 120), (260, -120), w=13) + ringed(-20, -10, 17, 7, 9) + soft((-360, 160), (-330, 100), (-290, 150), w=6) + soft((-160, 60), (-130, 0), (-90, 50), w=6) + soft((-200, -200), (-160, -260), (-120, -210), w=6)
    s += soft((260, -120), (440, 60), (620, 80), (720, -20), w=12) + soft((80, -420), (330, -260), (520, -120), (640, -180), w=12) + soft((640, -180), (690, -250), (800, -240), (840, -20), (800, 90), (720, -20), w=12) + ringed(760, -60, 44, 8, 13, 1.2) + many(ringed(x, y, 15, 6, 8) for x, y in ((730, 40), (770, 60), (810, 30)))
    # a deckchair that is doing its best
    s += line((-660, 700), (-525, 520), w=13) + line((190, -430), (520, -868), w=13) + line((-620, -868), (-20, -421), w=13) + line((-560, -500), (-760, -868), w=11) + soft((-660, 700), (-640, 200), (-460, -330), (-100, -560), (330, -500), (420, -740), w=9)
    # one paw with an ice, the other with a fan that is mostly a penguin
    s += soft((-500, 230), (-700, 200), (-780, 360), w=12) + soft((-540, 90), (-760, 60), (-860, 300), w=12) + ringed(-820, 370, 50, 10, 14) + shape((-860, 420), (-780, 420), (-820, 330), w=9) + many(ringed(x, y, 40, 8, 13) for x, y in ((-850, 460), (-790, 460), (-820, 520))) + soft((-860, 420), (-880, 360), (-866, 330), w=6)
    s += soft((560, 330), (500, 480), (530, 640), (600, 700), (670, 640), (700, 480), (650, 330), closed=True, w=11) + soft((560, 350), (550, 480), (590, 580), (640, 480), (630, 350), w=7) + many(ringed(x, 650, 8, 6, 6) for x in (585, 620)) + shape((590, 626), (620, 626), (640, 600), w=7) + soft((510, 520), (400, 600), (330, 560), w=9) + line((330, 560), (250, 720), w=9) + soft((250, 720), (110, 760), (100, 880), (260, 930), (350, 850), (330, 750), closed=True, w=10) + many(line((250, 720), (x, y), w=5) for x, y in ((150, 850), (230, 900), (310, 860)))
    s += line((470, 330), (760, 330), w=9) + line((520, 330), (505, 75), w=8) + line((710, 330), (700, 0), w=8)
    # the sun being pleased, a parasol for a mouse, the block of ice he came on, the sea, the sandcastle
    s += sunny(790, 850, 66) + box(-920, -868, -700, -740, 9) + many(soft((-900 + 60 * i, -740), (-896 + 60 * i, -790), (-880 + 60 * i, -740), w=6) for i in range(3)) + soft((-700, -860), (-560, -868), (-540, -850), w=7) + put(mouse(), 640, -868, 1.8) + line((720, -868), (700, -600), w=7) + soft((570, -640), (620, -570), (700, -550), (790, -580), (830, -660), (570, -640), w=8)
    s += many(soft(*[(x, -330 - 40 * j + 8 * math.sin(x / 36 + j)) for x in np.linspace(560, h, 14)], w=6) for j in range(3)) + shape((160, -868), (360, -868), (330, -760), (190, -760), w=8) + shape((210, -760), (310, -760), (260, -680), w=7) + line((260, -680), (260, -630), (300, -650), (260, -660), w=6) + put(man(.2, UP), 60, -868, 1.9) + many(gull(x, y, 1.5) for x, y in ((-60, 860), (440, 860), (860, 560), (-760, 800), (880, 240)))
    return tall(s + ground(h), 4)


SKYHIGH = {
    "Thiswonthurt": thiswonthurt, "Neverputmuchin": neverputmuchin, "Onemorespoonful": onemorespoonful, "Itwasallverynice": itwasallverynice, "Onelegtogo": onelegtogo,
    "Whosturnisit": whosturnisit, "Secondcoat": secondcoat, "Fairsfair": fairsfair, "Nobodysaidanything": nobodysaidanything, "Abitoverdressed": abitoverdressed,
}
