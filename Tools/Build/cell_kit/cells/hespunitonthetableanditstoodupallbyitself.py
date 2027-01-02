"""Is it cooked? You can tell and you do not have to open it.
"""
import math

import numpy as np

from figures import fill, man, on, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hespunitonthetableanditstoodupallbyitself"
SEED = 4313
NAME = "The Raw One Went Round Twice and Lay Down"
DESCRIPTION = "And there were two eggs in the fridge and one was boiled and one was not, and Mum could not remember. And it is a very bad thing to get wrong. And Uncle said, spin them. And so I spun one and it went round like a fat man and it lay down. And that one is raw, because the inside does not want to go. And then I spun the other one and I did it with two hands. And it went very fast and it hummed. And then it got up! It stood right up on its end, all on its own, with its bottom off the table, and it looked at us. And nobody touched it. And Uncle said that two professors did a sum about it and it was in a proper magazine, and it took them till page nine, and it is because of the rubbing. And one of them did it on the train with a spoon. And ours went round and round and everybody stopped talking. And then it got tired and it fell on its side and it rolled off. And that one was boiled. And we had it."
SUBJECT = "Spinning a hard boiled egg makes it rise on end, a gyroscope with friction"
ORIGIN = {
    "maker": "Uncle, with a sum that went on till page nine",
    "today": "breakfast",
    "needs": "two eggs and one of them boiled",
}
SHELL, CLOTH, SPOON = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    rod, disc, rows, hd, spin = on(w, "rod", "disc", "rows", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the egg and it has stood up, and the core is the yolk
    FY = -800; PE = "that is the egg and it has stood up all by itself"
    def shell(t): return 640 * math.sin(math.pi * t) ** 0.8 * (1.12 - 0.3 * t)
    N = 23
    for ri in range(1, N):
        t = ri / N; y = -700 + 1580 * t; r = shell(t); k = max(5, round(math.tau * r / 82)); t2 = (ri + 0.5) / N; sl = W.unit(np.array([shell(min(1, t2)) - shell(t2 - 1 / N), 1580 / N, 0]))
        for i in range(k):
            a = math.tau * (i + 0.5 * (ri % 2)) / k + ri * 0.05; o = P(math.cos(a), 0, math.sin(a)); q = o * r + UP * y
            if o[2] < -0.42 and abs(y - 40) < 560 + 40 * math.sin(a * 11): continue
            if np.linalg.norm(q) < 472: continue
            fill(w, q, W.unit(o * sl[1] - UP * sl[0]), W.unit(o * sl[0] + UP * sl[1]), (74, 15, 68), W.BLUE if (i + ri * 3) % 8 == 0 else SHELL, PE, 446, 1130)
    # those are the lines that you get when a thing goes round so fast that it hums
    PH = "and that is the humming"
    for m, (y, r) in enumerate(((-620, 660), (-300, 900), (60, 940), (420, 860))):
        for i in range(26):
            a = math.tau * i / 26 + m * 0.7
            if i % 13 > 7 or math.sin(a) < -0.4: continue
            fill(w, P(math.cos(a) * r, y + 40 * math.sin(a), math.sin(a) * r), P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (30, 18, r * math.tau / 26 * 0.86), SPOON if i % 4 else W.BLUE, PH, 446, 1130)
    # that is the raw one and it lay down
    PR = "and that is the raw one and it is lying down"; rows(P(-640, -640, -420), P(196, 138, 138), 50, 13, PR, lambda q, r, i: W.BLUE if (r * 2 + i) % 7 == 0 else CLOTH, lambda q: True, W.unit(P(1, 0, -0.3)), P(0, 1, 0))
    PP = "that is the spoon and it is ready"; c = P(690, -400, -330); rod(c + P(-20, -330, 0), c + P(40, 260, 0), 32, SPOON, PP, 56, 4); [fill(w, c + P(48, 380, 0) + P(math.cos(b) * r, math.sin(b) * r * 1.4, 20 - r * 0.3), P(0, 0, -1), UP, (38, 14, 50), SPOON, PP, 446, 1130) for r, k in ((0, 1), (46, 6), (88, 11)) for i in range(k) for b in [math.tau * i / max(1, k)]]
    # that is me and that is Uncle and that is Mum with the toast
    PM = "that is me and I did it with two hands"; c = P(-150, FY + 14, -780); f = W.unit(P(0.3, 0.1, -0.9)); man(w, c, UP, f, CLOTH, 1.55, ((0.7, 1.3), (0.7, 1.3)), 0.0, part=PM); hd(c + UP * 306, 55, f, W.BLUE, SPOON, PM, 0.9)
    PU = "that is Uncle and he has got the magazine"; c = P(150, FY + 14, -770); f = W.unit(P(-0.3, 0, -0.95)); s_ = np.cross(UP, f); man(w, c, UP, f, SPOON, 2.0, ((0.9, 0.7), (0.9, 0.7)), 0.0, part=PU); hd(c + UP * 392, 54, W.unit(f - UP * 0.2), W.BLUE, CLOTH, PU); [fill(w, c + UP * 262 + f * 146 + s_ * e * 46, W.unit(f - s_ * e * 0.4 + UP * 0.3), UP, (84, 14, 104), W.BLUE if e > 0 else CLOTH, "and it is on page nine", 446, 1130) for e in (-1, 1)]
    PA = "that is Mum with the toast"; c = P(460, FY + 14, -650); f = W.unit(P(-0.8, 0, -0.6)); spin(c, [(0, 134), (170, 82), (290, 64), (324, 34)], PA, lambda m, a, i: W.BLUE if i % 5 == 0 else CLOTH, 38, 12); hd(c + UP * 382, 52, f, W.BLUE, SPOON, PA); q = c + UP * 230 + f * 150; disc(q, UP, 84, W.BLUE, "and that is the toast", 40, 12); [fill(w, q + UP * 40 + f * (m - 1) * 34, f, UP, (66, 17, 56), SPOON, "and that is the toast", 446, 1130) for m in range(3)]

    floors.lay(w, "plait", FY - 6, "and that is the table cloth and it has got egg on", CLOTH, SPOON)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and it is on page nine", "and that is the toast", "that is me and I did it with two hands", "that is Uncle and he has got the magazine", "that is the spoon and it is ready")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "egg": eye([-60, 160, -1950], [0, 40, 0], 98),
    "uncle": eye([0, -330, -1850], [20, -540, -760], 54),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Meander", "membrane": "Cartwheels", "cytoplasm": ("Grain", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cockroach", "Time", 3), ("Greyhound", "Time", 4), ("Micromys", "Mass", 4), ("Myrmecobius", "Charge", 4), ("Hylobates", "Space", 4))]
HIVES = []
