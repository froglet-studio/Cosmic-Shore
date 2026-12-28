"""Mind out! It will bounce! It will... it did not bounce.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import land
import room
import things as T
import world as W

KEY = "itwasmadeofrubberbandsandtheydroppeditoutofaplane"
SEED = 4250
NAME = "They Did All Stand Back a Mile and They Had a Picnic"
DESCRIPTION = "He started with one rubber band, and he scrunched it. And he put another one on. And it was because the postman drops them. And he did it at the television, and he did it at his tea, and after a year it was as big as a football, and after two years it was as big as the dog. And after five years it could not go out of the door. And there were six million, and it was as heavy as a car, a proper car. And his wife said, Tony. And so what do you do. And he had only ever wanted to know one thing, and that was, does it bounce. And there was a television man, and he had got an aeroplane, and it had got a door at the back. And they went to the desert, and they put out a flag, and everybody stood a mile away and they had got their fingers in their ears, and somebody had brought sandwiches. And it came out. And it was a dot. And it was going as fast as four hundred miles an hour. And there was a man with a big net, and he had been told that it was a joke, and he was not sure. And everybody was looking at where it would go up to. And it went, whump. And it did not bounce. And it made a hole, and it made a cloud, and it was all in bits, and there were rubber bands over the whole desert. And there was a very long bit where nobody said anything. And Tony picked up one. And he scrunched it."
SUBJECT = "Rubber band ball, six million bands, dropped from an aeroplane over the Mojave Desert, crater, did not bounce"
ORIGIN = {
    "maker": "one rubber band, and then another one",
    "today": "does it bounce",
    "needs": "something to do on Tuesday",
}
SAND, BANDS, SKY = W.TEAMS


def build(w):
    rod, hd, spin = on(w, "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the ball, there are six million, and the core is the very first one
    FY = -800; PB = "that is the ball and it is all rubber bands"
    for g in range(46):
        n_ = W.fibonacci(92)[2 * g]; a_, b_ = W.tangent_pair(n_); R = 505 + 26 * (g % 5); h = 60 * math.sin(g * 2.1); k = 48; C = W.BLUE if g % 6 == 0 else (BANDS, BANDS, SKY, BANDS, SAND)[g % 5]; r = math.sqrt(R * R - h * h)
        for i in range(k):
            t = math.tau * (i + 0.5) / k; q = a_ * math.cos(t) * r + b_ * math.sin(t) * r + n_ * h; o = W.unit(q)
            if o[2] < -0.62: continue
            fill(w, q, o, W.unit(np.cross(n_, o)), (44, 15, math.tau * r / k * 0.94), C, PB, 446, 1130)
    [tube(w, [P(math.cos(a) * 640, math.sin(a) * 640, 0), P(math.cos(a) * 740, math.sin(a) * 740 + 50, -20), P(math.cos(a + 0.12) * 800, math.sin(a + 0.12) * 800, -10), P(math.cos(a + 0.2) * 690, math.sin(a + 0.2) * 690, 0)], [15, 15, 15, 15], (BANDS, SKY)[k % 2], "and that is one that has come off", 6, 38, th=11) for k, a in enumerate((0.4, 2.3, 2.9, 5.6 - math.tau))]
    # that is the aeroplane and it has got a door at the back
    PA = "that is the aeroplane"; c = P(-150, 930, -80); d = W.unit(P(1, 0.10, -0.1)); s_ = W.unit(np.cross(d, UP)); tube(w, [c - d * 330 + UP * 60, c - d * 160, c + d * 60, c + d * 260, c + d * 330], [26, 62, 74, 62, 26], SKY, PA, 11, 48, lambda t, k: W.BLUE if round(t * 14) % 2 and k in (2, 3, 8, 9) else SKY)
    for e in (-1, 1): [fill(w, c + s_ * e * (90 + 56 * m) - d * 14 * m, UP, s_, (110 - 10 * m, 17, 53), W.BLUE if m == 4 else SAND, PA, 446, 1130) for m in range(5)]; [fill(w, c - d * 300 + s_ * e * (40 + 48 * m) + UP * 70, UP, s_, (62, 14, 45), SAND, PA, 446, 1130) for m in range(2)]
    [fill(w, c - d * (300 + 8 * m) + UP * (100 + 40 * m), s_, UP, (66 - 14 * m, 14, 38), SAND, PA, 446, 1130) for m in range(3)]
    # that is the desert, that is the hole, and there are rubber bands everywhere
    PG = "that is the hole and it did not bounce"
    for t in range(12):
        r = 170 + 56 * t; y = FY + (18 + 100 * math.exp(-((t - 4.5) / 1.7) ** 2)); k = round(math.tau * r / 62)
        for i in range(k): a = math.tau * (i + 0.5 * (t % 2)) / k; o = P(math.cos(a), 0, math.sin(a)); sl = 0.8 if t < 4 else -0.7 if 4 < t < 8 else 0; fill(w, o * r + UP * (y + 10 * math.sin(5 * a + t)), W.unit(UP - o * sl), P(-o[2], 0, o[0]), (56, 15, math.tau * r / k * 0.94), W.BLUE if (i * 3 + t * 5) % 11 == 0 else SAND, PG, 446, 1130)
    for g in range(26): a = g * W.GOLDEN; r = 330 + 480 * ((g * 0.7549) % 1); c = P(math.cos(a) * r, FY + 110, math.sin(a) * r); n_ = W.unit(P(math.sin(g), 0.9, math.cos(g * 1.7))); u_, v_ = W.tangent_pair(n_); [fill(w, c + u_ * math.cos(b) * 52 + v_ * math.sin(b) * 34, n_, W.unit(-u_ * math.sin(b) * 52 + v_ * math.cos(b) * 34), (15, 13, 32), (BANDS, SKY)[g % 2], "and those are all the bits", 446, 1130) for m in range(8) for b in [math.tau * m / 8]]
    # that is Tony and he picked up one, that is his wife, that is the man with the net
    PT_ = "that is Tony and he picked up one"; c = P(-170, FY + 60, -780); f = W.unit(P(0.2, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, BANDS, 1.8, ((0.8, 0.9), (0.3, 0.1)), 0.0, part=PT_); hd(c + UP * 352, 51, W.unit(f - UP * 0.2), W.BLUE, SKY, PT_); q = c - s_ * 78 + f * 122 + UP * 330; [fill(w, q + s_ * math.cos(b) * 38 + UP * math.sin(b) * 56, f, W.unit(-s_ * math.sin(b) * 38 + UP * math.cos(b) * 56), (15, 14, 30), SAND, PT_, 446, 1130) for m in range(10) for b in [math.tau * m / 10]]
    PW = "that is his wife and she said Tony"; c = P(90, FY + 60, -800); f = W.unit(P(-0.4, 0, -1)); spin(c, [(0, 125), (150, 72), (255, 56), (285, 30)], PW, lambda m, a, i: W.BLUE if i % 5 == 0 else SKY, 36, 12); hd(c + UP * 335, 47, f, W.BLUE, BANDS, PW, 1.0)
    PN = "that is the man with the net and he was not sure"; c = P(400, FY + 60, -690); f = W.unit(P(-0.3, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, SKY, 1.7, ((0.7, 1.0), (0.7, 1.0)), 0.3, part=PN); hd(c + UP * 333, 48, W.unit(f + UP * 0.8), W.BLUE, SAND, PN); q = c + s_ * 60 + f * 90 + UP * 260; d = W.unit(s_ * 0.5 + UP); rod(q, q + d * 220, 17, W.BLUE, PN, 40); r0 = q + d * 320; [fill(w, r0 + (d * math.cos(b) + s_ * math.sin(b)) * 98, d * math.cos(b) + s_ * math.sin(b), f, (62, 22, 22), W.BLUE, PN, 446, 1130) for m in range(10) for b in [math.tau * m / 10]]; [fill(w, r0 + d * (i - 1.5) * 44 + s_ * (j_ - 1.5) * 44 - f * 40, f, d, (12, 12, 40) if (i + j_) % 2 else (40, 12, 12), SKY, PN, 446, 1130) for i in range(4) for j_ in range(4) if abs(i - 1.5) + abs(j_ - 1.5) < 2.6]
    # those are the people a mile away, they have got their fingers in their ears, and that is the picnic and that is the flag
    PP = "those are the people and they have got their fingers in their ears"
    for g in range(12): a = math.radians(-24 + 19 * g); c = P(math.cos(a) * 860, FY + 40, math.sin(a) * 850); f = P(-math.cos(a), 0, -math.sin(a)); man(w, c, UP, f, (SKY, BANDS, SAND)[g % 3], 1.45, ((0.1, 0.95), (0.1, 0.95)), 0.0, part=PP); hd(c + UP * 284, 41, W.unit(f + UP * 0.5), W.BLUE, (SAND, SKY, BANDS)[g % 3], PP)
    c = P(-470, FY + 60, -640); PK = "and that is the picnic"; [fill(w, c + X * (i - 1.5) * 56 + Z * (j_ - 1) * 56, UP, X, (53, 13, 53), W.BLUE if (i + j_) % 2 else SKY, PK, 446, 1130) for i in range(4) for j_ in range(3)]; [fill(w, c + X * (i - 1) * 80 + UP * (26 + 18 * m), UP, W.unit(P(1, 0, 0.4)), (52, 14, 52), (W.BLUE, BANDS, W.BLUE)[m], PK, 446, 1130) for i in range(3) for m in range(3)]
    c = P(640, FY + 40, -350); rod(c, c + UP * 480, 18, W.BLUE, "and that is the flag", 44); [fill(w, c + UP * (330 + 46 * j_) + X * (-34 - 50 * i) + Z * 14 * math.sin(i * 1.4), Z, X, (43, 13, 47), BANDS if (i + j_) % 2 else SKY, "and that is the flag", 446, 1130) for i in range(4) for j_ in range(3)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is Tony and he picked up one", "that is his wife and she said Tony", "that is the man with the net and he was not sure", "and that is the picnic")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ball": eye([-60, 160, -1950], [0, 40, 0], 92),
    "tony": eye([-20, -350, -1850], [0, -540, -770], 52),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Kites", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ceratotherium", "Mass", 2), ("Upupa", "Time", 4), ("Deathstalker", "Space", 4), ("Litocranius", "Charge", 4), ("Geococcyx", "Charge", 4))]
HIVES = []
