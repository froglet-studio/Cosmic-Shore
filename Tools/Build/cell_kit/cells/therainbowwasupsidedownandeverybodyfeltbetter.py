"""Who put it up like that? It is the wrong way up!
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "therainbowwasupsidedownandeverybodyfeltbetter"
SEED = 4242
NAME = "It Was Not Raining and It Was Not Even a Rainbow"
DESCRIPTION = "I was lying on my back and I saw it. And it was right up at the top, where you do not look. And it was a rainbow, and somebody had put it up the wrong way. And it was a smile. And I told my mum and she said, yes, love. And she did not look up. And then she did. And she stopped, with the shopping. And then a man stopped because she had stopped. And there was a whole street of people and they had all got their chins in the air. And nobody was talking. And it is not rain, it is ice. And there are little tiny plates, and they are up in the thin cloud, and they are all lying flat, like when you carry a tray and you are being careful. And the sun goes in at the top and out of the side, and it has to be just so low. And it only stays till one of them wobbles. And it is brighter than a real one, and the red is at the bottom. And there was a lady who was having an awful day, and she had a letter in her bag, and she looked at it for a long time. And it was looking at her. And she went, all right, then. And she laughed. And the bus driver got out. And there was a dog and he was looking at all of us. And then it was gone. And everybody was still smiling, and they did not know where to put it."
SUBJECT = "Circumzenithal arc, upside down rainbow, plate ice crystals in cirrus, sun lower than thirty-two degrees"
ORIGIN = {
    "maker": "a lot of little flat bits of ice, all being careful",
    "today": "it is smiling at us",
    "needs": "somebody to look up",
}
SMILE, STREET, PEOPLE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, rod, disc, hd, dog, spin = on(w, "ball", "rod", "disc", "hd", "dog", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the rainbow and somebody has put it up the wrong way, and the core is the sun and it is just low enough
    FY = -800; PS = "that is it and it is the wrong way up"
    for t, C in enumerate((PEOPLE, STREET, W.BLUE, SMILE, SMILE)):
        r = 740 + 58 * t; k = round(2.5 * r / 62)
        for i in range(k):
            a = -math.pi / 2 + 2.5 * ((i + 0.5) / k - 0.5); o = P(math.cos(a), math.sin(a), 0)
            for j_ in range(4): fill(w, P(0, 215, 60) + o * r + Z * (j_ - 1.5) * 70 + UP * 0, Z if j_ in (0, 3) else o, P(-math.sin(a), math.cos(a), 0), (54, 16 if j_ in (0, 3) else 20, 2.5 * r / k * 0.93), C, PS, 446, 1130)
    # those are the clouds, they are made of plates, and they are all lying flat
    PI = "those are the little plates and they are lying flat"
    def hexa(c, R, C, tilt=0.0):
        n_ = W.unit(UP + X * tilt)
        for g in range(6): a = math.tau * (g + 0.5) / 6; o = P(math.cos(a), -math.cos(a) * tilt, math.sin(a)); fill(w, c + o * R * 0.5, n_, W.unit(np.cross(n_, o)), (R * 0.62, 15, R * 0.62), C if g % 3 else W.BLUE, PI, 446, 1130)
    for e in (-1, 1):
        for g in range(34): a = g * W.GOLDEN; r = 300 * math.sqrt((g + 0.5) / 34); hexa(P(e * 470 + math.cos(a) * r * 0.95, 650 + 26 * (g % 5) - 0.18 * r, 40 + math.sin(a) * r), 58, (PEOPLE, STREET)[g % 2], 0.0)
    hexa(P(-330, 470, -330), 100, SMILE, 0.45); rod(P(-560, 900, -420), P(-350, 520, -345), 15, SMILE, "and the sun goes in at the top and out of the side", 44); rod(P(-300, 450, -345), P(-30, 420, -640), 15, SMILE, "and the sun goes in at the top and out of the side", 44)
    # that is the street and all the windows
    PH = "that is the street"
    for g in range(9):
        a = math.radians(12 + 156 * g / 8); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-math.sin(a), 0, math.cos(a)); H = (5, 6, 5, 4, 5, 6, 4, 5, 6)[g]
        for j_ in range(H):
            for i in range(4): fill(w, o * 880 + s_ * (i - 1.5) * 60 + UP * (FY + 34 + 56 * j_), o, UP, (56, 18, 52), W.BLUE if j_ % 2 and i in (1, 2) else (STREET, PEOPLE)[g % 2], PH, 446, 1130)
        [fill(w, o * 880 + s_ * e * (24 + 48 * m) + UP * (FY + 34 + 56 * H + 40 - 38 * m), W.unit(UP + s_ * e * 0.8), W.unit(s_ * e - UP * 0.8), (54, 18, 58), SMILE, PH, 446, 1130) for e in (-1, 1) for m in range(3)]
    # those are the people and they have all got their chins in the air
    PP = "those are the people and they have got their chins in the air"
    for g in range(13): a = math.radians(-50 + 21 * g if g < 6 else 62 + 24 * (g - 6)); R = 690 + 40 * (g % 2); c = P(math.cos(a) * R, FY + 10, math.sin(a) * R); f = W.unit(P(-math.cos(a), 0, -math.sin(a) - 0.7)); man(w, c, UP, f, (PEOPLE, STREET, SMILE)[g % 3], 1.3, ((0.3, 0.1), (0.4, 1.3)) if g % 3 == 0 else ((0.2, 0.0), (0.2, 0.0)), 0.0, part=PP); hd(c + UP * 256, 37, W.unit(f + UP * 1.1), W.BLUE, (STREET, SMILE, PEOPLE)[g % 3], PP)
    PY = "that is my mum with the shopping"; c = P(-330, FY + 10, -720); f = W.unit(P(0.25, 0, -1)); s_ = np.cross(UP, f); spin(c, [(0, 135), (170, 78), (290, 66), (330, 34)], PY, lambda m, a, i: W.BLUE if i % 5 == 0 else PEOPLE, 38, 12); hd(c + UP * 392, 56, W.unit(f + UP * 0.9), W.BLUE, SMILE, PY, 1.0)
    for e in (-1, 1): rod(c + s_ * e * 80 + UP * 270, c + s_ * e * 150 + UP * 150, 24, PEOPLE, PY, 40); [fill(w, c + s_ * e * 156 + W.unit(P(math.cos(b), 0, math.sin(b))) * 34 + UP * (50 + 44 * m), P(math.cos(b), 0, math.sin(b)), UP, (48, 14, 41), STREET if m else W.BLUE, "and that is the shopping", 446, 1130) for m in range(2) for b in [math.tau * k / 4 for k in range(4)]]; ball(c + s_ * e * 156 + UP * 134, P(36, 30, 36), SMILE, "and that is the shopping", 22, 12, None, None)
    PL = "that is the lady with the letter and it is an awful day"; c = P(270, FY + 10, -750); f = W.unit(P(-0.25, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, STREET, 1.85, ((0.7, 0.3), (0.2, 0.0)), 0.0, part=PL); hd(c + UP * 363, 52, W.unit(f + UP * 0.8), W.BLUE, PEOPLE, PL, 1.3); [fill(w, c - s_ * 84 + f * 140 + UP * (268 + 42 * m) , W.unit(f + UP * 0.4), UP, (62, 13, 38), W.BLUE if m else SMILE, "and that is the letter", 446, 1130) for m in range(2)]
    # that is me and I am lying on my back, that is the dog, and that is the bus
    PK = "that is me and I am lying on my back"; c = P(-60, FY + 44, -800); d = W.unit(P(1, 0, 0.12)); tube(w, [c - d * 110, c - d * 20, c + d * 60], [30, 40, 36], SMILE, PK, 9, 36); hd(c + d * 118 + UP * 12, 42, W.unit(UP - Z * 0.7), W.BLUE, PEOPLE, PK); [rod(c + d * x + np.cross(UP, d) * e * 26, c + d * (x - 84) + np.cross(UP, d) * e * 58, 19, PEOPLE if x < 0 else SMILE, PK, 32) for (x, e) in ((-110, 1), (-110, -1))]
    dog(P(120, FY + 6, -860), W.unit(P(-0.5, 0, -1)), SMILE, 0.95, PEOPLE, "that is the dog and he is looking at all of us")
    PB = "and that is the bus and the driver got out"; c = P(640, FY + 40, -370); f = W.unit(P(-0.55, 0, -0.85)); s_ = np.cross(UP, f)
    for i in range(7):
        for j_ in range(4): [fill(w, c + f * (i - 3) * 54 + s_ * e * 82 + UP * (40 + 54 * j_), s_, f, (51, 16, 51), W.BLUE if j_ in (1, 3) and i % 3 else SMILE, PB, 446, 1130) for e in (-1, 1)]
        [fill(w, c + f * (i - 3) * 54 + s_ * e * 41 + UP * 250, UP, f, (78, 16, 51), PEOPLE, PB, 446, 1130) for e in (-1, 1)]
    for j_ in range(4): [fill(w, c + f * 190 + s_ * e * 41 + UP * (40 + 54 * j_), f, UP, (76, 16, 50), W.BLUE if j_ in (1, 3) else SMILE, PB, 446, 1130) for e in (-1, 1)]
    for x in (-105, 105): [disc(c + f * x + s_ * e * 102 + UP * 8, s_, 46, W.BLUE, PB, 30, 16) for e in (-1, 1)]

    floors.lay(w, "street", FY - 6, "and that is the road", PEOPLE, STREET)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is it and it is the wrong way up", "that is my mum with the shopping", "that is the lady with the letter and it is an awful day", "that is me and I am lying on my back")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "smile": eye([-60, 160, -1950], [0, -40, 0], 92),
    "mum": eye([-100, -380, -1800], [-60, -600, -740], 50),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Druse", "membrane": "Climbers", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Snakefly", "Charge", 4), ("Colugo", "Mass", 4), ("Tapejara", "Time", 2), ("Drongo", "Space", 4), ("Draco", "Space", 4))]
HIVES = []
