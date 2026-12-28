"""Which one are you? No, which one are YOU?
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "everybodyinthetownhadcomewithanotherone"
SEED = 4251
NAME = "You Have to Come in Twos and He Had Come by Himself"
DESCRIPTION = "There is a town and it is called Twinsburg. And it was two brothers who gave it the name, and they were twins, and they were so the same that they had the same coat, and they married two sisters, and they had one farm, and they even went on the same day. And now in the summer everybody comes. And there are two of him, and there are two of her, and there are two old ladies with two sticks. And there are two babies in one pram, and they are looking at two babies in one pram. And they have all got the same hat on. And there is a race, and nobody knows who won it. And there is a policeman, and he is telling a man to move his car, and then there is the man again. And he took off his hat and he rubbed his eyes. And there are two scientists, and they are not twins, and they have got a tent, and they say, will you smell this please, and will you, please. And there is a parade, and it is so long, and it looks like somebody has done it with a mirror. And there is a boy and he has come by himself, and he is just a one, and he has got an ice cream. And somebody said, where is your other one. And he thought about it. And he held up the ice cream to the window of the shop. And there he was, and he had got one as well."
SUBJECT = "Twins Days festival, Twinsburg Ohio, Wilcox brothers, thousands of twins in matching clothes, parade"
ORIGIN = {
    "maker": "two brothers with one coat",
    "today": "which one are you",
    "needs": "one more ice cream",
}
HATS, COATS, STREET = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, hd, spin = on(w, "ball", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # those are the two of them, they are exactly the same, and the core is what they are both looking at
    FY = -800; PG = "those are the twins and they are looking at each other"
    for e in (-1, 1):
        h = P(e * 660, 60, 130); f = W.unit(P(-e, 0, -0.75)); s_ = np.cross(UP, f); col = lambda v: HATS if v @ f < -0.15 or v[1] > 0.55 else W.BLUE
        ball(h, P(235, 285, 235), COATS, PG, 56, 15, col, None)
        for g in (-1, 1): ball(h + f * 226 + s_ * g * 84 + UP * 60, P(40, 48, 40), STREET, PG, 26, 14, None, None); [fill(w, h + f * (232 - 6 * m) + s_ * g * (44 + 40 * m) + UP * (142 + 8 * m), f, s_, (20, 18, 38), HATS, PG, 446, 1130) for m in range(3)]
        [fill(w, h + f * (252 + 22 * m) - UP * (0 + 26 * m), W.unit(f + UP * 0.4), UP, (44 + 14 * m, 26, 30), COATS, PG, 446, 1130) for m in range(3)]; [fill(w, h + f * (222 - 7 * abs(m)) + s_ * m * 38 - UP * (128 - 11 * abs(m)), f, s_, (26, 22, 35), HATS, PG, 446, 1130) for m in range(-3, 4)]
        spin(h + UP * 190, [(0, 380), (6, 240), (210, 215), (216, 30)], "and that is the hat and they have both got it", lambda m, a, i: W.BLUE if m == 1 and False else STREET if m == 1 and i % 1 == 0 and False else W.BLUE if i % 7 == 0 else COATS, 58, 15, ax=W.unit(UP + X * e * 0.10)); spin(h + UP * 214, [(0, 250), (52, 248)], "and that is the hat and they have both got it", lambda m, a, i: STREET, 52, 20, ax=W.unit(UP + X * e * 0.10))
        spin(P(e * 660, 0, 130), [(-790, 330), (-420, 300), (-290, 210), (-235, 130)], "and that is the coat and it was one coat", lambda m, a, i: W.BLUE if i % 8 == 0 and m < 2 else STREET, 62, 15)
    # that is the parade and they come in twos, somebody has done it with a mirror
    PP = "that is the parade and they come in twos"
    for g in range(6):
        for e in (-1, 1):
            c = P(e * (150 + 78 * g), FY + 10 + 5 * g, -830 + 45 * g); f = W.unit(P(-e * 0.25, 0, -1)); C = (HATS, STREET, COATS)[g % 3]; H = (COATS, HATS, STREET)[g % 3]; k = 1.35 + 0.1 * (g % 3); arms = (((0.3, 1.4), (0.2, 0.1)), ((0.2, 0.1), (0.3, 1.4)))[e > 0]; s_ = np.cross(UP, f); h = c + UP * 196 * k
            if g % 2: spin(c, [(0, 78 * k), (105 * k, 44 * k), (150 * k, 36 * k), (168 * k, 18 * k)], PP, lambda m, a, i: W.BLUE if i % 5 == 0 else C, 34, 12); hd(h, 28 * k, f, W.BLUE, H, PP, 1.1)
            else: man(w, c, UP, f, C, k, arms, 0.4, part=PP); hd(h, 28 * k, f, W.BLUE, H, PP)
            if g % 3 == 0: spin(h + UP * 20 * k, [(0, 52), (2, 31), (46, 28), (48, 6)], PP, lambda m, a, i: H, 26, 11)
            elif g % 3 == 1: [fill(w, h + UP * (46 + 26 * m) , f, UP, (30 - 11 * m, 14, 25), H, PP, 446, 1130) for m in range(3)]
            else: [fill(w, h + UP * 40 + s_ * z * 24, f, W.unit(s_ * z + UP * 0.6), (24, 13, 32), H, PP, 446, 1130) for z in (-1, 1)]
    # that is the boy and he has come by himself, that is the ice cream, and that is the window and there he is
    PB = "that is the boy and he is just a one"; c = P(0, FY + 10, -800); f = W.unit(P(-1, 0, -0.55)); s_ = np.cross(UP, f); c = P(44, FY + 10, -850); man(w, c, UP, W.unit(P(-0.2, 0, -1)), COATS, 1.0, ((0.7, 0.9), (0.2, 0.0)), 0.0, part=PB); hd(c + UP * 196, 32, W.unit(P(-0.2, 0, -1)), W.BLUE, HATS, PB); q = c + P(-44, 214, -70); spin(q, [(-46, 4), (0, 22)], "and that is his ice cream", lambda m, a, i: STREET, 18, 10); ball(q + UP * 20, P(28, 26, 28), HATS, "and that is his ice cream", 18, 11, None, None)
    # and that is the street, it is the same on both sides, and those are the flags
    PS = "and that is the street and it is the same on both sides"
    for g in range(4):
        for e in (-1, 1):
            a = math.radians(34 + 18 * g); o = P(e * math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); H = (5, 7, 6, 8)[g]
            for j_ in range(H):
                for i in range(4): fill(w, o * 900 + s_ * (i - 1.5) * 64 + UP * (FY + 34 + 60 * j_), o, UP, (61, 18, 56), W.BLUE if j_ % 2 and i in (1, 2) else (COATS, STREET, HATS)[g % 3], PS, 446, 1130)
            [fill(w, o * 900 + s_ * z * (30 + 56 * m) + UP * (FY + 34 + 60 * H + 44 - 40 * m), W.unit(UP + s_ * z * 0.8), W.unit(s_ * z - UP * 0.8), (54, 18, 64), HATS, PS, 446, 1130) for z in (-1, 1) for m in range(3)]
    for g in range(21): x = (g - 10) * 62; y = 660 + 0.00032 * x * x; [fill(w, P(x, y - 30 * m, -330), Z, UP, (44 - 18 * m, 12, 28), (HATS, STREET, COATS)[abs(g - 10) % 3], "and those are the flags", 446, 1130) for m in range(2)]; fill(w, P(x, y + 24, -330), Z, X, (10, 12, 60), W.BLUE, "and those are the flags", 446, 1130)

    floors.lay(w, "star", FY - 6, "and that is the road", HATS, COATS)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the boy and he is just a one", "and that is his ice cream", "that is the parade and they come in twos", "and those are the flags")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "twins": eye([-0.01, 160, -1950], [0, 0, 0], 92),
    "parade": eye([0, -380, -1850], [0, -640, -760], 50),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Bunting", "cytoplasm": ("Button", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.59},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sloth", "Mass", 2), ("Zebra", "Charge", 2), ("Quetzal", "Time", 4), ("Argusianus", "Space", 4), ("Paradisaea", "Time", 4))]
HIVES = []
