"""Shhh. Count. Do not say the numbers out loud.
"""
import math

import numpy as np

from figures import fill, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hecountedthecricketandheaddedfortyanditwaswarm"
SEED = 4332
NAME = "You Do Not Need the One on the Wall"
DESCRIPTION = "And there is a man in the grass with a fiddle, and he is as big as a bean, and it is his elbows. And if it is hot he plays fast. And if it is cold he plays slow, and he sounds as if he is thinking about his mother. And there was a man on his porch who could not sleep. And he had got a watch. And he listened to it, and he counted, and then he went and looked at the thermometer. And he did it every night. And his wife said, are you coming in. And then he had got it! You count him for a quarter of a minute. And you put forty on. And that is it, that is how warm it is, and he is as good as the one on the wall. And there was one in the hedge and one behind the shed and they were all saying the same thing. They were all saying seventy two. And there was one who said seventy, and he was sitting in the shade. And then it got to be September, and he went down, and he went down. And one night it was forty and nothing. And he put his coat on, and he went in."
SUBJECT = "Amos Dolbear 1897, the cricket as a thermometer, count the chirps in a quarter minute and add forty"
ORIGIN = {
    "maker": "a man on a porch who could not sleep",
    "today": "a watch and the number forty",
    "needs": "somebody the size of a bean with a fiddle",
}
CRICK, DIAL, HOT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, rod, disc, rows, hd, spin = on(w, "ball", "rod", "disc", "rows", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the thermometer and it is round, and the core is the middle of it where the hand goes on
    FY = -800; PD = "that is the one on the wall and it is no better than him"; PN = "and that is the hand and it says seventy two"
    for r in range(4):
        R = 520 + 74 * r; n = round(math.tau * R / 74)
        for i in range(n):
            a = -2.2 + 4.4 * (i + 0.5) / n * 1.0 + 0; a = math.tau * (i + 0.5) / n; b = (math.degrees(a) + 90) % 360
            if b > 330 or b < 30: continue
            C = W.BLUE if r in (0, 3) and i % 2 else DIAL if b > 235 else W.BLUE if b > 160 and r == 1 else HOT if b < 150 else CRICK; fill(w, P(math.cos(a) * R, math.sin(a) * R, 40), P(0, 0, -1), P(math.cos(a), math.sin(a), 0), (math.tau * R / n * 0.93, 20, 70), C, PD, 446, 1130)
    for i in range(48): a = math.tau * i / 48; [fill(w, P(math.cos(a) * 850, math.sin(a) * 850, 20 + 44 * j_), P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (40, 34, 104), DIAL if i % 6 else W.BLUE, "and that is the brass edge", 446, 1130) for j_ in range(2)] if math.sin(a) * 850 > -700 else None
    a = math.radians(38); d = P(math.cos(a), math.sin(a), 0); s_ = P(-d[1], d[0], 0); [fill(w, d * (500 + 62 * m) - Z * 50, P(0, 0, -1), d, (66 - 9 * m, 24, 58), W.BLUE, PN, 446, 1130) for m in range(6)]
    # that is him and he has got his fiddle, and it is his elbows
    def cricket(c, f, k, C, Q):
        f = W.unit(f); s_ = np.cross(UP, f); rows(c + UP * 78 * k, P(46, 100, 48) * k, 27, 12, Q, lambda q, r, i: W.BLUE if r % 3 == 0 else C, lambda q: True, f, s_); h = c + f * 122 * k + UP * 96 * k; ball(h, P(40, 44, 40) * k, C, Q, 24, 12, None, None)
        for e in (-1, 1): b = c + UP * 80 * k + s_ * e * 58 * k; rod(b, b - f * 90 * k + UP * 120 * k + s_ * e * 24 * k, 21 * k, C, Q, 34); rod(b - f * 100 * k + UP * 112 * k + s_ * e * 26 * k, b - f * 160 * k - UP * 60 * k + s_ * e * 30 * k, 15 * k, W.BLUE, Q, 34); rod(h + UP * 40 * k + s_ * e * 14 * k, h + f * 110 * k + UP * 120 * k + s_ * e * 60 * k, 11, C, Q, 36); rod(c + f * 40 * k + s_ * e * 50 * k + UP * 60 * k, c + f * 60 * k + s_ * e * 86 * k, 13, C, Q, 32)
    PC = "that is him and he is as big as a bean"; c = P(-330, FY + 20, -690); cricket(c, P(0.7, 0, -0.7), 1.5, CRICK, PC); q = c + P(130, 90, -150); PV = "and that is his fiddle"; disc(q, P(0, 0, -1), 60, HOT, PV, 30, 24); disc(q + P(56, 60, 0), P(0, 0, -1), 42, HOT, PV, 26, 24); rod(q + P(90, 96, 0), q + P(170, 180, 0), 17, W.BLUE, PV, 34)
    # that is the man and that is his watch, and that is his wife and she says are you coming in
    PM = "that is the man on the porch and he is counting"; c = P(130, FY + 14, -760); f = W.unit(P(-0.6, 0.1, -0.7)); PQ = "and that is his rocking chair"; [rod(c + P(e * 92, 20, -120), c + P(e * 92, 20, 130), 22, DIAL, PQ, 48) for e in (-1, 1)]; disc(c + UP * 110, UP, 92, DIAL, PQ, 44, 14); [rod(c + P(-70 + 47 * m, 130, 104), c + P(-70 + 47 * m, 340, 130), 17, DIAL if m % 2 else W.BLUE, PQ, 48) for m in range(4)]
    spin(c + UP * 122, [(0, 76), (100, 66), (164, 50), (190, 24)], PM, lambda m, a, i: W.BLUE if i % 4 == 0 else HOT, 34, 12); hd(c + UP * 370, 52, f, W.BLUE, CRICK, PM); [tube(w, [c + P(e * 36, 126, -66), c + P(e * 40, 118, -140), c + P(e * 40, 10, -146)], [24, 22, 19], CRICK, PM, 6, 36) for e in (-1, 1)]; disc(c + P(-104, 270, -100), f, 44, DIAL, "and that is his watch and he is only using a quarter of it", 26, 12)
    PW = "that is his wife and she says are you coming in"; c = P(470, FY + 14, -600); f = W.unit(P(-0.9, 0.05, -0.4)); spin(c, [(0, 120), (160, 78), (270, 58), (304, 28)], PW, lambda m, a, i: W.BLUE if i % 5 == 0 else DIAL, 38, 12); hd(c + UP * 362, 52, f, W.BLUE, HOT, PW, 1.5)
    PG = "and that is the long grass"; PO = "those are the other ones and they are all saying seventy two"
    for g in range(26): a = math.radians(-22 + 9 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); c = o * (740 + 90 * (g % 2)) + UP * (FY + 14); tube(w, [c, c + UP * 170 + s_ * 20 * math.sin(g), c + UP * (300 + 60 * (g % 3)) + s_ * 90 * math.sin(g * 1.7)], [24, 18, 9], CRICK if g % 3 else W.BLUE, PG, 5, 56)
    for g in range(5): a = math.radians(18 + 36 * g); o = P(math.cos(a), 0, math.sin(a)); cricket(o * 650 + UP * (FY + 20), -o + P(0.4, 0, 0), 1.0, (HOT, CRICK, DIAL)[g % 3], PO)

    floors.lay(w, "planks", FY - 6, "and that is the porch", HOT, CRICK)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the hand and it says seventy two", "and that is his fiddle", "that is him and he is as big as a bean", "and that is his watch and he is only using a quarter of it", "that is the man on the porch and he is counting", "that is his wife and she says are you coming in")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "dial": eye([-60, 160, -1950], [0, 80, 0], 98),
    "fiddle": eye([0, -330, -1850], [-40, -600, -700], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Clocks", "membrane": "Fiddles", "cytoplasm": ("Note", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PaperLantern", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Actias", "Charge", 4), ("Vipera", "Charge", 4), ("VampireSquid", "Time", 4), ("Monitor", "Space", 4), ("Anglerfish", "Charge", 2))]
HIVES = []
