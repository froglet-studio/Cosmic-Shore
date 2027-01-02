"""Get OFF. Mum! It has got my leg! It is freezing!
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theshowercurtainalwayscomesinandgetsyou"
SEED = 4307
NAME = "He Got a Prize and He Still Had to Hold It With One Foot"
DESCRIPTION = "You are in the shower and you have not done anything. And it is lovely and hot. And then it comes. It is the curtain. And it is cold and it is wet and it has got a fish on it, and it comes in and it puts its arm round you. And you push it out. And it goes out. And it is only waiting. And why does it do it? And everybody had a go. And one said, it is the hot air, it goes up. But it does it when it is cold as well! And one said, it is because the water is quick. And there was a man and he had a computer. And he drew a bath in it, and he drew a curtain in it, and he cut it all up into fifty thousand little boxes, and he let the water go. And it thought about it for two weeks. And he looked. And there was a storm in there! It was a tiny one, it was lying down on its side, and it was going round and round, just like the big ones that knock down a town. And there is a hole in the middle of a storm, and it sucks. And it was sucking the curtain! And so it is not the curtain's fault. It is being pulled. And they gave him a prize. And he went home and had a shower and it got him."
SUBJECT = "2001 Ig Nobel prize, why the shower curtain billows inwards, horizontal vortex in the spray"
ORIGIN = {
    "maker": "somebody who has got soap in their eyes",
    "today": "it is COLD",
    "needs": "where is the towel",
}
BATH, CURTAIN, TAP = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, hd, spin = on(w, "ball", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the curtain and it has come in and it has got you, and the core is the little storm
    FY = -800; PC = "that is the curtain and it has come in to get you"
    for i in range(46):
        a = math.radians(-62 + 304 * i / 45); fold = 34 * math.sin(i * 1.9)
        for j_ in range(13):
            y = 760 - 104 * j_; grab = 190 * math.exp(-((y + 60) / 300) ** 2) * max(0, math.sin(a - math.radians(20))) ** 2; R = 800 + fold - grab; R = min(R, math.sqrt(max(1, 1085 ** 2 - y * y))); q = P(math.cos(a) * R, y, math.sin(a) * R)
            fish = (i % 9 in (3, 4, 5) and j_ % 4 == 1) or (i % 9 == 6 and j_ % 4 in (0, 2)); fill(w, q, W.unit(P(math.cos(a + 0.5 * math.cos(i * 1.9)), 0.12 * math.sin(y / 200), math.sin(a + 0.5 * math.cos(i * 1.9)))), UP, (math.radians(304 / 45) * R * 0.88, 13, 98), W.BLUE if fish else CURTAIN, PC, 446, 1130)
    PR = "and that is the rail and it goes round"; [fill(w, P(math.cos(a) * 640, 878, math.sin(a) * 640), UP, P(-math.sin(a), 0, math.cos(a)), (30, 30, 640 * math.tau / 56 * 0.9), W.BLUE if i % 4 == 0 else TAP, PR, 446, 1130) for i in range(56) for a in [math.tau * i / 56]]
    # that is the storm, it is lying down on its side, and it is sucking
    PS = "that is the storm and it is only a little one"
    for g in range(4):
        for i in range(20): t = i / 19; a = math.tau * g / 4 + 3.4 * t; r = 478 + 190 * t; q = P((t - 0.2) * 190 * (1 if g % 2 else -1), math.cos(a) * r, math.sin(a) * r); T = P(0, -math.sin(a), math.cos(a)); fill(w, q, W.unit(P(0, math.cos(a), math.sin(a)) + X * 0.5), W.unit(T + P(0, math.cos(a), math.sin(a)) * 0.15), (88 * (1 - 0.6 * t), 14, 3.4 / 19 * r * 0.9), W.BLUE if i % 5 == 0 else BATH, PS, 446, 1130) if q[1] > -560 else None
    # that is the shower and it is ever so quick
    PT_ = "that is the shower and it is lovely and hot"; tube(w, [P(-330, 1010, -160), P(-300, 960, -330), P(-160, 900, -430), P(-60, 800, -430)], [34, 34, 34, 34], TAP, PT_, 7, 46); spin(P(-60, 700, -430), [(0, 160), (30, 150), (90, 50)], PT_, lambda m, a, i: W.BLUE if m == 0 and i % 3 == 0 else TAP, 44, 14)
    for g in range(26): b = g * 2.399; r = 150 * math.sqrt((g + 0.5) / 26); [fill(w, P(-60 + math.cos(b) * r * (1 + 0.36 * m), 640 - 118 * m - 30 * (g % 3), -440 + math.sin(b) * r * (0.7 + 0.2 * m) - 26 * m), Z, W.unit(P(math.cos(b) * r * 0.36, -118, 0)), (15, 13, 74), W.BLUE if (g + m) % 3 == 0 else BATH, "and that is the water", 446, 1130) for m in range(3)]
    # that is the bath, and that is you, and there is a duck
    PB = "that is the bath and you can not get out"
    for i in range(38):
        a = math.tau * i / 38; o = P(math.cos(a) * 700, 0, math.sin(a) * 560 - 90); [fill(w, P(math.cos(a) * (700 - 46 * (2 - j_)), FY + 70 + 78 * j_, math.sin(a) * (560 - 46 * (2 - j_)) - 90), W.unit(P(math.cos(a), -0.45, math.sin(a))), W.unit(P(-math.sin(a) * 700, 0, math.cos(a) * 560)), (72, 15, 98), W.BLUE if (i + j_) % 9 == 0 else BATH, PB, 446, 1130) for j_ in range(3)]; fill(w, o + UP * (FY + 290), UP, W.unit(P(-math.sin(a) * 700, 0, math.cos(a) * 560)), (64, 28, 98), TAP if i % 4 else W.BLUE, "and that is the edge of it", 446, 1130)
    PY = "that is you and you have not done anything"; c = P(-150, FY + 90, -570); f = W.unit(P(0.3, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, TAP, 2.0, ((2.6, 0.5), (1.6, 0.6)), 0.0, part=PY); hd(c + UP * 392, 58, f, W.BLUE, BATH, PY, 0.5); [ball(c + UP * (446 + 20 * (g % 2)) + s_ * (g - 1.5) * 30, P(26, 24, 26), W.BLUE, "and that is the soap", 18, 11, None, None) for g in range(4)]
    PD = "and that is the duck and it is all right"; c = P(260, FY + 170, -590); f = W.unit(P(-0.6, 0, -0.8)); ball(c, P(84, 56, 76), TAP, PD, 32, 13, lambda v: W.BLUE if v[1] < -0.5 else TAP, None); h = c + UP * 92 + f * 40; ball(h, P(46, 46, 46), TAP, PD, 26, 12, None, None); fill(w, h + f * 58, UP, f, (40, 16, 42), CURTAIN, PD, 446, 1130); [fill(w, h + f * 34 + np.cross(UP, f) * e * 24 + UP * 16, f, UP, (13, 13, 17), CURTAIN, PD, 446, 1130) for e in (-1, 1)]

    floors.lay(w, "harlequin", FY - 6, "and that is the wet bit", BATH, TAP)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is you and you have not done anything", "and that is the soap", "and that is the duck and it is all right", "that is the shower and it is lovely and hot", "and that is the water", "that is the storm and it is only a little one")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "curtain": eye([-60, 160, -1950], [0, 40, 0], 98),
    "you": eye([0, -230, -1850], [0, -500, -560], 56),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Fishbones", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "DevilsClaw", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Elasmotherium", "Mass", 2), ("Egret", "Charge", 4), ("Macrochelys", "Space", 4), ("Clawfish", "Time", 4), ("Caddis", "Charge", 4))]
HIVES = []
