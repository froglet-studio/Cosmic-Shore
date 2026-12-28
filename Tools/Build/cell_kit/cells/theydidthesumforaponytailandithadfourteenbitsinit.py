"""Hold still, there is a tangle. Now. Which way will it swing?
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theydidthesumforaponytailandithadfourteenbitsinit"
SEED = 4328
NAME = "It Is Called the Rapunzel Number and It Is a Real One"
DESCRIPTION = "And nobody knew why it is that shape. And it is all hairs, and there are a hundred thousand of them, and every one of them is going its own way and they are all a bit bent. And together they make a tail! And it goes out and then it goes down and then it goes in to a point. And a man in the olden days wondered about it, and he drew one next to some water. And then it was five hundred years. And then there was a shampoo shop who wanted to know, and they asked some professors. And they got a box of ponytails. And they hung them all up in a row, and they cut a bit off, and they measured, and they cut a bit more off. And it is the weight, and it is the bending, and it is all the hairs saying move up. And they wrote it in one line. And there is a number in it for how long it has to be before it gives in, and it is called after the lady in the tower. And they got a prize, and somebody sang at them. And there was a girl in the front row with a ponytail, and she did not know what she was sitting under."
SUBJECT = "Shape of a ponytail and the Rapunzel number, statistical physics of hair 2012, Ig Nobel physics prize"
ORIGIN = {
    "maker": "a hundred thousand hairs who could not agree",
    "today": "a ribbon",
    "needs": "a shampoo shop with a question",
}
HAIR, RIBBON, DARK = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    rod, hd, spin = on(w, "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the tail and it goes out and then down and then in to a point, and the core is in there with it like a nut
    FY = -800; PH = "those are the hairs and they are all a bit bent"
    for k in range(9):
        for e in (-1, 1):
            B = 500 + 46 * k; z = 40 * math.sin(k * 2.1) + 20 * e; C = W.BLUE if k % 4 == 3 else DARK if k % 4 == 1 else HAIR; pts = [P(e * (18 + 13 * k + (B - 18) * math.sin(math.pi * min(1, t * 1.02)) ** 0.82 * (1 - 0.1 * t)), 740 - 1390 * t + 26 * math.sin(6 * t + k), z) for t in np.linspace(0, 1, 26)]
            for a, b in zip(pts, pts[1:]):
                q = (a + b) / 2
                if np.linalg.norm(q) > 466 and np.linalg.norm(q) < 1090: fill(w, q, P(0, 0, -1), W.unit(b - a), (32, 22, np.linalg.norm(b - a) * 0.95), C, PH, 446, 1130)
    # that is the ribbon and it is what holds it on, and those are the ends
    PR = "that is the ribbon and it is holding all of them"; [fill(w, P(-105 + 70 * i, 800 + 52 * m, -40), P(0, 0, -1), X, (48, 40, 64), W.BLUE if m == 1 else RIBBON, PR, 446, 1130) for i in range(4) for m in range(3)]
    for e in (-1, 1): [fill(w, P(e * (190 + 62 * i), 850 + (j_ - (1 + i) / 2) * 60, -50), P(0, 0, -1), UP, (58, 20, 56), RIBBON if (i + j_) % 4 else W.BLUE, "and that is the bow", 446, 1130) for i in range(5) for j_ in range(2 + i)]
    # that is the row of them on the pegs, and that is the professor with the scissors and that is the one with the ruler
    PW = "those are the ones that they hung up in a row"; [rod(P(-470 + 235 * m, FY + 330, -640 - 40 * (m % 2)), P(-235 + 235 * m, FY + 330, -640 - 40 * ((m + 1) % 2)), 18, DARK, "and that is the rail with the pegs on", 60) for m in range(4)]
    for g in range(4): c = P(-350 + 235 * g, FY + 300, -665); L = 250 - 42 * g; spin(c - UP * L, [(0, 12), (L * 0.3, 44), (L * 0.7, 56), (L * 0.94, 24)], PW, lambda m, a, i, g=g: W.BLUE if i % 4 == 0 else (HAIR, DARK)[g % 2], 30, 12); fill(w, c + UP * 4, UP, X, (44, 18, 60), RIBBON, PW, 446, 1130)
    PM = "that is the professor and he has cut a bit off"; c = P(-370, FY + 14, -700); f = W.unit(P(0.9, 0.1, 0.1)); man(w, c, UP, W.unit(P(0.9, 0, 0.1)), RIBBON, 1.7, ((0.8, 1.2), (0.7, 0.9)), 0.0, part=PM); hd(c + UP * 332, 49, f, W.BLUE, DARK, PM); [rod(c + P(90, 230, e * 12), c + P(200, 250 + e * 34, 0), 13, DARK, "and those are the scissors", 50) for e in (-1, 1)]
    PG = "that is the girl and she does not know what she is sitting under"; c = P(420, FY + 14, -730); f = W.unit(P(0.3, 0, 0.9)); spin(c, [(0, 110), (110, 76), (210, 54), (240, 26)], PG, lambda m, a, i: RIBBON if i % 4 else W.BLUE, 38, 12); hd(c + UP * 298, 54, f, W.BLUE, HAIR, PG); tube(w, [c + P(-10, 330, -60), c + P(-30, 320, -130), c + P(-30, 210, -170), c + P(-10, 110, -150)], [22, 36, 32, 12], HAIR, "and that is her own one and it is going the same way", 7, 34)
    PO = "those are the people who sang at them"
    for g in range(8): a = math.radians(6 + 24 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * 800 + UP * (FY + 14); spin(c, [(0, 100), (130, 80), (230, 56), (262, 26)], PO, lambda m, a, i, g=g: W.BLUE if i % 5 == 0 else (DARK, RIBBON)[g % 2], 40, 12); hd(c + UP * 322, 52, -o, W.BLUE, (HAIR, DARK, RIBBON)[g % 3], PO, 1.5)

    floors.lay(w, "scales", FY - 6, "and that is the floor and it wants sweeping", DARK, RIBBON)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the ribbon and it is holding all of them", "and that is the bow", "and that is her own one and it is going the same way", "and those are the scissors", "that is the girl and she does not know what she is sitting under", "that is the professor and he has cut a bit off")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tail": eye([-60, 160, -1950], [0, 100, 0], 98),
    "row": eye([0, -330, -1850], [0, -560, -680], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Nautilus", "membrane": "Icicles", "cytoplasm": ("Feather", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("LaceBug", "Charge", 4), ("Lampris", "Space", 4), ("Caprella", "Charge", 4), ("Casuarius", "Mass", 2), ("Quetzal", "Time", 4))]
HIVES = []
