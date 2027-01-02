"""It is not butter. How do you know? It is PINK.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thelawsaidithadtobepinksothatyouknew"
SEED = 4196
NAME = "The Cows Were Very Cross and They Had a Man in a Hat"
DESCRIPTION = "There was butter, and it was from a cow, and it was yellow. And then somebody made one that was not from a cow, and it was cheaper, and it was yellow as well. And the butter people went mad. And they said, it is a trick. And they went to the king of the state, and they said, make it another colour. And he did. And it was the law. It had to be PINK. And there was a pink sandwich, and there was a pink potato, and nobody wanted it, and that was the idea. And there were other places, and it had to be white, and it came with a little red berry of colour in the bag, and you had to squeeze it and squeeze it, and all the children had to do the squeezing. And there were butter spies. And ladies went over the border in the car, and they came back very slowly, with a hundred packets under a blanket. And the judges had a look, and they had wigs, no, they did not, and they said you cannot make a person have pink. And there was a cow outside. And she had not said anything about it at all."
SUBJECT = "Pink margarine laws of the 1890s, butter against margarine, colour berry, smuggling over the state line"
ORIGIN = {
    "maker": "the berry, that is where the pink is",
    "today": "squeeze, squidge, moo, order, order",
    "needs": "a sandwich that is the right colour",
}
PINK, HANDS, WHITE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, hd = on(w, "ball", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the bag, it is the margarine, the core is the berry, it is going pink, and those are the hands and they have to squeeze it
    FY = -800; PB = "that is the bag and you have to squeeze it and squeeze it"
    ds = [P(e * math.cos(a) * 1.0, math.sin(a), -0.15) for e in (-1, 1) for a in (0.75, 0.05, -0.7)]
    for (i, v) in enumerate(W.fibonacci(1080)):
        sx, sy, sz = [abs(t) ** 0.7 * (1 if t > 0 else -1) for t in v]; q = P(sx * 760, sy * 610 + 20, sz * 560); m = math.hypot(q[0], q[1])
        if v[2] < 0 and m < 400: continue
        nx = W.unit(P(v[0] / 760, v[1] / 610, v[2] / 520)); dent = sum(max(0, 1 - np.linalg.norm(v - W.unit(d)) / 0.42) for d in ds); q = q * (1 - 0.14 * dent)
        if not 505 < np.linalg.norm(q) < 1085: continue
        sw = math.sin(3 * math.atan2(q[1], q[0]) + 0.011 * m + 2.2 * v[2]); pink = sw > (m - 560) / 300 if v[2] < 0.1 else sw > 0.35
        fill(w, q, nx, W.unit(np.cross(nx, P(0.2, 1, 0.1))), (64, 13, 64), W.BLUE if i % 12 == 0 else PINK if pink else WHITE, PB, 446, 1130)
    for e in (-1, 1): [fill(w, P(x, 20 + e * (672 + 10 * math.sin(0.05 * x)), 20), Z, X, (52, 15, 60), W.BLUE if (x // 66) % 3 == 0 else WHITE, "and that is the crinkly end", 446, 1130) for x in range(-528, 529, 66)]
    PH = "those are the hands and it is all the children"
    for (n_, d) in enumerate(ds):
        d = W.unit(d); b = P(d[0] * 660, d[1] * 540 + 20, -120); out = W.unit(P(d[0], d[1] * 0.8, -0.1)); t = W.unit(np.cross(out, Z)); C = HANDS
        for g in range(4): off = t * (g - 1.5) * 46; tube(w, [b + out * 190 + off * 0.8, b + out * 96 + off - Z * 90, b + out * 40 + off - Z * 170], [27, 26, 24], C, PH, 5, 48, lambda t_, k: W.BLUE if t_ > 0.8 else C, th=12)
        tube(w, [b + out * 290 + Z * 20, b + out * 200], [66, 74], C, PH, 8, 62, lambda t_, k: W.BLUE if t_ < 0.3 else C, th=14)
    # that is the judge, that is the cow and she has not said anything, those are the butter spies, and that is the pink sandwich
    PC = "that is the cow and she has not said anything about it"; c = P(330, FY + 10, -640); f = W.unit(P(-0.85, 0, -0.5)); s_ = np.cross(UP, f); tube(w, [c + UP * 190 - f * 150, c + UP * 200 - f * 40, c + UP * 196 + f * 90], [74, 84, 72], WHITE, PC, 10, 62, lambda t, k: PINK if (k * 3 + int(t * 9)) % 5 == 0 else WHITE, th=15); [fill(w, c + f * a + s_ * e * 46 + UP * (34 + 62 * g), f, UP, (36, 36, 58), W.BLUE if g == 0 else WHITE, PC, 446, 1130) for a in (-130, 70) for e in (-1, 1) for g in range(2)]; h = c + f * 178 + UP * 268; ball(h, P(56, 56, 56), WHITE, PC, 26, 14, None, None); ball(h + f * 62 - UP * 22, P(38, 34, 38), PINK, PC, 21, 13, None, None); [fill(w, h + s_ * e * 72 + UP * 14, f, W.unit(s_ * e - UP * 0.2), (30, 12, 50), WHITE, PC, 446, 1130) for e in (-1, 1)]; [fill(w, h + s_ * e * (34 + 8 * g) + UP * (62 + 26 * g), f, W.unit(UP + s_ * e * 0.5), (15, 15, 28), W.BLUE, PC, 446, 1130) for e in (-1, 1) for g in (0, 1)]; [fill(w, h + f * 50 + s_ * e * 25 + UP * 18, f, UP, (13, 12, 16), W.BLUE, PC, 446, 1130) for e in (-1, 1)]
    PJ = "that is the judge and he said you cannot make a person have pink"; c = P(-250, FY + 10, -720); f = W.unit(P(0.4, 0, -0.9)); man(w, c, UP, f, HANDS, 1.8, ((0.8, 2.2), (0.4, 0.6)), 0.0, part=PJ); hd(c + UP * 352, 52, f, W.BLUE, W.BLUE, PJ, True); q = P(-60, FY + 60, -830); [fill(w, q + UP * 32 * g, UP, X, (118, 25, 100), PINK if g == 1 else W.BLUE if g == 3 else HANDS, "and that is the pink sandwich", 446, 1130) for g in range(3)]

    for i in range(13):
        a = math.radians(20 + (190 - (20)) * i / max(1, 13 - 1)); c = P(math.cos(a) * 740, FY + 10, math.sin(a) * 740); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (HANDS, PINK)[i % len((HANDS, PINK))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.4, ((0.4, 0.4), (0.8, 1.9)), 0.15, part="those are the butter spies and they have got hats on"); hd(c + UP * 1.4 * 196, 27 * 1.4, W.unit(f + UP * 0.3), W.BLUE, (HANDS, PINK)[(i + 1) % len((HANDS, PINK))], "those are the butter spies and they have got hats on", i % 3 == 0)

    floors.lay(w, "steps", FY - 6, "that is the floor of the dairy", HANDS, PINK)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the cow and she has not said anything about it", "that is the judge and he said you cannot make a person have pink", "those are the hands and it is all the children")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bag": eye([-60, 160, -1950], [0, 20, 0], 92),
    "cow": eye([40, -380, -1980], [60, -600, -680], 46),
    "side": eye([1500, 600, -1200], [0, 20, 0], 78),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Knotwork", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hops", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mantid", "Time", 4), ("Dynastes", "Charge", 4), ("Meleagris", "Space", 4), ("Alucita", "Mass", 4), ("Helix", "Time", 4))]
HIVES = []
