"""Twist it. More. More. Now let go and do not touch it.
"""
import math

import numpy as np

from figures import fill, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hehungabucketonaropeandhewantedtoknowwhowasturning"
SEED = 4339
NAME = "The Water Knew and It Went Up the Sides"
DESCRIPTION = "And he got a bucket and he filled it with water and he hung it up on a long rope. And he turned it round and round till the rope was as tight as a plait. And he held it still. And the water was flat. And then he let go! And the bucket went round, but the water did not, not yet, it had not noticed. And it was still flat. And then it did notice. And it went round as well, and it went hollow in the middle and it climbed up the sides. And now they were both going round together and neither of them was going past the other. And so how does it know? That is what he wanted to know. If there was only a bucket and there was nobody else, no trees and no stars and not even him, would it still go up the sides. And he thought about it for all of his life. And he said yes. And then two hundred years later somebody said no, it is the stars, they are holding on to it. And nobody has ever been able to take the stars away to see. And the cow came and drank it."
SUBJECT = "Isaac Newton 1687 rotating bucket thought experiment, water climbs the sides, absolute space, Ernst Mach and the distant stars"
ORIGIN = {
    "maker": "a man who thought about it all his life",
    "today": "a long rope and a cow",
    "needs": "every one of the stars, perhaps",
}
WATER, STAVE, ROPE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, rod, rows, hd, spin = on(w, "ball", "rod", "rows", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the bucket and I have cut it in half so that you can see, and the core is in the hollow
    FY = -800; PW = "that is the water and it is going up the sides"; PB = "that is the bucket and it is going round"
    for i in range(-13, 14):
        for j_ in range(-10, 9):
            x, y = i * 71 + 35.5 * (j_ % 2), j_ * 69; hw = 690 + 0.2 * y
            if abs(x) > hw or math.hypot(x, y) < 468 or y < -690: continue
            wall = abs(x) > hw - 74; top = -500 + 0.0024 * x * x
            if wall: fill(w, P(x, y, 0), P(0, 0, -1), UP, (68, 60, 66), W.BLUE if j_ in (-7, 0, 6) else STAVE, PB, 446, 1130)
            elif y < top: fill(w, P(x, y, 30), P(0, 0, -1), UP, (66, 18, 64), W.BLUE if y > top - 76 else WATER, PW, 446, 1130)
    # the rest of it goes back behind, like a bucket does
    for j_ in (-6, 0, 6): R = 690 + 13.8 * j_; [fill(w, P(math.cos(a) * R, j_ * 69, math.sin(a) * R), P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (60, 16, 100), W.BLUE if m % 4 == 0 else STAVE, "and those are the hoops at the back", 446, 1130) for m in range(1, 19) for a in [math.pi * m / 19]]
    # that is the rope and it is as tight as a plait
    PR = "that is the rope and it is as tight as a plait"
    for k in range(3): pts = [P(math.cos(b) * 60, 760 + 27 * m, math.sin(b) * 60) for m in range(12) for b in [m * 0.62 + math.tau * k / 3]]; tube(w, pts, [30] * 12, ROPE if k else W.BLUE, PR, 6, 46)
    for e in (-1, 1): tube(w, [P(e * 780, 540, 0), P(e * 690, 700, 0), P(e * 440, 790, 0), P(e * 110, 800, 0)], [24, 24, 24, 24], ROPE, "and that is the handle", 6, 58)
    # that is him and he is thinking about it, and that is the cow who drank it, and those are the stars
    PM = "that is him and he thought about it for all of his life"; c = P(-300, FY + 14, -740); f = W.unit(P(0.6, 0.5, 0.6)); spin(c, [(0, 118), (170, 84), (280, 60), (312, 30)], PM, lambda m, a, i: W.BLUE if i % 5 == 0 else ROPE, 40, 12); hd(c + UP * 372, 55, f, W.BLUE, STAVE, PM, 1.6); tube(w, [c + P(70, 250, -40), c + P(130, 200, -90), c + P(80, 300, -100)], [22, 20, 17], ROPE, PM, 6, 34)
    PC = "and that is the cow and she drank it"; c = P(280, FY + 14, -700); f = W.unit(P(-0.9, 0, -0.4)); s_ = np.cross(UP, f); rows(c + UP * 190, P(80, 146, 84), 38, 13, PC, lambda q, r, i: W.BLUE if (r * 3 + i * 5) % 7 < 2 else STAVE, lambda q: True, f, s_); [rod(c + f * u * 96 + s_ * v * 44, c + f * u * 96 + s_ * v * 44 + UP * 108, 24, STAVE, PC, 40) for u in (-1, 1) for v in (-1, 1)]; h = c + f * 200 + UP * 190; ball(h, P(56, 62, 56), STAVE, PC, 28, 12, None, None); ball(h + f * 50 - UP * 44, P(40, 34, 40), W.BLUE, PC, 22, 12, None, None); [rod(h + UP * 50 + s_ * e * 34, h + UP * 100 + s_ * e * 70, 14, ROPE, PC, 34) for e in (-1, 1)]; spin(h - UP * 176 + f * 60, [(0, 52), (84, 74)], "and that is the little bucket", lambda m, a, i: W.BLUE if i % 4 == 0 else WATER, 34, 12)
    PS = "and those are the stars and somebody says that it is them doing it"
    for g in range(15):
        a = math.tau * (g * 0.618 % 1); y = -200 + 900 * (g * 0.7549 % 1); o = W.unit(P(math.cos(a) * math.sqrt(1 - (y / 1000) ** 2), y / 1000, abs(math.sin(a)) * math.sqrt(1 - (y / 1000) ** 2) * 0.9 + 0.1)); q = o * 960
        if o[2] < 0.35: continue
        s_ = W.unit(np.cross(UP, o)); u_ = np.cross(o, s_); [fill(w, q + (s_ * math.cos(b) + u_ * math.sin(b)) * 58, o, s_ * math.cos(b) + u_ * math.sin(b), (28, 14, 70), (ROPE, WATER)[g % 2], PS, 446, 1130) for m in range(5) for b in [math.tau * m / 5 + math.pi / 2]]

    floors.lay(w, "whirl", FY - 6, "and that is the yard", ROPE, WATER)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the handle", "and that is the little bucket", "that is the rope and it is as tight as a plait", "that is him and he thought about it for all of his life", "and that is the cow and she drank it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bucket": eye([-60, 160, -1950], [0, 120, 0], 98),
    "cow": eye([0, -330, -1850], [0, -580, -700], 58),
    "side": eye([1300, 650, -1450], [0, 80, 0], 86),
}
PARTS = {"nucleus": "Druse", "membrane": "Planets", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Moonwort", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Deinopis", "Charge", 4), ("Tyrannosaurus", "Space", 2), ("Badger", "Mass", 4), ("Calopteryx", "Time", 4), ("Matamata", "Charge", 4))]
HIVES = []
