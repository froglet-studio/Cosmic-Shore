"""Shhh. It is four minutes past ten. You will have to wait.
"""
import math

import numpy as np

from figures import fill, man, on, sit, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "youcouldnotpullthechainaftertenoclock"
SEED = 4218
NAME = "They Were All Awake and They Were All Holding On"
DESCRIPTION = "It is a big tall house and it is all flats, and it is night time, and it is very very clean. And there is a paper on the wall downstairs, and it is all the rules. And you are not allowed to do the washing on a Sunday. And you are not allowed to hang it out either. And you are not allowed to flush the loo after ten o'clock. Because it wakes up Mr Huber. And it is one minute to ten. And everybody is on the stairs in their slippers and they are running, but they are running quietly. And at ten o'clock it all goes, whoosh, whoosh, whoosh, whoosh, whoosh, all down the pipes, all the way to the bottom. And then it stops. And you could hear a pin. And there is a man on the fourth floor. And he had some prunes. And he is sitting in the dark, and he is looking at the chain. And he puts his hand out. And he takes it back. And the lady upstairs is lying in bed with her eyes open, and she knows. And it is only a rule in some of the houses. And it is not really a law. And everybody thinks it is. And at six in the morning, it is like the sea. And Mr Huber says, I did not sleep a wink. It was too quiet."
SUBJECT = "Swiss apartment house rules, no toilet flushing after ten at night, Hausordnung"
ORIGIN = {
    "maker": "a man who does not like the pipes",
    "today": "holding on",
    "needs": "six o'clock in the morning",
}
PIPE, FLATS, FOLK = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    rod, hd, spin = on(w, "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the pipe and it goes all the way down, and the core is what is waiting at the top of it
    FY = -800; PP = "that is the pipe and it goes past everybody"; pts = []
    for g in range(41): u = -0.27 + 1.50 * g / 40; a = math.radians(-90 + 360 * u); y = max(-720, min(700, 500 - 1000 * u)); r = min(640, math.sqrt(max(1, 900 ** 2 - y * y))); pts.append(P(math.cos(a) * r, y, math.sin(a) * r))
    tube(w, pts, [74] * 41, PIPE, PP, 10, 56, lambda t, k: W.BLUE if round(t * 82) % 8 == 0 else PIPE, th=14)
    for g in range(3, 40, 5): d = W.unit(pts[g + 1] - pts[g - 1]); e1 = W.unit(np.cross(d, UP)); e2 = np.cross(d, e1); [fill(w, pts[g] + (e1 * math.cos(b) + e2 * math.sin(b)) * 98, e1 * math.cos(b) + e2 * math.sin(b), d, (46, 16, 40), FLATS, "and those are the joins", 446, 1130) for m in range(13) for b in [math.tau * m / 13]]
    # that is the house with the front off, and there is a room for everybody
    PH = "that is the house and they have all got a room"
    for e in (-1, 1):
        for g in range(4):
            y = -520 + 285 * g; c = P(e * 830, y, -230); n_ = W.unit(P(-e * 0.35, 0, -1)); s_ = np.cross(UP, n_)
            for i in range(6):
                [fill(w, c + s_ * (i - 2.5) * 50 + UP * (-130 + 0 * j_) - n_ * (j_ * 52 - 52), UP, s_, (48, 16, 46), FLATS, PH, 446, 1130) for j_ in range(3)]
                [fill(w, c + s_ * (i - 2.5) * 50 + UP * (-98 + 50 * j_) - n_ * 84, n_, UP, (46, 12, 46), W.BLUE if (i + j_) % 2 else (FOLK, PIPE)[(g + (e > 0)) % 2], PH, 446, 1130) for j_ in range(5)]
            C = (FOLK, FLATS)[g % 2]; PM = "those are all the people and they are awake"; b = c - UP * 118
            if (g + (e > 0)) % 2:                                                                                        # that one is in bed with their eyes open
                [fill(w, b + s_ * (i - 2) * 46 + UP * 26 + n_ * 6, UP, s_, (74, 30, 43), W.BLUE if i == 4 else C, PM, 446, 1130) for i in range(5)]; hd(b + s_ * 92 + UP * 76 + n_ * 10, 29, W.unit(n_ + UP * 0.4), W.BLUE, PIPE, PM)
            else:                                                                                                          # and that one is sitting and looking at the chain
                spin(b + s_ * -30, [(0, 24), (36, 30), (58, 44)], PM, lambda m, a, i: W.BLUE, 24, 11); sit(w, b + s_ * -30 + UP * 62, n_, C, 0.85, ((0.7, 0.2), (0.7, 0.2)), PM); hd(b + s_ * -30 + UP * 178, 28, n_, W.BLUE, PIPE, PM)
                fill(w, b + s_ * 78 + UP * 196, n_, s_, (52, 34, 84), W.BLUE, PM, 446, 1130); [fill(w, b + s_ * 104 + UP * (168 - 23 * m), n_, UP, (9, 9, 19), C, PM, 446, 1130) for m in range(4)]
    # that is the clock and it is four minutes past ten
    PK = "that is the clock and it is four minutes past ten"; c = P(0, 720, -400); n_ = W.unit(P(0, -0.35, -1)); u_ = W.unit(np.cross(n_, np.cross(UP, n_))); s_ = np.cross(u_, n_)
    for r in (40, 86, 132): m = max(6, round(math.tau * r / 46)); [fill(w, c + (s_ * math.cos(b) + u_ * math.sin(b)) * r, n_, s_ * -math.sin(b) + u_ * math.cos(b), (43, 14, math.tau * r / m * 0.92), W.BLUE, PK, 446, 1130) for i in range(m) for b in [math.tau * i / m]]
    [fill(w, c + (s_ * math.cos(b) + u_ * math.sin(b)) * 176, n_, s_ * -math.sin(b) + u_ * math.cos(b), (34, 34, 42), FOLK, PK, 446, 1130) for i in range(24) for b in [math.tau * i / 24]]
    [fill(w, c + n_ * 26 + d * (24 + 38 * g), n_, d, (22, 14, 36), FLATS, PK, 446, 1130) for (d, k_) in ((W.unit(-s_ * 0.85 + u_ * 0.6), 2), (W.unit(s_ * 0.35 + u_), 3)) for g in range(k_)]
    # those are the rules, that is Mr Huber, and those are the ones who are running but quietly
    PN = "those are the rules and there are a lot of them"; c = P(-330, FY + 200, -720); n_ = W.unit(P(0.25, 0, -1)); s_ = np.cross(UP, n_); [fill(w, c + s_ * (i - 2) * 44 + UP * (j_ - 4) * 40, n_, UP, (42, 16, 37), PIPE if i in (0, 4) or j_ in (0, 8) else W.BLUE if j_ % 2 else (FLATS if i < 3 or j_ == 4 else W.BLUE), PN, 446, 1130) for i in range(5) for j_ in range(9)]
    PZ = "that is Mr Huber and he did not sleep a wink"; c = P(60, FY + 10, -790); f = P(0, 0, -1); spin(c, [(0, 105), (200, 62), (262, 66)], PZ, lambda m, a, i: W.BLUE if i % 3 == 0 else FLATS, 34, 11); hd(c + UP * 312, 48, f, W.BLUE, FOLK, PZ); [fill(w, c + UP * (358 + 34 * g) + X * 17 * g, W.unit(UP + X * 0.5), X, (62 - 18 * g, 32, 62 - 18 * g), PIPE if g % 2 else FOLK, PZ, 446, 1130) for g in range(3)]; rod(c + P(40, 230, -20), c + P(20, 296, -96), 21, FLATS, PZ, 30)
    PG = "and those are the ones who are running but quietly"
    for g in range(5): a = math.radians(-62 + 23 * g); c = P(math.cos(a) * 760, FY + 10, math.sin(a) * 760); f = W.unit(P(math.sin(a) * -1, 0, math.cos(a))); man(w, c, UP, f, (FOLK, FLATS)[g % 2], 1.25, ((0.8, 0.6), (-0.4, 0.4)), 0.75, part=PG); hd(c + UP * 245, 35, f, W.BLUE, PIPE, PG); [fill(w, c + UP * (278 + 25 * m) - f * 12 * m, UP, f, (42 - 12 * m, 23, 42 - 12 * m), FOLK, PG, 446, 1130) for m in range(3)]

    floors.lay(w, "harlequin", FY - 6, "and that is the floor and you could eat your dinner off it", FOLK, FLATS)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the clock and it is four minutes past ten", "that is Mr Huber and he did not sleep a wink", "those are the rules and there are a lot of them", "and those are the ones who are running but quietly")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pipe": eye([-60, 160, -1950], [0, 0, 0], 92),
    "huber": eye([0, -420, -1800], [0, -600, -740], 42),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Telegraph", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Muguet", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
    {"species": "BleedingHeart", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Comet", "Time", 4), ("Tarsier", "Space", 4), ("Actias", "Charge", 4), ("Anteater", "Mass", 4), ("Orthocone", "Mass", 4))]
HIVES = []
