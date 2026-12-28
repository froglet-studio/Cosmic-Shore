"""Come on. Come ON. Oh no.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X
import land
import room
import things as T
import world as W

KEY = "nothingcameoutandnothingcameoutandthenitallcameout"
SEED = 4235
NAME = "First There Is None and Then There Is Your Shirt"
DESCRIPTION = "It is upside down and it is a bottle, and you want some, and it will not. And you look up it. And there it is, all red, and it is looking at you. And it is not stuck. It is thinking. Because it is a runny thing and it is a stiff thing, and it can only be one of them at once, and it has to be pushed before it will be the other one. And your dad says, give it here. And he hits it on the bottom. And nothing. And he hits it again. And nothing. And there is a number on the neck, it is fifty seven, and somebody's auntie says that you have got to hit it on the number. And your brother says, use a knife. And your grandad says that in the war you had to ask it nicely. And everybody is looking at it. And the chips are getting cold. And then it goes, GLOP. And it was all of it. And it is on the chips, and it is over the chips, and it is on the cloth, and it is coming over the edge of the plate as slowly as anything, and there is a pea on top, and it is riding. And it is on Dad's shirt. And it is on the ceiling, and nobody knows how. And they measured it, some people did, and it goes slower than a tortoise. And it still got everybody. And there is none left for Mum."
SUBJECT = "Ketchup bottle, shear thinning fluid, tapping the 57 on the neck, slower than a tortoise"
ORIGIN = {
    "maker": "a thing that can only be runny if you hit it",
    "today": "give it here",
    "needs": "some left for Mum",
}
SAUCE, CHIPS, FAMILY = W.TEAMS


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the bottle and it is upside down, the core is the glop, and it was all of it
    FY = -800; PB = "that is the bottle and it was not stuck it was thinking"
    spin(P(0, 0, 0), [(505, 110), (560, 118), (570, 92), (660, 104), (760, 190), (850, 236), (1040, 236), (1050, 120)], PB, lambda m, a, i: CHIPS if m in (0, 1) else W.BLUE if m == 5 and (i % 5 == 0) else CHIPS if m == 5 and i % 2 else SAUCE, 48, 13)
    # that is the splat
    PS = "and that is the glop and it was all of it"
    for g in range(17):
        a = math.radians(-46 + 272 * g / 16); o = P(math.cos(a), 0, math.sin(a)); H = (330, 180, 420, 90, 260)[g % 5]; tube(w, [o * 470 - UP * 330, o * 590 - UP * 60, o * (680 + 20 * (g % 3)) + UP * (H * 0.6), o * (740 + 26 * (g % 3)) + UP * H], [86, 62, 38, 26], SAUCE, PS, 8, 50, lambda t, k: W.BLUE if t > 0.86 else SAUCE, th=8); ball(o * (762 + 30 * (g % 3)) + UP * (H + 74), P(34, 40, 34), SAUCE, PS, 22, 11, lambda v: W.BLUE if v[1] > 0.6 else SAUCE, None)
    for h_ in range(7):
        r = 400 + 55 * h_; k = round(math.tau * r / 58)
        for i in range(k):
            a = math.tau * (i + 0.5 * (h_ % 2)) / k
            if r > 560 + 130 * math.sin(3 * a + 0.6) + 60 * math.sin(7 * a): continue
            fill(w, P(math.cos(a) * r, -470 - 0.10 * (r - 400) - 16 * h_, math.sin(a) * r), W.unit(P(math.cos(a) * 0.3, 1, math.sin(a) * 0.3)), P(-math.sin(a), 0, math.cos(a)), (52, 9, math.tau * r / k * 0.93), W.BLUE if (i + h_) % 9 == 0 else SAUCE, PS, 446, 1130)
    # those are the chips, that is the plate, and that is the pea and it is riding
    PC = "those are the chips and they are getting cold"
    for g in range(74):
        a = g * W.GOLDEN; r = 480 + 290 * ((g * 0.7549) % 1); y = -640 + 34 * (g % 4); d = W.unit(P(math.cos(g * 2.1), 0.25 * math.sin(g * 1.3), math.sin(g * 2.1))); q = P(math.cos(a) * r, y, math.sin(a) * r); [fill(w, q + d * (m - 1) * 56, W.unit(UP - d * (UP @ d)), d, (40, 40, 53), W.BLUE if m == 2 and g % 3 == 0 else CHIPS, PC, 446, 1130) for m in range(3)]
    spin(P(0, 0, 0), [(-775, 420), (-720, 760), (-690, 880)], "that is the plate", lambda m, a, i: FAMILY if i % 2 else W.BLUE, 58, 20)
    PP = "and that is the pea and it is riding"; q = P(-40, -440, -640); ball(q + UP * 10, P(56, 54, 56), FAMILY, PP, 24, 12, lambda v: W.BLUE if v[1] > 0.75 else FAMILY, None); tube(w, [P(0, -520, -560), P(-20, -560, -700), P(-40, -640, -830), P(-40, -720, -880)], [80, 74, 60, 34], SAUCE, "and that is it coming over the edge as slowly as anything", 10, 46, lambda t, k: W.BLUE if k % 5 == 4 else SAUCE)
    # that is Dad, he hits it, that is Mum and there is none left, and that is Grandad and he says ask it nicely
    PD = "that is Dad and he says give it here"; c = P(-420, -770, -680); f = W.unit(P(0.6, 0, -0.8)); man(w, c, UP, f, FAMILY, 2.1, ((0.7, 1.9), (0.4, 1.7)), 0.2, part=PD); hd(c + UP * 412, 58, W.unit(f + UP * 0.4), W.BLUE, CHIPS, PD); [fill(w, c + UP * y + f * 68 + X * x, f, UP, (s, 13, s), SAUCE, "and that is his shirt", 446, 1130) for (x, y, s) in ((0, 270, 50), (30, 212, 36), (-26, 178, 30), (10, 140, 24))]
    PM = "that is Mum and there is none left"; c = P(390, -770, -690); f = W.unit(P(-0.35, 0, -1)); spin(c, [(0, 140), (180, 84), (300, 66)], PM, lambda m, a, i: W.BLUE if i % 4 == 0 else FAMILY, 36, 12); hd(c + UP * 352, 52, f, W.BLUE, SAUCE, PM, 0.9); s_ = np.cross(UP, f); disc(c + f * 110 + UP * 190, UP, 78, W.BLUE, PM, 34, 12); [rod(c + s_ * e * 64 + UP * 250, c + s_ * e * 60 + f * 90 + UP * 196, 22, W.BLUE, PM, 34) for e in (-1, 1)]
    for g in range(4): a = math.radians((5, 62, 118, 176)[g]); c = P(math.cos(a) * 930, -740, math.sin(a) * 900); f = P(-math.cos(a), 0, -math.sin(a)); man(w, c, UP, f, (FAMILY, CHIPS)[g % 2], 1.7, ((0.6, 1.0), (0.6, 1.0)), 0.0, part="and that is everybody and they are looking at it"); hd(c + UP * 333, 48, f, W.BLUE, (SAUCE, FAMILY)[g % 2], "and that is everybody and they are looking at it")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is Dad and he says give it here", "that is Mum and there is none left", "and that is the pea and it is riding", "and that is it coming over the edge as slowly as anything")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bottle": eye([-60, 160, -1950], [0, 60, 0], 92),
    "pea": eye([0, -260, -1850], [0, -520, -720], 54),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Birdcages", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Spruce", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.43},
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Megaloceros", "Mass", 2), ("MuskOx", "Space", 2), ("Siskin", "Time", 4), ("Smilodon", "Charge", 2), ("Walrus", "Mass", 2))]
HIVES = []
