"""He has got a little hat on. Do not laugh at his hat.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyputamagnetonhisheadandhewentthewrongway"
SEED = 4265
NAME = "It Was a Cloudy Day and He Had Always Come Home Before"
DESCRIPTION = "A pigeon always knows where home is. And you can put him in a basket, and you can put a cloth on, and you can drive him for a hundred miles and go round a roundabout three times. And you let him go. And he goes round once, and he goes home, and he is there before you are. And how does he do it. And it is the sun, somebody said, he has got a clock in him. But he does it when it is cloudy. And so there was a man and he had an idea, and he got some glue. And on half of the pigeons he put a little bar of brass. And on half of them he put a little magnet. And they looked the same. And they all looked like they were going to a wedding. And it was a sunny day, and they all went home. And then it was a cloudy day. And the brass ones went home. And the magnet ones went off to the left. And there was one, and he went past a church, and he went past the same church. And he went to the sea. And he sat on a chimney, and there was a gull, and he did not like to ask. And there is a whole other map and we can not see it, and it goes all round the world like the lines on a melon, and he has got a needle in his head somewhere, and nobody has found it yet. And the lady in the loft counted them in. And there was one short. And then it was the evening, and the sun came out, just at the end, under the cloud. And there was a little tapping."
SUBJECT = "Homing pigeons with magnets on their heads, William Keeton 1971, cloudy day, magnetic sense, brass bar control"
ORIGIN = {
    "maker": "a man with some glue and an idea",
    "today": "he has always come home before",
    "needs": "somebody to count them in",
}
LINES, HATS, PIGEON = W.TEAMS


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # those are the lines, they go all round the world, and the core is the world
    FY = -800; PL = "those are the lines and we can not see them"; tilt = W.unit(P(0.22, 1, 0.05)); sx = W.unit(np.cross(tilt, Z)); sz = np.cross(sx, tilt)
    for g in range(18):
        a = math.tau * g / 18; o = sx * math.cos(a) + sz * math.sin(a)
        for L, C in ((760, LINES), (1010, HATS)):
            if o[2] < -0.6 and L == 760: continue
            if g % 2 and L == 1010: continue
            pts = []
            for i in range(60):
                th = math.radians(6 + 168 * i / 59); r = L * math.sin(th) ** 2; q = o * r * math.sin(th) + tilt * r * math.cos(th)
                pts.append(q)
            acc = 0
            for i in range(59):
                d = pts[i + 1] - pts[i]; ln = np.linalg.norm(d); q = (pts[i] + pts[i + 1]) / 2
                if np.linalg.norm(q) < 470 or q[1] < -760: continue
                acc += 1; fill(w, q, W.unit(np.cross(d, np.cross(o, d))), W.unit(d), (34 if L == 760 else 24, 15, ln * 0.93), W.BLUE if acc % 6 == 3 else C, PL, 446, 1130)
    for e in (-1, 1): rod(tilt * e * 480, tilt * e * (900 if e > 0 else 740), 30, HATS, "and that is where the needle points", 46, 3); [fill(w, tilt * (900 - 30 * m) + sx * z * (18 + 26 * m), sz, W.unit(tilt * -1 + sx * z * 0.8), (28, 24, 46), HATS, "and that is where the needle points", 446, 1130) for z in (-1, 1) for m in range(3) if e > 0]
    # those are the pigeons and they have all got a little hat on
    def pigeon(c, f, k, part, hat, up=0.6, C=PIGEON):
        s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_); ball(c, P(1, 1, 1) * 78 * k * P(1, 0.85, 1), C, part, max(22, 36 * k), 13, lambda v: W.BLUE if v @ f > 0.8 else C, None); ball(c - f * 66 * k, P(1, 1, 1) * 52 * k, C, part, max(20, 32 * k), 12, None, None); tube(w, [c + f * 46 * k + u_ * 40 * k, c + f * 82 * k + u_ * 86 * k, c + f * 100 * k + u_ * 120 * k], [40 * k, 34 * k, 30 * k], LINES, part, 8, 34); h = c + f * 112 * k + u_ * 148 * k; ball(h, P(1, 1, 1) * max(26, 42 * k), C, part, max(18, 26 * k), 12, None, None)
        fill(w, h + f * 58 * k - u_ * 6 * k, u_, f, (20 * k, 18 * k, 40 * k), W.BLUE, part, 446, 1130)
        for e in (-1, 1):
            ball(h + s_ * e * 38 * k + f * 16 * k + u_ * 8 * k, P(1, 1, 1) * max(12, 13 * k), W.BLUE, part, 12, 11, None, None)
            for m in range(5): [fill(w, c + s_ * e * (66 + 58 * m) * k + u_ * (34 + up * 52 * m) * k + f * (20 - 14 * m + z * 38 * (1 - 0.12 * m)) * k, W.unit(u_ - s_ * e * up), W.unit(s_ * e + u_ * up), (40 * k * (1 - 0.1 * m), 12, 58 * k), W.BLUE if m == 4 or (m == 2 and z == 0) else C, part, 446, 1130) for z in (-1, 0, 1)]
        for z in (-1, 0, 1): fill(w, c - f * 150 * k + s_ * z * 34 * k, u_, W.unit(-f + s_ * z * 0.3), (32 * k, 12, 80 * k), W.BLUE if z else C, part, 446, 1130)
        q = h + u_ * (44 * k); [fill(w, q + s_ * z * 22 * k + u_ * 8 * k, f, s_, (24 * k, 24 * k, 21 * k), hat if z else W.BLUE, "and that is his little hat", 446, 1130) for z in (-1, 0, 1)]; spin(q + u_ * 14 * k, [(0, 40 * k), (3, 26 * k), (36 * k, 22 * k), (38 * k, 6)], "and that is his little hat", lambda m, a, i: hat, max(18, 24 * k), 11)
    pigeon(P(-390, 330, -560), W.unit(P(-0.9, 0.1, -0.45)), 1.35, "that is the one who went to the left", HATS); pigeon(P(610, 300, -330), W.unit(P(0.6, 0.15, 0.7)), 1.0, "that is one who is going home", LINES); pigeon(P(-600, 640, 260), W.unit(P(0.8, 0.2, 0.5)), 0.9, "that is one who is going home", LINES); pigeon(P(330, 720, 420), W.unit(P(0.8, 0.0, 0.6)), 0.85, "that is one who is going home", LINES)
    # that is the man with the glue, that is the lady and she counts them in, and that is the loft
    PM = "that is the man with the glue"; c = P(-170, FY + 10, -780); f = W.unit(P(0.4, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, HATS, 1.8, ((0.8, 0.5), (0.8, 0.5)), 0.0, part=PM); hd(c + UP * 353, 51, W.unit(f - UP * 0.4), W.BLUE, PIGEON, PM); pigeon(c + f * 150 + UP * 250, W.unit(P(1, 0, -0.5)), 0.6, "and that is one and he is having his done", HATS, -0.5)
    PG = "that is the lady and there is one short"; c = P(250, FY + 10, -760); f = W.unit(P(-0.3, 0, -1)); s_ = np.cross(UP, f); spin(c, [(0, 145), (180, 82), (300, 66), (335, 34)], PG, lambda m, a, i: W.BLUE if i % 5 == 0 else LINES, 38, 12); hd(c + UP * 395, 54, W.unit(f + UP * 0.5), W.BLUE, PIGEON, PG, 1.0); tube(w, [c - s_ * 66 + UP * 290, c - s_ * 130 + f * 50 + UP * 350, c - s_ * 150 + f * 60 + UP * 440], [21, 19, 16], LINES, PG, 7, 34)
    PO = "and that is the loft and that is home"
    for g in range(3):
        a = math.radians((36, 90, 144)[g]); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0])
        for j_ in range(6):
            for i in range(6): fill(w, o * 880 + s_ * (i - 2.5) * 62 + UP * (FY + 34 + 58 * j_), o, UP, (58, 18, 54), W.BLUE if j_ in (2, 4) and i % 2 else (PIGEON, LINES, PIGEON)[g], PO, 446, 1130)
        [fill(w, o * 880 + s_ * z * (32 + 56 * m) + UP * (FY + 34 + 58 * 6 + 70 - 36 * m), W.unit(UP + s_ * z * 0.7), W.unit(s_ * z - UP * 0.7), (100, 18, 64), HATS, PO, 446, 1130) for z in (-1, 1) for m in range(4)]
    for g in range(9): a = math.radians(-30 + 30 * g); c = P(math.cos(a) * 820, FY + 60, math.sin(a) * 800); [fill(w, c + P(x * 44, 26 * j_, z * 44), P(x, 0, z), UP, (84 if False else 60, 12, 24), HATS if j_ % 2 else W.BLUE, "and those are the baskets", 446, 1130) for j_ in range(3) for (x, z) in ((1, 0), (-1, 0), (0, 1), (0, -1))]; ball(c + UP * 84, P(34, 30, 34), PIGEON, "and those are the baskets", 20, 11, None, None)

    floors.lay(w, "plots", FY - 6, "and that is a hundred miles away", LINES, PIGEON)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the one who went to the left", "and that is his little hat", "that is the man with the glue", "and that is one and he is having his done", "that is the lady and there is one short")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "lines": eye([-60, 160, -1950], [0, 40, 0], 92),
    "hat": eye([-500, 420, -1900], [-420, 360, -560], 44),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Meander", "membrane": "Compasses", "cytoplasm": ("Feather", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Hoodia", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.32},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Watusi", "Space", 2), ("Zebra", "Charge", 2), ("Deathstalker", "Mass", 4), ("Cobra", "Charge", 2), ("AntLion", "Time", 4))]
HIVES = []
