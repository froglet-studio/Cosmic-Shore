"""You need the pin. No, that is a full stop. That is chapter two.
"""
import math

import numpy as np

from figures import fill, man, on, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thebookwasassmallasacrumbandshereaditwithapin"
SEED = 4207
NAME = "Do Not Sneeze in the Library or We Have Not Got One"
DESCRIPTION = "It is a museum of books, and it is three rooms, and it would all go in your school bag. And the lady has got them in glass cases and there are magnifying glasses on strings. And there is one that is as big as a stamp, and one that is as big as a ladybird, and there is one that is as big as nothing. And you think there is a bit of dust. And she says, that is about flowers. And it has got twenty two pages. And you have to turn them with a needle, and you have to hold your breath. And there is a cookery book for a mouse. And there is one that went to the moon. And there is one, and it is very old, and a traveller had it up his sleeve on a long road so he could look at it on his horse. And she started when she was a teacher and the children would not read. And she got one out of her pocket. And they all came up very close. And it went quiet. And she has got thousands. And there is a man with a big beard and he is not allowed near case nine. And a lady opened the window. And they are still looking."
SUBJECT = "Museum of Miniature Books in the old town of Baku, books read with a magnifying glass, twenty-two page book under a millimetre"
ORIGIN = {
    "maker": "the smallest one, it is under there somewhere",
    "today": "shhh, hold your breath, turn, ah, ah, TCHOO",
    "needs": "one for a mouse",
}
GLASS, LEATHER, PAPER = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    hd = on(w, "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the magnifying glass, the core is the little book, that is the handle and there is a string on it
    FY = -800; PG = "that is the magnifying glass and it is on a string"; ax = W.unit(P(0.16, 0.34, -1)); e1 = W.unit(np.cross(UP, ax)); e2 = np.cross(ax, e1)
    for r in range(4):
        R = (640, 700, 700, 640)[r]; z = (-46, -20, 40, 66)[r]
        for i in range(52): a = math.tau * (i + 0.5 * (r % 2)) / 52; o = e1 * math.cos(a) + e2 * math.sin(a); fill(w, o * R + ax * z * 1.5, W.unit(o * (1 if r in (1, 2) else 0.2) + ax * (0 if r in (1, 2) else math.copysign(1, z))), e2 * math.cos(a) - e1 * math.sin(a), (62, 22, 78), W.BLUE if i % 13 == 0 else GLASS, PG, 446, 1130)
    hd_ = W.unit(-e2 * 0.82 + e1 * -0.57); hs = np.cross(ax, hd_)
    for g in range(5): [fill(w, hd_ * (764 + 72 * g) + (hs * math.cos(b) + ax * math.sin(b)) * (52 + 5 * g), hs * math.cos(b) + ax * math.sin(b), hd_, (38, 14, 67), W.BLUE if g in (0,) else LEATHER, "and that is the handle", 446, 1130) for n in range(8) for b in [math.tau * n / 8] if np.linalg.norm(hd_ * (764 + 72 * g)) < 1080]
    # that is the big book and it is a very little one really, those are the pages and you turn them with a pin
    PB = "that is the little book and it only looks big"
    for e in (-1, 1):
        for v in range(8):
            for u in range(7):
                z = -400 + 104 * v; x = e * (50 + 92 * u); y = -470 + 92 * math.sin(math.pi * min(1, (u + 0.6) / 5.2)) - 10 * u; q = P(x, y, z); sl = math.atan2(math.cos(math.pi * min(1, (u + 0.6) / 5.2)) * 92 * math.pi / 5.2, 92)
                if 500 < np.linalg.norm(q) < 1080: fill(w, q, W.unit(P(-e * math.sin(sl), math.cos(sl), 0)), Z, (87, 18, 98), W.BLUE if (v % 2 == 0 and u in (1, 2, 4)) else PAPER, PB, 446, 1130); fill(w, q - UP * 62, UP, Z, (87, 26, 98), PAPER if (u + v) % 2 else W.BLUE, PB, 446, 1130) if u in (5, 6) or v in (0, 7) else None
        [fill(w, P(e * (52 + 100 * u), -590, -420 + 120 * v), UP, Z, (94, 22, 113), LEATHER, PB, 446, 1130) for u in range(7) for v in range(8) if np.linalg.norm(P(e * (52 + 100 * u), -590, -420 + 120 * v)) < 1080]
    [fill(w, P(330 + 70 * g, -330 + 92 * g, -330 - 26 * g), Z, W.unit(P(70, 92, -26)), (16 + 2 * g, 16 + 2 * g, 113), W.BLUE if g > 3 else GLASS, "and that is the pin", 446, 1130) for g in range(6)]
    # those are the cases, those are the ones like a stamp and like a ladybird, that is her, and he is not allowed near case nine
    PC = "those are the cases and it would all go in your school bag"
    for i in range(12):
        a = math.radians(-48 + 276 * i / 11); b0 = P(math.cos(a), 0, math.sin(a)); s_ = P(-math.sin(a), 0, math.cos(a)); c = b0 * 790 + UP * FY; [fill(w, c + s_ * e * 62 + b0 * e2 * 38 + UP * 50, b0, UP, (14, 14, 96), LEATHER, PC, 446, 1130) for e in (-1, 1) for e2 in (-1, 1)]; fill(w, c + UP * 108, UP, s_, (112, 16, 158), LEATHER, PC, 446, 1130); [fill(w, c + s_ * (u - 1.5) * 38 + UP * (142 + 6 * ((i + u) % 3)), b0, W.unit(UP + s_ * 0.14 * math.sin(3 * i + u)), (25, 18, 44 + 12 * ((i + u) % 3)), (PAPER, GLASS, LEATHER)[(i + u) % 3] if (i * 3 + u) % 5 else W.BLUE, PC, 446, 1130) for u in range(4)]; [fill(w, c + s_ * e * 84 + UP * (150 + 0 * e), s_, UP, (100, 11, 68), GLASS, PC, 446, 1130) for e in (-1, 1)]; fill(w, c + UP * 196, UP, s_, (112, 11, 158), GLASS, PC, 446, 1130)
    for (x, z, C, nm, lg, f0) in ((-250, -760, GLASS, "that is her and she got one out of her pocket", True, P(0.8, 0, -0.6)), (120, -800, LEATHER, "that is the man with the beard and he is not allowed near case nine", False, P(-0.8, 0, -0.6))): c = P(x, FY + 8, z); f = W.unit(f0); man(w, c, UP, f, C, 1.6, ((0.9, 1.7), (0.9, 1.5)), 0.0, part=nm); h = c + UP * 313; hd(h, 46, W.unit(f - UP * 0.3), W.BLUE, PAPER if lg else GLASS, nm, lg); [fill(w, h + f * 40 - UP * (44 + 30 * g), W.unit(f + UP * 0.2), UP, (60 - 14 * g, 20, 30), PAPER, nm, 446, 1130) for g in range(3) if not lg]

    floors.lay(w, "rug", FY - 6, "that is the carpet and it is somewhere in there", LEATHER, PAPER)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is her and she got one out of her pocket", "that is the man with the beard and he is not allowed near case nine", "and that is the pin", "and that is the handle")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "glass": eye([-60, 160, -1950], [0, -20, 0], 92),
    "her": eye([-40, -350, -1980], [-60, -620, -740], 44),
    "over": eye([300, 1250, -1250], [0, -100, 0], 74),
}
PARTS = {"nucleus": "Microscope", "membrane": "Tracery", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Hollyhock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Space", 4), ("Squirrel", "Mass", 3), ("Mouse", "Time", 3), ("AntLion", "Charge", 4), ("Deathstalker", "Mass", 4))]
HIVES = []
