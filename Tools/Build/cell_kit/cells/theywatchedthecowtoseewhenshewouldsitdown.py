"""Sit down. She will if you will. No, she will not.
"""
import math

import numpy as np

from figures import fill, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theywatchedthecowtoseewhenshewouldsitdown"
SEED = 4331
NAME = "You Cannot Tell When She Is Going to Get Up"
DESCRIPTION = "And they put a thing on her leg and it knew if she was up or if she was down. And it was all the cows. And they sat on the gate and they had a flask. And they wanted to know if you can tell. And there was a cow who had been lying down since before breakfast, and one of them said, she will get up in a minute. And she did not. And he said it again. And she did not. And it does not matter how long she has been lying down, she just gets up when she gets up. And there is not a rule for it. But if she is up! Then you can tell. Because the longer she has been up, the more she is going to sit down. And she goes down at the front first, on to her knees as if she was in church, and then her back end thinks about it. And then it comes. And they wrote that all down and it took years, and they got a prize for the most boring thing anybody had found out. And I do not think so. I sat on the gate as well. And she was looking at me the whole time, and she was working out when I would get down."
SUBJECT = "Are cows more likely to lie down the longer they stand, Scotland 2010, leg sensors, Ig Nobel probability prize 2013"
ORIGIN = {
    "maker": "two men on a gate with a flask",
    "today": "a thing to go on her leg",
    "needs": "somebody who would get up when she got up",
}
COW, SPOT, GATE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, rod, disc, rows, hd, spin = on(w, "ball", "rod", "disc", "rows", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    def mask(fn, z, part, s=74):
        for i in range(-14, 15):
            for j_ in range(-14, 15):
                x, y = i * s + s / 2 * (j_ % 2), j_ * s * 0.97 + 10; C = fn(x, y)
                if C is not None and 468 < math.hypot(x, y) < 1062 and y > -700: fill(w, P(x, y, z), P(0, 0, -1), UP, (s - 5, 18, s - 7), C, part, 446, 1130)
    # that is her and she is lying down, and the core is one of her patches
    FY = -800; PC = "that is her and she will get up when she gets up"; blobs = [(-560, 330, 190), (610, 250, 210), (90, 640, 170), (420, -420, 190), (-330, -470, 150)]
    def cow(x, y):
        if (abs(x - 40) / 800) ** 2.6 + (abs(y - 40) / 660) ** 2.6 < 1: return SPOT if any(math.hypot(x - a, y - b) < r for a, b, r in blobs) else COW if (y > -560) else W.BLUE
        return None
    mask(cow, 40, PC)
    # that is her face and she is looking at us and she is chewing
    PF = "that is her face and she is working out when we will get down"; c = P(-800, 500, -130); rows(c, P(150, 178, 130), 46, 14, PF, lambda q, r, i: W.BLUE if abs(q[0]) < 0.3 and q[2] > 0 else COW); ball(c + P(0, -124, -90), P(96, 66, 74), SPOT, "and that is her nose and it is wet", 32, 12, None, None)
    for e in (-1, 1): fill(w, c + P(e * 74, 40, -132), P(0, 0, -1), UP, (34, 16, 42), GATE, PF, 446, 1130); [fill(w, c + P(e * (190 + 40 * m), 70 - 16 * m, 0), P(0, 0, -1), X, (52 - 12 * m, 16, 38), COW, PF, 446, 1130) for m in range(2)]; [fill(w, c + P(e * (90 + 24 * m), 196 + 44 * m, 0), P(0, 0, -1), W.unit(P(e * 0.5, 1, 0)), (30 - 8 * m, 24, 46), W.BLUE, "and those are her horns", 446, 1130) for m in range(2)]
    tube(w, [P(860, 420, 60), P(950, 220, 40), P(930, -60, 20), P(880, -260, 0)], [26, 22, 18, 16], COW, "and that is her tail and there is a fly", 6, 46); ball(P(868, -330, -4), P(42, 62, 42), SPOT, "and that is her tail and there is a fly", 25, 12, None, None)
    [rod(P(x, FY + 60, -110 - 20 * k), P(x + 190 * s_, FY + 60, -150 - 20 * k), 52, COW if k else W.BLUE, "and those are her knees and she went down on them first", 56, 7) for k, (x, s_) in enumerate(((-420, 1), (300, 1)))]
    # that is the gate and those are the two men on it, and that is the flask
    PG = "that is the gate and it has got five bars"; [rod(P(-430, FY + 50 + 62 * m, -690), P(430, FY + 50 + 62 * m, -690), 20, GATE if m % 2 else W.BLUE, PG, 72) for m in range(5)]; [rod(P(x, FY + 14, -660), P(x, FY + 360, -660), 34, GATE, PG, 60, 6) for x in (-450, 450)]
    for g, (x, C) in enumerate(((-170, SPOT), (150, COW))): Q = ("that is the one who said that she will get up in a minute", "and that is the other one and he wrote it down")[g]; c = P(x, FY + 330, -700); f = W.unit(P(0, 0.2, 1)); spin(c, [(0, 78), (100, 70), (170, 54), (196, 28)], Q, lambda m, a, i, C=C: W.BLUE if i % 5 == 0 else C, 36, 12); hd(c + UP * 254, 52, f, W.BLUE, GATE, Q); disc(c + UP * 306, UP, 76, C, Q, 36, 12); [tube(w, [c + P(e * 34, 0, -60), c + P(e * 38, -40, -110), c + P(e * 38, -190, -100)], [24, 22, 20], GATE, Q, 6, 36) for e in (-1, 1)]
    spin(P(0, FY + 316, -700), [(0, 30), (90, 30), (106, 18), (130, 18)], "and that is the flask", lambda m, a, i: SPOT if m == 0 else W.BLUE, 28, 12)
    PO = "those are the rest and that one has been down since before breakfast"
    for g in range(7): a = math.radians(-6 + 31 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); up_ = g % 2; c = o * 810 + UP * (FY + (190 if up_ else 92)); rows(c, P(150, 78, 84), 42, 13, PO, lambda q, r, i, g=g: W.BLUE if (r * 3 + i * 5 + g) % 7 < 2 else (COW, SPOT)[g % 2], lambda q: True, UP, s_); h = c + s_ * 188 + UP * 60; ball(h, P(50, 54, 50), (COW, SPOT)[g % 2], PO, 27, 12, None, None); [rod(c + s_ * u * 90 - UP * 80, c + s_ * u * 90 - UP * 172, 24, (COW, SPOT)[g % 2], PO, 40) for u in (-1, 1) if up_]

    floors.lay(w, "furrows", FY - 6, "and that is the grass and she has had that bit", GATE, SPOT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is her nose and it is wet", "and that is her tail and there is a fly", "and those are her horns", "and that is the flask", "that is the one who said that she will get up in a minute", "and that is the other one and he wrote it down")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cow": eye([-60, 160, -1950], [0, 80, 0], 98),
    "gate": eye([0, -330, -1850], [0, -500, -690], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Meander", "membrane": "Gaslights", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Cabbage", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Mass", 4), ("MoleCricket", "Charge", 4), ("Goose", "Time", 5), ("Meleagris", "Space", 4), ("Helix", "Charge", 4))]
HIVES = []
