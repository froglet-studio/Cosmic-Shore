"""Shhh. It is looking at a picture. It might be thinking.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyshowedthedeadfishsomephotographsofpeople"
SEED = 4275
NAME = "It Was From the Fish Counter and They Asked It How It Felt"
DESCRIPTION = "There was a big machine and it could see you thinking. And you lie down in it, and it goes round your head, and there is a picture of your brain and there are little lights in it. And one day they wanted to test it, and they had tried a pumpkin. And so somebody went to the shop, early, and they got a whole salmon. And it was dead. It was very dead, it was for supper. And they put it in the machine, and they gave it a bit of foam so it would not wobble. And they read it out the rules, properly, they said, you will see some people. And you have got to say if they are happy or if they are cross. And they showed it a lady at a party. And they showed it two men and a car. And the fish did not say. And then they looked at the picture of its brain. And there was a light on. It was a tiny one, and it was red. And they all looked at each other. And nobody said anything for quite a long time. And then a man said, well, either that is a very clever fish. Or we have been doing the sums wrong. And then they had it for supper."
SUBJECT = "Dead Atlantic salmon in a brain scanner shown photographs of people, false positives and multiple comparisons, Ig Nobel neuroscience 2012"
ORIGIN = {
    "maker": "a man who had been to the fish counter",
    "today": "it is thinking",
    "needs": "another photograph",
}
SALMON, SCREEN, RING = W.TEAMS


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the fish and it is in the machine, and the core is what it is thinking
    FY = -800; PF = "that is the salmon and it is dead"
    spin(P(-452, 0, 0), [(0, 214), (150, 236), (330, 190), (480, 96), (560, 34)], PF, lambda m, a, i: RING if m == 2 and i % 4 == 0 else W.BLUE if math.sin(a) < -0.45 else SALMON, 66, 16, ax=-X, sx=UP)
    spin(P(452, 0, 0), [(0, 206), (180, 158), (340, 84), (420, 58)], PF, lambda m, a, i: W.BLUE if (i + m) % 5 == 0 else SALMON, 62, 16, ax=X, sx=UP)
    for z in (-1, 1):
        for m in range(5): [fill(w, P(890 + 34 * m, z * (24 + 46 * m - 0 * q) * (0.55 + 0.45 * q), 0), P(0, 0, -1), W.unit(P(1, z * 0.9, 0)), (30, 20, 44), SALMON if m < 4 else RING, "and that is its tail", 446, 1130) for q in (0.3, 1)]
    [fill(w, P(560 + 46 * m, 224 + 34 * (3 - abs(m - 2)) - 26 * m, 0), Z, W.unit(P(-0.4, 1, 0)), (40, 16, 84), RING, "and that is its fin", 446, 1130) for m in range(5)]; [fill(w, P(-640 - 24 * m, -190 - 34 * m, -170 - 26 * m), W.unit(P(0, 0.6, -1)), W.unit(P(0.7, -0.6, -0.4)), (46, 14, 60), RING, "and that is its fin", 446, 1130) for m in range(3)]
    q = P(-836, 54, -170); disc(q, W.unit(P(-0.45, 0.1, -1)), 62, W.BLUE, "and that is its eye and it is not looking", 24, 15); ball(q + W.unit(P(-0.45, 0.1, -1)) * 26, P(26, 26, 20), RING, "and that is its eye and it is not looking", 15, 12, None, None); [fill(w, P(-930 - 22 * m, -46 - 3 * m, -110 + 26 * m), W.unit(P(-0.5, 0, -1)), W.unit(P(-1, 0, 0.6)), (12, 14, 30), RING, PF, 446, 1130) for m in range(3)]
    # that is the machine, you lie down in it, it goes round
    PR = "that is the machine and it goes round your head"
    for i in range(44):
        a = math.tau * (i + 0.5) / 44; o = P(0, math.sin(a), math.cos(a)); t_ = P(0, math.cos(a), -math.sin(a))
        if o[2] < -0.5: continue
        for j_ in range(5): x = (j_ - 2) * 74; fill(w, o * 560 + X * x, o, t_, (69, 20, 72), W.BLUE if j_ == 2 and i % 2 else RING, PR, 446, 1130)
        for z in (-1, 1): [fill(w, o * (610 + 74 * m) + X * z * 190, X * z, t_, (68, 18, math.tau * (610 + 74 * m) / 44 * 0.92), SCREEN if m == 1 and i % 4 == 0 else RING, PR, 446, 1130) for m in range(3)]
    # those are the photographs, that is a lady at a party and those are two men and a car
    PP = "those are the photographs and it has to say if they are happy"
    for g, (x, y, z) in enumerate(((-560, 640, -330), (560, 640, -330))):
        n_ = W.unit(P(-x * 0.0004, -0.15, -1)); s_ = W.unit(np.cross(UP, n_)); u_ = np.cross(n_, s_); q = P(x, y, z)
        [fill(w, q + s_ * i * 58 + u_ * j_ * 58, n_, u_, (53, 14, 53), W.BLUE if max(abs(i), abs(j_)) == 2 else SCREEN, PP, 446, 1130) for i in range(-2, 3) for j_ in range(-2, 3)]; hd(q + n_ * 60 + s_ * (0 if g == 0 else 62), 52, n_, W.BLUE, (SALMON, RING)[g], PP, 0.8 if g == 0 else 0.0); hd(q + n_ * 58 - s_ * 66, 46, n_, W.BLUE, SALMON, PP) if g else None
    # those are the men and that is the picture of the brain and there is a light on
    PM = "those are the men and nobody is saying anything"
    for x, C, tw in ((-330, SCREEN, 0.5), (-160, RING, 0.3)): c = P(x, FY + 10, -740); f = W.unit(P(tw, 0, -0.8)); man(w, c, UP, f, C, 1.75, ((0.2, 0.9), (0.4, 0.3)), 0.0, part=PM); hd(c + UP * 343, 50, f, W.BLUE, (RING, SALMON)[x == -160], PM)
    q = P(170, FY + 230, -760); n_ = W.unit(P(-0.15, 0.1, -1)); s_ = W.unit(np.cross(UP, n_)); u_ = np.cross(n_, s_); PB = "and that is the picture and there is a light on"; [fill(w, q + s_ * i * 56 + u_ * j_ * 56, n_, u_, (51, 14, 51), RING if (i, j_) == (1, 0) else W.BLUE if abs(i) == 3 or abs(j_) == 2 else SCREEN, PB, 446, 1130) for i in range(-3, 4) for j_ in range(-2, 3)]; ball(q + s_ * 56 + n_ * 26, P(24, 24, 16), SALMON, PB, 14, 11, None, None); rod(q - u_ * 140, P(170, FY + 20, -740), 40, RING, PB, 48)
    PL = "and that is the lemon for after"; c = P(390, FY + 60, -660); ball(c, P(58, 42, 42), RING, PL, 24, 12, None, None); spin(c - UP * 48, [(0, 70), (10, 118)], PL, lambda m, a, i: W.BLUE, 34, 12)
    PQ = "those are the ones who wanted to see"
    for g in range(8): a = math.radians(-18 + 31 * g); c = P(math.cos(a) * 830, FY + 10, math.sin(a) * 800); f = P(-math.cos(a), 0, -math.sin(a)); man(w, c, UP, f, (SCREEN, SALMON, RING)[g % 3], 1.5, ((0.2, 0.3), (0.6, 0.9)), 0.0, part=PQ); hd(c + UP * 294, 43, W.unit(f + UP * 0.4), W.BLUE, (RING, SCREEN, SALMON)[g % 3], PQ)

    floors.lay(w, "harlequin", FY - 6, "and that is the floor of the hospital", SALMON, SCREEN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is its eye and it is not looking", "those are the photographs and it has to say if they are happy", "those are the men and nobody is saying anything", "and that is the picture and there is a light on", "and that is the lemon for after")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "fish": eye([-60, 160, -1950], [0, 40, 0], 96),
    "light": eye([0, -330, -1850], [0, -540, -760], 52),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Signals", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Megaptera", "Charge", 2), ("Krill", "Space", 5), ("Zanclus", "Time", 4), ("Squid", "Time", 2), ("Enhydra", "Mass", 4))]
HIVES = []
