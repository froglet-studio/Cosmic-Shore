"""Give me your arm. No, the other one. No, that is the other one.
"""
import math

import numpy as np

from figures import fill, man, on, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hescratchedthewrongarmandthebadonestopped"
SEED = 4334
NAME = "He Did Not Know Which One Was His"
DESCRIPTION = "And his arm itched. And it itched so much, and they had put the itch in it on purpose with a needle, and he had said that they could. And he was not allowed to scratch it. And he sat on his other hand. And there was a big mirror, and they stood him up at it with both his arms out. And a lady came with a white coat on and she had a little stick. And she scratched the arm that did not itch! And that is no good to anybody. But he was looking in the mirror, and in the mirror it was the other one. It was the red one that was getting it. And he said ooh. And it went! And she had not been anywhere near it. And she stopped, and it came back, and she did it again. And they had him on a film, and they swapped it over in the film as well so that it was the wrong way round. And he said, a bit to the left. And they said, which left. And nobody knew. And I have tried it with my foot, in the shop where you get shoes. And a man asked if he could help."
SUBJECT = "Mirror scratching relieves an itch, Lubeck 2013, scratching the opposite arm in a mirror, Ig Nobel medicine prize 2016"
ORIGIN = {
    "maker": "a man who had said that they could",
    "today": "a mirror and a little stick",
    "needs": "an itch that somebody had put there",
}
FRAME, ARM, COAT = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the mirror, and those are both of his hands in it, and the core is where his middle is and he is wondering
    FY = -800; PF = "that is the mirror and it is a very big one"; PA = "those are his hands and one of them itches"
    for r in range(2):
        R = 950 + 76 * r; n = 76 + 6 * r
        for i in range(n):
            a = math.tau * (i + 0.5 * r) / n; y = math.sin(a) * R
            if y < -690: continue
            fill(w, P(math.cos(a) * R, y, 60 - 40 * r), P(0, 0, -1), P(-math.sin(a), math.cos(a), 0), (70, 40 + 20 * r, math.tau * R / n * 0.92), W.BLUE if (i + r) % 6 == 0 else FRAME, PF, 446, 1130)
    for e in (-1, 1):
        def pl(x, y, u, v, wd, ln, C, Q): fill(w, P(e * x, y, 40), P(0, 0, -1), W.unit(P(e * u, v, 0)), (wd, 20, ln), C, Q, 446, 1130)
        for i in range(5):
            for j_ in range(6):
                x, y = 520 + 62 * i, -210 + 64 * j_
                if math.hypot(x, y) < 480 or (i in (0, 4) and j_ == 0): continue
                itch = e > 0 and math.hypot(x - 650, y + 30) < 100; pl(x, y, 0, 1, 58, 60, COAT if itch else W.BLUE if j_ == 0 else ARM, "and that is the itch and it is the red one" if itch else PA)
        for g in range(4): [pl(520 + 80 * g + (g - 1.5) * 13 * m, 184 + 64 * m, 0.1 * (g - 1.5), 1, 58 - 4 * m, 60, W.BLUE if m == (3, 4, 4, 3)[g] - 1 else ARM, PA) for m in range((3, 4, 4, 3)[g])]
        [pl(810 + 26 * m, -60 + 52 * m, 0.5, 1, 56, 54, ARM if m < 2 else W.BLUE, PA) for m in range(3)]; [pl(560 + 60 * i, -290 - 62 * m, 0, 1, 56, 58, COAT if m % 2 else W.BLUE, "and that is his sleeve and it is rolled up") for i in range(3) for m in range(4) if math.hypot(560 + 60 * i, -290 - 62 * m) < 900]
    # that is the real him with his back to us, and that is the lady with the little stick, and she is doing the wrong one
    PM = "that is him and he said ooh"; c = P(0, FY + 14, -700); f = P(0, 0, 1); man(w, c, UP, f, ARM, 2.0, ((0.9, 0.9), (0.9, 0.9)), 0.0, part=PM); hd(c + UP * 392, 56, W.unit(P(0, 0.2, 1)), W.BLUE, COAT, PM)
    PL = "that is the lady and she is scratching the wrong one"; c = P(-350, FY + 14, -710); f = W.unit(P(0.95, 0.05, 0.1)); spin(c, [(0, 112), (170, 82), (290, 58), (324, 30)], PL, lambda m, a, i: W.BLUE if m < 2 and i % 3 else COAT, 38, 12); hd(c + UP * 384, 53, f, W.BLUE, FRAME, PL, 1.4); rod(c + P(80, 260, -30), c + P(250, 232, -30), 13, FRAME, "and that is the little stick", 44)
    PC = "and that is the man with the film and he has got it the wrong way round"; c = P(380, FY + 14, -680); f = W.unit(P(-0.9, 0.05, 0.3)); man(w, c, UP, f, FRAME, 1.8, ((0.9, 1.2), (0.9, 1.2)), 0.0, part=PC); hd(c + UP * 352, 52, f, W.BLUE, ARM, PC); q = c + f * 150 + UP * 330; [fill(w, q + UP * (30 * u) + f * 40 * v, np.cross(f, UP), f, (56, 60, 38), COAT if u + v else W.BLUE, "and that is the camera", 446, 1130) for u in (-1, 1) for v in (-1, 0, 1)]
    PS = "and those are the shoes in the shop where I tried it"
    for g in range(14): a = math.radians(-14 + 16 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); c = o * 800 + UP * (FY + 40); C = (ARM, COAT, FRAME)[g % 3]; [(ball(c + s_ * e * 48 - o * 40, P(38, 30, 60), C, PS, 23, 12, None, None), spin(c + s_ * e * 48 + o * 24, [(0, 36), (90, 34)], PS, lambda m, a, i, C=C: W.BLUE if i % 3 == 0 else C, 28, 12)) for e in (-1, 1)]

    floors.lay(w, "harlequin", FY - 6, "and that is the lino", ARM, COAT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the itch and it is the red one", "and that is the little stick", "and that is the camera", "that is him and he said ooh", "that is the lady and she is scratching the wrong one", "and that is the man with the film and he has got it the wrong way round")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hands": eye([-60, 160, -1950], [0, 60, 0], 98),
    "stick": eye([0, -330, -1850], [0, -600, -690], 58),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Dice", "membrane": "Compasses", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lampris", "Space", 4), ("Peafowl", "Mass", 4), ("Quetzal", "Time", 4), ("Beaver", "Mass", 2), ("Chelodina", "Time", 4))]
HIVES = []
