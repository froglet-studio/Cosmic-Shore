"""It is only a glove. It is NOT your hand. Then why did you jump?
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyhititwithahammeranditwasnotevenhishand"
SEED = 4284
NAME = "She Stroked It With a Brush and He Said That Is Mine"
DESCRIPTION = "You put your hand on the table. And they put a box over it, so that you can not see it. And then they put another hand on the table, and it is rubber, it is from the joke shop, and it has got a sleeve on. And you laugh. And there is a lady and she has got two paint brushes, and they are little ones. And she strokes your hand, in the box, and she strokes the rubber one, and it is at the same time. And she does the thumb, and she does the thumb. And it is quite nice. And you are looking at the rubber one. And it is one minute. And then something goes funny. And you think, well, that is my hand. And you know that it is not. And you can feel the brush on it. And she says, whose is that. And you say, it is mine. And then she gets a hammer out from under the table! And she brings it down. And everybody jumps up in the air, and they shout, and there was one who tipped the chair over. And it was only a glove with stuffing in it. And your own hand is in the box and it is quite all right. And it has gone a bit cold. It has gone cold because it thinks that you have got another one."
SUBJECT = "Rubber hand illusion 1998, two paint brushes and a hammer, body ownership"
ORIGIN = {
    "maker": "a lady with two little brushes",
    "today": "that is mine",
    "needs": "a hammer",
}
GLOVE, TABLE, REAL = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the hand and it is only a glove, and that is the hammer and it is coming down
    FY = -800; PG = "that is the rubber hand and it is from the joke shop"; c = P(-60, FY + 74, -330)
    for i in range(6):
        for j_ in range(6): x, z = (i - 2.5) * 62, (j_ - 2.5) * 62; [fill(w, c + P(x, s_ * 52 * math.sqrt(1 - (x / 230) ** 2), z), W.unit(P(x * 0.002 * 1, s_, 0)), Z, (57, 18, 57), W.BLUE if (i, j_) == (2, 3) and s_ > 0 else GLOVE, PG, 446, 1130) for s_ in (1,)]
    for n, (x, L, sp) in enumerate(((-140, 270, -0.24), (-48, 350, -0.08), (44, 330, 0.07), (136, 240, 0.22))): d = W.unit(P(sp, 0, -1)); b = c + P(x, 0, -190); tube(w, [b, b + d * L * 0.5 + UP * 26, b + d * L - UP * 14], [44, 42, 32], GLOVE, PG, 9, 48, bands=lambda t, i: W.BLUE if t > 0.86 else GLOVE)
    tube(w, [c + P(190, 0, 100), c + P(300, 6, 0), c + P(350, -6, -120)], [48, 42, 32], GLOVE, PG, 9, 48); spin(c + P(0, 0, 200), [(0, 178), (150, 196), (180, 214)], "and it has got a sleeve on", lambda m, a, i: W.BLUE if i % 4 == 0 else REAL, 54, 15, ax=Z)
    PH = "that is the hammer and it is coming down"; q = P(-150, 640, -330); d = W.unit(P(0.93, 0.34, 0.12)); u_ = W.unit(P(-0.34, 0.93, 0)); spin(q - u_ * 210, [(0, 150), (150, 150), (170, 104), (270, 104), (290, 140), (400, 140)], PH, lambda m, a, i: W.BLUE if m in (1, 3) else REAL, 54, 18, ax=u_, sx=d); disc(q - u_ * 214, -u_, 130, REAL, PH, 44, 16); disc(q + u_ * 194, u_, 120, REAL, PH, 44, 16)
    tube(w, [q + d * 120, q + d * 420, q + d * 700, q + d * 1010], [52, 46, 50, 60], TABLE, "and that is the handle", 9, 56, bands=lambda t, i: W.BLUE if t > 0.72 and int(t * 26) % 2 else TABLE)
    [fill(w, P(-150 + 190 * z, 180 - 90 * abs(z) + 0 * m, -520) - UP * 0 + UP * (62 * m), P(0, 0, -1), W.unit(P(-0.34, 0.93, 0)), (16, 13, 54), W.BLUE, "and that is how fast", 446, 1130) for z in (-1, 1) for m in range(4) if np.linalg.norm(P(-150 + 190 * z, 180 - 90 * abs(z) + 62 * m, -520)) > 470]
    # that is the box and that is your own hand, it is quite all right, and those are the brushes
    PB = "that is the box and your own one is in there"; b = P(500, FY + 14, -330)
    for i in range(5):
        for j_ in range(4): fill(w, b + P((i - 2) * 64, 260, (j_ - 1.5) * 64), UP, X, (59, 16, 59), TABLE, PB, 446, 1130); [fill(w, b + P(e * 164, 32 + 60 * j_, (i - 2) * 56), X * e, UP, (52, 16, 56), TABLE if i % 2 else W.BLUE, PB, 446, 1130) for e in (-1, 1)]
    ball(b + P(0, 60, 40), P(84, 44, 90), REAL, "and that is your own hand and it has gone cold", 32, 14, None, None); [tube(w, [b + P(x, 56, -40), b + P(x * 1.3, 62, -110), b + P(x * 1.4, 44, -170)], [21, 19, 14], REAL, "and that is your own hand and it has gone cold", 7, 34) for x in (-60, -20, 20, 60)]
    PR = "and those are the little brushes and she does them together"
    for tip, up_ in ((P(-110, FY + 176, -560), W.unit(P(-0.55, 0.8, -0.3))), (P(330, FY + 330, -600), W.unit(P(0.35, 0.8, -0.35)))): spin(tip, [(0, 6), (50, 24), (84, 20)], PR, lambda m, a, i: REAL, 20, 11, ax=up_, sx=W.unit(np.cross(up_, Z))); rod(tip + up_ * 90, tip + up_ * 128, 32, W.BLUE, PR, 36); tube(w, [tip + up_ * 128, tip + up_ * 230, tip + up_ * 330], [16, 18, 9], TABLE, PR, 6, 46)
    # that is him and he has jumped, and those are the ones who are next and they are not going to jump
    PM = "that is him and he has jumped right up"; h = P(-500, -300, -560); f = W.unit(P(0.5, -0.1, -1)); man(w, h, W.unit(UP - X * 0.25), f, REAL, 1.9, ((0.3, 1.4), (0.3, 1.4)), 0.9, part=PM); hd(h + W.unit(UP - X * 0.25) * 372, 54, W.unit(f - UP * 0.4), W.BLUE, TABLE, PM)
    PC = "and that is his chair and it has gone over"; c = P(-560, FY + 60, -500); [fill(w, c + X * i * 50 + UP * j_ * 50, Z, X, (46, 16, 46), TABLE, PC, 446, 1130) for i in (-0.5, 0.5) for j_ in (-0.5, 0.5)]; [rod(c + X * e * 44 + UP * k * 40 - Z * 10, c + X * e * 44 + UP * k * 40 - Z * 100, 16, TABLE, PC, 42) for e in (-1, 1) for k in (-1, 1)]
    PQ = "those are the ones who are next and they say they will not jump"
    for g in range(8): a = math.radians(-8 + 28 * g); c = P(math.cos(a) * 820, FY + 10, math.sin(a) * 800); f = P(-math.cos(a), 0, -math.sin(a)); man(w, c, UP, f, (REAL, GLOVE, TABLE)[g % 3], 1.6, ((0.5, -0.1), (0.5, -0.1)), 0.0, part=PQ); hd(c + UP * 314, 45, f, W.BLUE, (TABLE, REAL, GLOVE)[g % 3], PQ, 0.7 if g % 2 else 0.0)

    floors.lay(w, "harlequin", FY - 6, "and that is the table cloth", TABLE, GLOVE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the rubber hand and it is from the joke shop", "and those are the little brushes and she does them together", "that is the box and your own one is in there", "and that is your own hand and it has gone cold", "that is him and he has jumped right up")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hammer": eye([-60, 160, -1950], [0, 0, 0], 94),
    "glove": eye([0, -100, -1850], [0, -660, -500], 56),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Festmasks", "cytoplasm": ("Pip", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WindPine", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("PeacockSpider", "Mass", 4), ("Paradisaea", "Time", 4), ("ViolinBeetle", "Charge", 4), ("Argusianus", "Space", 4), ("Cacatua", "Space", 4))]
HIVES = []
