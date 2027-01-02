"""There were two when I put them in. I counted.
"""
import math

import numpy as np

from figures import fill, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hemadeasumforthesocksandtheansweroneismissing"
SEED = 4229
NAME = "He Is a Proper Doctor and He Did It on a Big Blackboard"
DESCRIPTION = "There is a washing machine, and you put in two, and you get out one. And everybody knows. And nobody had ever done a sum about it. And so there was a man and he did sums for a job, and he had a colleague, and he was a doctor of what is in your head. And they asked two thousand people about their socks. And they said, how many. And how often. And do you like doing the washing. And they put it all on a big board, and it had brackets. And it says, everybody loses one and a bit every month. And that is fifteen a year. And if you live till you are old then it is one thousand two hundred and sixty four socks. And that is a sock as long as a street. And where do they go. And one is behind the radiator. And one is in the corner of the duvet and you have been sleeping with it. And one went out on the line and it liked it. And the doctor said, people look for it for a bit, and then they think, it will be with the other one. And there is a place. And it is round the back of the drum, and it is warm, and it is dark, and they are all in there. And there is not one single pair. And they are having a lovely time."
SUBJECT = "Sock Loss Index formula 2016, washing machine, one thousand two hundred and sixty-four lost socks"
ORIGIN = {
    "maker": "a sum with brackets in it",
    "today": "there were two when I put them in",
    "needs": "somewhere warm, round the back of the drum",
}
SOCK, BOARD, DOCTORS = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    rod, hd, spin = on(w, "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the sock, it is all the socks you will ever lose, and it goes round the core and it has got a toe
    FY = -800; PS = "that is the sock and it is as long as a street"; pts = []; rad = []
    for g in range(45): u = -0.10 + 1.20 * g / 44; a = math.radians(-90 + 360 * u); y = 560 - 960 * u; r = min(660, math.sqrt(max(1, 870 ** 2 - y * y))); pts.append(P(math.cos(a) * r, y, math.sin(a) * r)); rad.append(118 + 14 * math.sin(g * 0.35) + (26 if g < 3 else 0))
    hl = pts[-1]; d = W.unit(pts[-1] - pts[-2]); pts += [hl + d * 80 + UP * -30, hl + d * 120 + P(-60, -90, -110), hl + d * 90 + P(-190, -120, -190), hl + d * 60 + P(-330, -122, -200)]; rad += [122, 116, 104, 66]
    tube(w, pts, rad, SOCK, PS, 14, 58, lambda t, k: (BOARD if t > 0.945 or 0.865 < t < 0.90 else W.BLUE if t < 0.035 else (SOCK, SOCK, W.BLUE, DOCTORS, W.BLUE)[int(t * 62) % 5]), th=12)
    # that is the blackboard and that is the sum, and the answer is that one is missing
    PB = "that is the board and it has got brackets"
    for i in range(23):
        for j_ in range(8):
            a = math.radians(38 + 104 * (i + 0.5) / 23); o = P(math.cos(a), 0, math.sin(a)); y = -330 + 78 * j_; R = 905; e = i in (0, 22) or j_ in (0, 7); fill(w, o * R + UP * y, -o, UP, (math.radians(104) * R / 23 * 0.94, 26 if e else 12, 74), W.BLUE if e else BOARD, PB, 446, 1130) if np.linalg.norm(o * R + UP * y) < 1120 else None
    CH = {"(": [(1, 4), (0, 3), (0, 2), (0, 1), (1, 0)], ")": [(0, 4), (1, 3), (1, 2), (1, 1), (0, 0)], "2": [(0, 4), (1, 4), (2, 3), (1, 2), (0, 1), (0, 0), (1, 0), (2, 0)], "-": [(0, 2), (1, 2), (2, 2)], "1": [(1, 4), (1, 3), (1, 2), (1, 1), (1, 0), (0, 3)], "=": [(0, 3), (1, 3), (2, 3), (0, 1), (1, 1), (2, 1)], "?": [(0, 4), (1, 4), (2, 3), (1, 2), (1, 0)]}; col_ = 0
    for ch in "(2-1)=?":
        for (x, y) in CH[ch]: a = math.radians(136 - 2.55 * (col_ + x)); o = P(math.cos(a), 0, math.sin(a)); fill(w, o * 872 + UP * (-140 + 52 * y), -o, UP, (34, 14, 44), W.BLUE if ch != "?" else SOCK, "and that is the sum and nobody had ever done it", 446, 1130)
        col_ += 3 if ch in "()" else 4
    # those are the two of them, and those are the socks on the line and they are lonely
    PD = "that is the doctor who does sums and that is the other one"
    for (x, z, C, e) in ((-330, -730, DOCTORS, 1), (150, -790, DOCTORS, -1)):
        c = P(x, FY + 10, z); f = W.unit(P(0.35 * e, 0, -1)); spin(c, [(0, 112), (170, 76), (270, 60)], PD, lambda m, a, i: W.BLUE if i % 3 == 0 else C, 34, 12); h = c + UP * 318; hd(h, 48, f, W.BLUE, SOCK if e > 0 else BOARD, PD); s_ = np.cross(UP, f); rod(c + s_ * 66 * e + UP * 240, c + s_ * 150 * e + UP * 300 + f * 40, 27, DOCTORS, PD, 34); q = c + s_ * 158 * e + UP * 296 + f * 46; [fill(w, q - UP * 36 * m, f, UP, (40, 18, 34), SOCK if m % 2 else W.BLUE, PD, 446, 1130) for m in range(3)]; fill(w, q - UP * 100 + s_ * 26 * e, f, s_, (32, 18, 86), SOCK, PD, 446, 1130); [fill(w, h + f * 50 + s_ * 18 * e2 + UP * 7 + (s_ * math.cos(b) + UP * math.sin(b)) * 17, f, -s_ * math.sin(b) + UP * math.cos(b), (8, 9, 14), BOARD, PD, 446, 1130) for e2 in (-1, 1) for m in range(6) for b in [math.tau * m / 6]]
    PL = "and those are all the odd ones and they are having a lovely time"
    for g in range(16):
        a = math.radians(-34 + 248 * g / 15); r = 800; q = P(math.cos(a) * r, 500 - 60 * math.sin(math.pi * ((g % 5) / 4.0)), math.sin(a) * r); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-math.sin(a), 0, math.cos(a)); C = (SOCK, DOCTORS, BOARD)[(g * 2 + g // 3) % 3]
        if np.linalg.norm(q) > 1090: continue
        fill(w, q + UP * 24, o, UP, (15, 26, 50), W.BLUE, PL, 446, 1130); [fill(w, q - UP * (20 + 42 * m), o, UP, (58, 24, 39), W.BLUE if m == 0 or (m == 2 and g % 2) else C, PL, 446, 1130) for m in range(4)]; [fill(w, q - UP * 184 + s_ * (4 + 42 * m) * (1 if g % 2 else -1), o, s_, (46, 24, 39), W.BLUE if m == 2 else C, PL, 446, 1130) for m in range(3)]
    # and that is the machine, and there were two when you put them in
    PM = "and that is the machine and it is not saying"; c = P(500, FY + 150, -540); n_ = W.unit(P(-0.45, 0, -1)); s_ = np.cross(UP, n_)
    for i in range(6):
        for j_ in range(6):
            if math.hypot(i - 2.5, j_ - 2.0) < 1.9: continue
            fill(w, c + s_ * (i - 2.5) * 52 + UP * (j_ - 2.5) * 52, n_, UP, (49, 24, 49), BOARD if j_ == 5 and i in (0, 1) else SOCK if (j_ == 5 and i == 4) else DOCTORS, PM, 446, 1130)
    for g in range(16): b = math.tau * g / 16; fill(w, c - UP * 26 + n_ * 12 + (s_ * math.cos(b) + UP * math.sin(b)) * 96, n_, -s_ * math.sin(b) + UP * math.cos(b), (24, 26, 35), W.BLUE, PM, 446, 1130)
    fill(w, c - UP * 34 + n_ * 6 + s_ * 10, n_, UP, (46, 22, 76), SOCK, PM, 446, 1130); fill(w, c - UP * 76 + n_ * 6 + s_ * 36, n_, s_, (30, 22, 70), SOCK, PM, 446, 1130)

    floors.lay(w, "lattice", FY - 6, "and that is the floor and there is not one down there either", DOCTORS, BOARD)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the doctor who does sums and that is the other one", "and that is the machine and it is not saying", "and that is the sum and nobody had ever done it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sock": eye([-60, 160, -1950], [0, 40, 0], 92),
    "doctors": eye([-60, -380, -1850], [-60, -600, -760], 48),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Tracery", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Peacock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Paradisaea", "Space", 4), ("Aphrodita", "Time", 4), ("Pteridophora", "Charge", 4), ("Buceros", "Mass", 4), ("Spoonbill", "Space", 3))]
HIVES = []
