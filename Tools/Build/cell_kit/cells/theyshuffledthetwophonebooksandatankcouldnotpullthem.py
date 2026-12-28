"""One page. One page. One page. I will be Monday.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyshuffledthetwophonebooksandatankcouldnotpullthem"
SEED = 4365
NAME = "There Was No Glue in It and It Was Only Pages"
DESCRIPTION = "And you get two phone books, and they are the big fat ones. And you open them, and you do one page from mine and then one page from yours, and one from mine and one from yours. And it takes all day. And you shut it. And now pull! And you can not. And it is not stuck with anything, it is only paper on paper. And so then they got my dad and his friends, and it was a tug of war. And then they hung a car on it, up in the air! And there was a man standing under it for a minute, and he was silly. And then they got two tanks. And they had to be real tanks. And a scientist did a sum about it, and she said that every page goes in a bit sideways because the middle is fat. And so when you pull it, it squashes, and when it squashes it holds on, and the more you pull the more it holds. And so it is you that is doing it. And if you just stop, and you blow on it, and you do it one page at a time, it comes apart and it does not mind."
SUBJECT = "Interleaved phone books friction puzzle, two tanks MythBusters 2008, self-amplified friction 2016 Alarcon and Restagno"
ORIGIN = {
    "maker": "two very fat books",
    "today": "two tanks and they had to be real tanks",
    "needs": "a man standing under a car for a minute",
}
LEFTB, RIGHTB, TANK = W.TEAMS


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is my book and that is your book, and they have got hold of each other, and the core is just where it holds on
    FY = -800; PA = "that is my book and it is A to K"; PB = "and that is your book and it is L to Z"; PC = "and those are the covers"
    for k in range(-8, 9):
        e = 1 if k % 2 else -1; y = 40 + 66 * k; C, Q = ((RIGHTB, PB) if e > 0 else (LEFTB, PA))
        for i in range(17):
            x = e * (980 - 92 * i)
            if e * x < -560: continue
            for z in (-60, 60):
                q = P(x, y * (1 + 0.10 * (e * x > 520)), z)
                if math.hypot(x, q[1]) > 482 and np.linalg.norm(q) < 1085 and q[1] > -640: fill(w, q, UP, X, (112, 10, 84), W.BLUE if i == 0 or (i + k) % 7 == 0 else C, Q, 446, 1130)
    for e in (-1, 1): [fill(w, P(e * (640 + 74 * j_), u * 660 + 40, z), UP, X, (112, 24, 68), LEFTB if e < 0 else RIGHTB, PC, 446, 1130) for u in (-1, 1) for j_ in range(4) for z in (-60, 60) if math.hypot(640 + 74 * j_, u * 660 + 40) < 1080]; [fill(w, P(e * 1024, 40 + 72 * m, z), X, UP, (112, 24, 66), W.BLUE if m % 3 == 0 else (LEFTB if e < 0 else RIGHTB), PC, 446, 1130) for m in range(-3, 4) for z in (-60, 60) if math.hypot(1024, 40 + 72 * m) < 1090]
    # those are the tanks and they are pulling, and that is the man standing under the car
    PT0 = "that is a tank and it is a real one"
    def tank(c, f, C, Q):
        f = W.unit(f); s_ = np.cross(UP, f)
        for e in (-1, 1): n = 16; [fill(w, c + s_ * e * 92 + f * (math.cos(b) * 150) + UP * (62 + math.sin(b) * 54), W.unit(f * math.cos(b) * 0.5 + UP * math.sin(b)), W.unit(-f * math.sin(b) * 1.6 + UP * math.cos(b)), (58, 14, 46), W.BLUE if m % 4 == 0 else C, Q, 446, 1130) for m in range(n) for b in [math.tau * m / n]]
        for u in range(4): fill(w, c + UP * 132 + f * (-105 + 70 * u), UP, s_, (64, 24, 120), C, Q, 446, 1130)
        ball(c + UP * 172, P(84, 48, 84), C, Q, 36, 14, None, None); rod(c + UP * 178 - f * 86, c + UP * 196 - f * 250, 22, W.BLUE, Q, 46)
    tank(P(-470, FY + 14, -560), P(1, 0, 0.75), TANK, PT0); tank(P(470, FY + 14, -560), P(-1, 0, 0.75), TANK, "and that is the other tank and it is pulling as well")
    PH = "and those are the chains"
    for e in (-1, 1): a = P(e * 530, FY + 130, -440); b = P(e * 930, -200, -60); n = 9; [fill(w, a + (b - a) * ((m + 0.5) / n), P(0, 0, -1) if m % 2 else UP, W.unit(b - a), (32, 13, 46), W.BLUE if m % 2 else TANK, PH, 446, 1130) for m in range(n)]
    PM = "that is my dad and he let go"; c = P(-80, FY + 14, -790); f = W.unit(P(0.5, 0.2, -0.8)); man(w, c, UP, f, LEFTB, 1.9, ((0.5, 0.4), (0.5, 0.4)), 0.4, part=PM); hd(c + UP * 370, 54, f, W.BLUE, TANK, PM); PD = "and that is the scientist and she has done a sum"; c = P(130, FY + 14, -740); f = W.unit(P(-0.5, 0.1, -0.8)); spin(c, [(0, 118), (170, 84), (270, 60), (300, 30)], PD, lambda m, a, i: W.BLUE if i % 2 else RIGHTB, 40, 12); hd(c + UP * 356, 53, f, W.BLUE, LEFTB, PD); disc(c + UP * 418, UP, 44, LEFTB, PD, 24, 12)
    PO = "those are all the people who had a go"
    for g in range(11): a = math.radians(-2 + 18.4 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * 810 + UP * (FY + 14); C = (LEFTB, RIGHTB, TANK)[g % 3]; spin(c, [(0, 112), (150, 90), (260, 60), (296, 30)], PO, lambda m, a_, i, C=C: W.BLUE if i % 5 == 0 else C, 44, 12); hd(c + UP * 352, 54, W.unit(-o), W.BLUE, (RIGHTB, TANK, LEFTB)[g % 3], PO)

    floors.lay(w, "bricks", FY - 6, "and that is the car park", TANK, RIGHTB)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are the chains", "that is my dad and he let go", "and that is the scientist and she has done a sum", "that is a tank and it is a real one", "and that is the other tank and it is pulling as well")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "books": eye([-60, 160, -1950], [0, 60, 0], 98),
    "tanks": eye([0, -330, -1850], [0, -580, -660], 62),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Meander", "membrane": "Telegraph", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("OrchidMantis", "Time", 4), ("LeafInsect", "Charge", 4), ("Spirobranchus", "Space", 4), ("Dynastes", "Mass", 4), ("Micromys", "Space", 4))]
HIVES = []
