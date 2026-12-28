"""Ten more tall pictures (see murals.py and missedabit.py), each one big thing from the floor of a cell to its roof: a pair of boots whose laces the mice are seeing to, a
string of sausages and the dog at the end of it, an eel who is being the electricity, a hen in a catapult, a giraffe done up as a present, an elephant at the pole vault, a cow
who has decided against jumping, a hippopotamus on the rope, a monkey whose tail is not the bell rope, and a penguin on the high board in January."""
from __future__ import annotations

import math

import numpy as np

from .bigpictures import dog
from .crosssections import many
from .excursions import OUT, UP
from .friezes import line, man, put, ringed, shape, soft, span
from .headroom import ground, ladder
from .leanings import arc
from .murals import cloud, tall
from .outsides import gull, star
from .roomforonemore import penguin
from .storeys import box
from .upanddown import TURN
from .whereabouts import cat, hen, mouse

BOTH = (-1, 1)


def eye(x, y, r=40, dx=8, dy=-4):
    return ringed(x, y, r, 13, 12) + ringed(x + dx, y + dy, .38 * r, 10, 8)


def short(strokes, stop):
    """Each stroke only as far to the right as stop(y), where something nearer begins."""
    out = []
    for p, closed, w in strokes:
        q = np.concatenate([p, p[:1]]) if closed else p; keep = []
        for a, b in zip(q, q[1:]):
            c = np.array([a + (b - a) * t for t in np.linspace(0, 1, 13)]); c = c[c[:, 0] < np.array([stop(y) for y in c[:, 1]])]
            if len(c) > 1:
                if keep and np.allclose(keep[-1], c[0]): keep.append(c[-1])
                else: out += line(*keep, w=w) if len(keep) > 1 else []; keep = [c[0], c[-1]]
        out += line(*keep, w=w) if len(keep) > 1 else []
    return out


def bothlacesatonce():
    """He says that he will be down in one minute, and that somebody is going to be sorry."""
    h = span(4) / 2; s = []
    # two boots side by side, toes to the right, as far up as the knee: soles, heels, toecaps, tongues, eyelets, and trouser ends going up out of sight
    for x in (-560, 130):
        b = soft((x - 180, 560), (x - 190, 100), (x - 210, -300), (x - 230, -560), w=18) + soft((x + 170, 560), (x + 160, 100), (x + 170, -160), (x + 260, -330), (x + 480, -420), (x + 560, -560), w=18) + line((x - 180, 560), (x + 170, 560), w=15) + line((x - 240, -560), (x + 570, -560), w=15) + soft((x + 570, -560), (x + 590, -640), (x + 540, -700), w=16) + line((x + 540, -700), (x + 90, -700), (x + 50, -640), (x - 10, -640), (x - 10, -868), (x - 260, -868), (x - 240, -560), w=16) + soft((x + 330, -370), (x + 290, -470), (x + 320, -560), w=12)
        s += short(b, lambda y: float(np.interp(y, (-868, -560, -300, 100, 560), (-154, -134, -104, -84, -74)))) if x < 0 else b
        s += line((x - 210, 560), (x - 250, 1000), w=16) + line((x + 200, 560), (x + 230, 1000), w=16) + line((x - 214, 620), (x + 206, 620), w=11) + soft((x - 60, 990), (x - 40, 800), (x - 70, 640), w=9) + soft((x + 60, 540), (x + 50, 100), (x + 40, -220), (x + 90, -330), w=10)
        s += many(ringed(x + 110 + 4 * i * (i > 4), 480 - 100 * i, 17, 9, 8) + ringed(x - 10, 470 - 100 * i, 17, 9, 8) + line((x - 10, 470 - 100 * i), (x + 110, 380 - 100 * i), w=10) + line((x + 110, 480 - 100 * i), (x - 10, 370 - 100 * i), w=10) for i in range(7))
    # the laces, gone from one boot to the other in one large bow, and the mice who have hold of the ends; one on top of the knot with his foot on it, one keeping watch with a flag
    s += soft((-500, -240), (-380, -330), (-240, -300), (-160, -220), w=14) + soft((130, -240), (20, -160), (-80, -170), (-160, -220), w=14) + soft((-160, -220), (-330, -60), (-370, -170), (-160, -220), w=14) + soft((-160, -220), (10, -40), (70, -110), (-160, -220), w=14) + ringed(-160, -220, 36, 14, 11) + put(mouse(1.0), -150, -180, 3.0) + many(soft((-160, -250), (-160 + e * 60, -420), (-160 + e * 20, -560), (-160 + e * 40, -760), w=13) for e in BOTH) + put(mouse(1.0), -270, -868, 2.4, flip=True) + put(mouse(1.0), -40, -868, 2.4)
    s += put(mouse(1.0), -480, 566, 2.4) + line((-440, 610), (-440, 760), w=9) + shape((-440, 760), (-340, 730), (-440, 690), w=10) + ladder(-900, -868, -790, -120, 9, 70) + put(mouse(1.0), -770, -120, 2.2) + put(cat(1.0), 830, -868, 2.6, flip=True) + many(put(mouse(1.0), x, -868, 1.8) for x in (330, 480)) + line((-930, 300), (-800, 300), w=12) + put(mouse(1.0), -870, 306, 2.4)
    s += soft((560, 300), (520, 420), (600, 520), (760, 520), (880, 440), (860, 320), (720, 270), (640, 280), (560, 200), (590, 290), w=13) + line((620, 440), (820, 440), w=10) + line((620, 380), (760, 380), w=10) + ringed(810, 380, 10, 9, 7) + many(star(x, y, 26) for x, y in ((700, 860), (540, 700), (860, 700)))
    return tall(s + ground(h), 4)


