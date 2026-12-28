"""Is that the bell? THAT IS THE BELL! What about my pancake?
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "sheheardthebellandsheranwiththepanstillinherhand"
SEED = 4222
NAME = "She Had Her Apron On in Church and She Was Not Even Sorry"
DESCRIPTION = "It was pancake day, and it was nearly six hundred years ago. And a lady was doing hers. And she had got one just going brown. And the bell went, DONG, and it was for church. And she had not got her shoes on. And she ran. And she had her apron on, and a hanky on her head, and she had still got the pan. And there was still a pancake in it. And she did not want to drop it, and so she tossed it, and she ran, and she tossed it. And all the people were going to church, all in a line and all very good, and she went past them like a goose. And she got in. And she sat down with it on her knee. And it was still warm. And the next year they all did it. And now it is a race, and you have to have lived there for three months, and you have to have a skirt on and an apron, and you have to toss it at the start and at the end so they can see you have not stuck it down. And then the man who rings the bell gives you a kiss. And there is a town, and it is in America, and they do it on the same day, and they ring each other up to say who was quickest. And there is a dog who is there every year. And he runs behind."
SUBJECT = "Olney Pancake Race since 1445, Shriving bell, housewife with a frying pan, Liberal Kansas"
ORIGIN = {
    "maker": "a bell, and a pan that was still hot",
    "today": "a goose with an apron on",
    "needs": "a kiss from the man who rings the bell",
}
BELL, LADY, TOWN = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    rod, disc, hd, dog, spin = on(w, "rod", "disc", "hd", "dog", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the bell and it is for church, and the core is the bit in the middle that goes dong
    FY = -800; PB = "that is the bell and it went dong"; tl = W.unit(P(0.24, 1, 0)); sx = W.unit(X - tl * (X @ tl)); c0 = P(-70, 60, 0) 
    spin(c0, [(70, 800), (130, 760), (250, 650), (430, 560), (620, 500), (740, 400), (800, 240), (815, 60)], PB, lambda m, a, i: W.BLUE if m in (1, 4) and i % 2 else LADY if m == 1 else BELL, 60, 13, ax=tl)
    spin(c0, [(62, 800), (62, 690)], PB, lambda m, a, i: BELL, 54, 14, ax=tl); top = c0 + tl * 850; tube(w, [top + sx * -90, top + sx * -80 + tl * 90, top + sx * 80 + tl * 90, top + sx * 90], [26] * 4, BELL, PB, 7, 44, lambda t, k: W.BLUE)
    PG = "and that is the dong and it is going all over the town"
    for r in range(3):
        for i in range(44):
            a = math.tau * i / 44; R = 800 + 95 * r; y = -40 - 105 * r; q = P(math.cos(a) * R, y + 22 * math.sin(a * 6 + r), math.sin(a) * R)
            if (r and math.sin(a) < -0.25) or np.linalg.norm(q) > 1080: continue
            fill(w, q, W.unit(P(math.cos(a), 0.4, math.sin(a))), P(-math.sin(a), 0, math.cos(a)), (20, 10, math.tau * R / 44 * 0.7), TOWN if (i + r) % 3 else W.BLUE, PG, 446, 1130)
    # that is her, she has got her apron on, that is the pan and that is the pancake and it is up there
    PL = "that is her and she has got her apron on"; c = P(-60, FY + 14, -790); f = W.unit(P(0.95, 0, -0.32)); s_ = np.cross(UP, f)
    spin(c + UP * 70, [(0, 150), (110, 92), (215, 58), (300, 64)], PL, lambda m, a, i: W.BLUE if math.cos(a - math.atan2(f[2], f[0])) > 0.45 else LADY, 40, 12, ax=W.unit(UP + f * 0.25)); h = c + f * 104 + UP * 424; hd(h, 58, W.unit(f - Z * 0.8), W.BLUE, TOWN, PL); [fill(w, h + UP * (50 - 26 * g) - f * (26 + 20 * g), W.unit(UP - f * (0.4 + 0.5 * g)), s_, (56, 12, 78 - 16 * g), TOWN, PL, 446, 1130) for g in range(3)]
    for (e, k_) in ((1, 1), (-1, -1)): rod(c + UP * 78 + s_ * e * 30, c + UP * 24 + s_ * e * 30 + f * k_ * 120, 32, W.BLUE, PL, 40); fill(w, c + UP * (18 if e > 0 else 34) + s_ * e * 30 + f * (k_ * 120 + 26), UP, f, (34, 24, 70), TOWN, PL, 446, 1130)
    PP = "and that is the pan and that is the pancake"; p0 = c + f * 330 + UP * 330; rod(c + f * 70 + UP * 340, p0 - f * 90, 24, TOWN, PP, 36); disc(p0, UP, 88, TOWN, PP, 34, 14); [fill(w, p0 + (f * math.cos(b) + s_ * math.sin(b)) * 104 + UP * 16, f * math.cos(b) + s_ * math.sin(b), UP, (40, 12, 34), TOWN, PP, 446, 1130) for g in range(15) for b in [math.tau * g / 15]]
    n1 = W.unit(P(0.35, 1, -0.75)); a1, b1 = W.tangent_pair(n1)
    for h_ in range(5): k = max(1, round(math.tau * h_ * 30 / 34)); [fill(w, p0 + UP * 175 + (a1 * math.cos(b) + b1 * math.sin(b)) * 30 * h_ + n1 * (h_ * h_ * 1.4 * math.cos(2 * b)), n1, a1 * -math.sin(b) + b1 * math.cos(b), (28, 12, math.tau * h_ * 30 / k * 0.92 if h_ else 28), W.BLUE if (g + h_) % 5 == 0 else BELL, PP, 446, 1130) for g in range(k) for b in [math.tau * g / k]]
    # those are all the people going to church and they are being good, and those are the ones who did it the next year
    PC = "those are the people and they are being very good"
    for g in range(9): a = math.radians(14 + 19 * g); c = P(math.cos(a) * 780, FY + 10, math.sin(a) * 780); f2 = P(math.sin(a), 0, -math.cos(a)); spin(c, [(0, 88), (130, 54), (200, 40)], PC, lambda m, a_, i: (TOWN, LADY)[g % 2], 34, 11); hd(c + UP * 242, 36, f2, W.BLUE, TOWN, PC); fill(w, c + UP * 280, UP, f2, (92, 13, 92), BELL if g % 2 else TOWN, PC, 446, 1130)
    PN = "and those are the ones who did it the next year"
    for (x, z, k_) in ((-480, -640, 1.25), (-740, -410, 1.15), (560, -580, 1.25)):
        c = P(x, FY + 12, z); f2 = W.unit(P(0.9, 0, -0.4)); s2 = np.cross(UP, f2); man(w, c, UP, f2, BELL, k_, ((1.0, 0.9), (-0.5, 0.5)), 0.7, part=PN); hd(c + UP * 196 * k_, 28 * k_, W.unit(f2 - Z * 0.7), W.BLUE, LADY, PN); q = c + f2 * 130 * k_ + UP * 205 * k_; disc(q, UP, 40 * k_, TOWN, PN, 22, 11); fill(w, q + UP * 74, W.unit(P(0.4, 1, -0.4)), s2, (64, 11, 64), BELL, PN, 446, 1130); fill(w, c + UP * 86 * k_ + f2 * 34, f2, UP, (50, 9, 74), W.BLUE, PN, 446, 1130)

    dog(P(-330, FY + 12, -800), W.unit(P(0.95, 0, -0.35)), LADY, 0.9, W.BLUE, "and that is the dog and he is there every year", 1.0, 0.2)

    floors.lay(w, "street", FY - 6, "and that is the market square", LADY, TOWN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is her and she has got her apron on", "and that is the pan and that is the pancake", "and those are the ones who did it the next year", "and that is the dog and he is there every year")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bell": eye([-60, 100, -1950], [0, 20, 0], 92),
    "her": eye([60, -330, -1850], [40, -540, -760], 48),
    "side": eye([1300, 450, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Bells", "membrane": "Festmasks", "cytoplasm": ("Ash", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PassionFlower", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Heliconia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Agapornis", "Space", 4), ("Elephant", "Mass", 1), ("Toucan", "Charge", 4), ("Theraphosa", "Time", 4), ("Cacatua", "Time", 4))]
HIVES = []
