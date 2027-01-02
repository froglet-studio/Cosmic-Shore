"""Twelve? Now? But I have only got... all right. Sit down.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "therewasonlyacheeseandsomechipsandthereweretwelve"
SEED = 4249
NAME = "The Cook Had Gone Home and They Were Very Hungry Indeed"
DESCRIPTION = "It was the very end of the night, and he was putting the chairs on the tables. And the door opened. And there were twelve ladies, and they had been shopping, and they had come over the bridge, from the other country, and they had all got hats on and they all wanted their dinner. And he said, yes, of course. And he went into the kitchen and there was nobody. And the cook had gone. And there was a cupboard. And in the cupboard there was a cheese, and there were some old tortillas, and there was a jar of the little hot green ones. And his name was Ignacio, and when you are called Ignacio, everybody calls you Nacho. And he was not a cook. And he cut, and he cut, and he put it in, and he burned his thumb. And he came out with it up on one hand like it was a king's. And it was a mountain and it was dripping. And it went quiet. And then somebody said, oh. And somebody said, is there any more. And she said, what is it called. And he looked at the ceiling. And he said, they are Nacho's special. And there is one that has got all the cheese on, and there are twelve ladies, and they have all seen it. And they are all being very polite. And the bridge is still there. And now they have them at the football. And nobody ever says thank you, Nacho."
SUBJECT = "Nachos, Ignacio Anaya 1943, Piedras Negras, twelve hungry ladies from over the border, cheese and jalapenos"
ORIGIN = {
    "maker": "a cupboard with one cheese in it",
    "today": "is there any more",
    "needs": "somebody to say thank you, Nacho",
}
CHIPS, LADIES, NIGHT = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, disc, hd, spin = on(w, "ball", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the mountain, those are the chips, and the core is where the cheese is hottest
    FY = -800; PC = "that is the mountain and it is all chips"
    def chip(q, n_, al, s, C, part):
        t_ = np.cross(n_, al); [fill(w, q + al * (j_ - 1) * s * 0.36 + t_ * (i - (2 - j_) / 2) * s * 0.36, n_, al, (s * 0.34, 15, s * 0.34), C, part, 446, 1130) for j_ in range(3) for i in range(3 - j_)]
    for g in range(170):
        a = g * W.GOLDEN; t = (g + 0.5) / 170; y = -640 + 700 * t; r = 760 * (1 - 0.32 * t); q = P(math.cos(a) * r, y, math.sin(a) * r)
        if math.sin(a) < -0.35 and y > -430: continue
        o = P(math.cos(a), 0, math.sin(a)); n_ = W.unit(o * 0.8 + UP * 0.75 + P(math.sin(g * 1.7), 0, math.cos(g * 2.1)) * 0.45); al = W.unit(np.cross(n_, P(math.sin(g), 0.5, math.cos(g * 1.3)))); chip(q, n_, al, 150, W.BLUE if g % 9 == 0 else CHIPS, PC)
    # that is the cheese and it is dripping
    PM = "and that is the cheese and it is coming down"
    for g in range(26):
        a = math.tau * g / 26; o = P(math.cos(a), 0, math.sin(a)); L = 3 + (g * 5) % 6
        if math.sin(a) < -0.45: L = min(L, 2)
        [fill(w, o * r + UP * y, W.unit(o + UP * k), W.unit(-UP + o * 0.4 * k), (112 - 6 * m, 20, 62), CHIPS if (g + m) % 7 == 0 else LADIES, PM, 446, 1130) for m in range(L + 4) for (r, y, k) in [((150 + 125 * m, 545 - 14 * m * m, 2.0) if m < 4 else (560 + 12 * (m - 4), 400 - 62 * (m - 4), 0.2))]]; m = L + 4; ball(o * 610 + UP * (400 - 62 * L - 10), P(40, 46, 40), LADIES, PM, 26, 13, None, None)
    disc(P(0, 560, 0), UP, 140, LADIES, PM, 52, 18); [ball(P(math.cos(g * 2.4) * (60 + 40 * (g % 3)), 610, math.sin(g * 2.4) * (60 + 40 * (g % 3))), P(38, 28, 38), NIGHT, "and those are the little hot green ones", 24, 12, None, None) for g in range(6)]
    # that is the plate and that is the table, and those are the twelve ladies, they have all got hats on and they are being polite
    disc(P(0, -670, 0), UP, 860, NIGHT, "that is the plate", 70, 18, lambda t: W.BLUE if t > 0.93 else NIGHT)
    PL = "those are the ladies and there are twelve"
    for g in range(12):
        a = math.radians(-66 + 312 * g / 11 + 0) if True else 0; a = math.radians(-90 + 26 + 308 * g / 11); o = P(math.cos(a), 0, math.sin(a)); c = o * 905 + UP * (FY + 130); f = -o; s_ = np.cross(UP, f); h = c + UP * 218; C = (LADIES, NIGHT)[g % 2]
        spin(c, [(0, 74), (90, 60), (150, 52), (172, 26)], PL, lambda m, a_, i: W.BLUE if i % 5 == 0 else C, 34, 12); hd(h, 42, W.unit(f - Z * 0.4), W.BLUE, CHIPS, PL); spin(h + UP * 28, [(0, 90), (3, 42), (44, 38), (46, 6)], "and those are the hats", lambda m, a_, i: W.BLUE if m == 1 and i % 3 == 0 else (NIGHT, LADIES)[g % 2], 32, 12); [fill(w, h + UP * (70 + 24 * m) + s_ * (24 + 8 * m), f, UP, (18 - 5 * m, 12, 24), CHIPS, "and those are the hats", 446, 1130) for m in range(3)]
        tube(w, [c + s_ * 50 + UP * 130, c + s_ * 66 + f * 60 + UP * 110, c + s_ * 40 + f * 120 + UP * 130], [15, 14, 12], C, PL, 6, 30, th=11)
    # that is Nacho and he has got it up on one hand
    PN = "that is Nacho and he burned his thumb"; c = P(0, FY + 10, -770); f = W.unit(P(0.1, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, NIGHT, 1.7, ((0.4, 1.7), (0.5, 0.2)), 0.2, part=PN); hd(c + UP * 333, 48, f, W.BLUE, CHIPS, PN); [fill(w, c + f * 50 + UP * (110 + 40 * m), f, UP, (74 - 8 * m, 13, 37), W.BLUE, "and that is his apron", 446, 1130) for m in range(4)]
    q = c - s_ * 84 + f * 64 + UP * 392; disc(q, UP, 96, W.BLUE, "and those are Nacho's special", 38, 14); [chip(q + P(math.cos(b) * 40, 42 + 30 * (k % 2), math.sin(b) * 40), W.unit(P(math.cos(b), 0.3, math.sin(b))), UP, 78, CHIPS if k % 2 else LADIES, "and those are Nacho's special") for k in range(6) for b in [math.tau * k / 6]]
    # those are the chairs upside down on the tables, and that is the bridge
    PB = "that is the bridge and it is another country over there"
    for i in range(19): x = (i - 9) * 88; y = 150 + 300 * (1 - (x / 800) ** 2); z = math.sqrt(max(0, 1020 ** 2 - x * x - y * y)); [fill(w, P(x, y, z), UP, X, (110, 26, 84), W.BLUE if i % 3 == 0 else NIGHT, PB, 446, 1130)]; [fill(w, P(x, y - 60 - 56 * m, z), Z, UP, (26, 26, 52), NIGHT, PB, 446, 1130) for m in range(int((y + 200) / 56)) if i % 3 == 0]
    PH = "and those are the chairs and he had just put them up"
    for (x, z) in ((-700, -420), (700, -420), (-640, 560), (640, 560)):
        c = P(x, FY + 20, z); [fill(w, c + UP * (30 + 50 * m), X, UP, (30, 30, 47), NIGHT, PH, 446, 1130) for m in range(2)]

    floors.lay(w, "rays", FY - 6, "and that is the floor and he had mopped it", CHIPS, LADIES)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is Nacho and he burned his thumb", "and that is his apron", "and those are Nacho's special", "those are the ladies and there are twelve", "and those are the hats")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "mountain": eye([-60, 160, -1950], [0, 0, 0], 92),
    "nacho": eye([-20, -330, -1850], [0, -540, -770], 48),
    "side": eye([1300, 750, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Campfires", "membrane": "Gaslights", "cytoplasm": ("Pip", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Artichoke", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Panda", "Mass", 2), ("Macrotermes", "Time", 4), ("Koala", "Space", 2), ("Porcupine", "Charge", 2), ("Goose", "Mass", 3))]
HIVES = []
