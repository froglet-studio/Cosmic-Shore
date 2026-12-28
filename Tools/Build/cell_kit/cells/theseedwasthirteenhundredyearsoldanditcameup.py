"""It has been asleep since before there were any forks.
"""
import math

import numpy as np

from figures import fill, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theseedwasthirteenhundredyearsoldanditcameup"
SEED = 4271
NAME = "They Gave It a Little Scratch and They Gave It Some Water"
DESCRIPTION = "There was a lake and it dried up, and then it was a field. And that was when there were still emperors. And a long way down in the mud there was a seed. And it was from a lotus, and it was as hard as a marble, and nobody had told it anything. And a king died and it did not know. And there was a big war, and there was another one, and they invented the bicycle. And it was all right. And then there was a farmer with a spade. And a lady got it, in a laboratory in America, and it had come in an envelope. And she tried it with a file, just a tiny scratch on its coat, so that it could have a drink. And she put it in a saucer. And she said, well, you must not expect anything. And she did the washing up. And it was four days. And there was a green nose. And she sat down on the floor. And it was one thousand three hundred years old, and it was coming up as if it was Tuesday. And it had a leaf, and the leaf was all curled up like a letter. And it opened it, and it looked at the light, and it was an electric light. And then there was a flower one day, and it was pink, and it was the last one of its friends. And nobody had smelled that one since there was an emperor. And there was a man with a brush, he was only sweeping up. And he took off his cap to it."
SUBJECT = "Oldest viable seed, sacred lotus 1300 years old from a dry lake bed at Pulantien, germinated at UCLA"
ORIGIN = {
    "maker": "a seed, for thirteen hundred years",
    "today": "good morning",
    "needs": "a drink of water",
}
SEED, LEAF, PETAL = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the seed and it is as hard as a marble, and the core is what was inside it, asleep
    FY = -800; PS = "that is the seed and it is as hard as a marble"
    for q in W.fibonacci(300):
        if q[1] > 0.62 + 0.16 * math.sin(5 * math.atan2(q[2], q[0])): continue
        if q[2] < -0.42 and q[1] > -0.62: continue
        o = W.unit(q * P(1 / 0.92, 1, 1 / 0.92)); fill(w, q * P(500, 575, 500) + UP * 10, o, W.unit(np.cross(UP, o)), (84, 26, 98), W.BLUE if int(math.degrees(math.atan2(q[2], q[0])) / 9 + 60) % 8 == 0 else SEED, PS, 446, 1130)
    # that is the green nose, and that is the leaf and it is curled up like a letter
    PG = "that is the green nose and it was four days"; st = [P(60, 470, 0), P(110, 640, -30), P(40, 800, -60), P(-60, 930, -60)]; tube(w, st, [44, 40, 34, 28], LEAF, PG, 9, 46)
    c = P(-330, 690, -120); ax = W.unit(P(0.8, 0.55, 0.0)); bx = W.unit(np.cross(ax, Z)); tube(w, [P(90, 600, -20), P(-60, 610, -80), c - UP * 30], [24, 22, 20], LEAF, PG, 7, 44)
    for t in range(-6, 7):
        for v in range(-3, 4):
            wd = 1 - (v / 4.2) ** 2; u = t / 6 * 1.0
            if abs(u) > wd ** 0.5 + 0.05: continue
            curl = 0.9 * u; fill(w, c + ax * v * 76 + bx * math.sin(curl) * 270 - Z * (1 - math.cos(curl)) * 270 * 1.0, W.unit(-Z * math.cos(curl) - bx * math.sin(curl) * -1 * -1), ax, (38, 14, 71), W.BLUE if t == 0 else LEAF, "and that is the leaf and it was curled up like a letter", 446, 1130)
    # that is the flower, it is the last one of its friends
    PF = "that is the flower and it is the last one of its friends"; h = P(-60, 950, -60); lean = W.unit(P(-0.1, 0.8, -0.55)); la, lb = W.tangent_pair(lean)
    h = P(330, 800, -150); tube(w, [st[1], P(250, 690, -90), h - lean * 30], [26, 24, 22], LEAF, PG, 7, 44)
    for ring_, (n, tip, C) in enumerate(((10, 1.25, PETAL), (8, 0.8, W.BLUE), (6, 0.4, PETAL))):
        for i in range(n):
            a = math.tau * (i + 0.5 * (ring_ % 2)) / n; o = la * math.cos(a) + lb * math.sin(a); s_ = np.cross(lean, o)
            for m in range(4): b = tip * (0.55 + 0.2 * m); q = h + (o * math.sin(b) + lean * math.cos(b)) * (62 + 47 * m); fill(w, q, W.unit(lean * math.sin(b) - o * math.cos(b)), W.unit(o * math.sin(b) + lean * math.cos(b)), ((44, 64, 58, 30)[m], 13, 44), C, PF, 446, 1130)
    ball(h + lean * 40, P(30, 30, 30), SEED, PF, 18, 12, None, None)
    # those are all the people it slept through, they go round
    PK = "those are the kings and it did not know"
    for g in range(13):
        a = math.radians(-34 + 20.6 * g); c = P(math.cos(a) * 810, FY + 12, math.sin(a) * 790); f = P(math.sin(a), 0, -math.cos(a)); C = (PETAL, SEED, LEAF)[g % 3]; s_ = np.cross(UP, f); spin(c, [(0, 92), (110, 58), (200, 46), (222, 20)], PK, lambda m, a_, i: W.BLUE if m == 0 and i % 3 == 0 else C, 36, 12); q = c + UP * 262; hd(q, 40, f, W.BLUE, C, PK)
        if g % 4 == 0: [fill(w, q + UP * 62 + (f * math.cos(b) + s_ * math.sin(b)) * 36, f * math.cos(b) + s_ * math.sin(b), UP, (22, 12, 40), SEED, PK, 446, 1130) for i in range(6) for b in [math.tau * i / 6]]
        elif g % 4 == 1: spin(q + UP * 30, [(0, 58), (3, 36), (56, 32), (58, 8)], PK, lambda m, a_, i: PETAL, 26, 11)
        elif g % 4 == 2: spin(q + UP * 30, [(0, 48), (90, 8)], PK, lambda m, a_, i: LEAF, 26, 11)
        else: [disc(c + UP * 60 + f * z * 74 + s_ * 100, s_, 60, SEED, "and that is the bicycle", 28, 11, col=lambda t: W.BLUE if t < 0.5 else SEED) for z in (-1, 1)]; rod(c + UP * 60 - f * 74 + s_ * 100, c + UP * 150 + s_ * 100, 14, SEED, "and that is the bicycle", 40); rod(c + UP * 60 + f * 74 + s_ * 100, c + UP * 170 + f * 50 + s_ * 100, 14, SEED, "and that is the bicycle", 40)
    # that is the lady and she sat down on the floor, and that is the saucer and that is the envelope
    PL = "that is the lady and she has sat down on the floor"; c = P(-200, FY + 12, -770); f = W.unit(P(0.5, 0, -1)); s_ = np.cross(UP, f); spin(c, [(0, 150), (60, 128), (110, 80), (250, 66), (280, 34)], PL, lambda m, a, i: W.BLUE if m > 1 else PETAL, 38, 12); hd(c + UP * 340, 54, W.unit(f - UP * 0.3), W.BLUE, SEED, PL, 0.5); [tube(w, [c + s_ * e * 70 + UP * 236, c + s_ * e * 118 + f * 60 + UP * 190, c + s_ * e * 60 + f * 130 + UP * 190], [23, 20, 17], W.BLUE, PL, 7, 34) for e in (-1, 1)]
    c = P(150, FY + 16, -800); spin(c, [(0, 52), (16, 104), (30, 118)], "and that is the saucer", lambda m, a, i: W.BLUE if i % 4 == 0 else PETAL, 32, 12); ball(c + UP * 50, P(44, 34, 34), SEED, "and that is the saucer", 22, 12, None, None); tube(w, [c + UP * 84, c + UP * 130 + X * 14, c + UP * 160 - X * 6], [14, 13, 11], LEAF, "and that is the saucer", 6, 26); c = P(380, FY + 30, -690); [fill(w, c + X * (i - 1.5) * 54 + Z * (j_ - 1) * 48, UP, X, (44, 14, 50), LEAF if (i, j_) == (3, 2) else W.BLUE if j_ else PETAL, "and that is the envelope it came in", 446, 1130) for i in range(4) for j_ in range(3)]

    floors.lay(w, "ripples", FY - 6, "and that is the lake and it dried up", PETAL, LEAF)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the lady and she has sat down on the floor", "and that is the saucer", "and that is the envelope it came in", "and that is the leaf and it was curled up like a letter")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "seed": eye([-60, 160, -1950], [0, 80, 0], 94),
    "saucer": eye([0, -330, -1850], [0, -580, -770], 50),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Chandeliers", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cabbage", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.48},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Mass", 4), ("Weevil", "Time", 4), ("Equus", "Space", 2), ("Mantid", "Charge", 4), ("Symphysodon", "Mass", 4))]
HIVES = []
