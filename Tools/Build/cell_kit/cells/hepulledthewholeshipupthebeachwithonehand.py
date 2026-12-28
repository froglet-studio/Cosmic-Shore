"""Nobody help me. I am going to do it with one finger.
"""
import math

import numpy as np

from figures import fill, man, on, sit, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hepulledthewholeshipupthebeachwithonehand"
SEED = 4302
NAME = "The King Said That Now Everybody Has to Believe Him"
DESCRIPTION = "There was a man and he told the king, give me somewhere to stand and I can move the world. And the king said, well, there is a ship. And it was the biggest one they had, and it had got three masts. And it was on the beach, and it had been there for ever, because a hundred men could not get it in the water. And the king said, and we will leave everybody on it. And there were people and there were sacks and there was a cow. And he sat down on a chair. He did not even stand up. And he had some wheels with a rope round, and it went round one and round the next one and round the next one, and there were ever so many. And he got the end of it in one hand and he pulled. And nothing went. And he went on pulling, and there was a great big heap of rope next to him, and it was up to his knees. And then the king saw a bird, and it had been behind the ship, and now it was in front. And it was moving! It was going along as if it was in the sea already. And there was a tiny creak. And the people on it were still having their lunch. And he had not gone red. And the king said, stop, stop, put it back, my shoes. And he had pulled in five miles of rope and the ship had gone as far as the ice cream man."
SUBJECT = "Archimedes pulls the laden ship Syracusia alone with compound pulleys in front of King Hiero of Syracuse"
ORIGIN = {
    "maker": "a king who had said it for a joke",
    "today": "one finger",
    "needs": "moo",
}
SHIP, SEA, ROPE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the ship, it is the biggest one they have got, and the core is down in the middle of it
    FY = -800; PS = "that is the ship and it has been there for ever"
    def wd(t): return 505 * max(0.0, 1 - abs(t) ** 2.6) ** 0.5 + 16
    for i in range(24):
        t = (i - 11.5) / 12; x = 960 * t; R = wd(t); lift = 170 * abs(t) ** 3
        for j_ in range(13):
            b = math.radians(180 + 15 * j_); q = P(x, math.sin(b) * R * 0.98 + lift + 30, math.cos(b) * R)
            if R < 90 and j_ % 3: continue
            fill(w, q, W.unit(P(0.55 * t * abs(t), math.sin(b), math.cos(b))), X, (max(20, math.radians(15) * R * 0.92), 17, 74), W.BLUE if j_ in (1, 11) and i % 2 else ROPE if j_ in (2, 10) else SHIP, PS, 446, 1130)
        for e in (-1, 1): fill(w, P(x, lift + 134, e * (R + 12)), Z * e, X, (54, 24, 74), W.BLUE if i % 4 == 0 else SHIP, "and that is the rail", 446, 1130)
    # those are the masts, there are three, and those are the sails
    PM = "those are the sails and there are three"
    for g, (x, h, sw) in enumerate(((-560, 800, 210), (0, 1030, 300), (560, 800, 210))):
        rod(P(x, 480 if g == 1 else 180, 60), P(x, h, 60), 24, SHIP, "and those are the masts", 80); n = 4 if g != 1 else 5
        for j_ in range(5):
            y = h - 70 - 76 * j_
            if g == 1 and y < 520 or y < 330: continue
            [fill(w, P(x + (i - (n - 1) / 2) * sw * 2 / n, y, 10 - 90 * math.cos((j_ - 1.5) * 0.55) * math.cos((i - (n - 1) / 2) * 0.6)), W.unit(P(0.25 * (i - (n - 1) / 2), 0.2 * (1.5 - j_), -1)), X, (71, 13, sw * 2 / n * 0.93), W.BLUE if j_ == 1 else SEA, PM, 446, 1130) for i in range(n)]
    # those are the people and they are having their lunch, and that is the cow
    PP = "those are the people on it and they are having their lunch"
    for g, x in enumerate((-740, -600, -470, 480, 620)): c = P(x, 130 + 90 * abs(x / 960) ** 3, -wd(x / 960) * 0.72); man(w, c, UP, P(0, 0, -1), (SEA, ROPE)[g % 2], 0.85, ((1.0, 1.7), (0.4, 0.5)), 0.0, part=PP); hd(c + UP * 167, 27, P(0, 0, -1), W.BLUE, (SHIP, SEA)[g % 2], PP)
    PC = "that is the cow and nobody told her to get off"; c = P(760, 210, -120); ball(c + UP * 60, P(104, 62, 58), ROPE, PC, 36, 13, lambda v: W.BLUE if math.sin(v[0] * 7 + v[1] * 5) > 0.3 else ROPE, None); h = c + P(-150, 100, -20); ball(h, P(50, 40, 40), ROPE, PC, 25, 12, lambda v: W.BLUE if v[0] < -0.6 else ROPE, None); [fill(w, h + P(6, 40, z * 26), Z, W.unit(P(0, 1, z * 0.6)), (12, 12, 38), W.BLUE, PC, 446, 1130) for z in (-1, 1)]; [fill(w, c + P(x, -26, z), X, UP, (22, 22, 74), ROPE, PC, 446, 1130) for x in (-66, 66) for z in (-30, 30)]
    # that is the rope and it goes round and round and round, and that is him
    PR = "that is the rope and it goes round all of them"
    wh = [(P(800, -300, -430), 92), (P(610, -470, -560), 104), (P(380, -350, -640), 84), (P(170, -500, -690), 96)]
    for q, R in wh: spin(q + Z * 26, [(0, R), (3, R + 26)], "and those are the wheels", lambda m, a, i: SHIP if i % 3 else W.BLUE, 40, 14, ax=-Z, sx=X); spin(q + Z * 22, [(0, R - 14), (52, R - 14)], "and those are the wheels", lambda m, a, i: ROPE, 40, 13, ax=-Z, sx=X); [fill(w, q + (X * math.cos(b) + UP * math.sin(b)) * R * 0.45, -Z, X * math.cos(b) + UP * math.sin(b), (26, 14, R * 0.6), SHIP, "and those are the wheels", 446, 1130) for n in range(5) for b in [math.tau * n / 5 + 0.4]]
    pts = [P(900, 100, -240), wh[0][0] + P(96, 20, -10), wh[0][0] + P(0, -108, -10), wh[1][0] + P(20, 116, -10), wh[1][0] + P(-116, 0, -10), wh[2][0] + P(60, -88, -10), wh[2][0] + P(-60, 78, -10), wh[3][0] + P(66, 88, -10), wh[3][0] + P(-60, 92, -10), P(-20, -520, -740), P(-150, -570, -770)]; tube(w, pts, [17] * len(pts), ROPE, PR, 6, 46, bands=lambda t, i: W.BLUE if int(t * 60) % 4 == 0 else ROPE)
    PH = "that is him and he did not even stand up"; c = P(-300, FY + 74, -760); f = W.unit(P(0.9, 0, -0.3)); sit(w, c + UP * 60, f, SEA, 1.9, ((1.3, 1.5), (0.2, 0.2)), PH); hd(c + UP * (60 + 232), 56, f, W.BLUE, SHIP, PH, 0.6); [fill(w, c - f * 60 + UP * (150 + 52 * m), f, UP, (120, 18, 48), SHIP, "and that is the chair", 446, 1130) for m in range(3)]; [fill(w, c + P(x, -20, z), X, UP, (22, 22, 74), SHIP, "and that is the chair", 446, 1130) for x in (-50, 50) for z in (-44, 44)]
    PQ = "that is all the rope and it is up to his knees"; [fill(w, P(20 + math.cos(b) * R, FY + 30 + 30 * k_, -780 + math.sin(b) * R * 0.7), UP, W.unit(P(-math.sin(b), 0, math.cos(b) * 0.7)), (30, 26, R * math.tau / n * 0.86), W.BLUE if (i + k_) % 6 == 0 else ROPE, PQ, 446, 1130) for k_ in range(5) for R, n in ((116 - 12 * k_, 13), (74 - 8 * k_, 9)) for i in range(n) for b in [math.tau * (i + 0.5 * (k_ % 2)) / n]]
    PK = "that is the king and he can see a bird"; c = P(-640, FY + 14, -480); f = W.unit(P(0.6, 0, -0.8)); s_ = np.cross(UP, f); spin(c, [(0, 126), (160, 84), (260, 78), (322, 38)], PK, lambda m, a, i: W.BLUE if i % 5 == 0 else ROPE, 42, 13); hd(c + UP * 382, 54, f, W.BLUE, SEA, PK); [fill(w, c + UP * 452 + P(math.cos(b), 0, math.sin(b)) * 50, P(math.cos(b), 0, math.sin(b)), UP, (28, 13, 50 if i % 2 else 28), SHIP, PK, 446, 1130) for i in range(9) for b in [math.tau * i / 9]]

    floors.lay(w, "ripples", FY - 6, "and that is the beach and that is where the ice cream man is", SEA, ROPE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are the people on it and they are having their lunch", "that is the cow and nobody told her to get off", "and those are the wheels", "that is the rope and it goes round all of them", "that is him and he did not even stand up", "and that is the chair", "that is all the rope and it is up to his knees", "that is the king and he can see a bird")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ship": eye([-60, 260, -1950], [0, 80, 0], 98),
    "him": eye([0, -330, -1850], [-60, -560, -740], 56),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Kites", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TableCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Heterocentrotus", "Time", 4), ("Uca", "Mass", 4), ("Mola", "Charge", 2), ("Amblyrhynchus", "Space", 4), ("CombJelly", "Charge", 4))]
HIVES = []
