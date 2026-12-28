"""Take your shoes off. Get down. Put this on your ears.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "heputanearinthepondandtheplantsweretalking"
SEED = 4345
NAME = "It Was Not Quiet in There, It Was Never Quiet in There"
DESCRIPTION = "And a pond does not say anything. And everybody knows that, and you go there if you have got a headache. And a man had got a microphone that can swim. And he let it down on a string. And he put his headphones on. And he fell over backwards! Because it was like a kitchen. There was somebody frying something. And there was a clock, and there was a very small motorbike. And there was somebody with a comb. And the fizzing was the weeds, and it is when the sun is on them and they let the bubbles go, tick, tick, tick, and every plant has got its own tick. And the motorbike was a beetle as big as a full stop, and he does it by rubbing his bottom half, and that is true, and he is the loudest anybody there is for how big he is. And when a cloud went over they all slowed down. And at night it was the bugs and in the day it was the plants, and they took it in turns. And there is one by the bus stop with a trolley in it. And he did that one as well. And it was singing round the trolley."
SUBJECT = "Underwater sound of ponds, plants ticking with bubbles in sunlight and the water boatman, hydrophone recordings"
ORIGIN = {
    "maker": "a man who fell over backwards",
    "today": "a microphone that can swim",
    "needs": "a beetle as big as a full stop",
}
WEED, BUG, WATER = W.TEAMS


def build(w):
    ball, rod, rows, hd, spin = on(w, "ball", "rod", "rows", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the microphone that can swim, and the core is what it is listening to, and that is the top of the water
    FY = -800; PC = "that is the string and he is holding the other end"; PW = "and that is the top of the water"; PP = "those are the weeds and they are ticking"; PB = "and those are the bubbles and that is the tick"
    tube(w, [P(0, 480, 0), P(20, 640, 0), P(-20, 820, 0), P(0, 1040, 0)], [34, 20, 20, 20], BUG, PC, 7, 52)
    for i in range(-12, 13):
        for k in range(-3, 4): x, z = i * 76, k * 78; y = 760 + 26 * math.sin(i * 0.8 + k); fill(w, P(x, y, z), W.unit(P(-0.2 * math.cos(i * 0.8 + k), 1, 0)), X, (73, 15, 72), W.BLUE if (i + 2 * k) % 5 == 0 else WATER, PW, 446, 1130) if math.hypot(x, z) > 110 and np.linalg.norm(P(x, y, z)) < 1080 else None
    for e in (-1, 1):
        for g in range(5):
            x0 = e * (520 + 92 * g); z0 = 60 * math.sin(g * 2.3); pts = [P(x0 + 46 * math.sin(t * 5 + g * 1.4), -700 + 1180 * t * (1 - 0.1 * (g % 2)), z0) for t in np.linspace(0.05, 1, 9)]; pts = [p for p in pts if 490 < np.linalg.norm(p) < 1070]
            if len(pts) < 3: continue
            tube(w, pts, [19] * len(pts), WEED, PP, 5, 60)
            for m, p in enumerate(pts): [fill(w, p + P(h * 60, 34, 0), W.unit(P(-h * 0.5, 0.8, -0.5)), W.unit(P(h, 0.6, 0)), (38, 12, 84), W.BLUE if (m + g) % 4 == 0 else WEED, PP, 446, 1130) for h in (-1, 1) if 470 < np.linalg.norm(p + P(h * 60, 34, 0)) < 1080]
    for g in range(16): a = g * 2.4; x = (490 + 420 * (g * 0.7549 % 1)) * (1 if g % 2 else -1); y = -300 + 900 * (g * 0.5698 % 1); r = 25 + 14 * (g % 3); ball(P(x, y, -190), P(r, r, r), W.BLUE if g % 3 == 0 else WATER, PB, 17, 11, None, None) if np.linalg.norm(P(x, y, -190)) < 1050 else None
    # that is the beetle and he is the loudest there is, and that is him with his headphones on, and that is the trolley
    PK = "that is the beetle and he is the motorbike"; c = P(-180, FY + 130, -700); f = W.unit(P(0.8, 0.1, -0.5)); s_ = W.unit(np.cross(UP, f)); rows(c, P(96, 170, 74), 38, 14, PK, lambda q, r, i: W.BLUE if r == 3 else BUG, lambda q: True, f, s_); [ball(c + f * 150 + s_ * e * 54 + UP * 20, P(30, 30, 30), W.BLUE, PK, 20, 12, None, None) for e in (-1, 1)]; [tube(w, [c + s_ * e * 90, c + s_ * e * 190 + UP * 30 - f * 20, c + s_ * e * 290 - f * 90], [18, 16, 26], BUG, "and those are his oars", 6, 44) for e in (-1, 1)]
    PM = "that is the man and he has fallen over backwards"; c = P(230, FY + 60, -560); f = W.unit(P(0.75, 0.1, 0.1)); man(w, c, f, UP, WATER, 1.7, ((1.2, 0.2), (0.4, 1.0)), 0.6, part=PM); hd(c + f * 330 + UP * 10, 52, W.unit(P(-0.2, 0.9, -0.4)), W.BLUE, BUG, PM)
    PT_ = "and that is the trolley and it is singing"; c = P(-560, FY + 60, -360); [rod(c + P(-110 + 44 * i, 0, z), c + P(-110 + 44 * i, 150, z), 13, BUG if i % 2 else W.BLUE, PT_, 50) for i in range(6) for z in (-70, 70)]; [rod(c + P(-120, 150 - 74 * m, z), c + P(120, 150 - 74 * m, z), 14, BUG, PT_, 60) for m in range(3) for z in (-84, 84)]
    PO = "and those are the rushes round the edge"
    for g in range(20): a = math.radians(0 + 9.4 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * (770 + 70 * (g % 2)) + UP * (FY + 14); H = 250 + 60 * (g % 3); rod(c, c + UP * H, 15, WEED, PO, 56); spin(c + UP * H, [(0, 18), (20, 34), (110, 34), (130, 14)], PO, lambda m, a, i: W.BLUE if i == 0 else BUG, 30, 12)

    floors.lay(w, "ripples", FY - 6, "and that is the mud", BUG, WATER)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are the bubbles and that is the tick", "that is the beetle and he is the motorbike", "and those are his oars", "that is the string and he is holding the other end", "that is the man and he has fallen over backwards")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pond": eye([-60, 160, -1950], [0, 80, 0], 98),
    "beetle": eye([0, -330, -1850], [-20, -600, -680], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Microscope", "membrane": "Neurons", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Time", 5), ("PeacockSpider", "Charge", 4), ("Lemur", "Mass", 3), ("Colinus", "Mass", 4), ("Otter", "Mass", 2))]
HIVES = []
