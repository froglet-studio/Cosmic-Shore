"""Anything to declare? Any fruit? Any meat? Any EGGS?
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import land
import room
import things as T
import world as W

KEY = "hehadachocolateegganditwasagainstthelaw"
SEED = 4197
NAME = "It Is Because You Might Eat the Little Man by Mistake"
DESCRIPTION = "It is the border, and there is a man in a hat, and there is a big metal table, and there is a dog. And he says, what is in the bag. And there is a chocolate egg in it. And everybody stops. And he puts gloves on. Because there is a toy in it, and it is in a little yellow barrel, and there is a law from before my granny, and it says you are not allowed to have a thing in the middle of a sweet if you cannot eat the thing. And you can bring a cheese. And you can bring a sword if it is in the right box. And you cannot bring the egg. And they have got a room, and it is all eggs, and there are thousands and thousands, and they have got foil on, and it is all shiny. And the dog knows. He sat down next to the bag, and that means egg. And there are two men and they had six, and they sat in the car for two hours. And at night the man in the hat goes in the egg room. And he sits down. And he puts one together, and it is a hippo, and it has got a skateboard."
SUBJECT = "Surprise eggs seized at the border, 1938 food law on objects inside sweets"
ORIGIN = {
    "maker": "the little man, he is in his yellow barrel",
    "today": "crack, crinkle, sniff, sit, anything to declare",
    "needs": "the bit of paper that tells you how",
}
EGG, OFFICER, FOIL = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, hd, dog = on(w, "ball", "hd", "dog")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the egg, it is chocolate, it has come open, the core is the toy, that is the top half and that is the foil
    FY = -800; PE = "that is the egg and it is against the law"
    def half(c, ax, up, n0, C1, C2, part, R, s):
        e1 = W.unit(np.cross(ax, Z)) if abs(ax[2]) < 0.9 else X; e2 = np.cross(ax, e1)
        for (i, v) in enumerate(W.fibonacci(n0)):
            if v[1] > 0.02: continue
            lo = e1 * v[0] + e2 * v[2] + ax * v[1] * up; edge = 0.05 * math.sin(5 * math.atan2(v[2], v[0])) + 0.03 * math.sin(11 * math.atan2(v[2], v[0]))
            if v[1] > -0.04 + edge: continue
            for (rr, C) in ((R, C1), (R - 34, C2)):
                q = c + lo * rr
                if 508 < np.linalg.norm(q) < 1088: nx = W.unit(e1 * v[0] + e2 * v[2] + ax * v[1] / up); fill(w, q, nx, W.unit(np.cross(nx, P(0.3, 0.2, 1))), (s, 14, s), W.BLUE if C == C2 or i % 14 == 0 else C, part, 446, 1130)
    half(P(0, -130, 40), W.unit(P(0.06, 1, -0.08)), 1.0, 620, EGG, W.BLUE, PE, 640, 72)
    half(P(30, 330, 140), W.unit(P(-0.32, -1, -0.34)), 1.12, 560, EGG, W.BLUE, "and that is the top of it and it went crack", 600, 70)
    PF = "that is the foil and it is all shiny"
    for j in range(9):
        a = math.radians(-60 + 300 * j / 8); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a))
        for g in range(6): b = 0.28 * g; q = o * (668 + 150 * math.sin(b)) + UP * (-560 + 88 * g - 40 * (g > 3) * (g - 3) ** 2) ; nx = W.unit(o * math.cos(0.5 * b) + UP * 0.4 * math.sin(b)); [fill(w, q + t * u * (74 - 9 * g), W.unit(nx + t * u * 0.4), W.unit(UP + o * 0.4 * g / 5), (68 - 8 * g, 12, 80), W.BLUE if (g + j) % 4 == 0 else FOIL if (g + j) % 2 else OFFICER, PF, 446, 1130) for u in (-0.5, 0.5)]
    # that is the man in the hat, he has got gloves on, that is the dog and he sat down, that is the bag, and that is the egg room
    PM = "that is the man in the hat and he has got gloves on"; c = P(-260, FY + 10, -700); f = W.unit(P(0.85, 0, -0.5)); man(w, c, UP, f, OFFICER, 1.85, ((0.9, 1.6), (0.9, 1.9)), 0.0, part=PM); hd(c + UP * 362, 52, f, W.BLUE, OFFICER, PM, False); [fill(w, c + UP * (430 + 16 * g) + f * (22 - 14 * g), UP, f, (112 - 22 * g, 24, 112 - 22 * g), FOIL if g == 0 else OFFICER, PM, 446, 1130) for g in range(2)]
    dog(P(150, FY + 8, -770), W.unit(P(-0.9, 0, -0.42)), FOIL, 1.9, OFFICER, "that is the dog and he sat down and that means egg", 0.7, -0.3)
    PG = "and that is the bag"; q = P(-60, FY + 60, -800); [fill(w, q + o * 64 + UP * 0, o, UP, (120, 15, 96), EGG, PG, 446, 1130) for o in (Z, -Z)]; [fill(w, q + X * e * 70, X, UP, (106, 15, 96), EGG, PG, 446, 1130) for e in (-1, 1)]; ball(q + UP * 74, P(36, 48, 36), W.BLUE, PG, 20, 12, None, None)
    PR = "and that is the egg room and there are thousands and thousands"
    for i in range(46):
        a = math.radians(-34 + 248 * ((i * 0.7549) % 1)); R = 640 + 190 * ((i * 0.5698) % 1); lay = i % 3; q = P(math.cos(a) * R, FY + 50 + 74 * lay * (R < 760), math.sin(a) * R); C = (FOIL, EGG, OFFICER)[(i * 2) % 3]; ball(q, P(40, 52, 40), C, PR, 24, 13, (lambda v, C=C: W.BLUE if v[1] > 0.55 else C), None)

    for i in range(23):
        for j_ in range(23):
            x, z = (i - 11) * 90, (j_ - 11) * 90; q = P(x, FY - 6, z); r_ = math.hypot(x, z)
            if np.linalg.norm(q) < 1102: fill(w, q, UP, Z, (85, 13, 85), W.BLUE if j_ == 4 or (i + j_ * 2) % 15 == 0 else OFFICER if (i + j_) % 2 else FOIL, "that is the floor at the border and there is a line on it", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the man in the hat and he has got gloves on", "that is the dog and he sat down and that means egg", "and that is the bag")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "egg": eye([-60, 160, -1950], [0, 60, 0], 92),
    "border": eye([0, -380, -1980], [-40, -600, -740], 44),
    "side": eye([-1500, 500, -1200], [0, 60, 0], 80),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Signals", "cytoplasm": ("Key", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 3), ("Moth", "Space", 2))]
HIVES = []
