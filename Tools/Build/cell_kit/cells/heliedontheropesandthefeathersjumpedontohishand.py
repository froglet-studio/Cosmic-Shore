"""Stand back and hold your hair. Now. Do not touch his nose.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "heliedontheropesandthefeathersjumpedontohishand"
SEED = 4316
NAME = "He Did It for a Shilling and He Wanted to Do It Again"
DESCRIPTION = "And there was an old man and he used to be a dyer, and he found out that it goes along a string. The tickle, that you get when you rub glass. And he wanted to see if it goes along a boy. And there were some boys at the school next door who had blue coats and yellow stockings. And so they borrowed one. And they made two swings out of clothes line and they had to be silk, or it all leaks out. And he lay on them on his tummy like a bird. And there was a dish under him, and there were feathers in it and bits of gold paper. And the old man rubbed the glass stick up and down on his sleeve, and he held it by the boy's feet. And he did not touch him! And the feathers all sat up. And they jumped. They jumped right up on to his hand, and they stuck, and then they jumped off again. And all his hair stood out. And a lady went to pat him, and there was a spark on his nose. And you could hear it. And he laughed so much that he swung. And they gave him a shilling and his supper."
SUBJECT = "Stephen Gray 1730 the flying boy, a Charterhouse pupil hung on silk cords is charged with a rubbed glass tube and attracts feathers and gold leaf"
ORIGIN = {
    "maker": "an old man who used to dye things blue",
    "today": "a shilling and his supper",
    "needs": "a boy who said that he would",
}
BOY, WOOD, GOLD = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the beam and those are the silk ropes, and the core is the tickle
    FY = -800; PW = "that is the frame and he made it out of the bed"
    for e in (-1, 1): rod(P(e * 760, -770, 80), P(e * 700, 800, 80), 84, WOOD, PW, 74, 6); rod(P(e * 740, 330, 80), P(e * 470, 780, 80), 52, WOOD, PW, 60)
    rod(P(-800, 852, 80), P(800, 852, 80), 92, WOOD, PW, 76, 5)
    PS = "those are the ropes and they are silk or it all leaks out"
    for x in (-330, 300):
        for z in (-90, 170): rod(P(x, 790, 80 + (z - 80) * 0.3), P(x, 620, z), 22, GOLD, PS, 46)
        [fill(w, P(x, 556 - 86 * math.cos(b), 40 + 150 * math.sin(b)), P(0, math.cos(b), -math.sin(b)), X, (46, 13, 88), W.BLUE if m % 2 else GOLD, PS, 446, 1130) for m in range(5) for b in [-1.2 + 0.6 * m]]
    # that is him, he is on his tummy like a bird, and those are his yellow stockings and all his hair
    PB = "that is him and he is on his tummy like a bird"
    tube(w, [P(400, 590, 30), P(160, 600, 30), P(-150, 596, 30), P(-360, 590, 30)], [84, 102, 118, 96], BOY, PB, 11, 54, lambda t, i: W.BLUE if int(t * 12) == 6 else BOY)
    for e in (-1, 1):
        tube(w, [P(420, 580, 30 + e * 50), P(600, 570, 30 + e * 56), P(760, 580, 30 + e * 58)], [50, 44, 38], GOLD, "and those are his yellow stockings", 7, 48); fill(w, P(806, 566, 30 + e * 58), X, UP, (62, 40, 112), WOOD, "and those are his yellow stockings", 446, 1130)
        tube(w, [P(-340, 570, 30 + e * 100), P(-470, 500, 0 + e * 110), P(-600, 380, -60 + e * 90)], [44, 38, 32], BOY, "and those are his arms and he is not to move", 7, 44); ball(P(-630, 340, -70 + e * 86), P(38, 34, 34), W.BLUE, "and those are his arms and he is not to move", 22, 12, None, None)
    c = P(-520, 680, 10); hd(c, 112, W.unit(P(-0.75, -0.1, -0.75)), W.BLUE, WOOD, PB); [fill(w, c + o * 168, W.unit(np.cross(o, Z)), o, (24, 15, 108), WOOD if i % 3 else GOLD, "and that is all his hair and it is standing up", 446, 1130) for i in range(17) for o in [W.unit(P(math.cos(0.2 + i * 0.17), math.sin(0.2 + i * 0.17), 0.5 * math.sin(i * 2.4)))]]
    # those are the feathers and the gold paper and they are all jumping up
    PF = "those are the feathers and they are jumping up to his hands"
    for g in range(34):
        t = (g * 0.7549) % 1; a = g * 2.4; r = 60 + 90 * (g * 0.5698 % 1); q = P(-640 + 40 * t + math.cos(a) * r, -520 + 780 * t, -140 + math.sin(a) * r); v = W.unit(P(math.sin(g * 1.7), 1.2, math.cos(g * 2.1) * 0.6)); fill(w, q, W.unit(np.cross(v, P(0.4, 0.2, 1))), v, (30, 12, 74) if g % 3 else (42, 12, 42), W.BLUE if g % 3 else GOLD, PF, 446, 1130)
    PD = "that is the dish"; c = P(-620, FY + 60, -140); spin(c, [(0, 70), (60, 150), (120, 190)], PD, lambda m, a, i: W.BLUE if i % 5 == 0 else BOY, 46, 13)
    # that is the old man and he has got the glass stick, and that is the lady and she only went to pat him
    PM = "that is the old man and he rubs it on his sleeve"; c = P(330, FY + 14, -720); f = W.unit(P(0.5, 0.2, -0.7)); s_ = np.cross(UP, f); man(w, c, UP, f, WOOD, 2.0, ((0.6, 1.6), (0.3, 0.4)), 0.0, part=PM); hd(c + UP * 392, 56, f, W.BLUE, W.BLUE, PM); rod(c + UP * 330 + P(60, 30, 0), c + UP * 560 + P(300, 60, 90), 30, GOLD, "and that is the glass stick", 42, 4)
    PL = "that is the lady and she only went to pat him"; c = P(-170, FY + 14, -760); f = W.unit(P(-0.7, 0.2, -0.5)); spin(c, [(0, 158), (90, 128), (190, 84), (300, 66), (334, 34)], PL, lambda m, a, i: W.BLUE if i % 4 == 0 else GOLD, 40, 12); hd(c + UP * 394, 54, f, W.BLUE, BOY, PL); tube(w, [c + UP * 290 + f * 50, c + UP * 370 + f * 130, c + UP * 440 + f * 170], [22, 20, 17], GOLD, PL, 6, 32); [fill(w, c + UP * (482 + 18 * (m % 2)) + f * (186 + 20 * math.cos(m * 1.3)) + P(0, 30 * math.sin(m * 1.3), 0), P(0, 0, -1), W.unit(P(math.cos(m * 1.3), math.sin(m * 1.3), 0)), (11, 11, 36), BOY, "and that is the spark and you could hear it", 446, 1130) for m in range(5)]
    PO = "those are all his friends from the school and they want a go"
    for g in range(7): a = math.radians(-6 + 32 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * 800 + UP * (FY + 14); man(w, c, UP, -o, BOY, 1.45, ((0.2, 1.6) if g % 2 else (0.2, 0.2), (0.2, 0.2)), 0.0, part=PO); hd(c + UP * 286, 46, W.unit(-o + UP * 0.4), W.BLUE, (WOOD, GOLD)[g % 2], PO)

    floors.lay(w, "planks", FY - 6, "and that is the floor of his room and it is swept", GOLD, BOY)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the spark and you could hear it", "and that is the glass stick", "that is the lady and she only went to pat him", "that is the old man and he rubs it on his sleeve", "that is the dish", "that is him and he is on his tummy like a bird")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boy": eye([-60, 160, -1950], [0, 120, 0], 98),
    "spark": eye([0, -330, -1850], [40, -520, -760], 56),
    "side": eye([-1300, 550, -1450], [-120, 60, 0], 86),
}
PARTS = {"nucleus": "Molecule", "membrane": "Kites", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("PeacockSpider", "Charge", 4), ("ViolinBeetle", "Mass", 4), ("LaceBug", "Time", 4), ("Macaw", "Time", 3), ("Caprella", "Space", 4))]
HIVES = []
