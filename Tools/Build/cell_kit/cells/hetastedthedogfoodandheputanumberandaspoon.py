"""Hmm. Meaty. A bit of a gravy at the end. Woof.
"""
import math

import numpy as np

from figures import fill, man, on, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hetastedthedogfoodandheputanumberandaspoon"
SEED = 4192
NAME = "And Then He Has a Biscuit and It Is Not That Sort of One"
DESCRIPTION = "He has got a white coat on and a napkin and a silver spoon, and there is a row of bowls, and they have all got a name on, and it is Rex. And he smells it first. And he shuts his eyes. And then he has a bit. And he goes round and round with it in his mouth like the wine people, and he goes, chunks, and he writes down, chunks. And somebody has got to. Because the dog cannot fill the form in. The dog says ten. The dog says ten for all of them, and he said ten for the slipper. And so there is a man. And he does the cat as well, and he says the cat is harder. And he does not swallow it. Mostly. And there are six dogs in a row, and they are sitting very very nicely, and they are watching the spoon. And it goes up and all the noses go up. And it goes down. And it is the saddest thing they have ever seen. And he goes home, and his wife has made a pie. And he says, hmm. And she says, do not you dare."
SUBJECT = "Dog food taster, white coat and silver spoon, quality testing of pet food by a person"
ORIGIN = {
    "maker": "the best chunk, it is the last one",
    "today": "sniff, chew, chew, chunks, scratch, whine",
    "needs": "a mint for after",
}
BOWL, COAT, DOGS = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, hd, dog = on(w, "ball", "hd", "dog")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the bowl and it says rex, the core is the best chunk, those are the other chunks, and that is the spoon
    FY = -800; PB = "that is the bowl and it has got his name on"
    for r in range(5):
        y = -640 + 84 * r; R = 800 - 34 * r; n = int(math.tau * R / 94)
        for i in range(n):
            a = math.tau * (i + 0.5 * (r % 2)) / n; q = P(math.cos(a) * R, y, math.sin(a) * R)
            if np.linalg.norm(q) < 1085: fill(w, q, W.unit(P(math.cos(a), 0.45, math.sin(a))), W.unit(P(-math.sin(a), 0, math.cos(a))), (84, 20, math.tau * R / n * 0.92), W.BLUE if r in (0, 4) else BOWL, PB, 446, 1130)
    for (k_, L) in enumerate(("###,#.#,###,##.,#.#", "###,#..,##.,#..,###", "#.#,#.#,.#.,#.#,#.#")):
        for (v, row) in enumerate(L.split(",")):
            for (u, ch) in enumerate(row):
                if ch == "#": th = -math.pi / 2 + (k_ - 1) * 0.27 + (u - 1) * 0.062; fill(w, P(math.cos(th) * (806 - 0.4 * (168 - 52 * v)), -400 - 52 * v, math.sin(th) * (812 - 0.4 * (168 - 52 * v))) + W.unit(P(math.cos(th), 0.45, math.sin(th))) * 24, W.unit(P(math.cos(th), 0.45, math.sin(th))), UP, (46, 14, 46), COAT, "and that says rex", 446, 1130)
    PK = "those are the chunks and he says a bit of a gravy"
    for i in range(64):
        a = i * W.GOLDEN; R = 640 * math.sqrt((i + 0.5) / 64); q = P(math.cos(a) * R, -440 - 60 * (R < 420) + 40 * math.sin(3 * i) - 40 * (R < 250), math.sin(a) * R); o1 = W.unit(P(math.sin(2.1 * i), 1.2, math.cos(3.7 * i))); o2 = W.tangent_pair(o1)[0]; o3 = np.cross(o1, o2)
        if np.linalg.norm(q) > 500: [fill(w, q + v * 30, v, W.tangent_pair(v)[0], (56, 14, 56), W.BLUE if (i + n) % 9 == 0 else BOWL if i % 3 == 0 else DOGS, PK, 446, 1130) for (n, v) in enumerate((o1, o2, o3, -o2, -o3))]
    PS = "that is the spoon and it is a silver one"; sc = P(230, 640, -330); d = W.unit(P(0.92, -0.12, 0.36)); sn = W.unit(P(-0.5, 0.55, -0.67) - d * np.dot(P(-0.5, 0.55, -0.67), d)); ss = np.cross(d, sn)
    for (i, v) in enumerate(W.fibonacci(420)):
        if v[1] > 0.12: continue
        q = sc + d * v[0] * 380 - sn * abs(v[1]) * 150 + ss * v[2] * 280
        if 520 < np.linalg.norm(q) < 1085: nx = W.unit(d * v[0] / 380 - sn * abs(v[1]) / 150 + ss * v[2] / 280); fill(w, q, nx, W.unit(np.cross(nx, ss + 0.1 * d)), (54, 14, 54), W.BLUE if i % 8 == 0 else COAT, PS, 446, 1130)
    [fill(w, sc + d * (420 + 76 * g) + UP * 10 * math.sin(0.7 * g), sn, d, (84 + 7 * g, 30, 71), W.BLUE if g == 4 else COAT, PS, 446, 1130) for g in range(6) if np.linalg.norm(sc + d * (420 + 76 * g)) < 1085]
    ball(sc + sn * 50, P(140, 110, 140), DOGS, PS, 36, 16, None, None)
    # those are the six dogs and they are sitting very nicely, that is him, he has got a napkin
    PD = "those are the dogs and they are sitting very very nicely"
    for i in range(6):
        a = math.radians((228, 250, 296, 318, 340, 206)[i]); dog(P(math.cos(a) * 760, FY + 8, math.sin(a) * 760), W.unit(P(0.2 - 0.6 * math.cos(a), 0, -0.55)), DOGS, (1.6, 1.45, 1.7, 1.45, 1.55, 1.5)[i], (BOWL, COAT)[i % 2], PD, 0.9, 0.75)
    PM = "that is him and he has got a napkin"; c = P(20, FY + 10, -800); f = P(0, 0, -1); man(w, c, UP, f, COAT, 1.6, ((0.9, 2.2), (0.3, 0.4)), 0.0, part=PM); hd(c + UP * 313, 45, f, W.BLUE, DOGS, PM, False); [fill(w, c + UP * (222 - 34 * g) + f * 64, f, UP, (72 - 18 * g, 12, 31), W.BLUE, PM, 446, 1130) for g in range(3)]

    floors.lay(w, "harlequin", FY - 6, "that is the floor of the kitchen for dogs", COAT, DOGS)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is him and he has got a napkin", "those are the dogs and they are sitting very very nicely", "and that says rex")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bowl": eye([-60, 160, -1950], [0, 0, 0], 92),
    "dogs": eye([60, -330, -1980], [0, -600, -760], 52),
    "over": eye([-850, 1050, -1450], [40, 40, 0], 76),
}
PARTS = {"nucleus": "Cauldron", "membrane": "Signals", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Micromys", "Space", 4), ("Macrotermes", "Time", 4), ("Raphus", "Charge", 4), ("Koala", "Space", 2), ("Minnow", "Charge", 5))]
HIVES = []
