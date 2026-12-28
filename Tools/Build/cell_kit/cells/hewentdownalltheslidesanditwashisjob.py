"""Not enough splash. Again. No, I have to. It is my job.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hewentdownalltheslidesanditwashisjob"
SEED = 4190
NAME = "He Has Got a Clipboard and His Trunks On and He Is Working"
DESCRIPTION = "He has got a job and it is going down the slides. And he goes to a hotel in the sun, and he has got a clipboard in a plastic bag, and he puts his trunks on, and he goes to the top, and he looks very serious, and he goes WAAAAH. And then he writes it down. And he puts how big was the splash, and was it fast, and did your bottom go squeak. And there is a pink one that goes round and round, and a black one with no lights in, and one that goes straight down and you leave your tummy behind. And he did it in lots of countries and he went as far as from here to the shop a hundred times, but down. And there were two thousand people who wanted to have a go at being him. And he has to do it when he has got a cold. And he has to do it when it is raining, but that does not matter. And his mummy says, when are you going to get a proper job. And he says, I have got a meeting. And it is with the big one."
SUBJECT = "Water slide tester, job with a holiday company, splash and speed on a clipboard"
ORIGIN = {
    "maker": "the big splash, that is an eight",
    "today": "WAAAAAAH, SPLOSH, scribble, again",
    "needs": "a dry towel",
}
WATER, FAST, SLIDE = W.TEAMS


def build(w):
    ball, hd = on(w, "ball", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the twisty one, it goes round and round, the core is the splash, that is the black one and it goes straight down
    FY = -800; PS = "that is the twisty one and it goes on for ages"; path = []
    for g in range(141):
        t = g / 140; a = -math.pi / 2 + math.tau * 2.55 * t; tn = 2.55 * t; y = 860 - 380 * tn if tn < 1 else 480 - 940 * (tn - 1) if tn < 2 else -460 - 330 * (tn - 2); R = min(740 - 130 * (tn > 2) * (tn - 2) * 1.8, math.sqrt(max(1, 1010 ** 2 - y * y))); path.append(P(math.cos(a) * R, y, math.sin(a) * R))
    for g in range(1, 140):
        p = path[g]; d = W.unit(path[g + 1] - path[g - 1]); o = W.unit(P(p[0], 0, p[2])); o = W.unit(o - d * np.dot(o, d)); u = np.cross(d, o); u = u if u[1] > 0 else -u; L = np.linalg.norm(path[g + 1] - path[g - 1]) / 2
        for n in range(7):
            b = math.pi * (n / 6) ; q = p + (o * math.cos(b) - u * math.sin(b)) * 92 + u * 30; fill(w, q, W.unit(o * math.cos(b) - u * math.sin(b)), d, (44, 15, L * 0.93), W.BLUE if n in (0, 6) else WATER if n == 3 and g % 2 else SLIDE, PS, 446, 1130)
    PK = "and that is the black one and you leave your tummy at the top"; pts = [P(-500, 830, 300), P(-560, 620, 260), P(-660, 330, 220), P(-790, 20, 200), P(-890, -270, 160), P(-900, -470, 80), P(-820, -600, -60)]
    pts = [p * min(1, 1010 / np.linalg.norm(p)) for p in pts]; tube(w, pts, [82] * 7, FAST, PK, 9, 80, lambda t, k: W.BLUE if k % 5 == 0 else FAST, th=16)
    # that is him, he is going WAAAH, those are the ones who wanted to have a go, and that is the pool and it is all splashy
    for (i, j) in enumerate((63, 76, 88, 100)):
        p = path[j]; d = W.unit(path[j + 1] - path[j - 1]); C = (FAST, WATER, FAST, WATER)[i]; PM = "that is him and he is working" if i == 0 else "and those are the ones who wanted to have a go"; man(w, p - d * 40 + UP * 34, d * 0.35 + UP * 0.94, d, C, 1.25, ((0.4, 2.5), (0.4, 2.5)), 0.0, part=PM); ball(p + UP * 285 + d * 50, P(36, 38, 36), W.BLUE, PM, 19, 12, None, None)
    PP = "and that is the splash and it goes in the book"
    for i in range(44):
        a = i * W.GOLDEN; R = 470 + 380 * ((i * 0.7549) % 1); h = 260 * ((i * 0.5698) % 1) ** 2; q = P(math.cos(a) * R, FY + 60 + h, math.sin(a) * R); [fill(w, q + UP * (34 * n), W.unit(P(math.cos(a), 0.3, math.sin(a))), W.unit(P(math.cos(a) * 0.4, 1, math.sin(a) * 0.4)), (34 - 9 * n, 30 - 8 * n, 32), W.BLUE if n == 2 else WATER, PP, 446, 1130) for n in range(3)]
    PM = "that is him and he is working"; c = P(-160, FY + 14, -760); f = W.unit(P(0.4, 0, -1)); man(w, c, UP, f, FAST, 1.8, ((0.9, 1.4), (0.7, 1.6)), 0.0, part=PM); hd(c + UP * 352, 50, f, W.BLUE, SLIDE, PM, False); s_ = np.cross(UP, f); [fill(w, c + f * 118 + UP * (218 + 40 * g) + s_ * e * 27, W.unit(-f + UP * 0.6), s_, (38, 12, 50), W.BLUE if (g + e) % 4 else SLIDE, PM, 446, 1130) for g in (0, 1) for e in (-1, 1)]

    floors.lay(w, "sunflower", FY - 6, "that is the pool", WATER, FAST)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is him and he is working", "and those are the ones who wanted to have a go")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "slides": eye([-60, 160, -1950], [0, 20, 0], 92),
    "him": eye([-60, -400, -1980], [-130, -600, -740], 38),
    "side": eye([-1550, 520, -1050], [0, 40, 0], 80),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Buoys", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "QuiverTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.32},
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tadpole", "Mass", 4), ("Phoenicopterus", "Space", 4), ("Otter", "Mass", 2), ("WaterBug", "Charge", 4), ("Symphysodon", "Time", 4))]
HIVES = []
