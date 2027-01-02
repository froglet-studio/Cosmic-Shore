"""Dry your face. Now. Did he get the right one?
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thefishspatinhisfaceandhehadgotitright"
SEED = 4325
NAME = "He Got a Bit of Shrimp and He Did It Again"
DESCRIPTION = "And there is a fish who spits. And it is so that he can get flies, he spits them off a leaf and they fall in his mouth, and he does it from under the water and he does not miss. And so they put a television over his tank. And they showed him two ladies. And if he spat at this lady he got something to eat. And if he spat at that lady then he did not. And they were both of them ordinary. And he is a fish! He has not got any friends like that. He has not got the bit of brain that you do it with. And he had a look and he spat, and he got it wrong. And he did it again. And then he had got it. And then they showed him her with forty four other people, one after another. And he spat at her and he did not spit at them. And they made them all grey and they made their heads all the same shape, and he looked for a bit longer. And he spat. And it went right in her eye. And the man was wiping the glass all day. And then the man leaned over to see how he was getting on. And he knew him, as well."
SUBJECT = "Archerfish learn to recognise human faces and spit water jets at the right one on a screen, Oxford 2016"
ORIGIN = {
    "maker": "some people who wanted to see if he would know her",
    "today": "a bit of shrimp",
    "needs": "a fish who can spit",
}
FISH, LADY, TANK = W.TEAMS


def build(w):
    ball, rows, hd = on(w, "ball", "rows", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is her and she is on the television, and the core is her nose
    FY = -800; PL = "that is her and she is on the television"; PT_ = "that is the television and it is over his tank"
    for e in (-1, 1): [fill(w, P(e * 860, -480 + 80 * m, 40), P(0, 0, -1), UP, (76, 44, 74), W.BLUE if m % 6 == 0 else TANK, PT_, 446, 1130) for m in range(15) if math.hypot(860, -480 + 80 * m) < 1080]; 
    for y in (-520, 740): [fill(w, P(-780 + 82 * m, y, 40), P(0, 0, -1), X, (76, 44, 76), W.BLUE if m % 6 == 0 else TANK, PT_, 446, 1130) for m in range(20) if math.hypot(-780 + 82 * m, y) < 1080]
    for i in range(-8, 9):
        for j_ in range(-6, 9):
            x, y = i * 74 + 37 * (j_ % 2), j_ * 72 + 80; d = (x / 560) ** 2 + ((y - 90) / 590) ** 2
            if math.hypot(x, y) < 450 or y < -430 or y > 680 or abs(x) > 780: continue
            hair = y > 500 - 0.0008 * x * x and d < 1.5 or 1 <= d < 1.9
            if d >= 1 and not hair: continue
            if math.hypot(abs(x) - 330, y - 340) < 76: continue
            fill(w, P(x, y, 90), P(0, 0, -1), UP, (69, 18, 67), FISH if hair and (i + j_) % 5 else W.BLUE if hair else LADY, "and that is her hair and it is ordinary" if hair else PL, 446, 1130)
    for e in (-1, 1): fill(w, P(e * 330, 345, 74), P(0, 0, -1), X, (52, 20, 110), W.BLUE, "and those are her eyes and one of them is wet", 446, 1130); fill(w, P(e * 330, 345, 40), P(0, 0, -1), UP, (44, 16, 40), TANK, "and those are her eyes and one of them is wet", 446, 1130); fill(w, P(e * 335, 420, 60), P(0, 0, -1), W.unit(P(1, -e * 0.14, 0)), (18, 18, 130), TANK, PL, 446, 1130)
    # that is him and he is looking up out of the water, and that is the spit and it went right in her eye
    PF = "that is him and he does not miss"; c = P(-520, -520, -520); f = W.unit(P(0.42, 0.72, 0.3)); s_ = W.unit(np.cross(f, Z)); rows(c, P(118, 96, 74), 40, 13, PF, lambda q, r, i: TANK if r % 3 == 1 else W.BLUE if r % 3 == 2 and i % 3 == 0 else FISH, lambda q: True, f, W.unit(np.cross(P(0, 0, -1), f)))
    [fill(w, c - f * (150 + 40 * m) + W.unit(np.cross(P(0, 0, -1), f)) * e * 40 * m, P(0, 0, -1), W.unit(-f + W.unit(np.cross(P(0, 0, -1), f)) * e * 0.8), (50, 13, 60), FISH, "and that is his tail", 446, 1130) for m in range(3) for e in (-1, 1)]; ball(c + f * 74 - Z * 66 + P(0, 10, 0), P(26, 26, 20), W.BLUE, PF, 18, 12, None, None)
    PS = "and that is the spit and it went right in her eye"; a = c + f * 150; b = P(-330, 330, 0); [ball(a + (b - a) * t + P(-150 * math.sin(math.pi * t), 60 * math.sin(math.pi * t), -120 * math.sin(math.pi * t)), P(27, 27, 27) * (1 - 0.1 * (m % 3)), W.BLUE if m % 3 == 0 else FISH, PS, 18, 12, None, None) for m in range(11) for t in [(m + 0.4) / 11]]
    # that is the man who wipes it, and that is the lady and it is really her, and that is the shrimp
    PM = "that is the man who has to wipe the glass"; c = P(300, FY + 14, -740); f = W.unit(P(-0.5, 0.2, -0.8)); man(w, c, UP, W.unit(P(-0.5, 0, -0.8)), LADY, 1.9, ((0.4, 1.5), (0.7, 0.5)), 0.0, part=PM); hd(c + UP * 372, 54, f, W.BLUE, TANK, PM); q = c + f * 96 + UP * 400 - X * 90; [fill(w, q + X * i * 40 + UP * j_ * 34, f, X, (32, 20, 38), W.BLUE if (i + j_) % 2 else FISH, "and that is his cloth", 446, 1130) for i in (0, 1) for j_ in (0, 1, 2)]
    PR = "that is the shrimp and he has earned it"; c = P(-60, FY + 60, -760); [fill(w, c + P(math.cos(b) * 74, math.sin(b) * 62 + 30, 0), P(math.cos(b), math.sin(b), 0), P(-math.sin(b), math.cos(b), 0), (54 - 5 * m, 26, 40), LADY if m % 2 else W.BLUE, PR, 446, 1130) for m in range(7) for b in [-0.5 + 0.52 * m]]
    PO = "those are the other forty four and he did not spit at them"
    for g in range(11): a = math.radians(-20 + 22 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); c = o * 800 + UP * (FY + 130); [fill(w, c + s_ * i * 50 + UP * j_ * 50, -o, UP, (48, 16, 48), TANK, PO, 446, 1130) for i in (-1, 0, 1) for j_ in (-2, -1, 0, 1)]; hd(c - o * 50, 52, -o, (LADY, FISH)[g % 2] if g % 3 else W.BLUE, (FISH, TANK, LADY)[g % 3], PO)

    floors.lay(w, "ripples", FY - 6, "and that is the water and he lives in it", LADY, FISH)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the spit and it went right in her eye", "that is him and he does not miss", "and that is his tail", "and those are her eyes and one of them is wet", "that is the shrimp and he has earned it", "and that is his cloth", "that is the man who has to wipe the glass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "lady": eye([-60, 160, -1950], [0, 60, 0], 98),
    "fish": eye([-500, -200, -1850], [-260, -460, -500], 60),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Buoys", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hymenocera", "Mass", 4), ("Cucumaria", "Space", 4), ("Guitarfish", "Charge", 4), ("Zalophus", "Time", 2), ("SpinyLobster", "Charge", 4))]
HIVES = []
