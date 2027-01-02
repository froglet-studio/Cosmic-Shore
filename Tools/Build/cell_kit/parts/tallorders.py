"""Ten more tall pictures (see murals.py and talltales.py), each one big thing from the floor of a cell to its roof: a kraken having a ship, chessmen at war,
a cat asleep on a town, a dragon at a castle, a page out of a comic, a house of cards, stairs that do not add up, an old shoe with a family in it,
a genie out of his lamp and a town that has got up and is walking."""
from __future__ import annotations

import math

import numpy as np

from .bigpictures import HAUL, dog, lorry, sunny
from .crosssections import many, rays
from .cutaways import cog
from .daysout import barrel
from .excursions import OUT, UP, folk, table, tree
from .farafield import hatter, panes
from .friezes import TAU, bird, elephant, horse, line, man, put, ringed, shape, soft, span
from .insides import owl, rabbit
from .murals import cloud, fish, tall, waves
from .outsides import bed, ghost, gull, star
from .premises import lamp, rungs
from .storeys import box, chair, sitting
from .talltales import bottle, crab, spear
from .whereabouts import cat, cow, hen, mouse, pig


def house(x, y, w, h, roof=60, door=True):
    """A small house with its door and two windows."""
    s = box(x - w / 2, y, x + w / 2, y + h, 5) + shape((x - w / 2 - 12, y + h), (x, y + h + roof), (x + w / 2 + 12, y + h), w=5)
    s += box(x - w * .38, y + h * .55, x - w * .12, y + h * .84, 3.6) + box(x + w * .12, y + h * .55, x + w * .38, y + h * .84, 3.6)
    return s + (box(x - 11, y, x + 11, y + min(42, h * .45), 4) if door else [])


def arm(points, w0=46, w1=8, cups=9):
    """A tentacle along a curve: two edges closing to a point, and the suckers between."""
    p = soft(*points, n=5)[0][0]; t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.column_stack([-t[:, 1], t[:, 0]]); w = np.linspace(w0, w1, len(p))[:, None]
    i = np.linspace(2, len(p) - 4, cups).astype(int)
    return [(np.concatenate([p + n * w, (p - n * w)[::-1]]), False, 6.0)] + many(ringed(*(p[k] - n[k] * w[k] * .45), w[k, 0] * .30, 3.6, 7) for k in i)


def krakenattack():
    """Something has got hold of the ship. It would like to know whether anybody has any more ships."""
    h = span(4) / 2; s = []
    # the beast: its head below the water, looking up
    s += soft((-190, -420), (-250, -600), (-200, -790), (0, -880), (200, -790), (250, -600), (190, -420), w=9) + soft((-190, -420), (-120, -360), (0, -340), (120, -360), (190, -420), w=8)
    for q in (-1, 1): s += ringed(q * 110, -500, 58, 7, 18) + ringed(q * 104, -486, 24, 7, 11) + soft((q * 40, -430), (q * 110, -424), (q * 180, -464), w=6)
    s += many(soft((-70 + 14 * i, -640 - 40 * i), (0, -664 - 42 * i), (70 - 14 * i, -640 - 40 * i), w=4.4) for i in range(4)) + many(ringed(x, y, r, 4, 8) for x, y, r in ((-160, -620, 18), (160, -640, 22), (-130, -720, 14), (120, -740, 16), (190, -560, 12)))
    # the arms: up round the ship, and out to both sides
    s += arm([(-150, -380), (-330, -200), (-420, 80), (-300, 330), (-180, 420), (-110, 330), (-170, 270)], 50, 9, 13) + arm([(150, -380), (350, -220), (430, 60), (340, 380), (210, 560), (110, 500), (150, 420)], 50, 9, 14)
    s += arm([(-190, -420), (-420, -460), (-640, -300), (-720, 0), (-650, 200), (-560, 170), (-590, 90)], 44, 8, 12) + arm([(190, -420), (440, -480), (670, -320), (760, -40), (720, 200), (610, 230), (620, 140)], 44, 8, 12)
    s += arm([(-160, -780), (-380, -800), (-560, -660), (-700, -700), (-780, -620)], 38, 7, 9) + arm([(160, -780), (380, -820), (560, -700), (700, -740), (770, -650)], 38, 7, 9)
    # the ship, going down by the bow
    S = soft((-250, 60), (-230, -60), (-170, -120), (130, -120), (220, -40), (280, 90), w=8) + line((-250, 60), (280, 90), w=7) + many(line((-240 + 6 * i, 60 - 50 * i), (262 - 16 * i, 80 - 46 * i), w=3.8) for i in (1, 2, 3)) + many(box(x, 6, x + 34, 36, 4.4) for x in (-180, -100, -20, 60, 140)) + shape((-250, 60), (-260, 150), (-150, 150), (-140, 66), w=6) + many(box(-240 + 34 * i, 90, -220 + 34 * i, 120, 3.6) for i in range(3)) + line((280, 90), (400, 170), w=7)
    for x, t, a in ((-120, 640, 100), (40, 740, 116), (180, 560, 80)):
        S += line((x, 70), (x, t), w=8) + many(line((x - a * v, yy), (x + a * v, yy), w=5) for yy, v in ((t - 50, 0.7), (t - 230, 1.0), (t - 400, 1.0))) + soft((x - a * .7, t - 50), (x - a * .5, t - 140), (x - a, t - 230), w=5) + soft((x + a * .7, t - 50), (x + a * .9, t - 140), (x + a, t - 230), w=5) + soft((x - a, t - 230), (x - a * .8, t - 310), (x - a, t - 390), w=5) + soft((x + a, t - 230), (x + a * 1.2, t - 310), (x + a, t - 390), w=5) + shape((x, t), (x + 60, t - 14), (x, t - 30), w=4)
    S += box(26, 560, 54, 590, 4) + put(man(0.0, UP), 40, 590, 0.7) + folk(74, 0.8, (-60, 0.7, UP), (10, 0.0, UP, None, True), (110, 0.9, UP), (230, 0.4, HAUL)) + spear(100, 74, 60)
    s += put(S, 0, 40, 0.98, turn=-0.13)
    # the sea it is coming out of, the boat that got away, and the ones who fell in
    s += waves(-h, h, -170, 26, 7, 7) + waves(-h, h, -214, 18, 9, 4.6, late=0.8) + soft((-880, -130), (-860, -164), (-740, -160), (-710, -120), w=6) + line((-890, -128), (-700, -118), w=5) + folk(-140, 0.7, (-840, 0.0, HAUL), (-790, 0.0, HAUL), (-745, 0.0, UP, "tall")) + many(line((x, -124), (x - 40, -190), w=4) for x in (-820, -770)) + many(ringed(x, -140, 10, 4, 8) + line((x - 6, -150), (x - 26, -112), w=4) + line((x + 6, -150), (x + 28, -110), w=4) for x in (500, 590)) + put(barrel(0, 0), 850, -186, 0.9)
    # the weather, and the fish, who are used to it
    s += many(cloud(x, y, k) for x, y, k in ((-760, 640, 2.2), (-440, 790, 1.8), (460, 790, 2.0), (780, 660, 2.0), (-120, 860, 1.3))) + many(line((x, y), (x - 40, y - 90), (x + 14, y - 100), (x - 40, y - 230), w=6) for x, y in ((-780, 630), (-540, 780), (560, 780), (800, 640))) + many(line((x, y), (x - 14, y - 50), w=3.4) for x, y in ((-860, 500), (-680, 440), (-620, 560), (-880, 340), (690, 460), (880, 520), (860, 380), (640, 600), (-500, 560), (500, 620))) + many(gull(x, y, k) for x, y, k in ((-620, 380, 0.9), (640, 340, 1.0)))
    s += many(put(fish(1), x, y, k, flip=f) for x, y, k, f in ((-840, -420, 1.3, True), (-560, -540, 1.0, True), (560, -580, 1.1, False), (870, -480, 1.3, False), (-860, -860, 1.2, False), (420, -900, 1.0, True))) + line((-h, -940), (h, -940), w=6) + many(soft((x, -940), (x - 16, -890), (x + 10, -850), (x - 6, -810), w=4.6) for x in (-900, -500, -440, 500, 900, 860)) + put(crab(), -640, -938, 1.0) + bottle(640, -936, 44, 90)
    return tall(s, 4)


