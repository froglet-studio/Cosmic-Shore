"""Granny! My ears have come off! Oh. No. They are there.
"""
import math

import numpy as np

from figures import fill, man, on, sit, UP, X, Z
import land
import room
import things as T
import world as W

KEY = "hisearswentbluesohisgrannysewedsomefuronawire"
SEED = 4252
NAME = "They Went Three Colours and Granny Got the Sewing Box"
DESCRIPTION = "He had got new skates and he had got very big ears. And it was so cold that the pond had gone hard, and he went round it one time, and his ears went red. And then they went blue. And then they went white, and that is the worst one. And he could not have a woolly hat because it was wool, and it made him itch. And he went home, and he was fifteen, and he said, Granny, I want my ears in something. And she was good, she did not laugh. And he bent a bit of wire over the top. And she got some beaver, and she got some velvet, and she sewed two little round beds. And he went back. And everybody laughed. And he had got two bears on his head. And they went round, and they went round, and one by one they went in, with their hands on their ears. And he stayed out. And he was all on his own on the whole pond, and there was a moon. And the next day there were four boys at Granny's door. And then there was a factory, and it was the whole town, and he made a hundred thousand and they went to the soldiers. And there is a day for him, and it is in December, and the policeman has got them on, and the dog has got them on, and the police car has got them on. And there is a parade, and nobody can hear the band."
SUBJECT = "Ear muffs, Chester Greenwood 1873, Farmington Maine, beaver fur sewn on wire by a grandmother, skating pond, earmuff parade"
ORIGIN = {
    "maker": "a boy with two cold ears, and his granny",
    "today": "I want my ears in something",
    "needs": "somebody to stop laughing",
}
FUR, POND, SKATERS = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, disc, hd, dog, spin = on(w, "ball", "disc", "hd", "dog", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # those are the ear muffs, and the core is his head and it is nice and warm
    FY = -800; PF = "those are the ear muffs and Granny sewed them"
    for e in (-1, 1):
        c = P(e * 690, -10, 60); R = P(150, 265, 265); ball(c, R, FUR, PF, 52, 15, lambda v: W.BLUE if v[0] * e < -0.72 else FUR, None)
        for q in W.fibonacci(150):
            if q[0] * e < -0.45: continue
            o = W.unit(q / R); fill(w, c + q * (R + 34), W.tangent_pair(o)[0], W.unit(o - UP * 0.35), (17, 13, 60), FUR if (int(q[1] * 40)) % 4 else SKATERS, "and that is the fur and it is beaver", 446, 1130)
    PW = "and that is the wire and he bent it himself"; n = 34
    for i in range(n): a = math.radians(8 + 164 * (i + 0.5) / n); o = P(math.cos(a), math.sin(a), 0); [fill(w, P(o[0] * 700, 40 + o[1] * 660, 60 + z), o, P(-o[1], o[0], 0), (24, 26, 63), W.BLUE if i % 6 == 0 else SKATERS, PW, 446, 1130) for z in (-26, 26)]
    # that is the pond and those are all the lines from the skates
    PP = "that is the pond and it has gone hard"
    for t in range(13):
        r = 40 + 62 * t; k = max(3, round(math.tau * r / 72))
        for i in range(k): a = math.tau * (i + 0.5 * (t % 2)) / k; fill(w, P(math.cos(a) * r, FY, math.sin(a) * r), UP, P(-math.sin(a), 0, math.cos(a)), (59, 15, math.tau * r / k * 0.95), W.BLUE if (i * 3 + t * 2) % 7 == 0 else POND, PP, 446, 1130)
    for g in range(4): cx, cz, R = ((-250, -350, 190), (260, -380, 170), (150, 330, 260), (-330, 280, 220))[g]; k = round(math.tau * R / 44); [fill(w, P(cx + math.cos(b) * R, FY + 22, cz + math.sin(b) * R * 0.8), UP, W.unit(P(-math.sin(b), 0, math.cos(b) * 0.8)), (12, 11, 38), SKATERS, "and those are the lines and he has done them all", 446, 1130) for m in range(k) for b in [math.tau * m / k]]
    # that is him with his ears on, and that is Granny with the sewing box
    PB = "that is him and he looks like he has got two bears on"; c = P(-170, FY + 10, -780); f = W.unit(P(0.15, 0, -1)); s_ = np.cross(UP, f); man(w, c, W.unit(UP - X * 0.12), f, SKATERS, 1.9, ((0.3, 0.9), (0.4, 0.9)), 0.9, part=PB); h = c + P(-44, 370, 0); hd(h, 54, f, W.BLUE, POND, PB)
    for e in (-1, 1): ball(h + s_ * e * 68, P(38, 42, 42), FUR, PB, 24, 14, None, None)
    [fill(w, h + (s_ * math.cos(b) + UP * math.sin(b)) * 74, s_ * math.cos(b) + UP * math.sin(b), f, (30, 13, 18), FUR, PB, 446, 1130) for m in range(6) for b in [math.radians(30 + 24 * m)]]
    PG = "that is Granny and she did not laugh"; c = P(150, FY + 10, -790); f = W.unit(P(-0.3, 0, -1)); s_ = np.cross(UP, f); q = c + UP * 96; [fill(w, c + s_ * x * 50 + UP * (24 + 48 * m) - f * 50, s_, UP, (20, 20, 45), POND, PG, 446, 1130) for x in (-1, 1) for m in range(4)]; sit(w, q, f, POND, 1.6, ((0.7, 0.4), (0.7, 0.4)), PG, False); h = q + UP * 200; hd(h, 52, W.unit(f - UP * 0.3), W.BLUE, SKATERS, PG); ball(h + UP * 62, P(32, 28, 32), SKATERS, PG, 22, 12, None, None); ball(q + f * 122 + UP * 126, P(46, 42, 42), FUR, "and that is the second one and she has nearly done it", 24, 13, None, None)
    PX = "and that is the sewing box"; c2 = P(330, FY + 16, -760); [fill(w, c2 + X * (i - 1) * 46 + UP * (24 + 44 * j_), Z, X, (41, 76, 43), W.BLUE if i == 1 and j_ else SKATERS, PX, 446, 1130) for i in range(3) for j_ in range(2)]; [spin(c2 + P(-40 + 40 * i, 94, 0), [(0, 15), (36, 15)], PX, lambda m, a, j_: (FUR, POND, SKATERS)[i], 17, 10) for i in range(3)]
    # those are the ones who laughed, they are going home with their hands on their ears
    PL = "those are the ones who laughed and they are going in"
    for g in range(11): a = math.radians(-30 + 24 * g); c = P(math.cos(a) * 810, FY + 14, math.sin(a) * 790); f = W.unit(P(math.sin(a), 0, -math.cos(a))); man(w, c, W.unit(UP + f * 0.2), f, (POND, SKATERS, FUR)[g % 3], 1.45, ((0.1, 0.95), (0.1, 0.95)), 0.7, part=PL); hd(c + W.unit(UP + f * 0.2) * 284, 41, f, W.BLUE, (SKATERS, FUR, POND)[g % 3], PL)
    # that is the policeman's car and it has got them on, and that is the dog, and that is the moon
    PC = "that is the police car and it has got them on"; c = P(560, FY + 40, -560); f = W.unit(P(-0.5, 0, -0.85)); s_ = np.cross(UP, f)
    for e in (-1, 1): [fill(w, c + s_ * e * 86 + f * (i - 2) * 58 + UP * (30 + 48 * j_), s_, f, (45, 16, 55), W.BLUE if j_ == 1 else POND, PC, 446, 1130) for i in range(5) for j_ in range(3) if j_ < 2 or i in (1, 2, 3)]; [disc(c + s_ * e * 104 + f * x + UP * 6, s_, 44, SKATERS, PC, 28, 16) for x in (-86, 90)]; ball(c + s_ * e * 112 + UP * 150, P(44, 52, 52), FUR, PC, 26, 14, None, None)
    [fill(w, c + f * (i - 2) * 58 + s_ * z * 42 + UP * (106 + (52 if i in (1, 2, 3) else 0)), UP, f, (80, 16, 55), POND, PC, 446, 1130) for i in range(5) for z in (-1, 1)]; [fill(w, c + f * 148 + s_ * z * 42 + UP * (30 + 48 * j_), f, UP, (80, 16, 45), SKATERS if j_ else POND, PC, 446, 1130) for z in (-1, 1) for j_ in range(2)]; [fill(w, c + (s_ * math.cos(b) + UP * math.sin(b)) * 118 + UP * 150, s_ * math.cos(b) + UP * math.sin(b), f, (26, 14, 40), FUR, PC, 446, 1130) for m in range(7) for b in [math.radians(24 + 22 * m)]]
    dog(P(-400, FY + 8, -690), W.unit(P(0.4, 0, -1)), POND, 1.2, FUR, "that is the dog and he has got them on as well"); [ball(P(-400, FY + 8 + 176 * 1.2, -690) + W.unit(P(0.4, 0, -1)) * 43 + np.cross(UP, W.unit(P(0.4, 0, -1))) * e * 62, P(32, 36, 32), FUR, "that is the dog and he has got them on as well", 22, 13, None, None) for e in (-1, 1)]
    ball(P(-480, 720, 330), P(130, 130, 130), W.BLUE, "and that is the moon", 46, 14, None, None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is him and he looks like he has got two bears on", "that is Granny and she did not laugh", "and that is the second one and she has nearly done it", "and that is the sewing box", "that is the dog and he has got them on as well")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "muffs": eye([-60, 160, -1950], [0, 40, 0], 92),
    "granny": eye([-20, -380, -1850], [0, -590, -780], 48),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Druse", "membrane": "Climbers", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PassionFlower", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Macaw", "Time", 3), ("Zebra", "Space", 2), ("Corythosaurus", "Charge", 2), ("Smilodon", "Mass", 2), ("FlyingFrog", "Time", 3))]
HIVES = []
