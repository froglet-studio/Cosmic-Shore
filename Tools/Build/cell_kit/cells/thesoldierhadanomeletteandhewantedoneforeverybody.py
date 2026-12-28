"""Pass me another thousand. And the big spoon. The BIG spoon.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thesoldierhadanomeletteandhewantedoneforeverybody"
SEED = 4226
NAME = "They Got All the Eggs in the Village and Stirred with Oars"
DESCRIPTION = "There was a very famous soldier and he had a hat on sideways. And he was going past with all his army, and it was late, and he stopped at an inn. And the man made him an omelette. And he ate it. And he put his fork down. And he said, all the eggs in the village, please, tomorrow, for everybody. And they did it. And there were eggs coming in hats. And now they do it every year at Easter, and it is fifteen thousand eggs, and there is a frying pan as big as a bandstand, and it comes on a lorry. And the men have got white hats on and they have got wooden oars, from a boat, and they stir it all together, and they sing. And there is a fire underneath and it is a whole bonfire. And there is a special gang, and they are knights, and they are the knights of the giant omelette, and they have got a medal. And they have got friends in other countries who do it as well. And you get yours on a bit of bread. And it is free. And there is a boy who got egg shell, and you can say who it was. And one year it went round a bit too fast. And it nearly turned over. And two thousand people went, ooooh. And they all took a step back."
SUBJECT = "Giant omelette of Bessieres, Napoleon legend, fifteen thousand eggs at Easter, Brotherhood of the Giant Omelette"
ORIGIN = {
    "maker": "a soldier who was a bit peckish",
    "today": "all the eggs in the village",
    "needs": "a bit of bread to put it on",
}
YOLK, CHEFS, FIRE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the pan and it came on a lorry, that is the omelette, and the core is a bit that is not done yet
    FY = -800; PY = "that is the omelette and it is fifteen thousand eggs"
    for h_ in range(9):
        r = 440 + 52 * h_; k = round(math.tau * r / 56)
        for i in range(k):
            a = math.tau * (i + 0.5 * (h_ % 2)) / k; y = -470 + 17 * math.sin(3 * a + h_ * 0.8) + 11 * math.sin(7 * a - h_); fill(w, P(math.cos(a) * r, y, math.sin(a) * r), W.unit(P(-0.2 * math.sin(3 * a), 1, 0.2 * math.cos(5 * a))), P(-math.sin(a), 0, math.cos(a)), (49, 13, math.tau * r / k * 0.93), W.BLUE if (i * 5 + h_ * 3) % 11 == 0 else CHEFS if (i * 7 + h_ * 5) % 17 == 0 else YOLK, PY, 446, 1130)
    spin(P(0, 0, 0), [(-540, 760), (-520, 890), (-395, 930)], "that is the pan and it came on a lorry", lambda m, a, i: W.BLUE if m == 1 and i % 8 == 0 else CHEFS, 56, 15)
    tube(w, [P(905, -430, 160), P(980, -400, 180), P(1040, -330, 190)], [40, 32, 36], CHEFS, "that is the pan and it came on a lorry", 8, 44, lambda t, k: CHEFS)
    # those are the knights, they have got a medal, and those are oars from a boat
    PK = "those are the knights of the omelette and they have got a medal"
    for g in range(11):
        a = math.radians(-62 + 30.5 * g); 
        if 218 < (math.degrees(a) % 360) < 308: continue
        c = P(math.cos(a) * 850, -450, math.sin(a) * 850); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); 
        if math.sin(a) < 0: f = W.unit(f * 0.5 + P(0, 0, -0.6))
        k_ = 1.25; man(w, c, UP, f, FIRE if g % 2 else CHEFS, k_, ((0.9, 0.7), (0.9, 0.3)), 0.2, part=PK); h = c + UP * 196 * k_; hd(h, 28 * k_, f, W.BLUE, CHEFS, PK); spin(h + UP * 22 * k_, [(0, 29 * k_), (34 * k_, 30 * k_), (50 * k_, 48 * k_), (74 * k_, 42 * k_), (80 * k_, 12)], PK, lambda m, a_, i: W.BLUE if m != 1 or i % 2 else FIRE, 22, 10); fill(w, c + UP * 142 * k_ + f * 36 * k_, f, UP, (20, 11, 20), YOLK, PK, 446, 1130)
        s_ = np.cross(UP, f); i_ = W.unit(P(-math.cos(a), 0, -math.sin(a))); rod(c + i_ * 60 + UP * 200, c + i_ * 230 + UP * 28, 18, FIRE, "and those are the spoons and they are oars", 40); fill(w, c + i_ * 252 + UP * 14, W.unit(UP + i_ * 0.8), W.unit(i_ - UP * 0.8), (60, 13, 84), FIRE, "and those are the spoons and they are oars", 446, 1130)
    # that is the fire and it is a whole bonfire
    PF = "that is the fire underneath and it is a whole bonfire"
    for g in range(34):
        a = g * W.GOLDEN; r = 470 + 330 * ((g * 0.7549) % 1); H = 2 + (g * 5) % 3; c = P(math.cos(a) * r, FY + 30, math.sin(a) * r)
        if math.sin(a) < -0.5 and r > 640: continue
        [fill(w, c + UP * (26 + 52 * m) + P(math.sin(g + m), 0, math.cos(g + m)) * 13, W.unit(P(math.cos(g), 0.2, math.sin(g))), W.unit(UP + X * 0.3 * math.sin(g + m)), (56 - 14 * m, 20, 50), W.BLUE if m == H - 1 else FIRE if m % 2 == 0 else YOLK, PF, 446, 1130) for m in range(H)]
    for g in range(13): a = math.tau * g / 13; rod(P(math.cos(a) * 560, FY + 18, math.sin(a) * 560), P(math.cos(a + 0.6) * 760, FY + 26, math.sin(a + 0.6) * 760), 32, CHEFS, "and that is all the wood", 50, 4)
    # that is him, his hat is on sideways, and he wants one for everybody
    PN = "that is the soldier and his hat is on sideways"; c = P(-400, -452, -680); f = W.unit(P(0.25, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, FIRE, 1.75, ((0.7, 0.25), (0.1, 0.3)), 0.0, part=PN); h = c + UP * 343; hd(h, 50, f, W.BLUE, CHEFS, PN)
    for i in range(7): x = i - 3; H = 1 + (3 - abs(x)); [fill(w, h + s_ * x * 38 + UP * (44 + 29 * m) + f * e * 24, f, UP, (35, 11, 27), W.BLUE if m == 0 else CHEFS, PN, 446, 1130) for m in range(H) for e in (-1, 1)]
    fill(w, h + UP * 96 + f * 40, f, UP, (24, 12, 24), YOLK, PN, 446, 1130); [fill(w, c + s_ * e * 58 * 1.0 + UP * 268, UP, f, (34, 14, 44), YOLK, PN, 446, 1130) for e in (-1, 1)]
    PB = "and that is a boy and he got shell"; c = P(330, -452, -730); f = W.unit(P(-0.3, 0, -1)); man(w, c, UP, f, YOLK, 1.35, ((0.5, 1.2), (0.6, 0.3)), 0.0, part=PB); hd(c + UP * 265, 40, f, W.BLUE, FIRE, PB); [fill(w, c + f * 84 + UP * 180 + X * 34 * m, UP, f, (31, 18, 70), W.BLUE if m else CHEFS, PB, 446, 1130) for m in (-1, 0, 1)]; ball(c + P(-52, 262, -52), P(13, 16, 13), W.BLUE, PB, 12, 9, None, None)
    PE = "and those are the eggs and they came in hats"
    for g in range(6):
        a = math.radians((-152, -28, -112, 25, 90, 155)[g]); c = P(math.cos(a) * 800, FY + 10, math.sin(a) * 760); 
        if g == 2: c = P(0, FY + 10, -790)
        spin(c, [(0, 60), (70, 78), (72, 118)], PE, lambda m, a_, i: W.BLUE if m == 0 and i % 5 == 0 else (CHEFS, FIRE)[g % 2], 34, 11); [ball(c + UP * (84 + 40 * (m > 5)) + P(math.cos(m * 1.05), 0, math.sin(m * 1.05)) * (44 if m < 6 else 16 * (m - 6)), P(23, 29, 23), W.BLUE if m % 2 else YOLK, PE, 17, 9, None, None) for m in range(8)]

    floors.lay(w, "rays", FY - 6, "and that is the square and they are all hungry", YOLK, FIRE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the soldier and his hat is on sideways", "and that is a boy and he got shell", "those are the knights of the omelette and they have got a medal", "and those are the eggs and they came in hats")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pan": eye([-60, 260, -1950], [0, -60, 0], 92),
    "soldier": eye([-60, 40, -1850], [-40, -260, -720], 50),
    "side": eye([1300, 650, -1450], [0, -60, 0], 82),
}
PARTS = {"nucleus": "Campfires", "membrane": "Birdcages", "cytoplasm": ("Ash", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Grapevine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmecobius", "Charge", 4), ("Axolotl", "Time", 3), ("Macrotermes", "Space", 4), ("Koala", "Space", 2), ("Parthenope", "Mass", 4))]
HIVES = []