def onelongone():
    """He had only gone in for a bone, and had got as far as the corner before it began to pull."""
    h = span(4) / 2; s = []
    # the string of them: down from the hook at the roof, round in great loops, through the shop window and out to the dog
    c = np.array([(-300, 940), (-140, 700), (-420, 520), (-640, 300), (-420, 80), (-60, 140), (180, 360), (420, 560), (640, 400), (560, 120), (260, -60), (-60, -200), (-380, -240), (-600, -420), (-420, -600), (-60, -590), (240, -560)], float); n = len(c); u = np.linspace(0, n - 1, 400); q = np.column_stack([np.interp(u, range(n), c[:, i]) for i in (0, 1)])
    for _ in range(300): q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); at = lambda v: np.array([np.interp(v, d, q[:, i]) for i in (0, 1)]); k = 23
    for i in range(k):
        a, b = at(d[-1] * (i + .10) / k), at(d[-1] * (i + .90) / k); m = at(d[-1] * (i + .5) / k); t = (b - a) / np.linalg.norm(b - a); o = np.array([-t[1], t[0]]); m2 = (a + b) / 2; s += soft(a, (a + m) / 2 + 40 * o, m + 48 * o, (m + b) / 2 + 40 * o, b, (m + b) / 2 - 40 * o, m - 48 * o, (a + m) / 2 - 40 * o, closed=True, w=14) + soft(m2 - 40 * t + 20 * o, m + 26 * o, m2 + 40 * t + 20 * o, w=7)
        if i: s += line(a, at(d[-1] * (i - .10) / k), w=11)
    s += line((-420, 1000), (-200, 1000), w=15) + soft((-300, 1000), (-300, 950), (-270, 930), (-250, 960), w=12)
    # the dog, sat back on his heels with the end in his teeth, ears flying; the butcher with the other bit round his middle, hat off, his cleaver, his door, his window with the price on
    s += soft((300, -560), (420, -500), (440, -400), (560, -360), (660, -430), (680, -560), (760, -640), (840, -868), w=17) + soft((300, -560), (320, -640), (440, -650), (520, -640), (540, -760), (520, -868), w=17) + line((520, -868), (600, -868), (620, -720), w=14) + soft((840, -868), (700, -868), (680, -780), w=14) + soft((840, -800), (920, -740), (900, -640), w=14) + eye(500, -460, 26, 6, -4) + ringed(330, -520, 24, 12, 9) + soft((580, -370), (680, -270), (760, -300), (690, -400), w=14) + line((560, -640), (690, -640), w=11)
    s += put(man(.8, UP), -760, -868, 5.4) + line((-880, -480), (-640, -440), w=11) + many(line((-776 + 30 * i, -740), (-780 + 30 * i, -640), w=7) for i in range(3)) + shape((-620, -560), (-520, -500), (-560, -420), (-660, -480), w=12) + line((-930, 700), (-660, 700), (-680, 560), (-930, 560), w=14) + many(soft((x, 560), (x + 34, 520), (x + 68, 560), w=10) for x in range(-930, -690, 68)) + many(line((x, 700), (x - 6, 560), w=7) for x in range(-900, -680, 50))
    s += put(cat(1.0), 760, 640, 2.8, flip=True) + line((640, 634), (942, 634), w=13) + many(put(cat(1.0), x, 160, 2.0, flip=True) for x in (820, 900)) + line((740, 154), (942, 154), w=12) + put(mouse(1.0), 160, -868, 2.6) + many(star(x, y, 26) for x, y in ((100, 860), (420, 880), (-800, 300), (-860, -60), (840, 420), (60, -400)))
    return tall(s + ground(h), 4)


