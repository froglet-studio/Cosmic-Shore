"""Tick. Tick. Tick. Good. Now move that one down a bit.
"""
import math

import numpy as np

from figures import fill, man, on, sit, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "heputlittlebellsonahillandletgoofaball"
SEED = 4303
NAME = "He Did Not Have a Clock So He Used His Dad's Lute"
DESCRIPTION = "If you drop a thing it goes too quick. You are looking, and it is on the floor. And there was a man and he wanted to see it slowly. And so he made a hill out of wood, and it was as long as a bus and it was as smooth as butter. And there was a ball, and it was made of brass, and it rolled down. But how do you know how quick it is? There was not one clock in the world that did seconds. And his dad played the lute, and he had grown up under the table with a lute on top of it. And he could tell if a tune was wrong by a hair. And so he got some lute strings and he tied them across the hill, and there were little bells on. And the ball went down, and it went ting over that one, and ting over that one. And it was all wrong, it went ting, ting, ting ting tingting. And so he moved them. And he moved them until it was a march and you could walk to it. And he measured where they were. And it was one, and then it was three, and then it was five, and then it was seven! And it always was. And the ball did not know. And the cat got on the hill and it went down as well, and it did all the bells at once."
SUBJECT = "Galileo rolls a brass ball down an inclined plane with lute frets and bells, odd number law of falling, his father Vincenzo the lutenist"
ORIGIN = {
    "maker": "a lute player's son",
    "today": "ting",
    "needs": "tingting",
}
HILL, LUTE, BELL = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the hill and he made it, and it goes all the way round, and the core is in the middle of it
    FY = -800; PH = "that is the hill and it is as smooth as butter"; TT = math.radians(560); a0 = math.radians(120)
    def pos(t, r=0.0): a = a0 + TT * t; R = 700 + r - 60 * t; return P(math.cos(a) * R, 760 - 1330 * t, math.sin(a) * R)
    N = 92
    for i in range(N):
        t = (i + 0.5) / N; a = a0 + TT * t; o = P(math.cos(a), 0, math.sin(a)); T = W.unit(pos(t + 0.004) - pos(t - 0.004)); n_ = W.unit(np.cross(T, o)); n_ = n_ if n_[1] > 0 else -n_; L = TT * 670 / N
        for j_, r in enumerate((-88, 0, 88)): q = pos(t, r); fill(w, q, n_, T, (83, 16, L * 0.94), W.BLUE if j_ == 1 and i % 2 else HILL, PH, 446, 1130) if np.linalg.norm(q) < 1110 else None
        for r in (-140, 140): fill(w, pos(t, r) + n_ * 14, o, T, (44, 14, L * 0.94), LUTE if i % 3 else HILL, "and that is the edge so that it does not fall off", 446, 1130) if np.linalg.norm(pos(t, r)) < 1120 else None
    # those are the bells, and it is one and then three and then five and then seven
    PB = "those are the bells and it goes one, three, five, seven"
    for s in (1, 4, 9, 16, 25, 36, 49, 64):
        t = 0.02 + 0.93 * s / 64; a = a0 + TT * t; o = P(math.cos(a), 0, math.sin(a)); c = pos(t); T = P(-o[2], 0, o[0])
        [rod(c + o * r + UP * 16, c + o * r + UP * 170, 14, LUTE, "and those are the lute strings", 76) for r in (-146, 146)]; [fill(w, c + o * (r_ - 1.5) * 74 + UP * 184, UP, o, (22, 14, 69), W.BLUE, "and those are the lute strings", 446, 1130) for r_ in range(4)]; spin(c + UP * 84, [(0, 48), (34, 36), (72, 28), (84, 8)], PB, lambda m, b, i: W.BLUE if m == 0 and i % 3 == 0 else BELL, 26, 12)
    PO = "that is the ball and it does not know"; ball(pos(0.44) + UP * 76, P(66, 66, 66), BELL, PO, 28, 14, lambda v: W.BLUE if v[1] > 0.75 else BELL, None)
    # that is the cat, it is going down as well
    PC = "that is the cat and it did them all at once"; t = 0.80; a = a0 + TT * t; T = W.unit(pos(t + 0.01) - pos(t - 0.01)); c = pos(t) + UP * 20; s_ = np.cross(UP, T); ball(c + UP * 62, P(60, 52, 60), LUTE, PC, 30, 13, lambda v: W.BLUE if int((v[0] + v[2] + 2) * 5) % 2 else LUTE, None); h = c + UP * 128 + T * 40; ball(h, P(44, 40, 44), LUTE, PC, 24, 12, None, None); [fill(w, h + UP * 44 + s_ * e * 26, T, W.unit(UP + s_ * e * 0.3), (30, 13, 38), LUTE, PC, 446, 1130) for e in (-1, 1)]; tube(w, [c + UP * 60 - T * 60, c + UP * 130 - T * 110, c + UP * 210 - T * 96], [15, 14, 12], LUTE, PC, 6, 32)
    # that is his dad with the lute, and that is him and he has got his finger up
    PD = "that is his dad and he can tell if it is wrong by a hair"; c = P(-280, FY + 20, -720); f = W.unit(P(0.25, 0, -1)); s_ = np.cross(UP, f); sit(w, c + UP * 90, f, HILL, 1.9, ((0.9, 1.4), (0.7, 1.5)), PD); hd(c + UP * 322, 55, W.unit(f - UP * 0.2), W.BLUE, LUTE, PD); [fill(w, c + UP * (24 + 44 * m), f, s_, (40, 100, 110), LUTE, "and that is his stool", 446, 1130) for m in range(1)]
    PU = "and that is the lute"; q = c + f * 150 + UP * 190; d = W.unit(s_ * -0.95 + UP * 0.3); u_ = np.cross(f, d); [fill(w, q + d * x + u_ * y, f, d, (48, 14, 48), W.BLUE if (x, y) == (0, 0) else BELL, PU, 446, 1130) for x in (-78, -26, 26, 78) for y in (-78, -26, 26, 78) if math.hypot(x, y) < 104]; [fill(w, q + d * (130 + 46 * m), f, d, (32, 18, 43), LUTE, PU, 446, 1130) for m in range(4)]; [fill(w, q + d * 306 - u_ * (24 + 36 * m), f, u_, (30, 18, 34), LUTE, PU, 446, 1130) for m in range(2)]
    PM = "that is him and he is listening"; c = P(230, FY + 14, -740); f = W.unit(P(-0.8, 0, -0.6)); man(w, c, UP, f, BELL, 1.95, ((2.8, 0.2), (0.3, 1.6)), 0.0, part=PM); hd(c + UP * 382, 56, f, W.BLUE, HILL, PM, 0.6); [ball(c + UP * (340 - 26 * m) + f * (62 + 4 * m), P(34 - 7 * m, 22, 34 - 7 * m), LUTE, PM, 20, 11, None, None) for m in range(3)]

    floors.lay(w, "planks", FY - 6, "and that is the floor of his room", BELL, LUTE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the ball and it does not know", "that is the cat and it did them all at once", "those are the bells and it goes one, three, five, seven", "and those are the lute strings", "that is his dad and he can tell if it is wrong by a hair", "and that is the lute", "that is him and he is listening")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hill": eye([-60, 260, -1950], [0, 20, 0], 98),
    "dad": eye([0, -330, -1850], [0, -560, -760], 54),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Fiddles", "cytoplasm": ("Note", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tiger", "Space", 2), ("Pachycephalosaurus", "Mass", 2), ("Styracosaurus", "Time", 2), ("Bison", "Charge", 2), ("Dimetrodon", "Mass", 2))]
HIVES = []
