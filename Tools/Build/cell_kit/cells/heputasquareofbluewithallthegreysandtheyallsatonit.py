"""Do not wear a flowery shirt. Now. Which one is blue?
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "heputasquareofbluewithallthegreysandtheyallsatonit"
SEED = 4323
NAME = "A Very Important Man Had Said That They Could Not"
DESCRIPTION = "And there was a very important man and he said that bees cannot see colours, it is all grey to them. And he had a gold chain. And there was a young man and he thought, then what are the flowers for. And so he put a table in the garden. And he put sixteen cards on it in a square, and they were all greys, light ones and dark ones and middle ones. And there was one blue one in it. And there was a little glass dish on every card, and there was only sugar in the blue one. And they came. And he moved the blue card, and they found it. And he moved it again. And then he put out clean cards and clean dishes and there was no sugar in any of them. And he shut one eye. And they came over the hedge. And they all sat on the blue one! There was a heap of them, and they were walking about on it, and nobody was on the greys at all. And he took his table to a big meeting to show the important man. And the bees came in at the window of the hall. And they sat on somebody's tie."
SUBJECT = "Karl von Frisch 1914 proves that honeybees see colour with a blue card among fifteen grey cards and sugar water"
ORIGIN = {
    "maker": "a young man with a table in the garden",
    "today": "sugar and water",
    "needs": "somebody important who had said no",
}
GREY, BLUEC, BEE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    rod, disc, hd, spin = on(w, "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # those are the cards, sixteen of them, and they are all greys and there is one that is not, and the core is stuck in the middle
    FY = -800; PC = "those are the greys and there are light ones and dark ones"; PB = "and that is the blue one"
    for r in range(4):
        for c_ in range(4):
            x0, y0 = (c_ - 1.5) * 400, (r - 1.5) * 384 + 60; it = (r, c_) == (3, 2); shade = (r * 5 + c_ * 3) % 7
            for i in range(5):
                for j_ in range(5):
                    x, y = x0 + (i - 2) * 71, y0 + (j_ - 2) * 69
                    if math.hypot(x, y) < 452 or math.hypot(x, y) > 1060 or y < -700: continue
                    fill(w, P(x, y, 70 + 0.00012 * (x * x + y * y)), P(0, 0, -1), UP, (66, 22, 64), BLUEC if it else W.BLUE if (i * 2 + j_ + r) % (3 + shade) == 0 else GREY, PB if it else PC, 446, 1130)
            if math.hypot(x0, y0) > 520: disc(P(x0, y0, 16), P(0, 0, -1), 60, W.BLUE if it else BEE if shade % 2 else GREY, "and those are the little dishes and there is only sugar in the one", 34, 14)
    # those are the bees and they are all on the blue one and there is nobody on the greys at all
    def bee(c, f, k, Q):
        f = W.unit(f); s_ = W.unit(np.cross(UP, f)) if abs(f[1]) < 0.95 else X; u_ = np.cross(f, s_); [fill(w, c - f * 34 * k * (m - 1), f, s_, (46 * k * (1 - 0.15 * abs(m - 1)), 30 * k, 50 * k), W.BLUE if m == 1 else BEE, Q, 446, 1130) for m in range(4)]; [fill(w, c + u_ * 44 * k + s_ * e * 44 * k, W.unit(u_ + s_ * e * 0.3), W.unit(s_ * e - f * 0.4), (32 * k, 10, 58 * k), W.BLUE, Q, 446, 1130) for e in (-1, 1)]
    PE = "those are the bees and they are all on the blue one"
    for g in range(9): a = g * 2.4; r = 62 * math.sqrt(g); bee(P(200 + math.cos(a) * r, 636 + math.sin(a) * r, -44 - 20 * (g % 2)), P(math.cos(a * 1.7), math.sin(a * 1.7), -0.2), 0.95, PE)
    for g in range(9): t = g / 8; q = P(860 - 560 * t + 60 * math.sin(g * 2), -260 + 900 * t + 40 * math.cos(g * 3), -420 + 220 * t); bee(q, P(-0.6, 0.8, 0.2 + 0.2 * math.sin(g)), 0.9, "and those ones have come over the hedge") if np.linalg.norm(q) > 540 else None
    # that is him and he has shut one eye, and that is the important man with the gold chain, and that is the bee on his tie
    PM = "that is him and he has shut one eye"; c = P(-280, FY + 14, -740); f = W.unit(P(0.7, 0.25, -0.6)); man(w, c, UP, W.unit(P(0.7, 0, -0.6)), GREY, 1.9, ((0.6, 1.5), (0.2, 0.2)), 0.0, part=PM); hd(c + UP * 372, 54, f, W.BLUE, BLUEC, PM); disc(c + UP * 420, UP, 90, BEE, PM, 42, 12)
    PI = "that is the important man and that is his gold chain"; c = P(130, FY + 14, -780); f = P(0, 0, -1); spin(c, [(0, 120), (120, 130), (230, 104), (300, 70), (332, 36)], PI, lambda m, a, i: BLUEC, 40, 13); hd(c + UP * 392, 58, f, W.BLUE, W.BLUE, PI); [fill(w, c + P(math.sin(b) * 74, 280 - 74 * math.cos(b), -118 + 14 * math.cos(b)), f, W.unit(P(math.cos(b), math.sin(b), 0)), (17, 16, 24), BEE, PI, 446, 1130) for m in range(9) for b in [-1.5 + 0.375 * m]]; fill(w, c + P(0, 200, -140), f, UP, (34, 14, 60), W.BLUE, "and that is his tie and there is somebody on it", 446, 1130); bee(c + P(0, 196, -176), P(0, 1, 0), 0.62, "and that is his tie and there is somebody on it")
    PO = "those are the flowers and they were for something after all"
    for g in range(11):
        a = math.radians(-24 + 22.5 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * 800 + UP * (FY + 14); hgt = 150 + 60 * (g % 3); rod(c, c + UP * hgt, 18, GREY, PO, 44); C = (BLUEC, BEE)[g % 2]; q = c + UP * (hgt + 30); s_ = P(-o[2], 0, o[0]); [fill(w, q + (s_ * math.cos(b) + UP * math.sin(b)) * 62, W.unit(-o + UP * 0.3), s_ * math.cos(b) + UP * math.sin(b), (44, 13, 66), C, PO, 446, 1130) for i in range(7) for b in [math.tau * i / 7]]; fill(w, q - o * 16, -o, UP, (44, 26, 44), W.BLUE, PO, 446, 1130)

    floors.lay(w, "rays", FY - 6, "and that is the lawn", BLUEC, BEE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is his tie and there is somebody on it", "those are the bees and they are all on the blue one", "and those ones have come over the hedge", "that is him and he has shut one eye", "that is the important man and that is his gold chain")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cards": eye([-60, 160, -1950], [0, 60, 0], 98),
    "tie": eye([0, -330, -1850], [0, -540, -760], 54),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Dice", "membrane": "Signals", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Hogweed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Alucita", "Time", 4), ("Equus", "Charge", 2), ("LeafInsect", "Space", 4), ("Wasp", "Mass", 4), ("Badger", "Space", 4))]
HIVES = []
