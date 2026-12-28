"""Shhh. Put your ear on the horn. Wait for the flash. NOW listen.
"""
import math

import numpy as np

from figures import fill, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "heheardthebellunderthelakefromninemilesaway"
SEED = 4291
NAME = "They Did It at Night So That He Could See the Flash"
DESCRIPTION = "How fast does a noise go under the water? Nobody knew. A fish knows and it does not say. And there was a big lake, and there were two boats, and they were nine miles away from each other, and you could not see. And one boat had got a bell, and it was as big as a pig, and they let it down on a chain until it was right under. And the other boat had got a horn, and it was made of tin and it was longer than a man, and it had got a big wide mouth and they put that in the water. And his friend put his ear on the other end. And it was the middle of the night. And the man with the bell pulled a string, and the hammer hit the bell, and it lit some gun powder as well, on the same string. And it went flash! And his friend had got a stop watch, and he went click. And he waited. And there was nothing, there was only the lake. And it was nine and a half seconds. And then there was a tiny little ding. It was like somebody tapping a knife on a cup in another house. And he went click. And it goes four times as fast as in the air! And he did it all over again the next night because he liked it. And there was a fish under the boat and it was holding its head."
SUBJECT = "Colladon and Sturm 1826, bell struck under Lake Geneva and heard nine miles away through a tin horn, speed of sound in water"
ORIGIN = {
    "maker": "a man with his ear on a horn",
    "today": "ding",
    "needs": "the fish",
}
BELL, HORN, LAKE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, spin = on(w, "ball", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the bell, it is right under the lake, and the core is the bit that goes ding
    FY = -800; PB = "that is the bell and it is as big as a pig"
    prof = [(-560, 800), (-470, 740), (-330, 660), (-60, 580), (240, 520), (430, 430), (540, 270), (590, 110)]
    spin(P(0, 0, 0), prof, PB, lambda m, a, i: None if m < 5 and math.sin(a) < -0.5 else HORN if m in (1,) else W.BLUE if m == 0 and i % 4 == 0 else BELL, 66, 17)
    for m in range(9): q = P(0, 640 + 52 * m, 0); fill(w, q, Z if m % 2 else X, UP, (62, 20, 49), HORN, "and that is the chain", 446, 1130)
    PH = "that is the hammer and it has got a string"; tube(w, [P(-760, 690, -260), P(-700, 420, -330), P(-640, 120, -400), P(-600, -160, -430)], [17, 17, 17, 17], W.BLUE, PH, 6, 60); ball(P(-590, -240, -430), P(78, 64, 78), LAKE, PH, 36, 14, None, None)
    for k_ in range(3): [fill(w, P(math.cos(a) * r, -170 + 40 * k_, math.sin(a) * r), P(math.cos(a), 0, math.sin(a)), UP, (math.tau * r / 44 * 0.6, 14, 24), HORN, "and that is the ding and it is going away under the water", 446, 1130) for r in (900 + 60 * k_,) for i in range(44) for a in [math.tau * i / 44] if math.sin(a) > -0.75]
    # that is the top of the lake and there are two boats
    PW = "that is the top of the lake and it is the middle of the night"
    for r in range(4):
        R = 420 + 104 * r; k = round(math.tau * R / 112)
        for i in range(k): a = math.tau * (i + 0.5 * (r % 2)) / k; q = P(math.cos(a) * R, 800 + 16 * math.sin(3 * a + r), math.sin(a) * R); fill(w, q, W.unit(P(0.14 * math.cos(3 * a), 1, 0)), P(-math.sin(a), 0, math.cos(a)), (74, 12, 92), W.BLUE if (i + r) % 6 == 0 else LAKE, PW, 446, 1130) if (i * 3 + r) % 4 else None
    def boat(c, f, C, part):
        s_ = np.cross(UP, f)
        for i in range(7):
            t = (i - 3) / 3; wd = 92 * math.sqrt(max(0.06, 1 - t * t * 0.92)); q = c + f * t * 200 + UP * 46 * t * t
            [fill(w, q + s_ * e * wd + UP * 22, W.unit(s_ * e - UP * 0.4), f, (62, 14, 58), W.BLUE if i in (0, 6) else C, part, 446, 1130) for e in (-1, 1)]; fill(w, q - UP * 22, -UP, f, (wd * 1.5, 14, 58), C, part, 446, 1130)
    b1, b2 = P(-420, 880, -260), P(430, 880, -330); boat(b1, W.unit(P(1, 0, -0.4)), BELL, "that is the boat with the string"); boat(b2, W.unit(P(1, 0, 0.3)), HORN, "that is the boat with the horn")
    # that is the horn, and that is his friend and he is listening
    PT_ = "that is the horn and it is longer than a man"; tube(w, [P(560, 940, -380), P(690, 700, -430), P(730, 380, -450), P(700, 60, -430), P(610, -180, -390)], [26, 34, 48, 70, 110], HORN, PT_, 11, 58, bands=lambda t, i: W.BLUE if int(t * 14) % 5 == 0 else HORN); spin(P(610, -180, -390), [(0, 110), (70, 160), (130, 250)], PT_, lambda m, a, i: W.BLUE if i % 5 == 0 else HORN, 52, 14, ax=P(-0.72, -0.55, -0.1), sx=Z)
    # that is the bottom of the lake, and those are the fish and that one is holding its head
    def fish(c, f, k, C, part, mark=None):
        s_ = np.cross(UP, f); f = W.unit(f); ball(c, P(74 * abs(f[0]) + 30, 48, 74 * abs(f[2]) + 30) * k, C, part, 30 * k, 12, lambda v: W.BLUE if v[1] < -0.55 else C, None); [fill(w, c - f * (112 + 30 * m) * k + UP * e * (16 + 20 * m) * k, s_, W.unit(-f + UP * e * 0.8), (24 * k, 12, 46 * k), mark or C, part, 446, 1130) for e in (-1, 1) for m in range(2)]; [ball(c + f * 50 * k + s_ * e * 42 * k + UP * 16 * k, P(13, 13, 13) * k, W.BLUE, part, 12, 11, None, None) for e in (-1, 1)]
    fish(P(-170, -600, -800), P(0.9, 0, -0.45), 1.7, LAKE, "that is the fish and it is holding its head", BELL); [tube(w, [P(-170, -600, -800) + P(66, -30, e * 60 - 40), P(-170, -600, -800) + P(150, 30, e * 80 - 60), P(-170, -600, -800) + P(120, 92, e * 40 - 50)], [15, 15, 13], BELL, "that is the fish and it is holding its head", 6, 36) for e in (-1, 1)]
    for g in range(9): a = math.radians(-20 + 27 * g); fish(P(math.cos(a) * 850, -560 + 70 * (g % 4), math.sin(a) * 850), P(-math.sin(a), 0, math.cos(a)), 1.2, (BELL, HORN, LAKE)[g % 3], "and those are the other ones and they knew already", (HORN, LAKE, BELL)[g % 3])
    for g in range(11): a = g * 2.399 + 0.5; r = 330 + 440 * (g * 0.7549 % 1); c = P(math.cos(a) * r, FY + 30, math.sin(a) * r); ball(c, P(74, 48, 62) * (0.8 + 0.5 * (g * 0.5698 % 1)), (LAKE, BELL)[g % 2], "and those are stones", 40, 13, lambda v, g=g: W.BLUE if v[1] > 0.8 else (LAKE, BELL)[g % 2], None)

    floors.lay(w, "ripples", FY - 6, "and that is the bottom and it is all mud", LAKE, HORN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the hammer and it has got a string", "that is the horn and it is longer than a man", "that is the boat with the string", "that is the boat with the horn", "that is the fish and it is holding its head")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bell": eye([-60, 160, -1950], [0, 40, 0], 98),
    "fish": eye([0, -330, -1850], [-100, -580, -800], 54),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Bells", "membrane": "Buoys", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Salamander", "Charge", 4), ("Waterscorpion", "Space", 4), ("Firefish", "Mass", 4), ("Cyanea", "Time", 4), ("TreeFrog", "Mass", 4))]
HIVES = []