def pawn(k=1.0): return put(ringed(0, 128, 24, 6, 13) + line((-22, 100), (22, 100), w=6) + soft((-14, 98), (-16, 60), (-34, 26), w=6) + soft((14, 98), (16, 60), (34, 26), w=6) + box(-44, 0, 44, 24, 6), 0, 0, k)
def rook(k=1.0): return put(shape((-46, 170), (-46, 230), (-26, 230), (-26, 212), (-10, 212), (-10, 230), (10, 230), (10, 212), (26, 212), (26, 230), (46, 230), (46, 170), w=6) + line((-34, 170), (-38, 34), w=6) + line((34, 170), (38, 34), w=6) + many(line((-36, y), (36, y), w=3.6) for y in (70, 104, 138)) + box(-54, 0, 54, 32, 6), 0, 0, k)
def bishop(k=1.0): return put(soft((-26, 180), (-34, 214), (0, 270), (34, 214), (26, 180), closed=True, w=6) + ringed(0, 280, 9, 5, 8) + line((6, 252), (-8, 214), w=5) + line((-34, 174), (34, 174), w=6) + soft((-18, 170), (-18, 100), (-40, 32), w=6) + soft((18, 170), (18, 100), (40, 32), w=6) + box(-52, 0, 52, 30, 6), 0, 0, k)
def knight(k=1.0): return put(soft((-36, 34), (-44, 110), (-34, 190), (10, 236), (30, 226), w=7) + line((4, 234), (0, 262), (22, 236), w=5) + soft((30, 226), (60, 196), (82, 160), (72, 142), (48, 150), (28, 156), (34, 110), (42, 34), w=7) + ringed(36, 198, 5, 4, 7) + many(line((-40 + 8 * i, 120 + 28 * i), (-62 + 10 * i, 130 + 30 * i), w=5) for i in range(4)) + box(-54, 0, 54, 32, 6), 0, 0, k)
def queen(k=1.0): return put(shape((-40, 250), (-52, 320), (-28, 284), (-18, 334), (0, 286), (18, 334), (28, 284), (52, 320), (40, 250), w=6) + many(ringed(x, y, 7, 4, 7) for x, y in ((-52, 328), (-18, 342), (18, 342), (52, 328))) + line((-40, 238), (40, 238), w=6) + soft((-24, 236), (-20, 130), (-48, 34), w=6) + soft((24, 236), (20, 130), (48, 34), w=6) + line((-30, 200), (30, 200), w=5) + box(-60, 0, 60, 34, 6), 0, 0, k)
def king(k=1.0): return put(shape((-34, 262), (-46, 320), (0, 336), (46, 320), (34, 262), w=6) + line((0, 336), (0, 396), w=7) + line((-22, 372), (22, 372), w=7) + line((-42, 250), (42, 250), w=6) + soft((-26, 248), (-22, 140), (-50, 36), w=6) + soft((26, 248), (22, 140), (50, 36), w=6) + line((-32, 212), (32, 212), w=5) + box(-62, 0, 62, 36, 6), 0, 0, k)


def chesswar():
    """The one thing that everybody agrees on is that the king should stay at the back."""
    h = span(4) / 2; s = []
    # the board, going back
    top, low = -120, -760; s += line((-h, top), (h, top), w=6) + line((-h, low), (h, low), w=8)
    ys = [low, -600, -460, -340, -230, top]; s += many(line((-h, y), (h, y), w=5) for y in ys[1:-1]) + many(line((x * 1.0, low), (x * 0.62, top), w=5) for x in np.linspace(-h, h, 9)) + many(line((q * h, y), (q * (h * 0.62 + 40), top), w=4) for q in (-1, 1) for y in (-470,))
    for j, (a, b) in enumerate(zip(ys, ys[1:])):                         # every other square is ruled across
        f = lambda y: 1.0 - 0.38 * (y - low) / (top - low)
        for i in range(8):
            if (i + j) % 2 == 0:
                x0, x1 = -h + 2 * h * i / 8, -h + 2 * h * (i + 1) / 8; s += many(line((x0 * f(y), y), (x1 * f(y), y), w=3) for y in np.linspace(a, b, 5)[1:-1])
    # the front: two horses on their hind legs, and the pawns already at it
    s += put(knight(1.75), -260, -540, 1.0, turn=0.22) + put(knight(1.75), 270, -540, 1.0, flip=True, turn=-0.22) + many(ringed(x, y, 9, 4, 7) for x, y in ((-30, -130), (20, -70), (0, -190))) + rays(0, -120, 46, 110, 9, 5, 0.3)
    s += put(pawn(1.15), -560, -700) + put(pawn(1.15), -690, -640) + put(pawn(1.15), 560, -700) + put(pawn(1.15), 700, -640) + put(pawn(1.15), -90, -700, 1.0, turn=1.35) + put(pawn(1.1), 110, -650, turn=-0.3)
    s += many(spear(x, y, 190) for x, y in ((-515, -690), (-645, -630), (515, -690), (655, -630)))
    s += put(rook(1.45), -800, -560) + put(rook(1.45), 800, -560) + put(bishop(1.4), -560, -430) + put(bishop(1.4), 560, -430) + put(queen(1.5), -440, -230) + put(queen(1.5), 440, -230) + put(king(1.6), -720, -120) + put(king(1.6), 720, -120)
    s += many(folk(y, 0.62, (q * 800 - 14, 0.4, OUT, "helm", q > 0), (q * 800 + 24, 0.0, UP, "helm", q > 0)) for q in (-1, 1) for y in (-226,)) + line((-440, 280), (-440, 420), w=5) + shape((-440, 420), (-330, 394), (-440, 360), w=5) + line((440, 280), (440, 420), w=5) + shape((440, 420), (330, 394), (440, 360), w=5)
    # above it, the two who are playing, and their hands
    for q in (-1, 1):
        f = lambda *p: [(q * x, y) for x, y in p]; s += soft(*f((960, 860), (760, 800), (520, 700), (330, 560)), w=9) + soft(*f((960, 640), (800, 600), (620, 520), (440, 440)), w=9) + many(soft(*f((330 - 6 * i, 560 - 36 * i), (250 - 10 * i, 520 - 40 * i), (210 + 6 * i, 450 - 26 * i), (240 + 6 * i, 430 - 22 * i), (300 + 14 * i, 480 - 34 * i)), w=6) for i in range(3)) + soft(*f((440, 440), (350, 380), (290, 390), (280, 420)), w=7) + line(*f((700, 780), (790, 590)), w=7) + line(*f((730, 792), (816, 604)), w=4) + ringed(q * 770, 700, 9, 4, 7)
    s += put(pawn(1.1), 0, 250) + put(ringed(0, 0, 96, 8, 24) + ringed(0, 0, 82, 4, 22) + rays(0, 0, 66, 78, 12, 4) + line((0, 0), (0, 56), w=6) + line((0, 0), (36, -20), w=6), 0, 720) + box(-30, 822, 30, 850, 5) + line((-h, 910), (h, 910), w=6)
    # under the board, the ones who have been taken
    s += many(line((x, low), (x, low - 34), w=6) for x in np.linspace(-h, h, 17)) + line((-h, low - 34), (h, low - 34), w=6) + many(put(p, x, -936, k, turn=t) for p, x, k, t in ((pawn(), -860, 0.8, 0.0), (rook(), -640, 0.62, 0.0), (pawn(), -500, 0.8, 0.0), (bishop(), -150, 0.52, 0.0), (pawn(), 60, 0.8, 0.0), (pawn(), 160, 0.8, 0.0), (knight(), 420, 0.58, 0.0), (pawn(), 700, 0.8, 0.0))) + put(cat(), -330, -936, 1.1) + put(mouse(), 280, -936, 1.0) + line((-h, -940), (h, -940), w=6) + many(put(chair(), x, -938, 1.0, flip=x > 0) for x in (-760, 830))
    return tall(s, 4)


