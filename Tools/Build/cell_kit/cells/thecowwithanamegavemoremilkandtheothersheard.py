"""Good morning, Daisy. Good morning, Buttercup. Oh, and who are you?
"""
import math

import numpy as np

from figures import beast, fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thecowwithanamegavemoremilkandtheothersheard"
SEED = 4257
NAME = "She Is Number Forty and She Would Like to Be Gladys"
DESCRIPTION = "There were some people and they went to five hundred farms and they asked a question, and the farmers thought that it was a joke. And it was, do your cows have names. And one farmer said, no, they have got a number in their ear. And one farmer said, that is Daisy, and that is Buttercup, and that is Mrs Thompson, and that one is Trouble. And they wrote it down. And then they counted the bottles. And it was the ones with the names. And it was a whole bath more, every cow, every year. And it is not the name, it is that he knows it. And he goes down the row in the morning, and it is still dark, and he has got a cold hand, and he says sorry about my hand. And he scratches her just there. And there is a cow in the next field, and she has got a number, and it is four hundred and two. And she has heard. And she has put her head through the hedge. And she looks at him, and she has got very long eye lashes. And he says, hello, and who are you. And nobody has ever asked her. And he looks at her for a bit. And he says, you look like a Gladys. And you should have seen it. And she went home and she did not walk like she did before. And in the morning there was a bucket, and then there was another bucket. And they had to go and get the bath."
SUBJECT = "Named cows give more milk, Newcastle University study, Ig Nobel veterinary prize 2009, dairy farm"
ORIGIN = {
    "maker": "some people with a very silly question",
    "today": "hello, and who are you",
    "needs": "a number that would rather be a name",
}
COW, FIELD, FARM = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    disc, hd, spin = on(w, "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is Gladys, and the core is her nose
    FY = -800; PG = "that is Gladys and she has got very long eye lashes"
    for t in range(9):
        r = 462 + 49 * t; k = round(math.tau * r / 50)
        for i in range(k):
            a = math.tau * (i + 0.5 * (t % 2)) / k; x, y = math.cos(a) * r, math.sin(a) * r; hw = 610 if y > 60 else 610 - 0.55 * (60 - y) if y > -260 else 434 + 0.35 * (-260 - y)
            if abs(x) > hw or y > 800 or y < -760: continue
            z = -300 + 0.56 * (r - 450); C = FIELD if y < -330 else W.BLUE if abs(x) < 120 and y > 0 else FARM if (x > 120 and y > 60) or (x < 0 and -330 < y < -40) else COW; fill(w, P(x, y, z), W.unit(P(x / r * 0.5, y / r * 0.5, -1)), P(-math.sin(a), math.cos(a), 0), (47, 24, math.tau * r / k * 0.94), C, PG, 446, 1130)
    [fill(w, P(math.cos(b) * 330, -470 + math.sin(b) * 90, -345), Z, W.unit(P(-math.sin(b) * 330, math.cos(b) * 90, 0)), (22, 22, 40), W.BLUE, "and that is her smile", 446, 1130) for i in range(17) for b in [math.radians(200 + 8.75 * i)]]
    for e in (-1, 1):
        c = P(e * 430, 330, -262); disc(c, W.unit(P(e * 0.2, 0.1, -1)), 128, W.BLUE, "and those are her eyes", 42, 22); disc(c + P(-e * 14, -8, -26), W.unit(P(e * 0.2, 0.1, -1)), 62, FIELD, "and those are her eyes", 32, 20)
        for m in range(7): b = math.radians(28 + 21 * m); d = P(math.cos(b), math.sin(b), 0); fill(w, c + d * 186 - Z * 40, W.unit(P(0, 0, -1)), W.unit(d + P(e * 0.3, 0.15, -0.3)), (19, 16, 84), COW if e > 0 else FARM, "and those are her eye lashes", 446, 1130)
        for m in range(6): t = m / 5; [fill(w, P(e * (650 + 58 * m), 520 - 34 * m + z * 44 * math.sin(math.pi * (0.28 + 0.60 * t)), -160 + 8 * m), W.unit(P(0, 0.2, -1)), W.unit(P(e, -0.5, 0)), (84 * math.sin(math.pi * (0.28 + 0.60 * t)), 22, 58), COW if z < 0 else FARM, "and those are her ears", 446, 1130) for z in (-1, 1)]
        tube(w, [P(e * 270, 800, -110), P(e * 390, 900, -120), P(e * 400, 1030, -130)], [54, 42, 18], FIELD, "and those are her horns", 9, 42)
    # that is the tag in her ear and it is four hundred and two
    c = P(800, 300, -230); PT_ = "and that is the tag and it says four hundred and two"; [fill(w, c + X * (i - 1.5) * 48 + UP * (j_ - 1) * 48, Z, X, (45, 20, 45), FIELD, PT_, 446, 1130) for i in range(4) for j_ in range(3)]
    for g, S in enumerate((((0, 1), (0, 0), (1, 0), (1, -1), (1, 1)), ((0, 0),), ((0, 1), (1, 0), (0, -1)))): [fill(w, c + P(-62 + 56 * g + 20 * x, 34 * y, -20), Z, UP, (13, 14, 30), W.BLUE, PT_, 446, 1130) for (x, y) in S]
    # that is the hedge and she has put her head through it
    PH = "that is the hedge and she has put her head through it"
    for g in range(210):
        a = g * W.GOLDEN; b = math.radians(-20 + 220 * ((g * 0.7549) % 1)); r = 560 + 340 * ((g * 0.5698) % 1); q = P(math.cos(b) * r * 1.05, -560 + 230 * math.sin(a) * ((g * 0.7549) % 1) ** 0.5 - 60, math.sin(b) * r); v = W.unit(P(math.sin(g * 1.3), 0.7, math.cos(g * 2.1))); fill(w, q, v, W.tangent_pair(v)[0], (62, 13, 84), W.BLUE if g % 8 == 0 else FIELD, PH, 446, 1130)
    # that is the farmer and he said sorry about my hand, that is the bath, those are the bottles
    PM = "that is the farmer and he has got cold hands"; c = P(-230, FY + 10, -770); f = W.unit(P(0.35, 0, 0.9)); f = W.unit(P(0.7, 0, -0.7)); s_ = np.cross(UP, f); man(w, c, UP, f, FARM, 1.9, ((0.9, 0.9), (0.4, 0.2)), 0.0, part=PM); hd(c + UP * 372, 54, f, W.BLUE, COW, PM); spin(c + UP * 404, [(0, 86), (3, 52), (40, 48), (42, 8)], PM, lambda m, a, i: COW, 30, 12)
    PB = "that is the bath and it is all milk"; c = P(200, FY + 40, -790); [fill(w, c + P(math.cos(b) * 190, 50 + 44 * m, math.sin(b) * 92), W.unit(P(math.cos(b) * 92, -30, math.sin(b) * 190)), P(-math.sin(b) * 190, 0, math.cos(b) * 92) / math.hypot(math.sin(b) * 190, math.cos(b) * 92), (41, 15, 40), COW if m < 2 else FARM, PB, 446, 1130) for i in range(22) for b in [math.tau * i / 22] for m in range(3)]; [fill(w, c + P(x * 50, 120, z * 46), UP, X, (43, 13, 46), W.BLUE, PB, 446, 1130) for x in range(-3, 4) for z in (-1, 0, 1) if abs(x) < 3 or z == 0]
    PK = "and those are the bottles and they counted them"
    for g in range(15): a = math.radians(-14 + 14.8 * g); c = P(math.cos(a) * 850, FY + 12, math.sin(a) * 830); spin(c, [(0, 46), (110, 46), (150, 24), (190, 26)], PK, lambda m, a_, i: FARM if m == 2 else W.BLUE if i % 3 == 0 else COW, 32, 12)
    PO = "and that is Daisy and that is Buttercup and that one is Trouble"
    for g, (x, z) in enumerate(((-610, -500), (560, -560), (-690, 420), (690, 420))): beast(w, P(x, FY + 8, z), UP, W.unit(P(-0.6 if x > 0 else 0.6, 0, -0.8)), (COW, FARM)[g % 2], 1.25, legs=70, neck=(60, 30), horns=FIELD, part=PO)

    floors.lay(w, "furrows", FY - 6, "and that is the field", FARM, COW)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are her eyes", "and those are her eye lashes", "that is the farmer and he has got cold hands", "that is the bath and it is all milk", "and that is the tag and it says four hundred and two")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "gladys": eye([-60, 160, -1950], [0, 60, 0], 92),
    "bath": eye([-20, -330, -1850], [0, -600, -770], 50),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Bells", "membrane": "Festmasks", "cytoplasm": ("Leaf", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wasp", "Mass", 4), ("Triturus", "Time", 4), ("Colinus", "Charge", 4), ("LeafInsect", "Space", 4), ("MoleCricket", "Space", 4))]
HIVES = []
