"""Do not blink. Do NOT blink. Did you blink?
"""
import math

import numpy as np

from figures import fill, man, on, sit, UP, X, Z
import land
import room
import things as T
import world as W

KEY = "thelastbitofthesunisgreenanditisonlyonesecond"
SEED = 4243
NAME = "They Came Every Night With a Flask and He Always Sneezed"
DESCRIPTION = "The sun is going down and it is in the sea, and it is like a biscuit. And there is only half of it. And there are two people on a bench and they have been coming for eleven years. And somebody told them that there is a green bit. And it is the very last bit, and it is as small as a sequin, and it goes, green, and it is gone. And you must not blink. And it is because the air is a sort of a window and it is bent, and the red has gone home already, and then the yellow goes, and the blue got lost on the way. And so green has to turn out the light. And there is a story and it says that if you see it then you will always know what is in somebody's heart. And she has seen it. She saw it on the Thursday. And he had sneezed. And he said, did you see it. And she said, no, dear, it was cloudy. And so they came back. And there is a boat and it is going across at just the wrong time. And there is a gull. And there is a man selling ice creams and he has seen it nine times and he is not bothered. And there is a flask, and it has got two cups. And here it comes, it is nearly, it is nearly. And she is not looking at the sun at all. She is looking at him. And his whole face has gone green."
SUBJECT = "Green flash at sunset, atmospheric refraction, Jules Verne The Green Ray, couple on a bench by the sea"
ORIGIN = {
    "maker": "somebody who said there is a green bit",
    "today": "did you see it",
    "needs": "one night with no sneezing",
}
EVENING, GREEN, SAND = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the sun, it is going down in slices, and the very last bit is green
    SY = -200; PS = "that is the sun and it is going down in slices"
    for m in range(6):
        y = -120 + 104 * m; r = math.sqrt(max(0, 560 ** 2 - y * y)) + (26 if m % 2 else 0)
        if m > 4: continue
        k = round(math.tau * r / 64); [fill(w, P(math.cos(a) * r, y, math.sin(a) * r), P(math.cos(a), 0.4, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (30, 20, math.tau * r / k * 0.94), W.BLUE if i % 9 == 0 else SAND if m % 2 else EVENING, PS, 446, 1130) for i in range(k) for a in [math.tau * i / k]]
    PG = "that is the last bit and it is green"; ball(P(0, 545, 0), P(330, 74, 330), GREEN, PG, 50, 16, None, None)
    # that is the sky and it is going home already
    PR = "and that is the red and it is going home already"
    for g in range(15):
        a = math.radians(6 + 168 * g / 14); o = P(math.cos(a), math.sin(a), 0); C = EVENING if g % 2 else SAND
        for m in range(7): r = 640 + 66 * m; fill(w, o * r + Z * 210, Z, o, ((0.115 if g % 2 else 0.085) * r, 14, 62), W.BLUE if m == 6 or (m == 2 and g % 2 == 0) else C, PR, 446, 1130)
    # that is the sea
    PW = "that is the sea"
    for t in range(9):
        r = 500 + 66 * t; k = round(math.tau * r / 70)
        for i in range(k):
            a = math.tau * (i + 0.5 * (t % 2)) / k; x, z = math.cos(a) * r, math.sin(a) * r
            if z < -660: continue
            path = abs(x) < 90 and z < 0; fill(w, P(x, SY + 24 * math.sin(3.2 * a + t * 1.4), z), W.unit(P(0.25 * math.cos(3.2 * a + t * 1.4), 1, 0.12)), P(-math.sin(a), 0, math.cos(a)), (58, 15, math.tau * r / k * 0.95), SAND if path and t % 2 == 0 else W.BLUE if (i + t) % 4 == 0 else GREEN if (i // 3 + t) % 2 else EVENING, PW, 446, 1130)
    # that is the beach and it goes down to the water
    PB = "and that is the beach"; by = -470
    for i in range(27):
        for j_ in range(7): x = (i - 13) * 66; z = -640 - 66 * j_; fill(w, P(x, by + 34 - 15 * j_ + 10 * math.sin(i * 0.7 + j_), z), W.unit(P(0, 1, -0.2)), X, (62, 15, 62), W.BLUE if (i * 5 + j_ * 3) % 13 == 0 else EVENING if (i * 3 + j_ * 7) % 10 == 0 else SAND, PB, 446, 1130)
    for i in range(27): [fill(w, P((i - 13) * 66, by + 70 + 58 * m, -632), Z, UP, (62, 16, 54), W.BLUE if m == 3 else GREEN if m > 1 else SAND, "and that is the edge of the sea", 446, 1130) for m in range(4) if abs(i - 13) > 5]
    # those are the two of them, they have been coming for eleven years, she is not looking at the sun at all
    PN = "that is the bench"; c = P(330, by + 10, -760); f = W.unit(P(-1, 0, 0.12)); s_ = np.cross(UP, f)
    for m in range(4): fill(w, c + UP * 92 + s_ * (m - 1.5) * 74, UP, s_, (76, 20, 70), EVENING, PN, 446, 1130); [fill(w, c - f * 52 + UP * (130 + 52 * j_) + s_ * (m - 1.5) * 74, f, s_, (40, 18, 70), EVENING, PN, 446, 1130) for j_ in range(3)]
    [rod(c + s_ * e * 118 + f * x + UP * 6, c + s_ * e * 118 + f * x + UP * 78, 24, W.BLUE, PN, 38) for e in (-1, 1) for x in (-34, 34)]
    PM = "that is him and his whole face has gone green"; q = c + UP * 106 - s_ * 72 + f * 10; sit(w, q, f, SAND, 1.45, ((0.7, 0.3), (0.6, 0.2)), PM, False); h = q + UP * 184 + f * 10; ball(h, P(52, 54, 52), GREEN, PM, 24, 14, None, None); [fill(w, h + f * 50 + s_ * e * 20 + UP * 10, f, UP, (13, 18, 17), W.BLUE, PM, 446, 1130) for e in (-1, 1)]; spin(h + UP * 38, [(0, 76), (3, 46), (34, 42), (36, 8)], PM, lambda m, a, i: EVENING, 28, 12)
    PH = "that is her and she is looking at him"; q = c + UP * 106 + s_ * 72 + f * 10; sit(w, q, f, EVENING, 1.4, ((0.5, 0.3), (0.5, 0.2)), PH, False); hd(q + UP * 178 + f * 6, 50, W.unit(-s_ - Z * 0.4 + f * 0.3), W.BLUE, SAND, PH, 0.9)
    PF = "and that is the flask and it has got two cups"; spin(c + f * 130 + UP * 8, [(0, 36), (110, 36), (124, 22), (150, 26)], PF, lambda m, a, i: W.BLUE if m == 2 else GREEN, 28, 12); [spin(c + f * (190 + 60 * e) + Z * -50 + UP * 8, [(0, 20), (40, 28)], PF, lambda m, a, i: SAND, 20, 10) for e in (0, 1)]
    # that is the man with the ice creams and he is not bothered, that is his cart
    PI = "that is the man with the ice creams and he has seen it nine times"; c = P(-420, by + 6, -740); f = W.unit(P(0.35, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, GREEN, 1.6, ((0.8, 0.8), (0.3, 0.2)), 0.0, part=PI); hd(c + UP * 314, 46, f, W.BLUE, SAND, PI); spin(c + UP * 346, [(0, 50), (30, 56), (34, 10)], PI, lambda m, a, i: W.BLUE, 28, 12)
    q = c - s_ * 60 + f * 112 + UP * 262; spin(q, [(-60, 5), (0, 30)], "and that is one with a flake in", lambda m, a, i: SAND, 22, 11); ball(q + UP * 26, P(38, 34, 38), EVENING, "and that is one with a flake in", 22, 12, None, None)
    PK = "and that is his cart"; c2 = P(-650, by + 40, -600); [fill(w, c2 + X * (i - 1.5) * 52 + UP * (28 + 50 * j_), Z, X, (47, 100, 49), W.BLUE if (i + j_) % 2 else GREEN, PK, 446, 1130) for i in range(4) for j_ in range(3)]; rod(c2 + UP * 160, c2 + UP * 340, 16, W.BLUE, PK, 40); spin(c2 + UP * 330, [(0, 170), (50, 100), (76, 12)], PK, lambda m, a, i: SAND if int(a / math.tau * 10) % 2 else EVENING, 44, 12)
    # that is the boat and it is just the wrong time, and that is the gull
    PO = "that is the boat and it is going across at just the wrong time"; c = P(-610, SY + 40, -330); d = W.unit(P(0.85, 0, -0.5)); s_ = np.cross(UP, d)
    for i in range(6): t = (i - 2.5) / 3; [fill(w, c + d * (i - 2.5) * 52 + s_ * e * 46 * (1 - t * t) ** 0.5 + UP * (8 + 16 * t * t), W.unit(s_ * e + d * t * 0.6 - UP * 0.4), d, (62, 15, 52), GREEN if e > 0 else SAND, PO, 446, 1130) for e in (-1, 1)]
    rod(c + UP * 20, c + UP * 360, 16, W.BLUE, PO, 44); [fill(w, c + d * ((0.5 * (6 - j_)) * 40 * (i + 0.5) / 2 + 14) + UP * (80 + 46 * j_), s_, UP, ((6 - j_) * 11, 12, 43), W.BLUE if j_ % 3 == 2 else EVENING, PO, 446, 1130) for j_ in range(6) for i in range(2)]
    for (x, y, z, k) in ((420, 330, -520, 1.5), (-420, 480, -520, 1.1), (620, 130, -480, 1.0)):
        c = P(x, y, z); ball(c, P(24, 20, 40) * k, W.BLUE, "and that is the gull", 22, 12, None, None); [fill(w, c + X * e * (40 + 44 * m) * k + UP * (12 + 22 * m - 22 * m * m * 0.6) * k, W.unit(UP - X * e * (0.4 - 0.7 * m)), X, (34 * k, 12, 46 * k), GREEN if m == 2 else W.BLUE, "and that is the gull", 446, 1130) for e in (-1, 1) for m in range(3)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the last bit and it is green", "that is him and his whole face has gone green", "that is her and she is looking at him", "that is the bench", "that is the man with the ice creams and he has seen it nine times")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sun": eye([-60, 160, -1950], [0, 100, 0], 92),
    "two": eye([200, -180, -1850], [250, -270, -760], 46),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Lightship", "membrane": "Buoys", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Acacia", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Seal", "Mass", 2), ("AntLion", "Time", 4), ("Basilisk", "Charge", 4), ("Ceratotherium", "Space", 2), ("Fregata", "Time", 4))]
HIVES = []
