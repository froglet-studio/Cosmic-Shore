"""Who made the bread? It is lovely. WHAT did you do to it?
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hedidnotwashhishandsandhisdinnerwaslovely"
SEED = 4247
NAME = "He Went Back to Work and He Licked Everything There"
DESCRIPTION = "He had been at work all day and he was making things out of coal. And he was late, and so he did not wash his hands. And he sat down, and there was a bread roll, and he had a bite. And it was sweet. And he said to his wife, is this a cake. And she said, it is a roll. And he had a drink of water, and that was sweet, and he wiped his moustache and the napkin was sweet. And he looked at his thumb. And she said, do not, Constantin. And he licked it. And his eyes went very big. And he got up, and he did not have his pudding, and he had his napkin on, and he ran all the way back in the dark. And there were a hundred little dishes. And there were bottles, and there were pots, and some of them were brown. And he started at one end. And he licked all of them. And nobody should ever do that. And there was one that had boiled over, and it was at the back. And it was three hundred times. And one bag of it is a whole ship of sugar. And there were some sugar men and they looked up. And there was a president with a big moustache and he had some every day, and somebody said that it was bad for you. And he banged on the table, and he said, anybody who says that is an idiot. And there is a tiny pink packet, and it is by the teapot. And it is still a bit coal."
SUBJECT = "Saccharin, Constantin Fahlberg 1879, coal tar, unwashed hands, sweet bread roll, Theodore Roosevelt"
ORIGIN = {
    "maker": "a man who was making things out of coal",
    "today": "it is lovely",
    "needs": "soap",
}
SWEET, COAL, FACES = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, disc, hd, spin = on(w, "ball", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is his hand and he did not wash it, and the core is the bread roll
    FY = -800; PH = "that is his hand and he did not wash it"
    ball(P(0, -640, 150), P(330, 130, 260), COAL, PH, 60, 15, lambda v: W.BLUE if v[1] > 0.9 else COAL, None)
    for g, (a, L) in enumerate(((-0.2, 0.9), (32, 1.02), (62, 1.06), (92, 1.02), (122, 0.92))):
        b = math.radians(a); o = P(math.cos(b), 0, math.sin(b)); r = 560; pts = [o * 260 + UP * -640 + Z * 60, o * r + UP * -470, o * (r + 70) + UP * (-160), o * (r + 10) + UP * (150 * L), o * (r - 80) + UP * (430 * L)]
        tube(w, pts, [88, 88, 82, 74, 56], COAL, PH, 12, 52, lambda t, k: W.BLUE if round(t * 20) % 7 == 5 else COAL)
    t_ = P(-1, 0, -0.12); PT_ = "and that is his thumb and he is going to lick it"; tube(w, [P(-240, -650, 90), P(-540, -500, 0), P(-640, -200, -40), P(-660, 60, -50), P(-600, 270, -60)], [98, 100, 90, 86, 66], COAL, PT_, 12, 52, lambda t, k: SWEET if t > 0.72 else COAL)
    [fill(w, P(-610, 230 - 44 * m, -150 + 6 * m), W.unit(P(-0.1, 0.25, -1)), X, (62, 16, 41), W.BLUE, PT_, 446, 1130) for m in range(3)]
    # that is him, that is his moustache and that is the napkin, and that is his wife
    PM = "that is him and he has got his napkin on"; c = P(-230, FY + 10, -740); f = W.unit(P(0.2, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, FACES, 2.1, ((0.55, 1.3), (0.4, 0.1)), 0.0, part=PM); h = c + UP * 412; hd(h, 60, f, W.BLUE, COAL, PM)
    for e in (-1, 1): [fill(w, h + f * (64 - 6 * m) + s_ * e * (14 + 24 * m) - UP * (16 + 4 * m - 8 * m * m * 0.5), f, W.unit(s_ * e + UP * 0.35 * (m - 1)), (22 - 4 * m, 16, 28), COAL, "and that is his moustache", 446, 1130) for m in range(4)]
    [fill(w, c + f * 62 + s_ * (i - (2 - j_) / 2) * 44 + UP * (232 + 44 * j_), f, UP, (41, 14, 41), SWEET if (i + j_) % 2 else W.BLUE, "and that is the napkin", 446, 1130) for j_ in range(3) for i in range(j_ + 1) for e in (0,) if True]
    PW = "that is his wife and she said do not, Constantin"; c = P(110, FY + 10, -790); f = W.unit(P(-0.6, 0, -0.9)); s_ = np.cross(UP, f); spin(c, [(0, 145), (180, 80), (300, 64), (335, 34)], PW, lambda m, a, i: W.BLUE if i % 5 == 0 else SWEET, 38, 12); hd(c + UP * 395, 54, f, W.BLUE, COAL, PW); ball(c + UP * 462, P(34, 30, 34), COAL, PW, 24, 12, None, None); tube(w, [c - s_ * 64 + UP * 285, c - s_ * 110 + f * 60 + UP * 270, c - s_ * 100 + f * 130 + UP * 330], [21, 19, 16], SWEET, PW, 7, 34)
    # those are all the little dishes, a hundred, and he licked every one, and one of them has boiled over
    PD = "those are the dishes and he licked every one"
    for t in range(3):
        for g in range(17 - 2 * t):
            a = math.radians(-8 + 196 * g / (16 - 2 * t)); r = (870, 800, 700)[t]; y = (-560, 470, 720)[t]; o = P(math.cos(a), 0, math.sin(a)); c = o * r + UP * y
            fill(w, c - UP * 16, UP, P(-o[2], 0, o[0]), (124, 15, math.radians(196) * r / (16 - 2 * t) * 0.92), FACES, "and that is the shelf", 446, 1130); spin(c, [(0, 34), (36, 58), (44, 62)], PD, lambda m, a_, i: W.BLUE if m == 1 or i % 4 == 0 else (SWEET, FACES, COAL)[(g + t) % 3], 30, 11); disc(c + UP * 22, UP, 38, (COAL, SWEET)[g % 2], PD, 28, 11)
    c = P(560, FY + 30, -520); PB = "that is the one that boiled over and it was at the back"; spin(c, [(0, 60), (70, 122), (160, 130), (170, 146)], PB, lambda m, a, i: W.BLUE if m == 2 or i % 5 == 0 else FACES, 42, 14); [ball(c + P(math.cos(g * 2.4) * (40 + 80 * (g % 3) / 2), 176 + 26 * (g % 3), math.sin(g * 2.4) * (40 + 80 * (g % 3) / 2)), P(40, 38, 40), SWEET, "and those are the bubbles", 24, 12, None, None) for g in range(10)]; [fill(w, c + P(math.cos(b), 0, math.sin(b)) * 150 + UP * (140 - 42 * m), P(math.cos(b), 0, math.sin(b)), UP, (34, 15, 39), SWEET, "and those are the bubbles", 446, 1130) for g in range(6) for b in [math.radians(170 + 40 * g)] for m in range(1 + g % 4)]
    # that is the president and he banged on the table, those are the sugar men, and that is the pink packet
    PP = "that is the president and he said anybody who says that is an idiot"; c = P(420, FY + 10, -720); f = W.unit(P(-0.2, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, COAL, 1.8, ((0.8, 0.0), (0.7, 1.4)), 0.0, part=PP); h = c + UP * 352; hd(h, 52, f, W.BLUE, FACES, PP); [fill(w, h + f * 58 + s_ * e * (12 + 22 * m) - UP * (12 + 9 * m), f, W.unit(s_ * e - UP * 0.4), (24, 16, 25), FACES, PP, 446, 1130) for e in (-1, 1) for m in range(2)]; [disc(h + f * 66 + s_ * e * 22 + UP * 8, f, 13, SWEET, PP, 16, 11) for e in (-1, 1)]
    PS = "those are the sugar men and they looked up"
    for g in range(5): a = math.radians(48 + 21 * g); c = P(math.cos(a) * 760, FY + 10, math.sin(a) * 760); f = P(-math.cos(a), 0, -math.sin(a)); man(w, c, UP, f, SWEET, 1.4, ((0.9, 0.2), (0.9, 0.2)), 0.0, part=PS); hd(c + UP * 274, 40, W.unit(f + UP * 0.6), W.BLUE, FACES, PS); ball(c + f * 100 + UP * 130, P(56, 70, 50), W.BLUE, "and those are the bags of sugar", 34, 13, None, None)
    c = P(-20, FY + 20, -860); [fill(w, c + X * (i - 1) * 42 + UP * (24 + 36 * j_), Z, X, (34, 18, 40), W.BLUE if j_ == 1 else SWEET, "and that is the packet and it is still a bit coal", 446, 1130) for i in range(3) for j_ in range(3)]

    floors.lay(w, "rings", FY - 6, "and that is the kitchen floor", SWEET, FACES)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is him and he has got his napkin on", "and that is his moustache", "and that is the napkin", "that is his wife and she said do not, Constantin", "that is the president and he said anybody who says that is an idiot", "and that is the packet and it is still a bit coal")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hand": eye([-60, 160, -1950], [0, 0, 0], 92),
    "him": eye([-60, -340, -1850], [-70, -560, -760], 50),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Birdcages", "cytoplasm": ("Grain", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Charge", 4), ("Myrmecobius", "Time", 4), ("Latimeria", "Space", 4), ("Owl", "Space", 2), ("Delphinapterus", "Mass", 2))]
HIVES = []
