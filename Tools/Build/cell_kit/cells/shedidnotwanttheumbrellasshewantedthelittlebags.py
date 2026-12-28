"""No, not the umbrella. The little sock that it came in.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "shedidnotwanttheumbrellasshewantedthelittlebags"
SEED = 4184
NAME = "Everybody Has Got One and Nobody Knows Where It Is"
DESCRIPTION = "You know when you get an umbrella, and it has got a little sleeve on, and you take it off, and you put it down, and that is the last time anybody sees it. She has got them. She was tidying up and she had seven, and she thought, why have I got seven. And then there was one in a shop on the floor with no umbrella, and she took it, and that was the start. And now she has got two thousand of them, and they are from seventy countries, and they are all hanging up on the wall. And it is on an island and you have to go on a boat. And there is a stripy one, and one with ducks on, and one for a doll's umbrella and it is as big as your finger. And when you go in she plays the accordion and she sings you a song about umbrellas. And you have to sing as well. And if it is raining, then she has not got an umbrella. She has not got one. She has only got the bags."
SUBJECT = "Umbrella Cover Museum, Peaks Island, two thousand umbrella sleeves, song on the accordion"
ORIGIN = {
    "maker": "the umbrella, it has not got anything on",
    "today": "la la la, squeeze, whoosh, la, everybody",
    "needs": "a tiny one for a doll",
}
SLEEVE, SPOT, ISLAND = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    hd = on(w, "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the biggest one, it is all empty, it has got a poppy thing and a loop, and the core was looking for it
    FY = -800; PS = "that is the biggest one and it is for a really big umbrella"
    prof = [(-470 + 84 * i) for i in range(19)]
    for (r, y) in enumerate(prof):
        t = r / 18; R = 670 - 60 * t - 490 * max(0, t - 0.42) ** 1.15 / 0.58 ** 1.15; n = max(9, int(math.tau * R / 96))
        for i in range(n):
            a = math.tau * (i + 0.5 * (r % 2)) / n; d = math.degrees(math.atan2(math.sin(a), math.cos(a))); op = 34 - 26 * t
            fold = 1 + 0.05 * math.sin(7 * a + 3 * t); q = P(math.cos(a) * R * fold, y, math.sin(a) * R * fold)
            if abs(d + 90) < op * (1.35 if abs(y) < 430 else 0.9) or not 520 < np.linalg.norm(q) < 1090: continue
            fill(w, q, P(math.cos(a), 0.1 + 0.4 * (t > 0.42), math.sin(a)) / np.linalg.norm(P(math.cos(a), 0.1 + 0.4 * (t > 0.42), math.sin(a))), W.unit(P(-math.sin(a), 0, math.cos(a))), (80, 14, math.tau * R * fold / n * 0.92), W.BLUE if r in (0, 18) else SPOT if (r % 6 in (2, 3) and i % 5 in (1, 2)) else SLEEVE, PS, 446, 1130)
    # those are the little ones, those are the stripy ones, and that is one for a doll
    PL = "those are the little ones and they are from seventy countries"
    for i in range(21):
        a = math.radians(-52 + 284 * i / 20); R = 900 + 45 * (i % 2); top = (430, 250, 340)[i % 3]; L = (7, 5, 8)[i % 3]; C = (ISLAND, SPOT, SLEEVE)[i % 3]; b0 = P(math.cos(a), 0, math.sin(a)) * R
        for g in range(L):
            rr = 62 - 5 * g; y = top - 74 * g
            for n in range(6): b = math.tau * n / 6 + 0.3 * g; o = P(math.cos(b), 0, math.sin(b)); q = b0 + o * rr + UP * y; fill(w, q, o, UP, (rr * 1.02, 11, 70), W.BLUE if g == 0 else (SPOT if C is not SPOT else ISLAND) if (g % 2 and i % 2) else C, PL, 446, 1130)
        fill(w, b0 + UP * (top + 66), P(math.cos(a), 0, math.sin(a)), UP, (16, 14, 46), W.BLUE, PL, 446, 1130)
    # that is the lady, she is doing the accordion, those are the people and they have to sing, and that is the boat
    PA = "that is the lady and that is the accordion"; c = P(-90, FY + 10, -690); f = P(0, 0, -1); man(w, c, UP, f, SPOT, 1.8, ((0.9, 1.5), (0.9, 1.5)), 0.0, part=PA); hd(c + UP * 352, 50, f, W.BLUE, SLEEVE, PA, True); [fill(w, c + UP * (226 + 8 * abs(g)) + f * 92 + X * g * 34, W.unit(X + UP * 0.12 * g), UP, (84, 24, 118 - 5 * abs(g)), W.BLUE if g % 2 == 0 else ISLAND, PA, 446, 1130) for g in range(-3, 4)]

    for i in range(15):
        a = math.radians(-34 + (214 - (-34)) * i / max(1, 15 - 1)); c = P(math.cos(a) * 690, FY + 10, math.sin(a) * 690); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (ISLAND, SPOT, SLEEVE)[i % len((ISLAND, SPOT, SLEEVE))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.4, ((0.6, 2.0), (0.6, 2.2)), 0.15, part="and those are the people and they have to sing as well"); hd(c + UP * 1.4 * 196, 27 * 1.4, W.unit(f + UP * 0.3), W.BLUE, (ISLAND, SPOT, SLEEVE)[(i + 1) % len((ISLAND, SPOT, SLEEVE))], "and those are the people and they have to sing as well", i % 3 == 0)

    floors.lay(w, "whirl", FY - 6, "that is the island", ISLAND, SPOT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the lady and that is the accordion", "those are the little ones and they are from seventy countries")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sleeve": eye([-60, 160, -1950], [0, 60, 0], 92),
    "song": eye([-120, -380, -1950], [-60, -600, -650], 40),
    "over": eye([1100, 1150, -1350], [0, 0, 0], 74),
}
PARTS = {"nucleus": "Candles", "membrane": "Buoys", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Time", 4), ("Flyingfish", "Charge", 5), ("Midge", "Space", 5), ("Fregata", "Mass", 4), ("Colugo", "Time", 4))]
HIVES = []
