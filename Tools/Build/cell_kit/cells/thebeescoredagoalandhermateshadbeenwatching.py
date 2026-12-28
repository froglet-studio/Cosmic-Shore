"""Pass it! PASS IT! Oh, she is only a bee.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thebeescoredagoalandhermateshadbeenwatching"
SEED = 4263
NAME = "You Get a Drink of Sugar if It Goes in the Hole"
DESCRIPTION = "A bee is as big as a bean, and her brain is as big as a seed. And they gave her a ball. And it was a little yellow one. And there was a hole in the middle, and if the ball goes in the hole then you get a drink of sugar. And she did not know. And so somebody had made a pretend bee, on a stick, and the pretend bee pushed it, and she watched. And she put her head on one side. And then she got hold of it. And she goes backwards, she does it with her bottom first, and she pulls it with her front legs. And it went the wrong way. And it went round the edge. And it went in. And there was another bee and she had been looking over the wall. And when it was her turn there were three balls, and the bee before had gone and got the one that was far away. And she looked, and she thought, well, that is silly, and she got the near one. And nobody had told her that. And then they let them have some balls for nothing, there was no sugar, there was not anything. And they played with them. And they just liked it. And the young ones did it the most. And there was one who did it a hundred and seventeen times. And there is a man with a stop watch, and he has forgotten to press it. And there is a crowd, and they have all got stripes on. And the queen has come out to see what the noise is."
SUBJECT = "Bumblebees taught to roll a ball into a goal, Queen Mary University of London, bees play with balls, sugar water"
ORIGIN = {
    "maker": "somebody with a pretend bee on a stick",
    "today": "pass it",
    "needs": "another drink of sugar",
}
CROWD, PITCH, BEES = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the ball and it is the core, that is the bee and she goes backwards
    FY = -800
    def bee(c, f, k, C, D, part, wings=0.6):
        s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_); ball(c - f * 118 * k, P(1, 1, 1) * 118 * k, C, part, max(24, 38 * min(1, k)), 14, lambda v: W.BLUE if v @ f < -0.8 else C if int((v @ f + 1) * 4.6) % 2 else D, None); ball(c + f * 60 * k, P(1, 1, 1) * 98 * k, D, part, max(24, 38 * min(1, k)), 14, None, None); h = c + f * 172 * k - u_ * 8 * k; ball(h, P(1, 1, 1) * 66 * k, C, part, max(22, 32 * min(1, k)), 13, None, None)
        for e in (-1, 1):
            ball(h + s_ * e * 48 * k + f * 26 * k + u_ * 12 * k, P(1, 1, 1) * max(24, 30 * k), W.BLUE, part, 20 if k < 1 else 24, 13, None, None); tube(w, [h + s_ * e * 24 * k + u_ * 58 * k, h + s_ * e * 52 * k + u_ * 112 * k + f * 30 * k, h + s_ * e * 84 * k + u_ * 120 * k + f * 74 * k], [11 * k, 10 * k, 13 * k], D, part, 6, 34, th=10)
            for m in range(5): t = m / 4; [fill(w, c + f * (50 - 34 * m) * k + s_ * e * (70 + 50 * m) * k + u_ * (100 + 40 * m * wings) * k + f * z * 40 * k * math.sin(math.pi * (0.25 + 0.6 * t)), W.unit(u_ - s_ * e * 0.5 * wings), W.unit(s_ * e + u_ * 0.6 * wings - f * 0.5), (74 * k * math.sin(math.pi * (0.25 + 0.6 * t)), 11, 54 * k), PITCH if m % 2 else W.BLUE, part, 446, 1130) for z in (-1, 1)]
            for m, x in enumerate((100, 40, -30)): q = c + f * x * k + s_ * e * 74 * k - u_ * 50 * k; tube(w, [q, q + s_ * e * 60 * k + u_ * 10 * k + f * (1 - m) * 40 * k, q + s_ * e * 84 * k - u_ * 84 * k + f * (1 - m) * 60 * k], [15 * k, 13 * k, 12 * k], D, part, 6, 34, th=11)
    bee(P(-690, -30, -120), W.unit(P(-1, 0.10, -0.42)), 1.45, BEES, CROWD, "that is the bee and she is doing it with her bottom first")
    for e in (-1, 1): tube(w, [P(-560, 30 + 80 * e, -150 - 60 * e), P(-500, 40 + 150 * e, -170 - 30 * e), P(-440, 40 + 170 * e, -110)], [20, 18, 22], CROWD, "that is the bee and she is doing it with her bottom first", 7, 36)
    bee(P(690, 330, -260), W.unit(P(-0.8, -0.35, -0.55)), 0.95, BEES, CROWD, "that is her mate and she has been watching")
    # that is the goal, it is a hole, and that is the sugar
    PH = "that is the hole and if it goes in then you get a drink"
    for t in range(4): r = 520 + 52 * t; k = round(math.tau * r / 58); [fill(w, P(math.cos(b) * r, -470 + 46 * t, math.sin(b) * r), W.unit(P(-math.cos(b) * 0.8, 1, -math.sin(b) * 0.8)), P(-math.sin(b), 0, math.cos(b)), (62, 16, math.tau * r / k * 0.95), W.BLUE if i % 6 == 0 else (BEES, PITCH)[t % 2], PH, 446, 1130) for i in range(k) for b in [math.tau * i / k]]
    c = P(330, FY + 30, -760); PS = "and that is the sugar"; spin(c, [(0, 70), (20, 92), (66, 104)], PS, lambda m, a, i: W.BLUE if i % 3 == 0 else BEES, 34, 12); disc(c + UP * 50, UP, 82, W.BLUE, PS, 34, 12); tube(w, [c + P(20, 60, 0), c + P(60, 180, -20), c + P(150, 230, -30)], [12, 12, 12], CROWD, PS, 6, 34, th=11)
    # that is the pretend one on a stick and that is the man with the stop watch and he has forgotten to press it
    PM = "that is the man with the stop watch and he forgot to press it"; c = P(-190, FY + 10, -790); f = W.unit(P(0.2, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, PITCH, 1.8, ((0.8, 0.6), (0.6, 1.5)), 0.0, part=PM); hd(c + UP * 353, 51, W.unit(f + UP * 0.4), W.BLUE, CROWD, PM); disc(c - s_ * 78 + f * 130 + UP * 304, W.unit(f + UP * 0.3), 46, BEES, "and that is the stop watch", 24, 18, lambda t: BEES if t > 0.8 else W.BLUE)
    q = c + s_ * 80 + f * 100 + UP * 390; rod(q, q + UP * 190 + s_ * 30, 14, W.BLUE, "and that is the pretend one", 38); bee(q + UP * 250 + s_ * 34, W.unit(P(0.9, 0, -0.5)), 0.42, CROWD, BEES, "and that is the pretend one")
    # that is the crowd and they have all got stripes on, and that is the queen
    PC = "that is the crowd and they have all got stripes on"
    for t in range(3):
        k = 15 + 2 * t; R = 730 + 110 * t; y = FY + 40 + 130 * t
        for g in range(k):
            a = math.radians(-16 + 212 * (g + 0.5) / k); o = P(math.cos(a), 0, math.sin(a)); c = o * R + UP * y; f = W.unit(-o - Z * 0.2); s2 = np.cross(UP, f)
            [fill(w, c - UP * 16 + P(-o[2], 0, o[0]) * z * 44, UP, P(-o[2], 0, o[0]), (104, 15, 84), PITCH, "and those are the seats", 446, 1130) for z in (-1, 1)]; ball(c + UP * 52, P(44, 60, 44), BEES, PC, 25, 12, lambda v: CROWD if int((v[1] + 1) * 3.2) % 2 else BEES, None); ball(c + UP * 130, P(32, 32, 32), CROWD, PC, 21, 12, lambda v: W.BLUE if v @ f > 0.3 else CROWD, None); [fill(w, c + UP * 172 + s2 * e * 16, f, W.unit(UP + s2 * e * 0.5), (9, 10, 34), BEES, PC, 446, 1130) for e in (-1, 1)]; [fill(w, c + UP * (100 + 34 * (g % 2)) + s2 * e * 52, f, W.unit(UP + s2 * e * 0.6), (14, 12, 48), CROWD, PC, 446, 1130) for e in (-1, 1)]
    c = P(60, 640, 420); PQ = "that is the queen and she has come to see what the noise is"; f = W.unit(P(0, -0.35, -1)); ball(c, P(140, 170, 130), BEES, PQ, 40, 14, lambda v: CROWD if int((v[1] + 1) * 3.6) % 2 else BEES, None); ball(c + UP * 235, P(86, 86, 86), CROWD, PQ, 34, 13, lambda v: W.BLUE if v @ f > 0.35 else CROWD, None); [fill(w, c + UP * (330 + 22 * (g % 2)) + P(math.cos(b), 0, math.sin(b)) * 66, P(math.cos(b), 0, math.sin(b)), UP, (38, 13, 46 + 30 * (g % 2)), BEES, "and that is her crown", 446, 1130) for g in range(10) for b in [math.tau * g / 10]]

    floors.lay(w, "whirl", FY - 6, "and that is the pitch", CROWD, BEES)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the bee and she is doing it with her bottom first", "that is her mate and she has been watching", "that is the man with the stop watch and he forgot to press it", "and that is the stop watch", "and that is the pretend one", "and that is the sugar")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ball": eye([-60, 160, -1950], [0, 0, 0], 92),
    "bee": eye([-900, 200, -1700], [-640, 0, -100], 50),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Bunting", "cytoplasm": ("Star", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Panorpa", "Space", 4), ("Colinus", "Mass", 4), ("Dynastes", "Time", 4), ("Shieldbug", "Charge", 4), ("LeafInsect", "Time", 4))]
HIVES = []
