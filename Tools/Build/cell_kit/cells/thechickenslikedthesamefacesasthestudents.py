"""Pick a face. Go on. She has picked you! She has picked YOU.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thechickenslikedthesamefacesasthestudents"
SEED = 4277
NAME = "They Showed Her the Film Star and Then They Showed Her Sir"
DESCRIPTION = "There were some faces, and somebody had made them on a computer, and you could make one a bit more like a lady and a bit more like a man. And there was a chicken. And there were four hens and there were two cockerels. And they had a little window to look at. And there was a face, and if you pecked the right face then there was corn. And then they turned it off, and they showed them all of the faces, all in a row. And they wanted to see which one she would peck. And she went along the row and she put her head on one side. And she pecked one. And she pecked it again. And then they got some students, and they said, which one of these would you go to the pictures with. And they went along the row. And it was the same one! It was exactly the same one. And everybody went quiet. And there was one student, and he was the one with the ears. And he went and stood in front of the chicken, just to see. And she looked at him, with one eye, and then with the other eye. And she walked off. And he said, well, she is only a chicken. And he did not have any chips that night."
SUBJECT = "Chickens prefer beautiful humans, Stockholm 2002, hens peck at average faces, Ig Nobel interdisciplinary research 2003"
ORIGIN = {
    "maker": "a hen, for some corn",
    "today": "that one",
    "needs": "the one with the ears",
}
CORN, FRAME, HEN = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, rod, disc, hd = on(w, "ball", "rod", "disc", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # those are the faces, they are all in a row, and the core is the film star
    FY = -800; PF = "those are the faces and there is one of everybody"; PS = "and those are the frames"
    def hen(c, f, k, part, C, down=0.0):
        s_ = W.unit(np.cross(UP, f)); ball(c, P(84, 74, 84) * k, C, part, max(22, 34 * k), 13, lambda v: W.BLUE if v @ f > 0.66 else C, None); n0 = c + UP * 50 * k + f * 54 * k; h = c + UP * (128 - 90 * down) * k + f * (72 + 50 * down) * k; tube(w, [n0, (n0 + h) / 2, h], [38 * k, 32 * k, 27 * k], C, part, 8, 32); ball(h + UP * 14 * k, P(38, 40, 38) * k, C, part, max(18, 21 * k), 12, None, None); h = h + UP * 14 * k; fill(w, h + f * 52 * k, UP, f, (20 * k, 18 * k, 34 * k), CORN, part, 446, 1130); [fill(w, h + UP * (50 - 5 * abs(m)) * k + f * 20 * m * k, s_, W.unit(UP + f * m * 0.3), (17 * k, 13, 34 * k), FRAME, part, 446, 1130) for m in (-1, 0, 1)]; [fill(w, h + s_ * e * 38 * k + f * 16 * k + UP * 6 * k, s_ * e, UP, (15, 14, 16), FRAME, part, 446, 1130) for e in (-1, 1)]
        [fill(w, c - f * (84 + 24 * m) * k + UP * (40 + 38 * m) * k + s_ * z * 26 * k, W.unit(UP + f), W.unit(UP - f * 0.6 + s_ * z * 0.2), (26 * k, 13, 52 * k), W.BLUE if m else C, part, 446, 1130) for m in range(3) for z in (-1, 0, 1)]; [[fill(w, c + s_ * e * 86 * k - f * (10 + 26 * m) * k + UP * (12 - 12 * m) * k, s_ * e, W.unit(f - UP * 0.2), (54 * k - 8 * m, 13, 44 * k), W.BLUE if m == 1 else C, part, 446, 1130) for m in range(2)] for e in (-1, 1)]; [rod(c + s_ * e * 30 * k - UP * 60 * k, c + s_ * e * 30 * k - UP * 104 * k, 15 * k, CORN, part, 30) for e in (-1, 1)]
    for g in range(9):
        a = math.radians(-8 + 24.5 * g); o = P(math.cos(a), math.sin(a), 0); t_ = P(-math.sin(a), math.cos(a), 0); q = o * 760 + P(0, 40, -40); best = g == 4; R = 128 if not best else 150; n_ = W.unit(P(0, 0, -1) - o * 0.12)
        for m in range(14): b = math.tau * (m + 0.5) / 14; fill(w, q + (X * math.cos(b) + UP * math.sin(b) * 1.15) * R, n_, W.unit(-X * math.sin(b) + UP * 1.15 * math.cos(b)), (34, 28, math.tau * R / 14), CORN if best and m % 2 else FRAME, PS, 446, 1130)
        disc(q + Z * 14, n_, R - 26, (HEN, CORN)[g % 2] if not best else FRAME, PF, 44, 13); hd(q - Z * 40, 62 if not best else 76, n_, W.BLUE, (FRAME, HEN, CORN, FRAME, HEN, CORN, HEN, FRAME, CORN)[g], PF, (0, 1.0, 0.5, 0, 1.2, 0, 0.8, 0, 0.6)[g])
        if g in (1, 6): [disc(q - Z * 40 + X * e * 84, n_, 32, W.BLUE, PF, 20, 12) for e in (-1, 1)]
    # those are the hens and that is the one who is choosing
    hen(P(-90, FY + 180, -740), W.unit(P(0.6, 0.0, -0.8)), 1.45, "that is her and she has picked one", HEN); hen(P(-370, FY + 130, -620), W.unit(P(0.2, 0, -1)), 1.05, "those are the other three and that is a cockerel", CORN); hen(P(430, FY + 130, -560), W.unit(P(-0.7, 0, -0.7)), 1.05, "those are the other three and that is a cockerel", CORN, 1.0)
    for g in range(6): a = math.radians(6 + 34 * g); q = P(math.cos(a) * 790, FY + 130, math.sin(a) * 770); hen(q, W.unit(P(-math.cos(a), 0, -math.sin(a))), 1.1, "those are the other three and that is a cockerel", (HEN, CORN)[g % 2], 0.0 if g % 2 else 1.0)
    PM = "that is the one with the ears and he is only asking"; c = P(220, FY + 10, -770); f = W.unit(P(-0.8, 0, -0.6)); s_ = np.cross(UP, f); man(w, c, UP, f, FRAME, 1.8, ((0.5, 0.2), (0.5, 0.2)), 0.0, part=PM); h = c + UP * 353; hd(h, 51, W.unit(f - UP * 0.3), W.BLUE, CORN, PM); [disc(h + s_ * e * 74, W.unit(f + s_ * e * 0.4), 36, W.BLUE, PM, 20, 12) for e in (-1, 1)]
    [ball(P(60 + 60 * math.cos(m * 2.4) * (m / 16) ** 0.5 * 1.6, FY + 16, -850 + 60 * math.sin(m * 2.4) * (m / 16) ** 0.5), P(13, 11, 13), CORN, "and that is the corn", 12, 11, None, None) for m in range(16)]

    floors.lay(w, "planks", FY - 6, "and that is the floor and it is a bit scratched", HEN, CORN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are the faces and there is one of everybody", "that is her and she has picked one", "that is the one with the ears and he is only asking", "and that is the corn")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "faces": eye([-60, 160, -1950], [0, 60, 0], 94),
    "hen": eye([0, -330, -1850], [0, -540, -760], 52),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Festmasks", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("BarnOwl", "Charge", 4), ("Wisp", "Mass", 4), ("Tomopteris", "Time", 4), ("Platypus", "Charge", 3), ("Opabinia", "Space", 4))]
HIVES = []
