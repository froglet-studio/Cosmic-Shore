"""Do not tread on it! Oh. You trod on it.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thebricksfelloffashipandtheyhadanoctopusinthem"
SEED = 4239
NAME = "It Was the Sea Ones That Fell In and Nobody Planned It"
DESCRIPTION = "There was a wave and it was enormous, and it knocked a ship right over on its side, and it came back up again, and it had lost sixty two boxes. And one was toy bricks. And there were nearly five million bits. And it is funny, because it was the ones for the sea. And there were flippers, and there were spear guns, and there was sea grass, and there were little octopuses, and there were dragons. And they went down to the bottom. And they have been coming up ever since. And there is a lady and she goes along the beach every morning with her dog and a bag. And she has got so many flippers. And everybody wants an octopus. And there were only four thousand of them, and if you get one then you have to run up and down. And there was a boy and he got one after two years, and he did not say anything, he just held it. And there are thirty three thousand dragons, and she has only got a few, and they are black. And the real crabs have got some. And there is a crab with a daisy on, and it has gone to a wedding. And there is a real octopus. And he has got a little one, and he has been looking at it. And he has put it on a shelf. And he does not know how to tell it."
SUBJECT = "Tokio Express 1997 container of toy bricks off Land's End, octopus, dragons and flippers on Cornish beaches"
ORIGIN = {
    "maker": "a wave that knocked the ship right over on its side",
    "today": "I have got one, I have got one",
    "needs": "somewhere to put him, that is not the floor",
}
OCTOPUS, BEACH, DRAGONS = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, rod, hd, dog, spin = on(w, "ball", "rod", "hd", "dog", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the octopus, he is a toy one and he is enormous, he is all bricks, and the core is what he has got hold of
    FY = -800; PO = "that is the octopus and there are only four thousand of him"
    def brick(q, n_, al, size, C, part):                                                      # a brick with its knobs on
        s_ = np.cross(n_, al); fill(w, q, n_, al, size, C, part, 446, 1130); [fill(w, q + n_ * (size[1] / 2 + 10) + al * e * size[2] * 0.24 + s_ * e2 * size[0] * 0.24, n_, al, (size[0] * 0.27, 13, size[2] * 0.27), W.BLUE if part == PO else C, part, 446, 1130) for e in (-1, 1) for e2 in (-1, 1)]
    for m in range(6):
        y = 480 + 88 * m; R = (330, 372, 372, 340, 270, 160)[m]; k = max(4, round(math.tau * R / 118))
        for i in range(k):
            a = math.tau * (i + 0.5 * (m % 2)) / k; o = P(math.cos(a), 0, math.sin(a)); q = o * R + UP * y + Z * 60; fill(w, q, o, UP, (104, 22, 82), W.BLUE if (i + m) % 6 == 0 else OCTOPUS, PO, 446, 1130); fill(w, q + o * 30, o, UP, (38, 14, 38), W.BLUE if m % 2 else OCTOPUS, PO, 446, 1130)
    [fill(w, P(-90 + 92 * i, 990, 60 + 92 * j_ - 45), UP, X, (86, 40, 86), OCTOPUS, PO, 446, 1130) for i in range(3) for j_ in range(2)]
    for e in (-1, 1): [fill(w, P(e * 150 + 40 * x, 620 + 40 * y, -332), -Z, UP, (37, 26, 37), DRAGONS if (x, y) in ((0, 0), (0, 1), (1, 0), (1, 1)) else W.BLUE, "and those are his eyes and he is a bit surprised", 446, 1130) for x in range(-1, 3) for y in range(-1, 3)]
    for g in range(8):
        a = math.radians((-58, -14, 28, 68, 112, 152, 194, 238)[g]); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-math.sin(a), 0, math.cos(a)); n = 15
        for m in range(n):
            t = m / (n - 1); th = -0.35 + 3.0 * t; r = 560 + 240 * math.sin(math.pi * t) ** 0.8 - 60 * t * (g % 2); y = 470 - 1080 * t + 40 * math.sin(6 * t + g); q = o * r + s_ * 70 * math.sin(5 * t + g) + UP * y; q2 = o * (560 + 240 * math.sin(math.pi * min(1, t + 0.03)) ** 0.8 - 60 * (t + 0.03) * (g % 2)) + s_ * 70 * math.sin(5 * (t + 0.03) + g) + UP * (470 - 1080 * (t + 0.03) + 40 * math.sin(6 * (t + 0.03) + g)); d = W.unit(q2 - q); w_ = 112 - 56 * t; n_ = W.unit(o - d * (o @ d)); brick(q, n_, d, (w_, w_ * 0.28, 66), W.BLUE if m % 5 == 4 else OCTOPUS, PO)
    # those are the flippers, those are the dragons, and that is a daisy
    PF = "and those are all the rest and they have been coming up ever since"
    for g in range(54):
        a = g * W.GOLDEN; r = 500 + 330 * ((g * 0.7549) % 1); q = P(math.cos(a) * r, FY + 34, math.sin(a) * r); d = P(math.cos(g * 1.7), 0, math.sin(g * 1.7)); s_ = np.cross(UP, d)
        if g % 3 == 0: [fill(w, q + d * (38 * m - 40) + UP * 6 * m, W.unit(UP - d * 0.15), d, (24 + 24 * m, 13, 36), W.BLUE if m == 0 else DRAGONS, PF, 446, 1130) for m in range(3)]
        elif g % 3 == 1: [fill(w, q + (d * math.cos(b) + s_ * math.sin(b)) * 34 + UP * 6, UP, d * math.cos(b) + s_ * math.sin(b), (26, 12, 34), W.BLUE, PF, 446, 1130) for m in range(6) for b in [math.tau * m / 6]]; fill(w, q + UP * 12, UP, d, (26, 20, 26), BEACH, PF, 446, 1130)
        else: brick(q + UP * 8, UP, d, (54, 34, 96), (BEACH, DRAGONS)[g % 2], PF)
    # that is the lady with the dog and the bag, and that is the boy, he does not say anything, he just holds it
    PL = "that is the lady and she comes every morning"; c = P(-370, FY + 10, -720); f = W.unit(P(0.5, 0, -1)); s_ = np.cross(UP, f); spin(c, [(0, 126), (150, 80), (290, 64)], PL, lambda m, a, i: W.BLUE if i % 4 == 0 else BEACH, 36, 12); hd(c + UP * 340, 50, f, W.BLUE, OCTOPUS, PL, 0.6); rod(c + s_ * 60 + UP * 240, c + s_ * 130 + UP * 170 + f * 20, 24, W.BLUE, PL, 34); spin(c + s_ * 140 + f * 20 + UP * 30, [(0, 40), (70, 62), (110, 56)], PL, lambda m, a, i: DRAGONS if i % 2 else W.BLUE, 28, 10)
    PB = "that is the boy and he has got one"; c = P(170, FY + 10, -780); f = W.unit(P(-0.2, 0, -1)); man(w, c, UP, f, DRAGONS, 1.35, ((0.8, 0.5), (0.8, 0.5)), 0.0, part=PB); hd(c + UP * 265, 39, W.unit(f - UP * 0.4), W.BLUE, BEACH, PB); q = c + f * 104 + UP * 224; ball(q, P(27, 30, 27), OCTOPUS, PB, 18, 10, None, None); [fill(w, q - UP * 28 + P(math.cos(b), 0, math.sin(b)) * 28, W.unit(P(math.cos(b), 1, math.sin(b))), P(math.cos(b), 0, math.sin(b)), (11, 11, 32), OCTOPUS, PB, 446, 1130) for m in range(7) for b in [math.tau * m / 7]]

    dog(P(-160, FY + 12, -790), W.unit(P(0.8, 0, -0.6)), BEACH, 0.85, DRAGONS, "and that is her dog", 0.8, 0.1)
    # that is a real one and he has put it on a shelf
    PR = "that is a real one and he does not know how to tell it"; c = P(560, FY + 150, -430); ball(c, P(112, 130, 112), DRAGONS, PR, 36, 13, lambda v: W.BLUE if v[1] < -0.6 else DRAGONS, None); [ball(c + P(e * 46 - 30, 40, -104), P(26, 26, 20), W.BLUE, PR, 17, 10, None, None) for e in (-1, 1)]; [tube(w, [c + P(math.cos(b) * 90, -90, math.sin(b) * 90), c + P(math.cos(b) * 170, -130, math.sin(b) * 170), c + P(math.cos(b) * 230, -110 + 40 * (m % 2), math.sin(b) * 230)], [30, 22, 11], DRAGONS, PR, 7, 38, lambda t, k: W.BLUE if k == 2 else DRAGONS) for m in range(7) for b in [math.radians(-190 + 40 * m)]]; fill(w, c + P(-190, 120, -60), UP, X, (110, 16, 170), BEACH, "and that is the shelf", 446, 1130); ball(c + P(-190, 160, -60), P(22, 24, 22), OCTOPUS, "and that is the shelf", 15, 9, None, None)

    floors.lay(w, "ripples", FY - 6, "stones", BEACH, DRAGONS)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are his eyes and he is a bit surprised", "that is the lady and she comes every morning", "that is the boy and he has got one", "that is a real one and he does not know how to tell it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "octopus": eye([-60, 160, -1950], [0, 40, 0], 92),
    "boy": eye([40, -400, -1850], [20, -620, -740], 50),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Dice", "membrane": "Buoys", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hammerhead", "Mass", 2), ("Puffer", "Charge", 4), ("Scallop", "Time", 4), ("CoconutCrab", "Space", 4), ("Pelican", "Charge", 2))]
HIVES = []
