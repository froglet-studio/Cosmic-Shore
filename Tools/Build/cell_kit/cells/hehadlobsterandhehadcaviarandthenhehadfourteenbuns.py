"""Just one more. It is only a little one. It is in hot milk.
"""
import math

import numpy as np

from figures import fill, man, on, sit, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hehadlobsterandhehadcaviarandthenhehadfourteenbuns"
SEED = 4203
NAME = "He Was the King and Nobody Liked to Say That Is Enough"
DESCRIPTION = "It was pancake day, and it was the day before you have to be good. And there was a king. And he had lobster. And he had caviar. And he had cabbage, it was sour, and he had smoked fish, and he had fizzy wine with it. And then it was pudding. And his best pudding was a bun. And it has got almond in the middle, and cream on the top, and a little lid, and it sits in a bowl of hot milk. And you have one. And he had one. And he had another one. And the man with the tray went out, and he came back. And he had fourteen. And everybody was watching, and they were counting without moving their mouths. And there was a lady with a fan, and she did it with the fan. And then he put his spoon down. And he said, ooh. And that was the end of the king. And in all the schools they know him, and they do not know anything else that he did, only the buns. And they still have them, on the same day. And everybody has one. And then you look at the plate. And there is one more. And you think about the king. And then you have it."
SUBJECT = "King Adolf Frederick of Sweden 1771, fourteen semlor in hot milk, Fat Tuesday supper"
ORIGIN = {
    "maker": "the fourteenth one",
    "today": "just one more, slurp, ooh, thud, flap flap",
    "needs": "one, on a plate, and you know you should not",
}
CREAM, BUN, COURT = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, hd = on(w, "ball", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the bun, it is as big as a church, the core is the almond bit, that is the cream, that is the lid, and that is the hot milk
    FY = -800; PB = "that is the bun and it is sitting in hot milk"
    for (i, v) in enumerate(W.fibonacci(900)):
        q = P(0, -60, 40) + v * P(780, 560, 760)
        if v[1] > 0.02 or q[1] < -540 or (v[2] < -0.5 and abs(q[0]) < 330 and q[1] > -330) or not 505 < np.linalg.norm(q) < 1080: continue
        fill(w, q, W.unit(v / P(780, 560, 760)), W.unit(np.cross(v, P(0.2, 1, 0.1))), (74, 18, 74), W.BLUE if i % 13 == 0 else BUN, PB, 446, 1130)
    PC = "that is the cream and it has got a wiggly edge"
    for r in range(4):
        for i in range(44):
            a = math.tau * (i + 0.5 * (r % 2)) / 44; R = (700, 660, 570, 500)[r] + 40 * math.sin(11 * a + r); y = (40, 118, 300, 372)[r]; q = P(math.cos(a) * R, y + 12 * math.sin(11 * a), math.sin(a) * R)
            if math.sin(a) < -0.5 and r in (0, 1) and abs(math.cos(a)) < 0.62: q = q + UP * -40 * (r == 0)
            if np.linalg.norm(q) > 505: fill(w, q, W.unit(P(math.cos(a), 0.5 - 0.3 * r, math.sin(a))), W.unit(P(-math.sin(a), 0, math.cos(a))), (84, 40, 70), W.BLUE if (i + r) % 4 == 0 else CREAM, PC, 446, 1130)
    PL = "that is the lid and it has got sugar on"
    for (i, v) in enumerate(W.fibonacci(620)):
        if v[1] < 0.05: continue
        q = P(70, 440, 60) + P(v[0] * 560, v[1] * 400 + 0.16 * v[0] * 560, v[2] * 560)
        if 520 < np.linalg.norm(q) < 1085: fill(w, q, W.unit(v / P(560, 400, 560)), W.unit(np.cross(v, P(0.3, 0.1, 1))), (70, 16, 70), W.BLUE if (i * 7) % 5 == 0 and v[1] > 0.4 else BUN, PL, 446, 1130)
    # that is the bowl, that is the king and that is his spoon, that is the man with the tray, and that is the lady counting with the fan
    PO = "that is the bowl"; [fill(w, P(math.cos(a) * R, y, math.sin(a) * R), W.unit(P(math.cos(a), -0.5, math.sin(a))), W.unit(P(-math.sin(a), 0, math.cos(a))), (80, 17, math.tau * R / 56 * 0.92), W.BLUE if (r == 2 and i % 2) or i % 14 == 0 else COURT, PO, 446, 1130) for (r, (R, y)) in enumerate(((700, -640), (775, -570), (840, -495))) for i in range(56) for a in [math.tau * (i + 0.5 * (r % 2)) / 56] if not (r == 2 and math.sin(a) < -0.9 and False)]
    PK = "that is the king and he has put his spoon down"; c = P(-60, FY + 10, -780); f = W.unit(P(0.3, 0, -1)); fill(w, c + UP * 45, UP, f, (120, 78, 100), BUN, PK, 446, 1130); fill(w, c + UP * 190 - f * 66, f, UP, (150, 18, 260), COURT, PK, 446, 1130); sit(w, c + UP * 96, f, CREAM, 1.8, ((0.5, 0.2), (0.7, 0.9)), PK); ball(c + UP * 190 + f * 34, P(74, 70, 64), CREAM, PK, 30, 14, None, None); hd(c + UP * 326, 52, f, W.BLUE, COURT, PK, False); [fill(w, c + UP * (392 + 12 * (g % 2)) + (f * math.cos(b) + X * math.sin(b)) * 44, f * math.cos(b) + X * math.sin(b), UP, (25, 12, 38 + 24 * (g % 2)), BUN if g % 2 else W.BLUE, PK, 446, 1130) for g in range(10) for b in [math.tau * g / 10]]
    PT5 = "that is the man with the tray and he is coming back"; c = P(250, FY + 10, -740); f = P(-1, 0, 0); man(w, c, UP, f, COURT, 1.7, ((0.9, 1.7), (0.9, 1.7)), 0.4, part=PT5); hd(c + UP * 333, 48, f, W.BLUE, BUN, PT5, False); q = c + f * 150 + UP * 236; fill(w, q, UP, X, (150, 13, 150), W.BLUE, PT5, 446, 1130); [ball(q + P(38 * u, 40, 38 * v), P(27, 24, 27), BUN, PT5, 17, 12, (lambda t: CREAM if abs(t[1]) < 0.3 else BUN), None) for u in (-1, 1) for v in (-1, 1)]

    for i in range(12):
        a = math.radians(-28 + (208 - (-28)) * i / max(1, 12 - 1)); c = P(math.cos(a) * 745, FY + 10, math.sin(a) * 745); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (COURT, CREAM)[i % len((COURT, CREAM))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.35, ((0.9, 2.0), (0.2, 0.3)), 0.15, part="those are the court and they are counting and not moving their mouths"); hd(c + UP * 1.35 * 196, 27 * 1.35, W.unit(f + UP * 0.3), W.BLUE, (COURT, CREAM)[(i + 1) % len((COURT, CREAM))], "those are the court and they are counting and not moving their mouths", i % 3 == 0)

    floors.lay(w, "planks", FY - 6, "that is the palace floor", COURT, BUN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the king and he has put his spoon down", "that is the man with the tray and he is coming back")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bun": eye([-60, 160, -1950], [0, 60, 0], 92),
    "king": eye([40, -350, -1980], [50, -620, -740], 44),
    "side": eye([-1350, 700, -1350], [0, 40, 0], 78),
}
PARTS = {"nucleus": "Candles", "membrane": "Chandeliers", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "OldManCactus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("AntLion", "Mass", 4), ("Cordylus", "Space", 4), ("Heloderma", "Charge", 4), ("Sidewinder", "Time", 3), ("Litocranius", "Mass", 4))]
HIVES = []
