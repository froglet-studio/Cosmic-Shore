"""You can have it now. Or you can wait. I am only going out there.
"""
import math

import numpy as np

from figures import fill, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "therewasonemarshmallowandtheladysaidyoucouldhavetwo"
SEED = 4369
NAME = "He Turned His Chair Round So It Could Not See Him"
DESCRIPTION = "And there is a room and there is a table and there is a plate. And there is one marshmallow. And the lady says, I am going out. And if you do not eat it, then you can have two. And if you can not wait then you ring the bell. And she shut the door. And there is a window and they were all behind it. And he looked at it. And he put his hands over his eyes. And then he looked through his fingers. And he smelled it. And he turned his chair round. And there was a girl who sang to it. And there was a boy who stroked it like it was a mouse! And there was one who took a lick and then he put it back with the lick at the bottom. And there was one who just ate it, before the lady had finished talking. And it was fifteen minutes, and that is all of your life when you are four. And they asked them all again when they were as old as my mum. And they thought that the ones who waited would be better. And it was not really that. It was only if you thought that she was going to come back."
SUBJECT = "Stanford marshmallow test, Walter Mischel 1970, delayed gratification, replication 2018 Watts"
ORIGIN = {
    "maker": "a bell that you ring if you can not",
    "today": "a window with everybody behind it",
    "needs": "somebody who thought that she was coming back",
}
BOY, SWEET, ROOM = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    def mask(fn, z, part, s=74):
        for i in range(-14, 15):
            for j_ in range(-14, 15):
                x, y = i * s + s / 2 * (j_ % 2), j_ * s * 0.97 + 10; C = fn(x, y)
                if C is not None and 468 < math.hypot(x, y) < 1062 and y > -700: fill(w, P(x, y, z), P(0, 0, -1), UP, (s - 5, 18, s - 7), C, part, 446, 1130)
    # that is him and he is not looking, and the core is his mouth and it is watering
    FY = -800; PF = "that is him and he is not looking"; PH = "and those are his hands and there is a gap"; PE = "and that is his eye and it is looking through the gap"
    def face(x, y):
        a = abs(x); q = (x / 760) ** 2 + ((y - 190) / 820) ** 2
        if math.hypot(a - 800, y - 200) < 130: return W.BLUE if math.hypot(a - 800, y - 200) < 62 else BOY
        if q > 1: return None
        if y > 860 - 0.10 * a + 50 * math.cos(x / 62): return ROOM
        return BOY
    mask(face, 70, PF)
    for i in range(26): a = math.tau * (i + 0.5) / 26; fill(w, P(math.cos(a) * 508, math.sin(a) * 508, 6), P(0, 0, -1), P(-math.sin(a), math.cos(a), 0), (62, 20, 112), W.BLUE if math.sin(a) > 0.45 else ROOM, "and that is his mouth and it is watering", 446, 1130)
    for e in (-1, 1):
        ball(P(e * 330, 650, -20), P(84, 84, 44), W.BLUE, PE, 27, 14, None, None); ball(P(e * 318, 650, -78), P(34, 34, 22), ROOM, PE, 19, 12, None, None)
        for m in range(4):
            x0 = 640 - 26 * m; a, b = P(e * x0, 480 + 88 * m, -150), P(e * (150 + 20 * abs(m - 1)), 520 + 104 * m + (40 if m > 1 else 0), -150); d = b - a; L = np.linalg.norm(d); d = d / L; n = 6
            [fill(w, a + d * (L * (k + 0.5) / n) + P(0, 0, -40 * math.sin(math.pi * (k + 0.5) / n)), P(0, 0, -1), d, (76, 20, L / n * 0.92), W.BLUE if k == n - 1 else SWEET, PH, 446, 1130) for k in range(n)]
        [fill(w, P(e * (706 + 40 * abs(m - 1.5) * 0), 470 + 84 * m, -140), P(0, 0, -1), UP, (110, 22, 78), SWEET, PH, 446, 1130) for m in range(5) if math.hypot(706, 470 + 84 * m) < 1080]
        [fill(w, P(e * (740 + 22 * m), 380 - 82 * m, -150 - 12 * m), P(0, 0, -1), UP, (150, 22, 76), ROOM if m > 2 else SWEET, "and those are his arms", 446, 1130) for m in range(11) if math.hypot(740 + 22 * m, 380 - 82 * m) < 1080]
    # that is the table and that is the plate and that is IT, and that is the bell
    PT0 = "that is the table"; c = P(0, FY + 14, -760); [fill(w, c + P(80 * x, 160, 78 * z), UP, X, (74, 20, 75), W.BLUE if (x + z) % 4 == 0 else ROOM, PT0, 446, 1130) for x in range(-3, 4) for z in (-1, 0, 1)]; [rod(c + P(e * 230, 0, u * 80), c + P(e * 230, 146, u * 80), 22, ROOM, PT0, 46) for e in (-1, 1) for u in (-1, 1)]
    PM = "and that is IT"; disc(c + P(-40, 180, 0), UP, 110, W.BLUE, "and that is the plate", 40, 12); spin(c + P(-40, 192, 0), [(0, 64), (56, 70), (100, 60)], PM, lambda m, a, i: SWEET if i % 4 else W.BLUE, 34, 13); disc(c + P(-40, 298, 0), UP, 58, SWEET, PM, 28, 12); PB = "that is the bell and he is not going to ring it"; spin(c + P(170, 176, 0), [(0, 58), (40, 46), (70, 20)], PB, lambda m, a, i: W.BLUE if i % 4 == 0 else BOY, 28, 12); ball(c + P(170, 262, 0), P(17, 17, 17), W.BLUE, PB, 14, 11, None, None)
    def child(c, f, C, D, Q, k=1.0): f = W.unit(f); s_ = np.cross(UP, f); fill(w, c + UP * 80 * k, UP, s_, (110 * k, 18, 120 * k), ROOM, Q, 446, 1130); [fill(w, c - f * 66 * k + UP * (126 + 72 * m) * k, -f, s_, (68 * k, 16, 120 * k), ROOM if m else W.BLUE, Q, 446, 1130) for m in range(2)]; spin(c + UP * 94 * k, [(0, 60 * k), (96 * k, 52 * k), (136 * k, 26 * k)], Q, lambda m, a, i: C, 34, 12); hd(c + UP * 282 * k, 56 * k, W.unit(f + UP * 0.1), W.BLUE, D, Q); [rod(c + s_ * e * 48 * k, c + s_ * e * 48 * k + UP * 70 * k, 13, ROOM, Q, 34) for e in (-1, 1)]
    child(P(-400, FY + 14, -650), P(-0.8, 0, -0.5), SWEET, BOY, "that is the one who turned the chair round", 1.2); child(P(420, FY + 14, -640), P(-0.8, 0, -0.5), BOY, SWEET, "and that is the one who sang to it", 1.2)
    PO = "those are all the people behind the window"
    for g in range(10): a = math.radians(0 + 20 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * 810 + UP * (FY + 14); C = (BOY, SWEET, ROOM)[g % 3]; spin(c, [(0, 112), (170, 90), (280, 60), (314, 30)], PO, lambda m, a_, i, C=C: W.BLUE if i % 5 == 0 else C, 44, 12); hd(c + UP * 370, 54, W.unit(-o), W.BLUE, (SWEET, ROOM, BOY)[g % 3], PO)

    floors.lay(w, "steps", FY - 6, "and that is the floor and you could count the squares", SWEET, ROOM)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is IT", "and that is his eye and it is looking through the gap", "that is the bell and he is not going to ring it", "and that is the plate", "that is the one who turned the chair round", "and that is the one who sang to it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-60, 160, -1950], [0, 60, 0], 98),
    "it": eye([0, -330, -1850], [0, -580, -740], 56),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Cartwheels", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fritillary", "element": "Mass", "count": 4, "cap": 5, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mouse", "Mass", 4), ("Uroplatus", "Time", 4), ("Chlamydoselachus", "Space", 4), ("Lepas", "Charge", 4), ("Clawfish", "Time", 4))]
HIVES = []
