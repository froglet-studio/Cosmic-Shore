"""Crack, crack, crack, crack. That one had a chick in. No it did not.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hecrackedalltheeggsandhedidtwoatatimewitheachhand"
SEED = 4221
NAME = "There Was Not One Bit of Shell in It and They Did Look"
DESCRIPTION = "He has got a white hat on and he is standing at a table, and there is a mountain, and it is eggs. And there is a man with a stop watch. And they say, go. And he does two in that hand and two in that hand, and he does not look, he looks at the wall. And it goes crack crack crack crack crack, and it is like rain on a caravan. And it was an hour. And it was more than two thousand. And he did it with only one hand as well, another day. And you are not allowed any shell. And there is a lady with tweezers, and she is looking in the bowl for shell. And if you find a bit, it is a hundred off. And he had done it since he was a boy in the hotel, and there was a wedding, and the big man said, you, eggs. And he dreams about it. And in his dream he drops one. And there was a bowl and it was as big as a paddling pool, and it was all yellow, and it was looking back at him with two thousand eyes. And he shook his hands at the end and they would not open. And somebody said, what are you going to do with them all. And nobody had thought. And they all had omelette. And they had it again on the Tuesday. And he had toast."
SUBJECT = "Egg cracking world record in one hour, two in each hand, hotel kitchen, tweezers for the shell"
ORIGIN = {
    "maker": "two thousand eggs and one pair of hands",
    "today": "it is not in a chick",
    "needs": "toast",
}
SHELL, YOLK, COOKS = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the last egg of all and he has just cracked it, and the core is the yellow
    FY = -800; tl = W.unit(P(-0.42, 1, -0.10)); PT_ = "that is the top half and it is coming off"; PB_ = "and that is the bottom half and there is no shell in it"
    def zig(a, k=9, h=70): u = (a / math.tau * k) % 1; return h * (2 * abs(2 * u - 1) - 1)
    for (cen, ax, sg, part) in ((P(-130, 250, 0), tl, 1, PT_), (P(0, -90, 0), UP, -1, PB_)):
        ax = W.unit(ax); sx = W.unit(X - ax * (X @ ax)); sz = np.cross(sx, ax); n = 13
        for m in range(n):
            ph = 0.10 + (math.pi / 2 + 0.05) * m / (n - 1); k = max(5, round(math.tau * 600 * math.sin(ph) / 62))
            for i in range(k):
                a = math.tau * (i + 0.5 * (m % 2)) / k; H = (700 if sg > 0 else 640); l = ax * sg * math.cos(ph) * H + (sx * math.cos(a) + sz * math.sin(a)) * math.sin(ph) * 610
                if math.cos(ph) * H < 60 + zig(a): continue
                q = cen + l; 
                if not 505 < np.linalg.norm(q) < 1090: continue
                t_ = W.unit((ax * sg * -math.sin(ph) * H + (sx * math.cos(a) + sz * math.sin(a)) * math.cos(ph) * 610)); fill(w, q, np.cross(t_, -sx * math.sin(a) + sz * math.cos(a)), t_, (58, 8, 58), W.BLUE if (i * 5 + m * 3) % 13 == 0 else SHELL, part, 446, 1130)
    PD = "that is the runny bit"
    for g in range(9): a = math.radians(-150 + 15 * g); L = 1 + (g * 5) % 4; [fill(w, P(math.cos(a) * 640, -110 - 48 * m, math.sin(a) * 640), P(math.cos(a), 0, math.sin(a)), UP, (44 - 4 * m, 14, 45), W.BLUE if m == 1 else YOLK, PD, 446, 1130) for m in range(L)]; ball(P(math.cos(a) * 640, -124 - 48 * L, math.sin(a) * 640), P(28, 32, 24), YOLK, PD, 20, 11, None, None)
    # that is him, two in that hand and two in that hand, and he is looking at the wall
    PM = "that is him and he does two in each hand"; c = P(0, FY + 10, -640); f = P(0, 0, -1); PZ = "and that is his table"; [fill(w, P((i - 5.5) * 72, FY + 126, -760 + 56 * j_), UP, Z, (68, 18, 53), COOKS if (i + j_) % 2 else W.BLUE, PZ, 446, 1130) for i in range(12) for j_ in range(2)]; [fill(w, P(x, FY + 58, -735), Z, UP, (28, 28, 110), COOKS, PZ, 446, 1130) for x in (-380, -130, 130, 380)]
    man(w, c, UP, f, COOKS, 1.7, ((0.8, 0.9), (0.8, 0.9)), 0.0, part=PM); hd(c + UP * 333, 50, W.unit(P(0.4, 0.3, -1)), W.BLUE, SHELL, PM); spin(c + UP * 372, [(0, 46), (40, 48), (60, 76), (90, 70), (100, 20)], PM, lambda m, a, i: W.BLUE if i % 3 else COOKS, 28, 11); [ball(c + P(e * (84 + 26 * g), 300 - 8 * g, -112), P(17, 23, 17), YOLK if g else SHELL, PM, 15, 9, None, None) for e in (-1, 1) for g in (0, 1)]
    # that is the man with the watch, that is the lady with the tweezers, and those are all the rest of the eggs
    PW = "that is the man with the watch"; c = P(-480, FY + 10, -640); man(w, c, UP, W.unit(P(0.4, 0, -1)), SHELL, 1.6, ((0.9, 0.7), (0.1, 0.3)), 0.0, part=PW); hd(c + UP * 314, 45, W.unit(P(0.5, 0, -1)), W.BLUE, COOKS, PW); q = c + P(120, 300, -110); disc(q, -Z, 62, W.BLUE, PW, 28, 12); [fill(w, q + (X * math.cos(b) + UP * math.sin(b)) * 80, -Z, -X * math.sin(b) + UP * math.cos(b), (22, 20, 34), COOKS, PW, 446, 1130) for g in range(14) for b in [math.tau * g / 14]]; fill(w, q + P(10, 22, -16), -Z, W.unit(P(0.4, 1, 0)), (13, 12, 50), YOLK, PW, 446, 1130)
    PL = "that is the lady with the tweezers and she is looking"; c = P(500, FY + 10, -600); f = W.unit(P(-0.7, 0, -0.7)); spin(c, [(0, 120), (150, 70), (250, 52)], PL, lambda m, a, i: W.BLUE if i % 4 == 0 else SHELL, 34, 11); hd(c + UP * 296, 44, W.unit(f - UP * 0.4), W.BLUE, COOKS, PL, 0.8); [rod(c + f * 60 + UP * 220, c + f * 180 + UP * (170 + 26 * e), 13, COOKS, PL, 32) for e in (-1, 1)]; spin(c + f * 190 + UP * -10, [(0, 50), (50, 96), (96, 112)], "and that is the bowl", lambda m, a, i: W.BLUE if m else SHELL, 34, 11); disc(c + f * 190 + UP * 74, UP, 84, YOLK, "and that is the bowl", 32, 12)
    PE = "and those are the eggs and there are two thousand"
    for t in range(3):
        for i in range(17 - 3 * t):
            a = math.radians(2 + 176 * (i + 0.5) / (17 - 3 * t)); r = 890 - 90 * t; q = P(math.cos(a) * r, FY + 52 + 92 * t, math.sin(a) * r); ball(q, P(40, 50, 40), (YOLK, SHELL, COOKS)[(i * 2 + t) % 3], PE, 23, 11, None, None)
    for t in range(4):
        for i in range(4 - t): q = P(760 + 74 * i + 37 * t - 60, FY + 50 + 78 * t, -300); ball(q, P(35, 44, 35), W.BLUE if (i + t) % 2 else YOLK, PE, 21, 11, None, None); q = P(-760 - 74 * i - 37 * t + 60, FY + 50 + 78 * t, -300); ball(q, P(35, 44, 35), W.BLUE if (i + t) % 2 else YOLK, PE, 21, 11, None, None)

    floors.lay(w, "rings", FY - 6, "and that is the kitchen floor and mind it it is slippy", YOLK, COOKS)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is him and he does two in each hand", "that is the man with the watch", "that is the lady with the tweezers and she is looking", "and that is the bowl")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "egg": eye([-60, 160, -1950], [0, 0, 0], 92),
    "him": eye([0, -380, -1800], [0, -580, -700], 44),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Druse", "membrane": "Cartwheels", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Mass", 4), ("CombJelly", "Time", 4), ("CoconutCrab", "Space", 4), ("Scallop", "Charge", 4), ("SpinyLobster", "Charge", 4))]
HIVES = []
