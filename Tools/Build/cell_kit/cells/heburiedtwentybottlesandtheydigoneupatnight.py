"""Shut the gate and put your torch out. Now. Dig here.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "heburiedtwentybottlesandtheydigoneupatnight"
SEED = 4319
NAME = "They Have to Do It in the Dark or the Others Will Wake Up"
DESCRIPTION = "And there was a farmer who said, how long do I have to do the weeding. And the professor did not know. And so he got twenty bottles and he put fifty seeds of everything in each one, and it was all weeds, and there was some sand. And he buried them in a line on a hill, upside down so that the rain did not get in. And he drew a map. And he said, dig one up every five years. And then that was going too fast, and so they said every ten, and then they said every twenty. And he got old, and he told the next one. And the next one got old, and he told the next one. And there is only ever one of them who has got the map. And they go at night, in April, in the snow, with a spade and a green torch, because if there is light then the seeds know. And they are all of them professors and they are creeping. And the last time they lost it, and they dug and dug. And there it was! And they put it in a tray. And in a week there was a little leaf. And it was put in there before there was a motor car. And there are four left. And the last one is for somebody who has not been born."
SUBJECT = "William James Beal 1879 seed viability experiment, twenty buried bottles dug up at night in Michigan until 2100, moth mullein"
ORIGIN = {
    "maker": "a professor who wrote it down for the next one",
    "today": "twenty years",
    "needs": "a farmer who was tired of weeding",
}
EARTH, GLASS, SEED = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    rod, hd, spin = on(w, "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # you are looking at the hill with the side cut off, and the core is somebody who has nearly woken up
    FY = -800; PE = "that is the hill and somebody has cut the side off so that you can see"
    for ri in range(5):
        r = 830 + 64 * ri
        for i in range(round(math.pi * 1.16 * r / 84)):
            a = -0.25 + (i + 0.5 * (ri % 2)) * 84 / r; q = P(math.cos(a) * r, math.sin(a) * r * 0.92 + 40, 130 - 40 * ri + 20 * math.sin(i * 2.1))
            if np.linalg.norm(q) > 1100 or a > math.pi + 0.25: continue
            fill(w, q, P(0, 0, -1), P(-math.sin(a), math.cos(a), 0), (59, 60, 78), W.BLUE if (i * 3 + ri * 2) % 13 == 0 else SEED if ri == 4 else EARTH, PE, 446, 1130)
    # those are the bottles, they are upside down so that the rain does not get in, and that is where some of them were
    PB = "those are the bottles and there are fifty of everything in each one"; PX = "and that is where there was one"
    for g in range(20):
        a = math.pi / 2 - math.tau * (g + 0.5) / 20; c = P(math.cos(a) * 650, math.sin(a) * 640 + 30, 0)
        if c[1] < -560: c = c * 0.98
        if g < 4 or g > 15:
            spin(c - UP * 74, [(0, 22), (36, 24), (56, 52), (150, 54)], PB, lambda m, b, i, g=g: SEED if m == 2 and i % 2 else W.BLUE if i % 4 == 0 else GLASS, 34, 12)
        else: [fill(w, c + P(math.cos(b) * 58, math.sin(b) * 84, 30), P(0, 0, -1), P(-math.sin(b), math.cos(b) * 1.4, 0), (13, 26, 40), EARTH, PX, 446, 1130) for m in range(9) for b in [math.tau * m / 9]]
    # that is the little leaf, and that is them in the dark with the green torch, and that is the map
    PG = "that is the professor and he is the one with the map"; c = P(-300, FY + 14, -740); f = W.unit(P(0.8, 0, -0.55)); s_ = np.cross(UP, f); u_ = W.unit(UP + f * 0.25); man(w, c, u_, f, EARTH, 1.9, ((0.9, 0.9), (0.9, 0.9)), 0.6, part=PG); hd(c + u_ * 372, 54, f, W.BLUE, W.BLUE, PG); q = c + u_ * 230 + f * 156; [fill(w, q + s_ * i * 50 + UP * j_ * 42, W.unit(-f + UP * 0.6), s_, (39, 13, 47), SEED if (i, j_) == (0, 0) else W.BLUE, "and that is the map and there is only one of them", 446, 1130) for i in (-1, 0, 1) for j_ in (-1, 0, 1)]
    PS = "that is the next professor and she has got the spade"; c = P(60, FY + 14, -780); f = W.unit(P(0.75, 0, -0.6)); s_ = np.cross(UP, f); man(w, c, W.unit(UP + f * 0.3), f, GLASS, 1.8, ((0.8, 0.3), (0.5, 0.1)), 0.7, part=PS); hd(c + W.unit(UP + f * 0.3) * 353, 52, f, W.BLUE, EARTH, PS, 0.8); q = c + f * 170 + UP * 190; rod(q + UP * 50, q - UP * 100, 20, SEED, "and that is the spade", 40); fill(w, q - UP * 140, W.unit(f + UP * 0.2), UP, (76, 15, 88), W.BLUE, "and that is the spade", 446, 1130)
    PT_ = "that is the green torch, and a white one would wake them"; c = P(370, FY + 14, -690); f = W.unit(P(-0.7, -0.3, -0.5)); man(w, c, UP, W.unit(P(-0.7, 0, -0.5)), SEED, 1.75, ((0.9, 0.6), (0.2, 0.2)), 0.0, part=PG); hd(c + UP * 344, 51, W.unit(P(-0.7, -0.1, -0.5)), W.BLUE, GLASS, PG); q = c + UP * 220 + f * 150; rod(q, q + f * 70, 38, GLASS, PT_, 36); [fill(w, q + f * (110 + 44 * m) , W.unit(np.cross(f, X)), f, (40 + 26 * m, 10, 39), GLASS if m % 2 else W.BLUE, PT_, 446, 1130) for m in range(3)]
    PL = "and that is the leaf, and it was put in before there was a motor car"; c = P(-60, FY + 60, -560); fill(w, c, UP, X, (130, 60, 170), EARTH, PL, 446, 1130); rod(c + UP * 36, c + UP * 130, 18, SEED, PL, 40); [fill(w, c + UP * (146 + 26 * (e > 0)) + X * e * 46, W.unit(UP - X * e * 0.4 - Z * 0.3), W.unit(X * e + UP * 0.4), (50, 11, 76), SEED, PL, 446, 1130) for e in (-1, 1)]
    PO = "those are the trees and they do not say anything"
    for g in range(9):
        a = math.radians(-12 + 25.5 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * 790 + UP * (FY + 14); rod(c, c + UP * 170, 40, EARTH, PO, 44); [fill(w, c + UP * (180 + 56 * m) + P(math.cos(b), 0, math.sin(b)) * (74 - 20 * m), W.unit(P(math.cos(b), 0.7, math.sin(b))), W.unit(P(-math.sin(b), 0, math.cos(b))), (66, 13, 92 - 26 * m), SEED if (g + m) % 3 else W.BLUE, PO, 446, 1130) for m in range(3) for i in range(5) for b in [math.tau * i / 5]]

    floors.lay(w, "floes", FY - 6, "and that is the snow and there are their feet", GLASS, SEED)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the map and there is only one of them", "and that is the spade", "that is the green torch, and a white one would wake them", "and that is the leaf, and it was put in before there was a motor car", "that is the next professor and she has got the spade", "that is the professor and he is the one with the map")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hill": eye([-60, 160, -1950], [0, 60, 0], 98),
    "map": eye([0, -330, -1850], [20, -540, -760], 58),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Druse", "membrane": "Gaslights", "cytoplasm": ("Grain", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Daffodil", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Stag", "Time", 2), ("Rootvole", "Time", 3), ("Gurnard", "Charge", 4), ("Torpedo", "Mass", 4), ("Chiton", "Space", 4))]
HIVES = []
