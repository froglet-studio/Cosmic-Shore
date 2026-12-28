"""Three. Nine. Seven. One. Five. Goodnight.
"""
import math

import numpy as np

from figures import fill, man, on, sit, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theladysaidthenumbersandnobodyknewwhotheywerefor"
SEED = 4240
NAME = "It Was a Nice Tune and Then She Said the Numbers Again"
DESCRIPTION = "If you turn the knob on the radio, a long way, past the music and past the football, there is a hiss. And in the hiss there is a tune. And it is a jolly tune, and it is out of a music box, and it goes round twelve times. And then there is a lady. And she says, three, nine, seven, one, five. And she says it again, in case you did not get it. And she does two hundred. And then the tune comes back and she goes away. And she did it every hour, every day, for years and years, and she never had a cold. And nobody ever said who she was. And people wrote to ask. And they said, what lady. And there is somebody listening. And they are in a room somewhere with the curtains shut, and they have got a pencil and a little pad, and you eat the pad. And it is only for them. And everybody else in the whole world can hear it, and it is still a secret, and that is very clever. And there was a man in a shed who liked it, and he wrote them all down, for thirty years. And he has got them all in books. And he does not know what any of it says. And one night it was the tune, and then nothing. And she did not come. And he left it on. And he sat there till it was light. And he hoped that they had got home all right."
SUBJECT = "Numbers station, shortwave radio, folk tune interval signal, five figure groups, one time pad, shed listener"
ORIGIN = {
    "maker": "a very jolly tune, twelve times",
    "today": "three, nine, seven, one, five",
    "needs": "somebody to say that they got home all right",
}
RADIO, NUMBERS, SHED = W.TEAMS


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the radio, the core is where the lady comes out, and that is the knob
    FY = -800; PR = "that is the radio and you have to go past the football"
    for i in range(-8, 9):
        for j_ in range(-7, 10):
            x, y = i * 84, j_ * 70 - 30; r = math.hypot(x, y); arch = 640 - 0.00075 * x * x if abs(x) < 600 else 640 - 270 - (abs(x) - 600) * 1.6
            if r < 480 or y > arch or np.linalg.norm(P(x, y, 200)) > 1120: continue
            edge = y + 70 > arch or abs(i) == 8 or j_ == -7; fill(w, P(x, y, 130 + 0.00025 * x * x), -Z, UP, (79, 30 if edge else 15, 66), W.BLUE if edge else SHED if (y < -330 and abs(x) < 420) else RADIO, PR, 446, 1130)
    for r in (486, 520): n = round(math.tau * r / 60); [fill(w, P(math.cos(b) * r, math.sin(b) * r, 70), -Z, P(-math.sin(b), math.cos(b), 0), (30, 26, math.tau * r / n * 0.92), W.BLUE if g % 2 and r > 500 else SHED, "and that is where she comes out", 446, 1130) for g in range(n) for b in [math.tau * g / n]]
    for e in (-1, 1): kc = P(e * 570, -390, 90); disc(kc, -Z, 84, SHED, "and that is the knob", 34, 30, lambda t: W.BLUE if t > 0.8 else SHED); fill(w, kc + P(0, 40, -26), -Z, UP, (16, 14, 72), NUMBERS, "and that is the knob", 446, 1130)
    [fill(w, P(-390 + 60 * i, -455, 96), -Z, UP, (12, 14, 66 if i % 4 == 0 else 36), NUMBERS if i == 9 else W.BLUE, "and those are all the stations", 446, 1130) for i in range(14)]
    # those are the numbers and she says them twice
    PN = "those are the numbers and she says them twice"
    SG = {3: "abgcd", 9: "abcdfg", 7: "abc", 1: "bc", 5: "acdfg"}; XY = {"a": (0, 92, 1), "b": (50, 46, 0), "c": (50, -46, 0), "d": (0, -92, 1), "e": (-50, -46, 0), "f": (-50, 46, 0), "g": (0, 0, 1)}
    for i, n in enumerate((3, 9, 7, 1, 5)):
        a = math.radians(142 - 26 * i); c = P(math.cos(a) * 800, 60 + math.sin(a) * 780, -230 - 40 * math.sin(a))
        for k in SG[n]: (dx, dy, h_) = XY[k]; fill(w, c + P(dx, dy, 0), -Z, X if h_ else UP, (32, 30, 84), NUMBERS, PN, 446, 1130)
    for i in range(34):
        n = (3, 9, 7, 1, 5)[(i * 3 + i // 5) % 5]; a = i * W.GOLDEN; r = 620 + 330 * ((i * 0.7549) % 1); y = -420 + 1100 * ((i * 0.5698) % 1); c = P(math.cos(a) * r, y, abs(math.sin(a)) * r * 0.8 + 260)
        if np.linalg.norm(c) < 1050: [fill(w, c + P(XY[k][0], XY[k][1], 0) * 0.42, -Z, X if XY[k][2] else UP, (13, 13, 35), W.BLUE if i % 3 else NUMBERS, PN, 446, 1130) for k in SG[n]]
    # that is the lady and she has never had a cold, that is the music box
    PL = "that is the lady and she has never had a cold"; c = P(-350, FY + 10, -710); f = W.unit(P(0.45, 0, -1)); s_ = np.cross(UP, f); spin(c, [(0, 134), (160, 82), (280, 62)], PL, lambda m, a, i: W.BLUE if i % 4 == 0 else NUMBERS, 36, 12); hd(c + UP * 332, 50, f, W.BLUE, RADIO, PL, 0.5); q = c + f * 130; rod(q, q + UP * 270, 18, SHED, "and that is what she talks into", 40); ball(q + UP * 300, P(34, 42, 34), W.BLUE, "and that is what she talks into", 20, 11, lambda v: RADIO if abs(v[1]) < 0.25 else W.BLUE, None); [fill(w, c + s_ * 90 + f * 60 + UP * (190 + 32 * m), W.unit(f + UP * 0.4), UP, (76, 9, 29), W.BLUE if m % 2 else SHED, PL, 446, 1130) for m in range(3)]
    # that is the man in the shed and those are all the books, and he has left it on
    PS = "that is the shed and he has left it on"; c = P(400, FY + 6, -560); n_ = W.unit(P(-0.25, 0, -1)); s_ = np.cross(UP, n_)
    for i in range(7):
        for j_ in range(7): fill(w, c - n_ * 130 + s_ * (i - 3) * 56 + UP * (28 + 52 * j_), n_, UP, (53, 16, 49), W.BLUE if (i, j_) in ((1, 4), (1, 5), (2, 4), (2, 5)) else (NUMBERS, RADIO, SHED)[(i * 2 + j_) % 3] if i > 3 and j_ < 5 else SHED, PS, 446, 1130)
    for e in (-1, 1): [fill(w, c + s_ * e * 200 + UP * (28 + 52 * j_) - n_ * (k_ * 56 - 0) + n_ * -20, s_ * e, UP, (52, 16, 49), SHED, PS, 446, 1130) for j_ in range(7) for k_ in range(2)]; [fill(w, c + s_ * e * (34 + 58 * m) + UP * (470 - 34 * m) - n_ * (60 * k_ + 10), W.unit(UP + s_ * e * 0.6), W.unit(s_ * e - UP * 0.6), (56, 15, 62), W.BLUE if (m + k_) % 4 == 0 else RADIO, PS, 446, 1130) for m in range(4) for k_ in range(3)]
    PM = "that is the man and he hopes they got home all right"; q = c + n_ * 40 - s_ * 20; [fill(w, q + UP * 62, UP, n_, (90, 20, 84), SHED, PM, 446, 1130)]; sit(w, q + UP * 78, n_, NUMBERS, 1.5, ((0.8, 0.2), (0.7, 0.1)), PM); hd(q + UP * 78 + UP * 186, 46, W.unit(n_ - UP * 0.2), W.BLUE, SHED, PM); fill(w, q + n_ * 130 + UP * 170, W.unit(UP + n_ * 0.4), s_, (70, 10, 100), W.BLUE, PM, 446, 1130)
    PD = "and that is the one who is listening and the curtains are shut"; c = P(30, FY + 10, -800); f = P(0, 0, -1); man(w, c, UP, f, RADIO, 1.4, ((0.6, 0.6), (0.5, 0.9)), 0.0, part=PD); hd(c + UP * 274, 40, f, W.BLUE, NUMBERS, PD); fill(w, c + UP * 312, UP, X, (104, 12, 104), RADIO, PD, 446, 1130); spin(c + UP * 318, [(0, 42), (46, 38), (48, 6)], PD, lambda m, a, i: RADIO if m else W.BLUE, 26, 10); fill(w, c + UP * 268 - Z * 52, -Z, X, (28, 10, 40), NUMBERS, "and he is eating the pad", 446, 1130)

    floors.lay(w, "whirl", FY - 6, "and that is the hiss", NUMBERS, SHED)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are the numbers and she says them twice", "that is the lady and she has never had a cold", "that is the man and he hopes they got home all right", "and that is the one who is listening and the curtains are shut")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "radio": eye([-60, 100, -1950], [0, 40, 0], 92),
    "listeners": eye([0, -380, -1850], [0, -560, -680], 58),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Telegraph", "cytoplasm": ("Note", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "CobraLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Smilodon", "Mass", 2), ("Lyrebird", "Charge", 4), ("Siskin", "Space", 4), ("Owl", "Space", 2), ("Corythosaurus", "Time", 2))]
HIVES = []
