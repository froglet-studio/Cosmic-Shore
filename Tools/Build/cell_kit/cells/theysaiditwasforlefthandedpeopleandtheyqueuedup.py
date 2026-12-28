"""Is that a left one or a right one? It drips on the other side.
"""
import math

import numpy as np

from figures import fill, man, on, ring, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theysaiditwasforlefthandedpeopleandtheyqueuedup"
SEED = 4206
NAME = "It Was the First of April and Nobody Looked at the Date"
DESCRIPTION = "It was in the newspaper, on a whole page, and it had a picture. And it said, we have got a new burger and it is for left handed people. And it is the same meat, and the same tomato, and the same lettuce, and it is all the same. But we have turned it round. We have turned it half way round. And now all the drips come out on the right. And people read it. And they said, at last. And they got in the car. And thousands of them came, and they stood in the queue and they held their left hand up. And the lady at the till said, one left. And there were other people, and they were cross, and they said, can I have a right one, please, I do not want a left one by mistake. And nobody at the back knew what to do so they shouted, one right, and it was the same tray. And there was a man, and he turned his round. And he sat and looked at it. And he turned it round again. And the next day it was in the paper, and it said, sorry, it was a joke, look at the date. And there was still a queue. And there is a man who says it was better."
SUBJECT = "The left-handed burger advertisement, April Fool of 1998, condiments turned 180 degrees"
ORIGIN = {
    "maker": "the tomato, it is the left one",
    "today": "one left, one right, drip, same tray",
    "needs": "a serviette",
}
MEAT, BREAD, LETTUCE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    hd = on(w, "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the burger, it has been turned round, the core is the tomato, that is the bun, that is the drippy bit and it is on the right
    FY = -800; PB = "that is the burger and it is for left handed people"
    for (i, v) in enumerate(W.fibonacci(1000)):
        if v[1] < 0.03: continue
        q = P(0, 330, 0) + v * P(790, 540, 790)
        if 520 < np.linalg.norm(q) < 1080: seed = (i * 11) % 17 == 0 and v[1] > 0.3; fill(w, q, W.unit(v / P(790, 540, 790)), W.unit(np.cross(v, P(0.3, 0.1, 1))), (72, 18, 72), W.BLUE if seed else BREAD, PB, 446, 1130)
    def ring(y, R, C, part, wob, k_, hh, th, wb=0.0):
        n = int(math.tau * R / 80)
        for i in range(n):
            a = math.tau * i / n; RR = R + wob * math.sin(k_ * a + y); q = P(math.cos(a) * RR, y + wb * math.sin(k_ * a), math.sin(a) * RR)
            if 505 < np.linalg.norm(q) < 1080: fill(w, q, W.unit(P(math.cos(a), 0.35 * math.cos(k_ * a) * (wb > 0), math.sin(a))), W.unit(P(-math.sin(a), 0, math.cos(a))), (hh, th, math.tau * R / n * 0.92), W.BLUE if i % 9 == 0 else C, part, 446, 1130)
    PL = "that is the lettuce and it is a left one"
    for (y, R) in ((285, 800), (232, 830)): ring(y, R, LETTUCE, PL, 46, 17, 62, 16, 26)
    for y in (-270, -350, -430): ring(y, 770 - 0.00 * y, MEAT, "and that is the meat and it is the same meat", 10, 23, 74, 34)
    for y in (-180,): ring(y, 800, LETTUCE, PL, 40, 13, 60, 16, 24)
    for y in (-520, -596, -668): ring(y, 800 + 0.6 * (y + 520), BREAD, PB, 0, 1, 70, 24)
    for i in range(17): a = math.radians(-52 + 104 * i / 16) ; L = int(2 + 3 * abs(math.sin(2.4 * i))); [fill(w, P(math.cos(a) * 850, 180 - 72 * g, math.sin(a) * 850), P(math.cos(a), 0, math.sin(a)), UP, (54 - 7 * g, 24, 67), W.BLUE if g == L - 1 else MEAT, "that is the drippy bit and it is on the right", 446, 1130) for g in range(L)]
    # those are the arrows and they go half way round, that is the lady at the till, and those are the people with their left hand up
    PR = "those are the arrows and they go half way round"
    for (a0, sg) in ((0.15, 1), (math.pi + 0.15, 1)): [fill(w, P(math.cos(a) * 1000, 40, math.sin(a) * 1000), UP, P(-math.sin(a), 0, math.cos(a)), (60 if g < 13 else 150 - 48 * (g - 13), 20, 76), W.BLUE if g % 4 == 0 else LETTUCE, PR, 446, 1130) for g in range(16) for a in [a0 + 0.082 * g] if not (math.sin(a) < -0.45)]
    PT5 = "that is the lady at the till and she says one left"; c = P(40, FY + 10, -690); f = P(0, 0, -1); man(w, c, UP, f, BREAD, 1.8, ((0.8, 1.1), (0.3, 2.5)), 0.0, part=PT5); hd(c + UP * 352, 50, f, W.BLUE, MEAT, PT5, True); [fill(w, c + P((g - 2) * 84, 46 + 80 * r, -120), Z, UP, (79, 30, 75), W.BLUE if (g + r) % 3 == 0 else MEAT if r else LETTUCE, PT5, 446, 1130) for g in range(5) for r in range(2)]; [fill(w, c + P(-110 + 0 * g, 180 + 22 * g, -120), UP, X, (74 - 8 * (g == 1), 20, 74), BREAD if g != 1 else LETTUCE, PT5, 446, 1130) for g in range(3)]

    for i in range(15):
        a = math.radians(196 + (344 - (196)) * i / max(1, 15 - 1)); c = P(math.cos(a) * 780, FY + 10, math.sin(a) * 780); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (LETTUCE, MEAT, BREAD)[i % len((LETTUCE, MEAT, BREAD))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.5, ((0.2, 2.8), (0.2, 0.3)), 0.15, part="those are the people and they have got their left hand up"); hd(c + UP * 1.5 * 196, 27 * 1.5, W.unit(f + UP * 0.3), W.BLUE, (LETTUCE, MEAT, BREAD)[(i + 1) % len((LETTUCE, MEAT, BREAD))], "those are the people and they have got their left hand up", i % 3 == 0)

    floors.lay(w, "lattice", FY - 6, "that is the floor and it is a bit sticky", LETTUCE, MEAT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the lady at the till and she says one left", "those are the people and they have got their left hand up", "that is the drippy bit and it is on the right")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "burger": eye([-60, 160, -1950], [0, 40, 0], 92),
    "till": eye([0, -340, -1980], [0, -600, -760], 50),
    "over": eye([1150, 1000, -1250], [0, 0, 0], 78),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Signals", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "NestFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Heliconia", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Latimeria", "Mass", 4), ("Hylobates", "Space", 4), ("Phyllosoma", "Charge", 4), ("Apteryx", "Time", 4), ("Hornet", "Mass", 4))]
HIVES = []
