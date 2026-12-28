"""Close your eyes. Now bite. Is that a new one or an old one?
"""
import math

import numpy as np

from figures import fill, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "heateoldcrispsandhethoughttheywerenewones"
SEED = 4336
NAME = "They Turned the Crunch Up and They Were Fresh Again"
DESCRIPTION = "And there was a man in a booth and he had headphones on, and there was a microphone right by his mouth. And there was a tin of crisps, and they are the ones that are all the same shape and fit in each other. And he had to bite a hundred and eighty of them, one bite each and then spit. And some of them had been left out. And when he bit one he heard it in his ears. And there was a lady outside with a knob! And she turned up the crunch. And he said, ooh, that one is lovely and new. And it was from last week! And then she turned it down. And he said, that one is no good, it has gone soft. And it was out of the same tin. And it was only his ears that were eating. And that is why the bag is so noisy, they did that on purpose, a bag does not have to be noisy. And they got a prize for it and they bit it. And now I shut my ears when it is sprouts. And it does not work on a sprout."
SUBJECT = "Crisps taste fresher when the crunch is louder, Oxford 2004, headphones and a microphone, Ig Nobel nutrition prize 2008"
ORIGIN = {
    "maker": "a tin of crisps from last week",
    "today": "a lady with a knob",
    "needs": "two ears that wanted to have a go at eating",
}
CUP, CRISP, BOOTH = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # those are the headphones and they are on him, and the core is his head and it is all crunch in there
    FY = -800; PH = "those are his headphones and they are very big"; PC = "and that is the crunch and she has turned it up"
    for r in range(2): R = 830 + 78 * r; n = round(math.pi * 1.0 * R / 76); [fill(w, P(math.cos(a) * R, math.sin(a) * R + 60, 40 - 30 * r), P(math.cos(a), math.sin(a), 0) if r else P(0, 0, -1), P(-math.sin(a), math.cos(a), 0), (74, 30, math.pi * R / n * 0.92), W.BLUE if (i + r) % 5 == 0 else CUP, PH, 446, 1130) for i in range(n) for a in [math.pi * (i + 0.5) / n]]
    for e in (-1, 1):
        for i in range(-3, 4):
            for j_ in range(-4, 5): d = (i / 2.9) ** 2 + (j_ / 4.1) ** 2; x, y = e * (770 + 60 * i), -40 + 64 * j_; fill(w, P(x, y, -40 + 40 * d), P(0, 0, -1), UP, (56, 40, 60), W.BLUE if d < 0.2 else BOOTH if d < 0.6 else CUP, "and that is where his ear goes", 446, 1130) if d < 1.12 and math.hypot(x, y) > 500 else None
        for k in range(3): R = 500 + 40 * k; [fill(w, P(e * math.cos(b) * R, math.sin(b) * R + 0, -120 - 60 * k), P(0, 0, -1), P(-e * math.sin(b), math.cos(b), 0), (26, 18, 58), CRISP, PC, 446, 1130) for m in range(-2 - k, 3 + k) for b in [math.radians(9 * m)]]
    # that is a crisp and it is the shape of a saddle, and those are all of them flying about
    def crisp(c, n, s_, k, C, Q):
        n = W.unit(n); s_ = W.unit(s_ - n * (s_ @ n)); u_ = np.cross(n, s_); [fill(w, c + (s_ * i * 46 + u_ * j_ * 46) * k + n * (i * i - j_ * j_) * 9 * k, W.unit(n - s_ * 0.34 * i + u_ * 0.34 * j_), s_, (43 * k, 12, 43 * k), W.BLUE if (i + 2 * j_) % 5 == 0 else C, Q, 446, 1130) for i in range(-2, 3) for j_ in range(-2, 3) if i * i + j_ * j_ < 7]
    for g in range(9): a = math.radians(24 + 16.5 * g); crisp(P(math.cos(a) * 640, math.sin(a) * 640 + 30, -40), P(math.sin(g * 2.0) * 0.4, math.cos(g * 1.3) * 0.4, -1), P(math.cos(g), math.sin(g), 0), 0.92, CRISP, "those are the crisps and that one is from last week")
    # that is him in the booth and that is the lady with the knob, and that is the tin
    PM = "that is the man and he has got a hundred and eighty to do"; c = P(-60, FY + 14, -740); f = W.unit(P(0.2, 0, -1)); spin(c, [(0, 110), (150, 92), (240, 60), (268, 28)], PM, lambda m, a, i: W.BLUE if i % 5 == 0 else BOOTH, 38, 12); hd(c + UP * 330, 58, f, W.BLUE, CUP, PM); [ball(c + UP * 330 + X * e * 78, P(26, 40, 40), CUP, PM, 22, 12, None, None) for e in (-1, 1)]; crisp(c + P(30, 270, -120), P(0.2, 0.9, -0.3), X, 0.6, CRISP, "and that is the one he is having")
    PL = "that is the lady and that is her knob"; c = P(420, FY + 14, -670); f = W.unit(P(-0.9, 0, -0.4)); spin(c, [(0, 112), (150, 76), (260, 56), (290, 28)], PL, lambda m, a, i: W.BLUE if i % 4 == 0 else CUP, 38, 12); hd(c + UP * 346, 52, f, W.BLUE, BOOTH, PL, 1.4); disc(c + f * 130 + UP * 190, f, 74, CRISP, PL, 36, 20); rod(c + f * 160 + UP * 190, c + f * 160 + UP * 250, 15, W.BLUE, PL, 30)
    PT_ = "and that is the tin"; c = P(-420, FY + 14, -640); spin(c, [(0, 88), (240, 88)], PT_, lambda m, a, i: W.BLUE if i % 4 == 0 else CUP, 48, 14); [crisp(c + UP * (262 + 34 * m), UP, X, 0.74, CRISP, PT_) for m in range(3)]
    PO = "those are the other bags and they are noisy on purpose"
    for g in range(9): a = math.radians(-2 + 23 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); c = o * 800 + UP * (FY + 14); C = (BOOTH, CUP, CRISP)[g % 3]; [fill(w, c + s_ * (-62 + 62 * i) + UP * (40 + 70 * m) - o * (24 * math.cos(1.2 * (i - 1)) * math.sin(0.8 * m)), -o, UP, (57, 18, 66), W.BLUE if m in (0, 4) else C, PO, 446, 1130) for i in range(3) for m in range(5)]

    floors.lay(w, "rug", FY - 6, "and that is the booth and it has got a carpet", BOOTH, CRISP)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the one he is having", "those are the crisps and that one is from last week", "and that is the crunch and she has turned it up", "that is the lady and that is her knob", "that is the man and he has got a hundred and eighty to do")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "headphones": eye([-60, 160, -1950], [0, 80, 0], 98),
    "bite": eye([0, -330, -1850], [0, -580, -690], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Bells", "membrane": "Telegraph", "cytoplasm": ("Grain", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Hogweed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Shieldbug", "Mass", 4), ("Ichneumon", "Charge", 4), ("Rootvole", "Time", 3), ("OrchidMantis", "Time", 4), ("StagBeetle", "Mass", 4))]
HIVES = []
