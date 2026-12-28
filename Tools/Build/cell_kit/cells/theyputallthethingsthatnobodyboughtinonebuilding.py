"""It seemed like a good idea, and it was a Tuesday.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyputallthethingsthatnobodyboughtinonebuilding"
SEED = 4186
NAME = "There Is a Lasagne in Here and It Is From the Toothpaste"
DESCRIPTION = "It is a museum, and everything in it went wrong. And there is a pen, and it is only for ladies, and it is exactly the same as a pen. And there is a fizzy drink that is coffee as well. And there is a mask with electricity in it and you put it on to be pretty and it gives you a buzz in the face. And there is a bicycle and it is plastic, and when you leaned on it, it leaned as well. And there is a lasagne, and it is from the people who make the toothpaste, and nobody wanted to know what it tasted of. And there is a phone that is a games thing, and you had to hold it on its side and it looked like you were talking to a taco. And the man says it is good. He says you have to do nine bad ones to do one good one, and nobody tells you about the nine. And there is a wall and you can write yours on a bit of paper and stick it up. And there are a lot of papers. And when they made the sign for the museum, they spelled it wrong. And they left it."
SUBJECT = "Museum of Failure, Helsingborg, flops of big companies, plastic bicycle, the wall of confessions"
ORIGIN = {
    "maker": "the secret ingredient, it is mint",
    "today": "squelch, oh dear, beep, wobble, next",
    "needs": "your one, on a bit of paper",
}
SAUCE, PASTA, MINT = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, hd = on(w, "ball", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the lasagne, it is from the toothpaste people, that is the pasta, that is the red bit, that is the mint, and the core is in it
    FY = -800; PG = "that is the lasagne and nobody asked for it"
    for r in range(11):
        y = -450 + 82 * r; C = (PASTA, SAUCE, MINT)[r % 3]; H = 600 + (24 if r % 3 == 0 else -18 if r % 3 == 1 else 0)
        for side in range(4):
            o = (P(0, 0, -1), P(1, 0, 0), P(0, 0, 1), P(-1, 0, 0))[side]; t = np.cross(UP, o)
            for i in range(14):
                u = (i - 6.5) * 88; wv = 14 * math.sin(0.9 * i + r + side) if r % 3 == 0 else 0; q = o * H + t * u + UP * (y + wv)
                if (side == 0 and abs(u) < 380 and abs(y) < 350) or not 512 < np.linalg.norm(q) < 1090: continue
                fill(w, q, o, t, (74 if r % 3 else 60, 20 + 6 * (r % 3 == 0), 84), W.BLUE if (i * 3 + r) % 11 == 0 else C, PG, 446, 1130)
    for i in range(15):
        for j_ in range(15):
            x, z = (i - 7) * 86, (j_ - 7) * 86; y = 450 + 26 * math.sin(0.02 * x) * math.cos(0.017 * z); q = P(x, y, z)
            if 530 < np.linalg.norm(q) < 1080 or abs(x) + abs(z) < 420 and y > 470: fill(w, P(x, y + 20, z), W.unit(P(-0.5 * math.cos(0.02 * x), 1, 0.4 * math.sin(0.017 * z))), Z, (82, 17, 82), W.BLUE if (5 * i + 3 * j_) % 17 == 0 else PASTA if (i * j_ + i) % 3 else SAUCE, PG, 446, 1130)
    # that is the tube, and that is the squeezy bit going round
    PT5 = "that is the tube and somebody is still squeezing it"; tube(w, [P(560, 900, 60), P(470, 830, 40), P(380, 760, 20), P(300, 700, 10)], [44, 108, 96, 40], SAUCE, PT5, 9, 78, lambda t, k: W.BLUE if k == 0 else SAUCE, th=14)
    tube(w, [P(math.cos(0.45 * g) * (250 - 6 * g), 560 + 9 * g, math.sin(0.45 * g) * (250 - 6 * g)) for g in range(26)], [36] * 26, MINT, "and that is the stripy bit and it is on the top", 5, 50, lambda t, k: W.BLUE if k % 3 == 0 else MINT, th=12)
    # those are the plinths, that is the plastic bicycle and it is leaning, that is the buzzy mask, that is the pen for ladies
    PP = "those are the other ones and they are on a stand"
    for i in range(11):
        a = math.radians(-58 + 296 * i / 10); b0 = P(math.cos(a), 0, math.sin(a)); s_ = P(-math.sin(a), 0, math.cos(a)); c = b0 * 740 + UP * (FY + 8); [fill(w, c + UP * (30 + 62 * g), b0, UP, (110 - 26 * g, 100 - 26 * g, 56), W.BLUE if g == 1 else MINT if i % 2 else SAUCE, PP, 446, 1130) for g in range(2)]; h = c + UP * 190
        if i % 4 == 0: [fill(w, h + s_ * e * 74 + (s_ * math.cos(b) + UP * math.sin(b)) * 52, s_ * math.cos(b) + UP * math.sin(b), UP * math.cos(b) - s_ * math.sin(b), (16, 13, 38), PASTA, PP, 446, 1130) for e in (-1, 1) for n in range(8) for b in [math.tau * n / 8]]; [fill(w, h + s_ * (-40 + 40 * g) + UP * (56 + 16 * (g % 2)), b0, W.unit(s_ + UP * (0.8 - 0.8 * g)), (15, 15, 62), W.BLUE, PP, 446, 1130) for g in range(3)]
        elif i % 4 == 1: ball(h + UP * 30, P(66, 82, 60), PASTA, PP, 26, 13, None, None); [fill(w, h + UP * 46 - b0 * 74 + s_ * e * 24, -b0, UP, (26, 14, 18), W.BLUE, PP, 446, 1130) for e in (-1, 1)]; [fill(w, h + UP * (124 + 26 * g) + s_ * (g % 2) * 18, b0, W.unit(UP + s_ * (0.8 if g % 2 else -0.8)), (13, 13, 32), MINT, PP, 446, 1130) for g in range(3)]
        elif i % 4 == 2: [fill(w, h + UP * (-34 + 52 * g) + s_ * (12 * g - 20), b0, W.unit(UP + s_ * 0.23), (32 - 22 * (g == 0), 32 - 22 * (g == 0), 48), W.BLUE if g == 3 else SAUCE if i % 2 == 0 and MINT is None else PASTA, PP, 446, 1130) for g in range(5)]
        else: [fill(w, h + UP * (-18 + 58 * g), b0, UP, (92 - 12 * abs(g - 1), 60, 54), W.BLUE if g == 2 else PASTA, PP, 446, 1130) for g in range(3)]
    PM = "that is the man and he says it is good"; c = P(-120, FY + 10, -780); f = P(0, 0, -1); man(w, c, UP, f, SAUCE, 1.7, ((0.3, 2.6), (0.3, 2.6)), 0.0, part=PM); hd(c + UP * 333, 47, f, W.BLUE, PASTA, PM, False)
    PQ = "and that is the wall and you can stick yours on it"; [fill(w, P(120 + 84 * g, FY + 60 + 84 * r, -740 + 0.22 * (84 * g) ** 1.25), W.unit(P(0.25, 0, -1)), W.unit(P(0.1 * math.sin(3 * g + r), 1, 0)), (62, 13, 64), W.BLUE if (g + r) % 3 == 0 else (MINT, PASTA, SAUCE)[(2 * g + r) % 3], PQ, 446, 1130) for g in range(5) for r in range(4)]

    floors.lay(w, "herringbone", FY - 6, "that is the floor and it is not flat, that was one as well", MINT, PASTA)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the man and he says it is good", "that is the tube and somebody is still squeezing it", "and that is the stripy bit and it is on the top")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "lasagne": eye([-60, 160, -1950], [0, 40, 0], 92),
    "wall": eye([80, -380, -1950], [60, -620, -720], 42),
    "over": eye([1300, 850, -1250], [0, 120, 0], 78),
}
PARTS = {"nucleus": "Flasks", "membrane": "Festmasks", "cytoplasm": ("Cog", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swan", "Mass", 3), ("Egret", "Time", 4), ("WaterBug", "Charge", 4), ("Pike", "Space", 2), ("Manatee", "Charge", 2))]
HIVES = []
