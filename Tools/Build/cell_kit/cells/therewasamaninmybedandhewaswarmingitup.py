"""There is a man in my bed. It is all right, he is included.
"""
import math

import numpy as np

from figures import fill, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "therewasamaninmybedandhewaswarmingitup"
SEED = 4188
NAME = "He Has Got a Fluffy Suit On and He Gets Out When It Is Hot"
DESCRIPTION = "It is a hotel, and it is snowing, and the bed is freezing, and you ring up, and a person comes. And he has got a big white fluffy suit on, all in one, with a hood and feet. And he says good evening. And he gets in your bed. And he lies there with his arms by his sides and he looks at the ceiling, and he has got a thermometer. And it is five minutes. And you have to stand there. And you do not know what to say. And you say, have you come far. And he says, room twelve. And when it is twenty degrees he gets out, and he says, sleep well, and it is lovely, it is all warm in the shape of a man. And then he goes next door. And a doctor said it was good for you, and people wrote about it in all the newspapers. And it was only for one winter. And there is a whole row of them in the corridor, and they are all white and fluffy, and they are waiting to be rung. And one of them has gone to sleep. And that is a very warm bed and nobody has got it."
SUBJECT = "Human bed warmers, London hotel in January 2010, staff in fleece sleeper suits"
ORIGIN = {
    "maker": "his face, he is looking at the ceiling",
    "today": "ding, good evening, creak, hmm, twenty",
    "needs": "another one for the cat",
}
BED, FLUFF, LAMP = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball = on(w, "ball")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the man, he is all fluffy, the core is his face, that is his hood, those are his arms and he is keeping them by his sides
    FY = -800; PF = "that is the man and he is all fluffy"
    def fl(q, nx, i, C=None, s=74):
        if not 512 < np.linalg.norm(q) < 1090: return
        n2 = W.unit(nx + 0.35 * P(math.sin(2.3 * i), math.sin(3.1 * i + 1), math.sin(4.7 * i))); fill(w, q, n2, W.tangent_pair(n2)[0], (s, 17, s * 0.8), W.BLUE if i % 13 == 0 else (C if C is not None else FLUFF), PF, 446, 1130)
    for (i, v) in enumerate(W.fibonacci(560)):
        if v[2] < -0.42 and v[1] < 0.72 and v[1] > -0.8: continue
        fl(P(0, 20, 60) + v * P(640, 680, 640), v, i)
    for i in range(34):
        a = math.tau * i / 34; o = P(math.cos(a), math.sin(a), 0); [fill(w, P(0, 20, -300 - 34 * g) + o * (600 - 16 * g), W.unit(o - Z * 0.7), W.unit(np.cross(o, Z)), (52, 26, 98), W.BLUE if g else LAMP, "and that is his hood", 446, 1130) for g in (0, 1)]
    for r in range(4):
        for i in range(30):
            a = math.tau * (i + 0.5 * (r % 2)) / 30; R = 470 + 20 * r; fl(P(math.cos(a) * R, -580 - 62 * r, 60 + math.sin(a) * R * 0.8), P(math.cos(a), 0, math.sin(a)), i + 31 * r, None, 80)
    for e in (-1, 1): tube(w, [P(e * 560, -420, -60), P(e * 690, -540, -160), P(e * 700, -680, -260)], [96, 100, 84], FLUFF, "and those are his arms and he is keeping them in", 9, 72, lambda t, k: W.BLUE if k == 2 else FLUFF, th=16)
    # that is the end of the bed, it is brass, that is the thermometer, those are the other ones and they are waiting to be rung
    PB = "that is the end of the bed and it is a fancy one"
    for i in range(15):
        x = (i - 7) * 118; hgt = 640 + 190 * math.cos(x / 560.0); pts = [P(x, y, 700 - 0.00022 * x * x) for y in range(-520, int(hgt), 84)]; [fill(w, p, Z, UP, (40, 40, 78), W.BLUE if g % 5 == 0 else BED, PB, 446, 1130) for (g, p) in enumerate(pts) if np.linalg.norm(p) < 1085]
    [fill(w, P(x, 660 + 190 * math.cos(x / 560.0), 690 - 0.00022 * x * x), Z, W.unit(P(1, -0.34 * math.sin(x / 560.0), 0)), (74, 62, 92), BED, PB, 446, 1130) for x in range(-700, 701, 100) if np.linalg.norm(P(x, 660 + 190 * math.cos(x / 560.0), 690 - 0.00022 * x * x)) < 1085]
    PT5 = "that is the thermometer and it says twenty"; tube(w, [P(560, -330 + 70 * g, -590 + 20 * g) for g in range(9)], [40] * 9, BED, PT5, 7, 66, lambda t, k: W.BLUE if k > 5 else LAMP, th=13); ball(P(560, -420, -600), P(74, 74, 74), LAMP, PT5, 32, 14, None, None)
    PW = "those are the other ones and they are waiting to be rung"
    for i in range(9):
        x = (i - 4) * 142; c = P(x, FY + 10, -770 + 0.0007 * x * x); f = P(0, 0, -1); C = (LAMP, BED)[i % 2]
        for g in range(3): ball(c + UP * (62 + 74 * g), P(66 - 8 * g, 56, 58 - 6 * g), C, PW, 34, 15, None, None)
        h = c + UP * 278; ball(h, P(50, 50, 46), C, PW, 25, 14, None, (lambda q: q[2] > -0.45)); ball(h - Z * 6, P(31, 31, 31), W.BLUE, PW, 17, 11, None, None)

    floors.lay(w, "rug", FY - 6, "that is the carpet in the corridor", BED, LAMP)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are the other ones and they are waiting to be rung", "that is the thermometer and it says twenty")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "fluffy": eye([-60, 160, -1950], [0, 20, 0], 92),
    "row": eye([-60, -330, -1950], [0, -640, -760], 50),
    "side": eye([-1550, 420, -1100], [0, 0, 0], 80),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Gaslights", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PaperLantern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "GlacierMouse", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owl", "Space", 2), ("Chauliodus", "Time", 4), ("Deinopis", "Charge", 4), ("Duskbat", "Mass", 4), ("Acherontia", "Time", 4))]
HIVES = []