def catasleep():
    """It lay down on Tuesday. They have moved the bus stop."""
    h = span(4) / 2; s = []
    # the cat, curled up on the hill
    s += soft((-560, -260), (-700, -80), (-660, 180), (-430, 360), (-80, 420), (260, 380), (420, 280), w=10) + soft((420, 280), (450, 330), (500, 420), (560, 330), (640, 320), (740, 330), (800, 420), (830, 300), (860, 150), (800, 10), (660, -50), (500, -20), (420, 90), (420, 200), w=10)
    s += soft((800, 10), (840, -120), (760, -240), (520, -300), (100, -320), (-300, -310), (-560, -260), w=10) + soft((-560, -260), (-380, -200), (0, -190), (300, -230), (430, -160), (400, -90), (300, -110), w=9) + soft((560, -40), (430, -60), (330, -130), (400, -210), (560, -190), (700, -130), w=8)
    s += soft((505, 180), (550, 150), (595, 178), w=7) + soft((690, 178), (735, 150), (780, 180), w=7) + shape((626, 118), (662, 118), (644, 96), w=6) + soft((644, 96), (620, 66), (590, 78), w=6) + soft((644, 96), (668, 66), (700, 78), w=6) + many(line((x, y), (x + q * 150, y + d), w=3.6) for x, q in ((590, -1), (700, 1)) for y, d in ((100, 20), (88, -4), (76, -28))) + line((478, 316), (508, 384), (540, 322), w=5) + line((760, 326), (792, 386), (806, 316), w=5)
    s += many(soft((-600 + 130 * i, 220 + 60 * math.sin(0.55 * i + 0.4)), (-560 + 130 * i, 150 + 70 * math.sin(0.55 * i + 0.4)), (-580 + 130 * i, 60 + 80 * math.sin(0.55 * i + 0.4)), w=6) for i in range(7)) + many(soft((590 + 40 * i, 316 - 4 * abs(i - 1)), (594 + 38 * i, 280), (600 + 36 * i, 250), w=6) for i in range(3)) + soft((-330, -60), (-220, 80), (-40, 90), (80, -20), (90, -170), w=7) + many(line((x, -96 - 4 * i), (x - 24, -90 - 4 * i), w=5) for i, x in enumerate((352, 344)))
    s += many(put(line((-26, 30), (26, 30), (-26, -30), (26, -30), w=7), x, y, k, turn=0.15) for x, y, k in ((880, 470, 0.8), (800, 580, 1.1), (680, 710, 1.5), (520, 850, 1.9)))
    # everybody who lives on it now
    s += rungs(-690, -420, 60, 34, 28) + put(man(0.0, UP), -676, -180, 0.8) + folk(420, 0.72, (-170, 0.2, UP), (-60, 0.0, HAUL), (30, 0.6, OUT, None, True)) + shape((-350, 385), (-270, 500), (-190, 408), w=5) + line((-270, 500), (-270, 408), w=4) + line((-270, 500), (-270, 556), w=4) + shape((-270, 556), (-210, 542), (-270, 526), w=4) + tree(170, 392, 0.7) + put(hen(), 100, 408, 0.7) + folk(330, 0.6, (650, 0.0, UP), (690, 0.0, ((14, 40), (26, 30)))) + soft((-40, 460), (40, 520), (110, 600), w=3.4) + shape((110, 600), (150, 680), (190, 600), (150, 560), w=5) + line((150, 680), (150, 560), w=3.6)
    # the town it is lying on: the houses that were in the way
    g = -480; s += line((-h, g), (h, g), w=7) + many(house(x, g, w, t, r) for x, w, t, r in ((-880, 100, 110, 60), (-560, 110, 100, 54), (-430, 90, 70, 40), (-300, 110, 90, 40), (-60, 100, 80, 36), (190, 110, 80, 40), (330, 90, 70, 40), (880, 110, 170, 70), (760, 90, 120, 50))) + box(520, g, 600, g + 170, 6) + shape((510, g + 170), (560, g + 240), (610, g + 170), w=5) + ringed(560, g + 126, 24, 5, 12) + line((560, g + 126), (560, g + 142), w=4) + line((560, g + 126), (572, g + 120), w=4) + many(line((x, g), (x + 6, g + 150), w=6) for x in (-180, 60, 440)) + put(lorry(), -720, g + 2, 0.6) + folk(g + 3, 0.72, (-240, 0.4, UP), (-120, 0.2, UP, "tall", True), (260, 0.0, UP), (660, 0.7, OUT, None, True)) + put(dog(), 700, g + 2, 0.6, flip=True)
    # under the street: the pipes, an underground train, and the mice, who hold meetings
    s += line((-h, -540), (h, -540), w=5) + soft((-h, -580), (-500, -580), (-460, -620), (100, -620), (140, -580), (h, -580), w=5) + many(line((x, -540), (x, -580), w=4) for x in (-800, -620, 300, 760))
    s += box(-880, -780, 80, -650, 6) + many(panes(x, -736, x + 90, -676, 2, 1, 4.4) + put(man(0.0, OUT), x + 26, -774, 0.9) for x in (-850, -690, -400, -240, -90)) + box(-560, -776, -440, -670, 5) + line((-500, -776), (-500, -670), w=4) + many(ringed(x, -796, 16, 5, 9) for x in (-800, -720, -300, -220, 0)) + line((-h, -814), (150, -814), w=6) + soft((150, -814), (170, -700), (150, -640), w=6)
    s += soft((210, -640), (540, -610), (900, -640), (930, -760), (880, -840), (240, -840), (190, -740), closed=True, w=6) + many(put(mouse(), x, -826, 1.3, flip=f) for x, f in ((270, False), (350, False), (430, False), (700, True), (790, True), (870, True))) + table(570, -836, 100, 40) + put(mouse(), 566, -794, 1.5) + box(500, -740, 640, -664, 4.6) + put(cat(0.5), 570, -736, 1.0) + line((520, -724), (620, -680), w=5) + lamp(400, -622, 40) + lamp(760, -624, 40)
    s += line((-h, -900), (h, -900), w=5) + many(soft((x, -900), (x + 10, -930), (x - 6, -950), w=4.4) for x in np.linspace(-900, 900, 13))
    # sky
    s += sunny(-760, 700, 74) + cloud(-420, 760, 1.6) + cloud(120, 860, 1.4) + cloud(-840, 480, 1.0) + many(gull(x, y, k) for x, y, k in ((-560, 600, 1.2), (-90, 700, 1.1), (330, 640, 1.2), (340, 760, 0.8)))
    return tall(s, 4)


