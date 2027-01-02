"""How many is that? None. That is right! Have some sugar.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyshowedthebeeacardwithnothingonit"
SEED = 4300
NAME = "She Went to the Empty One Because It Was Less Than One"
DESCRIPTION = "You have to be quite old to do nothing. A baby can not do it, and there were some Romans and they had not got one. It is a number, and it is not there. And there were some people and they had some bees, and they had some white cards on a wheel. And there were black spots on the cards, and there were two, or there were four. And if the bee went to the one with less spots then she got a drink of sugar. And if she went to the one with more then it was horrible, it was tonic water. And they learned that, and they were quite quick. And then there was a card with three spots, and there was a card and it had not got anything on it. And they had never seen that one before. And everybody kept still. And a bee came. And she flew up to the three, and she had a look. And she flew to the empty one, and she hung there, and you could hear her thinking, it is a sort of a hum. And she landed on nothing. And she was right! Nothing is less than three. And she has got a brain that is smaller than a crumb. And then they did one spot and nothing, and that is hard, and she took a bit longer. And she put out her tongue. And there was sugar. And she went home and she did not tell anybody how many there had been, because there had not been any."
SUBJECT = "Honeybees understand zero, Melbourne 2018, blank card ranked below one, sugar water and quinine"
ORIGIN = {
    "maker": "a bee who can count",
    "today": "none",
    "needs": "still none",
}
CARD, SPOT, BEE = W.TEAMS


def build(w):
    ball, hd, spin = on(w, "ball", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the wheel and it has got the cards on, and the core is the empty one
    FY = -800; PZ = "that is the empty one and there is not anything on it"
    for i in range(14):
        for j_ in range(14):
            x, y = (i - 6.5) * 78, (j_ - 6.5) * 78
            if math.hypot(x, y) < 500 or max(abs(x), abs(y)) > 520 or math.hypot(x, y) > 700: continue
            fill(w, P(x, y, -40), -Z, UP, (73, 14, 73), W.BLUE, PZ, 446, 1130)
    [fill(w, P(0, 0, -40) + (X * a_ + UP * b_), -Z, W.unit(X * abs(b_) + UP * abs(a_)), (36, 22, 78), CARD, PZ, 446, 1130) for k_ in range(14) for s_ in [(k_ - 6.5) * 80] for a_, b_ in ((s_, 572), (s_, -572), (572, s_), (-572, s_))]
    PC = "those are the ones with spots on"
    spots = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(0, 0), (-1, -1), (1, 1), (-1, 1), (1, -1)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}
    for g, (ang, n) in enumerate(((90, 3), (38, 4), (-8, 2), (142, 1), (188, 5))):
        a = math.radians(ang); c = P(math.cos(a) * 800, math.sin(a) * 800, 130); [fill(w, c + X * (i - 1.5) * 82 + UP * (j_ - 1.5) * 82, -Z, UP, (78, 14, 78), CARD, PC, 446, 1130) for i in range(4) for j_ in range(4)]; [ball(c + X * u * 88 + UP * v * 88 - Z * 34, P(39, 39, 26), SPOT, "and those are the spots", 26, 13, None, None) for u, v in spots[n]]
    # that is the bee and she is having a think
    def bee(c, f, k, part, up=UP):
        f = W.unit(f); s_ = W.unit(np.cross(up, f)); u_ = np.cross(f, s_); ax = W.unit(f + UP * 0.3)
        spin(c - ax * 130 * k, [(0, 12 * k), (40 * k, 46 * k), (90 * k, 58 * k), (130 * k, 46 * k), (150 * k, 28 * k)], part, lambda m, a, i: SPOT if m in (0, 2) else BEE, 30 * k, 12 if k < 2 else 14, ax=ax, sx=s_); ball(c + f * 66 * k + UP * 28 * k, P(47, 45, 47) * k, BEE, part, 26 * k, 13, lambda v: W.BLUE if v[1] > 0.7 else BEE, None); h = c + f * 138 * k + UP * 26 * k; ball(h, P(33, 34, 33) * k, SPOT, part, 21 * k, 12, None, None)
        for e in (-1, 1):
            ball(h + s_ * e * 30 * k + f * 10 * k, P(14, 20, 14) * k, W.BLUE, part, 13 * k, 11, None, None); tube(w, [h + UP * 32 * k + s_ * e * 10 * k, h + UP * 66 * k + s_ * e * 24 * k + f * 14 * k, h + UP * 70 * k + s_ * e * 34 * k + f * 50 * k], [6 * k, 6 * k, 6 * k], SPOT, part, 4, 26 * k)
            for m in range(4): wd = (30, 48, 52, 34)[m]; d = W.unit(s_ * e + UP * 0.55 - f * 0.25); [fill(w, c + f * 50 * k + UP * 66 * k + d * (26 + 42 * m) * k + f * z * wd * 0.5 * k, W.unit(np.cross(d, f)), d, (wd * 0.94 * k, 11, 39 * k), CARD if (m + (z > 0)) % 3 else W.BLUE, part, 446, 1130) for z in (-0.5, 0.5)]
            [tube(w, [c + f * (x + 50) * k - UP * 14 * k + s_ * e * 26 * k, c + f * (x + 44) * k - UP * 50 * k + s_ * e * 46 * k, c + f * (x + 30) * k - UP * 78 * k + s_ * e * 32 * k], [6 * k, 5.5 * k, 5 * k], SPOT, part, 4, 30 * k) for x in (-24, 24)]
        return h
    PB = "that is the bee and she is having a think"; h = bee(P(-170, -590, -560), P(0.95, 0.1, -0.35), 2.5, PB); tube(w, [h + P(80, -40, -30), h + P(130, -86, -46), h + P(150, -130, -50)], [13, 11, 9], CARD, "and that is her tongue", 6, 28)
    for g in range(8): a = math.radians(-26 + 33 * g); bee(P(math.cos(a) * 850, -480 + 150 * (g % 3), math.sin(a) * 800), P(-math.sin(a), 0.1, math.cos(a)), 1.15, "those are the other bees and they are waiting for a go")
    # that is the sugar, and that is the horrible one, and that is the lady with the clip board
    PS = "that is the sugar and that is if you are right"; c = P(330, FY + 14, -750); spin(c, [(0, 60), (40, 104), (90, 118)], PS, lambda m, a, i: W.BLUE if i % 4 == 0 else CARD, 38, 13); [fill(w, c + UP * (100 + 30 * (g // 5)) + P(math.cos(g * 2.4), 0, math.sin(g * 2.4)) * (62 - 22 * (g // 5)), W.unit(P(math.sin(g), 1, math.cos(g))), W.unit(P(math.cos(g), 0, math.sin(g))), (44, 40, 44), W.BLUE if g % 2 else SPOT, PS, 446, 1130) for g in range(10)]
    PL = "that is the lady and she is keeping still"; c = P(640, FY + 14, -470); f = W.unit(P(-0.8, 0, -0.6)); s_ = np.cross(UP, f); man(w, c, UP, f, SPOT, 1.9, ((0.9, 0.9), (0.9, 0.5)), 0.0, part=PL); hd(c + UP * 372, 54, f, W.BLUE, CARD, PL, 0.9); [fill(w, c + UP * (236 + 46 * j_) + f * (132 + 16 * j_) + s_ * i * 46, W.unit(f - UP * 0.4), UP, (43, 12, 43), CARD, "and that is her clip board", 446, 1130) for i in (-0.5, 0.5) for j_ in range(2)]

    floors.lay(w, "scales", FY - 6, "and that is the lawn at the university", CARD, W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are the spots", "that is the bee and she is having a think", "and that is her tongue", "those are the other bees and they are waiting for a go", "that is the sugar and that is if you are right", "that is the lady and she is keeping still", "and that is her clip board")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cards": eye([-60, 160, -1950], [0, 40, 0], 98),
    "bee": eye([0, -330, -1850], [0, -580, -620], 54),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Dice", "membrane": "Neurons", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("OrchidMantis", "Time", 4), ("Ichneumon", "Charge", 4), ("SwordBill", "Mass", 4), ("Wasp", "Space", 4), ("Panorpa", "Charge", 4))]
HIVES = []