def pleasedonottouchhim():
    """It comes out at a herring a week, and they have the fire on in every room."""
    h = span(4) / 2; s = []
    # the pole with two cross-arms and cups on, and the eel wound up it, head at the top with a lead in his mouth and his hair on end, sparks at his tail in a tub
    s += many(line((x, a), (x, b), w=15) for x in (-30, 30) for a, b in ((-868, -640), (-500, -330), (-190, -20), (120, 290), (430, 600), (740, 960))) + many(line((-300, y), (-40, y), w=14) + line((40, y), (300, y), w=14) + many(line((e * x, y + 6), (e * x, y + 40), w=9) + ringed(e * x, y + 58, 17, 10, 8) for e in BOTH for x in (150, 280)) for y in (900, 660)) + line((-30, 960), (30, 960), w=13)
    for i in range(5):
        y = -570 + 310 * i
        s += many(soft(*((190 * math.sin(a), y + 86 * math.sin(a) + f * 64) for a in np.linspace(-math.pi / 2, math.pi / 2, 9)), w=17) for f in BOTH) + many(ringed(x, y + .45 * x, 13, 8, 7) for x in (-110, 0, 110))
        if i < 4: s += soft((190, y + 22), (270, y + 100), (250, y + 180), (190, y + 210), w=16) + soft((190, y + 150), (214, y + 130), (200, y + 100), w=9)
        s += soft((-190, y - 150), (-262, y - 110), (-250, y - 40), (-190, y - 22), w=16) if i else []
    s += soft((190, 756), (300, 800), (360, 880), (470, 910), (590, 860), (640, 790), (560, 760), (440, 740), (300, 690), (190, 626), w=17) + eye(470, 850, 34) + soft((640, 790), (540, 800), (430, 790), w=11) + many(line((380 + 34 * i, 910 + 10 * (2 - abs(i - 2))), (350 + 44 * i, 1000), w=9) for i in range(5))
    # his lead, going across to every window in the street; the houses, with a lamp, a fire, a wireless and a party in them; the tub at the foot with the fuse box, a warning, a cat with her fur up
    s += soft((640, 790), (740, 700), (900, 720), (942, 700), w=10) + soft((-942, 700), (-700, 560), (-560, 420), w=10) + line((-942, 420), (-560, 420), (-560, -868), w=16) + many(box(x, y, x + 140, y + 200, 13) for x in (-900, -720) for y in (140, -160, -460)) + many(line((x + 70, y + 200), (x + 70, y + 150), w=7) + ringed(x + 70, y + 130, 22, 10, 9) + many(line((x + 70 + 32 * math.cos(a), y + 130 + 32 * math.sin(a)), (x + 70 + 52 * math.cos(a), y + 130 + 52 * math.sin(a)), w=7) for a in (3.6, 4.2, 4.71, 5.2, 5.8)) for x, y in ((-900, 140), (-720, -160), (-900, -460)))
    s += many(put(man(.4, UP), x, y, 1.7) for x, y in ((-650, 144), (-850, -156), (-800, -156), (-650, -456))) + box(-800, -868, -680, -620, 13) + line((420, -868), (440, -640), (820, -640), (840, -868), w=16) + arc(630, -640, 190, 0, TURN, 18, 12, .10) + soft((-190, -656), (-60, -740), (200, -700), (420, -560), (560, -560), (600, -640), w=17) + soft((-190, -528), (-100, -620), (180, -590), (400, -470), (600, -470), (680, -640), w=17) + many(line((x, y), (x + 20, y + 30), (x + 4, y + 36), (x + 30, y + 74), w=9) for x, y in ((500, -420), (640, -430), (760, -520), (320, -420)))
    s += box(520, -160, 760, 140, 14) + line((650, 100), (610, -10), (660, 0), (620, -120), w=13) + line((640, -160), (640, -380), w=12) + put(cat(1.0), 860, -868, 0.1 + 2.5, flip=True) + many(line((800 + 22 * i, -560 + 8 * (i % 2)), (790 + 26 * i, -510), w=7) for i in range(5)) + many(star(x, y, 26) for x, y in ((840, 480), (560, 420), (-440, 800), (-760, 880), (440, 260)))
    return tall(s + ground(h), 4)


def onlyasfarasthewall():
    """She has flown before, she says, but only as far as the wall."""
    h = span(4) / 2; s = []
    # the catapult: a forked branch out of the ground with bark on, string round each horn, the elastic back to the left and the hen sat in the leather, goggles on, scarf out
    s += line((90, -868), (110, -380), w=18) + line((290, -868), (280, -400), w=18) + soft((110, -380), (60, -160), (-120, 80), (-160, 420), (-150, 700), w=18) + soft((190, -230), (120, -60), (30, 90), (-10, 420), (-6, 700), w=16) + soft((280, -400), (340, -160), (520, 80), (560, 420), (550, 700), w=18) + soft((190, -230), (270, -60), (360, 90), (400, 420), (396, 700), w=16) + soft((-150, 700), (-80, 760), (-6, 700), w=15) + soft((396, 700), (480, 760), (550, 700), w=15) + many(soft((150 + 70 * (i % 2), y), (160 + 70 * (i % 2), y - 60), (140 + 70 * (i % 2), y - 110), w=8) for i, y in enumerate((-420, -500, -580, -660, -740)))
    s += many(line((x0, y), (x1, y - 14), w=11) for x0, x1 in ((-166, 0), (396, 566)) for y in (500, 540, 580, 620)) + line((-160, 590), (-370, -240), w=14) + line((-154, 520), (-390, -300), w=14) + soft((-350, -200), (-420, -330), (-580, -370), (-740, -310), (-800, -170), w=17)
    hen_ = soft((-540, 90), (-660, 40), (-700, -100), (-640, -230), (-520, -260), w=17) + soft((-560, 150), (-520, 250), (-420, 300), (-340, 270), (-320, 170), (-380, 60), (-340, -80), (-400, -220), (-540, -240), (-640, -180), w=16) + shape((-326, 230), (-230, 200), (-322, 180), w=13) + eye(-400, 210, 34, 8, 0) + line((-436, 214), (-540, 230), w=11) + many(ringed(-470 + 40 * i, 306 + 10 * (i == 1), 22, 11, 8) for i in range(3)) + soft((-560, -40), (-480, -110), (-430, -40), w=13) + soft((-500, 90), (-640, 170), (-760, 140), (-840, 210), w=13) + soft((-490, 60), (-640, 120), (-760, 90), (-860, 130), w=11)
    s += put(hen_, -50, 0)
    # two dogs a long way back with the leather in their teeth; the one who is counting; the wall she has done before, with her friends on it, the target a long way up
    s += line((-600, -366), (-410, -680), w=13) + line((-600, -366), (-490, -680), w=13) + put(dog(1.0), -190, -868, 3.4, flip=True) + put(dog(1.0), -720, -868, 3.4)
    s += put(man(.4, UP), 480, -868, 4.0) + ringed(620, -560, 40, 12, 11) + line((620, -520), (620, -470), w=9) + line((700, -868), (700, -300), (942, -300), w=15) + many(line((700, y), (942, y), w=8) for y in (-420, -540, -660, -780)) + many(line((x, y), (x, y - 120), w=7) for y, xs in ((-300, (780, 880)), (-420, (740, 830, 910)), (-540, (780, 880)), (-660, (740, 830, 910))) for x in xs) + many(put(hen(1.0), x, -294, 1.9, flip=True) for x in (780, 890))
    s += arc(760, 640, 150, 0, TURN, 18, 15) + arc(760, 640, 95, 0, TURN, 14, 12) + ringed(760, 640, 40, 12, 10) + line((760, 490), (740, 260), w=12) + many(soft((-300 + 150 * i, 780 + 30 * i - 6 * i * i), (-260 + 150 * i, 800 + 26 * i - 6 * i * i), (-220 + 150 * i, 808 + 24 * i - 6 * i * i), w=9) for i in range(6)) + cloud(-640, 760, 2.6) + cloud(-300, 940, 2.0) + many(star(x, y, 26) for x, y in ((200, 300), (190, 560), (-820, 480), (640, 60)))
    return tall(s + ground(h), 4)