def dragonsiege():
    """He had only asked them to turn the music down."""
    h = span(4) / 2; g = -520; s = []
    # the dragon: along the top and down the right, with its fire going left
    s += soft((250, 520), (420, 560), (560, 480), (620, 300), (700, 120), (860, 40), (940, 120), w=9) + soft((250, 440), (380, 460), (470, 390), (500, 220), (520, -40), (640, -200), (820, -240), (930, -180), w=9)
    s += line((250, 520), (190, 580), (60, 560), (-20, 520), (60, 500), (130, 480), w=8) + line((130, 480), (40, 440), (10, 410), (120, 400), (250, 440), w=8) + ringed(160, 528, 13, 5, 9) + line((190, 580), (260, 650), (230, 560), w=6) + line((150, 574), (190, 650), (190, 580), w=6) + many(line((40 + 26 * i, 500 - 4 * i), (46 + 26 * i, 474 - 2 * i), (58 + 26 * i, 492 - 4 * i), w=4) for i in range(4)) + ringed(12, 530, 6, 4, 6)
    s += many(shape(a, b, c, w=5) for a, b, c in (((330, 546), (366, 620), (400, 560)), ((450, 552), (510, 610), (530, 510)), ((570, 460), (650, 480), (600, 380)), ((630, 270), (720, 260), (680, 160)), ((740, 90), (810, 130), (820, 50)))) + many(soft((400 + 14 * i, 446 - 60 * i), (470 + 14 * i, 420 - 60 * i), (540 + 22 * i, 440 - 66 * i), w=4) for i in range(8))
    s += soft((480, 300), (560, 620), (780, 860), (930, 900), w=8) + line((930, 900), (900, 700), (820, 740), (800, 560), (720, 600), (690, 440), (620, 470), w=7) + many(line((930, 900), p, w=4.4) for p in ((820, 740), (720, 600), (620, 470))) + soft((470, 400), (340, 700), (330, 880), w=8) + line((330, 880), (440, 800), (460, 660), (530, 640), w=6) + line((330, 880), (460, 660), w=4)
    s += soft((560, -120), (470, -200), (420, -150), w=7) + many(line((424, -154), (396 - 6 * i, -140 - 26 * i), w=5) for i in range(3)) + soft((720, -220), (680, -330), (620, -330), w=7) + many(line((626, -330), (590 + 4 * i, -346 - 14 * i), w=5) for i in range(3))
    s += many(soft((0 - 10 * i, 470 - 6 * i), (-150, 520 - 60 * i), (-300, 470 - 70 * i), (-420, 520 - 90 * i), (-520 - 10 * i, 440 - 90 * i), w=6.5) for i in range(5)) + many(soft((-520 + 40 * i, 440 - 80 * i), (-570 + 30 * i, 500 - 80 * i), (-550 + 40 * i, 420 - 84 * i), w=5) for i in range(5))
    # the castle, on the left and across
    for x, w, t in ((-820, 80, 420), (-560, 70, 180), (-330, 60, 40), (-60, 70, 160), (220, 60, -20)):
        s += line((x - w, g), (x - w, t), w=7) + line((x + w, g), (x + w, t), w=7) + shape(*[(x - w - 14 + (2 * w + 28) * i / 7, t + (44 if (i // 1) % 2 == 0 else 20) if 0 < i < 7 else t + 44) for i in range(8)], (x + w + 14, t), (x - w - 14, t), w=6) + many(box(x - 13, y, x + 13, y + 54, 4.4) for y in np.arange(g + 150, t - 70, 150)) + many(line((x - w, y), (x - w + 34, y), w=3.4) + line((x + w - 30, y - 40), (x + w, y - 40), w=3.4) for y in np.arange(g + 90, t, 120))
    for a, b, t in ((-740, -630, 40), (-490, -390, -120), (-270, -130, -80), (10, 160, -160)): s += line((a, t), (b, t), w=6) + many(box(x, t, x + 20, t + 22, 4) for x in np.arange(a + 8, b - 18, 38)) + many(line((a, y), (b, y), w=3.4) for y in np.arange(g + 80, t - 20, 110))
    s += soft((-250, g), (-250, g + 130), (-200, g + 180), (-150, g + 130), (-150, g), w=7) + many(line((x, g), (x, g + 160), w=4) for x in (-225, -200, -175)) + many(line((-250, y), (-150, y), w=4) for y in (g + 50, g + 100)) + line((-820, 464), (-820, 600), w=5) + shape((-820, 600), (-910, 570), (-820, 540), w=5) + line((-60, 204), (-60, 320), w=5) + shape((-60, 320), (20, 300), (-60, 270), w=5)
    s += folk(464, 0.8, (-870, 0.0, UP, "helm"), (-770, 0.0, OUT, "helm")) + folk(224, 0.8, (-580, 0.8, UP, None, True)) + many(soft((x, y), (x - 24, y + 50), (x + 4, y + 90), (x + 26, y + 46), closed=True, w=5) for x, y in ((-540, 226), (-690, 66), (-440, -96))) + folk(204, 0.8, (-90, 0.0, OUT, "helm"), (-30, 0.0, UP, "helm")) + folk(-56, 0.72, (-240, 0.0, OUT, "helm"), (-180, 0.6, OUT, "helm")) + folk(24, 0.8, (210, 0.0, OUT, "helm"), (250, 0.0, UP, "helm")) + many(line((x, y), (x + 80, y + 60), w=4) + line((x + 80, y + 60), (x + 62, y + 58), w=4) + line((x + 80, y + 60), (x + 74, y + 42), w=4) for x, y in ((290, 60), (330, 180), (40, 260)))
    # the moat, and somebody on a horse who has come to help
    s += line((-h, g), (h, g), w=7) + put(horse(2), 560, g + 6, 1.1, flip=True) + put(man(0.0, UP, "helm"), 560, g + 74, 0.9, flip=True) + line((640, g + 150), (420, g + 60), w=5) + put(man(0.4, HAUL), 760, g + 3, 1.0, flip=True) + put(pig(), 860, g + 6, 0.9) + waves(-h, h, -600, 12, 12, 6) + waves(-h, h, -640, 9, 15, 4.4, late=0.7) + many(put(fish(k % 2), x, y, 1.2, flip=k % 2 == 1) for k, (x, y) in enumerate(((-760, -720), (-420, -700), (-60, -730), (300, -700), (700, -720)))) + many(soft((x - 60, -640), (x - 20, -616), (x + 40, -616), (x + 80, -636), w=5) + ringed(x + 30, -604, 7, 4, 7) for x in (-620, 480))
    # under the castle: what it is sitting on, which is what the dragon is really about
    s += line((-h, -780), (h, -780), w=6) + many(ringed(x, y, 15, 4.4, 8) for k in range(5) for x, y in [(-520 + 32 * i + 16 * k, -912 + 26 * k) for i in range(18 - k * 2 - (k > 2))][:: 2 if k < 4 else 3]) + box(-800, -924, -640, -850, 6) + soft((-800, -850), (-790, -800), (-650, -800), (-640, -850), w=6) + box(-734, -876, -706, -846, 4) + shape((300, -924), (300, -880), (330, -850), (390, -850), (420, -880), (420, -924), w=5) + shape((560, -920), (540, -840), (570, -866), (590, -830), (610, -866), (640, -840), (620, -920), w=5) + spear(760, -924, 100) + spear(810, -924, 80) + line((-h, -928), (h, -928), w=6) + put(mouse(), 480, -924, 1.0)
    return tall(s, 4)


def comicpage():
    """Page nineteen. It all gets sorted out on page twenty, and somebody has torn that out."""
    h = span(4) / 2; W = h - 26; s = []
    F = lambda x0, y0, x1, y1: box(x0, y0, x1, y1, 9)
    hero = lambda k=1.0: put(ringed(0, 150, 20, 6, 12) + soft((-18, 158), (0, 178), (20, 158), w=5) + shape((-40, 124), (40, 124), (24, 60), (-24, 60), w=6) + shape((-14, 112), (14, 112), (0, 86), w=5) + soft((-36, 122), (-90, 70), (-110, -10), (-60, 6), (-30, 60), w=5) + line((-24, 60), (24, 60), w=8) + line((-14, 58), (-26, 0), (-44, 0), w=8) + line((14, 58), (26, 0), (44, 0), w=8), 0, 0, k)
    say = lambda x, y, a, b, tx, ty: ringed(x, y, a, 5.4, 22, b / a) + line((x - 14, y - b * .9), (tx, ty), (x + 16, y - b * .9), w=5)
    # one: a city at night, and a light in the sky
    s += F(-W, 480, -40, 910) + many(box(x, 480, x + w, 480 + t, 5) + many(box(x + 12 + 26 * i, 500 + 44 * j, x + 24 + 26 * i, 520 + 44 * j, 3.2) for i in range(int((w - 14) // 26)) for j in range(int((t - 30) // 44)) if (i * 3 + j * 5) % 4) for x, w, t in ((-880, 90, 190), (-780, 70, 290), (-480, 90, 150), (-380, 80, 260), (-160, 90, 170))) + line((-600, 480), (-440, 800), w=5) + line((-560, 480), (-280, 740), w=5) + ringed(-360, 800, 80, 7, 20) + star(-360, 800, 46) + ringed(-840, 850, 30, 5, 14) + many(cloud(x, y, k) for x, y, k in ((-700, 850, 0.7), (-140, 860, 0.7)))
    # two: the telephone
    s += F(20, 480, W, 910) + put(soft((-120, 70), (-150, 120), (-90, 130), (-70, 96), (70, 96), (90, 130), (150, 120), (120, 70), closed=True, w=8) + shape((-60, 60), (60, 60), (110, -60), (-110, -60), w=8) + ringed(0, -6, 40, 6, 16) + many(ringed(26 * math.cos(a), -6 + 26 * math.sin(a), 6, 3.6, 6) for a in np.arange(8) * TAU / 8), 300, 620, 1.25) + many(line((300 + 180 * math.cos(a), 660 + 130 * math.sin(a)), (300 + 230 * math.cos(a), 660 + 170 * math.sin(a)), (300 + 214 * math.cos(a + .1), 660 + 176 * math.sin(a + .1)), (300 + 270 * math.cos(a + .06), 660 + 214 * math.sin(a + .06)), w=6) for a in (0.5, 1.1, 2.0, 2.6)) + put(man(0.0, UP), 640, 484, 2.6, flip=True) + table(300, 480, 360, 58) + say(740, 820, 110, 60, 670, 700) + many(line((680, 836 - 24 * i), (800 - 30 * (i == 2), 836 - 24 * i), w=4) for i in range(3))
    # three, right across: the punch
    s += F(-W, -120, W, 420); a = np.arange(28) * TAU / 28; s += shape(*[(60 + (300 if i % 2 else 200) * math.cos(t) * 1.25, 160 + (300 if i % 2 else 200) * .78 * math.sin(t)) for i, t in enumerate(a)], w=8)
    s += put(hero(1.75), -520, -80, 1.0, turn=-0.25) + soft((-450, 130), (-280, 180), (-150, 170), w=9) + soft((-470, 80), (-300, 120), (-150, 110), w=9) + box(-150, 100, -40, 184, 8) + many(line((-60, y), (-40, y), w=5) for y in (120, 142, 164))
    r = shape((250, 60), (420, 60), (420, 230), (250, 230), w=8) + ringed(300, 170, 20, 6, 10) + ringed(372, 170, 20, 6, 10) + many(line((276 + 20 * i, 80), (276 + 20 * i, 116), w=4.4) for i in range(7)) + line((276, 98), (396, 98), w=4.4) + line((335, 230), (335, 290), w=6) + ringed(335, 302, 13, 5, 8) + box(290, -80, 420, 40, 7) + line((420, 10), (560, 60), (620, 170), w=9) + line((290, 10), (220, -60), w=9)
    s += put(r, 90, 10, 1.0, turn=0.0) + many(cog(x, y, q, 8, t) for x, y, q, t in ((690, 330, 34, 0.0), (780, 230, 24, 0.3), (640, 380, 18, 0.2))) + many(line((x, y), (x - 150, y + 6), w=4.4) for x, y in ((-640, 300), (-660, 220), (-690, 140), (-700, 40), (-660, -40))) + rays(60, 160, 60, 150, 10, 6, 0.2) + star(60, 160, 60) + many(line((760 + 40 * i, 60 - 50 * i), (800 + 30 * i, 40 - 40 * i), w=6) for i in range(3))
    # four, five and six
    s += F(-W, -520, -330, -170) + ringed(-610, -330, 120, 8, 24, 1.15) + many(ringed(x, -300, 26, 6, 12) + ringed(x + 5, -300, 9, 5, 7) for x in (-660, -560)) + soft((-700, -250), (-650, -232), (-620, -262), w=6) + soft((-600, -262), (-560, -232), (-510, -250), w=6) + ringed(-610, -410, 26, 6, 11, 1.3) + soft((-730, -300), (-750, -180), w=5) + many(soft((-730 + 24 * i, -250 + 5 * i), (-740 + 24 * i, -200), (-720 + 26 * i, -176), w=5) for i in range(1, 9)) + many(soft((x, y), (x - 10, y - 24), (x, y - 36), (x + 10, y - 24), closed=True, w=4) for x, y in ((-460, -220), (-430, -300), (-780, -240)))
    s += F(-280, -520, 280, -170) + put(ringed(0, 0, 90, 8, 24) + ringed(0, 0, 74, 4, 20) + rays(0, 0, 58, 70, 12, 5) + line((0, 0), (0, 54), w=7) + line((0, 0), (-12, 46), w=6), 90, -330) + many(box(-250 + 40 * i, -470, -214 + 40 * i, -250, 6) for i in range(4)) + line((-256, -300), (-88, -300), w=5) + line((-256, -420), (-88, -420), w=5) + soft((-170, -250), (-160, -190), (30, -200), (60, -250), w=6) + many(line((190, y), (230, y + 10), w=5) for y in (-260, -330, -400)) + many(line((x, -470), (x, -500), w=4) for x in (-230, -110))
    s += F(330, -520, W, -170) + soft((340, -440), (520, -330), (700, -300), (850, -200), w=5) + many(line((360 + 60 * i, -520), (420 + 70 * i, -430 + 20 * i), w=4) for i in range(5)) + put(hero(1.05), 640, -430, 1.0, turn=-1.05) + many(line((420, y), (520, y + 30), w=5) for y in (-400, -370, -340)) + say(800, -470, 70, 34, 740, -400)
    # seven, right across the bottom: everybody pleased, except one
    s += F(-W, -920, W, -570) + line((-W, -880), (W, -880), w=5) + put(hero(1.5), 0, -878) + folk(-878, 1.7, (-420, 0.0, UP), (-300, 0.0, UP, "tall"), (-190, 0.2, UP), (210, 0.0, UP, None, True), (320, 0.0, UP, "cone", True)) + put(r, 330, -830, 0.42, turn=-0.5) + put(dog(), 560, -878, 1.0, flip=True) + soft((-840, -878), (-850, -760), (-790, -690), (-730, -760), (-740, -878), w=7) + ringed(-790, -720, 34, 6, 12) + line((-812, -712), (-796, -720), w=5) + line((-768, -712), (-784, -720), w=5) + soft((-806, -742), (-790, -734), (-774, -742), w=5) + many(line((-690 + 20 * i, -880), (-690 + 20 * i, -600), w=5) for i in range(1)) + say(-620, -640, 120, 44, -740, -700) + many(line((-690, y), (-560, y), w=4) for y in (-628, -650)) + say(150, -620, 0.1, 0.1, 150, -620) * 0 + many(star(x, y, 20) for x, y in ((-120, -630), (110, -610), (640, -640), (780, -700))) + box(700, -870, 860, -800, 5) + many(line((716, y), (844, y), w=4) for y in (-820, -848))
    return tall(s, 4)


def houseofcards():
    """Nobody is to open the window. Nobody is to open the door. Nobody is to say that it is going well."""
    h = span(4) / 2; g = -560; s = []; a, H = 128, 190
    pip = {"d": lambda k: shape((0, -26 * k), (18 * k, 0), (0, 26 * k), (-18 * k, 0), w=5), "h": lambda k: soft((0, -24 * k), (24 * k, 6 * k), (14 * k, 24 * k), (0, 10 * k), (-14 * k, 24 * k), (-24 * k, 6 * k), closed=True, w=5),
           "s": lambda k: soft((0, 26 * k), (22 * k, 0), (12 * k, -14 * k), (0, -4 * k), (-12 * k, -14 * k), (-22 * k, 0), closed=True, w=5) + line((0, -4 * k), (0, -26 * k), w=5), "c": lambda k: ringed(0, 12 * k, 10 * k, 5, 8) + ringed(-12 * k, -6 * k, 10 * k, 5, 8) + ringed(12 * k, -6 * k, 10 * k, 5, 8) + line((0, 2 * k), (0, -26 * k), w=5)}
    n = 6
    for j in range(n):                                                   # the storeys: pairs of cards leaning, and one laid flat between
        y = g + j * (H + 12); m = n - j; x0 = -a * m
        for i in range(m):
            c = x0 + 2 * a * i + a; s += many(line((c - q * (a - 14), y), (c - q * 6, y + H), w=8) + line((c - q * (a - 28), y), (c - q * 14, y + H - 14), w=3.6) for q in (-1, 1)) + many(put(pip["dhsc"[(i + j) % 4]](0.62), c - q * (a * .58), y + H * .42, 1.0, turn=0.0) for q in (-1, 1))
            if i < m - 1: s += many(put(pip["cdhs"[(i + 2 * j) % 4]](0.9), c + a, y + H - 60, 1.0) for _ in (0,))
        if m > 1: s += box(x0 + a - 34, y + H, -x0 - a + 34, y + H + 11, 5)
    t = g + n * (H + 12); s += line((-24, t - 10), (-30, t + 100), (40, t + 104), (46, t - 6), w=6) + put(pip["h"](0.9), 8, t + 48)
    # people in it, because of course there are
    row = lambda j: g + j * (H + 12)
    s += folk(row(0) + 2, 1.0, (-640, 0.2, OUT), (-128, 0.0, UP), (380, 0.4, OUT, "tall", True)) + put(sitting(), -384, row(1) + 2, 0.95) + table(-316, row(1) + 2, 60, 40) + folk(row(1) + 2, 1.0, (256, 0.0, UP, "cone")) + folk(row(2) + 2, 1.0, (-256, 0.0, HAUL)) + put(cat(), 260, row(2) + 2, 0.7) + folk(row(3) + 2, 1.0, (128, 0.0, UP, None, True)) + put(hen(), -128, row(3) + 2, 0.7) + folk(row(4) + 2, 1.0, (0, 0.0, UP))
    # the crane that is not allowed to breathe, and the last card on its way
    s += rungs(560, g, 640, 60, 46) + line((520, 640), (930, 700), w=7) + line((520, 640), (250, 700), w=7) + line((590, 780), (250, 700), w=4) + line((590, 780), (930, 700), w=4) + line((590, 640), (590, 780), w=6) + line((290, 690), (290, 620), w=4) + put(shape((-52, -76), (52, -76), (52, 76), (-52, 76), w=7) + pip["s"](1.2) + put(pip["s"](0.4), -34, 54) + put(pip["s"](0.4), 34, -54), 290, 540, 1.0, turn=0.2) + box(880, 640, 926, 690, 5) + box(610, 560, 690, 636, 5) + put(man(0.0, HAUL), 650, 562, 0.85, flip=True)
    s += rungs(-560, g, 300, 40, 34) + put(man(0.0, UP), -540, 40, 0.95) + rungs(-760, g, 640, 40, 34) + put(man(0.0, UP), -740, 400, 0.95) + line((-720, 470), (-600, 520), w=4) + put(shape((-46, -66), (46, -66), (46, 66), (-46, 66), w=6) + pip["d"](1.1), -580, 590, 1.0, turn=-0.25)
    # the table top, everybody round it holding their breath
    s += line((-h, g), (h, g), w=9) + line((-h, g - 30), (h, g - 30), w=6) + folk(g + 3, 1.25, (-890, 0.0, ((8, 60), (6, 66)), "tall"), (840, 0.0, ((8, 60), (6, 66)), None, True), (740, 0.0, ((8, 60), (6, 66)), "cone", True)) + many(put(shape((-46, -66), (46, -66), (46, 66), (-46, 66), w=5) + pip[c](1.0), x, g - 110, 1.0, turn=t) for c, x, t in (("d", -760, 0.3), ("c", -640, -0.2), ("h", 700, 0.15), ("s", 820, -0.35)))
    # under the table: a dog that has seen a cat, a fan, and somebody very small with a pin
    f = -930; s += many(line((x, g - 30), (x + 6 * q, f), w=8) + line((x + 40, g - 30), (x + 30 + 6 * q, f), w=8) for x, q in ((-520, 1), (480, -1))) + line((-h, f), (h, f), w=7) + put(dog(), -330, f + 3, 2.0) + put(cat(), 60, f + 3, 1.5) + put(mouse(), 180, f + 3, 1.2) + line((210, f + 20), (270, f + 40), w=4) + ringed(330, f + 170, 70, 6, 18) + many(soft((330, f + 170), (330 + 44 * math.cos(b), f + 170 + 44 * math.sin(b)), (330 + 58 * math.cos(b + .6), f + 170 + 58 * math.sin(b + .6)), w=5) for b in np.arange(5) * TAU / 5) + line((330, f + 100), (330, f + 16), w=6) + line((280, f + 10), (380, f + 10), w=6) + put(chair(), -720, f + 3, 1.9) + put(chair(), 760, f + 3, 1.9, flip=True)
    s += many(cloud(x, y, k) for x, y, k in ((-440, 840, 1.0), (460, 880, 0.9), (-860, 780, 0.9)))
    return tall(s, 4)


def impossiblestairs():
    """She has been going up since breakfast, and she is nearly down."""
    h = span(4) / 2; s = []
    def flight(x, y, n, q, a=44, b=36, under=True):                      # n steps up from x, y to the right (q = 1) or the left
        p = [(x, y)]
        for i in range(n): p += [(x + q * a * i, y + b * (i + 1)), (x + q * a * (i + 1), y + b * (i + 1))]
        t = line(*p, w=7) + line((x + q * 8, y - 40), (x + q * a * n, y + b * n - 42), w=6) + many(line((x + q * a * (i + .5), y + b * (i + 1)), (x + q * a * (i + .5), y + b * (i + 1) + 62), w=3.4) for i in range(0, n, 2)) + line((x + q * a * .5, y + b + 62), (x + q * a * (n - .5), y + b * n + 62), w=5)
        return t
    arch = lambda x, y, w, t: line((x - w, y), (x - w, y + t - w), w=6) + soft((x - w, y + t - w), (x - w * .7, y + t - w * .3), (x, y + t), (x + w * .7, y + t - w * .3), (x + w, y + t - w), w=6) + line((x + w, y + t - w), (x + w, y), w=6) + line((x - w * .72, y), (x - w * .72, y + t - w), w=3.4)
    floors = ((-900, -900, 900), (-520, -900, -420), (-520, 60, 520), (-140, -420, 200), (-140, 640, 920), (240, -920, -500), (240, 160, 680), (600, -540, 60), (600, 640, 920))
    for y, a, b in floors: s += line((a, y), (b, y), w=8) + line((a, y - 34), (b, y - 34), w=6) + many(line((x, y), (x, y - 34), w=3.4) for x in np.arange(a + 30, b, 60))
    s += flight(-420, -520, 10, 1, 0.1 + 36, 38) + flight(60, -520, 10, -1, 12 * 2, 38) + flight(-420, -900, 10, -1, 40, 38) + flight(-100, -900, 10, 1, 40, 38) + flight(520, -520, 10, 1, 28, 38) + flight(200, -140, 10, 1, 40, 38) + flight(-420, -140, 10, -1, 30, 38) + flight(-500, 240, 10, 1, 36, 36) + flight(680, 240, 10, 1, 24, 36) + flight(160, 240, 10, -1, 26, 36)
    s += many(arch(*q) for q in ((-760, -900, 60, 240), (-560, -520, 50, 220), (-800, -520, 60, 250), (290, -900, 70, 250), (620, -900, 60, 240), (280, -520, 60, 240), (430, -520, 50, 210), (780, -140, 60, 240), (-40, -140, 60, 240), (-800, 240, 60, 240), (-620, 240, 44, 200), (430, 240, 60, 240), (570, 240, 50, 210), (760, 600, 60, 210), (-360, 600, 60, 210), (-180, 600, 50, 190)))
    # everybody on them, and which way up they think they are
    s += folk(-898, 1.0, (0, 0.6, OUT), (500, 0.4, OUT, "tall", True)) + folk(-518, 1.0, (180, 0.7, OUT), (-680, 0.2, UP)) + folk(-138, 1.0, (-240, 0.5, HAUL), (880, 0.0, UP, None, True)) + folk(242, 1.0, (300, 0.6, OUT, "cone")) + folk(602, 1.0, (-60, 0.0, UP), (-480, 0.4, OUT))
    s += put(man(0.5, OUT), 160, -936, 1.0, flip=True, turn=math.pi) * 0 + many(put(man(0.6, OUT), x, y, 1.0, turn=math.pi, flip=f) for x, y, f in ((-740, -556, False), (330, -556, True), (0, -176, False), (840, -176, True), (-700, 204, True), (330, 204, False), (-240, 564, True), (800, 564, False))) + many(put(man(0.3, OUT), x, y, 0.95, turn=q * math.pi / 2, flip=f) for x, y, q, f in ((-920, 20, -1, False), (925, 420, 1, True), (-920, -700, -1, True)))
    s += many(put(man(0.4, OUT, t), x, y, 0.95, flip=f) for x, y, f, t in ((-290, -370, False, None), (0, -430, True, "tall"), (80, -720, False, None), (-620, -710, True, None), (660, -325, False, None), (350, 0, False, "cone"), (-560, 0, True, None), (-330, 405, False, None), (790, 405, False, None), (60, 385, True, None)))
    # the water that goes down all the way round, and works the wheel
    s += soft((-900, 780), (-860, 800), (-600, 790), (-420, 800), w=6) + soft((-900, 740), (-600, 750), (-420, 760), w=6) + many(soft((-420 + 14 * i, 800 - 14 * i), (-390 + 10 * i, 770 - 10 * i), (-392 + 10 * i, 640), w=4.4) for i in range(3)) + sunny(420, 820, 60) + ringed(-640, 850, 34, 5, 14) + soft((-660, 876), (-630, 850), (-660, 824), w=5) + many(gull(x, y, 1.0, f) for x, y, f in ((160, 780, False), (240, 860, True), (-130, 860, False)))
    s += put(line((0, 0), (0, 80), w=4), 0, 0) * 0 + many(lamp(x, y, 46) for x, y in ((-680, -554), (560, -554), (-300, -174), (640, 206), (-820, 206), (-420, 566))) + put(cat(), 120, 602, 0.9) + many(shape((x - 20, y), (x + 20, y), (x + 26, y + 40), (x - 26, y + 40), w=5) + many(soft((x, y + 40), (x + d, y + 70), (x + 1.8 * d, y + 80), w=4.4) for d in (-16, 0, 16)) for x, y in ((880, -898), (-880, -518), (610, 242), (-60, -518)))
    return tall(s, 4)


def oldshoe():
    """She had so many children that they have put in for an extension, up by the laces."""
    h = span(4) / 2; g = -470; s = []
    # the shoe: toe to the left, heel to the right
    s += soft((-690, g + 60), (-760, g + 160), (-740, g + 300), (-600, g + 380), (-420, g + 400), (-250, g + 480), (-150, g + 640), (-110, 330), (-120, 560), w=11) + soft((420, 560), (440, 330), (400, 100), (440, -120), (470, -300), (460, g + 60), w=11) + soft((-120, 560), (60, 600), (260, 560), (420, 560), w=9) + soft((-120, 560), (60, 530), (260, 510), (420, 560), w=6)
    s += line((-690, g + 60), (90, g + 60), (120, g + 60), (460, g + 60), w=8) + line((-700, g + 60), (-690, g + 26), (100, g + 26), (100, g), (470, g), (470, g + 60), w=9) + soft((-480, g + 60), (-440, g + 220), (-420, g + 400), w=6) + soft((-500, g + 60), (-462, g + 220), (-444, g + 396), w=3.6) + soft((160, g + 60), (170, 0), (60, 160), (40, 540), w=6)
    for i in range(6): y = -10 + 92 * i; s += many(ringed(x + 8 * math.sin(i), y + d, 12, 5, 9) for x, d in ((-96, 0), (18, 16))) + line((-96, y), (18, y + 100 if i < 5 else y + 60), w=6) + line((18, y + 16), (-96, y + 84 if i < 5 else y + 60), w=6)
    s += soft((-40, 560), (-160, 620), (-260, 560), (-160, 540), (-40, 560), w=6) + soft((-40, 560), (80, 650), (160, 600), (60, 556), w=6) + soft((-60, 556), (-190, 480), (-230, 380), w=6)
    # a roof on it, and a chimney
    s += line((-190, 580), (150, 830), (490, 580), (-190, 580), w=9) + many(line((-190 + 34 * i + 10, 604 + 25 * i), (490 - 34 * i - 10, 604 + 25 * i), w=4) for i in range(1, 9)) + box(300, 700, 370, 860, 7) + many(soft((334 + 30 * i, 870 + 20 * i), (370 + 30 * i, 880 + 20 * i), (360 + 34 * i, 910 + 14 * i), w=5) for i in range(2)) + panes(110, 640, 190, 720, 2, 2, 5) + put(man(0.0, UP), 146, 646, 0.6)
    # windows and the door
    w = lambda x, y, r=44: ringed(x, y, r, 6, 14) + line((x - r, y), (x + r, y), w=4) + line((x, y - r), (x, y + r), w=4)
    s += panes(210, 330, 330, 440, 2, 2, 6) + panes(210, 120, 330, 230, 2, 2, 6) + panes(220, -90, 330, 20, 2, 2, 6) + w(-590, -200) + w(-330, -180, 50) + w(-200, -60, 40) + soft((230, g + 60), (230, g + 200), (290, g + 250), (350, g + 200), (350, g + 60), w=7) + ringed(334, g + 140, 6, 4, 6) + many(line((x, g + 62), (x, g + 224), w=3.6) for x in (260, 290, 320)) + many(put(ringed(0, 0, 14, 5, 9) + line((-12, -20), (12, -20), w=5), x, y) for x, y in ((240, 370), (300, 366), (244, 160), (296, 156), (248, -54), (-590, -176), (-345, -160)))
    # children, everywhere
    s += rungs(520, g, 560, 46, 40) + many(put(man(0.2, UP), 536, y, 0.72) for y in (-330, -130, 60, 280, 430)) + soft((-600, g + 384), (-400, g + 410), (-240, g + 500), w=0.1) * 0 + many(put(man(0.9, UP), x, y, 0.72, turn=t) for x, y, t in ((-640, -108, 0.3), (-520, -78, 0.15), (-400, -62, 0.0), (-300, -24, 0.4))) + soft((-230, 380), (-250, 250), (-240, 130), w=5) + put(man(0.0, UP), -244, 60, 0.75) + many(put(man(0.4, UP), x, y, 0.62) for x, y in ((-60, 712 - 30), (40, 756), (260, 750))) + line((560, 420), (900, 380), w=4) + many(shape((x, y), (x + 44, y - 4), (x + 38, y - 56), (x + 6, y - 52), w=4.6) for x, y in ((600, 414), (670, 406), (740, 398), (810, 390))) + line((900, g), (900, 400), w=7)
    s += line((-h, g), (h, g), w=7) + folk(g + 3, 0.78, (-880, 0.8, UP), (-820, 0.8, UP), (-760, 0.8, UP), (560, 0.0, UP), (640, 0.9, UP, None, True), (720, 0.9, OUT)) + folk(g + 3, 1.2, (180, 0.0, ((14, 60), (24, 84)), "cone")) + put(dog(), 800, g + 3, 0.7, flip=True) + put(hen(), 860, g + 3, 0.7) + tree(-880, g + 0, 0.01) * 0 + ringed(660, g + 110, 12, 4.6, 8)
    # under it, the ones who are supposed to be in bed: three to a bed, and one more bed
    for y in (-690, -900): s += line((-h, y), (h, y), w=6) + many(put(bed(), x, y + 3, 1.75) + many(ringed(x - 76 + 22 * i, y + 84 + 8 * (i % 2), 11, 4.4, 8) for i in range(3)) + soft((x - 40, y + 72), (x + 20, y + 84), (x + 90, y + 66), w=4) for x in ((-780, -520, -260, 260, 520, 780) if y == -690 else (-650, -390, 390, 650)))
    s += rungs(-20, -900, g, 40, 32) + put(man(0.0, UP), 0, -640, 0.75) + put(cat(), 130, -897, 1.0) + put(mouse(), -160, -897, 1.0) + lamp(-390, g - 0, 40) + lamp(390, g, 40) + lamp(-520, -692, 40) + lamp(520, -692, 40) + many(put(rabbit(), x, -897, 0.9, flip=x > 0) for x in (-880, 880))
    s += sunny(-640, 700, 78) + cloud(-420, 520, 1.3) + cloud(720, 760, 1.6) + cloud(-840, 420, 0.9) + many(gull(x, y, 1.1) for x, y in ((-380, 800), (640, 600), (-760, 240)))
    return tall(s, 4)


def geniescloud():
    """He has been in there for a thousand years, and what they want is a slightly bigger donkey."""
    h = span(4) / 2; g = -560; s = []
    # the lamp and the smoke
    s += soft((-150, g + 60), (-220, g + 110), (-120, g + 170), (60, g + 176), (180, g + 130), (330, g + 190), (380, g + 220), w=9) + soft((-150, g + 60), (-60, g + 34), (90, g + 40), (220, g + 90), (360, g + 180), (380, g + 220), w=9) + soft((-190, g + 130), (-300, g + 180), (-310, g + 80), (-170, g + 70), w=8) + soft((-90, g + 172), (-20, g + 226), (50, g + 176), w=7) + ringed(-20, g + 238, 13, 5, 9) + line((-60, g + 34), (-90, g), (90, g), (60, g + 36), w=8) + soft((-140, g + 120), (0, g + 100), (180, g + 124), w=4.4)
    s += soft((376, g + 226), (460, -200), (380, -90), (120, -60), (-60, 0), (-120, 100), (-130, 190), w=9) + soft((396, g + 216), (600, -170), (480, 0), (240, 60), (160, 130), (150, 200), w=9) + many(soft((390 + 20 * i, -300 + 60 * i), (450 + 14 * i, -230 + 54 * i), (440 - 30 * i, -150 + 40 * i), w=5) for i in range(3)) + soft((330, -40), (180, -10), (40, 60), (0, 160), w=5) + soft((420, -30), (260, 10), (100, 90), (70, 170), w=5)
    # himself, folding his arms
    s += line((-150, 190), (170, 190), w=9) + line((-150, 230), (170, 230), w=7) + ringed(10, 210, 20, 6, 10) + soft((-150, 230), (-250, 350), (-310, 470), (-280, 560), (-150, 590), (-60, 590), w=10) + soft((170, 230), (270, 350), (330, 470), (300, 560), (170, 590), (80, 590), w=10)
    s += soft((-300, 520), (-360, 400), (-250, 330), (-60, 390), (130, 440), (190, 480), w=9) + soft((-250, 440), (-180, 420), (0, 480), (120, 500), (180, 500), w=8) + soft((320, 520), (380, 400), (270, 330), (120, 350), (20, 380), w=9) + soft((270, 440), (200, 410), (160, 420), w=8) + many(line((q * 1 + 10, 356 + 16 * i), (q + 40, 370 + 16 * i), w=5) for q, i in ((0, 0),)) + many(line((x, y), (x + 14, y - 34), w=6) for x, y in ((-226, 380), (-206, 386), (236, 372), (216, 366)))
    s += soft((-70, 590), (-90, 690), (-60, 780), (10, 810), (80, 780), (110, 690), (90, 590), w=9) + soft((-60, 640), (-20, 610), (10, 620), (40, 610), (80, 640), w=7) + soft((10, 620), (-10, 560), (10, 520), (30, 560), (10, 620), w=6) + many(ringed(x, 716, 13, 5, 9) for x in (-28, 48)) + line((-52, 744), (-12, 736), w=7) + line((32, 736), (74, 744), w=7) + soft((10, 716), (0, 676), (22, 672), w=6) + soft((-20, 652), (10, 640), (44, 652), w=6) + ringed(-96, 670, 15, 5, 9) + ringed(116, 670, 15, 5, 9) + soft((10, 810), (-10, 860), (40, 900), (110, 880), (130, 820), w=8) + line((-6, 830), (28, 830), w=6)
    s += many(cloud(x, y, k) for x, y, k in ((-640, 560, 1.7), (640, 600, 1.8), (-460, 760, 1.4), (460, 800, 1.3), (-840, 760, 1.1), (850, 820, 1.0))) + many(star(x, y, r) for x, y, r in ((-740, 860, 26), (-300, 880, 22), (290, 900, 20), (700, 720, 22), (-880, 640, 20), (-560, 660, 18), (560, 700, 18), (890, 700, 22)))
    # three wishes, in bubbles of smoke: a palace, a donkey, and a great many sausages
    for x, y, r in ((-660, 250, 150), (690, 300, 150), (690, -80, 130)): s += many(soft((x + r * math.cos(a) * .94, y + r * math.sin(a) * .94), (x + r * 1.12 * math.cos(a + .3), y + r * 1.12 * math.sin(a + .3)), (x + r * math.cos(a + .6) * .94, y + r * math.sin(a + .6) * .94), w=6) for a in np.arange(11) * TAU / 11)
    s += box(-730, 180, -590, 260, 5) + soft((-700, 260), (-720, 300), (-660, 350), (-600, 300), (-620, 260), w=6) + line((-660, 350), (-660, 376), w=5) + many(line((x, 180), (x, 300), w=6) + soft((x - 14, 300), (x, 330), (x + 14, 300), w=5) for x in (-760, -560)) + soft((-680, 180), (-680, 220), (-660, 236), (-640, 220), (-640, 180), w=5)
    s += put(horse(0, False), 690, 240, 1.0) + many(line((x, 340), (x + 6, 396), w=5) for x in (740, 756)) + many(ringed(690 + 34 * i, -80 + 26 * math.sin(1.4 * i), 20, 5, 9, 0.6) for i in range(-3, 4)) + soft((-380, 60), (-470, 130), (-520, 170), w=0.1) * 0 + many(ringed(x, y, r, 5, 9) for x, y, r in ((-420, 230, 20), (-470, 180, 14), (440, 260, 18), (490, 300, 13), (520, 60, 18), (560, 20, 12)))
    # the finder, and the market, which has noticed
    s += line((-h, g), (h, g), w=8) + folk(g + 3, 1.5, (-420, 0.0, UP), (-560, 0.6, UP, None, True)) + put(horse(0, True), -740, g + 6, 1.0, flip=True) + many(line((-h + 40 + 230 * i, g), (-h + 40 + 230 * i, g + 150), w=6) + line((-h + 210 + 230 * i, g), (-h + 210 + 230 * i, g + 150), w=6) + shape((-h + 20 + 230 * i, g + 150), (-h + 60 + 230 * i, g + 210), (-h + 190 + 230 * i, g + 210), (-h + 230 + 230 * i, g + 150), w=6) + many(soft((-h + 20 + 230 * i + 42 * j, g + 150), (-h + 41 + 230 * i + 42 * j, g + 130), (-h + 62 + 230 * i + 42 * j, g + 150), w=4) for j in range(5)) + line((-h + 40 + 230 * i, g + 60), (-h + 210 + 230 * i, g + 60), w=5) + many(ringed(-h + 66 + 230 * i + 30 * j, g + 76, 13, 4.4, 8) for j in range(5)) for i in (6, 7)) + folk(g + 62, 0.9, (550, 0.0, UP), (780, 0.0, UP, "tall"))
    s += many(box(x - w, -500, x + w, t, 5) + soft((x - w, t), (x - w * .9, t + w * .8), (x, t + w * 1.5), (x + w * .9, t + w * .8), (x + w, t), w=5) + line((x, t + w * 1.5), (x, t + w * 1.5 + 30), w=4) + many(box(x - 9, yy, x + 9, yy + 34, 3.6) for yy in np.arange(-440, t - 40, 90)) for x, w, t in ((-860, 50, -90), (-690, 40, -180), (-560, 34, -130), (900, 40, -330)) if t > -400) * 1
    # under the sand: the cave, with everything in it but the lamp
    s += soft((-h, -640), (-600, -620), (-300, -650), (0, -626), (300, -650), (600, -620), (h, -640), w=6) + rungs(-40, -900, g, 40, 34) + many(ringed(x, y, 14, 4.4, 8) for x, y in [(-700 + 34 * i + 17 * j, -912 + 26 * j) for j in range(4) for i in range(9 - 2 * j)]) + many(bottle(x, -924, w, t, 0.3, 0.7) for x, w, t in ((-280, 60, 150), (-190, 44, 110), (140, 70, 170), (820, 60, 140))) + box(260, -924, 420, -840, 6) + soft((260, -840), (280, -780), (400, -780), (420, -840), w=6) + shape((540, -924), (520, -830), (560, -860), (585, -816), (610, -860), (650, -830), (630, -924), w=6) + line((-h, -928), (h, -928), w=7) + put(man(0.0, UP), -20, -780, 0.9) + spear(720, -924, 130) + many(soft((x, -640), (x + 8, -690), (x - 4, -720), w=5) for x in (-820, -480, 200, 480, 760))
    return tall(s, 4)


def walkingtown():
    """The view was all right, but they had seen it. So they have got up and gone to look for another one."""
    h = span(4) / 2; s = []
    # the deck, and the four legs under it
    s += soft((-640, -40), (-600, -160), (-380, -230), (0, -250), (380, -230), (600, -160), (640, -40), w=10) + line((-680, -40), (680, -40), w=10) + many(line((-600 + 40 * i, -100 - 34 * j), (600 - 40 * i, -100 - 34 * j), w=4) for i, j in ((0, 0), (1, 1), (3, 2))) + many(ringed(x, -110, 24, 5, 11) + line((x - 24, -110), (x + 24, -110), w=3.6) for x in (-420, -210, 210, 420)) + cog(0, -140, 60, 12, 0.1) + cog(94, -170, 34, 8, 0.2) + cog(-96, -168, 34, 8, 0.0)
    for x, kx, ky, fx, fy in ((-500, -760, -420, -560, -760), (-240, -400, -480, -250, -800), (240, 420, -430, 400, -700), (500, 760, -460, 830, -800)):
        A, K, F = np.array((x, -200.)), np.array((kx, ky), float), np.array((fx, fy), float)
        for a, b, u, v in ((A, K, 34, 26), (K, F, 26, 16)):
            d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); s += line(tuple(a + n * u), tuple(b + n * v), w=7) + line(tuple(a - n * u), tuple(b - n * v), w=7) + many(line(tuple(a + (b - a) * t + n * (u + (v - u) * t)), tuple(a + (b - a) * (t + .12) - n * (u + (v - u) * t)), w=3.8) for t in np.linspace(.12, .8, 5))
        s += ringed(kx, ky, 36, 7, 14) + ringed(kx, ky, 12, 5, 8) + shape((fx - 64, fy - 44), (fx - 40, fy), (fx + 40, fy), (fx + 74, fy - 44), w=8) + line((fx - 30, fy - 44), (fx - 30, fy - 20), w=4.4) + line((fx + 20, fy - 44), (fx + 20, fy - 20), w=4.4)
    # the town on top: street over street up to the church
    s += many(house(x, -40, w, t, r) for x, w, t, r in ((-590, 110, 100, 56), (-460, 100, 140, 60), (-330, 110, 110, 56), (330, 110, 120, 56), (460, 100, 90, 50), (590, 110, 130, 60))) + line((-250, -40), (-250, 170), (250, 170), (250, -40), w=7) + many(line((-250, y), (250, y), w=3.4) for y in (30, 100)) + soft((-60, -40), (-60, 60), (0, 110), (60, 60), (60, -40), w=7) + many(box(x - 20, 40, x + 20, 100, 4.4) for x in (-190, -120, 120, 190))
    s += many(house(x, 170, w, t, r) for x, w, t, r in ((-190, 100, 110, 56), (190, 100, 120, 56))) + line((-110, 170), (-110, 380), (110, 380), (110, 170), w=7) + soft((-40, 170), (-40, 240), (0, 280), (40, 240), (40, 170), w=6) + house(-60, 380, 90, 100, 50) + box(10, 380, 100, 600, 7) + shape((0, 600), (55, 780), (110, 600), w=7) + ringed(55, 545, 26, 5.4, 13) + line((55, 545), (55, 564), w=4) + line((55, 545), (68, 540), w=4) + soft((36, 440), (36, 480), (55, 500), (74, 480), (74, 440), w=5) + line((55, 780), (55, 830), w=5) + line((40, 812), (70, 812), w=5)
    s += many(box(x, y, x + 26, y + 50, 5) + many(soft((x + 13 - 26 * i, y + 60 + 34 * i), (x - 14 - 26 * i, y + 72 + 34 * i), (x - 6 - 26 * i, y + 96 + 34 * i), w=4.6) for i in range(3)) for x, y in ((-560, 100), (430, 60), (-170, 310))) + line((300, 180), (560, 220), w=4) + many(shape((x, y), (x + 34, y + 5), (x + 30, y - 38), (x + 4, y - 40), w=4) for x, y in ((340, 184), (400, 192), (460, 202))) + tree(-680, -44, 0.01) * 0 + folk(-37, 0.7, (-650, 0.0, UP), (-400, 0.6, OUT), (280, 0.3, UP, "tall", True), (650, 0.0, UP)) + folk(172, 0.7, (-130, 0.4, OUT), (130, 0.0, UP)) + folk(382, 0.6, (-104, 0.0, UP))
    # the wheelhouse at the front, the anchor nobody pulled up, the ladder and the postman
    s += line((640, -40), (760, 20), (760, 150), (640, 150), w=7) + panes(664, 60, 744, 130, 2, 1, 5) + put(man(0.0, HAUL, "tall"), 696, 20, 0.8) + line((760, 90), (850, 130), w=6) + ringed(868, 138, 20, 5, 10) + line((-660, -40), (-660, -230), (-700, -400), (-860, -640), w=4) + ringed(-860, -652, 12, 5, 8) + line((-860, -664), (-860, -760), w=7) + soft((-920, -710), (-900, -756), (-860, -764), (-820, -756), (-800, -710), w=7) + rungs(-20, -620, -250, 34, 32) + put(man(0.0, UP), -4, -520, 0.9) + folk(-850, 1.1, (-90, 1.0, UP), (40, 0.9, UP, "tall"))
    # the ground it is walking over: fields, a small ordinary town, and the footprints
    s += soft((-h, -800), (-700, -770), (-400, -850), (0, -856), (380, -760), (640, -850), (h, -800), w=7) + many(house(x, y, 56, 44, 28) for x, y in ((130, -842), (210, -826), (560, -826))) + tree(600, -838, 0.55) + tree(-420, -846, 0.6) + tree(-700, -776, 0.5) + put(cow(), 700, -846, 0.55, flip=True) + put(cow(), -330, -852, 0.55) + many(soft((x, -850 - 20 * (k % 2)), (x + 60, -880), (x + 130, -870), (x + 200, -900), w=4) for k, x in enumerate(range(-900, 800, 240))) + line((-h, -940), (h, -940), w=6)
    s += sunny(-700, 700, 80) + many(cloud(x, y, k) for x, y, k in ((-380, 640, 1.5), (420, 760, 1.6), (740, 560, 1.2), (-820, 420, 1.0), (780, 330, 0.9))) + many(gull(x, y, k) for x, y, k in ((-460, 480, 1.1), (300, 520, 1.0), (600, 420, 0.9), (-180, 820, 1.0)))
    return tall(s, 4)


TALLORDERS = {"Krakenattack": krakenattack, "Chesswar": chesswar, "Catasleep": catasleep, "Dragonsiege": dragonsiege, "Comicpage": comicpage, "Houseofcards": houseofcards, "Impossiblestairs": impossiblestairs,
              "Oldshoe": oldshoe, "Geniescloud": geniescloud, "Walkingtown": walkingtown}
