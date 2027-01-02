"""Smile. No, for the bee. Now. Does she know you?
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thebeeknewwhichmanitwasandhehadgivenhersomesugar"
SEED = 4318
NAME = "She Went Past the Drawing Without Even Slowing Down"
DESCRIPTION = "And they did not think that a bee knows who you are. Because a bee has got a brain like a grain of sand. And so they got photographs, and they were just men, with no hair on, the photographs that you do in a machine. And they put them up on a wheel. And there was one man, and if you went to him there was sugar. And if you went to the other men there was a drop of something horrid. And she went to the horrid one, and she wiped her feet. And then she got it. And they turned the wheel round so that he was in a different place. And they washed it, so that it was not the smell. And they took the sugar away. And she came in at the window, and she went along, no, no, no. And there you are! She went right up to his nose. And she stopped in the air and she looked at him. And they left it for two days, and she still knew. But if he was upside down she did not. And I would not either."
SUBJECT = "Honeybees 2005, learn to recognise photographs of human faces for sugar water, a turning screen"
ORIGIN = {
    "maker": "some people with a photograph machine",
    "today": "sugar",
    "needs": "a brain like a grain of sand",
}
BEE, FACE, WHEEL = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, rod, rows, hd, spin = on(w, "ball", "rod", "rows", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the wheel with the photographs on, and the core is the middle that it goes round on
    FY = -800; PW = "that is the wheel and they turn it round so that she has to look"
    for ri, r in enumerate((470, 834)):
        k = round(math.tau * r / 76)
        for i in range(k): a = math.tau * i / k; q = P(math.cos(a) * r, math.sin(a) * r * 0.985 + 60, 60); fill(w, q, P(0, 0, -1), P(-math.sin(a), math.cos(a), 0), (58, 46, 70), W.BLUE if i % 6 == 0 else WHEEL, PW, 446, 1130) if q[1] > -770 else None
    PF = "those are the men and they are only photographs"; PH = "that is the one with the sugar"
    for g in range(7):
        a = math.pi / 2 + math.tau * g / 7 + 0.45; c = P(math.cos(a) * 652, math.sin(a) * 642 + 60, 20); it = g == 6; C = BEE if it else FACE; Q = PH if it else PF
        for h in range(4):
            r = 40 * h; k = max(1, round(math.tau * r / 40)); [fill(w, c + P(math.cos(b) * r * 0.9, math.sin(b) * r * 1.14, -20 + 5 * h), P(0, 0, -1), UP, (36, 22, 37), C, Q, 446, 1130) for i in range(k) for b in [math.tau * i / k] if not (h == 1 and abs(math.sin(b)) > 0.7 and False)]
        for e in (-1, 1): fill(w, c + P(e * 46, 30, -62), P(0, 0, -1), UP, (30, 14, 24), W.BLUE, Q, 446, 1130); fill(w, c + P(e * 46, 74 + (10 if (g + e) % 3 == 0 else 0), -58), P(0, 0, -1), W.unit(P(1, e * 0.25 * ((g % 3) - 1), 0)), (13, 12, 48), WHEEL, Q, 446, 1130); ball(c + P(e * 140, 6, 10), P(23, 34, 23), C, Q, 19, 12, None, None)
        fill(w, c + P(0, -8, -64), P(0, 0, -1), UP, (22, 22, 46), WHEEL if it else W.BLUE, Q, 446, 1130); [fill(w, c + P(-36 + 36 * m, -74 + (15 if m != 1 else 0) * (1 if g % 2 else -1), -58), P(0, 0, -1), X, (15, 12, 34), WHEEL, Q, 446, 1130) for m in range(3)]
    # that is her and she has gone right up to his nose
    PB = "that is her and she is looking at him"; c = P(150, 560, -520); f = W.unit(P(0.62, 0.35, 0.7)); f = W.unit(P(0.8, 0.45, 0.25)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)
    rows(c - f * 100, P(104, 86, 86), 36, 13, PB, lambda q, r, i: WHEEL if r % 2 else BEE, lambda q: True, -f, s_); ball(c + f * 40, P(74, 74, 74), BEE, PB, 28, 13, None, None); ball(c + f * 136 + u_ * 8, P(48, 48, 48), WHEEL, PB, 25, 12, None, None)
    for e in (-1, 1): [fill(w, c + f * (10 - 54 * m) + u_ * (108 + 14 * m) + s_ * e * (76 + 40 * m), W.unit(u_ + s_ * e * -0.4), W.unit(s_ * e - f * 0.5), (72, 11, 128 - 20 * m), W.BLUE, "and those are her wings and they are going so fast", 446, 1130) for m in range(2)]; rod(c + f * 170 + u_ * 34 + s_ * e * 18, c + f * 230 + u_ * 96 + s_ * e * 40, 14, WHEEL, PB, 40); [rod(c + f * (40 - 40 * m) + s_ * e * 60 - u_ * 50, c + f * (54 - 54 * m) + s_ * e * 86 - u_ * 128, 13, WHEEL, "and she has wiped her feet", 40) for m in range(3)]
    # that is the lady who washes it, and that is the man with the photograph and he is the man
    PL = "that is the lady who washes it so that it is not the smell"; c = P(-240, FY + 14, -760); f = W.unit(P(0.5, 0.2, -0.8)); s_ = np.cross(UP, f); spin(c, [(0, 134), (170, 82), (290, 64), (324, 34)], PL, lambda m, a, i: W.BLUE if i % 5 == 0 else WHEEL, 38, 12); hd(c + UP * 382, 52, f, W.BLUE, BEE, PL, 0.5); q = c + f * 110 + UP * 300; ball(q, P(50, 38, 38), BEE, "and that is the sponge", 24, 12, None, None)
    PM = "that is the man, and it is really him, and she knows"; c = P(190, FY + 14, -770); f = W.unit(P(-0.1, 0.2, -1)); man(w, c, UP, f, FACE, 1.95, ((0.2, 0.2), (0.7, 1.2)), 0.0, part=PM); hd(c + UP * 382, 60, f, W.BLUE, W.BLUE, PM); [fill(w, c + UP * 280 + P(-150 + 34 * m, 34 * (m % 2), -110), W.unit(P(-0.2, 0.3, -1)), UP, (32, 28, 32), BEE, "and that is the sugar", 446, 1130) for m in range(3)]
    PG = "those are the ones who said that she could not"
    for g in range(7): a = math.radians(-8 + 32 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * 800 + UP * (FY + 14); man(w, c, UP, -o, (WHEEL, FACE, BEE)[g % 3], 1.55, ((0.5, 0.9), (0.5, 0.9)), 0.0, part=PG); hd(c + UP * 304, 45, -o, W.BLUE, (FACE, BEE, WHEEL)[g % 3], PG)

    floors.lay(w, "harlequin", FY - 6, "and that is the floor and somebody has dropped some sugar", BEE, FACE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is her and she is looking at him", "and those are her wings and they are going so fast", "and she has wiped her feet", "and that is the sponge", "and that is the sugar", "that is the lady who washes it so that it is not the smell", "that is the man, and it is really him, and she knows")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "wheel": eye([-60, 160, -1950], [0, 60, 0], 98),
    "sugar": eye([0, -330, -1850], [0, -540, -760], 54),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Compasses", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Euprymna", "Time", 4), ("Pagurus", "Mass", 4), ("Guitarfish", "Charge", 4), ("Balistoides", "Mass", 4), ("Rootvole", "Time", 3))]
HIVES = []
