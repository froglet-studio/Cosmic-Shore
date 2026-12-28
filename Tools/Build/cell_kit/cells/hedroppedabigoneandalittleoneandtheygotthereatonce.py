"""Mind your heads! There are two! There is a big one!
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hedroppedabigoneandalittleoneandtheygotthereatonce"
SEED = 4259
NAME = "The Tower Was Already Leaning and So It Was Easy"
DESCRIPTION = "Everybody knew that a big one falls faster. And they knew it because it was in a book, and the book was two thousand years old, and nobody had gone and looked. And there was a man and he had got a beard and he said, has anybody tried it. And they all said, it is in the book. And there was a tower in his town, and it was a bit over, because somebody had put it on some mud. And so it was very good for dropping things off. And he went up, and it was two hundred and ninety four steps, and you walk like you are on a boat. And he had got a big ball like a melon, and a little ball like a plum. And down at the bottom there were all the professors with their arms folded, and there was a lady with her washing. And he held them out. And he let go. And they went past the bells, and they went past a pigeon, and they went past another pigeon. And they were next to each other all the way down, like two friends. And there was one bang. And there was not two. And it was very quiet. And one professor said, the wind did it. And one professor said, do it again. And one of them went and he looked at the book and he turned over two pages. And some people say that he never did it, and that it is only a story. And there are two dents. And there is a boy, and he has gone home, and he is on the roof with a cabbage and a pea."
SUBJECT = "Galileo, Leaning Tower of Pisa, two balls of different weight fall together, Aristotle's book, professors watching"
ORIGIN = {
    "maker": "a book that was two thousand years old",
    "today": "has anybody tried it",
    "needs": "another go",
}
TOWER, BALLS, CLEVER = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, hd, spin = on(w, "ball", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the tower and it is a bit over, and the core is the bells
    FY = -800; PT_ = "that is the tower and somebody put it on some mud"; ax = W.unit(P(0.20, 1, 0.06)); sx = W.unit(np.cross(ax, Z)); sz = np.cross(sx, ax); base = P(-60, 0, 40)
    for lv in range(8):
        y0 = -700 + 212 * lv; r = 545 if lv < 7 else 400
        if y0 > 850: continue
        k = 20 if lv < 7 else 14
        for i in range(k):
            a = math.tau * (i + 0.5) / k; o = sx * math.cos(a) + sz * math.sin(a); t_ = -sx * math.sin(a) + sz * math.cos(a)
            if o[2] < -0.45 and -330 < y0 + 100 < 300: continue
            [fill(w, base + o * r + ax * (y0 + 28 + 47 * m), o, ax, (34, 13, 44), W.BLUE if m == 2 else TOWER, PT_, 446, 1130) for m in range(3)]; [fill(w, base + o * r + t_ * e * 44 + ax * (y0 + 160), o, W.unit(t_ * e + ax * 0.8), (24, 13, 62), TOWER, PT_, 446, 1130) for e in (-1, 1)]
        k2 = 40 if lv < 7 else 28
        for i in range(k2):
            a = math.tau * i / k2; o = sx * math.cos(a) + sz * math.sin(a); t_ = -sx * math.sin(a) + sz * math.cos(a)
            if o[2] < -0.45 and -330 < y0 + 198 < 300: continue
            fill(w, base + o * (r + 16) + ax * (y0 + 200), ax, t_, (84, 22, math.tau * r / k2 * 0.95), W.BLUE if i % 5 == 0 else (BALLS, CLEVER)[lv % 2], PT_, 446, 1130)
    # those are the two balls and they are next to each other like two friends
    PB = "those are the two balls and they are next to each other"; q = P(735, 60, -330); ball(q, P(125, 125, 125), BALLS, PB, 42, 15, lambda v: W.BLUE if v @ W.unit(P(-0.4, 0.5, -0.8)) > 0.88 else BALLS, None); ball(q + P(-205, 6, -90), P(56, 56, 56), BALLS, PB, 30, 13, None, None)
    [fill(w, q + P(x, 180 + 66 * m, z), Z, UP, (12, 12, 56), BALLS if m % 3 else W.BLUE, "and that is how fast", 446, 1130) for (x, z) in ((-80, 0), (0, -30), (80, 0), (-205, -90)) for m in range(9) if x != -205 or m > 0]
    # that is him at the top and he has let go
    PG = "that is him and he let go"; c = P(420, 720, -240); f = W.unit(P(0.8, 0, -0.6)); s_ = np.cross(UP, f); man(w, c, UP, f, CLEVER, 1.35, ((1.0, 0.3), (1.0, 0.3)), 0.0, part=PG); hd(c + UP * 264, 40, W.unit(f - UP * 0.5), W.BLUE, BALLS, PG); [fill(w, c + UP * (232 - 20 * m) + f * 40, f, UP, (44 - 9 * m, 13, 24), BALLS, "and that is his beard", 446, 1130) for m in range(3)]
    # those are the professors, their arms are folded, and that is the book
    PP = "those are the professors and they have folded their arms"
    for g in range(10):
        a = math.radians(-60 + 26.6 * g); c = P(math.cos(a) * 820, FY + 10, math.sin(a) * 800); f = W.unit(P(-math.cos(a), 0, -math.sin(a) - 0.7)); s_ = np.cross(UP, f); C = (CLEVER, BALLS)[g % 2]; spin(c, [(0, 116), (170, 66), (270, 58), (296, 28)], PP, lambda m, a_, i: W.BLUE if i % 6 == 0 else C, 36, 12); hd(c + UP * 346, 48, f, W.BLUE, TOWER, PP); [fill(w, c + f * 78 + UP * (206 + 20 * e) + s_ * (z - 1) * 38, f, W.unit(s_ + UP * 0.25 * e), (21, 21, 36), C, PP, 446, 1130) for e in (-1, 1) for z in range(3)]; [fill(w, c + UP * 392, UP, W.unit(s_ + f), (104, 14, 104), (BALLS, CLEVER)[g % 2], PP, 446, 1130)]
    PK = "and that is the book and he turned over two pages"; c = P(-90, FY + 40, -790); [fill(w, c + X * e * (52 + 74 * i) + UP * (120 + 12 * (1 - i)) + Z * (j_ - 0.5) * 66, W.unit(UP - X * e * 0.12 - Z * 0.45), X, (62, 16, 71), W.BLUE if (i + j_) % 2 else TOWER, PK, 446, 1130) for e in (-1, 1) for i in range(2) for j_ in range(2)]; [fill(w, c + UP * (30 + 48 * m), Z, UP, (64, 50, 45), CLEVER, PK, 446, 1130) for m in range(2)]
    # that is the lady with the washing and that is the pigeon, and that is the boy with the cabbage and the pea
    PL = "that is the lady with her washing"; c = P(210, FY + 10, -790); f = W.unit(P(0.1, 0, -1)); s_ = np.cross(UP, f); spin(c, [(0, 126), (150, 72), (255, 58), (285, 30)], PL, lambda m, a, i: W.BLUE if i % 5 == 0 else BALLS, 36, 12); hd(c + UP * 336, 47, W.unit(f + UP * 0.6), W.BLUE, CLEVER, PL, 1.0); spin(c + f * 118 + UP * 170, [(0, 56), (50, 84)], PL, lambda m, a, i: TOWER, 30, 12); [ball(c + f * 118 + s_ * (i - 1) * 40 + UP * 236, P(36, 30, 36), W.BLUE if i == 1 else CLEVER, PL, 20, 11, None, None) for i in range(3)]
    for (x, y, z) in ((610, 420, -420), (560, -250, -520), (-560, 520, -430)): c = P(x, y, z); ball(c, P(46, 30, 30), CLEVER, "and that is a pigeon", 20, 12, None, None); ball(c + P(-46, 24, 0), P(24, 24, 24), CLEVER, "and that is a pigeon", 16, 11, None, None); [fill(w, c + P(6, 30 + 20 * m, e * (30 + 36 * m)), W.unit(P(0, 1, -e * 0.4)), Z, (50 - 14 * m, 12, 38), W.BLUE if m else CLEVER, "and that is a pigeon", 446, 1130) for e in (-1, 1) for m in range(2)]

    floors.lay(w, "sunflower", FY - 6, "and that is the square and it has got two dents", TOWER, CLEVER)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is him and he let go", "and that is the book and he turned over two pages", "that is the lady with her washing", "those are the two balls and they are next to each other")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tower": eye([-60, 160, -1950], [60, 60, 0], 92),
    "balls": eye([500, 200, -1900], [600, 100, -300], 52),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Bells", "membrane": "Compasses", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dryocopus", "Mass", 4), ("Amphiprion", "Charge", 4), ("Thunnus", "Time", 4), ("Flounder", "Space", 4), ("SpiderCrab", "Time", 4))]
HIVES = []
