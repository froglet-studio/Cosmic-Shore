"""Cheers. Mmm. It is a bit cloudy.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hedrankthewholeglassofgermstoshowhewasright"
SEED = 4232
NAME = "He Was Not Right and He Was Only a Bit Poorly"
DESCRIPTION = "There were two doctors and they did not like each other. And one said, it is a germ, look, there it is, it is like a comma. And the other one said, pooh. And he was old, and he had a big white beard, and he had made all the drains and he was very proud of them. And he said, it is the ground, it is the damp, it is not that. And he wrote a letter. And he said, please may I have some of your germs. And they came in the post, in a tube with a cork. And he had some soup, and it was cold, and he tipped it in. And there were a thousand million. And he stood up in front of everybody. And he said, if I am wrong then it is for science. And he drank it, all of it, and he wiped his beard. And they all had their hands over their mouths. And they waited. And he said, how do you do. And the next day he had a funny tummy, and it went on for a week, and he said it was something else. And the commas were in there, and they were looking for the way in, and one of them said, is it me, or is it very sour. And the other doctor was right all along. And the old one was right about the drains. And there was a spoon left in it. And nobody wants to wash it up."
SUBJECT = "Max von Pettenkofer drinking cholera broth 1892, Robert Koch, comma bacillus, Munich sewers"
ORIGIN = {
    "maker": "a letter that said please may I have some of your germs",
    "today": "how do you do",
    "needs": "somebody to wash up the spoon",
}
GLASS, GERMS, DOCTORS = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the glass and he is going to drink it, and the core is all the cloudy
    FY = -800; PG = "that is the glass and it is a bit cloudy"
    op = lambda m, a, i: None if (math.sin(a) < -0.52 and m not in (0, 6)) else W.BLUE if (m == 5 or i % 9 == 0) else GLASS
    spin(P(0, 0, 0), [(-505, 90), (-470, 320), (-360, 500), (-160, 600), (120, 640), (380, 625), (440, 615), (446, 660)], PG, op, 60, 12); spin(P(0, 0, 0), [(-790, 330), (-770, 120), (-700, 52), (-560, 48), (-510, 80)], "and that is what it stands on", lambda m, a, i: W.BLUE if i % 5 == 0 else GLASS, 46, 12)
    # those are the germs and they are like a comma, there are a thousand million
    PC = "those are the commas and they are looking for the way in"
    for g in range(46):
        a = g * W.GOLDEN; y = -330 + 900 * ((g * 0.7549) % 1); r = 512 + 30 * ((g * 0.5698) % 1) if y < 300 else 420 + 130 * ((g * 0.5698) % 1); q = P(math.cos(a) * r, y, math.sin(a) * r)
        if abs(y) < 380 and r > 470 + 0.24 * (y + 360) + 60: continue
        o = W.unit(P(math.cos(a), 0, math.sin(a))); s_ = np.cross(UP, o); b0 = g * 1.3; A = s_ * math.cos(b0) + UP * math.sin(b0); B = -s_ * math.sin(b0) + UP * math.cos(b0)
        ball(q, P(28, 28, 28), GERMS, PC, 19, 11, None, None); [fill(w, q + A * (30 + 22 * m) * math.cos(0.42 * m) + B * (12 + 21 * m) * math.sin(0.42 * m + 0.2), o, W.unit(A * math.cos(0.7 * m) + B * math.sin(0.7 * m)), (27 - 6 * m, 13, 27), W.BLUE if m == 3 else GERMS, PC, 446, 1130) for m in range(4)]
    # that is the old one, that is his beard and he has wiped it
    PO = "that is the old one and he stood up in front of everybody"; c = P(-380, FY + 10, -690); f = W.unit(P(0.35, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, DOCTORS, 2.0, ((0.75, 1.1), (0.1, 0.3)), 0.0, part=PO); h = c + UP * 392; hd(h, 56, f, W.BLUE, GLASS, PO)
    for j_ in range(6): [fill(w, h + f * (52 - 3 * j_) + s_ * (i - 1.5 + 0.12 * j_) * 30 * (1 - 0.09 * j_) - UP * (34 + 32 * j_), f, W.unit(-UP + s_ * 0.06 * (i - 1.5)), (26, 12, 31), W.BLUE if (i + j_) % 2 else GLASS, "and that is his beard", 446, 1130) for i in range(4)]
    g0 = c - s_ * 90 + f * 130 + UP * 356; spin(g0, [(-70, 34), (-68, 8), (-20, 8), (-10, 30), (50, 40)], PO, lambda m, a, i: W.BLUE if m < 3 else GLASS, 22, 9)
    # that is the other doctor, he found it, and he has got a microscope
    PK = "that is the other one and he was right all along"; c = P(420, FY + 10, -640); f = W.unit(P(-0.4, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, GERMS, 1.75, ((0.6, 0.2), (0.7, 0.3)), 0.0, part=PK); hd(c + UP * 343, 49, W.unit(f - UP * 0.3), W.BLUE, DOCTORS, PK); q = c + f * 150; spin(q, [(0, 62), (150, 60), (152, 90)], "and that is the microscope", lambda m, a, i: DOCTORS if i % 3 else W.BLUE, 36, 12); fill(w, q + UP * 168, UP, f, (92, 14, 100), GERMS, "and that is the microscope", 446, 1130); tl = W.unit(UP - f * 0.35); tube(w, [q + UP * 185, q + UP * 185 + tl * 60, q + UP * 185 + tl * 150], [14, 24, 20], GLASS, "and that is the microscope", 7, 34, lambda t, k: W.BLUE if k % 2 else GLASS); tube(w, [q + UP * 178 - f * 40, q + UP * 250 - f * 74, q + UP * 300 - f * 40], [13, 13, 13], DOCTORS, "and that is the microscope", 6, 34, lambda t, k: DOCTORS)
    # those are all the people with their hands over their mouths
    PP = "those are all the people and they have got their hands over their mouths"
    for t in range(2):
        for g in range(11 - t): a = math.radians(4 + 172 * (g + 0.5 * t) / 10); R = 800 + 100 * t; c = P(math.cos(a) * R, FY + 10 + 120 * t, math.sin(a) * R); f = P(-math.cos(a), 0, -math.sin(a)); man(w, c, UP, f, (DOCTORS, GERMS, GLASS)[(g + t) % 3], 1.2, ((0.6, 0.75), (0.6, 0.75)), 0.0, part=PP); hd(c + UP * 235, 34, f, W.BLUE, (GERMS, GLASS)[g % 2], PP)
    # that is the soup and that is the post
    c = P(0, FY + 8, -790); PB = "and that is the soup and it was cold"; spin(c, [(0, 60), (56, 120), (84, 132), (90, 156)], PB, lambda m, a, i: W.BLUE if m == 2 or i % 4 == 0 else DOCTORS, 36, 12); disc(c + UP * 62, UP, 104, GERMS, PB, 36, 12); rod(c + P(40, 66, 0), c + P(150, 230, 20), 17, GLASS, "and that is the spoon and nobody wants to wash it up", 32)
    PE = "and that is how they came"; c = P(200, FY + 20, -800); [fill(w, c + X * (i - 1) * 44 + Z * (j_ - 0.5) * 48, UP, X, (45, 14, 41), W.BLUE if (i, j_) != (2, 1) else GERMS, PE, 446, 1130) for i in range(3) for j_ in range(2)]; tube(w, [c + P(-60, 36, 0), c + P(20, 40, 0), c + P(90, 44, 0)], [17, 17, 17], GLASS, PE, 7, 36, lambda t, k: GLASS)

    floors.lay(w, "bricks", FY - 6, "and that is the hall and it is full", DOCTORS, GERMS)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the old one and he stood up in front of everybody", "and that is his beard", "that is the other one and he was right all along", "and that is the microscope", "and that is the soup and it was cold")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "glass": eye([-60, 160, -1950], [0, 0, 0], 92),
    "doctors": eye([0, -380, -1850], [0, -560, -680], 56),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Flasks", "membrane": "Neurons", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Koala", "Space", 2), ("Uroplatus", "Time", 4), ("Panda", "Mass", 2), ("Ailurus", "Charge", 4), ("YetiCrab", "Charge", 4))]
HIVES = []