def shewillneverguess():
    """It has been standing in the hall since Tuesday, and she has asked twice whether it is a bicycle."""
    h = span(4) / 2; s = []
    # the giraffe in brown paper, all of him: four legs in tubes, the body, the neck done up like a stick of rock, folds, string both ways and a bow; only the horns and an ear and one eye have come through
    s += many(line((x, -200), (x + dx, -868), w=16) + line((x + 90, -200), (x + 90 + dx, -868), w=16) + many(line((x + dx * t, -200 - 668 * t), (x + 90 + dx * t, -230 - 668 * t), w=8) for t in (.2, .4, .6, .8)) for x, dx in ((-560, -20), (-430, 20), (-60, -20), (70, 20)))
    s += soft((-590, 100), (-600, -120), (-560, -220), w=17) + line((-560, -210), (180, -210), w=16) + soft((180, -210), (230, -100), (250, 60), w=17) + soft((-590, 100), (-400, 160), (-100, 180), (40, 300), w=17) + line((40, 300), (170, 780), w=17) + line((250, 60), (330, 720), w=17) + many(line((60 + 30 * i, 330 + 100 * i), (270 + 16 * i, 250 + 104 * i), w=9) for i in range(5)) + many(soft((-520 + 130 * i, 100 + 10 * i), (-480 + 130 * i, -20), (-540 + 130 * i, -180), w=8) for i in range(6))
    s += soft((170, 780), (150, 880), (240, 940), (360, 920), (480, 860), (620, 800), (640, 720), (560, 680), (330, 720), w=17) + line((210, 930), (190, 1010), w=14) + ringed(188, 1020, 18, 11, 9) + line((290, 940), (290, 1020), w=14) + ringed(290, 1030, 18, 11, 9) + soft((160, 860), (60, 920), (20, 860), (150, 810), w=14) + eye(400, 820, 34) + line((440, 700), (430, 880), w=9) + line((540, 690), (560, 826), w=9)
    s += line((-180, 180), (-180, -210), w=13) + line((-160, 180), (-160, -210), w=8) + line((-594, -10), (246, -10), w=13) + many(soft((-170, -10), (-170 + e * 160, 110), (-170 + e * 210, 10), (-170, -10), w=14) + soft((-170, -10), (-170 + e * 70, -110), (-170 + e * 130, -130), w=13) for e in BOTH) + ringed(-170, -10, 26, 13, 10) + soft((-590, 80), (-700, 40), (-720, -120), w=13) + ringed(-720, -150, 28, 12, 9)
    # the label; those who did it, one on the steps with the last of the string in his teeth, one under a sheet of paper; the small girl with her eyes shut and one of them open; a bicycle, which is somebody else's
    s += line((250, 420), (420, 340), w=8) + shape((420, 380), (420, 250), (700, 210), (720, 340), w=14) + many(line((460, y), (680 - 60 * i, y - 26), w=9) for i, y in enumerate((340, 300, 260))) + ladder(430, -868, 330, 120, 11, 80) + put(man(.4, UP), 390, 130, 3.4, flip=True) + put(man(.3, UP), 680, -868, 5.0) + shape((560, -480), (560, -420), (880, -380), (900, -450), w=12) + put(man(.2, OUT), -820, -868, 3.6) + many(ringed(x, y, 66, 13, 14) for x, y in ((-300, -800), (-150, -800))) + line((-300, -800), (-250, -690), (-170, -690), (-150, -800), (-240, -790), (-250, -690), w=10) + line((-270, -660), (-230, -660), w=9)
    s += ringed(-840, 240, 70, 14, 13) + ringed(-840, 240, 24, 11, 9) + soft((-770, 240), (-700, 180), (-590, 130), w=8) + shape((-900, 700), (-640, 720), (-630, 900), (-890, 880), w=13) + line((-900, 700), (-630, 900), w=9) + line((-640, 720), (-890, 880), w=9) + put(cat(1.0), 820, 500, 2.6, flip=True) + line((720, 494), (942, 494), w=12) + many(star(x, y, 26) for x, y in ((-300, 560), (-460, 860), (-80, 760), (820, 900)))
    return tall(s + ground(h), 4)


