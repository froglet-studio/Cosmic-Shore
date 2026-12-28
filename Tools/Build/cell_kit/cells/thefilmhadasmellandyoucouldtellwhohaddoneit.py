"""Breathe in. It is number four. No, that was the man in front.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thefilmhadasmellandyoucouldtellwhohaddoneit"
SEED = 4361
NAME = "It Came Up Through the Seat and It Was Late"
DESCRIPTION = "And there was a film and it was a murder. And there was a pipe under every seat, and it came up by your knee. And when somebody opened some bread, there was bread! It went pssst and it was in your nose. And there were thirty smells and they were all on a belt in little bottles, and there was a needle that went in. And there were roses and there was a barrel of wine falling down the stairs, and there was shoe polish and there was the sea. And that was how you did it, because the man who had done it had a pipe, and it was always the same tobacco, and you could smell him before he came in. And that is the best idea that there has ever been. But then. It hissed. And the people up at the top got it late, and so they had peaches when it was a train. And everybody was going, sniff, sniff, sniff, sniff, all of them together, and nobody could hear the words. And the smells did not go home, they stopped there, and they got mixed up. And it was roses and shoe polish. And a man who had a cold did not know what was going on at all. And somebody opened an orange, and it was a real one. And everybody looked at the screen."
SUBJECT = "Smell-O-Vision 1960, Scent of Mystery, smells piped to every seat in the cinema, the pipe tobacco gives away the murderer"
ORIGIN = {
    "maker": "thirty bottles on a belt",
    "today": "a pipe under every seat",
    "needs": "a man who always had the same tobacco",
}
NOSE, SMELL, SEATS = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    def mask(fn, z, part, s=74):
        for i in range(-14, 15):
            for j_ in range(-14, 15):
                x, y = i * s + s / 2 * (j_ % 2), j_ * s * 0.97 + 10; C = fn(x, y)
                if C is not None and 468 < math.hypot(x, y) < 1062 and y > -700: fill(w, P(x, y, z), P(0, 0, -1), UP, (s - 5, 18, s - 7), C, part, 446, 1130)
    # that is the nose and it is everybody's, and the core is just where you can feel it
    FY = -800; PN = "that is the nose and it is going sniff, sniff, sniff"; PH = "and those are the holes and there is some going up"
    def nose(x, y):
        a = abs(x)
        if y > 940 or y < -640: return None
        hw = 250 + 0.40 * (940 - y) if y > -150 else 686 - 0.0011 * (y + 150) ** 2 * 0.6
        if a > hw + 60: return None
        if ((a - 330) / 170) ** 2 + ((y + 520) / 84) ** 2 < 1: return None
        return W.BLUE if a > hw - 20 else NOSE
    mask(nose, 40, PN)
    [fill(w, P(e * 330 + math.cos(b) * 190, -520 + math.sin(b) * 100, 10), P(0, 0, -1), W.unit(P(-math.sin(b) * 1.9, math.cos(b), 0)), (30, 18, 74), SEATS, PH, 446, 1130) for e in (-1, 1) for m in range(12) for b in [math.tau * m / 12] if math.hypot(e * 330 + math.cos(b) * 190, -520 + math.sin(b) * 100) > 474]
    # and those are the smells, there is roses and there is shoe polish, and they do not go home
    PS = "those are the smells and they do not go home"
    for g in range(6):
        e = 1 if g % 2 else -1; x0 = e * (300 + 150 * (g // 2)); pts = [P(x0 * (1 + 0.55 * t) + 70 * math.sin(7 * t + g), -690 + 1500 * t, -330 + 90 * math.cos(6 * t + g) - 60 * (g // 2)) for t in np.linspace(0, 1, 17)]; pts = [p for p in pts if 560 < np.linalg.norm(p) < 1050]
        C = (SMELL, NOSE, SEATS)[(g // 2) % 3] if g // 2 else SMELL
        for a, b in zip(pts, pts[1:]): d = b - a; L = np.linalg.norm(d); fill(w, (a + b) / 2, W.unit(np.cross(d, X)), W.unit(d), (62, 14, L * 0.86), W.BLUE if g // 2 == 1 else C, PS, 446, 1130) if L < 170 else None
    # those are the people and they are all sniffing, and that is the man with the pipe and it was him
    PP = "that is the man with the pipe and it was him"; c = P(40, FY + 14, -770); f = W.unit(P(0.75, 0.1, -0.65)); man(w, c, UP, W.unit(P(0.75, 0, -0.65)), SMELL, 1.9, ((0.8, 1.6), (0.2, 0.2)), 0.0, part=PP); hd(c + UP * 372, 54, f, W.BLUE, SEATS, PP); disc(c + UP * 420, UP, 86, SEATS, PP, 40, 12); ball(c + UP * 440, P(48, 40, 48), SEATS, PP, 26, 12, None, None); h = c + P(130, 330, -110); PK = "and that is the pipe and you smell him before you see him"; rod(c + P(56, 358, -52), h, 11, W.BLUE, PK, 34); spin(h - UP * 14, [(0, 20), (24, 34), (74, 36)], PK, lambda m, a, i: SEATS, 24, 12); [ball(h + P(14 * math.sin(m * 1.7), 96 + 54 * m, 0), P(20 + 5 * m, 20 + 4 * m, 20 + 5 * m), W.BLUE, PK, 18, 11, None, None) for m in range(3)]
    def seat(c, f, C, D, Q): f = W.unit(f); s_ = np.cross(UP, f); fill(w, c + UP * 74, UP, s_, (110, 24, 120), SEATS, Q, 446, 1130); [fill(w, c - f * 64 + UP * (120 + 74 * m), -f, s_, (70, 20, 124), SEATS if m else W.BLUE, Q, 446, 1130) for m in range(2)]; spin(c + UP * 90, [(0, 58), (96, 54), (140, 26)], Q, lambda m, a, i: C, 34, 12); hd(c + UP * 284, 50, W.unit(f + UP * 0.5), W.BLUE, D, Q)
    seat(P(-250, FY + 14, -710), P(0.2, 0, 1), SMELL, NOSE, "that is the one who has got a cold"); seat(P(330, FY + 14, -680), P(-0.2, 0, 1), NOSE, SMELL, "and that is the one who has opened an orange"); ball(P(330, FY + 170, -800), P(32, 32, 32), NOSE, "and that is the orange and it is a real one", 20, 12, None, None); seat(P(-480, FY + 14, -520), P(0.4, 0, 1), NOSE, SMELL, "those are the people and nobody can hear the words")
    PO = "those are the people and nobody can hear the words"
    for g in range(10): a = math.radians(0 + 20 * g); o = P(math.cos(a), 0, math.sin(a)); seat(o * 800 + UP * (FY + 14), -o, (NOSE, SMELL)[g % 2], (SMELL, SEATS)[g % 2], PO)

    floors.lay(w, "rug", FY - 6, "and that is the picture house and there is a pipe under there", SEATS, SMELL)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the orange and it is a real one", "and that is the pipe and you smell him before you see him", "that is the man with the pipe and it was him", "that is the one who has got a cold", "and that is the one who has opened an orange")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "nose": eye([-60, 160, -1950], [0, 80, 0], 98),
    "pipe": eye([0, -330, -1850], [20, -560, -720], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Lightship", "membrane": "Festmasks", "cytoplasm": ("Ash", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
    {"species": "TableCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chimaera", "Space", 4), ("Torpedo", "Mass", 4), ("Pagurus", "Mass", 4), ("Chiton", "Space", 4), ("FeatherStar", "Space", 4))]
HIVES = []
