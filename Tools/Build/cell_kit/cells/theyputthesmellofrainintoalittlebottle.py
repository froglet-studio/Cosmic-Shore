"""Shut your eyes. Smell that. It has not even started yet.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X
import land
import room
import things as T
import world as W

KEY = "theyputthesmellofrainintoalittlebottle"
SEED = 4258
NAME = "It Is Coming Out of the Stones and It Is Nearly Here"
DESCRIPTION = "It had not rained for ever so long. And the ground was hard, and it had cracks in, and there was a dog and he was lying down. And then he put up his nose. And everybody knows that smell. And it is the best one, and nobody knew what it was. And there were two people, and she was called Isabel, and they were in Australia, and they had got some rocks. And they cooked the rocks. And you would not think that there is anything in a rock. And they did it with steam, and there was a pipe, and at the end there was one drip, and it was yellow. And they smelled it. And it was the whole of the summer. And it is an oil, and it comes out of the plants when they are hot, and it goes and it hides in the stones, and it waits. And then there is one drop of rain, and it lands, and it goes fizz, like pop. And there are tiny bubbles and they jump up and they have got the smell on their backs. And it needed a name, and so they went and got two words from the Greek, and one is a stone, and one is the thing that the gods have got instead of blood. And there was a town in India and they had been putting it in bottles for years and years, and they were very polite about it. And here it is. It is on your arm, there is one. And the lady at the bus stop has not put up her umbrella. And she is just standing there with her face."
SUBJECT = "Petrichor, Isabel Joy Bear and Richard Thomas 1964, smell of rain, oil from rocks, aerosol bubbles from a raindrop"
ORIGIN = {
    "maker": "a hot stone, and one drop",
    "today": "it has not even started yet",
    "needs": "a word for it",
}
STONE, DROP, PEOPLE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, rod, disc, hd, dog, spin = on(w, "ball", "rod", "disc", "hd", "dog", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the first drop and it has just landed, and the core is the middle of the splash
    FY = -800; PS = "that is the first drop and it has just landed"
    n = 40
    for i in range(n):
        a = math.tau * (i + 0.5) / n; o = P(math.cos(a), 0, math.sin(a)); t_ = P(-o[2], 0, o[0]); H = 8 + 5 * (i % 4 == 0) + (i % 3)
        if o[2] < -0.5: H = min(H, 5)
        for m in range(H):
            y = -520 + 66 * m; r = 530 + 0.24 * (y + 520) + 0.00022 * (y + 520) ** 2; fill(w, o * r + UP * y, W.unit(o - UP * 0.35), W.unit(UP + o * 0.4), (math.tau * r / n * (0.92 if m < 8 else 0.5), 15, 65), W.BLUE if m % 5 == 4 else DROP, PS, 446, 1130)
        y = -520 + 66 * H + 30; r = 540 + 0.24 * (y + 520) + 0.00022 * (y + 520) ** 2
        if i % 4 == 0: ball(o * r + UP * y, P(48, 52, 48), DROP, PS, 28, 13, None, None)
    # those are the bubbles and they have got the smell on their backs
    PB = "those are the bubbles and they have got the smell on their backs"
    for g in range(34):
        a = g * W.GOLDEN; y = 300 + 600 * ((g * 0.7549) % 1); r = 330 + 380 * ((g * 0.5698) % 1); q = P(math.cos(a) * r, y, math.sin(a) * r); R = 34 + 22 * (g % 3)
        if np.linalg.norm(q) < 520: continue
        ball(q, P(R, R, R), PEOPLE, PB, 26, 12, None, None); fill(w, q + UP * (R + 22), W.unit(P(0, 1, -0.4)), X, (30, 14, 44), STONE, "and that is the smell", 446, 1130)
    # those are the stones and they are all cracked, it was hiding in there
    PT_ = "those are the stones and it was hiding in there"
    for t in range(12):
        r = 60 + 66 * t; k = max(3, round(math.tau * r / 74))
        for i in range(k):
            a = math.tau * (i + 0.37 * t) / k; q = P(math.cos(a) * r, FY, math.sin(a) * r); cell_ = int(math.floor((q[0] + 40 * math.sin(q[2] / 90)) / 190)) * 7 + int(math.floor((q[2] + 40 * math.sin(q[0] / 80)) / 170)) * 3; gap = abs(((q[0] + 40 * math.sin(q[2] / 90)) / 190) % 1 - 0.5) > 0.40 or abs(((q[2] + 40 * math.sin(q[0] / 80)) / 170) % 1 - 0.5) > 0.40; fill(w, q + UP * (0 if gap else 26 + 14 * (cell_ % 3)), UP, P(-math.sin(a), 0, math.cos(a)), (62, 14 if gap else 30, math.tau * r / k * 0.93), DROP if gap else W.BLUE if cell_ % 9 == 0 else STONE, PT_, 446, 1130)
    # those are the two of them and they are cooking a rock, and there is one drip
    PI = "that is Isabel and she is cooking a rock"; c = P(-330, FY + 50, -690); f = W.unit(P(0.5, 0, -1)); s_ = np.cross(UP, f); spin(c, [(0, 140), (180, 80), (300, 66), (335, 34)], PI, lambda m, a, i: W.BLUE if i % 5 == 0 else PEOPLE, 38, 12); hd(c + UP * 395, 54, f, W.BLUE, STONE, PI, 0.9); tube(w, [c - s_ * 64 + UP * 285, c - s_ * 120 + f * 60 + UP * 300, c - s_ * 90 + f * 130 + UP * 330], [21, 19, 16], PEOPLE, PI, 7, 34)
    PK = "and that is the rock and there is a pipe"; q = P(-90, FY + 60, -800); spin(q, [(0, 60), (70, 60), (80, 92), (120, 100)], PK, lambda m, a, i: W.BLUE if i % 4 == 0 else PEOPLE, 34, 12); ball(q + UP * 150, P(80, 54, 70), STONE, PK, 32, 14, None, None); tube(w, [q + UP * 220, q + P(40, 300, 0), q + P(150, 310, 0), q + P(210, 230, 0)], [15, 15, 14, 12], W.BLUE, PK, 6, 32, th=11); ball(q + P(214, 176, 0), P(25, 32, 25), DROP, "and that is the drip and it is the whole of the summer", 18, 12, None, None); spin(q + P(214, 0, 0), [(0, 40), (70, 40), (84, 20), (110, 22)], "and that is the bottle", lambda m, a, i: W.BLUE if i % 3 == 0 else PEOPLE, 24, 11)
    # that is the lady at the bus stop, that is her umbrella, that is the dog
    PL = "that is the lady at the bus stop and she is just standing there"; c = P(320, FY + 50, -720); f = W.unit(P(-0.2, 0.0, -1)); s_ = np.cross(UP, f); spin(c, [(0, 130), (170, 74), (290, 62), (325, 32)], PL, lambda m, a, i: W.BLUE if i % 5 == 0 else STONE, 36, 12); hd(c + UP * 380, 52, W.unit(f + UP * 1.4), W.BLUE, DROP, PL, 1.0); rod(c + s_ * 120 + UP * 20, c + s_ * 100 + UP * 250, 17, DROP, "and that is her umbrella and she has not put it up", 38); spin(c + s_ * 120 + UP * 40, [(0, 8), (150, 34), (160, 8)], "and that is her umbrella and she has not put it up", lambda m, a, i: DROP, 24, 11)
    rod(c + s_ * -150 + UP * 0, c + s_ * -150 + UP * 460, 18, W.BLUE, "and that is the bus stop", 42); disc(c - s_ * 150 + UP * 500, f, 60, PEOPLE, "and that is the bus stop", 34, 14)
    dog(P(90, FY + 50, -860), W.unit(P(-0.4, 0, -1)), PEOPLE, 1.1, STONE, "that is the dog and he knew first", 0.6, 1.0)
    PP = "and those are all the people and they have come out"
    for g in range(11): a = math.radians(-12 + 20.4 * g); c = P(math.cos(a) * 830, FY + 46, math.sin(a) * 810); f = P(-math.cos(a), 0, -math.sin(a)); man(w, c, UP, f, (PEOPLE, STONE, DROP)[g % 3], 1.45, ((0.3, 0.9), (0.3, 0.9)), 0.0, part=PP); hd(c + UP * 284, 41, W.unit(f + UP * 1.0), W.BLUE, (STONE, DROP, PEOPLE)[g % 3], PP)
    for g in range(22): a = g * W.GOLDEN; q = P(math.cos(a) * 600, 640 + 300 * ((g * 0.7549) % 1), 250 + math.sin(a) * 420); v = P(math.cos(a), 0.2, math.sin(a)); [fill(w, q + P(math.sin(g + m) * 70, 30 * m, math.cos(g + m) * 60), UP, X, (76, 20, 92), W.BLUE if m == 1 else PEOPLE, "and that is the cloud", 446, 1130) for m in range(2)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is Isabel and she is cooking a rock", "and that is the rock and there is a pipe", "and that is the drip and it is the whole of the summer", "that is the lady at the bus stop and she is just standing there", "that is the dog and he knew first")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "splash": eye([-60, 160, -1950], [0, 0, 0], 92),
    "rock": eye([-20, -330, -1850], [0, -580, -760], 52),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Neurons", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Groundsel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Echidna", "Mass", 3), ("Triceratops", "Mass", 2), ("Manis", "Space", 4), ("Protoceratops", "Charge", 2), ("Vulture", "Time", 2))]
HIVES = []