def ohhesover():
    """He has asked them to put it up again, but not by very much."""
    h = span(4) / 2; s = []
    # the bar on its two uprights, bent under nothing; the elephant above it on his way over, on his back, feet up, trunk still round the pole, which has bent double
    s += many(line((x, -868), (x, 420), w=16) + line((x + 40, -868), (x + 40, 420), w=16) + many(line((x, y), (x + 40, y), w=8) for y in range(-780, 420, 120)) for x in (-330, 640)) + line((-330, 330), (680, 330), w=15) + many(line((-240 + 180 * i, 318), (-180 + 180 * i, 342), w=9) for i in range(5))
    s += soft((-120, 520), (40, 420), (260, 410), (440, 490), (500, 620), w=18) + soft((-120, 520), (-190, 620), (-150, 730), w=17) + soft((-150, 730), (0, 690), (180, 690), (340, 730), (500, 620), w=17) + many(line((x, y), (x + dx, y + 170), w=16) + line((x + 80, y), (x + 80 + dx, y + 170), w=16) + line((x + dx, y + 170), (x + 80 + dx, y + 170), w=15) + many(ringed(x + dx + 20 + 20 * i, y + 160, 7, 8, 6) for i in range(3)) for x, y, dx in ((-90, 710, -30), (30, 692, 20), (200, 694, -10), (320, 724, 40)))
    s += soft((-150, 730), (-290, 780), (-410, 720), (-440, 600), (-380, 500), (-270, 470), (-120, 520), w=17) + eye(-350, 610, 34, -8, 4) + soft((-190, 620), (-130, 720), (-20, 660), (-30, 560), (-130, 520), w=15) + soft((-440, 600), (-560, 540), (-600, 400), (-560, 270), (-640, 180), w=17) + soft((-390, 510), (-480, 470), (-520, 380), (-480, 250), (-560, 150), w=17) + line((-640, 180), (-560, 150), w=14) + soft((-400, 690), (-470, 760), (-540, 740), w=14) + soft((500, 620), (580, 600), (600, 520), w=13)
    s += soft((-590, 240), (-420, 60), (-440, -240), (-600, -560), (-640, -868), w=19) + soft((-560, 260), (-390, 70), (-410, -250), (-570, -570), (-610, -868), w=12)
    # the mattress on the far side with a mouse asleep on it; the judges with their cards; a mouse in shorts who is next, chalk on his hands; the stand
    s += soft((-250, -700), (-100, -640), (300, -640), (580, -700), w=16) + line((-250, -700), (-250, -868), w=15) + line((580, -700), (580, -868), w=15) + many(ringed(x, -780, 12, 9, 8) for x in range(-160, 560, 120)) + put(mouse(1.0), 180, -646, 2.4) + many(line((250 + 50 * i, -520 + 60 * i), (290 + 50 * i, -520 + 60 * i), (250 + 50 * i, -560 + 60 * i), (290 + 50 * i, -560 + 60 * i), w=9) for i in range(3))
    s += many(put(man(.3, UP), x, -868, 4.0) + box(x + 60, -540, x + 150, -430, 12) for x in (-930, -800)) + line((-830, -510), (-830, -460), w=10) + ringed(-690, -486, 24, 10, 9) + many(put(cat(1.0), x, y, 2.0, flip=True) for x, y in ((790, -560), (880, -560), (790, -300), (880, -300))) + line((730, -566), (942, -566), w=12) + line((730, -306), (942, -306), w=12) + line((730, -868), (730, -306), w=12) + put(mouse(1.0), 830, -868, 3.0, flip=True)
    s += many(shape((-900 + 110 * i, 980), (-820 + 110 * i, 980), (-860 + 110 * i, 900), w=10) for i in range(17)) + cloud(760, 640, 2.0) + many(star(x, y, 26) for x, y in ((-800, 560), (-860, 100), (150, 120), (200, -200), (-60, -60)))
    return tall(s + ground(h), 4)


