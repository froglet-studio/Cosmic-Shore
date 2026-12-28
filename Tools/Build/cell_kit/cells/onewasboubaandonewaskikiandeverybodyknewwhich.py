"""Point to him. Quick, do not think. Now. How did you know?
"""
import math

import numpy as np

from figures import fill, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "onewasboubaandonewaskikiandeverybodyknewwhich"
SEED = 4333
NAME = "Even the Baby Looked at the Right One"
DESCRIPTION = "And there are two shapes and somebody just made them up. And one of them is all round, like something that you have spilled. And one of them is all points, like when you break a window. And they have not got anything on them. And he said, one of these is called Bouba and one is called Kiki. And you have to say which. And there is no way that you can know, because they are not anybody. And they asked a lady, and she said that is Bouba, and she pointed. And they asked a man who was on his way to work. And they went to another country where they talk like water, and they asked a person who had never been to school. And they all pointed the same! Ninety five out of a hundred. And there was one who thought about it. And they asked a baby and it cannot even talk and it looked. And it is because your mouth goes round for Bouba, and for Kiki your tongue does a point. And so you drew it, in your own mouth, and you did not know. And I have got an uncle, and he is a Bouba. And he is married to a Kiki."
SUBJECT = "Bouba and kiki effect, a round blob and a spiky star, Kohler 1929 maluma takete, sound symbolism"
ORIGIN = {
    "maker": "somebody who made up two people",
    "today": "your own mouth",
    "needs": "a baby who could not talk yet",
}
ROUND, SPIKY, FOLK = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, rod, disc, rows, hd, spin = on(w, "ball", "rod", "disc", "rows", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is Bouba and that is Kiki and they are stuck together, and the core is the middle of both of them
    FY = -800; PB = "that is Bouba and you knew that"; PK = "and that is Kiki and it is the one with the points"
    for i in range(-15, 16):
        for j_ in range(-15, 16):
            x, y = i * 71 + 35.5 * (j_ % 2), j_ * 69 + 10; r = math.hypot(x, y); a = math.atan2(y, abs(x))
            if r < 466 or r > 1070 or y < -690: continue
            if x < 0:
                R = 800 + 130 * math.cos(3.4 * a + 0.5)
                if r < R: fill(w, P(x, y, 40), P(0, 0, -1), UP, (66, 20, 64), W.BLUE if r > R - 72 else ROUND, PB, 446, 1130)
            else:
                t = (a / math.radians(36) + 0.5) % 1; R = 560 + 560 * (1 - abs(2 * t - 1))
                if r < R: fill(w, P(x, y, 40), P(0, 0, -1), UP, (66, 20, 64), W.BLUE if r < 540 else SPIKY, PK, 446, 1130)
    # those are the two little ones that they showed to people, and that is the baby and it is looking
    PS = "and those are the cards with them on"; [disc(P(-470 + 62 * math.cos(b), FY + 190 + 62 * math.sin(b), -600), P(0, 0, -1), 52, ROUND if m else W.BLUE, PS, 30, 16) for m in range(5) for b in [math.tau * m / 5]]
    c = P(470, FY + 190, -600); ball(c, P(46, 46, 30), W.BLUE, PS, 26, 12, None, None); [fill(w, c + P(math.cos(b), math.sin(b), 0) * (70 + 46 * q), P(0, 0, -1), P(math.cos(b), math.sin(b), 0), (40 - 22 * q, 18, 44), SPIKY, PS, 446, 1130) for m in range(8) for b in [math.tau * m / 8] for q in (0, 1)]
    PY = "that is the baby and it cannot even talk"; c = P(0, FY + 14, -770); f = W.unit(P(-0.8, 0.1, -0.5)); rows(c + UP * 80, P(92, 78, 88), 36, 13, PY, lambda q, r, i: W.BLUE if (r + i) % 3 == 0 else FOLK); hd(c + UP * 214, 72, f, W.BLUE, FOLK, PY); [tube(w, [c + UP * 110 + X * e * 84, c + UP * 130 + X * (e * 130) - Z * 40, c + UP * 170 + X * (e * 160 - 20) - Z * 70], [24, 22, 18], FOLK, PY, 6, 34) for e in (-1, 1)]; [ball(c + P(e * 80, 20, -110), P(32, 26, 48), W.BLUE, PY, 20, 12, None, None) for e in (-1, 1)]
    # that is the uncle and that is who he is married to
    PU = "that is my uncle and he is a Bouba"; c = P(-270, FY + 14, -660); f = W.unit(P(0.4, 0.05, -0.9)); rows(c + UP * 150, P(116, 140, 110), 42, 13, PU, lambda q, r, i: W.BLUE if r == 3 else ROUND); hd(c + UP * 342, 62, f, W.BLUE, FOLK, PU)
    PA = "and he is married to a Kiki"; c = P(270, FY + 14, -660); f = W.unit(P(-0.4, 0.05, -0.9)); spin(c, [(0, 128), (170, 50), (180, 90), (290, 34)], PA, lambda m, a, i: W.BLUE if i % 4 == 0 else SPIKY, 34, 12); hd(c + UP * 350, 48, f, W.BLUE, SPIKY, PA); [fill(w, c + UP * 372 + W.unit(P(math.cos(b), 0.7 + abs(math.sin(b)), 0.3 * math.sin(3 * b))) * 92, P(0, 0, -1), W.unit(P(math.cos(b), 0.7 + abs(math.sin(b)), 0)), (20, 13, 74), SPIKY, PA, 446, 1130) for m in range(7) for b in [math.pi * (m + 0.5) / 7]]
    PO = "those are the people and they all pointed the same"
    for g in range(9): a = math.radians(0 + 22.5 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * 800 + UP * (FY + 14); C = (FOLK, ROUND, SPIKY)[g % 3]; spin(c, [(0, 92), (130, 74), (230, 54), (262, 26)], PO, lambda m, a, i, C=C: W.BLUE if i % 5 == 0 else C, 38, 12); hd(c + UP * 320, 52, -o, W.BLUE, FOLK, PO); rod(c + UP * 210 - o * 60, c + UP * 280 - o * 170 - X * 60, 19, W.BLUE, "and that is their pointing",40)

    floors.lay(w, "plots", FY - 6, "and that is the road between one country and the other", ROUND, FOLK)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the baby and it cannot even talk", "that is my uncle and he is a Bouba", "and he is married to a Kiki", "and those are the cards with them on")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "both": eye([-60, 160, -1950], [0, 60, 0], 98),
    "baby": eye([0, -330, -1850], [0, -600, -700], 58),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Molecule", "membrane": "Signals", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tipula", "Mass", 4), ("Rhamphorhynchus", "Time", 4), ("Nyctosaurus", "Space", 4), ("Draco", "Space", 4), ("Sagittarius", "Charge", 4))]
HIVES = []
