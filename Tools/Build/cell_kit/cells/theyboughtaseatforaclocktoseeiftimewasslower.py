"""Can I get past? No, that seat is taken. That is Mister Clock.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyboughtaseatforaclocktoseeiftimewasslower"
SEED = 4298
NAME = "It Had Its Seat Belt On and It Did Not Want the Chicken"
DESCRIPTION = "There was a very clever man with hair, and he said that if you go fast then your clock goes slow. And everybody said yes, yes. And nobody had looked. And there were two men and they had got some clocks, and they were the best clocks in the world, and they were as big as a cupboard. And they thought, what goes fast. And they went to the airport. And they bought four tickets, and two were for them, and two were for the clocks. And the ticket said Mister Clock. And they strapped them in. And the lady came round with the trolley and she looked at them. And she did not say anything, she gave them a paper cup. And they went all round the world to the east, and they changed at Istanbul, and they had to run with a clock. And then they went home and had a bath, and they went all round the world to the west. And there was a clock at home, and it had stayed in, in its slippers. And they put them next to each other. And they were different! One had got a bit younger and one had got a bit older. And it was only a tiny bit, it was so small that you could not do anything in it, not even a blink. But it was there. And he had been right, the one with the hair. And they never got their miles."
SUBJECT = "Hafele and Keating 1971 fly atomic clocks round the world in airliner seats booked for Mr Clock, relativity"
ORIGIN = {
    "maker": "two men who had to run with a clock",
    "today": "tick",
    "needs": "tick, but later",
}
CLOCK, SEAT, PLANE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, hd, spin = on(w, "ball", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is mister clock and he is in his seat, and the core is his face
    FY = -800; PC = "that is mister clock and he has got the window"
    for i in range(13):
        for j_ in range(13):
            x, y = (i - 6) * 92, (j_ - 6) * 92 + 60; r = math.hypot(x, y)
            if r < 520 or max(abs(x), abs(y - 60)) > 560: continue
            fill(w, P(x, y, -170), -Z, UP, (86, 16, 86), W.BLUE if max(abs(i - 6), abs(j_ - 6)) == 6 and (i + j_) % 3 == 0 else CLOCK, PC, 446, 1130)
    PD = "and that is his face and it is never wrong"
    for i in range(48): a = math.tau * i / 48; fill(w, P(math.cos(a) * 480, 60 + math.sin(a) * 480, -210), -Z, P(math.cos(a), math.sin(a), 0), (30, 22, 76 if i % 4 == 0 else 34), PLANE if i % 4 == 0 else W.BLUE, PD, 446, 1130)
    for y in (-1, 1): [fill(w, P((i - 5.5) * 94, 60 + y * 606, -110 + 92 * k_), UP * y, X, (86, 16, 88), CLOCK, PC, 446, 1130) for i in range(12) for k_ in range(3)]
    for e in (-1, 1): [fill(w, P(e * 606, (j_ - 6) * 92 + 60, -110 + 92 * k_), X * e, UP, (86, 16, 86), CLOCK if (j_ + k_) % 5 else W.BLUE, PC, 446, 1130) for j_ in range(13) for k_ in range(3)]
    for m, x in enumerate((-300, -100, 100, 300)): ball(P(x, 740, 0), P(44, 44, 44), (PLANE, SEAT)[m % 2], "and those are his buttons", 26, 13, None, None)
    # that is the seat belt and it goes right across
    PB = "that is his seat belt and it is done up"
    for i in range(16):
        x = (i - 7.5) * 86; y = -480 - 50 * math.cos(x / 680 * 1.5)
        if abs(x) > 60: fill(w, P(x, y, -262), W.unit(P(0, 0.1, -1)), X, (78, 16, 80), SEAT if i % 4 else W.BLUE, PB, 446, 1130)
    [fill(w, P(x, -532 + y, -290), -Z, X, (30, 22, 62), PLANE, PB, 446, 1130) for x in (-33, 33) for y in (-52, 52)]; [fill(w, P(x, -532, -290), -Z, UP, (30, 22, 66), PLANE, PB, 446, 1130) for x in (-64, 0, 64)]
    # that is the seat, and it has got arms
    PS = "that is his seat and they bought it"
    for e in (-1, 1): [fill(w, P(e * 690, -640, -330 + 88 * m), UP, Z, (84, 36, 82), SEAT, PS, 446, 1130) for m in range(5)]; [fill(w, P(e * 690, -720, -330 + 88 * m), X * e, Z, (70, 18, 82), W.BLUE if m % 3 == 0 else SEAT, PS, 446, 1130) for m in range(5)]
    for i in range(9): [fill(w, P((i - 4) * 104, 840 - 88 * j_ + (0 if abs(i - 4) < 4 else -40), 260 + 24 * j_), -Z, UP, (96, 20, 82), W.BLUE if j_ == 1 and i % 2 else SEAT, PS, 446, 1130) for j_ in range(3)]
    # that is the aeroplane, those are all the windows, and it is dark
    PW = "that is the aeroplane and it is going round the world"
    for k_, zz in enumerate((-120, 60, 240, 420, 600)):
        Rr = 1030 if zz < 420 else 930 if zz < 600 else 830
        for i in range(27):
            b = math.radians(-36 + 9.7 * i); q = P(math.cos(b) * Rr, math.sin(b) * Rr, zz); win = i in (3, 4, 23, 24)
            fill(w, q, P(-math.cos(b), -math.sin(b), 0), Z, (math.radians(9.7) * Rr * 0.9, 16, 60 if win else 160), PLANE if not win else W.BLUE, PW, 446, 1130)
    # that is the lady with the trolley, and those are the men and they have got a cup
    PT_ = "that is the lady and she did not say anything"; c = P(-330, FY + 14, -720); f = W.unit(P(0.9, 0, -0.45)); s_ = np.cross(UP, f); man(w, c, UP, f, SEAT, 1.9, ((1.1, 0.8), (1.1, 0.4)), 0.2, part=PT_); hd(c + UP * 372, 54, f, W.BLUE, CLOCK, PT_, 0.7); spin(c + UP * 410, [(0, 46), (36, 40), (40, 10)], PT_, lambda m, a, i: SEAT, 28, 12)
    PY = "that is the trolley and there is chicken or fish"; q = c + f * 220; [fill(w, q + d * hh + np.cross(UP, d) * i * 60 + UP * (50 + 66 * j_), d, UP, (56, 14, 62), W.BLUE if j_ == 2 else PLANE, PY, 446, 1130) for d, hh, n_ in ((f, 96, 1), (-f, 96, 1), (s_, 66, 1.5), (-s_, 66, 1.5)) for i in ((-0.5, 0.5) if n_ == 1 else (-1, 0, 1)) for j_ in range(3)]; [spin(q + f * x + s_ * y + UP * 206, [(0, 17), (46, 24)], "and that is a paper cup and it is for mister clock", lambda m, a, i: CLOCK, 22, 11) for x, y in ((-56, 20), (0, -24), (56, 20))]
    PM = "that is one of the men and he has got his coat on because they had to run"; c = P(330, FY + 14, -770); f = W.unit(P(-0.7, 0, -0.7)); man(w, c, UP, f, PLANE, 1.85, ((0.9, 1.5), (0.4, 0.4)), 0.6, part=PM); hd(c + UP * 363, 54, f, W.BLUE, SEAT, PM); q = c + f * 40 + np.cross(UP, f) * -140 + UP * 210; [fill(w, q + X * i * 40 + UP * j_ * 40, -Z, UP, (37, 40, 37), W.BLUE if (i, j_) == (0, 0) else CLOCK, "and that is another clock and he is carrying it", 446, 1130) for i in (-1, 0, 1) for j_ in (-1, 0, 1)]

    floors.lay(w, "rings", FY - 6, "and that is the carpet and it goes all the way to the front", SEAT, CLOCK)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is his seat belt and it is done up", "that is the lady and she did not say anything", "that is the trolley and there is chicken or fish", "and that is a paper cup and it is for mister clock", "that is one of the men and he has got his coat on because they had to run")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "clock": eye([-60, 160, -1950], [0, 20, 0], 98),
    "trolley": eye([0, -330, -1850], [-40, -580, -740], 54),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Compasses", "cytoplasm": ("Cog", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fregata", "Charge", 4), ("Porpita", "Space", 4), ("Snakefly", "Time", 4), ("MantisShrimp", "Mass", 4), ("Drongo", "Space", 4))]
HIVES = []
