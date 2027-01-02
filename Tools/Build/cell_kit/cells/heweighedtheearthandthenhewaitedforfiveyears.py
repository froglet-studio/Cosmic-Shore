"""Water it. No, that is enough. Now. Where did the tree come from?
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "heweighedtheearthandthenhewaitedforfiveyears"
SEED = 4312
NAME = "There Were Only Two Ounces Gone"
DESCRIPTION = "And he said that a tree eats the ground. Everybody said that. And so he got a great big tub and he dried some earth in the oven, and he weighed it, and it was two hundred pounds. And he put a stick in, and it was a willow and it was five pounds. And he gave it a drink of rain. And he put a tin lid on with holes in so that no dust could get in and be earth. And he did not do anything else for five years, only the watering can. And the birds came. And his wife hung a sock on it. And then he dug it all up and he had to get his friends. And the tree was a hundred and sixty nine pounds and three ounces! And he was not going to count the leaves, there were four lots. And then he dried the earth in the oven again and he weighed the earth. And it was all still there. It was two ounces gone, and that is a biscuit. And so he said, it is made of water. And it is not, it is made of air. But he had only got the one tub."
SUBJECT = "Jan Baptist van Helmont 1648, a willow tree grown five years in a weighed tub of earth, watered with rain"
ORIGIN = {
    "maker": "a man in Brussels with a big pair of scales",
    "today": "only rain",
    "needs": "a stick and five years",
}
WOOD, LEAF, TUB = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the tree and it was a stick, and the core is what it is made of, and he has got that wrong
    FY = -800; PL = "that is the tree and it hangs down to look at itself"
    for g in range(34):
        a = math.tau * g / 34 + 0.05; o = P(math.cos(a), 0, math.sin(a)); front = o[2] < -0.72
        if front: continue
        for m in range(17):
            t = m / 16; r = 300 + 420 * math.sin(min(1, t * 1.7) * math.pi / 2) + 26 * math.sin(m * 0.8 + g); y = 760 - 90 * t - 980 * max(0, t - 0.28) ** 1.1 * (0.86 + 0.14 * math.sin(g * 2.4)); q = o * r + UP * y
            if np.linalg.norm(q) < 500 or np.linalg.norm(q) > 1090: continue
            fill(w, q, W.unit(o + UP * (0.9 - t)), W.unit(o * max(0.1, 1 - 2 * t) - UP * (0.2 + t)), (62 if t < 0.3 else 44, 13, 66), W.BLUE if (g + m) % 9 == 0 else LEAF, PL, 446, 1130)
    PW = "that is the wood and it came from somewhere"; 
    for e in (-1, 1): tube(w, [P(e * 40, -560, 420), P(e * 60, -250, 520), P(e * 80, 120, 540), P(e * 150, 420, 440), P(e * 260, 640, 260)], [92, 84, 74, 60, 42], WOOD, PW, 9, 60)
    # that is the tub and the tin lid has got holes in, and that is the earth and he weighed it
    PB = "that is the tub and it is two hundred pounds of earth"
    for ri in range(4):
        r = 700 - 14 * ri; y = -560 - 74 * ri; k = round(math.tau * r / 82)
        for i in range(k):
            a = math.tau * (i + 0.5 * (ri % 2)) / k; o = P(math.cos(a), 0, math.sin(a)); fill(w, o * r + UP * y, o, UP, (75, 18, 67), WOOD if ri == 1 else W.BLUE if i % 9 == 0 else TUB, PB, 446, 1130)
    [fill(w, P(math.cos(a) * r, -520, math.sin(a) * r), UP, P(-math.sin(a), 0, math.cos(a)), (54, 16, math.tau * r / k * 0.88), W.BLUE if (i + n) % 4 == 0 else TUB, "that is the lid and it keeps the dust out", 446, 1130) for n, (r, k) in enumerate(((640, 46), (576, 42), (512, 37), (448, 32), (384, 28))) for i in range(k) for a in [math.tau * i / k]]
    # that is the big pair of scales, and that is two ounces and it is a biscuit
    PS = "those are the scales and they have come out nearly the same"; c = P(-800, 40, -330); rod(c - UP * 520, c + UP * 190, 34, WOOD, PS, 58, 5); rod(c + P(-150, 170, 0), c + P(230, 150, 0), 30, WOOD, PS, 52)
    for x, y in ((-146, 160), (224, 146)): q = c + P(x, y, 0); [rod(q - UP * 20, q - UP * 190 + P(e * 62, 0, 0), 12, TUB, PS, 60) for e in (-1, 1)]; disc(q - UP * 206, UP, 84, TUB, PS, 40, 12)
    ball(c + P(224, -26, 0), P(24, 14, 24), LEAF, "and that is two ounces and that is a biscuit", 14, 12, None, None); [fill(w, c + P(-146 + 34 * i, -18 + 30 * j_, 0), P(0, 0, -1), UP, (31, 60, 27), WOOD, "and that is all the earth and it is still there", 446, 1130) for i in (-1, 0, 1) for j_ in range(2)]
    # that is him with the watering can, and that is his wife and she has got a sock
    PM = "that is him and he has only done the watering"; c = P(-160, FY + 10, -780); f = W.unit(P(0.8, 0, -0.55)); s_ = np.cross(UP, f); man(w, c, UP, f, TUB, 1.9, ((0.9, 0.5), (0.2, 0.2)), 0.0, part=PM); hd(c + UP * 372, 54, f, W.BLUE, WOOD, PM); disc(c + UP * 420, UP, 86, WOOD, PM, 40, 12)
    q = c + f * 176 + UP * 200; spin(q - UP * 40, [(0, 44), (84, 40)], "and that is the watering can", lambda m, a, i: LEAF if i % 4 else W.BLUE, 28, 12); rod(q + f * 50 - UP * 10, q + f * 128 + UP * 60, 17, LEAF, "and that is the watering can", 34)
    PF = "that is his wife and she has got a wet sock"; c = P(300, FY + 10, -740); f = W.unit(P(-0.8, 0, -0.5)); spin(c, [(0, 134), (170, 82), (290, 64), (324, 34)], PF, lambda m, a, i: W.BLUE if i % 5 == 0 else LEAF, 38, 12); hd(c + UP * 382, 52, f, W.BLUE, WOOD, PF, 0.8); q = c + UP * 330 + f * 110; [fill(w, q - UP * 44 * m + f * 18 * (m == 2), P(0, 0, -1), UP, (34 + 26 * (m == 2), 14, 41), WOOD if m % 2 else TUB, "and that is the sock", 446, 1130) for m in range(3)]

    floors.lay(w, "stones", FY - 6, "and that is the yard and there is a puddle", LEAF, WOOD)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is two ounces and that is a biscuit", "and that is all the earth and it is still there", "that is him and he has only done the watering", "and that is the watering can", "and that is the sock", "that is his wife and she has got a wet sock")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tree": eye([-60, 200, -1950], [0, 40, 0], 98),
    "can": eye([0, -330, -1850], [40, -540, -760], 54),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Druse", "membrane": "Birdcages", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Micromys", "Space", 4), ("Helix", "Charge", 4), ("Yi", "Mass", 4), ("Archaeopteryx", "Charge", 4), ("Nyctosaurus", "Space", 4))]
HIVES = []
