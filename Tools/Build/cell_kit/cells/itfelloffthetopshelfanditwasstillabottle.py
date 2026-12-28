"""It fell off the top shelf. And look at it. LOOK at it.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "itfelloffthetopshelfanditwasstillabottle"
SEED = 4246
NAME = "Somebody Did Not Wash It Up and It Was a Good Thing"
DESCRIPTION = "He was up a ladder and he was getting something down, and he got it with his elbow. And it was a glass bottle, and it fell a very long way, and he shut his eyes. And it went crack. And he looked. And it was all broken, and it was all still there. And it was like a spider had been, all over it, but it was a bottle, and it was standing up. And he said, who had this last. And there was a boy, and he said, me sir, and he said, I did not wash it up sir. And there had been some stuff in it and it had dried, and it had left a skin on the inside, and you could not see it, and it was holding hands with all of the bits. And he put a label on it and he put it back. And he forgot. And then in the paper there were cars, and they had gone bump, and it was the window that got you. And he put down his toast. And he went up the ladder in his slippers. And by the next night he had done it, two glasses and a skin in between, like a jam sandwich. And nobody wanted to buy it. And they put it in the gas masks. And now it is in everything. And there is a car, and a stone has come up, and there is a star in the window, and it is only a star. And there is a man behind it, and he has got a hat on, and he is saying a rude word, and he is all right."
SUBJECT = "Laminated safety glass, Edouard Benedictus 1903, celluloid film in a dropped flask, windscreen that cracks like a web"
ORIGIN = {
    "maker": "a man on a ladder, with his elbow",
    "today": "it is still a bottle",
    "needs": "the washing up, one day",
}
SKIN, SHARDS, ROOM = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    rod, disc, hd, spin = on(w, "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the bottle, it is all broken and it is all still there, and the core is what was in it last
    FY = -800; PB = "that is the bottle and it is all still there"
    prof = [(-560, 0), (-560, 700), (-500, 745), (380, 470), (560, 250), (800, 190), (850, 250)]
    def crack(m, a, i):
        if math.sin(a) < -0.40 and m in (2, 3): return None
        return W.BLUE if (i * 5 + m * 3) % 13 == 0 else SHARDS
    spin(P(0, 40, 0), prof, PB, crack, 66, 14)
    # that is where it hit, and it is like a spider had been
    PW = "and it is like a spider had been"
    for g in range(16):
        a = math.tau * (g + 0.15 * math.sin(g * 2.3)) / 16; d = P(math.cos(a), math.sin(a) * 0.95, 0); r1 = 760 if abs(d[1]) < 0.7 else 640
        for m in range(8):
            r = 440 + 40 * m
            if r > r1 - 40 * (g % 3): continue
            fill(w, d * r + P(18 * math.sin(m * 1.9 + g), 14 * math.cos(m * 2.1 + g), -420 + 34 * m), Z, W.unit(d + P(-d[1], d[0], 0) * 0.35 * math.sin(m * 2.2 + g)), (13, 14, 42), W.BLUE if m % 3 == 2 else SKIN, PW, 446, 1130)
            if m in (1, 4): b = math.tau * (g + 0.5) / 16; e_ = P(math.cos(b), math.sin(b) * 0.95, 0); fill(w, e_ * (r - 6) + Z * (-420 + 34 * m), Z, P(-math.sin(b), math.cos(b), 0), (13, 14, math.tau * r / 16 * 0.80), SKIN, PW, 446, 1130)
    # that is the man on the ladder and it was his elbow
    PL = "that is the ladder"; c = P(720, FY + 6, -420)
    for e in (-1, 1): rod(c + X * 0 + Z * e * 62, c + P(-60, 900, 0) + Z * e * 50, 26, ROOM, PL, 48)
    [fill(w, c + P(-60 * (m + 0.5) / 13, 40 + 66 * m, 0), X, Z, (22, 24, 100), W.BLUE if m % 3 == 0 else ROOM, PL, 446, 1130) for m in range(13)]
    PM = "that is him and he has got his eyes shut"; c = P(600, -260, -450); f = W.unit(P(-0.6, 0, -0.8)); man(w, c, UP, f, SKIN, 1.8, ((0.5, 1.3), (0.7, 0.6)), 0.2, part=PM); hd(c + UP * 352, 50, W.unit(f - UP * 0.4), W.BLUE, SHARDS, PM)
    # that is the boy and he did not wash it up
    PY = "that is the boy and he did not wash it up"; c = P(-190, FY + 10, -790); f = W.unit(P(0.25, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, ROOM, 1.7, ((0.8, 0.9), (0.2, 0.0)), 0.0, part=PY); hd(c + UP * 333, 50, f, W.BLUE, SKIN, PY); q = c + f * 60 + UP * 30; spin(c + f * 118 - s_ * 90 + UP * 290, [(0, 46), (56, 18), (84, 20)], "and that is the brush and a dirty one", lambda m, a, i: SHARDS if i % 3 else W.BLUE, 24, 11)
    PU = "and that is the rest of the washing up"
    for g in range(6): spin(P(-10 + 62 * (g % 3), FY + 12 + 62 * (g // 3), -850 + 20 * (g % 2)), [(0, 28), (24, 46), (28, 52)], PU, lambda m, a, i: (SHARDS, ROOM, SKIN)[g % 3] if i % 4 else W.BLUE, 24, 11)
    # that is the car, a stone has come up and it is only a star, and that is the man and he is all right
    PC = "that is the car"; c = P(330, FY + 40, -690); f = W.unit(P(-0.35, 0, -1)); s_ = np.cross(UP, f)
    for e in (-1, 1): [fill(w, c + s_ * e * 118 + f * (i - 2) * 58 + UP * (30 + 50 * j_), s_, f, (47, 18, 55), W.BLUE if (i + j_) % 5 == 0 else SKIN, PC, 446, 1130) for i in range(5) for j_ in range(2)]; [disc(c + s_ * e * 138 + f * x + UP * 6, s_, 50, ROOM, PC, 30, 18) for x in (-90, 96)]
    [fill(w, c + f * 146 + s_ * (i - 1.5) * 58 + UP * (30 + 50 * j_), f, UP, (55, 18, 47), SHARDS if j_ == 0 and i in (1, 2) else SKIN, PC, 446, 1130) for i in range(4) for j_ in range(2)]; [fill(w, c + f * (120 - 54 * m) + s_ * (i - 1.5) * 58 + UP * 106, UP, f, (55, 16, 50), SKIN, PC, 446, 1130) for i in range(4) for m in range(2)]
    PS = "and that is the window and it is only a star"; q = c + f * 40 + UP * 190
    for g in range(9): a = math.tau * g / 9; d = s_ * math.cos(a) + UP * math.sin(a) * 0.62; [fill(w, q + d * (26 + 40 * m), f, W.unit(d + np.cross(f, d) * 0.3 * (1 if (m + g) % 2 else -1)), (11, 13, 38), SHARDS, PS, 446, 1130) for m in range(3)]
    for i in range(6): fill(w, q + s_ * (i - 2.5) * 46 + UP * 92, f, s_, (24, 22, 43), SKIN, PC, 446, 1130)
    for e in (-1, 1): rod(q + s_ * e * 128 - UP * 76, q + s_ * e * 128 + UP * 92, 22, SKIN, PC, 40)
    PH = "and that is the man and he is saying a rude word"; h = c - f * 50 + UP * 190; hd(h, 48, f, W.BLUE, ROOM, PH); spin(h + UP * 34, [(0, 74), (3, 44), (44, 40), (46, 8)], PH, lambda m, a, i: ROOM, 28, 12)
    # and that is the jam sandwich, and those are the shelves
    PJ = "and that is how you make it and it is a jam sandwich"; c = P(-610, FY + 170, -400); n_ = W.unit(P(0.5, 0, -1)); s_ = np.cross(UP, n_)
    for t, C in enumerate((SHARDS, SKIN, SHARDS)): [fill(w, c + n_ * (t - 1) * 44 + s_ * (i - 1.5 + 0.5 * t) * 56 + UP * (j_ - 1.5) * 56, n_, UP, (52, 15, 52), W.BLUE if (i + j_) % 5 == 0 else C, PJ, 446, 1130) for i in range(4) for j_ in range(5)]
    PV = "those are the shelves"
    for g in range(15):
        a = math.radians(14 + 152 * g / 14); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-math.sin(a), 0, math.cos(a))
        for j_ in range(3): y = -640 + 250 * j_; r = math.sqrt(max(0, 1090 ** 2 - (abs(y) + 120) ** 2)); r = min(r, 900); fill(w, o * r + UP * y, UP, s_, (90, 18, r * 0.19 * 0.94), ROOM, PV, 446, 1130); spin(o * r + UP * (y + 14), [(0, 40), (90, 34), (120, 14), (150, 18)] if (g + j_) % 2 else [(0, 56), (100, 18), (150, 18)], PV, lambda m, a_, i: W.BLUE if i % 5 == 0 else (SKIN, SHARDS)[(g + j_) % 2], 40, 12)

    floors.lay(w, "floes", FY - 6, "and that is the floor and he had shut his eyes", SKIN, ROOM)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the window and it is only a star", "and that is the man and he is saying a rude word", "that is the car", "that is the boy and he did not wash it up", "that is him and he has got his eyes shut")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bottle": eye([-60, 160, -1950], [0, 60, 0], 92),
    "car": eye([60, -380, -1850], [90, -600, -720], 48),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Flasks", "membrane": "Tracery", "cytoplasm": ("Star", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Banana", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Space", 4), ("Cassida", "Mass", 3), ("Fox", "Time", 2), ("Sloth", "Mass", 2), ("Raccoon", "Charge", 2))]
HIVES = []
