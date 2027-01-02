"""Do not stamp. Put your ear on the grass. Now rub.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "herubbedthestickandallthewormsthoughtitwasamole"
SEED = 4364
NAME = "They Came Up in Their Hundreds and It Was Only Him"
DESCRIPTION = "And there is a man in a wood in Florida and he gets up when it is still dark. And he has got a stick and he bangs it in the ground. And he has got a flat bit of iron off a lorry. And he rubs it on the top. And it goes GRRROOOOONK. And you can feel it in your teeth. And then the ground goes funny. And they are coming up! There are hundreds of them, big ones, out of everywhere, as quick as a worm can go, and they are all going the same way. And his wife picks them up and puts them in a tin, for fishing. And his dad did it, and nobody knew why it works. And then a professor sat on a bucket and he listened to a mole. And a mole in the ground goes GRRROOOOONK! It is just the same. And a mole eats his own weight in worms. And so you would come up as well. And there is a gull who does it with her feet, she does a little dance on the grass. And there is a turtle who does it. And so it is a man, being a mole, and he does not even want to eat them."
SUBJECT = "Worm grunting in the Apalachicola forest, Sopchoppy Florida, stob and rooping iron, Kenneth Catania 2008, worms flee mole vibrations"
ORIGIN = {
    "maker": "a stick and a flat bit of iron off a lorry",
    "today": "his wife with a tin",
    "needs": "a gull who does it with her feet",
}
WORM, MOLE, WOODS = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    def mask(fn, z, part, s=74):
        for i in range(-14, 15):
            for j_ in range(-14, 15):
                x, y = i * s + s / 2 * (j_ % 2), j_ * s * 0.97 + 10; C = fn(x, y)
                if C is not None and 468 < math.hypot(x, y) < 1062 and y > -700: fill(w, P(x, y, z), P(0, 0, -1), UP, (s - 5, 18, s - 7), C, part, 446, 1130)
    # that is the mole and he is not there really, and the core is the noise that he makes
    FY = -800; PM = "that is the mole and he is not really there"; PH = "and those are his hands"; PW = "those are the worms and they are all coming up"
    def mole(x, y):
        a = abs(x); q = (x / 700) ** 2 + ((y - 120) / 800) ** 2
        if q > 1 or y < -560: return None
        if math.hypot(a - 330, y - 520) < 62: return W.BLUE
        if math.hypot(x, y + 30) < 560 and y < 240: return WOODS
        return W.BLUE if q > 0.93 and int((math.atan2(y, x) + 7) * 9) % 3 == 0 else MOLE
    mask(mole, 70, PM)
    for e in (-1, 1):
        c = P(e * 800, -330, -160); ball(c, P(120, 130, 60), WOODS, PH, 42, 14, None, None)
        for m in range(5): b = math.radians(90 + (m - 2) * 27); d = P(math.cos(b), math.sin(b), -0.35); rod(c + d * 130, c + d * 215, 26, W.BLUE if m % 2 else WOODS, PH, 42)
        [rod(P(e * (300 + 40 * m), -90 + 60 * m, -30), P(e * (520 + 50 * m), -120 + 110 * m, -60), 10, W.BLUE, "and those are his whiskers", 56) for m in range(3)]
    def worm(c, H, t0, k, Q): pts = [c + P(math.sin(t0 + 5 * u) * 52 * k, H * u, math.cos(t0 + 4 * u) * 44 * k) for u in np.linspace(0, 1, 7)]; n = len(pts); tube(w, pts, [20 * k, 24 * k, 26 * k, 30 * k, 25 * k, 22 * k, 13 * k], WORM, Q, 6, 40)
    for g in range(17): a = math.radians(-30 + 240 * (g * 0.7549 % 1)); r = 500 + 290 * (g * 0.5698 % 1); q = P(math.cos(a) * r, FY + 14, math.sin(a) * r); worm(q, 190 + 130 * (g % 3), g * 1.3, 1.0 + 0.25 * (g % 2), PW) if math.sin(a) > -0.6 else None
    # that is him and he is rubbing, and that is his wife with the tin
    PR = "that is him and he is being a mole"; c = P(-230, FY + 14, -720); f = W.unit(P(0.9, 0, -0.25)); man(w, c, UP, f, WOODS, 1.9, ((1.1, 1.5), (1.1, 1.5)), 0.4, part=PR); hd(c + UP * 368, 54, f, W.BLUE, MOLE, PR); disc(c + UP * 418, UP, 84, WORM, PR, 40, 12); PS = "that is the stick and it goes grooonk"; s0 = c + P(170, 0, -40); rod(s0, s0 + UP * 190, 30, WORM, PS, 48); rod(s0 + P(-120, 212, 0), s0 + P(130, 212, 0), 20, W.BLUE, PS, 50); [spin(s0 + UP * 4, [(0, 70 + 46 * m), (12, 84 + 46 * m)], PS, lambda m_, a, i: W.BLUE if i % 2 else WORM, 40, 11) for m in range(2)]
    PL = "and that is his wife and she has got the tin"; c = P(330, FY + 14, -680); f = W.unit(P(-0.8, -0.1, -0.4)); spin(c, [(0, 126), (170, 88), (270, 62), (302, 32)], PL, lambda m, a, i: W.BLUE if i % 5 == 0 else MOLE, 40, 12); hd(c + UP * 360, 54, f, W.BLUE, WORM, PL); t = c + P(-180, 0, -60); spin(t, [(0, 60), (90, 66)], PL, lambda m, a, i: W.BLUE if i % 3 == 0 else WOODS, 36, 12); worm(t + UP * 80, 120, 1, 0.8, PL)
    PG = "and that is the gull and she does a little dance"; c = P(560, FY + 60, -470); ball(c + UP * 70, P(62, 56, 96), W.BLUE, PG, 32, 12, None, None); ball(c + P(-20, 170, -70), P(36, 36, 40), W.BLUE, PG, 21, 11, None, None); rod(c + P(-26, 166, -108), c + P(-36, 156, -160), 13, WORM, PG, 30); [rod(c + P(e * 24, -46, 0), c + P(e * 24, 22, 0), 10, WORM, PG, 30) for e in (-1, 1)]
    PO = "those are the trees and it is still dark"
    for g in range(9): a = math.radians(0 + 22.5 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * 820 + UP * (FY + 14); H = 320 + 100 * (g % 3); tube(w, [c, c + UP * H * 0.5, c + UP * H], [34, 28, 20], WOODS, PO, 7, 62); [spin(c + UP * (H - 70 + 80 * m), [(0, 118 - 28 * m), (84, 44 - 12 * m)], PO, lambda m_, a_, i: W.BLUE if i % 5 == 0 else MOLE, 48, 12) for m in range(2)]

    floors.lay(w, "scales", FY - 6, "and that is the wood", WOODS, WORM)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are his whiskers", "that is the stick and it goes grooonk", "that is him and he is being a mole", "and that is his wife and she has got the tin", "and that is the gull and she does a little dance")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "mole": eye([-60, 160, -1950], [0, 80, 0], 98),
    "stick": eye([0, -330, -1850], [0, -580, -700], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Neurons", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coneflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("StarMole", "Time", 4), ("Badger", "Mass", 3), ("MoleCricket", "Charge", 4), ("Helix", "Time", 4), ("Earwig", "Space", 4))]
HIVES = []