def sheisnotdoingit():
    """Everybody has always supposed that she would, and nobody has ever asked."""
    h = span(4) / 2; s = []
    # the cow sat on the moon with her legs crossed, arms folded, looking the other way
    s += arc(-80, -140, 520, 1.98, 4.9 + .62, 40, 18) + arc(150, 10, 430, 2.35, 5.2, 34, 17) + line((292, -500), (353, -369), w=16) + eye(-430, -160, 34, -8, 4) + soft((-560, -330), (-500, -370), (-430, -350), w=12) + many(ringed(x, y, r, 11, 10) for x, y, r in ((-360, -420, 40), (-150, -560, 54), (-470, 40, 28)))
    s += soft((-250, 300), (-290, 460), (-230, 640), (-110, 700), w=18) + soft((-250, 300), (-130, 230), (60, 240), (150, 330), w=17) + soft((150, 330), (190, 470), (130, 620), (60, 690), w=18) + soft((-110, 700), (-150, 780), (-120, 880), (0, 920), (110, 870), (130, 770), (60, 690), w=17) + soft((-110, 700), (-170, 650), (-260, 660), (-300, 720), (-250, 790), (-140, 790), w=16) + many(ringed(x, y, 12, 9, 7) for x, y in ((-260, 700), (-210, 690))) + eye(-60, 830, 28, -8, 0) + eye(30, 840, 28, -8, 0) + soft((-110, 890), (-170, 950), (-160, 1000), w=14) + soft((90, 890), (150, 950), (140, 1000), w=14) + soft((130, 830), (220, 850), (240, 780), (130, 780), w=14)
    s += soft((-230, 560), (-120, 470), (60, 480), (130, 540), w=15) + soft((-210, 480), (-100, 560), (60, 570), (160, 470), w=15) + many(soft((x, y), (x + a, y + 40), (x + a + 60, y + 10), (x + 50, y - 50), closed=True, w=11) for x, y, a in ((-190, 370, 10), (0, 380, 20), (-60, 640, 10))) + soft((150, 330), (290, 330), (360, 220), (330, 60), w=17) + soft((60, 240), (200, 230), (250, 170), (240, 60), w=16) + line((330, 60), (240, 60), (220, -10), (350, -10), (330, 60), w=15) + soft((-100, 240), (60, 330), (200, 360), (400, 330), w=16) + soft((400, 330), (480, 330), (480, 260), (400, 260), closed=True, w=14) + soft((160, 400), (320, 460), (380, 380), (460, 420), w=12) + ringed(476, 430, 22, 11, 9)
    # underneath, all who had come: the cat with the fiddle and his bow down, the little dog who had been going to laugh, the dish and the spoon with their coats on; a trampoline that was thought of
    s += put(cat(1.0), -700, -868, 4.0) + soft((-560, -700), (-500, -640), (-470, -700), (-400, -720), (-420, -820), (-510, -830), (-560, -790), closed=True, w=12) + line((-480, -650), (-420, -500), w=12) + line((-380, -868), (-330, -580), w=9) + put(dog(1.0), 60, -868, 3.6) + ringed(560, -640, 110, 15, 15) + ringed(560, -640, 66, 11, 12) + many(line((560 + e * 40, -750), (560 + e * 50, -868), w=12) for e in BOTH) + many(ringed(560 + e * 34, -620, 10, 9, 7) for e in BOTH) + soft((520, -680), (560, -664), (600, -680), w=9) + ringed(790, -520, 60, 14, 12) + line((780, -580), (776, -780), w=13) + line((800, -580), (804, -780), w=13) + line((776, -780), (750, -868), w=12) + line((804, -780), (836, -868), w=12) + line((670, -660), (780, -650), w=12)
    s += line((330, -300), (860, -300), w=13) + many(line((x, -300), (x, -200), w=10) for x in (360, 830)) + soft((360, -210), (600, -240), (830, -210), w=12) + shape((500, -40), (500, 80), (780, 80), (780, -40), w=12) + line((640, -40), (640, -236), w=11) + soft((540, 0), (620, 50), (700, 50), (750, 0), w=10) + line((750, 0), (740, 34), w=9) + line((750, 0), (716, 10), w=9)
    s += many(star(x, y, r) for x, y, r in ((-700, 700, 40), (-820, 420, 28), (-560, 900, 30), (560, 800, 40), (780, 620, 28), (420, 640, 26), (820, 300, 34), (300, 920, 26), (-860, -100, 30), (-800, 900, 24)))
    return tall(s + ground(h), 4)


