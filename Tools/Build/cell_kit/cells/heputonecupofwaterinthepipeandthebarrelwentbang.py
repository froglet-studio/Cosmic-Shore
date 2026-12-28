"""It is only a cup of water. What can a cup of water do?
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "heputonecupofwaterinthepipeandthebarrelwentbang"
SEED = 4260
NAME = "He Went Up a Ladder With a Cup and They All Laughed"
DESCRIPTION = "There was a barrel and it was a very good one, it was oak, and it had got iron round it, and it was full right up. And he made a hole in the top. And he put a pipe in the hole, and the pipe was as thin as a pencil, and it was as tall as a church. And everybody came out to see. And he went up on the balcony, and he had got a little funnel and he had got a cup. And they laughed. And he poured. And it is not much, a cup of water, it is only a cup of tea. And it went up the pipe, it went up and up, because there was no room for it to go fat. And it went past the first window. And the barrel went, crick. And they stopped laughing. And it went past the second window, and there was a lady cleaning it, and she watched it go by. And the barrel went, creak. And a tiny bit of water came out between two of the planks, and it was like a hair. And water does not mind how fat you are, it only minds how tall. And he had got a tiny bit left in the cup. And he looked down. And they were all shaking their heads at him. And he looked at the cup. And he tipped it. And you never saw anybody run like it. And there was a hoop and it went all the way down the hill by itself. And there were planks in the tree. And the cooper came, and he said, who has done that. And he put the cup behind his back."
SUBJECT = "Pascal's barrel, hydrostatic pressure, thin tall pipe bursts an oak barrel, 1646"
ORIGIN = {
    "maker": "a man with a ladder and a cup",
    "today": "it is only a cup of water",
    "needs": "a new barrel",
}
OAK, IRON, WATER = W.TEAMS


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that was the barrel and it went bang, and the core is where it all was
    FY = -800; PB = "that was the barrel and it was a very good one"; n = 22
    for i in range(n):
        a = math.tau * (i + 0.5) / n; o = P(math.cos(a), 0, math.sin(a)); t_ = P(-o[2], 0, o[0]); fl = 0.5 + 0.5 * math.sin(i * 2.7); front = o[2] < -0.42
        for m in range(17):
            y = -560 + 64 * m; u = y / 560; r = 560 + 70 * (1 - u * u) + (70 + 150 * fl) * max(0, u + 0.3) ** 1.5
            if front and y > -300: continue
            fill(w, o * r + UP * (y - 0.16 * max(0, y) * fl), W.unit(o - UP * 0.4 * fl * max(0, u + 0.3)), W.unit(UP + o * 0.45 * fl * max(0, u + 0.3) + t_ * 0.12 * math.sin(i * 1.9)), (122, 20, 61), W.BLUE if m in (3, 12) else OAK, PB, 446, 1130)
    for (y, r, t0) in ((-470, 640, 0.0), (-250, 690, 0.06)): [fill(w, P(math.cos(b) * r, y + math.sin(b) * r * t0, math.sin(b) * r), P(math.cos(b), 0, math.sin(b)), P(-math.sin(b), 0, math.cos(b)), (46, 18, math.tau * r / 60 * 0.95), IRON, "and that is the iron round it", 446, 1130) for i in range(60) for b in [math.tau * i / 60]]
    # that is the hoop and it is going down the hill all by itself
    c = P(630, FY + 210, -520); d = W.unit(P(0.7, 0, -0.5)); [fill(w, c + (d * math.cos(b) + UP * math.sin(b)) * 190, d * math.cos(b) + UP * math.sin(b), -d * math.sin(b) + UP * math.cos(b), (44, 18, 44), W.BLUE if i % 6 == 0 else IRON, "that is a hoop and it is going by itself", 446, 1130) for i in range(26) for b in [math.tau * i / 26]]
    # that is the water and it is going everywhere
    PW = "and that is the water and it is going everywhere"
    for g in range(26):
        a = g * W.GOLDEN; el = -0.1 + 1.1 * ((g * 0.7549) % 1); o = W.unit(P(math.cos(a), el, math.sin(a)))
        if o[2] < -0.55 and el < 0.75: continue
        s_ = W.tangent_pair(o)[0]
        for m in range(8): r = 490 + 68 * m; fill(w, o * r - UP * 2.2 * m * m, s_, W.unit(o - UP * 0.075 * m), (52 - 5 * m, 24, 64), W.BLUE if m % 4 == 3 else WATER, PW, 446, 1130)
        ball(o * 1050 - UP * 130, P(34, 34, 34), WATER, PW, 24, 12, None, None)
    # that is the pipe, it is as thin as a pencil, and that is him and he has got a tiny bit left
    PP = "that is the pipe and it is as thin as a pencil"; rod(P(0, 490, -60), P(0, 1010, -60), 26, IRON, PP, 44, 4); spin(P(0, 1010, -60), [(0, 18), (50, 60)], "and that is the funnel", lambda m, a, i: IRON, 28, 12)
    PM = "that is him and he has got a tiny bit left"; c = P(330, 640, -330); f = W.unit(P(-0.75, 0, -0.65)); s_ = np.cross(UP, f); man(w, c, UP, f, WATER, 1.35, ((0.9, 0.8), (0.4, 0.2)), 0.0, part=PM); hd(c + UP * 265, 40, W.unit(f - UP * 0.3), W.BLUE, OAK, PM, 0.7); spin(c + f * 96 - s_ * 60 + UP * 236, [(0, 20), (36, 28)], "and that is the cup", lambda m, a, i: W.BLUE if i % 2 else IRON, 18, 11)
    [fill(w, c + P((i - 2) * 58, -20, (j_ - 1) * 56), UP, X, (54, 24, 55), IRON, "and that is the balcony", 446, 1130) for i in range(6) for j_ in range(3)]; [rod(c + P((i - 2) * 58, -8, -92), c + P((i - 2) * 58, 92, -92), 13, IRON, "and that is the balcony", 40) for i in range(6)]
    # those are the ones who laughed and you never saw anybody run like it, and that is the cooper
    PR = "those are the ones who laughed and you never saw anybody run like it"
    for g in range(12):
        a = math.radians(-38 + 23.2 * g); c = P(math.cos(a) * 810, FY + 14, math.sin(a) * 790); f = W.unit(P(math.cos(a) * 0.5 - math.sin(a) * (1 if g % 2 else -1), 0, math.sin(a) * 0.5 + math.cos(a) * (1 if g % 2 else -1))); up_ = W.unit(UP + f * 0.3); man(w, c, up_, f, (IRON, WATER, OAK)[g % 3], 1.5, ((0.5, 1.4), (0.6, 1.3)), 1.0, part=PR); hd(c + up_ * 294, 42, W.unit(f - Z * 0.4), W.BLUE, (OAK, IRON, WATER)[g % 3], PR)
    PC = "that is the cooper and he said who has done that"; c = P(-230, FY + 10, -770); f = W.unit(P(0.3, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, IRON, 2.0, ((0.1, -0.3), (0.1, -0.3)), 0.0, part=PC); hd(c + UP * 392, 56, W.unit(f + UP * 0.5), W.BLUE, OAK, PC); [fill(w, c + f * 58 + UP * (110 + 46 * m) + s_ * (z - 0.5) * 52, f, UP, (49, 14, 43), OAK, "and that is his apron", 446, 1130) for m in range(4) for z in range(2)]
    c = P(120, FY + 26, -820); [fill(w, c + P(70 * i - 60, 20 + 24 * (i % 2), 14 * i), W.unit(UP + X * 0.3 * (i - 1)), W.unit(P(1, 0.2 * (i - 1), 0.7 - 0.5 * i)), (62, 18, 150), OAK, "and those are the planks", 446, 1130) for i in range(4)]

    floors.lay(w, "scales", FY - 6, "and that is the square and it is all wet", IRON, WATER)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is him and he has got a tiny bit left", "that is the cooper and he said who has done that", "and that is his apron", "that is a hoop and it is going by itself", "that is the pipe and it is as thin as a pencil")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bang": eye([-60, 160, -1950], [0, 40, 0], 92),
    "cooper": eye([-20, -330, -1850], [0, -560, -760], 52),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Druse", "membrane": "Buoys", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Meleagris", "Mass", 4), ("Macrotermes", "Charge", 4), ("Squirrel", "Space", 2), ("Babirusa", "Time", 4), ("Helix", "Time", 4))]
HIVES = []
