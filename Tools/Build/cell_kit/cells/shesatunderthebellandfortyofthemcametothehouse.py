"""Shut the window. No, open it. Oh. Oh my goodness.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "shesatunderthebellandfortyofthemcametothehouse"
SEED = 4321
NAME = "She Had Only Come Out That Morning"
DESCRIPTION = "And he had a brown one, and she came out of her cocoon on his table at breakfast, all wet. And he put a wire bell over her so that the cat did not. And he went to bed. And at nine o'clock his little boy was running up and down in his night shirt, shouting, come quick, the birds are in. And they went with a candle. And it was moths! And they were as big as your hand, and they had eyes on, and they were round and round the ceiling and they put the candle out. And there was some in the kitchen. And there was one on the maid. And there were forty. And every one of them was a gentleman and he had come to see her. And some of them had come for miles, through the olive trees in a thunder storm. And she had not said a word. She just sat there. And they came the next night and they came the night after. And he put moth balls all round her and he put paraffin. And they still came. And he put her under glass, and nobody came at all. And they all went to where she was sitting yesterday, and they kissed the sand."
SUBJECT = "Jean Henri Fabre and the great peacock moth evening, forty males come to one female under a wire gauze bell, pheromones"
ORIGIN = {
    "maker": "forty gentlemen",
    "today": "one night and the next night",
    "needs": "a brown one who had only come out that morning",
}
MOTH, EYE, WIRE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is one of them and he has come through a thunder storm, and the core is his coat
    FY = -800; PM = "that is one of the gentlemen and he is as big as your hand"; PE = "and those are the eyes that he has got on"
    for e in (-1, 1):
        for i in range(12):
            for j_ in range(-8, 13):
                x, y = 40 + i * 78 + 39 * (j_ % 2), j_ * 74 + 10
                top = 330 + 0.62 * x if x < 760 else 800 - 2.2 * (x - 760); bot = 120 - 0.02 * x + 0.0009 * (x - 500) ** 2 if x > 560 else 60
                up = bot < y < top; low = y <= 60 and (x - 380) ** 2 / 400 ** 2 + (y + 210) ** 2 / 380 ** 2 < 1
                if not (up or low) or math.hypot(x, y) < 448 or math.hypot(x, y) > 1075: continue
                ex, ey, er = (560, 420, 128) if up else (470, -250, 122); d = math.hypot(x - ex, y - ey)
                C = W.BLUE if d < 48 else EYE if d < er else W.BLUE if up and y > top - 70 else EYE if low and (x - 380) ** 2 / 400 ** 2 + (y + 210) ** 2 / 380 ** 2 > 0.78 else MOTH
                fill(w, P(e * x, y, 60 + 0.12 * x), W.unit(P(-e * 0.14, 0, -1)), UP, (73, 18, 69), C, PE if d < er else PM, 446, 1130)
        tube(w, [P(e * 70, 470, 10), P(e * 160, 620, -40), P(e * 300, 720, -90)], [20, 18, 14], EYE, "and those are his feathers and he can smell her with them", 6, 40); [fill(w, P(e * (120 + 40 * m), 560 + 46 * m, -40 - 14 * m) + P(e * n * 36, -n * 30, 0), P(0, 0, -1), W.unit(P(e, -0.9, 0)), (13, 12, 58), W.BLUE, "and those are his feathers and he can smell her with them", 446, 1130) for m in range(5) for n in (-1, 1)]
    # that is the wire bell and that is her under it, and she has not said a word
    PB = "that is the wire bell and it is because of the cat"; c = P(30, FY + 14, -720)
    for h in range(6):
        t = h / 5; r = 150 * math.cos(t * 1.3) + 6; y = 60 + 210 * math.sin(t * 1.4); k = max(4, round(math.tau * r / 50)); [fill(w, c + P(math.cos(a) * r, y, math.sin(a) * r), P(math.cos(a), 0.5 * t, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (13, 12, math.tau * r / k * 0.86), WIRE, PB, 446, 1130) for i in range(k) for a in [math.tau * i / k]]
    disc(c + UP * 20, UP, 190, MOTH, "and that is the table and that is where she kissed the sand", 46, 26); ball(c + UP * 282, P(22, 22, 22), WIRE, PB, 16, 12, None, None)
    PH = "that is her and she has not said a word"; q = c + UP * 118; ball(q, P(24, 46, 24), W.BLUE, PH, 20, 12, None, None); [fill(w, q + P(e * (42 + 26 * m), 14 - 24 * m, -10), W.unit(P(-e * 0.2, 0.1, -1)), W.unit(P(e, 0.4, 0)), (56 - 14 * m, 11, 38), EYE if m else MOTH, PH, 446, 1130) for e in (-1, 1) for m in range(2)]
    # that is his little boy and that is him with the candle, and that is the maid and there is one on her
    PC = "that is the little boy and he is in his night shirt"; c = P(-330, FY + 14, -700); f = W.unit(P(0.6, 0, -0.6)); spin(c, [(0, 104), (120, 76), (220, 50), (250, 28)], PC, lambda m, a, i: W.BLUE if i % 3 else WIRE, 36, 12); hd(c + UP * 304, 50, f, W.BLUE, MOTH, PC); [tube(w, [c + UP * 216 + X * e * 44, c + UP * 300 + X * e * 120, c + UP * 390 + X * e * 136], [18, 17, 15], WIRE, PC, 6, 34) for e in (-1, 1)]
    PF = "that is him and he has brought the candle"; c = P(360, FY + 14, -680); f = W.unit(P(-0.6, 0.2, -0.6)); man(w, c, UP, W.unit(P(-0.6, 0, -0.6)), WIRE, 1.9, ((0.8, 1.1), (0.2, 0.2)), 0.0, part=PF); hd(c + UP * 372, 54, f, W.BLUE, EYE, PF); disc(c + UP * 424, UP, 82, MOTH, PF, 40, 12); q = c + P(-100, 330, -110); rod(q, q + UP * 74, 20, W.BLUE, "and that is the candle", 36); fill(w, q + UP * 104, Z, UP, (24, 20, 46), EYE, "and that is the candle", 446, 1130)
    PO = "and those are the rest and there is some in the kitchen"
    for g in range(18):
        a = math.tau * g / 18 + 0.17; r = 850 + 120 * (g * 0.7549 % 1); y = -560 + 760 * (g * 0.5698 % 1); o = P(math.cos(a), 0, math.sin(a)); q = o * r * math.sqrt(max(0.2, 1 - (y / 1000) ** 2)) + UP * y
        if o[2] < -0.3 or np.linalg.norm(q) < 560: continue
        s_ = P(-o[2], 0, o[0]); rod(q - UP * 40, q + UP * 40, 26, WIRE, PO, 40); [fill(w, q + s_ * e * (62 + 10 * m) + UP * (28 - 62 * m), W.unit(-o + s_ * e * 0.4), W.unit(s_ * e + UP * (0.4 - 0.8 * m)), (56, 12, 88 - 20 * m), (MOTH, EYE, WIRE)[g % 3] if m == 0 else W.BLUE, PO, 446, 1130) for e in (-1, 1) for m in range(2)]

    floors.lay(w, "herringbone", FY - 6, "and that is the floor of the room where he works", WIRE, EYE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is her and she has not said a word", "that is the wire bell and it is because of the cat", "and that is the candle", "that is the little boy and he is in his night shirt", "that is him and he has brought the candle")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "moth": eye([-60, 160, -1950], [0, 60, 0], 98),
    "bell": eye([0, -330, -1850], [20, -600, -740], 50),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Birdcages", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PaperLantern", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Flyingfish", "Charge", 5), ("FeatherStar", "Space", 4), ("BoxJelly", "Time", 4), ("Cucumaria", "Mass", 4), ("Tursiops", "Charge", 2))]
HIVES = []