def donotlookdown():
    """He had said that he would only go if they got him a longer pole, and they have got him a longer pole."""
    h = span(4) / 2; s = []; rope = lambda x: 40 + 130 * (abs(x + 20) / 940) ** 1.1
    # the rope across everything, low in the middle; the hippopotamus on it on two feet, tutu, parasol, the pole
    s += many(line((a, rope(a)), (b, rope(b)), w=17) for a, b in ((x, x + 90) for x in range(-942, 940, 90)))
    s += soft((-240, 430), (-270, 300), (-200, 200), (-60, 170), (100, 190), (200, 290), (180, 430), w=18) + soft((-240, 430), (-200, 540), (-120, 590), w=17) + soft((180, 430), (170, 530), (110, 590), w=17) + many(line((x, 180), (x + d, 46), w=17) + line((x + 90, 180), (x + 90 + d, 46), w=17) + line((x + d, 46), (x + 90 + d, 46), w=15) for x, d in ((-160, 20), (20, 10)))
    s += soft((-120, 590), (-160, 700), (-120, 810), (0, 850), (120, 810), (150, 700), (110, 590), w=17) + soft((-140, 640), (-250, 590), (-260, 480), (-140, 440), (20, 430), (170, 450), (240, 510), (230, 600), (130, 640), w=17) + many(ringed(e * 70 - 5, 570, 18, 11, 9) for e in BOTH) + soft((-170, 500), (-10, 470), (160, 510), w=13) + many(line((-5 + e * 80, 480), (-5 + e * 80, 440), (-5 + e * 50, 440), (-5 + e * 50, 476), w=11) for e in BOTH) + eye(-66, 740, 34, 0, -12) + eye(60, 740, 34, 0, -12) + many(ringed(-4 + e * 116, 850, 34, 13, 10) for e in BOTH)
    s += soft((-300, 300), (-370, 230), (-310, 200), (-250, 240), (-200, 180), (-120, 220), (-40, 170), (50, 220), (130, 180), (190, 240), (270, 200), (310, 250), (240, 310), w=13) + line((-930, 330), (930, 380), w=16) + ringed(-920, 330, 24, 12, 9) + ringed(920, 380, 24, 12, 9) + soft((-240, 400), (-340, 420), (-380, 350), w=15) + soft((190, 400), (300, 440), (350, 370), w=15)
    # a bird on one end of the pole and a feather coming down on to the other; the crowd a long way below with a sheet; the poles; the small person in front who has let go of the bell
    s += gull(-830, 420, 1.9) + soft((720, 700), (780, 620), (760, 540), (700, 600), closed=True, w=12) + line((720, 700), (750, 520), w=9) + many(line((x, -868), (x, 200), w=17) + line((x + 44, -868), (x + 44, 200), w=17) + many(line((x, y), (x + 44, y), w=9) for y in range(-800, 200, 80)) for x in (-930, 880))
    s += many(put(man(.3, UP), x, -868, 4.4) for x in (-430, -330)) + many(put(man(.3, UP), x, -868, 4.4, flip=True) for x in (330, 430)) + soft((-370, -540), (-160, -640), (160, -640), (370, -540), w=15) + soft((-320, -520), (-140, -590), (140, -590), (320, -520), w=10) + many(put(cat(1.0), x, -868, 2.2) for x in (-740, -620)) + many(put(cat(1.0), x, -868, 2.2, flip=True) for x in (620, 740)) + put(mouse(1.0), 0, -868, 2.6)
    s += many(soft((x, 1000), (x + 60, 930), (x + 120, 1000), w=12) for x in range(-942, 900, 120)) + many(star(x, y, 26) for x, y in ((-560, 760), (-700, 620), (440, 780), (560, 600), (-560, -60), (-300, -240), (260, -200), (620, -120), (0, -320), (-700, -400), (680, -440)))
    return tall(s + ground(h), 4)


def thatisnotthebell():
    """They only wanted to come in out of the rain, and it is the third time today."""
    h = span(4) / 2; s = []
    # the bough, the monkey sat on it, his face all down one side, and his tail straight down in a pull with a tassel; everybody on the end of it
    s += soft((-942, 420), (-500, 380), (0, 400), (500, 360), (942, 420), w=19) + soft((-942, 300), (-500, 290), (0, 310), (500, 270), (942, 300), w=17) + many(soft((x, 380), (x + 50, 350), (x + 110, 370), w=9) for x in range(-880, 860, 170)) + many(soft((x, y), (x + a, y + 100), (x + a + 90, y + 90), (x + 70, y + 10), closed=True, w=12) for x, y, a in ((-820, 440, 0), (-640, 430, 30), (600, 420, 20), (760, 440, -10)))
    s += soft((-190, 420), (-240, 540), (-200, 690), (-110, 740), w=18) + soft((190, 420), (240, 540), (200, 690), (110, 740), w=18) + soft((-110, 740), (-180, 830), (-140, 950), (0, 990), (140, 950), (180, 830), (110, 740), (0, 710), closed=True, w=17) + many(ringed(e * 220, 860, 52, 14, 12) + ringed(e * 220, 860, 24, 9, 9) for e in BOTH) + soft((0, 910), (-70, 950), (-120, 880), (-80, 800), (0, 770), (80, 800), (120, 880), (70, 950), closed=True, w=12) + eye(-50, 890, 28, 6, -12) + eye(50, 890, 28, -6, -12) + many(line((e * 90, 960), (e * 20, 934), w=11) for e in BOTH) + soft((-50, 780), (0, 806), (50, 780), w=12) + many(ringed(e * 12, 838, 6, 8, 6) for e in BOTH)
    s += many(soft((e * 210, 670), (e * 320, 560), (e * 230, 450), (e * 300, 400), w=17) + soft((e * 60, 430), (e * 160, 330), (e * 130, 200), w=17) + soft((e * 130, 200), (e * 210, 180), (e * 220, 140), (e * 100, 140), closed=True, w=14) for e in BOTH) + soft((-90, 500), (0, 470), (90, 500), w=12) + soft((-20, 330), (-26, 100), (-14, -200), (-20, -430), w=16) + soft((26, 330), (20, 100), (32, -200), (24, -430), w=16) + ringed(2, -470, 44, 14, 12) + many(line((2 + 14 * i, -510), (2 + 26 * i, -610), w=9) for i in range(-3, 4))
    # the pig and the small one who are pulling; the sign beside it that says so, with an arrow; the door and its real bell, which is on the other side; the rain
    s += put(man(.4, UP), -110, -868, 4.4) + put(man(.4, UP), 130, -868, 3.8, flip=True) + line((-600, -868), (-600, 60), (-300, 60), (-300, -868), w=16) + ringed(-350, -400, 18, 10, 9) + box(-560, -300, -340, 0, 12) + line((-450, -300), (-450, 0), w=9) + line((-560, -150), (-340, -150), w=9) + box(-560, -780, -340, -520, 11) + line((-720, -300), (-720, -180), w=11) + soft((-780, -300), (-760, -200), (-720, -170), (-680, -200), (-660, -300), w=14) + line((-790, -300), (-650, -300), w=13) + ringed(-720, -330, 17, 10, 8) + soft((-720, -350), (-730, -430), (-710, -500), w=9)
    s += box(320, -330, 720, -90, 15) + line((640, -210), (400, -210), w=13) + line((460, -150), (400, -210), (460, -270), w=13) + line((520, -330), (520, -868), w=14) + put(cat(1.0), 800, -868, 3.0, flip=True) + soft((640, -520), (800, -420), (940, -520), w=14) + line((640, -520), (940, -520), w=11) + line((790, -440), (790, -700), w=10) + many(line((x, y), (x - 16, y - 70), w=8) for x, y in ((-880, 200), (-780, 100), (-860, -40), (-240, 120), (-160, -60), (200, 40), (300, 160), (460, 80), (620, 180), (780, 60), (880, 180), (860, -120), (-240, -260), (-900, -500), (-800, -640)))
    s += many(star(x, y, 26) for x, y in ((-520, 820), (-760, 760), (520, 840), (760, 700)))
    return tall(s + ground(h), 4)


