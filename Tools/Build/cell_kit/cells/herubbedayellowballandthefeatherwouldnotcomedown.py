"""Give it a rub. Now hold the feather over it and let go.
"""
import math

import numpy as np

from figures import fill, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "herubbedayellowballandthefeatherwouldnotcomedown"
SEED = 4338
NAME = "He Walked All Round the Room and It Never Touched Him"
DESCRIPTION = "And he was a mayor and he had a beard. And he melted a lot of sulphur and he poured it in a glass ball as big as a baby's head, and then he smashed the glass. And he should not have bothered, because the glass would have done just as well. And he put a stick through it so that it was like an apple with a handle, and he put it on two legs, and he turned it, and he put his hand on it. And that was all. It was only his dry hand. And it crackled! And in the dark it had a little light on it, like sugar when you hit it. And he had a feather, and it jumped on the ball. And then it had had enough and it jumped off again. And then it would not come back! And it hung there in the air over the ball. And he picked the ball up by its handle and he walked, and the feather went in front of him, all round the room. And he made it go to somebody's nose. And it kissed them on the nose and it went back. And he wrote it in a book, and he did not know what it was. And it was what is in the plug."
SUBJECT = "Otto von Guericke 1663 sulphur globe on an axle, rubbed by hand, a feather floats before it, first electric machine"
ORIGIN = {
    "maker": "a mayor with a beard",
    "today": "a dry hand",
    "needs": "a feather that had had enough",
}
SULPH, MAYOR, WOOD = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, rod, rows, hd, spin = on(w, "ball", "rod", "rows", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the ball and it is as yellow as a lemon, and the core is what is in it and nobody knew
    FY = -800; PB = "that is the ball and it was in a glass one and he smashed it"; PX = "and that is the stick through it and that is the handle"
    rows(P(0, 0, 0), P(560, 560, 560), 78, 17, PB, lambda q, r, i: W.BLUE if (r * 2 + i * 3) % 11 == 0 else SULPH, lambda q: abs(q[2]) < 0.62 and not (q[1] < -0.9), P(1, 0, 0), P(0, 1, 0))
    [rod(P(e * 590, 0, 0), P(e * 1010, 0, 0), 48, WOOD, PX, 74, 7) for e in (-1, 1)]; [fill(w, P(1000 + 0, -80 - 70 * m, -30 - 6 * m), P(0, 0, -1), UP, (60, 40, 66), W.BLUE if m == 2 else WOOD, PX, 446, 1130) for m in range(3)]
    PL = "and those are the two legs"; [rod(P(e * 800, -60, 0), P(e * 760, -690, z), 40, WOOD, PL, 74, 6) for e in (-1, 1) for z in (-230, 230)]; [rod(P(e * 772, -480, -150), P(e * 772, -480, 150), 24, W.BLUE, PL, 60) for e in (-1, 1)]
    PK = "and that is the crackle and you can only see it in the dark"
    for g in range(15):
        a = math.radians(12 + 11.2 * g); d = P(math.cos(a), math.sin(a), 0); s_ = P(-d[1], d[0], 0); q = d * 640; [fill(w, q + d * (30 + 48 * m) + s_ * (22 if m % 2 else -22), P(0, 0, -1), W.unit(d + s_ * (0.9 if m % 2 else -0.9)), (20, 16, 66 - 8 * m), SULPH if m % 2 else W.BLUE, PK, 446, 1130) for m in range(3 + g % 2)] if abs(a - math.pi / 2) > 0.25 else None
    # that is the feather and it will not come down
    PF = "that is the feather and it will not come down"; pts = [P(-190 + 62 * m, 880 + 70 * math.sin(m * 0.55), -70) for m in range(7)]
    for m, (a, b) in enumerate(zip(pts, pts[1:])): d = W.unit(b - a); u_ = P(-d[1], d[0], 0); fill(w, (a + b) / 2, P(0, 0, -1), d, (16, 22, 60), W.BLUE, PF, 446, 1130); [fill(w, (a + b) / 2 + u_ * e * 52 + d * 10, P(0, 0, -1), W.unit(u_ * e + d * 0.9), (40, 12, 92 - 9 * abs(m - 2)), MAYOR, PF, 446, 1130) for e in (-1, 1)]
    # that is him with his beard, and that is the other ball and he has got it by the handle, and that is the lady with the nose
    PM = "that is the mayor and that is his beard"; c = P(-200, FY + 14, -770); f = W.unit(P(0.8, 0.1, -0.6)); spin(c, [(0, 124), (170, 94), (280, 66), (312, 34)], PM, lambda m, a, i: W.BLUE if i % 6 == 0 else MAYOR, 40, 12); hd(c + UP * 372, 56, f, W.BLUE, WOOD, PM); [fill(w, c + UP * (318 - 32 * m) + W.unit(P(0.8, 0, -0.6)) * (84 + 6 * m), W.unit(P(0.8, 0.2, -0.6)), UP, (70 - 14 * m, 16, 30), WOOD, PM, 446, 1130) for m in range(4)]; q = c + P(170, 210, -60); ball(q, P(58, 58, 58), SULPH, "and that is the ball again and he is going for a walk with it", 27, 13, None, None); rod(c + P(90, 190, -60), q - X * 74, 15, WOOD, "and that is the ball again and he is going for a walk with it", 34)
    PN = "that is the lady and it has kissed her on the nose"; c = P(320, FY + 14, -720); f = W.unit(P(-0.95, 0.1, -0.3)); spin(c, [(0, 150), (150, 88), (270, 60), (304, 30)], PN, lambda m, a, i: W.BLUE if i % 4 == 0 else SULPH, 40, 12); hd(c + UP * 364, 54, f, W.BLUE, MAYOR, PN, 1.5); [fill(w, c + UP * (380 + 24 * m) + f * (92 + 26 * m), P(0, 0, -1), W.unit(f + UP), (30 - 6 * m, 12, 32), MAYOR, "and that is the feather again", 446, 1130) for m in range(3)]
    PO = "those are the people from the town and they came to be crackled"
    for g in range(9): a = math.radians(0 + 22.5 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * 800 + UP * (FY + 14); C = (WOOD, MAYOR, SULPH)[g % 3]; spin(c, [(0, 104), (140, 78), (240, 56), (272, 26)], PO, lambda m, a, i, C=C: W.BLUE if i % 5 == 0 else C, 40, 12); hd(c + UP * 330, 52, -o, W.BLUE, (MAYOR, SULPH, WOOD)[g % 3], PO); [fill(w, c + UP * (404 + 30 * m), UP, W.unit(P(1, 0, 0)), (124 - 50 * m, 20, 124 - 50 * m), (MAYOR, SULPH, WOOD)[g % 3], PO, 446, 1130) for m in range(2)]

    floors.lay(w, "bricks", FY - 6, "and that is his floor and he paid for it", MAYOR, WOOD)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the feather and it will not come down", "and that is the feather again", "and that is the crackle and you can only see it in the dark", "that is the mayor and that is his beard", "that is the lady and it has kissed her on the nose")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ball": eye([-60, 160, -1950], [0, 80, 0], 98),
    "walk": eye([0, -330, -1850], [0, -560, -720], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Molecule", "membrane": "Planets", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sturgeon", "Time", 4), ("Paddlefish", "Space", 4), ("Calopteryx", "Charge", 4), ("Betta", "Time", 4), ("Triops", "Charge", 4))]
HIVES = []
