"""Closer. Closer. Now! Oh, it is all on the lens.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theycaughtthewhalesneezewithalittlehelicopter"
SEED = 4337
NAME = "She Blew Her Nose and They Had Been Waiting for It"
DESCRIPTION = "And they wanted to know if she had got a cold. And you cannot ask a whale to come in. And if you go up to her in a boat with a needle she goes down, and that is that. And so somebody thought about her nose, because it is on the top. And they got a toy helicopter, and they tied some little dishes on under it. And they stood on the boat and somebody had a box with two sticks. And everybody was looking. And there was nothing. And then she came up like an island! And she went PFFF and it was as high as a house. And the helicopter went right through the middle of it. And it wobbled. And it came back and it was all dripping and it smelled of the worst thing there is. And they were so pleased. And they put the lids on. And you can tell nearly everything from it, if she is poorly, and who her mother was. And they did it to a grey one and a blue one and one as big as three buses. And she never even looked up. And somebody had to wipe the helicopter, and it was the new boy."
SUBJECT = "Whale snot collected with a remote control helicopter and petri dishes, Ig Nobel engineering prize 2010"
ORIGIN = {
    "maker": "some people who could not ask her to come in",
    "today": "a toy helicopter and some little dishes",
    "needs": "somebody as big as an island with a cold",
}
WHALE, SPRAY, COPTER = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, rod, disc, hd = on(w, "ball", "rod", "disc", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is her and she has come up, and the core is the sneeze
    FY = -800; PW = "that is her back and it came up like an island"; PS = "and that is the sneeze and it is as high as a house"
    for k in range(9):
        z = -420 + 105 * k; hw = 900 * math.sqrt(max(0.05, 1 - (z / 1000) ** 2)); n = 15
        for i in range(n):
            t = (i + 0.5) / n * 2 - 1; x = hw * t; y = -470 - 190 * abs(t) ** 2.2 - 0.00016 * z * z + 0
            if np.linalg.norm(P(x, y, z)) < 1080: fill(w, P(x, y, z), W.unit(P(0.42 * t * abs(t), 1, 0.0003 * z)), Z, (min(108, 2 * hw / n * 0.9), 13, 98), W.BLUE if (i * 3 + k * 5) % 13 == 0 else WHALE, PW, 446, 1130)
    for e in (-1, 1): [fill(w, P(e * (60 + 0) + math.cos(b) * 46, -440 + 0, -60 + math.sin(b) * 74), UP, P(-math.sin(b), 0, math.cos(b)), (24, 30, 44), COPTER, "and those are her two noses", 446, 1130) for m in range(8) for b in [math.tau * m / 8]]
    for e in (-1, 1):
        for k in range(6):
            for m in range(13):
                t = m / 12; r = 470 + 92 * k * (0.4 + 0.6 * t); a = math.radians(-32 + 112 * t); q = P(e * math.cos(a) * r, math.sin(a) * r * 1.02 + 10, 30 * math.sin(k * 2 + m))
                if np.linalg.norm(q) > 1080 or (k * 5 + m * 3) % 7 == 0 and k > 2: continue
                ta = W.unit(P(-e * math.sin(a) + e * 0.3 * t, math.cos(a) + 0.2, 0)); fill(w, q, P(0, 0, -1), ta, (40 + 4 * k, 22, 60 + 6 * k), W.BLUE if (k + m) % 4 == 0 else SPRAY, PS, 446, 1130)
    # that is the helicopter and it has gone right through the middle and it is dripping
    PH = "that is the helicopter and it is all dripping"; PD = "and those are the dishes and they have got some"; c = P(0, 800, -170); ball(c, P(110, 70, 80), COPTER, PH, 34, 13, None, None); rod(c + UP * 70, c + UP * 116, 16, W.BLUE, PH, 34); [fill(w, c + UP * 128 + W.unit(P(math.cos(b), 0, math.sin(b))) * (60 + 70 * m), UP, P(math.cos(b), 0, math.sin(b)), (38, 11, 66), W.BLUE if m == 2 else COPTER, PH, 446, 1130) for q in range(4) for b in [0.5 + math.pi / 2 * q] for m in range(3) if np.linalg.norm(c + UP * 128 + W.unit(P(math.cos(b), 0, math.sin(b))) * (60 + 70 * m)) < 1090]; [disc(c + P(-130 + 130 * m, -128, 0), P(0, 0.5, -0.86), 48, SPRAY, PD, 26, 12) for m in range(3)]
    # that is the boat, and that is the one with the box with two sticks, and that is the new boy with the cloth
    PB = "that is the boat and everybody is looking"; o0 = P(0, FY + 40, -700); [fill(w, o0 + P(x, 34 + 62 * m, e * (120 - 0.0007 * x * x) * 0.7), W.unit(P(0, -0.3, e)), X, (58, 15, 72), W.BLUE if m == 1 else COPTER, PB, 446, 1130) for m in range(2) for e in (-1, 1) for x in range(-340, 360, 76)]
    PM = "that is him and he has got the box with two sticks"; c = o0 + P(-170, 60, 0); f = W.unit(P(0.2, 0.4, 0.9)); man(w, c, UP, W.unit(P(0.2, 0, 0.9)), SPRAY, 1.6, ((0.9, 1.1), (0.9, 1.1)), 0.0, part=PM); hd(c + UP * 314, 48, f, W.BLUE, COPTER, PM); fill(w, c + P(20, 200, -110), P(0, 0.5, -0.86), X, (50, 28, 90), WHALE, PM, 446, 1130)
    PN = "and that is the new boy and he has got the cloth"; c = o0 + P(160, 60, 0); f = W.unit(P(-0.6, 0.3, -0.7)); man(w, c, UP, W.unit(P(-0.6, 0, -0.7)), WHALE, 1.5, ((1.4, 1.6), (0.3, 0.3)), 0.0, part=PN); hd(c + UP * 296, 47, f, W.BLUE, SPRAY, PN); [fill(w, c + P(70 + 34 * i, 330 - 34 * m, -70), P(0, 0, -1), UP, (30, 12, 31), W.BLUE if (i + m) % 2 else COPTER, "and that is the cloth", 446, 1130) for i in range(3) for m in range(3)]
    PO = "and those are the seagulls and they went home"
    for g in range(9): a = math.radians(2 + 22 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); y = -160 + 260 * (g * 0.7549 % 1); c = o * 880 + UP * y; ball(c, P(34, 30, 34), W.BLUE, PO, 21, 12, None, None); [fill(w, c + s_ * e * (70 + 74 * m) + UP * (24 - 34 * m * m + 20 * m), W.unit(UP - s_ * e * (0.3 - 0.7 * m) * -1), s_ * e, (42 - 10 * m, 12, 70), (COPTER, SPRAY)[g % 2], PO, 446, 1130) for e in (-1, 1) for m in range(2)]

    floors.lay(w, "ripples", FY - 6, "and that is the sea", COPTER, SPRAY)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are her two noses", "and those are the dishes and they have got some", "that is the helicopter and it is all dripping", "and that is the cloth", "that is him and he has got the box with two sticks", "and that is the new boy and he has got the cloth")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sneeze": eye([-60, 160, -1950], [0, 80, 0], 98),
    "boat": eye([0, -330, -1850], [0, -600, -690], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Buoys", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cotylorhiza", "Space", 4), ("Solaster", "Mass", 4), ("SandDollar", "Charge", 4), ("Hammerhead", "Mass", 2), ("Octopus", "Mass", 4))]
HIVES = []