def maybetheshallowend():
    """He was the only one who had not heard about the weather."""
    h = span(4) / 2; s = []
    # the tower, its ladder, its three boards, and right at the end of the top one a penguin in goggles, looking over
    s += line((-900, -560), (-900, 560), w=17) + line((-640, -560), (-640, 560), w=17) + many(line((-900, y), (-640, y + 200), w=10) + line((-640, y), (-900, y + 200), w=10) for y in (-540, -160, 220)) + many(line((-930, y), (b, y), w=17) + line((-930, y - 34), (b, y - 14), w=13) + line((b, y), (b, y - 14), w=11) for y, b in ((560, 180), (190, -220), (-190, -360))) + line((-900, 560), (-900, 760), (-420, 760), w=12) + many(line((x, 560), (x, 760), w=9) for x in (-740, -580, -420)) + ladder(-600, -560, -600, 560, 16, 70)
    s += penguin(70, 566, 2.5) + ringed(100, 896, 34, 9, 13) + line((66, 900), (-16, 910), w=12) + many(soft((70 + e * 130, 740), (70 + e * 210, 700), (70 + e * 230, 640), w=15) for e in BOTH) + many(line((250, 860 - 30 * i), (300, 850 - 34 * i), w=9) for i in range(3))
    # the pool, frozen: a hole with a fish looking out, a duck on her back, two skating; a stove and a man asleep; the thermometer; icicles from the boards; everybody else in scarves with cards
    s += line((-942, -560), (942, -560), w=18) + many(line((a, -560), (b, -640), (c, -720), w=9) for a, b, c in ((-560, -500, -600), (-300, -340, -260), (380, 330, 420), (700, 760, 690))) + soft((-60, -560), (-90, -620), (0, -650), (160, -650), (230, -610), (200, -560), w=15) + soft((20, -600), (60, -470), (150, -460), (190, -540), (170, -620), w=14) + ringed(130, -510, 13, 11, 8) + line((186, -530), (150, -540), w=9) + many(soft((x, -780), (x + 40, -760), (x + 80, -780), (x + 120, -760), w=9) for x in (-860, -520, -160, 240, 600))
    s += many(put(man(.8, OUT), x, -550, 3.4, flip=f) + line((x - 60, -556), (x - 6, -556), w=9) for x, f in ((420, False), (760, True))) + many(line((x, y), (x + 12, y - 90), (x + 24, y), w=10) for x, y in ((-560, 526), (-460, 528), (-300, 532), (-160, 536), (-20, 540), (100, 542), (-420, 160), (-300, 166), (-500, -214), (-420, -212)))
    s += line((420, 60), (420, 560), w=14) + line((500, 60), (500, 560), w=14) + arc(460, 560, 40, 0, math.pi, 8, 14) + ringed(460, 10, 62, 15, 13) + line((460, 60), (460, 130), w=18) + many(line((500, y), (540, y), w=9) for y in range(140, 560, 60)) + line((460, -52), (460, -120), w=12) + box(640, -40, 900, 180, 14) + many(star(770 + dx, 70, 60) for dx in (0,)) + line((770, -40), (770, -200), w=12)
    s += many(star(x, y, r) for x, y, r in ((-700, 880, 30), (-300, 900, 34), (420, 860, 34), (640, 700, 30), (820, 860, 26), (800, 420, 34), (660, 320, 22), (220, 300, 30), (60, 100, 26), (-60, 380, 22), (260, -60, 30), (120, -260, 24)))
    return tall(s + ground(h), 4)


BOTHLACESATONCE = {
    "Bothlacesatonce": bothlacesatonce, "Onelongone": onelongone, "Pleasedonottouchhim": pleasedonottouchhim, "Onlyasfarasthewall": onlyasfarasthewall, "Shewillneverguess": shewillneverguess,
    "Ohhesover": ohhesover, "Sheisnotdoingit": sheisnotdoingit, "Donotlookdown": donotlookdown, "Thatisnotthebell": thatisnotthebell, "Maybetheshallowend": maybetheshallowend,
}
