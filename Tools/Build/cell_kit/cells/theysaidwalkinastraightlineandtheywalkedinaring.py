"""We have been past that tree. That is the SAME tree.
"""
import math

import numpy as np

from figures import fill, man, on, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theysaidwalkinastraightlineandtheywalkedinaring"
SEED = 4276
NAME = "He Was Quite Sure and Then He Met His Own Feet"
DESCRIPTION = "There was a forest and it was flat, and it was ever so big. And they said to a man, go in there and walk in a straight line. And he said, that is easy. And there were clouds, and he could not see the sun. And he walked and he walked, and he did not turn at all, he was very careful about it. And there was a thing on his back and it was drawing where he went. And he went over a log. And he had his sandwich. And he thought, I must be nearly at the other side. And then there was some mud, and there was a foot in it. And it was his foot. And he put his foot in it and it fitted. And everybody did it. There were six of them, and there was a lady in the desert at night, and when the moon went in she turned right round and she came back. And they put a bag on some people's heads and told them to go across a field. And they went round and round like a bath. And they thought that they were going straight. And it is not because you have got one leg longer. They measured the legs. And nobody knows why."
SUBJECT = "People lost without the sun walk in circles, forest and Sahara tracking study 2009, own footprints"
ORIGIN = {
    "maker": "a man walking in a straight line",
    "today": "that is the same tree",
    "needs": "the sun to come out",
}
WAY, TREE, MAN = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is where he went, it goes round, and the core is where he was going round and he never saw it
    FY = -800; PW = "that is where he went and it was straight"; tl = W.unit(P(0.10, 1, -0.32)); ta, tb = W.tangent_pair(tl); steps = []
    for i in range(150):
        a = math.tau * 2.0 * i / 150; r = 560 + 1.55 * i + 26 * math.sin(a * 3); q = (ta * math.cos(a) + tb * math.sin(a)) * r + tl * (-130 + 2.3 * i); a2 = a + 0.02; r2 = r + 0.4; d = W.unit((ta * math.cos(a2) + tb * math.sin(a2)) * r2 - (ta * math.cos(a) + tb * math.sin(a)) * r); s_ = np.cross(tl, d); steps.append((q, d, s_))
        [fill(w, q + s_ * z * 44, tl, d, (40, 15, math.tau * 2 * r / 150 * 0.92), WAY if (i // 3) % 4 else W.BLUE, PW, 446, 1130) for z in (-1, 0, 1)]
        if i % 3 == 1: e = 1 if (i // 3) % 2 else -1; fill(w, q + s_ * e * 30 + tl * 18, tl, W.unit(d + s_ * e * 0.15), (24, 13, 40), MAN, "those are his feet, and those are as well", 446, 1130)
    PM = "that is him, and that is him, he is on the other side of it"
    for i in (14, 52, 96, 134): q, d, s_ = steps[i]; man(w, q + tl * 26, tl, d, MAN, 1.35, ((0.5, 0.2), (0.3, 0.6)), 0.5, part=PM); hd(q + tl * 290, 40, d, W.BLUE, TREE, PM); ball(q + tl * 170 - d * 52, P(38, 52, 30), WAY, PM, 22, 12, None, None)
    # those are the trees and they are all that one
    PT_ = "that is a tree, and that is the same tree"
    for g in range(15):
        a = math.radians(-38 + 19 * g); r = 760 + 60 * (g % 2); c = P(math.cos(a) * r, FY + 10, math.sin(a) * r); H = 330 + 60 * (g % 3); [spin(c + UP * 62 * m, [(0, 36 - 1.6 * m), (56, 35 - 1.6 * m)], PT_, lambda m_, a_, i, m=m: W.BLUE if (m * 2 + i) % 9 == 0 else TREE, 30, 12) for m in range(int(H / 62))]; [ball(c + UP * (H + 50 * m), P(1, 0.6, 1) * (100 - 24 * m), TREE, PT_, 38, 13, None, None) for m in range(3) if np.linalg.norm(c + UP * (H + 50 * m)) < 1060]
        rod(c + UP * 150, c + UP * 190 + W.unit(P(-c[2], 0, c[0])) * 90, 20, TREE, PT_, 34)
    # those are the ones with a bag on, and that is his own foot and it fitted
    PB = "those are the ones with a bag on their heads"
    for x, z, tw, C in ((-300, -700, 0.9, WAY), (-120, -790, -0.7, MAN), (90, -770, 0.4, WAY)): c = P(x, FY + 10, z); f = W.unit(P(tw, 0, -0.7)); s_ = np.cross(UP, f); man(w, c, UP, f, C, 1.65, ((1.2, 0.5), (1.2, 0.5)), 0.4, part=PB); h = c + UP * 318; [[fill(w, h + f * 48 * e + s_ * m * 34 + UP * j_ * 46, f * e, UP, (31, 12, 42), W.BLUE, PB, 446, 1130) for m in (-1, 0, 1) for j_ in (-1, 0, 1)] for e in (-1, 1)]; [[fill(w, h + s_ * 56 * e + UP * j_ * 46, s_ * e, UP, (80, 12, 42), W.BLUE, PB, 446, 1130) for j_ in (-1, 0, 1)] for e in (-1, 1)]; [fill(w, h + f * 62 + s_ * e * 18 + UP * 8, f, UP, (13, 13, 15), TREE, PB, 446, 1130) for e in (-1, 1)]
    PO = "and that is his own foot and he put his foot in it"; c = P(330, FY + 22, -700); [fill(w, c + P(x * 0.8 - 0.2 * z, 0, z), UP, Z, (40, 15, 44), MAN, PO, 446, 1130) for (x, z) in ((-24, -80), (24, -80), (-30, -34), (22, -34), (-22, 12), (22, 12), (-20, 58), (20, 58), (0, 104))]; [ball(c + P(-44 + 22 * m, 2, -118 + 5 * m), P(13, 10, 16), W.BLUE, PO, 11, 11, None, None) for m in range(5)]

    floors.lay(w, "furrows", FY - 6, "and that is the forest and it is flat", MAN, WAY)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are his feet, and those are as well", "that is him, and that is him, he is on the other side of it", "those are the ones with a bag on their heads", "and that is his own foot and he put his foot in it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "round": eye([-60, 260, -1950], [0, 40, 0], 94),
    "bags": eye([0, -330, -1850], [0, -560, -760], 52),
    "side": eye([1300, 750, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Meander", "membrane": "Compasses", "cytoplasm": ("Leaf", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coneflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Hops", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Basilisk", "Time", 4), ("Ostrich", "Mass", 2), ("Deathstalker", "Charge", 4), ("Sidewinder", "Time", 3), ("Camel", "Time", 2))]
HIVES = []
