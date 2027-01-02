"""Four seven three oh six. No! It was a SEVEN on the end!
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import land
import room
import things as T
import world as W

KEY = "theystoodonthebridgeandtheywrotedownthenumbers"
SEED = 4228
NAME = "He Has Seen All of Them Except One and It Goes on Tuesdays"
DESCRIPTION = "There is a bridge and it goes over the railway, and it is raining. And there are eight men on it, and one boy, and one lady called Pat. And they have all got the same coat. And they have got a flask, and an egg sandwich, and a little book, and a pencil on a string. And nothing is coming. And they are looking at where it would come from. And then the rail goes, zing. And everybody stands up. And it comes, WHOOOOSH, and it is gone, and their hats are gone. And they all look down, and they all write down a number. And they draw a line under it with a ruler. And that is it. And it is a very good feeling. And there was a man and he made the first book, he worked for the railway and people kept on writing in, and so he put all the numbers in a book and it was a shilling. And after that there was a boy on the end of every platform. And there is one man, and he has done forty years. And he has got every single one there is. Except there is one. And he has only ever seen where it was. And today he had a sneeze. And when he looked up everybody was writing. And nobody said anything. And Pat said, do you want half of my sandwich."
SUBJECT = "Trainspotting on a railway bridge, Ian Allan ABC locomotive number books 1942, flask and anorak"
ORIGIN = {
    "maker": "one that goes on Tuesdays",
    "today": "an egg sandwich",
    "needs": "half of Pat's sandwich",
}
ENGINE, COATS, BRIDGE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, hd, spin = on(w, "ball", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the train and it is coming, the core is the front of it, and that is the bridge
    FY = -800; PE = "that is the engine and it is coming right at us"
    spin(P(0, 0, 0), [(-60, 520), (-20, 560), (120, 560), (330, 545), (620, 520)], PE, lambda m, a, i: W.BLUE if m in (0, 2) and i % 2 else COATS if m == 1 and i % 5 == 0 else ENGINE, 62, 14, ax=Z)
    for g in range(24): b = math.tau * g / 24; fill(w, P(math.cos(b) * 478, math.sin(b) * 478, -300), -Z, P(-math.sin(b), math.cos(b), 0), (34, 20, 90), COATS if g % 4 else W.BLUE, "and that is the ring round its nose", 446, 1130)
    c = P(0, 620, 60); spin(c, [(-60, 120), (60, 92), (150, 96), (170, 130), (190, 100)], "that is the chimney", lambda m, a, i: W.BLUE if m == 2 else ENGINE, 44, 14); PQ = "and that is the smoke and it is all over everything"
    for g in range(9): x = 70 + 66 * g; q = P(-30 * math.sin(g), 850 - 8 * g * g * 0.6, 60 + x * 0.95); R = 62 + 9 * g; ball(q, P(R, R * 0.8, R), COATS, PQ, 40, 10, lambda v: W.BLUE if v[1] > 0.15 else COATS, None) if np.linalg.norm(q) + R < 1165 else None
    PB = "those are the buffers and that is its number"
    [fill(w, P((i - 6.5) * 74, -505 + 50 * j_, -560), -Z, X, (47, 30, 70), COATS if (i + j_) % 2 else ENGINE, PB, 446, 1130) for i in range(14) for j_ in range(2)]
    for e in (-1, 1): bc = P(e * 370, -480, -590); spin(bc, [(0, 36), (70, 30), (72, 78), (90, 74), (94, 10)], PB, lambda m, a, i: W.BLUE if m > 1 else ENGINE, 32, 12, ax=-Z); spin(P(e * 330, 330, -420), [(0, 46), (56, 58), (60, 20)], "and those are its lamps", lambda m, a, i: W.BLUE if m else COATS, 32, 12, ax=-Z)
    for (n, x) in ((4, -156), (7, -78), (3, 0), (0, 78), (6, 156)):
        SEG = {4: "fgbc", 7: "abc", 3: "abgcd", 0: "abcdef", 6: "acdefg"}[n]; XY = {"a": (0, 46, 1), "b": (25, 23, 0), "c": (25, -23, 0), "d": (0, -46, 1), "e": (-25, -23, 0), "f": (-25, 23, 0), "g": (0, 0, 1)}
        for k in SEG: (dx, dy, h_) = XY[k]; fill(w, P(x + dx, -372 + dy, -610), -Z, X if h_ else UP, (13, 14, 36), BRIDGE, PB, 446, 1130)
    # those are the wheels and the rods and the rails
    PW = "those are the wheels and they are going round and round"
    for e in (-1, 1):
        for (z, R) in ((-360, 105), (-60, 165), (300, 165)):
            q = P(e * 480, FY + 40 + R, z); k = round(math.tau * R / 48); [fill(w, q + (Z * math.cos(b) + UP * math.sin(b)) * R, Z * math.cos(b) + UP * math.sin(b), -Z * math.sin(b) + UP * math.cos(b), (44, 26, math.tau * R / k * 0.92), COATS, PW, 446, 1130) for g in range(k) for b in [math.tau * g / k]]; [fill(w, q + (Z * math.cos(b) + UP * math.sin(b)) * R * r_, X, Z * math.cos(b) + UP * math.sin(b), (16, 16, R * 0.32), W.BLUE, PW, 446, 1130) for g in range(8) for b in [math.tau * g / 8] for r_ in (0.32, 0.68)]
        [fill(w, P(e * 520, FY + 150, -60 + 60 * m), X, Z, (30, 18, 56), W.BLUE, PW, 446, 1130) for m in range(7)]
        [fill(w, P(e * 480, FY + 14, -640 + 66 * m), UP, Z, (26, 28, 62), W.BLUE, "and those are the rails and they go zing", 446, 1130) for m in range(20)]
    [fill(w, P(0, FY - 8, -720 + 88 * m), UP, X, (52, 18, 78 * 13 if False else 88), BRIDGE, "and those are the rails and they go zing", 446, 1130) for m in range(0)]
    for m in range(17): [fill(w, P((i - 5.5) * 100, FY - 6, -720 + 86 * m), UP, X, (50, 18, 94), ENGINE if m % 2 else BRIDGE, "and those are the rails and they go zing", 446, 1130) for i in range(12)]
    # that is the bridge and those are the people who are on it, and that is Pat
    PG = "that is the bridge and it is raining"
    for i in range(25):
        a = math.pi * (i + 0.5) / 25; [fill(w, P(math.cos(a) * 860, -240 + math.sin(a) * 830, -230 + 74 * j_), P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (70, 26, 98), W.BLUE if (i + j_) % 6 == 0 else BRIDGE, PG, 446, 1130) for j_ in range(3)]
    for s_ in (-1, 1): [fill(w, P(s_ * 880, -300 - 62 * m, -230 + 74 * j_), P(s_, 0, 0), UP, (70, 26, 58), W.BLUE if (m + j_) % 5 == 0 else BRIDGE, PG, 446, 1130) for m in range(5) for j_ in range(3)]
    PP = "those are the people on the bridge and they have all got the same coat"
    for g in range(9):
        a = math.radians(158 - 17 * g - (0 if g < 5 else -0)); c = P(math.cos(a) * 885, -240 + math.sin(a) * 855, -170); 
        if abs(c[0]) < 175: continue
        u_ = W.unit(P(math.cos(a) * 0.35, 1, 0)); k_ = 0.95 if g != 7 else 1.1; man(w, c, u_, P(0, 0, -1), BRIDGE if g == 7 else COATS, k_, ((0.8, 0.6), (0.9, 0.5)), 0.0, part=PP); hd(c + u_ * 190 * k_, 29 * k_, W.unit(P(0, -0.3, -1)), W.BLUE, ENGINE, PP); fill(w, c + u_ * 122 - Z * 62, W.unit(P(0, 0.6, -1)), X, (30, 9, 44), W.BLUE, "and those are the little books", 446, 1130)
    # that is the one man, and he had a sneeze
    PM = "that is the man who has seen all of them but one"; c = P(-70, FY + 10, -800); f = W.unit(P(0.2, 0, -1)); man(w, c, UP, f, COATS, 1.45, ((0.7, 1.7), (0.8, 1.6)), 0.0, part=PM); hd(c + UP * 284, 42, f, W.BLUE, ENGINE, PM); fill(w, c + UP * 278 + f * 62, f, X, (58, 9, 66), W.BLUE, PM, 446, 1130)
    PZ = "and that is the sandwich and it has got egg in it"; c = P(150, FY + 40, -790); [fill(w, c + UP * 27 * m + X * 7 * m, UP, X, (92, (20, 13, 20)[m], 108), (W.BLUE, BRIDGE, W.BLUE)[m], PZ, 446, 1130) for m in range(3)]; spin(P(270, FY + 8, -750), [(0, 34), (120, 34), (126, 26), (164, 24)], "and that is the flask", lambda m, a, i: W.BLUE if m > 1 else COATS if i % 2 else BRIDGE, 28, 11)
    for g in range(70): a = g * W.GOLDEN; r = 700 + 330 * ((g * 0.7549) % 1); y = -650 + 1200 * ((g * 0.5698) % 1); q = P(math.cos(a) * r, y, math.sin(a) * r); fill(w, q, Z, W.unit(P(0.15, 1, 0)), (9, 9, 60), W.BLUE, "and that is the rain", 446, 1130) if np.linalg.norm(q) < 1090 and not (math.sin(a) < -0.5 and abs(y) < 420) else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the man who has seen all of them but one", "and that is the sandwich and it has got egg in it", "those are the buffers and that is its number", "those are the people on the bridge and they have all got the same coat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "train": eye([-60, 60, -1950], [0, -20, 0], 92),
    "man": eye([40, -480, -1800], [40, -640, -760], 40),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Lightship", "membrane": "Signals", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Fig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pineapple", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cuttlefish", "Time", 2), ("Chelmon", "Charge", 4), ("Remora", "Space", 4), ("Physalia", "Mass", 4), ("Zalophus", "Time", 2))]
HIVES = []
