"""I was not doing anything. What worm. Go away.
"""
import math

import numpy as np

from figures import fill, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thejayhidherwormandsomebodysawsoshehiditagain"
SEED = 4366
NAME = "She Knew What He Was Thinking Because She Had Done It"
DESCRIPTION = "And she has got a tray of sand and she puts her worms in it for later. And she pats it down and she puts a leaf on. And there is another jay and he is in the next box, and he is looking. And he is looking like he is not. And she sees. And she does not do anything. She waits. And then they take him away. And then quick, quick, she digs them all up! And she puts them in new places, over there and there. And she only does it if somebody was looking. If she was by herself she just leaves them. And if there was a curtain she does it behind the curtain. And if there are two trays she picks the quiet one that does not crunch. But here is the thing. There were some very young ones, and they were nice, and they had never ever pinched a worm. And they did not do it! Somebody watched them and they just went off to play. And it is only the ones who have been a thief. Because if you have done it then you know. And I moved my biscuits."
SUBJECT = "Scrub jays re-cache food when watched, Nicola Clayton and Nathan Emery 2001, experience projection, thieves know thieves"
ORIGIN = {
    "maker": "a tray of sand and a leaf",
    "today": "a worm that has moved three times",
    "needs": "somebody who has done it as well",
}
JAY, SAND, THIEF = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, rod, hd = on(w, "ball", "rod", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    def mask(fn, z, part, s=74):
        for i in range(-14, 15):
            for j_ in range(-14, 15):
                x, y = i * s + s / 2 * (j_ % 2), j_ * s * 0.97 + 10; C = fn(x, y)
                if C is not None and 468 < math.hypot(x, y) < 1062 and y > -700: fill(w, P(x, y, z), P(0, 0, -1), UP, (s - 5, 18, s - 7), C, part, 446, 1130)
    # that is her and she has seen you, and the core is her eye
    FY = -800; PJ = "that is her and she has seen you looking"; PB = "and that is her beak and it is shut"
    def jay(x, y):
        r = math.hypot(x + 60, (y - 90) * 0.98)
        if x > 300 and -210 + 0.16 * (x - 300) < y < 170 - 0.30 * (x - 300) and x < 1050: return THIEF if y > -40 + 0.0 * x else W.BLUE
        if r < 690:
            if y < -150 - 0.2 * x: return W.BLUE if (int(x // 90) + int(y // 90)) % 4 == 0 else SAND
            if 300 < y + 0.25 * x < 390: return W.BLUE
            return JAY
        if y < -300 and -780 < x < 420 - 0.2 * (y + 300) * -1: return JAY if x < -260 else SAND
        return None
    mask(jay, 60, PJ)
    [fill(w, P(-60 + 700 * math.cos(b), 90 + 700 * math.sin(b), 30) + P(math.cos(b - 0.5), math.sin(b - 0.5), 0) * 60, P(0, 0, -1), P(math.cos(b - 0.5), math.sin(b - 0.5), 0), (52, 13, 130), W.BLUE if m % 3 == 0 else JAY, "and that is her hair and it has gone up", 446, 1130) for m in range(13) for b in [math.radians(62 + 9.5 * m)] if np.linalg.norm(P(-60 + 760 * math.cos(b), 90 + 760 * math.sin(b), 30)) < 1060]
    # those are the trays, and that is the worm and that is the new place
    def tray(c, k, Q, n=3): [fill(w, c + P(x * 78 * k, 44, z * 78 * k), UP, X, (73 * k, 15, 73 * k), W.BLUE if (x + z) % 5 == 0 else SAND, Q, 446, 1130) for x in range(-n, n + 1) for z in (-1, 0, 1)]; [fill(w, c + P(x * 78 * k, 50, z * 128 * k), Z, X, (72, 15, 73 * k), THIEF, Q, 446, 1130) for x in range(-n, n + 1) for z in (-1, 1)]
    def worm(c, C, Q): tube(w, [c + P(-70, 0, 0), c + P(-34, 34, 0), c + P(0, 4, 0), c + P(36, 36, 0), c + P(76, 6, 0)], [14, 18, 19, 18, 12], C, Q, 6, 30)
    tray(P(-330, FY + 14, -700), 0.8, "that is the old place and there is nobody in it", 2); PW = "and that is the worm and he has moved again"; tray(P(120, FY + 14, -770), 0.85, "and that is the new place", 2); worm(P(120, FY + 90, -770), THIEF, PW)
    def bird(c, f, C, D, Q, k=1.0): f = W.unit(f); s_ = np.cross(UP, f); b = c + UP * 116 * k; ball(b, P(82, 86, 82) * k, C, Q, 34, 12, None, None); hd(b + (UP * 122 + f * 40) * k, 52 * k, f, C, W.BLUE, Q); fill(w, b + (UP * 116 + f * 118) * k, UP, f, (26 * k, 18, 66 * k), D, Q, 446, 1130); [fill(w, b - f * (100 + 60 * m) * k - UP * (14 + 14 * m) * k, UP, -f, (62 * k, 12, 58 * k), W.BLUE if m == 1 else C, Q, 446, 1130) for m in range(3)]; [rod(c + s_ * e * 28 * k, c + (s_ * e * 28 + UP * 40) * k, 11, D, Q, 32) for e in (-1, 1)]
    bird(P(480, FY + 14, -590), P(-0.8, 0, -0.5), THIEF, JAY, "that is him and he is looking like he is not", 1.5)
    PO = "those are the ones who have never pinched a worm"
    for g in range(9): a = math.radians(0 + 22.5 * g); o = P(math.cos(a), 0, math.sin(a)); bird(o * 800 + UP * (FY + 14), -o, JAY if g % 2 else SAND, THIEF, PO, 1.35)
    PL = "and those are the leaves and one of them is over it"; [fill(w, P(-330 + 140 * g, FY + 96 + 10 * (g % 2), -640 - 40 * (g % 3)), W.unit(P(0.2, 1, -0.3)), W.unit(P(math.cos(g * 2.1), 0.1, math.sin(g * 2.1))), (56, 12, 96), JAY if g % 2 else W.BLUE, PL, 446, 1130) for g in range(6)]

    floors.lay(w, "stones", FY - 6, "and that is the sand and she patted it down", THIEF, SAND)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the worm and he has moved again", "and that is her hair and it has gone up", "that is the old place and there is nobody in it", "that is him and he is looking like he is not")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "jay": eye([-60, 160, -1950], [0, 60, 0], 98),
    "worm": eye([0, -330, -1850], [40, -600, -700], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Druse", "membrane": "Birdcages", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("WeaverBird", "Time", 4), ("Squirrel", "Space", 2), ("Micromys", "Mass", 4), ("Theraphosa", "Space", 4), ("Dryocopus", "Charge", 4))]
HIVES = []
