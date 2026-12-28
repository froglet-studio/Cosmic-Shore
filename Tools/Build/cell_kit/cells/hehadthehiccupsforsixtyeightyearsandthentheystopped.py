"""Hold your breath. Drink it from the wrong side. BOO.
"""
import math

import numpy as np

from figures import fill, man, on, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hehadthehiccupsforsixtyeightyearsandthentheystopped"
SEED = 4356
NAME = "He Was Picking Up a Pig and It Started"
DESCRIPTION = "And he was weighing a pig. And it was a very big one and he fell down. And he went hic. And he thought nothing of it. And he had his tea, and he went hic. And it was forty times a minute, and it was all night. And the doctor had a look, and he said that it is one little thing as big as a pin in your head that says, do not do that, and it has got squashed. And they jumped out at him. They all did, for years, people he did not even know, they came out from behind the door. And somebody let a gun off. And he got four thousand letters. And they said sugar and they said stand on your head. And he found out how to breathe in between so that there was not any noise, only his chest went. And he got married! He got married two times, and he had eight children, and he told jokes. And he had to have his dinner put through a machine. And it was twenty in the end and not forty, and that was like a holiday. And it was four hundred and thirty million of them. And then one day in February he was sitting there. And it was quiet. And he looked round to see who it was."
SUBJECT = "Charles Osborne hiccups for 68 years from 1922 to 1990 after lifting a hog, Iowa"
ORIGIN = {
    "maker": "four thousand letters about what to do",
    "today": "a very big pig",
    "needs": "a man who fell down",
}
PIG, HIC, LETTER = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, disc, hd, spin = on(w, "ball", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    def mask(fn, z, part, s=74):
        for i in range(-14, 15):
            for j_ in range(-14, 15):
                x, y = i * s + s / 2 * (j_ % 2), j_ * s * 0.97 + 10; C = fn(x, y)
                if C is not None and 468 < math.hypot(x, y) < 1062 and y > -700: fill(w, P(x, y, z), P(0, 0, -1), UP, (s - 5, 18, s - 7), C, part, 446, 1130)
    # that is the pig and it is her fault, and the core is her nose
    FY = -800; PP = "that is the pig and she was only being weighed"; PE = "and that is her eye"
    def pig(x, y):
        a = abs(x); d = math.hypot(a - 440, y - 430)
        if d < 100: return None
        r = (x / 800) ** 2 + ((y - 20) / 720) ** 2
        return (W.BLUE if 0.36 < r < 0.44 else PIG) if r < 1 else None
    mask(pig, 40, PP)
    for e in (-1, 1):
        ball(P(e * 440, 430, 0), P(74, 74, 60), W.BLUE, PE, 30, 13, None, None); fill(w, P(e * 430, 424, -76), P(0, 0, -1), UP, (36, 14, 44), LETTER, PE, 446, 1130)
        for i in range(4): [fill(w, P(e * (430 + 62 * i + 30 * j_), 700 + 62 * j_ - 20 * i, -20 - 34 * j_), W.unit(P(e * 0.1, 0.3, -1)), UP, (58, 17, 58), W.BLUE if i in (1, 2) and j_ < 2 else PIG, "and that is her ear", 446, 1130) for j_ in range(4 - i) if np.linalg.norm(P(e * (430 + 62 * i + 30 * j_), 700 + 62 * j_ - 20 * i, -20 - 34 * j_)) < 1090]
    # those are the hics and they go up
    PH = "and those are the hics, there are four hundred and thirty million"
    for g in range(9):
        a = math.radians(-14 + 26 * g); q = P(math.cos(a) * 965, math.sin(a) * 940 + 20, -60)
        if q[1] < -500 or abs(abs(q[0]) - 560) < 150 and q[1] > 600: continue
        [fill(w, q + P(math.cos(b), math.sin(b), 0) * 72, P(0, 0, -1), P(math.cos(b), math.sin(b), 0), (26, 15, 62), HIC if m % 2 else W.BLUE, PH, 446, 1130) for m in range(8) for b in [math.tau * m / 8] if np.linalg.norm(q + P(math.cos(b), math.sin(b), 0) * 72) < 1100]; fill(w, q, P(0, 0, -1), UP, (44, 18, 44), HIC, PH, 446, 1130)
    # that is him and he has gone up in the air, and that is somebody behind a door, and that is all the letters
    PM = "that is him and he has just done one"; c = P(-90, FY + 90, -740); f = W.unit(P(0.2, 0, -1)); man(w, c, UP, f, HIC, 1.9, ((1.1, 1.5), (1.1, 1.5)), 0.7, part=PM); hd(c + UP * 372, 55, W.unit(P(0.1, 0.4, -0.9)), W.BLUE, LETTER, PM); disc(c + UP * 474, W.unit(P(0.2, 1, -0.1)), 78, LETTER, "and that is his hat and it went up as well", 38, 12)
    PD = "that is somebody behind the door and she is going to say boo"; c = P(420, FY + 14, -610); [fill(w, c + P(-66 + 66 * i, 40 + 74 * m, 0), W.unit(P(-0.4, 0, -1)), UP, (62, 17, 70), W.BLUE if m in (1, 3) and i == 1 else LETTER, PD, 446, 1130) for i in range(3) for m in range(6)]; hd(c + P(-140, 330, -10), 50, W.unit(P(-0.8, -0.1, -0.5)), W.BLUE, PIG, PD); [ball(c + P(-126, 230 + 70 * m, -34), P(26, 22, 26), W.BLUE, PD, 17, 11, None, None) for m in (0,)]
    PL = "and those are the letters and that one says sugar"; [fill(w, P(-430 + 70 * (g % 4) + 8 * (g // 4), FY + 26 + 24 * (g // 4), -600 + 60 * ((g * 3) % 4) - 60 * (g % 2)), W.unit(P(0.12 * math.sin(g), 1, 0.12 * math.cos(g))), W.unit(P(math.cos(g * 0.5), 0, math.sin(g * 0.5))), (56, 13, 82), W.BLUE if g % 3 == 0 else LETTER, PL, 446, 1130) for g in range(26)]
    PO = "those are his eight children and they are used to it"
    for g in range(8): a = math.radians(6 + 24 * g); o = P(math.cos(a), 0, math.sin(a)); k = 0.7 + 0.06 * g; c = o * 800 + UP * (FY + 14); C = (PIG, HIC, LETTER)[g % 3]; spin(c, [(0, 108 * k), (150 * k, 82 * k), (260 * k, 58 * k), (292 * k, 28)], PO, lambda m, a, i, C=C: W.BLUE if i % 5 == 0 else C, 38, 12); hd(c + UP * (292 * k + 58), 54, -o, W.BLUE, (HIC, LETTER, PIG)[g % 3], PO)

    floors.lay(w, "stones", FY - 6, "and that is the yard and that is where he fell down", LETTER, HIC)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is his hat and it went up as well", "and that is her eye", "and those are the hics, there are four hundred and thirty million", "that is somebody behind the door and she is going to say boo", "that is him and he has just done one")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pig": eye([-60, 160, -1950], [0, 80, 0], 98),
    "hic": eye([0, -330, -1850], [0, -540, -700], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Meander", "membrane": "Signals", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tarsier", "Time", 4), ("Vipera", "Charge", 4), ("Opabinia", "Space", 4), ("Nightjar", "Space", 3), ("Wisp", "Mass", 4))]
HIVES = []
