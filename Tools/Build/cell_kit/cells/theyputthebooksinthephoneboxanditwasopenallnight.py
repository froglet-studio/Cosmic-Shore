"""Shhh. You can only be in it one at a time.
"""
import math

import numpy as np

from figures import fill, man, on, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyputthebooksinthephoneboxanditwasopenallnight"
SEED = 4194
NAME = "You Can Have One and You Have to Put One Back"
DESCRIPTION = "There was a phone box and nobody rang anybody, and there was a library on a bus, and it stopped coming. And so there was no library and there was a box. And a lady had a cup of tea and she thought about it. And they bought it, and it was one pound. And they put shelves in it, and everybody brought a book, and it was full up. And it is red, and it has got a light on, so you can go in the middle of the night. And it is only big enough for one person, or one person and a thin one. And nobody stamps it. And you take one, and you put one back. And there is a man who takes the cowboy ones, and he puts back the cooking ones, and nobody knows whose they are. And there is one about how to get divorced and it keeps going in and out. And there is a queue, and it is raining, and they are all reading in the queue. And once, when a man was in there, choosing, it rang. And there is not a phone in it."
SUBJECT = "Phone box library, Westbury-sub-Mendip, red kiosk bought for a pound, take one and leave one"
ORIGIN = {
    "maker": "the light, it stays on all night",
    "today": "turn, turn, shhh, creak, ring ring",
    "needs": "one that you do not want any more",
}
BOX, BOOK, RAIN = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    hd = on(w, "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the phone box, those are the bars, the core is the light, those are the shelves, and that is the roof with the crown
    FY = -800; PB = "that is the phone box and it was a pound"; H = 520
    for o in (P(0, 0, -1), P(1, 0, 0), P(0, 0, 1), P(-1, 0, 0)):
        t = np.cross(UP, o)
        for r in range(18):
            y = FY + 40 + 82 * r
            for u in (-H, H): fill(w, o * H + t * (u * 0.985) + UP * y, W.unit(o), UP, (58, 58, 77), W.BLUE if r % 6 == 5 else BOX, PB, 446, 1130) if u > 0 else None
        for g in range(12):
            u = (g - 5.5) * 86; [fill(w, o * (H + 4) + t * u + UP * y, o, t, (100 if y > 500 or y < -700 else 44, 26, 81), W.BLUE if y == 610 and 1 < g < 10 else BOX, PB, 446, 1130) for y in (-752, 520, 610, 690) if np.linalg.norm(o * H + t * u + UP * y) < 1090]
        if o[2] > -0.5:
            for g in (-2, 0, 2): [fill(w, o * (H + 2) + t * g * 118 + UP * (-650 + 84 * r), o, UP, (17, 17, 79), BOX, "those are the bars and it used to be all glass", 446, 1130) for r in range(14)]
        else:
            [fill(w, o * (H + 2) + t * u + UP * (-650 + 84 * r), o, UP, (17, 17, 79), BOX, "those are the bars and it used to be all glass", 446, 1130) for u in (-400,) for r in range(14)]
    for r in range(5):
        S = 470 - 86 * r; y = 762 + (38, 78, 108, 128, 138)[r]; n = max(1, int(2 * S / 90)); [fill(w, P((i - (n - 1) / 2) * 2 * S / n, y, (j_ - (n - 1) / 2) * 2 * S / n), W.unit(P((i - (n - 1) / 2) * 0.16, 1, (j_ - (n - 1) / 2) * 0.16)), Z, (2 * S / n * 0.93, 20, 2 * S / n * 0.93), W.BLUE if (i + j_) % 5 == 0 else BOX, "and that is the roof", 446, 1130) for i in range(n) for j_ in range(n) if (i in (0, n - 1) or j_ in (0, n - 1)) and np.linalg.norm(P((i - (n - 1) / 2) * 2 * S / n, y, (j_ - (n - 1) / 2) * 2 * S / n)) < 1090]
    PK = "those are the books and there is one about cowboys"
    for (o, lim) in ((P(0, 0, 1), 5), (P(1, 0, 0), 5), (P(-1, 0, 0), 5)):
        t = np.cross(UP, o)
        for r in range(7):
            y = -640 + 172 * r; [fill(w, o * 440 + t * (g - 4) * 96 + UP * (y - 12), UP, t, (90, 15, 88), RAIN, "and those are the shelves", 446, 1130) for g in range(9) if np.linalg.norm(o * 440 + t * (g - 4) * 96 + UP * (y - 12)) > 520]
            for g in range(21):
                u = (g - 10) * 41; hgt = 96 + 34 * math.sin(2.3 * g + 1.7 * r + o[0]); q = o * 452 + t * u + UP * (y + hgt / 2 + 4)
                if (g * 5 + r * 3) % 13 == 0 or np.linalg.norm(q) < 530: continue
                fill(w, q, o, W.unit(UP + t * (0.3 if (g * 7 + r) % 11 == 0 else 0)), (32, 62, hgt * 0.9), W.BLUE if (3 * g + r) % 8 == 0 else BOOK if (g + 2 * r) % 3 else RAIN, PK, 446, 1130)
    # those are the people, they are reading in the queue, that is the lady with the cup of tea, and it is raining
    PQ = "those are the people and they are reading in the queue"
    for i in range(9):
        a = math.radians(208 + 15.5 * i); c = P(math.cos(a) * 760, FY + 10, math.sin(a) * 760); f = W.unit(P(0.75, 0, -0.6)); C = (RAIN, BOOK, BOX)[i % 3]; k = (1.5, 1.35, 1.6)[(i * 2) % 3]; man(w, c, UP, f, C, k, ((0.9, 1.4), (0.9, 1.4)), 0.0, part=PQ); hd(c + UP * k * 196, 28 * k, W.unit(f - UP * 0.4), W.BLUE, (BOOK, BOX, RAIN)[i % 3], PQ, i % 2 == 0); s_ = np.cross(UP, f); [fill(w, c + f * 112 * k * 0.75 + UP * 142 * k + s_ * e * 24, W.unit(-f + UP * 0.8 + s_ * e * 0.4), s_, (44, 11, 42), W.BLUE if e > 0 else BOOK, PQ, 446, 1130) for e in (-1, 1)]
        if i % 3 == 0: [fill(w, c + UP * (k * 262 + 18 * math.cos(math.tau * n / 9)) * 1 + P(math.cos(math.tau * n / 9), 0, math.sin(math.tau * n / 9)) * 76, W.unit(P(math.cos(math.tau * n / 9), 1.6, math.sin(math.tau * n / 9))), P(-math.sin(math.tau * n / 9), 0, math.cos(math.tau * n / 9)), (88, 12, 50), W.BLUE if n % 3 == 0 else RAIN, PQ, 446, 1130) for n in range(9)]
    [fill(w, P(math.cos(i * W.GOLDEN) * R, y, math.sin(i * W.GOLDEN) * R), W.unit(P(math.cos(i), 0, math.sin(i))), W.unit(P(0.12, 1, 0)), (13, 13, 82), W.BLUE if i % 4 == 0 else RAIN, "and it is raining", 446, 1130) for i in range(150) for R in [770 + 280 * ((i * 0.7549) % 1)] for y in [-620 + 1300 * ((i * 0.5698) % 1)] if 780 < np.hypot(R, y) < 1090]

    floors.lay(w, "stones", FY - 6, "that is the pavement and it is all puddles", BOOK, RAIN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are the people and they are reading in the queue", "those are the books and there is one about cowboys")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "box": eye([-60, 160, -1950], [0, 0, 0], 92),
    "queue": eye([60, -380, -1980], [0, -640, -740], 48),
    "books": eye([-700, 260, -1500], [60, 0, 300], 60),
}
PARTS = {"nucleus": "Lightship", "membrane": "Gaslights", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Grapevine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Mass", 3), ("Raccoon", "Time", 2), ("Mouse", "Mass", 4), ("Squirrel", "Space", 2), ("Gallus", "Charge", 4))]
HIVES = []
