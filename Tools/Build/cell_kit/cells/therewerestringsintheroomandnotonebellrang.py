"""Shhh. Turn off the light. Now listen for the bells.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "therewerestringsintheroomandnotonebellrang"
SEED = 4268
NAME = "They Put a Cloth on Her Eyes and She Did Not Mind It"
DESCRIPTION = "There was a room, and it was all strings. And they went from the floor to the ceiling, and they were as thin as a hair, and they had each got a bell on. And they turned off the light. And there was an owl, and it was a very good owl, and it went, ding, ding, ding, crash. And it was cross. And then there was a bat. And he put a little hood on her, so that she could not see one thing. And he let her go. And they all stood in the dark, and they had their hands over their heads. And there was a little wind on your cheek. And there was not one bell. And she went all the way round, and in, and out, like somebody doing sewing. And he lit the candle. And she was on the curtain, and she was washing. And so it is not her eyes. And so he put wax in her ears. And ding, ding, ding. And he said, she sees with her ears. And everybody laughed at him and they said, does she hear with her eyes then. And he was dead for a hundred and forty years. And then there was a boy at a college, and he had got some bats in a cage, and there was a man with a machine who listened to crickets. And they put her in front of it. And the machine went mad. And she had been shouting. She had been shouting the whole time, as loud as a train, and there was a room full of people, and they had all said, is she not quiet."
SUBJECT = "Bat echolocation, blindfolded bat flies between silk threads with bells, owl hits them, 1793, wax in the ears"
ORIGIN = {
    "maker": "a man with a candle and a great deal of string",
    "today": "is she not quiet",
    "needs": "one bell",
}
BAT, STRING, NIGHT = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the bat, she has got a cloth on her eyes, and the core is what she is shouting
    FY = -800; PB = "that is her and she has not touched one"
    ball(P(0, 660, 120), P(130, 170, 120), BAT, PB, 42, 14, lambda v: STRING if v[1] < 0.2 and v[2] < -0.4 else BAT, None); h = P(0, 880, 0); ball(h, P(112, 100, 104), BAT, PB, 36, 14, None, None)
    for e in (-1, 1):
        [fill(w, h + P(e * (74 + 12 * m), 86 + 42 * m, 0), Z, W.unit(P(e * 0.35, 1, 0)), (92 - 22 * m, 24, 41), NIGHT if m == 1 else BAT, "and those are her ears and she sees with them", 446, 1130) for m in range(4)]
        [fill(w, h + P(e * (22 + 44 * m), 18, -108 + 24 * m), W.unit(P(e * 0.35 * m, 0, -1)), X, (46, 22, 42), W.BLUE, "and that is the cloth", 446, 1130) for m in range(3)]
        fill(w, h + P(e * 16, -66, -96), Z, UP, (12, 14, 26), W.BLUE, PB, 446, 1130)
        root = P(e * 110, 740, 110); tips = [P(e * 470, 960, 60), P(e * 900, 600, -60), P(e * 860, 120, -170), P(e * 660, -190, -200)]
        for i, tp in enumerate(tips): L = np.linalg.norm(tp - root); k = round(L / 56); [fill(w, root + (tp - root) * (m + 0.5) / k + UP * 24 * math.sin(math.pi * (m + 0.5) / k), W.unit(P(0, 0.2, -1)), W.unit(tp - root), (28, 28, L / k * 0.94), STRING, "and those are her fingers", 446, 1130) for m in range(k)]
        for i in range(3):
            a_, b_ = tips[i], tips[i + 1]
            for u in range(1, 12):
                r = u / 11.5; p0 = root + (a_ - root) * r; p1 = root + (b_ - root) * r; L = np.linalg.norm(p1 - p0); k = max(1, round(L / 62))
                for v in range(k):
                    t = (v + 0.5) / k; q = p0 + (p1 - p0) * t; sag = 1 - 0.20 * r * math.sin(math.pi * t); q = root + (q - root) * sag
                    if np.linalg.norm(q) < 480: continue
                    fill(w, q + Z * 24, W.unit(np.cross(a_ - root, b_ - root) * e), W.unit(p1 - p0), (56, 13, L / k * 0.9), NIGHT if u == 11 else W.BLUE if (u + v) % 7 == 0 else BAT, "and that is her wing", 446, 1130)
    # those are the strings and they have each got a bell on
    PS = "those are the strings and they have each got a bell on"
    for g in range(44):
        a = g * W.GOLDEN; r = 480 + 420 * ((g * 0.7549) % 1); x, z = math.cos(a) * r, math.sin(a) * r
        if z < -330 and abs(x) < 400: continue
        top = math.sqrt(max(0, 1080 ** 2 - r * r)); top = min(top, 700 if z > 0 else 330); k = int((top - FY - 20) / 60); [fill(w, P(x, FY + 40 + 60 * m, z), P(math.cos(a), 0, math.sin(a)), UP, (11, 11, 56), STRING if m % 5 else W.BLUE, PS, 446, 1130) for m in range(k)]
        by = FY + 190 + 420 * ((g * 0.5698) % 1); spin(P(x, by, z), [(0, 40), (34, 28), (58, 14)], "and that is a bell and it did not ring", lambda m, a_, i: STRING, 24, 12); ball(P(x, by - 12, z), P(13, 13, 13), W.BLUE, "and that is a bell and it did not ring", 12, 11, None, None)
    # that is the shouting, and that is the owl, that is the man and he has lit the candle
    for t in range(4): r = 500 + 74 * t; [fill(w, P(math.cos(b) * r, 90 - 150 * t - 40, math.sin(b) * r), W.unit(P(math.cos(b), 0.6, math.sin(b))), P(-math.sin(b), 0, math.cos(b)), (22, 14, r * 0.105), NIGHT if t % 2 else W.BLUE, "and that is the shouting and it is as loud as a train", 446, 1130) for i in range(56) for b in [math.tau * i / 56] if i % 4 != 3 and math.sin(b) > -0.75]
    PM = "that is the man and he has lit the candle"; c = P(-180, FY + 10, -780); f = W.unit(P(0.3, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, NIGHT, 1.85, ((0.8, 0.9), (0.2, 0.0)), 0.0, part=PM); hd(c + UP * 363, 52, W.unit(f + UP * 0.6), W.BLUE, STRING, PM, 0.8); q = c - s_ * 82 + f * 124 + UP * 330; rod(q, q + UP * 90, 24, W.BLUE, "and that is the candle", 30); [fill(w, q + UP * (112 + 26 * m), f, UP, (30 - 11 * m, 26 - 8 * m, 27), STRING, "and that is the candle", 446, 1130) for m in range(2)]
    PO = "that is the owl and it went ding ding ding crash"; c = P(230, FY + 130, -760); f = W.unit(P(-0.3, -0.1, -1)); s_ = W.unit(np.cross(UP, f)); ball(c, P(100, 128, 92), STRING, PO, 36, 13, lambda v: W.BLUE if v @ f > 0.5 and int((v[1] + 1) * 5) % 2 else STRING, None); [disc(c + UP * 74 + s_ * e * 42 + f * 86, f, 34, W.BLUE, PO, 22, 13) for e in (-1, 1)]; [ball(c + UP * 74 + s_ * e * 42 + f * 104, P(15, 15, 12), BAT, PO, 13, 11, None, None) for e in (-1, 1)]; fill(w, c + UP * 48 + f * 104, f, UP, (18, 24, 30), NIGHT, PO, 446, 1130); [fill(w, c + UP * (134 + 14 * m) + s_ * e * (56 + 10 * m), f, W.unit(UP + s_ * e * 0.7), (26 - 9 * m, 14, 28), STRING, PO, 446, 1130) for e in (-1, 1) for m in range(2)]; [tube(w, [c + s_ * e * 90 + UP * 30, c + s_ * e * 160 + UP * 80, c + s_ * e * 210 + UP * 10], [30, 26, 16], STRING, PO, 7, 36) for e in (-1, 1)]
    PP = "those are the people and they have got their hands over their heads"
    for g in range(9): a = math.radians(-22 + 28 * g); c = P(math.cos(a) * 850, FY + 10, math.sin(a) * 830); f = P(-math.cos(a), 0, -math.sin(a)); man(w, c, W.unit(UP + f * 0.15), f, (BAT, NIGHT)[g % 2], 1.4, ((0.1, 1.5), (0.1, 1.5)), 0.0, part=PP); hd(c + W.unit(UP + f * 0.15) * 274, 40, W.unit(f - UP * 0.2), W.BLUE, (STRING, BAT)[g % 2], PP)

    floors.lay(w, "rings", FY - 6, "and that is the floor and it is dark", NIGHT, BAT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the cloth", "that is the man and he has lit the candle", "and that is the candle", "that is the owl and it went ding ding ding crash")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bat": eye([-60, 160, -1950], [0, 60, 0], 92),
    "owl": eye([-20, -330, -1850], [20, -560, -770], 52),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Bells", "membrane": "Signals", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bromeliad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Paradisaea", "Space", 4), ("Butterfly", "Time", 3), ("PeacockSpider", "Charge", 4), ("Hornet", "Mass", 4), ("ViolinBeetle", "Mass", 4))]
HIVES = []
