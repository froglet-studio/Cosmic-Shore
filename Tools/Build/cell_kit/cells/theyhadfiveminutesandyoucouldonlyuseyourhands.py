"""Got him. Got him. Got him. That one was a freckle.
"""
import math

import numpy as np

from figures import fill, on, sit, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyhadfiveminutesandyoucouldonlyuseyourhands"
SEED = 4224
NAME = "He Got Twenty-One and He Had to Stop and Scratch"
DESCRIPTION = "It is in the north and there is a lake, and it is summer, and it does not get dark. And there is a thing that they have more of than anybody. And so they made it a competition. And there is a chair, and you sit in it, and you have got your shirt off. And a man blows a whistle. And you have five minutes. And you are not allowed a net, or a newspaper, or a spray. It is only your hands. And you go, slap. And you go, slap slap. And there is a lady with a bit of paper, and you have to give them to her, and they have to have all their legs on or they do not count. And the best was twenty-one. And everybody who was watching was doing it as well, for nothing. And it sounded like clapping, and a man thought that it was clapping, and he bowed. And there was one who sat really still and he let them come. And he let them, and he let them, and he was all black with them, and he had such a clever smile. And he went, SLAP. And it was four minutes and fifty nine seconds. And they said, that is six. And in the night there was one in the tent. And it was only one. And it won."
SUBJECT = "Mosquito swatting championships, Pelkosenniemi Finnish Lapland, five minutes with bare hands"
ORIGIN = {
    "maker": "a thing that they have more of than anybody",
    "today": "a hand that has gone very quiet",
    "needs": "one, in the night, in the tent",
}
BITER, SKIN, LAKE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, hd, spin = on(w, "ball", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the one and it has won, the core is what it is having for tea
    FY = -800; PB = "that is the one and it is having a drink"; C0 = P(0, 610, 40)
    ball(C0, P(150, 120, 170), BITER, PB, 48, 14, lambda v: W.BLUE if abs(v[0]) < 0.16 and v[1] > 0 else BITER, None); h = P(0, 560, -215); ball(h, P(82, 76, 82), BITER, PB, 38, 13, None, None)
    for e in (-1, 1): ball(h + P(e * 72, 22, -34), P(46, 52, 46), LAKE, PB, 26, 12, lambda v: W.BLUE if v[1] > 0.6 else LAKE, None); tube(w, [h + P(e * 34, 60, -50), h + P(e * 90, 160, -110), h + P(e * 170, 210, -170)], [10, 9, 6], BITER, PB, 5, 32, lambda t, k: BITER); [fill(w, h + P(e * (50 + 26 * g), 88 + 32 * g, -70 - 18 * g) + P(0, 0, s_ * 26), Z, W.unit(P(0, 0.3, s_)), (9, 10, 38), W.BLUE, PB, 446, 1130) for g in range(4) for s_ in (-1, 1)]
    tube(w, [h + P(0, -40, -60), P(0, 470, -330), P(0, 390, -365), P(0, 305, -420)], [17, 14, 12, 9], LAKE, "and that is what it does it with", 6, 34, lambda t, k: W.BLUE if k % 3 == 0 else LAKE)
    tube(w, [P(0, 630, 190), P(0, 690, 330), P(0, 660, 490), P(0, 540, 640), P(0, 380, 740)], [80, 104, 108, 90, 34], BITER, "and that is its tummy and it is all stripes", 13, 52, lambda t, k: W.BLUE if round(t * 16) % 3 == 0 else SKIN if round(t * 16) % 3 == 1 else BITER, th=13)
    PL = "and those are its legs and they go on and on"
    for e in (-1, 1):
        for g in range(3): z0 = -70 + 90 * g; z1 = (-420, 60, 520)[g]; k1 = P(e * (560 + 50 * (g == 1)), 780 - 50 * abs(g - 1), z1 * 0.62); k2 = P(e * 720, 60, z1 * 1.05); k3 = P(e * 610, -420, z1 * 0.9 - 60); tube(w, [P(e * 120, 610, z0), k1, k2, k3, k3 + P(e * 60, -46, -20)], [21, 18, 15, 12, 10], BITER, PL, 6, 46, lambda t, k: W.BLUE if round(t * 60) % 9 == 0 else BITER)
    PW = "those are its wings and that is the noise"
    for e in (-1, 1):
        for r in range(9):
            for i in range(4):
                t = (r + 0.5) / 9; wd = 210 * math.sin(math.pi * min(1, t * 0.86 + 0.10)) ** 0.7; q = P(e * (150 + 640 * t), 720 + 170 * t, 60 + 170 * t) + P(-0.2 * e, 0, 1) * (i - 1.5) * wd / 3.4
                if np.linalg.norm(q) < 1115: fill(w, q, W.unit(P(-e * 0.28, 1, 0.1)), W.unit(P(e, 0.27, 0.27)), (wd / 3.4 * 0.92, 9, 64), SKIN if i in (0, 3) or r == 8 else W.BLUE if (r + i) % 2 else LAKE, PW, 446, 1130)
    # that is a hand, it has been waiting for four minutes and fifty nine seconds
    PH = "that is the hand and it has been ever so patient"; hc = P(760, -60, -420); n_ = W.unit(P(-0.75, 0.25, -0.60)); u_ = W.unit(UP - n_ * (UP @ n_)); s_ = np.cross(u_, n_)
    for i in range(5):
        for j_ in range(5): fill(w, hc + s_ * (i - 2) * 46 + u_ * (j_ - 2) * 48, n_, u_, (43, 40, 45), W.BLUE if (i + 2 * j_) % 7 == 0 else SKIN, PH, 446, 1130)
    for i in range(4): L = (4, 5, 5, 4)[i]; [fill(w, hc + s_ * ((i - 1.5) * 60 * (1 + 0.05 * m)) + u_ * (150 + 47 * m) + n_ * (3 * m * m), n_, W.unit(u_ + n_ * 0.12 * m), (42, 38, 43), LAKE if m == L - 1 else SKIN, PH, 446, 1130) for m in range(L)]
    [fill(w, hc - s_ * (138 + 34 * m) + u_ * (-40 + 34 * m) + n_ * 10, n_, W.unit(u_ - s_), (44, 38, 42), LAKE if m == 3 else SKIN, PH, 446, 1130) for m in range(4)]; tube(w, [hc - u_ * 140, hc - u_ * 270 + X * 10, hc - u_ * 420 + X * 0], [74, 66, 70], SKIN, PH, 10, 48, lambda t, k: SKIN)
    # those are the chairs and those are the men and they have not got their shirts on
    PM = "those are the men and you only get your hands"
    for g in range(8):
        a = math.radians((-128, -100, -70, 0, 45, 90, 135, 180)[g]); c = P(math.cos(a) * 770, FY + 10, math.sin(a) * 770); o = P(math.cos(a), 0, math.sin(a)); f = W.unit(o + (P(0, 0, -0.4) if g < 3 else 0)); s2 = np.cross(UP, f); [fill(w, c + UP * 66 + s2 * e * 26, UP, f, (48, 15, 96), LAKE, PM, 446, 1130) for e in (-1, 1)]; [fill(w, c + s2 * e * 40 + f * z_ * 38 + UP * 28, f, UP, (14, 14, 52), LAKE, PM, 446, 1130) for e in (-1, 1) for z_ in (-1, 1)]; [fill(w, c + UP * (110 + 40 * m) - f * 52, f, s2, (36, 14, 96), LAKE, PM, 446, 1130) for m in range(3)]
        sit(w, c + UP * 90, f, SKIN, 1.25, (((0.5, 1.8), (0.3, 1.6)), ((1.0, 0.3), (0.1, 1.9)), ((0.2, 0.3), (0.2, 0.3)))[g % 3], PM); hd(c + UP * 258, 38, W.unit(f + UP * 0.4 * (g % 2)), W.BLUE, BITER, PM)
        for m in range(7): b = m * 2.4 + g; q = c + UP * (170 + 26 * m) + P(math.cos(b) * (95 + 12 * m), 0, math.sin(b) * (95 + 12 * m)); fill(w, q, UP, P(math.cos(b), 0.3, math.sin(b)), (12, 12, 30), BITER, "and those are all the others", 446, 1130); fill(w, q + UP * 18, W.unit(UP + X * 0.5), P(math.cos(b), 0, math.sin(b)), (30, 8, 17), W.BLUE, "and those are all the others", 446, 1130)
    PQ = "and that is the lady and she counts the legs"; c = P(370, FY + 10, -720); f = W.unit(P(-0.35, 0, -1)); spin(c, [(0, 118), (150, 68), (250, 54)], PQ, lambda m, a, i: W.BLUE if i % 4 == 0 else LAKE, 34, 11); hd(c + UP * 294, 43, f, W.BLUE, SKIN, PQ, 0.8); [fill(w, c + f * 92 + UP * (190 + 34 * m), W.unit(f + UP * 0.5), UP, (84, 10, 31), W.BLUE if m % 2 else BITER, PQ, 446, 1130) for m in range(3)]

    floors.lay(w, "planks", FY - 6, "and that is the lake and it does not get dark", LAKE, BITER)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is what it does it with", "that is the hand and it has been ever so patient", "and that is the lady and she counts the legs", "and those are all the others")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "biter": eye([-60, 260, -1950], [0, 60, 0], 92),
    "hand": eye([200, 60, -1850], [520, -120, -380], 56),
    "side": eye([1300, 750, -1450], [0, 60, 0], 82),
}
PARTS = {"nucleus": "Druse", "membrane": "Signals", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "CenturyPlant", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Flytrap", "element": "Mass", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("FlyingFrog", "Time", 3), ("Salamander", "Mass", 4), ("Lion", "Mass", 2), ("Ostrich", "Space", 2), ("Macrochelys", "Charge", 4))]
HIVES = []
