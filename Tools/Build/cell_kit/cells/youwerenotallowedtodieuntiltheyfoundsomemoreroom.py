"""You can't be poorly here, you have to go next door.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "youwerenotallowedtodieuntiltheyfoundsomemoreroom"
SEED = 4217
NAME = "The Mayor Said So and Everybody Had to Try and Be Well"
DESCRIPTION = "It is a village on a hill, and it is white, and it has got a graveyard, and it is full. And the mayor has asked for a new one. And he asked, and he asked, and they said, fill in the form. And so he made a law. And he nailed it on the door of the town hall. And it says, nobody is allowed to die. Not till we have got somewhere to put you. And everybody read it. And there was an old man and he was a hundred and one, and he had been going to, on the Thursday, and he said, well, I had better not then. And he had some soup. And they all looked after themselves. And they held on to the hand rail. And they did not have an argument with a bull. And the mayor said, I am only the mayor, there is somebody up there who runs things, I just did what I could. And two did it anyway. And you cannot give them a fine. And the newspapers came and they all wanted to see somebody not dying, and so the old man stood by the door and he did it, all afternoon. And his daughter said, are you tired. And he said, I am not allowed. And he is dancing with the lady from the bread shop. And he says that he has never felt so well."
SUBJECT = "Lanjaron, village where the mayor forbade dying in 1999 because the cemetery was full"
ORIGIN = {
    "maker": "a graveyard that is full up",
    "today": "I had better not then",
    "needs": "a dance, all the way to the bread shop",
}
CAKE, FOLK, TOWN = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is his cake, he is a hundred and one, and the core is what he wished
    FY = -800; PC = "that is his cake and it has got a hundred and one on it"
    spin(P(0, 0, 0), [(-640, 720), (-500, 720), (-500, 585)], PC, lambda m, a, i: W.BLUE if m == 1 and i % 2 else CAKE, 58, 16)
    spin(P(0, 0, 0), [(-500, 560), (-400, 560), (-400, 420)], PC, lambda m, a, i: W.BLUE if m == 1 and i % 3 == 0 else CAKE, 56, 15)
    for i in range(46): a = math.tau * i / 46; o = P(math.cos(a), 0, math.sin(a)); [fill(w, o * 735 + UP * (-515 - 30 * g), o, UP, (40, 14, 26), W.BLUE, "that is the icing and it has run", 446, 1130) for g in range(1 + (i * 7) % 4)]
    PK = "those are the candles and there are a hundred and one"
    for i in range(101):
        r = (690, 640)[i % 2] if i < 72 else 530; a = math.tau * ((i + 0.5) / 72 if i < 72 else (i - 72) / 29); y = -488 if i < 72 else -388; q = P(math.cos(a) * r, y, math.sin(a) * r); H = 92 if math.sin(a) < -0.4 else 150; n = 3 if H < 100 else 5
        for g in range(n): fill(w, q + UP * H * (g + 0.5) / n, Z, UP, (15, 15, H / n * 0.92), (FOLK, TOWN)[i % 2] if g % 2 == 0 else W.BLUE, PK, 446, 1130)
        fill(w, q + UP * (H + 20), Z, UP, (15, 13, 27), CAKE, PK, 446, 1130)
    # those are all the houses and they are white, and they go up the hill behind
    PH = "those are the houses and it is a white village on a hill"
    for t in range(4):
        R = 1010 - 22 * t; y = -330 + 215 * t; n = 13 - t
        for i in range(n):
            a = math.radians(-14 + 208 * (i + (t % 2) * 0.4) / (n - 1)); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-math.sin(a), 0, math.cos(a)); H = 130 + 34 * ((i * 5 + t) % 3); R_ = min(R, math.sqrt(max(1, 1075 ** 2 - (y + H * 0.6) ** 2)))
            if R_ < 560: continue
            c = o * R_ + UP * y; m_ = round(H / 44)
            for g in range(m_):
                for j_ in range(3): fill(w, c + s_ * (j_ - 1) * 48 + UP * (g + 0.5) * H / m_, -o, UP, (45, 26, H / m_ * 0.94), TOWN if (j_ == 1 and g == 0) or (j_ != 1 and g == 1 and i % 2) else W.BLUE, PH, 446, 1130)
            [fill(w, c + s_ * e * 42 + UP * (H + 24), W.unit(s_ * e * 0.5 + UP), W.unit(s_ - UP * 0.5 * e), (74, 13, 90), TOWN if (i + t) % 3 else FOLK, PH, 446, 1130) for e in (-1, 1)]
    # that is him and that is the lady from the bread shop, and they are dancing
    PD = "that is the old man and he has never felt so well"; c = P(-150, FY + 10, -745); f = W.unit(P(0.75, 0, -0.65)); man(w, c, UP, f, FOLK, 2.0, ((0.9, 1.7), (0.9, 0.9)), 0.35, part=PD); hd(c + UP * 392, 56, f, W.BLUE, TOWN, PD); [fill(w, c + UP * (350 - 24 * g) + f * (56 - 4 * g), f, UP, (62 - 13 * g, 12, 22), TOWN, PD, 446, 1130) for g in range(4)]
    PB = "and that is the lady from the bread shop"; c = P(140, FY + 10, -745); f = W.unit(P(-0.75, 0, -0.65)); spin(c, [(0, 175), (140, 96), (240, 52), (320, 62)], PB, lambda m, a, i: W.BLUE if m == 0 and i % 4 == 0 else CAKE, 38, 12); hd(c + UP * 384, 54, f, W.BLUE, FOLK, PB, 1.1); [rod(c + UP * 295 + X * -30, c + P(-190, 300 + 70 * e, -30), 24, W.BLUE, PB, 34) for e in (0, 1)]
    # that is the law on the door, and that is the mayor, and that is a bull and nobody is arguing
    PN = "that is the law and it is on the door"; c = P(560, FY + 180, -540); n_ = W.unit(P(-0.35, 0, -1)); s_ = np.cross(UP, n_)
    for i in range(6):
        for j_ in range(8): fill(w, c + s_ * (i - 2.5) * 46 + UP * (j_ - 3.5) * 44, n_, UP, (43, 20, 41), FOLK if i in (0, 5) or j_ in (0, 7) else W.BLUE if j_ % 2 else (TOWN if i < 4 or j_ == 6 else W.BLUE), PN, 446, 1130)
    c = P(700, FY + 10, -330); man(w, c, UP, n_, CAKE, 1.5, ((0.1, 0.4), (0.3, 1.8)), 0.0, part="that is the mayor and he did what he could"); hd(c + UP * 294, 42, n_, W.BLUE, TOWN, "that is the mayor and he did what he could"); spin(c + UP * 326, [(0, 60), (2, 36), (62, 38)], "that is the mayor and he did what he could", lambda m, a, i: FOLK, 24, 11)
    PX = "and that is a bull and nobody is having an argument with him"; c = P(-650, FY + 12, -440); f = W.unit(P(0.45, 0, -0.9)); s_ = np.cross(UP, f); ball(c + UP * 140, P(80, 76, 80), FOLK, PX, 33, 14, None, None); ball(c + UP * 150 - f * 105, P(70, 68, 70), FOLK, PX, 33, 14, None, None); [fill(w, c + UP * 34 + f * (30 - 160 * (g // 2)) + s_ * (44 if g % 2 else -44), f, UP, (30, 30, 66), FOLK, PX, 446, 1130) for g in range(4)]; h = c + UP * 158 + f * 112; ball(h, P(50, 48, 50), FOLK, PX, 26, 13, None, None); fill(w, h + f * 58 - UP * 14, f, UP, (52, 14, 34), W.BLUE, PX, 446, 1130); [fill(w, h + f * 50 + s_ * e * 22 + UP * 18, f, UP, (15, 13, 16), W.BLUE, PX, 446, 1130) for e in (-1, 1)]; [tube(w, [h + s_ * e * 40 + UP * 36, h + s_ * e * 88 + UP * 52, h + s_ * e * 100 + UP * 104], [13, 11, 6], W.BLUE, PX, 5, 30, lambda t, k: W.BLUE) for e in (-1, 1)]

    floors.lay(w, "star", FY - 6, "and that is the square and it is all swept", FOLK, TOWN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the old man and he has never felt so well", "and that is the lady from the bread shop", "that is the law and it is on the door", "and that is a bull and nobody is having an argument with him")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cake": eye([-60, 160, -1950], [0, 0, 0], 92),
    "dance": eye([0, -420, -1800], [0, -580, -740], 40),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Candles", "membrane": "Bunting", "cytoplasm": ("Note", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Salvinia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Cherry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Betta", "Time", 4), ("Mudskipper", "Charge", 4), ("Kingfisher", "Time", 3), ("Gerris", "Space", 4), ("Swan", "Mass", 3))]
HIVES = []
