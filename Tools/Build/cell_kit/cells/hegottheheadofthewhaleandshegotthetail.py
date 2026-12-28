"""The front half is for him and the back half is for her.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hegottheheadofthewhaleandshegotthetail"
SEED = 4216
NAME = "It Was So She Had Something to Hold Her Tummy In"
DESCRIPTION = "There is a whale and it is on the beach, and it is as long as the church. And everybody has come to look at it. And a man puts his hand on it, and he says, mine. And a man in a wig says, oh no. Because there is a law, and it is seven hundred years old, and it says that if there is a whale it belongs to the king. And it says some more. And it says the king has the head, and the queen has the tail. And it says why. And it is because the queen needs the bones for her corset, to hold her in. And that is very nice of them. But the bones are in the head. And nobody has ever told them. And so there is the king, and he has got a head, and he does not know what to do with it, and it is looking at him. And there is the queen, and she has got a tail, and it is all floppy, and there is not one bone in it, and she has got it round her middle. And she says, are you sure. And the man in the wig says, it is the law. And there is a sturgeon as well, and he gets all of that. And a boy says, what about the middle. And they all look at the law. And it does not say."
SUBJECT = "Royal fish, Prerogativa Regis, king has the head of the whale and the queen the tail for her corsets"
ORIGIN = {
    "maker": "a law that is seven hundred years old",
    "today": "are you sure",
    "needs": "somebody for the middle",
}
WHALE, KING, QUEEN = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    hd, spin = on(w, "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the whale, that is his head and that is his tail, and the core is the middle and it does not say who gets it
    FY = -800; PW = "that is the head and it is for the king"; PR = "those are the bones and they are for nobody"; PT_ = "that is the tail and it is for the queen"
    spin(P(-560, -70, 0), [(0, 440), (120, 420), (240, 350), (350, 230), (420, 90)], PW, lambda m, a, i: W.BLUE if math.sin(a) < -0.45 and i % 3 else WHALE, 60, 15, ax=P(-1, 0.05, 0), sx=Z)
    for g in range(9):
        x = -430 + 104 * g; R = 560 - 5 * abs(g - 4) ** 2; n = max(20, round(math.tau * R / 62))
        for i in range(n):
            b = math.tau * (i + 0.5) / n; o = UP * math.cos(b) + Z * math.sin(b)
            if o[2] < -0.42 and abs(o[1]) < 0.72: continue
            fill(w, P(x, -40, 0) + o * R, o, UP * -math.sin(b) + Z * math.cos(b), (38, 24, math.tau * R / n * 0.9), W.BLUE if o[1] > -0.85 else WHALE, PR, 446, 1130)
    for g in range(16): fill(w, P(-430 + 56 * g, 556 - 1.2 * (g - 7.5) ** 2, 0), UP, X, (56, 40, 48), WHALE, "that is his back", 446, 1130)
    tube(w, [P(520, 60, 0), P(700, 200, 0), P(830, 380, 0), P(880, 520, 0)], [300, 190, 100, 56], WHALE, PT_, 15, 60, lambda t, k: WHALE, th=14)
    for e in (-1, 1):
        for i in range(8):
            for j_ in range(4):
                if j_ > 3.4 - 0.4 * i: continue
                q = P(860 + 10 * i - 18 * j_, 560 + 34 * j_ + 7 * i, e * (40 + 56 * i)) + X * -0.12 * i * j_ * 6; fill(w, q, W.unit(P(0.35, 1, 0)), Z, (50, 14, 52), W.BLUE if j_ == 3 or i == 7 else WHALE, PT_, 446, 1130)
    # that is his eye and he is looking at the king, and that is his mouth
    PE = "and that is his eye and it is looking at him"; c = P(-700, -90, -455); [fill(w, c + (X * math.cos(b) + UP * math.sin(b)) * 64, -Z, -X * math.sin(b) + UP * math.cos(b), (32, 16, 42), KING, PE, 446, 1130) for g in range(9) for b in [math.tau * g / 9]]; fill(w, c - Z * 6, -Z, UP, (74, 18, 74), QUEEN, PE, 446, 1130); tube(w, [P(-900, -210, -250), P(-790, -230, -400), P(-640, -200, -490), P(-560, -140, -510)], [15] * 4, QUEEN, PE, 6, 40, lambda t, k: QUEEN)
    # that is the king and he does not know what to do with it, that is the queen and it is all floppy
    def crown(h, C, part):
        spin(h, [(0, 50), (44, 56)], part, lambda m, a, i: C, 26, 13); [fill(w, h + (X * math.cos(b) + Z * math.sin(b)) * 58 + UP * 66, X * math.cos(b) + Z * math.sin(b), UP, (18, 12, 34), W.BLUE if g % 2 else C, part, 446, 1130) for g in range(8) for b in [math.tau * g / 8]]
    c = P(-480, FY + 10, -640); f = W.unit(P(-0.2, 0, -1)); PK = "that is the king and he has got a head"; spin(c, [(0, 165), (130, 110), (300, 70)], PK, lambda m, a, i: W.BLUE if m == 0 and i % 4 == 0 else KING, 40, 12); hd(c + UP * 372, 60, f, W.BLUE, KING, PK); crown(c + UP * 420, KING, PK); [fill(w, c + UP * 335 + f * (62 + 4 * g) + UP * -26 * g, f, UP, (66 - 14 * g, 12, 24), KING, PK, 446, 1130) for g in range(3)]
    c = P(430, FY + 10, -680); f = W.unit(P(0.1, 0, -1)); PQ = "that is the queen and she has got it round her middle"; spin(c, [(0, 200), (140, 120), (230, 66), (310, 72)], PQ, lambda m, a, i: W.BLUE if m == 0 and i % 5 == 0 else QUEEN, 40, 12); hd(c + UP * 380, 58, f, W.BLUE, QUEEN, PQ, 1.2); crown(c + UP * 428, KING, PQ)
    tube(w, [c + P(-250, 90, -40), c + P(-160, 180, -130), c + P(0, 215, -150), c + P(160, 215, -110), c + P(250, 300, -40)], [18, 34, 38, 34, 24], WHALE, PQ, 8, 40, lambda t, k: WHALE); [fill(w, c + P(262 + 22 * i, 330 + 26 * i, e * 26 * (i + 1) - 40), W.unit(P(0.7, -0.6, 0)), Z, (44, 13, 40), WHALE, PQ, 446, 1130) for i in range(3) for e in (-1, 1)]
    # that is the man in the wig and that is the law, that is the boy, and that is a sturgeon and he gets all of that
    c = P(-40, FY + 10, -790); f = P(0, 0, -1); PL = "that is the man in the wig and that is the law"; man(w, c, UP, f, WHALE, 1.5, ((0.9, 0.5), (0.9, 0.5)), 0.0, part=PL); hd(c + UP * 294, 42, f, KING, W.BLUE, PL, 1.4); [fill(w, c + f * 78 + UP * (230 - 31 * g) + f * 5 * (g % 2), f, UP, (92, 9, 28), W.BLUE if g % 2 else QUEEN, PL, 446, 1130) for g in range(8)]
    c = P(180, FY + 10, -780); man(w, c, UP, W.unit(P(-0.7, 0, -0.7)), KING, 0.95, ((0.2, 1.7), (0.1, 0.3)), 0.0, part="that is the boy and he said what about the middle"); hd(c + UP * 186, 31, W.unit(P(-0.5, 0.2, -0.8)), W.BLUE, QUEEN, "that is the boy and he said what about the middle")
    PS = "and that is a sturgeon"; tube(w, [P(-840, FY + 40, -300), P(-760, FY + 52, -390), P(-690, FY + 46, -470), P(-640, FY + 40, -520)], [10, 32, 28, 8], KING, PS, 7, 34, lambda t, k: W.BLUE if k == 0 else KING)

    for i in range(15):
        a = math.radians(12 + (168 - (12)) * i / max(1, 15 - 1)); c = P(math.cos(a) * 800, FY + 10, math.sin(a) * 800); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (KING, QUEEN)[i % len((KING, QUEEN))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.0, ((0.2, 0.3), (0.7, 1.9)), 0.15, part="those are all the people and they have come to look"); hd(c + UP * 1.0 * 196, 27 * 1.0, W.unit(f + UP * 0.3), W.BLUE, (KING, QUEEN)[(i + 1) % len((KING, QUEEN))], "those are all the people and they have come to look", i % 3 == 0)

    floors.lay(w, "ripples", FY - 6, "and that is the beach", QUEEN, KING)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is his eye and it is looking at him", "that is the king and he has got a head", "that is the queen and she has got it round her middle", "that is the man in the wig and that is the law", "that is the boy and he said what about the middle")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "whale": eye([-60, 160, -1950], [0, 0, 0], 92),
    "queen": eye([260, -300, -1800], [260, -560, -700], 46),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Nautilus", "membrane": "Fishbones", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.48},
    {"species": "TableCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MantisShrimp", "Time", 4), ("BlanketOctopus", "Charge", 4), ("Remora", "Space", 4), ("Porpita", "Mass", 4), ("Haliclystus", "Mass", 4))]
HIVES = []
