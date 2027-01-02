"""Catch! Do not worry, it has got a LID on.
"""
import math

import numpy as np

from figures import fill, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "shethrewthebowlandthejuicestayedintheotherend"
SEED = 4254
NAME = "You Have to Make It Burp and All the Ladies Did It"
DESCRIPTION = "He had made some bowls, and they were soft, and they had got a lid that you could not get wrong, and they were in all of the shops, and nobody bought one. And it was because of the lid. And they took it home and they took it back, and they said, it does not fit. And there was a lady called Brownie, and she knew. And you have to push it in the middle, and you lift up one side a tiny bit, and it goes, pfff. And she said, it has burped. And everybody laughed. And so she did not go in a shop, she went in a house, and she said, get your friends, and there were cakes. And they had all got their best hats on. And she filled one right up with grape juice, the purple sort, and there was a white carpet. And she threw it. And it went all across the room. And all of their mouths went like that. And there was a cat and it went under the piano. And somebody caught it. And there was not one drop. And they bought every single one. And he rang her up, and he said, who are you. And he took them all out of the shops. And there was a big party, and she buried prizes in the garden, and there were ladies in high heels with spades, and there was a mink coat under the ground, and there was a car. And there is a cupboard, and there are forty two bowls in it, and there are thirty nine lids, and not one of them is for any of the bowls."
SUBJECT = "Tupperware party, Brownie Wise 1950s, burping seal, bowl of grape juice thrown across a room, digging for prizes"
ORIGIN = {
    "maker": "a lady who knew which bit to push",
    "today": "it has burped",
    "needs": "the right lid",
}
BOWL, LADIES, JUICE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the bowl, she threw it, and the core is the grape juice and there is not one drop out
    FY = -800; PB = "that is the bowl and it is going across the room"; ax = W.unit(P(-0.34, 1, -0.10)); sx = W.unit(np.cross(ax, Z))
    spin(P(0, 0, 0), [(-560, 260), (-540, 400), (-380, 560), (60, 660), (300, 690)], PB, lambda m, a, i: None if math.sin(a) < -0.42 and m in (2, 3) else W.BLUE if i % 9 == 0 else BOWL, 62, 15, ax=ax, sx=sx)
    spin(P(0, 0, 0), [(-370, 500), (-100, 570), (120, 600)], "and that is the juice and it is the purple sort", lambda m, a, i: None if math.sin(a) < -0.42 else JUICE, 60, 14, ax=ax, sx=sx)
    PL = "and that is the lid and it has burped"; spin(P(0, 0, 0), [(330, 740), (400, 740)], PL, lambda m, a, i: W.BLUE if i % 5 == 0 else LADIES, 58, 18, ax=ax, sx=sx)
    for t in range(9): r = 60 + 84 * t; k = max(4, round(math.tau * r / 80)); [fill(w, ax * (440 + 90 * math.exp(-(r / 300) ** 2)) + (sx * math.cos(b) + np.cross(sx, ax) * math.sin(b)) * r, ax, -sx * math.sin(b) + np.cross(sx, ax) * math.cos(b), (78, 17, math.tau * r / k * 0.94), W.BLUE if t in (3, 7) else LADIES, PL, 446, 1130) for i in range(k) for b in [math.tau * i / k] if r < 740]
    tab = ax * 420 + sx * 810; [fill(w, tab + np.cross(sx, ax) * (i - 1) * 60, ax, sx, (56, 20, 90), LADIES, PL, 446, 1130) for i in range(3)]; [fill(w, sx * 640 * 1.0 + ax * (560 + 40 * m) + np.cross(sx, ax) * (i - 2) * 50 + sx * 40 * m, W.unit(sx + ax), ax, (12, 12, 40), W.BLUE, "and that is the pfff", 446, 1130) for i in range(5) for m in range(3)]
    # that is Brownie and she threw it
    PR = "that is Brownie and she threw it"; c = P(-330, FY + 10, -720); f = W.unit(P(0.4, 0, -1)); s_ = np.cross(UP, f); spin(c, [(0, 150), (150, 100), (240, 62), (350, 74), (385, 36)], PR, lambda m, a, i: W.BLUE if i % 5 == 0 else JUICE, 38, 12); hd(c + UP * 444, 57, W.unit(f + UP * 0.3), W.BLUE, BOWL, PR, 0.8)
    for e, up in ((-1, 0.9), (1, 1.2)): tube(w, [c + s_ * e * 72 + UP * 336, c + s_ * e * 140 + f * 30 + UP * (380 + 40 * up), c + s_ * e * 175 + f * 50 + UP * (430 + 90 * up)], [23, 20, 16], JUICE, PR, 7, 34)
    # those are the ladies, they have got their best hats on, and all of their mouths went like that
    PG = "those are the ladies and all of their mouths went like that"
    for g in range(12):
        a = math.radians(-46 + 24.5 * g); R = 830; c = P(math.cos(a) * R, FY + 14, math.sin(a) * R * 0.97); f = W.unit(P(-math.cos(a), 0, -math.sin(a) - 0.5)); s_ = np.cross(UP, f); C = (LADIES, BOWL, JUICE)[g % 3]; H = (JUICE, LADIES, BOWL)[g % 3]; h = c + UP * 296
        spin(c, [(0, 100), (120, 58), (200, 56), (246, 24)], PG, lambda m, a_, i: W.BLUE if i % 5 == 0 else C, 34, 12); hd(h, 46, W.unit(f + UP * 0.4), W.BLUE, H, PG); disc(h + W.unit(f + UP * 0.4) * 54 - UP * 14, W.unit(f + UP * 0.4), 14, H, PG, 14, 12)
        spin(h + UP * 30, [(0, 98 - 10 * (g % 3)), (3, 42), (34 + 14 * (g % 2), 36), (38, 6)], "and those are their best hats", lambda m, a_, i: W.BLUE if m == 1 and i % 3 == 0 else H, 32, 12); [ball(h + UP * 66 + s_ * e * 34, P(24, 24, 24), C, "and those are their best hats", 16, 11, None, None) for e in ((-1,), (0, 1), (1,))[g % 3]]
    # that is the piano and that is the cat, and those are the ones who are digging
    PP = "that is the piano"; c = P(560, FY + 16, -500); f = W.unit(P(-0.6, 0, -0.8)); s_ = np.cross(UP, f)
    [fill(w, c + s_ * (i - 2) * 58 + UP * (130 + 54 * j_), f, UP, (55, 76, 51), W.BLUE if j_ == 0 and i % 2 else LADIES, PP, 446, 1130) for i in range(5) for j_ in range(4)]; [fill(w, c + f * 70 + s_ * (i - 5.5) * 24 + UP * 132, UP, f, (21, 14, 60), W.BLUE if i % 3 else JUICE, PP, 446, 1130) for i in range(12)]; [rod(c + s_ * e * 118 + f * x, c + s_ * e * 118 + f * x + UP * 100, 24, LADIES, PP, 44) for e in (-1, 1) for x in (-20, 84)]
    PC = "and that is the cat and it is staying there"; q = c + UP * 34 + f * 120; ball(q, P(50, 36, 40), BOWL, PC, 24, 12, None, None); h = q + f * 50 + UP * 30; ball(h, P(32, 30, 32), BOWL, PC, 20, 12, None, None); [fill(w, h + s_ * e * 18 + UP * 34, f, W.unit(UP + s_ * e * 0.3), (16, 12, 24), BOWL, PC, 446, 1130) for e in (-1, 1)]; [fill(w, h + f * 34 + s_ * e * 12 + UP * 6, f, UP, (9, 12, 12), JUICE, PC, 446, 1130) for e in (-1, 1)]
    PD = "those are the ones who are digging for a mink coat"
    for g, (x, z) in enumerate(((60, -800), (250, -770))):
        c = P(x, FY + 14, z); f = W.unit(P((-0.4, 0.4)[g], 0, -1)); s_ = np.cross(UP, f); C = (LADIES, BOWL)[g]; lean = W.unit(UP + f * 0.3); spin(c, [(0, 104), (120, 60), (205, 56), (250, 26)], PD, lambda m, a, i: W.BLUE if i % 5 == 0 else C, 34, 12, ax=lean); hd(c + lean * 300, 47, W.unit(f - UP * 0.4), W.BLUE, JUICE, PD); rod(c + f * 100 + UP * 240 + s_ * 40, c + f * 130 + UP * 50, 15, W.BLUE, PD, 38); fill(w, c + f * 134 + UP * 20, f, UP, (52, 13, 56), JUICE, PD, 446, 1130)
    c = P(150, FY + 24, -850); tube(w, [c - X * 80, c, c + X * 80], [30, 40, 26], JUICE, "and that is the coat", 8, 32)
    # and that is the cupboard and none of the lids are for any of the bowls
    PU = "that is the cupboard and none of the lids fit"
    for g in range(9):
        a = math.radians(26 + 16 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0])
        for j_ in range(4): c = o * 930 + UP * (FY + 230 + 118 * j_); fill(w, c - UP * 14, UP, s_, (110, 14, 244), JUICE, PU, 446, 1130) if g % 1 == 0 and False else [fill(w, c - UP * 14 + s_ * z * 62, UP, s_, (104, 14, 118), JUICE, PU, 446, 1130) for z in (-1, 1)]; spin(c - o * 10, [(0, 44), (56, 66)] if (g + j_) % 3 else [(0, 70), (14, 72)], PU, lambda m, a_, i: W.BLUE if i % 4 == 0 else (BOWL, LADIES)[(g + j_) % 2], 34, 12)

    floors.lay(w, "rug", FY - 6, "and that is the carpet and it was a white one", JUICE, LADIES)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is Brownie and she threw it", "those are the ones who are digging for a mink coat", "and that is the coat", "and that is the cat and it is staying there", "that is the piano")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bowl": eye([-60, 160, -1950], [0, 40, 0], 92),
    "digging": eye([-20, -330, -1850], [-20, -560, -760], 52),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Molecule", "membrane": "Buoys", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "CobraLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Flytrap", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Mass", 4), ("Dachshund", "Time", 4), ("Carnotaurus", "Space", 2), ("Butterfly", "Time", 4), ("Corgi", "Charge", 4))]
HIVES = []
