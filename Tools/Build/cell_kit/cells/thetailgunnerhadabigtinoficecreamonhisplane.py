"""Vanilla or vanilla. Hold on tight. We are going up.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thetailgunnerhadabigtinoficecreamonhisplane"
SEED = 4363
NAME = "It Has to Be Cold and It Has to Shake and So We Went Up"
DESCRIPTION = "And they were on an island and it was so hot that you could not touch your own plane. And nobody had had an ice cream for a year. And there was a man there and he thought about it. You have to have it cold, and you have to shake it. And he looked up. And it is freezing up there! It is so cold that your eyes hurt. And it shakes. And so he got a big tin, and they put milk in it, and powder, and cocoa. And he tied it on the back, and there was a little propeller on it, off something else, and it went round in the wind and it stirred. And they went up. And they went up as high as you can go. And they flew round and round, and it was a very important test, that is what they wrote down. And there was somebody shooting at them, and they were too high up, it came nowhere near, and they were only waiting for it to set. And they came down very carefully. And there was a hundred people with a spoon! And it was lumpy. And somebody cried. And the next day they did it again and they said that the engine was making a funny noise. And the man in charge came to see what was going on. And he said, is there any left."
SUBJECT = "Bomber crews freeze ice cream at altitude in the tail, 1943 and Peleliu 1944, Operation Freeze with a wind propeller"
ORIGIN = {
    "maker": "a hundred people with a spoon",
    "today": "a tin with a little propeller on it",
    "needs": "somebody who said that the engine was making a funny noise",
}
PLANE, ICE, ISLE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the plane and it is a very important test, and the core is the glass bit on the front
    FY = -800; PP = "that is the plane and it is going round and round"; PW = "and those are the wings"; PE = "and those are the engines and there are four"
    for k in range(3): n = 40 + 3 * k; R = 500 + 26 * k; [fill(w, P(math.cos(a) * R, math.sin(a) * R, -40 + 92 * k), P(math.cos(a), math.sin(a), 0), Z, (math.tau * R / n * 0.92, 18, 86), W.BLUE if i % 10 == 0 or k == 0 else PLANE, PP, 446, 1130) for i in range(n) for a in [math.tau * i / n]]
    for e in (-1, 1):
        for i in range(8):
            for j_ in range(4): x = 600 + 62 * i; ch = 1 - 0.055 * i; fill(w, P(e * x, 60 + 9 * i, 130 + (j_ - 1.5) * 82 * ch), W.unit(P(-e * 0.14, 1, 0)), Z, (59, 20, 78 * ch), W.BLUE if i == 5 else PLANE, PW, 446, 1130) if np.linalg.norm(P(e * x, 60 + 9 * i, 130 + (j_ - 1.5) * 82 * ch)) < 1085 else None
        for m, x in enumerate((700, 920)):
            c = P(e * x, 60 + 0.14 * (x - 600), -110 + 30 * m); [fill(w, c + P(math.cos(b) * 62, math.sin(b) * 62, 40), P(math.cos(b), math.sin(b), 0), Z, (44, 15, 110), ISLE, PE, 446, 1130) for q in range(8) for b in [math.tau * q / 8]]; ball(c - Z * 36, P(30, 30, 34), W.BLUE, PE, 19, 12, None, None); [fill(w, c + P(math.cos(b), math.sin(b), 0) * (74 + 56 * u) - Z * 40, W.unit(P(math.sin(b) * 0.4, -math.cos(b) * 0.4, -1)), P(math.cos(b), math.sin(b), 0), (34, 12, 53), W.BLUE if u else ICE, PE, 446, 1130) for q in range(3) for b in [math.tau * q / 3 + m + e] for u in range(2) if np.linalg.norm(c + P(math.cos(b), math.sin(b), 0) * (74 + 56 * u)) < 1080]
    PT0 = "and that is the tail and that is where the tin is"; [fill(w, P(0, 560 + 72 * m, 330 + 16 * m), X, UP, (190 - 26 * m, 24, 69), W.BLUE if m == 4 else PLANE, PT0, 446, 1130) for m in range(6)]; [fill(w, P(e * (90 + 72 * m), 590, 360 + 10 * m), UP, X, (150 - 14 * m, 20, 69), PLANE, PT0, 446, 1130) for e in (-1, 1) for m in range(5)]
    PV = "and that is the vanilla"; spin(P(0, 640, -80), [(0, 74), (130, 86)], PV, lambda m, a, i: W.BLUE if i % 4 == 0 else ISLE, 44, 14); ball(P(0, 800, -80), P(84, 66, 84), ICE, PV, 38, 13, None, None); tube(w, [P(0, 860, -80), P(16, 910, -80), P(-10, 950, -84)], [40, 28, 12], ICE, PV, 6, 36)
    # those are the people with the spoons, and that is a very big one, and that is the man in charge
    PC = "and that is what it looked like when they got it out"; c = P(-40, FY + 14, -750); spin(c, [(0, 104), (150, 120)], PC, lambda m, a, i: W.BLUE if i % 4 == 0 else PLANE, 48, 14); [ball(c + P(x, y, z), P(62, 56, 62), ICE if (m % 3) else W.BLUE, PC, 32, 13, None, None) for m, (x, y, z) in enumerate(((-52, 186, 20), (56, 190, -10), (0, 194, -56), (0, 270, 6)))]
    def eater(c, f, C, D, Q): s_ = np.cross(UP, f); man(w, c, UP, f, C, 1.8, ((0.9, 1.5), (0.3, 0.4)), 0.0, part=Q); hd(c + UP * 352, 52, W.unit(f + UP * 0.1), W.BLUE, D, Q); h = c + f * 130 + s_ * 90 + UP * 280; rod(h, h + UP * 90, 11, W.BLUE, Q, 34); fill(w, h + UP * 114, f, UP, (44, 13, 46), W.BLUE, Q, 446, 1130)
    eater(P(-350, FY + 14, -640), W.unit(P(0.9, 0, -0.35)), ISLE, PLANE, "that is the one who cried"); eater(P(300, FY + 14, -700), W.unit(P(-0.9, 0, -0.3)), PLANE, ISLE, "and that is the man in charge and he says is there any left")
    PO = "those are the rest and they have all got a spoon"; PQ = "and those are the palm trees"
    for g in range(9):
        a = math.radians(0 + 22.5 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * 800 + UP * (FY + 14)
        if g % 2: eater(c, -o, (ICE, ISLE, PLANE)[g % 3], (ISLE, PLANE, ICE)[g % 3], PO)
        else: s_ = P(-o[2], 0, o[0]); tube(w, [c, c + UP * 180 + s_ * 26, c + UP * 370 + s_ * 74], [27, 22, 18], ISLE, PQ, 6, 48); [fill(w, c + UP * (392 - 26 * m) + s_ * 74 + P(math.cos(b), 0, math.sin(b)) * (44 + 60 * m), W.unit(UP + P(math.cos(b), 0, math.sin(b)) * (0.2 + 0.7 * m)), W.unit(P(math.cos(b), -0.2 - 0.6 * m, math.sin(b))), (42 - 8 * m, 12, 64), W.BLUE if m and q % 3 == 0 else ISLE, PQ, 446, 1130) for q in range(7) for b in [math.tau * q / 7] for m in range(2)]

    floors.lay(w, "whirl", FY - 6, "and that is the sand", ICE, ISLE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the vanilla", "and that is what it looked like when they got it out", "and those are the engines and there are four", "that is the one who cried", "and that is the man in charge and he says is there any left")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "plane": eye([-60, 160, -1950], [0, 80, 0], 98),
    "spoon": eye([0, -330, -1850], [-20, -580, -700], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Gears", "membrane": "Kites", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "WindPine", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Waxwing", "Space", 3), ("Narwhal", "Charge", 2), ("YetiCrab", "Charge", 4), ("Mammuthus", "Mass", 2), ("Megaloceros", "Mass", 2))]
HIVES = []
