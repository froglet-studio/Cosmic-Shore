"""Sssh. It is nearly six. They have all got to come out of there.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hebuiltatowerforthebatsandtheywouldnotmovein"
SEED = 4360
NAME = "He Had Done the Shelves and He Had Put Ham in It"
DESCRIPTION = "And there were so many mosquitoes that everybody had a fever. And there was a doctor, and he thought, what eats a mosquito. And he thought, he needs a house. And so he got some boxes and he put them up and nobody came. And so he built a tower. And it was thirty foot high and it was on legs, and it had a roof like a church. And he did all little shelves inside for them to hang on. And he did them a slide so that he could get the poo out, because you can sell it. And he wrapped up some guano in cloth so it smelled like home, and he hung up some ham. And he waited. And there was not one bat! There were some sparrows. And he had spent all his money on it. And so he went and he lived in a cave with them for a bit to see what they like. And he found out that it was the smell and it was the wood and it was where it was. And he built another one by the lake. And they came. And there were two hundred and fifty thousand of them! And every night they came out, and it took two hours, and it was like smoke, and people brought their chairs. And the fever went. And there was a brass band, and he tried that as well, to get them out of the old place. And they did not like brass."
SUBJECT = "Charles Campbell bat tower, San Antonio 1911 to 1918, a roost for a quarter of a million bats to eat mosquitoes at Mitchell Lake"
ORIGIN = {
    "maker": "a doctor who had spent all of his money",
    "today": "a bit of ham and a brass band",
    "needs": "a quarter of a million people coming out for their tea",
}
TOWER, BAT, MEN = W.TEAMS


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the tower and it is nearly six o'clock, and the core is them and they are all coming out of there
    FY = -800; PT0 = "that is the tower and it is thirty foot high"; PL = "and those are its legs"; PR = "and that is the roof and it is like a church"; PB = "those are the bats and they are going out"
    for j_ in range(-9, 11):
        y = 60 + 70 * j_; hw = 640 - 0.24 * y if y > -560 else 0
        if hw <= 0: continue
        for i in range(-10, 11):
            x = i * 70 + 35 * (j_ % 2)
            if abs(x) < hw and 474 < math.hypot(x, y) < 1060: fill(w, P(x, y, 40), W.unit(P(0, -0.55, -1)), X, (62, 18, 66), W.BLUE if j_ % 5 == 0 else TOWER, PT0, 446, 1130)
    for e in (-1, 1): [fill(w, P(e * (60 + 62 * m), 1010 - 38 * m, 0), W.unit(P(e * 0.55, 1, 0)), Z, (72, 20, 150), MEN if m % 3 else W.BLUE, PR, 446, 1130) for m in range(9) if math.hypot(60 + 62 * m, 1010 - 38 * m) < 1085]; rod(P(e * 700, -560, 60), P(e * 760, -720, 60), 46, TOWER, PL, 60, 6)
    def bat(c, u_, k, C, Q): u_ = W.unit(u_); n = P(0, 0, -1); s_ = np.cross(n, u_); fill(w, c, n, u_, (26 * k, 20, 56 * k), W.BLUE, Q, 446, 1130); [fill(w, c + (s_ * e * (42 + 48 * m) + u_ * (14 - 26 * m)) * k, W.unit(n + s_ * e * 0.3), W.unit(s_ * e + u_ * (0.5 - 0.9 * m)), ((46 - 12 * m) * k, 11, 52 * k), C, Q, 446, 1130) for e in (-1, 1) for m in range(2)]
    for g in range(46):
        t = g / 45; a = math.radians(-20 + 610 * t); r = 520 + 520 * t; q = P(math.cos(a) * r, math.sin(a) * r * 0.94 + 40, -170 - 260 * t + 60 * math.sin(g * 1.9))
        if q[1] > -520 and 540 < np.linalg.norm(q) < 1040: bat(q, P(-math.sin(a), math.cos(a), 0), 1.0 + 0.4 * (g % 3 == 0), BAT, PB)
    # that is the doctor and that is the ham, and that is the brass band and they do not like brass
    PM = "that is the doctor and he went and lived in a cave"; c = P(-290, FY + 14, -710); f = W.unit(P(0.5, 0.7, 0.5)); man(w, c, UP, W.unit(P(0.5, 0, 0.5)), MEN, 1.9, ((0.3, 0.5), (0.9, 1.4)), 0.0, part=PM); hd(c + UP * 372, 54, f, W.BLUE, TOWER, PM); q = c + P(170, 170, -50); PH = "and that is the ham"; ball(q, P(56, 72, 46), BAT, PH, 28, 13, None, None); rod(q + UP * 70, q + UP * 130, 16, W.BLUE, PH, 34)
    for Q, x, z, C in (("and that is the brass band", 110, -780, BAT), ("and that is the one with the big one", 370, -650, TOWER)): c = P(x, FY + 14, z); f = W.unit(P(-0.3, 0.1, -0.9)); spin(c, [(0, 112), (160, 84), (260, 60), (290, 28)], Q, lambda m, a, i, C=C: W.BLUE if i % 5 == 0 else C, 40, 12); hd(c + UP * 346, 52, f, W.BLUE, MEN, Q); h = c + P(-20, 250, -130); spin(h, [(-10, 24), (30, 30), (74, 84)], Q, lambda m, a, i: W.BLUE if m == 1 and i % 2 else MEN, 28, 12, ax=W.unit(P(-0.4, 0.5, -0.8)), sx=X)
    PO = "and those are the people and they have brought their chairs"
    for g in range(9): a = math.radians(0 + 22.5 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); c = o * 800 + UP * (FY + 14); C = (MEN, BAT, TOWER)[g % 3]; fill(w, c + UP * 90, UP, s_, (100, 14, 120), TOWER, PO, 446, 1130); fill(w, c + UP * 170 + o * 60, o, UP, (110, 14, 140), W.BLUE, PO, 446, 1130); spin(c + UP * 104, [(0, 66), (100, 60), (160, 28)], PO, lambda m, a, i, C=C: C, 36, 12); hd(c + UP * 320, 52, W.unit(-o + UP * 0.6), W.BLUE, C, PO); [rod(c + s_ * e * 50, c + s_ * e * 50 + UP * 78, 14, TOWER, PO, 36) for e in (-1, 1)]

    floors.lay(w, "ripples", FY - 6, "and that is the edge of the lake", BAT, MEN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the ham", "and that is the brass band", "and that is the one with the big one", "that is the doctor and he went and lived in a cave", "those are the bats and they are going out")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tower": eye([-60, 160, -1950], [0, 100, 0], 98),
    "ham": eye([0, -330, -1850], [0, -560, -700], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Druse", "membrane": "Tracery", "cytoplasm": ("Spore", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cooksonia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Paddlefish", "Space", 4), ("Heron", "Time", 4), ("Platypus", "Mass", 1), ("Sunbittern", "Mass", 4), ("Manis", "Space", 4))]
HIVES = []
