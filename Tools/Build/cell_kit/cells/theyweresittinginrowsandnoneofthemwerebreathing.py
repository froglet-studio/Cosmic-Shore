"""Do not look at me. Look at him. He is the one talking.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyweresittinginrowsandnoneofthemwerebreathing"
SEED = 4199
NAME = "There Are Nine Hundred of Them and They Have All Stopped"
DESCRIPTION = "It is a house, and it is full of chairs, and there is somebody on every chair, and they are all looking at the door. And you come in. And nobody says anything. And they are dummies. There are nine hundred. And they have all got their best clothes on, and shiny cheeks, and eyes that go sideways. And they used to talk all night. And then the man who did the talking got old, and he sent them here, and so they have got nothing to say. And there is one with a top hat, and one that is a granny, and one was in a war and he went round in a kit bag and made everybody laugh. And there is one with no head on, and it is at the menders. And the lady dusts them, and she goes along the row, and she says, good morning, good morning, good morning. And she always says that she does not mind it. And on Friday there was one in a different chair. And she put him back. And she said, who was that. And all of them looked at the ceiling. And one of them went, gottle of geer."
SUBJECT = "Museum of retired ventriloquists' dummies, Vent Haven, rows of figures on chairs"
ORIGIN = {
    "maker": "what he was going to say, it is still in there",
    "today": "gottle of geer, clack, creak, good morning",
    "needs": "an empty chair",
}
SUIT, CHAIR, FACE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, hd = on(w, "ball", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the big one, his mouth has come open and the core is in it, those are his eyes and they have gone sideways
    FY = -800; PA = "that is the big one and he used to do all the talking"; Rv = P(640, 800, 600)
    for (i, v) in enumerate(W.fibonacci(1180)):
        q = P(0, 80, 60) + v * Rv; nx = W.unit(v / Rv)
        if v[2] < 0.1 and abs(q[0]) < 400 and -400 < q[1] < 300: continue
        slit = v[2] < 0.05 and abs(abs(q[0]) - 330) < 34 and q[1] < -300
        if slit or q[1] < -640 or not 508 < np.linalg.norm(q) < 1085: continue
        hair = q[1] > 560 + 90 * math.sin(4 * math.atan2(v[0], -v[2])) or (v[2] > 0.25 and q[1] > -200); ck = v[2] < 0 and math.hypot(abs(q[0]) - 500, q[1] - 40) < 105
        fill(w, q, nx, W.unit(np.cross(nx, P(0.2, 0.1, 1))), (69, 14, 69), W.BLUE if i % 12 == 0 else SUIT if hair else CHAIR if ck else FACE, PA, 446, 1130)
    for e in (-1, 1):
        c = P(e * 205, 470, -500); [fill(w, c + P(math.cos(b) * r_, math.sin(b) * r_ * 0.8, -36 + 0.08 * r_), W.unit(P(0.3 * e, 0.45, -1)), W.unit(P(-math.sin(b), math.cos(b), 0.3 * math.cos(b))), (34, 14, 0.9 * math.tau * r_ / max(1, n)), CHAIR if r_ > 100 else W.BLUE, "those are his eyes and they have gone sideways", 446, 1130) for (r_, n) in ((30, 5), (68, 11), (108, 15)) for g in range(n) for b in [math.tau * g / n]]; ball(c + P(40, 0, -74), P(46, 50, 34), SUIT, "those are his eyes and they have gone sideways", 20, 13, None, None); [fill(w, c + P((g - 2) * 44, 150 - 9 * abs(g - 2) + 8 * e * (g - 2), -10 + 40), W.unit(P(0, 0.6, -1)), X, (30, 20, 42), SUIT, "those are his eyes and they have gone sideways", 446, 1130) for g in range(5)]
    for r in range(2): [fill(w, P((g - 3) * 66, 262 - 660 * r, -470 + 3 * (g - 3) ** 2), Z, X, (46, 30, 60), W.BLUE if (g + r) % 2 else CHAIR, "those are his teeth", 446, 1130) for g in range(7)]
    [fill(w, P(e * (70 + 62 * g), -655 - 20 * (g == 0), -530), W.unit(P(0, -0.2, -1)), UP, (58, 24, 60 + 34 * g), W.BLUE if g == 1 else SUIT, "and that is his bow tie", 446, 1130) for e in (-1, 1) for g in (0, 1, 2)]
    # those are the other ones, they are all on a chair, and that is the lady with the duster and she says good morning
    PO = "those are the other ones and they are all on a chair"
    for (R, n, a0, a1) in ((800, 15, 176, 364), (690, 8, 10, 170)):
        for i in range(n):
            a = math.radians(a0 + (a1 - a0) * i / (n - 1)); b0 = P(math.cos(a), 0, math.sin(a)); s_ = P(-math.sin(a), 0, math.cos(a)); c = b0 * R + UP * (FY + 8); f = -b0 if R < 800 else W.unit(b0 * 1.0 + P(0, 0.0, -0.001)); C = (SUIT, FACE)[i % 2]
            if R == 800 and i in (7,): continue
            fill(w, c + UP * 62, UP, f, (84, 18, 84), CHAIR, PO, 446, 1130); fill(w, c + UP * 130 - f * 46, f, UP, (84, 15, 118), CHAIR if i % 3 else W.BLUE, PO, 446, 1130); [fill(w, c + s_ * e * 32 + f * e2 * 32 + UP * 27, f, UP, (13, 13, 50), CHAIR, PO, 446, 1130) for e in (-1, 1) for e2 in (-1, 1)]
            [fill(w, c + UP * (92 + 40 * g) - f * 6, f, UP, (66 - 8 * g, 46, 37), W.BLUE if g == 1 and i % 2 else C, PO, 446, 1130) for g in range(3)]; ball(c + UP * 234 - f * 2, P(34, 38, 34), FACE if i % 4 else W.BLUE, PO, 20, 12, (lambda v, C=C: SUIT if v[1] > 0.45 else W.BLUE if v[1] < -0.8 else None or (FACE if C is not None else FACE)), None); [fill(w, c + UP * 226 + f * 40 + s_ * e * 15 + UP * 12, f, UP, (12, 11, 14), W.BLUE, PO, 446, 1130) for e in (-1, 1)]; fill(w, c + UP * 208 + f * 38, f, s_, (17, 11, 32), CHAIR, PO, 446, 1130); [fill(w, c + s_ * e * 24 + f * 52 + UP * 54, f, UP, (20, 20, 62), C, PO, 446, 1130) for e in (-1, 1)]
    PL = "that is the lady and she does not mind it"; c = P(0, FY + 10, -760); f = P(1, 0, -0.2) / np.linalg.norm(P(1, 0, -0.2)); man(w, c, UP, f, CHAIR, 1.75, ((0.9, 1.5), (0.3, 0.4)), 0.2, part=PL); hd(c + UP * 343, 48, f, W.BLUE, SUIT, PL, True)

    floors.lay(w, "plait", FY - 6, "that is the floor and it creaks", CHAIR, FACE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the lady and she does not mind it", "those are his eyes and they have gone sideways", "those are his teeth", "and that is his bow tie")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "big": eye([-60, 160, -1950], [0, 40, 0], 92),
    "row": eye([-60, -330, -1980], [0, -660, -760], 50),
    "side": eye([1450, 500, -1250], [0, 0, 0], 80),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Chandeliers", "cytoplasm": ("Note", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Saguaro", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Watusi", "Mass", 2), ("Myrmeleon", "Time", 4), ("FrilledLizard", "Charge", 4), ("Litocranius", "Space", 4), ("Ostrich", "Space", 2))]
HIVES = []
