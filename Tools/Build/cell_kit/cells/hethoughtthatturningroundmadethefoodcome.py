"""Now he does the turn. Now he nods. And here it comes!
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hethoughtthatturningroundmadethefoodcome"
SEED = 4267
NAME = "It Came Every Fifteen Seconds and He Had Been Dancing"
DESCRIPTION = "There was a pigeon in a box. And there was a little door, and there was a clock behind it, and every fifteen seconds it went, clunk, and there was a pea. And it did not matter what you did. You could stand on your head. And they went to have their tea and they left him in there. And they came back. And he was going round, to the left, three times, and then he looked at the door. And clunk. And he said, there you are. And in the next box he was hitting the air with his head like there was a ball. And clunk. And in the next one he was swinging, like a pendulum, and he was being very careful about it. And one was sweeping the floor and there was nothing on the floor. And they had all worked it out. And they were all sure. And the first one had been turning round when the door went, one time, just by luck, and so he did it again. And the man laughed. And he got his hat, and he touched the door frame, twice, because he always did. And he did not walk under the ladder. And he had got his lucky pen. And there was a football match, and he had to sit on that chair, and nobody else could have the blue cup. And they won. And he said, there you are. And at the end they turned off the clock. And there was no more peas. And he went round, and he went round ten thousand times. Because perhaps he had not done it right."
SUBJECT = "Superstition in the pigeon, B F Skinner 1948, food every fifteen seconds, pigeon turning in a box, rituals"
ORIGIN = {
    "maker": "a clock, a little door, and a pea",
    "today": "there you are",
    "needs": "one more pea",
}
PIGEON, BOX, LUCKY = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is him and he is going round, and the core is the pea
    FY = -800; PG = "that is him and he has been round and round"
    def pigeon(c, f, k, part, C, nod=0.0, wing=0.0):
        s_ = W.unit(np.cross(UP, f)); ball(c + UP * 110 * k, P(96, 88, 96) * k, C, part, max(24, 40 * k), 14, lambda v: W.BLUE if v @ f > 0.78 else C, None); tube(w, [c + UP * 160 * k + f * 50 * k, c + UP * 214 * k + f * (76 + 20 * nod) * k, c + UP * (262 - 40 * nod) * k + f * (84 + 50 * nod) * k], [50 * k, 40 * k, 34 * k], LUCKY, part, 9, 38); h = c + UP * (296 - 60 * nod) * k + f * (92 + 60 * nod) * k; ball(h, P(48, 46, 48) * k, C, part, max(20, 27 * k), 12, None, None); fill(w, h + f * 66 * k - UP * 8 * k, UP, f, (22 * k, 20 * k, 42 * k), W.BLUE, part, 446, 1130); [ball(h + s_ * e * 42 * k + f * 20 * k + UP * 10 * k, P(1, 1, 1) * max(13, 15 * k), LUCKY, part, 13, 11, None, None) for e in (-1, 1)]
        for e in (-1, 1): [fill(w, c + UP * (120 + 30 * wing * m) * k + s_ * e * (92 + 34 * wing * m) * k - f * (10 + 46 * m) * k, W.unit(s_ * e + UP * 0.3), W.unit(-f - UP * 0.25), (70 * k - 12 * m, 15, 48 * k), W.BLUE if m == 2 else C, part, 446, 1130) for m in range(4)]; rod(c + s_ * e * 34 * k + UP * 34 * k, c + s_ * e * 34 * k, max(12, 14 * k), LUCKY, part, 34); [fill(w, c + s_ * e * 34 * k + W.unit(f + s_ * z * 0.6) * 24 * k + UP * 4, UP, W.unit(f + s_ * z * 0.6), (12 * k, 12, 36 * k), LUCKY, part, 446, 1130) for z in (-1, 0, 1)]
        [fill(w, c + UP * (96 - 8 * m) * k - f * (130 + 44 * m) * k + s_ * z * 30 * k, UP, W.unit(-f + s_ * z * 0.2), (30 * k, 13, 44 * k), W.BLUE if m == 1 else C, part, 446, 1130) for m in range(2) for z in (-1, 0, 1)]
    for g in range(6):
        a = math.radians(-58 + 47 * g); y = -480 + 60 * g; r = 760 - 10 * g; q = P(math.cos(a) * r, y, math.sin(a) * r); pigeon(q, W.unit(P(-math.sin(a), 0.0, math.cos(a))), 1.75, PG, (PIGEON, BOX)[g % 2], 0.0, 0.5); fill(w, q - UP * 14, UP, P(-math.sin(a), 0, math.cos(a)), (250, 18, 330), W.BLUE if g % 3 == 0 else LUCKY, "and that is the way round", 446, 1130)
    # that is the clock and it is every fifteen seconds
    PC = "that is the clock and it does not care"
    for i in range(60):
        a = math.tau * i / 60; o = P(math.sin(a), math.cos(a), 0)
        fill(w, o * (860 if i % 15 == 0 else 890) + P(0, 40, 300), P(0, 0, -1), o, (86, 26, 170 if i % 15 == 0 else 90), LUCKY if i % 15 == 0 else W.BLUE if i % 5 == 0 else BOX, PC, 446, 1130)
    [fill(w, P(math.sin(0.5), math.cos(0.5), 0) * (500 + 46 * m) + P(0, 40, 330), P(0, 0, -1), P(math.sin(0.5), math.cos(0.5), 0), (84 - 9 * m, 30, 43), LUCKY, PC, 446, 1130) for m in range(8)]
    # that is the little door, and here it comes
    PD = "that is the little door and it goes clunk"; c = P(0, 660, -250)
    for i in range(7):
        for j_ in range(5):
            hole = abs(i - 3) < 2 and j_ in (1, 2, 3); fill(w, c + X * (i - 3) * 56 + UP * (j_ - 2) * 56 + Z * (60 if hole else 0), Z, X, (52, 18, 52), BOX if not hole else LUCKY, PD, 446, 1130)
    [fill(w, c + X * (i - 1) * 54 + UP * (-92) - Z * (40 + 50 * j_), W.unit(UP - Z * 0.1), Z, (50, 14, 46), W.BLUE, PD, 446, 1130) for i in range(3) for j_ in range(2)]; ball(c + P(10, -60, -70), P(34, 34, 34), PIGEON, "and here it comes", 20, 12, None, None)
    # that is the one who sweeps the floor, that is the one with the ball that is not there
    pigeon(P(-190, FY + 14, -780), W.unit(P(0.8, 0, -0.75)), 1.15, "that is the one who bangs his head on nothing", PIGEON, 1.0); pigeon(P(150, FY + 14, -800), W.unit(P(-0.6, 0, -0.9)), 0.9, "that is the one who is sweeping and there is nothing there", BOX, 1.3)
    # that is the man, he has touched the door frame twice, that is his lucky pen, and that is the match
    PM = "that is the man and he touched it twice"; c = P(430, FY + 10, -660); f = W.unit(P(-0.35, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, LUCKY, 1.9, ((0.3, 1.4), (0.3, 0.2)), 0.2, part=PM); h = c + UP * 372; hd(h, 53, f, W.BLUE, BOX, PM); spin(h + UP * 32, [(0, 86), (3, 50), (56, 46), (58, 8)], PM, lambda m, a, i: W.BLUE if m == 1 else BOX, 30, 12); [fill(w, c - s_ * 118 + UP * (30 + 56 * m), f, UP, (34, 40, 53), BOX if m % 3 else W.BLUE, "and that is the door frame", 446, 1130) for m in range(10)]; rod(c + f * 60 + s_ * 26 + UP * 226, c + f * 60 + s_ * 40 + UP * 300, 14, PIGEON, "and that is his lucky pen", 28)

    floors.lay(w, "harlequin", FY - 6, "and that is the floor of the box", PIGEON, LUCKY)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and here it comes", "that is the little door and it goes clunk", "that is the one who bangs his head on nothing", "that is the man and he touched it twice", "and that is his lucky pen")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "round": eye([-60, 160, -1950], [0, 20, 0], 92),
    "nothing": eye([-20, -350, -1850], [0, -600, -780], 50),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Dice", "membrane": "Birdcages", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hollyhock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Mass", 4), ("Gallus", "Space", 4), ("Mouse", "Time", 3), ("Dachshund", "Charge", 4), ("Harvestman", "Mass", 4))]
HIVES = []
