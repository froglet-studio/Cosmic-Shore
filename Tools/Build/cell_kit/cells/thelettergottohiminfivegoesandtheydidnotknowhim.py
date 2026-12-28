"""Do you know somebody who knows somebody? Pass it on.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thelettergottohiminfivegoesandtheydidnotknowhim"
SEED = 4282
NAME = "It Went to Her Cousin and He Knew a Man Who Sold Shirts"
DESCRIPTION = "There was a man in Boston and he sold shares, and he had a nice coat. And there was a lady a long way away in the middle, where it is all corn. And she got a little brown folder in the post. And it said, please get this to the man in Boston. And you must not send it to him. You have to give it to somebody that you know, and they have to be a bit nearer. And she did not know anybody in Boston. And she thought about it while she was doing the potatoes. And she gave it to the vicar. And he had a friend from school, and he was in a town with a tram. And he knew a man who sold shirts. And everybody wrote their name on it. And the man who sold shirts said, him? He had two off me on Friday. And he took it round. And it was five goes! It was five people from one end to the other end. And they did it with a hundred and sixty. And some got lost behind a clock. And most of them came in through the shirt man. And you are only six people away from a queen. And you are only six people away from a penguin man. And somebody somewhere is six people away from you, and they are doing the potatoes."
SUBJECT = "Stanley Milgram small world experiment 1967, folder passed from Nebraska to a stockbroker near Boston, six degrees"
ORIGIN = {
    "maker": "a man in Boston with a nice coat",
    "today": "do you know him",
    "needs": "somebody who knows somebody",
}
CORN, ROAD, COAT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the way it went and it was five goes, and the core is everybody else
    FY = -800; PW = "that is the way it went and there are five goes"; PL = "that is the letter, and that is it again, a bit nearer"; stops = []
    way = lambda t: P(math.cos(math.radians(-128 - 292 * t)) * (690 + 60 * math.sin(t * 9)), -590 + 1180 * t, math.sin(math.radians(-128 - 292 * t)) * (690 + 60 * math.sin(t * 9)))
    for i in range(84):
        t = i / 84; q = way(t); d = W.unit(way(t + 0.004) - way(t - 0.004)); o = W.unit(P(q[0], 0, q[2])); s_ = W.unit(np.cross(UP, d))
        near = min(abs(t - g / 5 * 0.985) for g in range(6))
        if near < 0.035: continue
        [fill(w, q + s_ * z * 44, np.cross(d, s_), d, (38, 14, 46 if i % 3 else 30), W.BLUE if z == 0 else ROAD, PW, 446, 1130) for z in (-1, 0, 1)]
        if i % 6 == 3: e_ = q + UP * 74; [fill(w, e_ + d * a * 42 + UP * b * 34, W.unit(-o * -1), d, (30, 14, 38), COAT if (a, b) == (0.5, 0.5) else W.BLUE, PL, 446, 1130) for a in (-0.5, 0.5) for b in (-0.5, 0.5)]
    who = ["that is the lady and she is doing the potatoes", "that is the vicar", "that is his friend from school and that is the tram", "that is the man who knows a man", "that is the man who sells shirts", "that is him and he has got a nice coat and he says who is it from"]
    for g in range(6):
        q = way(g / 5 * 0.985); o = W.unit(P(q[0], 0, q[2])); f = W.unit(o * (1 if q[2] < 0 else -1) + P(0, 0, -0.4)); s_ = np.cross(UP, f); C = (CORN, ROAD, COAT)[g % 3]; part = who[g]
        disc(q - UP * 6, UP, 136, C, "and those are all the places", 44, 16, col=lambda t, C=C: W.BLUE if t > 0.8 else C); c = q - s_ * 34 + UP * 6
        if g in (0,): spin(c, [(0, 104), (110, 74), (180, 48), (200, 26)], part, lambda m, a, i: W.BLUE if i % 4 == 0 else COAT, 34, 12); hd(c + UP * 240, 42, f, W.BLUE, ROAD, part, 0.6)
        else: man(w, c, UP, f, (0, W.BLUE, CORN, ROAD, CORN, ROAD)[g], 1.35, ((0.8, 0.5), (0.4, 0.9)), 0.0, part=part); hd(c + UP * 265, 40, f, W.BLUE, (0, COAT, ROAD, CORN, COAT, CORN)[g], part)
        b_ = q + s_ * 78 + UP * 8
        if g == 0: [ball(b_ + P(30 * math.cos(m * 2.1), 20 + 26 * (m // 3), 30 * math.sin(m * 2.1)), P(26, 20, 22), CORN, part, 15, 12, None, None) for m in range(6)]
        elif g == 1: [fill(w, b_ + s_ * i * 38 + UP * (24 + 46 * j_), f, UP, (35, 26, 42), ROAD, "and that is his church", 446, 1130) for i in (-0.5, 0.5) for j_ in range(3)]; spin(b_ + UP * 140, [(0, 52), (130, 6)], "and that is his church", lambda m, a, i: COAT, 30, 12)
        elif g == 2: [fill(w, b_ + s_ * i * 40 + UP * (24 + 40 * j_) + f * 20, f, UP, (37, 40, 37), W.BLUE if j_ == 1 else COAT, part, 446, 1130) for i in (-1, 0, 1) for j_ in range(3)]; rod(b_ + UP * 126, b_ + UP * 190 + s_ * 40, 13, COAT, part, 32)
        elif g == 4: [fill(w, b_ + s_ * i * 34 + UP * (30 + 38 * j_), f, UP, (31, 14, 35), COAT if j_ % 2 else W.BLUE, "and those are the shirts", 446, 1130) for i in (-1, 0, 1) for j_ in range(4)]; [fill(w, b_ + s_ * e * 74 + UP * 124, f, W.unit(s_ * e - UP * 0.8), (32, 14, 52), COAT, "and those are the shirts", 446, 1130) for e in (-1, 1)]
        elif g == 5: [fill(w, b_ + s_ * (i - 1.5) * 34 + UP * (20 + 26 * (0.8, 1.9, 1.3, 3.2)[i]), f, UP, (30, 26, 52 * (0.8, 1.9, 1.3, 3.2)[i]), CORN, "and that is how the money is going", 446, 1130) for i in range(4)]
    # those are the ones that got lost, behind a clock, and that is the corn, and those are the people you know
    PO = "that is the corn and it is a long way from the sea"
    for g in range(34): a = math.radians(-52 + 284 * ((g * 0.7549) % 1)); r = 560 + 260 * ((g * 0.5698) % 1); c = P(math.cos(a) * r, FY + 12, math.sin(a) * r); rod(c, c + UP * 130, 14, ROAD, PO, 42); ball(c + UP * 150, P(22, 48, 22), CORN, PO, 20, 12, None, None); [fill(w, c + UP * (70 + 24 * e) + P(e * 26, 0, 0), W.unit(UP - X * e * 0.6), W.unit(P(e, 0.7, 0)), (16, 11, 56), ROAD, PO, 446, 1130) for e in (-1, 1)]
    PQ = "those are the people you know, and those are the people they know"
    for g in (0, 1, 5, 6): x = (g - 3) * 118; c = P(x, FY + 10, -810 + 0.00028 * x * x); f = W.unit(P(-x * 0.0008, 0, -1)); C = (COAT, CORN, ROAD)[g % 3]; man(w, c, UP, f, C, 1.35, ((0.1, 0.4), (0.1, 0.4)), 0.0, part=PQ); hd(c + UP * 265, 40, f, W.BLUE, (CORN, ROAD, COAT)[g % 3], PQ)

    floors.lay(w, "plots", FY - 6, "and that is all the country in the middle", CORN, COAT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the lady and she is doing the potatoes", "that is him and he has got a nice coat and he says who is it from", "that is the man who sells shirts", "and those are the shirts", "that is the vicar", "those are the people you know, and those are the people they know")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "way": eye([-60, 260, -1950], [0, 40, 0], 94),
    "people": eye([0, -330, -1850], [0, -560, -760], 54),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Molecule", "membrane": "Telegraph", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "NoddingMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dryocopus", "Space", 4), ("Gallus", "Mass", 4), ("Corgi", "Charge", 4), ("Chlamydoselachus", "Time", 4), ("Ailurus", "Charge", 4))]
HIVES = []
