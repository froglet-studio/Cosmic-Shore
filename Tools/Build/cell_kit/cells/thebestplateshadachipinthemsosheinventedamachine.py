"""If nobody else is going to do it, I shall do it myself!
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thebestplateshadachipinthemsosheinventedamachine"
SEED = 4253
NAME = "She Never Once Did the Washing Up and She Was Cross"
DESCRIPTION = "She had got some plates, and they were three hundred years old, and they had come on a ship. And she had parties. And afterwards they did the washing up in the kitchen, and it went, chink. And there was a chip. And the next time there was another chip. And she said, right, I will do it. And she did it for one day. And she did not like it. And she said, if nobody else is going to invent a machine then I shall. And she got a cup, and she measured it. And she got a saucer. And then her husband died, and there was no money, there was only bills. And she went in the shed. And there was a man who mended trains and he helped, and he had got big hands and she had got a small voice, and it was her voice that they did. And there was a copper pot, and there was a wheel in it, and there was a little wire bed for every plate, and one for every cup. And it went round, and the water went, whoosh. And it was the first one that threw the water at them and it did not scrub. And she had to go across the hall of a hotel, all by herself, to ask, and ladies did not. And she said that it was a mile wide. And then there was a big fair, and there were nine of them, and they did all the plates for everybody, and they got a prize. And they came out and they were hot and they were shiny. And she picked up one. And she looked all the way round the edge."
SUBJECT = "Dishwasher, Josephine Cochrane 1886, chipped heirloom china, wire racks in a copper boiler, World's Fair Chicago 1893"
ORIGIN = {
    "maker": "a lady who had one chip in one plate",
    "today": "if nobody else is going to do it",
    "needs": "somebody who is good with trains",
}
PLATES, WATER, COPPER = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the copper pot, and the core is the water going whoosh
    FY = -800; PP = "that is the machine and it is a copper pot"
    spin(P(0, 0, 0), [(-560, 520), (-520, 640), (-200, 700), (40, 700), (48, 748), (90, 748)], PP, lambda m, a, i: None if math.sin(a) < -0.45 and 1 <= m <= 2 else W.BLUE if m == 4 or i % 8 == 0 else COPPER, 62, 15); disc(P(0, -556, 0), UP, 520, COPPER, PP, 66, 14)
    # that is the wheel, those are the plates, they have each got a little wire bed
    PL = "those are the plates and they have each got a bed"
    for t in range(3):
        y = (-330, 150, 440)[t]; r = (560, 580, 500)[t]; n = (12, 13, 11)[t]
        for g in range(n):
            a = math.tau * (g + 0.5 * t) / n; o = P(math.cos(a), 0, math.sin(a))
            if o[2] < -0.45 and t < 2: continue
            c = o * r + UP * y; n_ = W.unit(P(-o[2], 0, o[0]) + UP * 0.25); disc(c, n_, 104, PLATES, PL, 34, 14, lambda q: W.BLUE if 0.6 < q < 0.9 else PLATES)
        k = round(math.tau * (r + 20) / 56); [fill(w, P(math.cos(b), 0, math.sin(b)) * (r + 10) + UP * (y - 126), UP, P(-math.sin(b), 0, math.cos(b)), (20, 16, 53), COPPER, "and that is the wire and she measured it", 446, 1130) for i in range(k) for b in [math.tau * i / k] if t == 2 or math.sin(b) > -0.5]
    # that is the water and it goes whoosh
    PW = "and that is the water and it goes whoosh"
    for g in range(7):
        a0 = math.tau * g / 7
        for m in range(17):
            a = a0 + 0.20 * m; y = -480 + 74 * m; r = 480 + 14 * math.sin(m) if abs(y) < 300 else 470 + 0.3 * (abs(y) - 300); o = P(math.cos(a), 0, math.sin(a))
            if o[2] < -0.55 and abs(y) < 420: continue
            fill(w, o * r + UP * y, o, W.unit(P(-o[2], 0.72, o[0])), (46 - 1.6 * m, 16, 100), W.BLUE if m % 4 == 3 else WATER, PW, 446, 1130)
    # that is her, she is looking all the way round the edge, that is the man who mends trains
    PJ = "that is her and she is looking for a chip"; c = P(-240, FY + 10, -740); f = W.unit(P(0.25, 0, -1)); s_ = np.cross(UP, f); spin(c, [(0, 190), (90, 160), (200, 92), (330, 74), (370, 38)], PJ, lambda m, a, i: W.BLUE if m == 0 or i % 5 == 0 else WATER, 40, 12); h = c + UP * 432; hd(h, 58, f, W.BLUE, COPPER, PJ); ball(h + UP * 68, P(40, 34, 40), COPPER, PJ, 24, 12, None, None)
    tube(w, [c - s_ * 72 + UP * 316, c - s_ * 140 + f * 40 + UP * 320, c - s_ * 120 + f * 90 + UP * 400], [24, 21, 17], WATER, PJ, 7, 34); disc(c - s_ * 124 + f * 116 + UP * 486, W.unit(f + s_ * 0.3), 82, PLATES, "and that is the plate and it is three hundred years old", 28, 14, lambda q: W.BLUE if 0.6 < q < 0.9 else PLATES)
    PM = "that is the man who mends trains and he has got big hands"; c = P(140, FY + 10, -800); f = W.unit(P(-0.2, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, COPPER, 1.8, ((0.8, 0.5), (0.6, 0.0)), 0.0, part=PM); hd(c + UP * 353, 50, f, W.BLUE, PLATES, PM); q = c + f * 126 - s_ * 80 + UP * 280; rod(q - UP * 60, q + UP * 90, 22, W.BLUE, "and that is his spanner", 36); [fill(w, q + UP * 118 + s_ * e * 26, f, W.unit(UP + s_ * e * 0.3), (18, 22, 50), W.BLUE, "and that is his spanner", 446, 1130) for e in (-1, 1)]
    # that is the shed, those are the bills, and those are the ladies who said it was a long way across the hall
    PB = "and those are the bills"
    for g in range(16): c = P(330 + 40 * (g % 4), FY + 20 + 15 * (g // 4) , -730 + 26 * ((g * 3) % 4)); fill(w, c, UP, W.unit(P(1, 0, 0.5 * math.sin(g * 2.1))), (50, 11, 38), W.BLUE if g % 2 else PLATES, PB, 446, 1130)
    PS = "those are the ones in the kitchen and it went chink"
    for g in range(9):
        a = math.radians(-26 + 29 * g); c = P(math.cos(a) * 830, FY + 10, math.sin(a) * 810); f = P(-math.cos(a), 0, -math.sin(a)); man(w, c, UP, f, (WATER, COPPER)[g % 2], 1.45, ((0.8, 0.5), (0.8, 0.5)), 0.0, part=PS); hd(c + UP * 284, 41, f, W.BLUE, (COPPER, PLATES)[g % 2], PS); [disc(c + f * 104 + UP * (196 + 18 * m), UP, 52, PLATES if m % 2 else W.BLUE, PS, 28, 11) for m in range(4)]
    # and that is the fair and that is the big wheel, and that is the prize
    PF = "and that is the fair and there is a big wheel"; c = P(0, 700, 480); R = 250
    [fill(w, c + P(math.cos(b), math.sin(b), 0) * R, P(math.cos(b), math.sin(b), 0), P(-math.sin(b), math.cos(b), 0), (40, 18, math.tau * R / 26 * 0.93), PLATES if m % 2 else W.BLUE, PF, 446, 1130) for m in range(26) for b in [math.tau * m / 26]]; [fill(w, c + P(math.cos(b), math.sin(b), 0) * (40 + 44 * m), Z, P(math.cos(b), math.sin(b), 0), (12, 12, 40), COPPER, PF, 446, 1130) for g in range(12) for b in [math.tau * g / 12] for m in range(5)]
    q = P(560, FY + 20, -560); PZ = "and that is the prize"; spin(q, [(0, 74), (30, 74), (40, 20), (110, 20), (130, 66), (220, 84)], PZ, lambda m, a, i: W.BLUE if i % 4 == 0 else COPPER, 32, 12); [tube(w, [q + X * e * 80 + UP * 205, q + X * e * 130 + UP * 190, q + X * e * 74 + UP * 140], [13, 13, 13], COPPER, PZ, 6, 30, th=11) for e in (-1, 1)]

    floors.lay(w, "planks", FY - 6, "and that is the shed", WATER, PLATES)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is her and she is looking for a chip", "and that is the plate and it is three hundred years old", "that is the man who mends trains and he has got big hands", "and that is his spanner", "and that is the prize")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pot": eye([-60, 160, -1950], [0, 0, 0], 92),
    "her": eye([-60, -330, -1850], [-90, -550, -760], 50),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Chandeliers", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Mass", 4), ("Raphus", "Space", 4), ("Chameleon", "Charge", 2), ("Babirusa", "Time", 4), ("Mouse", "Mass", 4))]
HIVES = []
