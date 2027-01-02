"""Do not lean on it, it is only eight. Now you can sit down.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hegrewachairinthegardenandhehadtowaitforit"
SEED = 4362
NAME = "He Did the Legs First and It Had Leaves on the Back"
DESCRIPTION = "And he was a farmer, and he had a bank as well. And somebody showed him a chair that they had made and they were very pleased with themselves. And he said, I will grow one. And I will grow one that is better than any chair that you have got, and it will never come undone. And he planted thirty two little trees in the snow with nobody looking. And he waited until they were as tall as him. And then he bent them! He did it slowly, a bit every week, and he tied them with string, and he did the seat, and he did the arms. And where they crossed over they grew into each other. And it was seven years, and then it was a chair, and it was alive. And it had a leaf on it. And then he let it get fat, and that was four more years. And he cut it off at the feet, and he dried it. And it went on a train to a great big fair, and people came to look at it, and a man offered him a lot of money. And he said no, thank you, I am sitting on it. And it has not got one nail in it, and it has not got any glue. And there are eleven trees in it. And it does creak. But I think that is only it talking."
SUBJECT = "John Krubsack, Wisconsin 1903 to 1914, the chair that lived, grown from box elder trees by grafting"
ORIGIN = {
    "maker": "thirty two little trees in the snow",
    "today": "a lot of string",
    "needs": "a man who said no thank you, I am sitting on it",
}
WOOD, LEAFC, FARM = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, disc, hd, spin = on(w, "ball", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the chair and it is alive, and the core is sitting in it
    FY = -800; PC = "that is the chair and it is growing"; PL = "and those are the leaves and it is not finished"; PS = "and that is the string"
    def limb(pts, r0, r1, C=None): n = len(pts); tube(w, pts, [r0 + (r1 - r0) * m / (n - 1) for m in range(n)], C or WOOD, PC, 7, 62)
    for e in (-1, 1):
        limb([P(e * 660, -720, -260), P(e * 620, -560, -250), P(e * 650, -380, -240), P(e * 700, -160, -230), P(e * 660, 10, -200), P(e * 640, 60, -40), P(e * 610, 100, 160)], 52, 34); limb([P(e * 560, -720, 330), P(e * 540, -500, 320), P(e * 600, -200, 330), P(e * 570, 150, 360), P(e * 500, 480, 380), P(e * 330, 740, 380), P(e * 60, 830, 370)], 54, 32)
        limb([P(e * 500, -470, 330), P(e * 560, -480, 120), P(e * 600, -480, -80), P(e * 610, -470, -230)], 40, 40); limb([P(e * 420, 560, 370), P(e * 250, 640, 330), P(e * 40, 560, 330)], 26, 20, FARM)
        limb([P(e * 560, 60, 350), P(e * 330, 300, 470), P(e * 60, 640, 420)], 28, 22); limb([P(e * 60, 830, 370), P(e * 160, 930, 350), P(e * 120, 1010, 330)], 26, 14)
    limb([P(-600, -480, -240), P(-300, -520, -262), P(0, -530, -268), P(300, -520, -262), P(600, -480, -240)], 44, 44); [limb([P(x, -540, -210), P(x, -556, 0), P(x, -540, 250)], 34, 30, FARM if m % 2 else None) for m, x in enumerate((-400, -240, -80, 80, 240, 400))]
    for g, q in enumerate((P(-690, 190, 130), P(690, 170, 120), P(-600, 420, 300), P(620, 390, 300), P(-400, 800, 330), P(420, 780, 330), P(-170, 1000, 290), P(190, 1000, 290), P(-780, -120, -230), P(790, -100, -230), P(0, 920, 330), P(-760, -420, -240), P(750, -430, -240))): [fill(w, q + (P(math.cos(b), math.sin(b), 0)) * 58, W.unit(P(0.3 * math.cos(b), 0.3 * math.sin(b), -1)), P(math.cos(b), math.sin(b), 0), (48, 12, 84), W.BLUE if m == 0 else LEAFC, PL, 446, 1130) for m in range(5) for b in [math.tau * m / 5 + g] if np.linalg.norm(q + P(math.cos(b), math.sin(b), 0) * 58) < 1100]
    for e in (-1, 1): [fill(w, P(e * 655 + math.cos(b) * 66, -40 + 24 * k, -215 + math.sin(b) * 66), P(math.cos(b), 0, math.sin(b)), P(-math.sin(b), 0, math.cos(b)), (17, 12, 54), W.BLUE if k else FARM, PS, 446, 1130) for k in range(2) for m in range(7) for b in [math.tau * m / 7]]
    # that is the farmer and he is waiting, and that is the man with the money
    PM = "that is the farmer and he has got to wait for it"; c = P(-300, FY + 14, -720); f = W.unit(P(0.5, 0.4, 0.7)); man(w, c, UP, W.unit(P(0.5, 0, 0.7)), FARM, 1.9, ((0.7, 1.2), (0.2, 0.2)), 0.0, part=PM); hd(c + UP * 372, 54, f, W.BLUE, WOOD, PM); disc(c + UP * 422, UP, 90, LEAFC, PM, 40, 12); q = c + P(140, 200, -40); ball(q, P(40, 40, 40), W.BLUE, "and that is his ball of string", 22, 12, None, None)
    PR = "and that is the man with a lot of money"; c = P(350, FY + 14, -690); f = W.unit(P(-0.8, 0.1, 0.4)); spin(c, [(0, 126), (170, 100), (280, 66), (312, 32)], PR, lambda m, a, i: W.BLUE if i % 5 == 0 else LEAFC, 40, 12); hd(c + UP * 372, 55, f, W.BLUE, FARM, PR); spin(c + UP * 418, [(0, 56), (92, 60)], PR, lambda m, a, i: FARM if m == 0 else W.BLUE, 32, 12)
    PT0 = "and that is a little one and it is only a stool"; c = P(30, FY + 14, -800); [tube(w, [c + P(math.cos(b) * 74, 0, math.sin(b) * 60), c + P(math.cos(b) * 44, 70, math.sin(b) * 36), c + P(math.cos(b) * 64, 150, math.sin(b) * 52)], [18, 15, 16], WOOD, PT0, 6, 36) for m in range(3) for b in [math.tau * m / 3 + 0.4]]; disc(c + UP * 170, UP, 84, FARM, PT0, 38, 14)
    PO = "those are the other trees and he has not started on them"
    for g in range(11): a = math.radians(-4 + 18.8 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * 810 + UP * (FY + 14); H = 210 + 50 * (g % 3); tube(w, [c, c + UP * H * 0.5 + X * 14, c + UP * H], [26, 21, 16], WOOD if g % 2 else FARM, PO, 6, 50); ball(c + UP * (H + 70), P(88, 84, 88), LEAFC, PO, 42, 13, None, None)

    floors.lay(w, "furrows", FY - 6, "and that is the garden and it had snow on it", FARM, LEAFC)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the string", "and those are the leaves and it is not finished", "and that is his ball of string", "and that is a little one and it is only a stool", "that is the farmer and he has got to wait for it", "and that is the man with a lot of money")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "chair": eye([-60, 160, -1950], [0, 80, 0], 98),
    "stool": eye([0, -330, -1850], [0, -580, -720], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Knotwork", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coneflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Time", 5), ("Triturus", "Space", 4), ("Ichneumon", "Charge", 4), ("Wasp", "Mass", 4), ("Colinus", "Mass", 4))]
HIVES = []
