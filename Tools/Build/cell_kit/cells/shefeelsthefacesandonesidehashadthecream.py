"""Left side is Tuesday. Right side is nothing at all.
"""
import math

import numpy as np

from figures import fill, man, on, sit, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "shefeelsthefacesandonesidehashadthecream"
SEED = 4189
NAME = "She Has Got Her Eyes Shut and She Says Seven and a Half"
DESCRIPTION = "There is a lady and her job is faces. She does not paint them. She feels them. And you sit in a chair and you shut your eyes, and she shuts hers as well, and she puts her fingers on your cheek and she goes, mmm. And she writes down a number. Because one half of your face has had the cream, and the other half has not, and you are not allowed to tell her, and she can always tell. And she has got the cleverest fingers. And it took her a year to learn, and there was a person who said, how smooth is this, and it was an egg, and how smooth is this, and it was a cat's tongue. And she is not allowed to do the washing up. And she wears gloves when it is not even cold. And there are twelve people in a row and they are all shiny on one side. And there was a man who had a beard on the wrong side. And when she gets home, her husband says, how was work, and she does not say anything, she just touches his face, and she says, four."
SUBJECT = "Sensory scientist who feels faces for a living, half face test of cream, trained fingertips"
ORIGIN = {
    "maker": "the nose, she has not done that yet",
    "today": "mmm, four, mmm, nine, hold still please",
    "needs": "a softer egg",
}
PLAIN, HANDS, CREAM = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    hd = on(w, "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the face, the core is the nose, that is the side that has had the cream and that is the side that has not, it has got bumps
    FY = -800; PA = "that is the side with the cream"; PB = "and that is the side with nothing and it is bumpy"
    for (i, v) in enumerate(W.fibonacci(1150)):
        q = P(0, 60, 80) + v * P(660, 830, 640); m = math.hypot(q[0], q[1])
        if v[2] < 0 and m < 430: continue
        if v[2] < 0 and (((abs(q[0]) - 330) / 150) ** 2 + ((q[1] - 420) / 70) ** 2 < 1 or (q[0] / 260) ** 2 + ((q[1] + 470) / 80) ** 2 < 1): continue
        if not 520 < np.linalg.norm(q) < 1085 or v[2] > 0.75: continue
        nx = W.unit(v / P(660, 830, 640)); left = q[0] < 0
        if left: fill(w, q, nx, W.unit(np.cross(nx, P(0.1, 0.2, 1))), (72, 13, 72), W.BLUE if i % 11 == 0 else CREAM, PA, 446, 1130)
        else: b = 0.5 * P(math.sin(2.1 * i), math.sin(3.3 * i), 0.4 * math.sin(5.1 * i)); n2 = W.unit(nx + b); fill(w, q + nx * 16 * (i % 3), n2, W.tangent_pair(n2)[0], (58, 26, 58), W.BLUE if i % 9 == 0 else PLAIN, PB, 446, 1130)
    for e in (-1, 1): [fill(w, P(e * 330 + 34 * 1.0 * (g - 4) * 1.0, 420 - 44 * math.cos((g - 4) / 3.2) + 30, -505 + 0.0 * g), W.unit(P(0.2 * e, 0.3, -1)), W.unit(P(1, 0.25 * (g - 4) * 0.8, 0)), (22, 18, 32), W.BLUE, "and those are the eyes and they are shut", 446, 1130) for g in range(9)]; [fill(w, P(e * 330 + 40 * (g - 2), 330 - 8 * abs(g - 2) + 16, -545), W.unit(P(0.3 * (g - 2), -0.6, -1)), UP, (12, 12, 44), HANDS, "and those are the eyes and they are shut", 446, 1130) for g in range(5)]
    [fill(w, P(44 * (g - 5), -470 - 34 * e - 20 * math.cos((g - 5) / 3.2) * e, -480 + 1.6 * (g - 5) ** 2), W.unit(P(0, -0.3 * e, -1)), X, (34, 24, 41), HANDS if e < 0 else W.BLUE, "and that is the mouth and it is not allowed to say", 446, 1130) for g in range(11) for e in (-1, 1)]
    # those are her fingers and they are very clever, that is her, those are the twelve people and they are shiny on one side
    PF = "those are her fingers and they are the cleverest ones"
    for e in (-1, 1):
        for g in range(4):
            y = 190 - 125 * g; pts = [P(e * 950, y * 1.25 - 40, -120), P(e * 860, y * 1.15, -330), P(e * 700, y + 20, -520), P(e * 500, y, -610), P(e * 350, y - 10, -620)]; pts = pts[(1 if abs(y) > 200 else 0):]; tube(w, pts, [58, 56, 52, 47, 40][-len(pts):], HANDS, PF, 8, 58, lambda t, k: W.BLUE if t > 0.9 else HANDS, th=14)
    PH = "that is her and she has got her eyes shut as well"; c = P(-90, FY + 10, -790); f = P(1, 0, -0.2) / np.linalg.norm(P(1, 0, -0.2)); man(w, c, UP, f, HANDS, 1.6, ((0.9, 1.7), (0.9, 1.7)), 0.0, part=PH); hd(c + UP * 313, 46, f, W.BLUE, PLAIN, PH, True); c = P(90, FY + 10, -770); sit(w, c + UP * 90, -f, CREAM, 1.6, ((0.4, 0.4), (0.4, 0.4)), PH); hd(c + UP * 286, 44, -f, W.BLUE, PLAIN, PH, False); fill(w, c + UP * 34, UP, X, (84, 60, 84), PLAIN, PH, 446, 1130)

    for i in range(20):
        a = math.radians(-32 + (212 - (-32)) * i / max(1, 20 - 1)); c = P(math.cos(a) * 690, FY + 10, math.sin(a) * 690); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (CREAM, PLAIN)[i % len((CREAM, PLAIN))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.45, ((0.2, 0.3), (0.2, 0.3)), 0.15, part="and those are the other ones and they are shiny on one side"); hd(c + UP * 1.45 * 196, 27 * 1.45, W.unit(f + UP * 0.3), W.BLUE, (CREAM, PLAIN)[(i + 1) % len((CREAM, PLAIN))], "and those are the other ones and they are shiny on one side", i % 3 == 0)

    floors.lay(w, "rug", FY - 6, "that is the floor of the laboratory", HANDS, CREAM)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are her fingers and they are the cleverest ones", "that is her and she has got her eyes shut as well", "and those are the eyes and they are shut", "and that is the mouth and it is not allowed to say")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-60, 160, -1950], [0, 60, 0], 92),
    "her": eye([20, -400, -1980], [0, -620, -750], 36),
    "over": eye([-700, 1050, -1650], [0, 60, 0], 74),
}
PARTS = {"nucleus": "Molecule", "membrane": "Knotwork", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pteridophora", "Space", 4), ("WaterStrider", "Space", 5), ("Gharial", "Charge", 2), ("Gerris", "Mass", 4), ("Cygnus", "Time", 4))]
HIVES = []
