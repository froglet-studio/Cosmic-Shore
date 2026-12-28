"""Thank you. What is that. What has SHE got.
"""
import math

import numpy as np

from figures import fill, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "shegotagrapeandigotacucumberanditisnotfair"
SEED = 4368
NAME = "She Liked It Until She Saw What the Other One Had"
DESCRIPTION = "And there were two monkeys and they lived next to each other and they could see. And there was a lady, and if you give her a stone then she gives you a bit of cucumber. And it is a good job. And they did it twenty five times and nobody minded. And then the lady gave the other one a GRAPE. For the same stone! And this one saw. And she looked at the stone, and she knocked it on the wall, to see if it was a bad stone. And she gave it to the lady. And she got cucumber. And she looked at it. And she put her arm out of the hole, and she threw it at her! She threw it right at the lady. And she banged on the table and she shook the window. And it was the same cucumber as before. There was nothing wrong with it. And the other one was eating her grape, and she was looking the other way. And a man showed it to some people in suits and they laughed and laughed and then they stopped laughing. And there was one monkey, once, who would not eat her grape, until the other one had got one."
SUBJECT = "Capuchin monkeys reject unequal pay, cucumber and grape, Sarah Brosnan and Frans de Waal 2003, inequity aversion"
ORIGIN = {
    "maker": "a stone that is worth a bit of cucumber",
    "today": "a window with a hole in it",
    "needs": "one monkey who would not eat hers",
}
FUR, GRAPE, CUKE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    def mask(fn, z, part, s=74):
        for i in range(-14, 15):
            for j_ in range(-14, 15):
                x, y = i * s + s / 2 * (j_ % 2), j_ * s * 0.97 + 10; C = fn(x, y)
                if C is not None and 468 < math.hypot(x, y) < 1062 and y > -700: fill(w, P(x, y, z), P(0, 0, -1), UP, (s - 5, 18, s - 7), C, part, 446, 1130)
    # that is her and it is not fair, and the core is her mouth and it is wide open
    FY = -800; PF = "that is her and it is not fair"; PG = "those are the grapes and they are not for her"; PC = "and that is the cucumber and it is coming at you"
    def face(x, y):
        a = abs(x)
        if math.hypot(a - 760, y - 170) < 150: return W.BLUE if math.hypot(a - 760, y - 170) < 80 else FUR
        q = (x / 700) ** 2 + ((y - 80) / 780) ** 2
        if q > 1 or y < -620: return None
        if ((a - 290) / 104) ** 2 + ((y - 560) / 84) ** 2 < 1 and y < 560 + 0.5 * (a - 230): return GRAPE
        if y > 690 - 0.5 * a + 0 or q > 0.80: return FUR
        return W.BLUE if y > 420 or a > 480 else CUKE if y < -430 else W.BLUE
    mask(face, 50, PF)
    for e in (-1, 1): [fill(w, P(e * (150 + 66 * m), 636 + 34 * m, 4), P(0, 0, -1), W.unit(P(1, e * 0.5, 0)), (44, 18, 70), FUR, "and those are her eyebrows and they are cross", 446, 1130) for m in range(4)]
    for i in range(18): a = math.tau * (i + 0.5) / 18; fill(w, P(math.cos(a) * 505, math.sin(a) * 505, -30), W.unit(P(math.cos(a) * 0.5, math.sin(a) * 0.5, -0.8)), P(-math.sin(a), math.cos(a), 0), (52, 20, 160), CUKE, "and that is her lip", 446, 1130)
    def cuke(c, n, R, Q): n = W.unit(n); disc(c, n, R, GRAPE, Q, 34, 15, lambda t: CUKE if t > 0.8 else W.BLUE); s_ = W.unit(np.cross(n, UP)); u_ = np.cross(n, s_)
    for g in range(8):
        a = math.radians(-20 + 32 * g); r = 700 + 22 * g; q = P(math.cos(a) * r * 1.05, math.sin(a) * r * 0.92 + 40, -430 + 18 * g)
        if np.linalg.norm(q) < 1050: cuke(q, P(math.sin(g * 1.7) * 0.7, math.cos(g * 1.7) * 0.5, -1), 70 + 12 * (g % 3), PC)
    # that is the other one and she is eating hers, and that is the lady
    def monkey(c, f, C, Q, k=1.0): f = W.unit(f); s_ = np.cross(UP, f); spin(c, [(0, 82 * k), (90 * k, 84 * k), (170 * k, 52 * k)], Q, lambda m, a, i: W.BLUE if i % 5 == 0 else C, 36, 12); h = c + UP * 232 * k; hd(h, 58 * k, f, W.BLUE, C, Q); [ball(h + s_ * e * 72 * k, P(25, 25, 25) * k, C, Q, 17, 11, None, None) for e in (-1, 1)]; tube(w, [c - f * 80 * k + UP * 30, c - f * 150 * k + UP * 70 * k, c - f * 170 * k + UP * 160 * k, c - f * 120 * k + UP * 210 * k], [15, 15, 14, 11], C, Q, 6, 34); [rod(c + (UP * 130 + s_ * e * 60) * k, c + (UP * 110 + s_ * e * 40 + f * 110) * k, 15, C, Q, 36) for e in (-1, 1)]
    monkey(P(-330, FY + 14, -660), P(-0.6, 0, -0.75), GRAPE, "that is the other one and she is looking the other way", 1.35); PW = "and that is the grape"; ball(P(-330 - 100, FY + 190, -660 - 120), P(44, 48, 44), GRAPE, PW, 24, 12, None, None); rod(P(-430, FY + 240, -780), P(-420, FY + 274, -776), 9, W.BLUE, PW, 30)
    PL = "that is the lady and she has got it on her glasses"; c = P(330, FY + 14, -690); f = W.unit(P(-0.7, 0.1, -0.6)); spin(c, [(0, 126), (180, 90), (280, 64), (314, 32)], PL, lambda m, a, i: W.BLUE if i % 3 else CUKE, 40, 12); hd(c + UP * 372, 55, f, W.BLUE, FUR, PL); cuke(c + UP * 380 + f * 78, f, 44, PL); PB = "and that is the bucket of stones"; b = P(60, FY + 14, -780); spin(b, [(0, 70), (110, 88)], PB, lambda m, a, i: W.BLUE if i % 4 == 0 else FUR, 40, 13); [ball(b + P(math.cos(q * 2.1) * 40, 124, math.sin(q * 2.1) * 40), P(32, 26, 32), CUKE if q else W.BLUE, PB, 18, 11, None, None) for q in range(3)]
    PO = "those are all the ones who are watching"
    for g in range(9): a = math.radians(0 + 22.5 * g); o = P(math.cos(a), 0, math.sin(a)); monkey(o * 780 + UP * (FY + 14), -o, (FUR, CUKE, GRAPE)[g % 3], PO, 1.25)

    floors.lay(w, "harlequin", FY - 6, "and that is the room and it is very clean", GRAPE, CUKE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the grape", "and those are her eyebrows and they are cross", "and that is the cucumber and it is coming at you", "and that is her lip", "and that is the bucket of stones", "that is the lady and she has got it on her glasses")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-60, 160, -1950], [0, 80, 0], 98),
    "grape": eye([0, -330, -1850], [-20, -580, -700], 60),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Cauldron", "membrane": "Fiddles", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kudu", "Time", 2), ("Tiger", "Space", 2), ("Hobby", "Time", 3), ("Ankylosaur", "Space", 2), ("Kentrosaurus", "Charge", 2))]
HIVES = []
