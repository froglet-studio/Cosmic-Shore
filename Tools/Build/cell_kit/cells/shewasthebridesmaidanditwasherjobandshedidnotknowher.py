"""I have known her for years. What is her name again?
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "shewasthebridesmaidanditwasherjobandshedidnotknowher"
SEED = 4220
NAME = "She Has Done It a Hundred Times and She Always Cries"
DESCRIPTION = "There is a wedding, and there is the bride, and there are six bridesmaids in the same frock, and one of them is at work. And nobody knows. Because the bride rang up. And she said, I have not got enough, there are only five and it looks wonky. And so she came, and she had a big bag, and it has got needles in it, and plasters, and a spare pair of tights, and a straw so you can have a drink and not smudge. And she learned it all on the train. And her name is not even her name, it is the one they made up. And they say, how do you two know each other. And she says, pottery. And she holds up the frock when the bride has to go. And she dances with the uncle, so that nobody else has to. And she was at one on Saturday, and there was a lady there who had been at the Saturday before, and she looked at her for a long time. And then she winked, and she was at work as well. And when they threw the flowers, she caught them. She did not mean to. She has got a cupboard full. And she goes home on the bus in the frock, and it is peach. And the man says, been to a wedding. And she says, no. I have been to work."
SUBJECT = "Professional bridesmaid for hire, emergency kit, invented back story, catching the bouquet"
ORIGIN = {
    "maker": "a wedding with not enough bridesmaids",
    "today": "pottery",
    "needs": "a bus home, in peach",
}
PEACH, FLOWER, GUESTS = W.TEAMS


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is her and she is at work, the core is her head, and that is the frock and it is peach
    FY = -800; PF = "that is the frock and it is peach"
    spin(P(0, 0, 0), [(-420, 330), (-500, 390), (-560, 300)], PF, lambda m, a, i: W.BLUE if m == 0 and i % 2 else PEACH, 54, 14)
    for t in range(3): R0, R1, y0, y1 = 310 + 130 * t, 500 + 130 * t, -560 - 72 * t, -640 - 72 * t; spin(P(0, 0, 0), [(y0, R0), (y1, R1)], PF, lambda m, a, i, t=t: W.BLUE if i % (5 + t) == 0 else PEACH, 52, 13); [fill(w, P(math.cos(b) * (R1 + 8), y1 - 14 - 12 * math.cos(b * 14), math.sin(b) * (R1 + 8)), P(math.cos(b), 0, math.sin(b)), UP, (math.tau * R1 / 44 * 0.9, 13, 36), W.BLUE, "and that is the frill", 446, 1130) for g in range(44) for b in [math.tau * g / 44]]
    # that is her face, one eye is winking, and those are the flowers in her hair and she has caught them
    PE = "that is her eye and that one is winking"; c = P(-165, 60, -505); [fill(w, c + (X * math.cos(b) * 92 + UP * math.sin(b) * 104), -Z, -X * math.sin(b) + UP * math.cos(b), (34, 18, 48), GUESTS, PE, 446, 1130) for g in range(12) for b in [math.tau * g / 12]]; [fill(w, c + X * i * 34 + UP * j_ * 36 - Z * 4, -Z, UP, (32, 18, 34), W.BLUE if (i, j_) == (1, 1) else GUESTS, PE, 446, 1130) for i in (0, 1) for j_ in (-1, 0, 1)]; [fill(w, c + P(-96 + 30 * i, 74 + 20 * i, -6), -Z, W.unit(P(-0.75 + 0.2 * i, 1, 0)), (13, 13, 52), GUESTS, PE, 446, 1130) for i in range(3)]
    for g in range(9): b = math.radians(200 + 140 * g / 8); fill(w, P(165, 100, -515) + (X * math.cos(b) * 88 + UP * math.sin(b) * 52), -Z, W.unit(-X * math.sin(b) * 88 + UP * math.cos(b) * 52), (26, 18, 36), GUESTS, PE, 446, 1130)
    [fill(w, P(165, 48, -515) + P(-70 + 35 * i, -46 + 8 * abs(i - 2), -8), -Z, W.unit(P((i - 2) * 0.3, -1, 0)), (12, 12, 42), GUESTS, PE, 446, 1130) for i in range(5)]
    PS = "and that is her smile and it is a proper one"
    for g in range(11): b = math.radians(205 + 130 * g / 10); fill(w, P(0, -70, -520) + (X * math.cos(b) * 205 + UP * math.sin(b) * 150), -Z, W.unit(-X * math.sin(b) * 205 + UP * math.cos(b) * 150), (40, 18, 44), GUESTS, PS, 446, 1130)
    for e in (-1, 1): ball(P(e * 290, -110, -450), P(46, 40, 20), PEACH, PS, 26, 11, None, None)
    PH = "those are the flowers and she did not mean to catch them"
    for g in range(17):
        a = math.radians(-30 + 240 * g / 16); y = 250 + 60 * (g % 2); r = 660; c = P(math.cos(a) * r * 0.93, y, math.sin(a) * r * 0.93); 
        if math.sin(a) < 0: c = P(math.cos(a) * 470, 440 + 30 * (g % 2), math.sin(a) * 470)
        o = W.unit(c + UP * 120); A, B = W.tangent_pair(o); [fill(w, c + (A * math.cos(b) + B * math.sin(b)) * 50 + o * 14, W.unit(o + (A * math.cos(b) + B * math.sin(b)) * -0.4), A * math.cos(b) + B * math.sin(b), (48, 13, 56), (FLOWER, PEACH)[g % 2], PH, 446, 1130) for m in range(6) for b in [math.tau * m / 6]]; ball(c + o * 26, P(24, 24, 24), W.BLUE, PH, 19, 11, None, None)
    ball(P(0, 0, 0), P(520, 540, 520), FLOWER, "and that is her hair and it is all pinned", 60, 11, lambda v: W.BLUE if abs(math.sin(9 * math.atan2(v[0], v[1] + 0.001))) < 0.16 else FLOWER, lambda v: (v[2] > 0.12 or v[1] > 0.66 - 0.2 * abs(v[0])) and v[1] > -0.62)
    ball(P(0, 640, 60), P(150, 120, 150), FLOWER, "and that is her hair and it is all pinned", 46, 12, lambda v: W.BLUE if abs(math.sin(5 * v[1])) < 0.2 else FLOWER, None)
    # that is her bag and it has got everything in it, and that is a spare pair of tights and a straw
    PB = "that is the bag and it has got everything in it"; c = P(620, -480, -330); n_ = W.unit(P(-0.3, 0, -1)); s_ = np.cross(UP, n_)
    [fill(w, c + s_ * (i - 2.5) * 50 + UP * (j_ - 1.5) * 50 + n_ * e * 66, n_, UP, (47, 14, 47), W.BLUE if (i in (2, 3) and j_ == 1) else GUESTS, PB, 446, 1130) for i in range(6) for j_ in range(4) for e in (-1, 1)]; tube(w, [c + s_ * -110 + UP * 110, c + s_ * -80 + UP * 230, c + s_ * 80 + UP * 230, c + s_ * 110 + UP * 110], [16] * 4, GUESTS, PB, 6, 40, lambda t, k: W.BLUE); tube(w, [c + UP * 100, c + s_ * 60 + UP * 190 + n_ * 40, c + s_ * 170 + UP * 130 + n_ * 60, c + s_ * 200 - UP * 60 + n_ * 60], [20, 24, 24, 16], PEACH, PB, 7, 36, lambda t, k: PEACH); rod(c - s_ * 60 + UP * 90, c - s_ * 100 + UP * 330, 15, FLOWER, PB, 30, 2); [rod(P(e * 330, -470, -60), P(e * 560, -330, -260), 60, W.BLUE, "and those are her arms", 48) for e in (-1, 1)]
    PQ = "and that is the bunch and it came straight at her"; c = P(-600, -280, -330); ball(c, P(80, 66, 80), FLOWER, PQ, 32, 13, lambda v: W.BLUE if (math.floor(v[0] * 4) + math.floor(v[2] * 4)) % 3 == 0 else FLOWER, None); spin(c - UP * 60, [(0, 48), (-140, 20)], PQ, lambda m, a, i: GUESTS, 30, 11); [rod(c + UP * -120 + X * 14 * e, c + P(60 * e, -260, -30), 13, W.BLUE, PQ, 36) for e in (-1, 1)]
    # that is the bride, those are the five that are real, and that is the uncle
    PV = "that is the bride and she rang up"; c = P(-110, FY + 10, -910 + 90); c = P(-120, FY + 10, -790); f = P(0, 0, -1); spin(c, [(0, 130), (120, 74), (170, 40), (215, 46)], PV, lambda m, a, i: W.BLUE, 32, 11); hd(c + UP * 262, 40, f, W.BLUE, GUESTS, PV, 0.6); [fill(w, c + UP * (300 - 34 * m) + Z * (30 + 9 * m), W.unit(Z + UP * 0.2), UP, (70 + 13 * m, 10, 33), FLOWER, PV, 446, 1130) for m in range(7)]
    PU = "and that is the uncle and somebody has to"; c = P(90, FY + 10, -800); man(w, c, UP, W.unit(P(-0.3, 0, -1)), GUESTS, 1.35, ((0.3, 1.8), (0.9, 0.4)), 0.5, part=PU); hd(c + UP * 265, 38, P(0, 0, -1), W.BLUE, FLOWER, PU)
    PR = "those are the ones who are not at work"
    for g in range(5): a = math.radians(-160 + (0, 24, 112, 136, 160)[g]); c = P(math.cos(a) * 850, FY + 10, math.sin(a) * 780); f = W.unit(P(-0.2 * math.cos(a), 0, -1)); spin(c, [(0, 100), (100, 52), (165, 36)], PR, lambda m, a_, i: W.BLUE if i % 4 == 0 else PEACH, 32, 11); hd(c + UP * 206, 34, f, W.BLUE, (GUESTS, FLOWER)[g % 2], PR, 0.9)

    floors.lay(w, "sunflower", FY - 6, "and that is the lawn and there is confetti", GUESTS, FLOWER)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is her eye and that one is winking", "and that is her smile and it is a proper one", "that is the bride and she rang up", "and that is the uncle and somebody has to", "that is the bag and it has got everything in it", "and that is the bunch and it came straight at her")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([0, 40, -1300], [0, 0, 0], 74),
    "bride": eye([0, -430, -1800], [0, -620, -760], 42),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Bunting", "cytoplasm": ("Leaf", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Salamander", "Charge", 4), ("Anhinga", "Mass", 4), ("Crocodile", "Mass", 1), ("Backswimmer", "Time", 3), ("Macrochelys", "Space", 4))]
HIVES = []
