"""Do not take off the cloth! Leave it! Look at that one!
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "heputaclothononejarandthefliescouldnotgetin"
SEED = 4261
NAME = "The Flies Were Very Cross and They Sat on the Roof of It"
DESCRIPTION = "If you leave a bit of meat then it turns into maggots. And everybody said so. And they said that if you leave a shirt then it turns into mice, and if you leave some mud then it turns into frogs, and nobody has to have a mummy frog at all. And there was a doctor and he was called Francesco, and he wrote poems about wine. And he got some jars. And he put in a fish, and a bit of veal, and an eel, and there was a snake because he had one. And half of them were open. And half of them had got a cloth on, and it was a very thin one, a lady's one, and it was tied with a bow. And then he waited and you would not want to live next door. And there were flies. And they went in the open ones and they had a lovely time. And they went to the other ones. And they went, bonk. And they walked up and down on the cloth. And they could smell it. And they looked in, with all of those eyes, and there it was. And one of them laid an egg on the roof. And in the open ones there were maggots, and they were dancing. And in the other ones there was just some very old fish. And he said, it is flies. It was always flies. And he put his hat on and he went to tell everybody, and nobody would stand near him. And he went to see the Duke. And there was one on his shoulder."
SUBJECT = "Francesco Redi 1668, meat in jars with gauze, maggots come from flies, spontaneous generation disproved"
ORIGIN = {
    "maker": "some meat that turned into flies, everybody said so",
    "today": "bonk",
    "needs": "a very long bath",
}
FLY, CLOTH, JARS = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, hd, spin = on(w, "ball", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the jar and that is the cloth, and the core is the dinner and they can smell it
    FY = -800; PJ = "that is the jar and he tied the lid on with a bow"
    spin(P(0, 0, 0), [(-700, 300), (-690, 560), (-600, 620), (300, 620), (380, 560)], PJ, lambda m, a, i: None if math.sin(a) < -0.60 and m == 2 else W.BLUE if i % 6 == 0 else JARS if (m != 2 or i % 3 == 0) else None, 62, 15)
    PC = "that is the cloth and it is a very thin one"
    for g in range(30): a = math.tau * g / 30; [fill(w, P(math.cos(a) * r, y, math.sin(a) * r), W.unit(P(math.cos(a) * 0.35, 1, math.sin(a) * 0.35)), P(math.cos(a), -0.30, math.sin(a)) / 1.044, (15, 13, 56), CLOTH, PC, 446, 1130) for m in range(10) for r in [60 + 60 * m] for y in [565 - 0.00040 * r * r - 0.05 * r]]
    for t in range(1, 11): r = 60 * t + 6; y = 578 - 0.00040 * r * r - 0.05 * r; k = max(10, round(math.tau * r / 52)); [fill(w, P(math.cos(b) * r, y, math.sin(b) * r), UP, P(-math.sin(b), 0, math.cos(b)), (15, 11, math.tau * r / k * 0.9), W.BLUE if t % 5 == 0 else CLOTH, PC, 446, 1130) for i in range(k) for b in [math.tau * i / k]]
    for g in range(34): a = math.tau * g / 34; [fill(w, P(math.cos(a), 0, math.sin(a)) * (660 + 26 * m + 14 * (g % 2)) + UP * (360 - 60 * m), W.unit(P(math.cos(a), 0.4, math.sin(a))), W.unit(P(math.cos(a) * 0.4, -1, math.sin(a) * 0.4)), (112, 13, 56), CLOTH if (g + m) % 5 else W.BLUE, "and that is the edge of it", 446, 1130) for m in range(3)]
    for e in (-1, 1): [fill(w, P(e * (70 + 62 * math.cos(b)), 350 + 60 * math.sin(b), -715), Z, P(-math.sin(b) * e, math.cos(b), 0), (20, 26, 38), FLY, "and that is the bow", 446, 1130) for i in range(10) for b in [math.tau * i / 10]]; [fill(w, P(e * (30 + 26 * m), 270 - 46 * m, -712), Z, W.unit(P(e * 0.5, -1, 0)), (26, 14, 48), FLY, "and that is the bow", 446, 1130) for m in range(4)]
    # that is the fly, she is very cross and she has gone bonk
    PF = "that is the fly and she went bonk"; b0 = P(60, 790, 60); d = W.unit(P(-0.75, -0.1, -0.65)); s_ = W.unit(np.cross(UP, d))
    ball(b0 - d * 190 + UP * 10, P(150, 118, 150), FLY, PF, 42, 14, lambda v: W.BLUE if int((v @ d + 1) * 5) % 2 else FLY, None); ball(b0, P(118, 108, 118), FLY, PF, 40, 14, None, None); h = b0 + d * 185 - UP * 10; ball(h, P(74, 74, 74), JARS, PF, 32, 13, None, None)
    for e in (-1, 1):
        ball(h + s_ * e * 74 + d * 26 + UP * 22, P(66, 74, 66), CLOTH, "and that is one of all of her eyes", 25, 15, lambda v: W.BLUE if v[1] > 0.85 else CLOTH, None)
        for m in range(6):
            for j_ in range(3): t = m / 5; fill(w, b0 - d * (20 + 74 * m) + s_ * e * (70 + 44 * m * 0.7 + (j_ - 1) * 54 * math.sin(math.pi * (0.2 + 0.7 * t))) + UP * (120 + 14 * m), W.unit(UP + d * 0.2), -d, (50 * math.sin(math.pi * (0.2 + 0.7 * t)) + 6, 11, 70), JARS if (m + j_) % 3 else W.BLUE, "and those are her wings", 446, 1130)
        for m, x in enumerate((90, 0, -100)): q = b0 + d * x + s_ * e * 90 - UP * 40; tube(w, [q, q + s_ * e * 100 + UP * 40 + d * (1 - m) * 40, q + s_ * e * 160 - UP * 70 + d * (1 - m) * 70, q + s_ * e * 190 - UP * 150 + d * (1 - m) * 80], [15, 14, 12, 11], FLY, "and those are her legs", 6, 38, th=11)
    # those are the open ones and they had a lovely time
    PO = "those are the open ones and they had a lovely time"
    for g in range(6):
        a = math.radians((-46, -22, 6, 174, 202, 226)[g]); c = P(math.cos(a) * 850, FY + 12, math.sin(a) * 830); spin(c, [(0, 70), (20, 104), (210, 104), (232, 84)], PO, lambda m, a_, i: W.BLUE if i % 4 == 0 else JARS, 44, 13)
        for z in range(7): q = c + P(math.sin(z * 2.4) * (50 + 16 * z), 262 + 34 * (z % 4), math.cos(z * 2.4) * (50 + 16 * z)); ball(q, P(25, 25, 25), FLY, "and those are all the flies", 18, 11, None, None); [fill(w, q + X * e * 32 + UP * 16, UP, W.unit(P(e, 0.4, 0)), (18, 10, 32), CLOTH, "and those are all the flies", 446, 1130) for e in (-1, 1)]
        for z in range(5): q = c + P(math.cos(z * 1.26) * 110, 226, math.sin(z * 1.26) * 110); tube(w, [q, q + UP * 34 + X * 8, q + UP * 66 - X * 8], [15, 16, 12], W.BLUE, "and those are the maggots and they are dancing", 6, 24, th=10)
    # that is the doctor, he has got his hat on, and nobody will stand near him
    PD = "that is the doctor and he said it was always flies"; c = P(-120, FY + 10, -790); f = W.unit(P(0.2, 0, -1)); s2 = np.cross(UP, f); spin(c, [(0, 146), (180, 84), (320, 70), (356, 34)], PD, lambda m, a, i: W.BLUE if i % 6 == 0 else FLY, 38, 12); h2 = c + UP * 416; hd(h2, 56, f, W.BLUE, CLOTH, PD, 1.0); spin(h2 + UP * 36, [(0, 118), (4, 54), (52, 50), (54, 8)], PD, lambda m, a, i: W.BLUE if m == 1 and i % 3 == 0 else CLOTH, 34, 12); tube(w, [c + s2 * 68 + UP * 305, c + s2 * 130 + f * 40 + UP * 320, c + s2 * 150 + f * 60 + UP * 420], [22, 19, 16], FLY, PD, 7, 34); q = c - s2 * 86 + UP * 350; ball(q, P(26, 24, 26), JARS, "and there is one on his shoulder", 17, 11, None, None); [fill(w, q + s2 * e * 26 + UP * 24, UP, W.unit(s2 * e + UP * 0.5), (20, 10, 34), W.BLUE, "and there is one on his shoulder", 446, 1130) for e in (-1, 1)]
    PN = "those are all the people and they have got hold of their noses"
    for g in range(7): a = math.radians(38 + 17.4 * g); c = P(math.cos(a) * 820, FY + 10, math.sin(a) * 810); f = P(-math.cos(a), 0, -math.sin(a)); man(w, c, UP, f, (CLOTH, JARS)[g % 2], 1.5, ((0.75, 0.9), (0.2, 0.0)), 0.0, part=PN); hd(c + UP * 294, 42, f, W.BLUE, (JARS, FLY)[g % 2], PN)

    floors.lay(w, "lattice", FY - 6, "and that is his kitchen and you would not want to live next door", FLY, CLOTH)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and there is one on his shoulder", "that is the doctor and he said it was always flies", "and that is the bow", "that is the fly and she went bonk", "and that is one of all of her eyes", "and those are the maggots and they are dancing")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "jar": eye([-60, 160, -1950], [0, 60, 0], 92),
    "fly": eye([-300, 900, -1800], [0, 740, 0], 46),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Birdcages", "cytoplasm": ("Spore", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("HorseshoeCrab", "Time", 4), ("Harlequin", "Charge", 4), ("Mouse", "Mass", 3), ("Cowfish", "Space", 4), ("LaceBug", "Time", 4))]
HIVES = []
