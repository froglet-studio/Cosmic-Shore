"""Wait three minutes. No peeking. That is one minute.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hemadenoodlesinashedforayearanditwasthetempura"
SEED = 4185
NAME = "He Threw Them in the Hot Fat and Then They Had Holes In"
DESCRIPTION = "It is a shed, and it is in his garden, and he has been in it for a year, and he only sleeps for four hours. And he wants to make noodles that you can keep in the cupboard and then you put the hot water on. And they went to glue. And they went to string. And one lot went to a brick. And there was a long line of people in the cold, waiting for one bowl, and he had seen that, and he kept thinking about it. And then his wife was making the tea and she put the prawns in the hot fat, and it went fsssss, and all the water jumped out and it left little holes. And he said, OH. And he ran in the garden. And that was it, it was the holes. And after that he put it in a cup, and it does not touch the bottom, it is stuck in the middle, he thought of that lying in bed. And they had one in space. And he had it for his lunch nearly every day and he was ninety-six. And there is a museum, and there is a tunnel, and it is all the packets there ever were."
SUBJECT = "Invention of instant noodles in a garden shed 1958, flash frying, the cup, the tunnel of packets in Ikeda"
ORIGIN = {
    "maker": "the egg, it is dried but it does not know",
    "today": "fsssss, slurp, wait, wait, now",
    "needs": "a very big fork",
}
CUP, STEAM, NOODLE = W.TEAMS


def build(w):
    hd = on(w, "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the cup, that is the noodle and it does not touch the bottom, the core is the egg, and that is the fork
    FY = -800; PC = "that is the cup and he thought of it lying in bed"
    for r in range(11):
        y = -470 + 86 * r; R = 520 + 22 * r; n = int(math.tau * R / 92)
        for i in range(n):
            a = math.tau * (i + 0.5 * (r % 2)) / n; q = P(math.cos(a) * R, y, math.sin(a) * R)
            if (math.sin(a) < -0.55 and -330 < y < 320) or np.linalg.norm(q) < 512: continue
            fill(w, q, W.unit(P(math.cos(a), -0.25, math.sin(a))), W.unit(P(-math.sin(a), 0, math.cos(a))), (80, 15, math.tau * R / n * 0.92), W.BLUE if r in (0, 10) else STEAM if r in (3, 7) or (4 <= r <= 6 and i % 4 < 2) else CUP, PC, 446, 1130)
    PN = "that is the noodle and it does not touch the bottom"
    for j in range(13):
        a0 = math.tau * j / 13 + 0.2; pts = []
        for g in range(13):
            t = g / 12; R = 640 - 60 * t if t < 0.35 else 619 - 560 * (t - 0.35) / 0.65 * 1.0; R = max(90 + 30 * (j % 3), R); a = a0 + 0.35 * math.sin(5 * t * math.pi + j); pts.append(P(math.cos(a) * R, 470 + 560 * t, math.sin(a) * R))
        pts = [p for p in pts if 560 < np.linalg.norm(p) < 1070]; tube(w, pts, [27] * len(pts), NOODLE, PN, 4, 44, lambda t, k: W.BLUE if k % 7 == 0 else NOODLE, th=12)
    for j in range(5):
        a0 = j * 1.257; pts = [P(math.cos(a0 + 0.17 * g) * (560 + 30 * math.sin(2.1 * g + j)), 430 + 40 * math.sin(1.7 * g + 2 * j), math.sin(a0 + 0.17 * g) * (560 + 30 * math.sin(2.1 * g + j))) for g in range(9)]; tube(w, pts, [30] * 9, NOODLE, PN, 4, 46, lambda t, k: NOODLE, th=12)
    # that is the shed, that is him, that is her and she is doing the prawns, and those are the people in the cold
    PH = "that is him and he has only had four hours"; c = P(-230, FY + 10, -690); f = P(1, 0, -0.35) / np.linalg.norm(P(1, 0, -0.35)); man(w, c, UP, f, CUP, 1.8, ((0.6, 2.4), (0.6, 2.4)), 0.2, part=PH); hd(c + UP * 352, 50, f, W.BLUE, STEAM, PH, False)
    PW = "that is her and that is the prawns and they went fsssss"; c = P(250, FY + 10, -690); f = P(-1, 0, 0); man(w, c, UP, f, STEAM, 1.7, ((0.9, 1.1), (0.9, 1.1)), 0.0, part=PW); hd(c + UP * 333, 48, f, W.BLUE, CUP, PW, True); q = P(60, FY + 130, -700); [fill(w, q + P(math.cos(b), 0, math.sin(b)) * 86, W.unit(P(math.cos(b), -0.4, math.sin(b))), UP, (62, 12, 62), CUP, PW, 446, 1130) for n in range(9) for b in [math.tau * n / 9]]; [fill(w, q + P(60 * math.cos(2.4 * n), 40 + 24 * n, 45 * math.sin(2.4 * n)), W.unit(P(math.cos(n), 0.6, math.sin(n))), W.unit(P(-math.sin(n), 0.3, math.cos(n))), (30, 26, 50), NOODLE if n % 3 else W.BLUE, PW, 446, 1130) for n in range(9)]; fill(w, P(60, FY + 48, -700), UP, X, (130, 76, 130), STEAM, PW, 446, 1130)

    for i in range(18):
        a = math.radians(-30 + (210 - (-30)) * i / max(1, 18 - 1)); c = P(math.cos(a) * 720, FY + 10, math.sin(a) * 720); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (STEAM, CUP)[i % len((STEAM, CUP))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.35, ((0.7, 1.2), (0.7, 1.2)), 0.15, part="and those are the people and it is very cold and it is one bowl"); hd(c + UP * 1.35 * 196, 27 * 1.35, W.unit(f + UP * 0.3), W.BLUE, (STEAM, CUP)[(i + 1) % len((STEAM, CUP))], "and those are the people and it is very cold and it is one bowl", i % 3 == 0)

    floors.lay(w, "planks", FY - 6, "that is the shed floor", STEAM, CUP)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is him and he has only had four hours", "that is her and that is the prawns and they went fsssss")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cup": eye([-60, 160, -1950], [0, 60, 0], 92),
    "prawns": eye([20, -380, -1950], [20, -620, -690], 40),
    "over": eye([-1300, 900, -1250], [0, 160, 0], 76),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Telegraph", "cytoplasm": ("Ash", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Upupa", "Mass", 4), ("Deathstalker", "Time", 4), ("DesertLocust", "Space", 4), ("Heloderma", "Charge", 4), ("Vinegaroon", "Space", 4))]
HIVES = []
