"""Has anybody got a left one? In a nine?
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "sixtythousandshoesfelloffashipandtheywenttothebeach"
SEED = 4238
NAME = "They Had a Party on the Beach and You Had to Swap"
DESCRIPTION = "There was a ship and there was a storm, and some boxes went over the side, and they were as big as a lorry. And they were full of trainers. And they were not tied together. And there were sixty thousand. And they float, and the bottom is up, and there is a crab in one. And they went off all on their own, all over the sea, like they were late. And in the winter they started to come. And there was one on a beach, and there was one on the next beach. And they were all right, you only had to put them through the wash. And people had got one. And so there was a party, and everybody brought what they had, and you had to go round saying, left, nine, left, nine, blue. And there was a man who had made forty pairs and he was very pleased with himself, and he sold them. And there was a man who does the sea for a job. And he said, this is the best thing that has ever happened. Because nobody will let you throw sixty thousand of anything in on purpose. And he knew where they had gone in and he knew where they had got out, and so he could draw where the sea goes. And the left ones went one way and the right ones went another way. It is the shape. And there is one still out there. And it has been round twice. And it has got a good sole."
SUBJECT = "Hansa Carrier 1990 spill of trainers, beachcombers' swap meets, ocean currents mapped by shoes"
ORIGIN = {
    "maker": "a storm, and sixty thousand shoes",
    "today": "has anybody got a left one",
    "needs": "the other one",
}
SHOE, SEA, FOLK = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, hd = on(w, "ball", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the shoe, it has been round twice, the core is where your foot goes, and that is the bottom of it
    FY = -800; PS = "that is the shoe and it has been round twice"
    top = lambda x: -300 + 430 * max(0, min(1, (x - 330) / 230)) if x > 330 else -330 + 170 * max(0, math.cos((x + 640) / 330 * 1.3)) if x < -430 else -400
    wid = lambda x: 330 * max(0.05, 1 - (abs(x + 90) / 880) ** 3.2) ** 0.5 * (1.0 if x < 100 else 0.86)
    for i in range(29):
        x = -860 + 55 * i; dz = (wid(x + 28) - wid(x - 28)) / 56
        for e in (-1, 1):
            z = e * wid(x); al = W.unit(P(1, 0, e * dz)); n_ = W.unit(P(-dz, 0.12, e))
            for j_ in range(14):
                y = -560 + 52 * j_
                if y > top(x) + 26: break
                q = P(x, y, z); st = (x + 0.75 * y + 300) % 165 < 62 and -330 < x < 260; fill(w, q, n_, al, (47, 22 if j_ == 0 else 14, 51), W.BLUE if j_ == 0 or (j_ == 1 and i % 2) else FOLK if st else SHOE, PS, 446, 1130)
            for j_ in range(2): fill(w, P(x, -622 - 46 * j_, z * 1.05), n_, al, (43, 34, 51), W.BLUE if j_ == 0 else SEA if i % 2 else FOLK, "and that is the bottom and it has got a good sole", 446, 1130)
        if x < -430:
            m = max(1, round(2 * wid(x) / 58)); [fill(w, P(x, top(x) + 30 + 44 * math.cos(math.pi * ((k + 0.5) / m - 0.5)), -wid(x) + 2 * wid(x) * (k + 0.5) / m), W.unit(P(-0.25, 1, 0.9 * ((k + 0.5) / m - 0.5))), X, (2 * wid(x) / m * 0.92, 14, 51), W.BLUE if (i + k) % 5 == 0 else SHOE, PS, 446, 1130) for k in range(m)]
    for i in range(6): x = -400 + 62 * i; [tube(w, [P(x, -372, e * 330), P(x + 20, -350, e * 160), P(x + 40, -356, 0)], [19, 19, 19], W.BLUE, "and those are the laces and one has come undone", 6, 40, lambda t, k: W.BLUE) for e in (-1, 1)] if i % 1 == 0 else None
    tube(w, [P(-390, -350, -350), P(-470, -330, -520), P(-380, -480, -640), P(-240, -520, -700), P(-160, -440, -760)], [20] * 5, W.BLUE, "and those are the laces and one has come undone", 7, 44, lambda t, k: FOLK if t > 0.9 else W.BLUE)
    tube(w, [P(500, -120, 0), P(590, 60, 0), P(640, 220, 0)], [120, 130, 84], SHOE, "and that is the back of it", 12, 52, lambda t, k: W.BLUE if k == 3 else SHOE)
    # those are all the others and that is where the sea goes, the left ones go one way and the right ones go the other way
    PO = "those are all the others and they are going round like they are late"
    for l in range(2):
        for g in range(30):
            a = math.tau * g / 30 + 0.1 * l; R = (930, 800)[l]; y = (330 if l else 90) + 210 * math.sin(a * (1 if l else -1) + 0.9 + 1.7 * l); q = P(math.cos(a) * R, y, math.sin(a) * R * 0.98)
            if np.linalg.norm(q) > 1080 or (math.sin(a) < -0.35 and -430 < y < 400): continue
            d = P(-math.sin(a), 0, math.cos(a)) * (1 if l else -1); o = P(math.cos(a), 0, math.sin(a)); C = (SHOE, FOLK, SEA)[g % 3]; fill(w, q, UP, d, (40, 20, 128), W.BLUE, PO, 446, 1130); fill(w, q + UP * 24 + d * 26, W.unit(UP + d * 0.35), d, (36, 26, 62), C, PO, 446, 1130); fill(w, q + UP * 42 - d * 34, UP, d, (38, 58, 46), C, PO, 446, 1130); fill(w, q + UP * 30 - d * 62, d, UP, (36, 12, 74), W.BLUE, PO, 446, 1130)
    # that is the beach and that is the party, and you have to swap
    PP = "that is the party and you have to swap"
    for (x, z, dx, C, hr, sw) in ((-560, -520, 0.8, FOLK, SHOE, 1.7), (-330, -740, -0.5, SHOE, FOLK, 1.0), (60, -800, 0.7, FOLK, SEA, 1.6), (290, -745, -0.7, SEA, SHOE, 1.2), (560, -560, -0.6, FOLK, SEA, 0.8)):
        c = P(x, FY + 10, z); f = W.unit(P(dx, 0, -0.8)); man(w, c, UP, f, C, 1.45, ((0.8, sw), (0.2, 0.4)), 0.2, part=PP); hd(c + UP * 284, 41, f, W.BLUE, hr, PP); s_ = np.cross(UP, f); q = c + f * 100 - s_ * 62 + UP * (195 + 96 * sw - 24); fill(w, q, UP, f, (36, 16, 112), W.BLUE, PP, 446, 1130); fill(w, q + UP * 26 + f * 22, W.unit(UP + f * 0.4), f, (33, 28, 58), SHOE if C is not SHOE else SEA, PP, 446, 1130); fill(w, q + UP * 40 - f * 32, UP, f, (34, 56, 40), SHOE if C is not SHOE else SEA, PP, 446, 1130)
    PC = "and that is a crab and he lives in one"; q = P(-120, FY + 30, -830); fill(w, q, UP, X, (70, 22, 170), W.BLUE, PC, 446, 1130); fill(w, q + P(40, 34, 0), W.unit(P(0.4, 1, 0)), X, (64, 34, 80), SHOE, PC, 446, 1130); ball(q + P(-60, 58, 0), P(36, 27, 34), FOLK, PC, 20, 11, None, None); [fill(w, q + P(-76, 98, 17 * e), Z, UP, (10, 10, 34), W.BLUE, PC, 446, 1130) for e in (-1, 1)]; [tube(w, [q + P(-80, 46, 40 * e), q + P(-130, 60, 66 * e), q + P(-150, 104, 50 * e)], [12, 15, 18], FOLK, PC, 6, 30, lambda t, k: FOLK) for e in (-1, 1)]

    floors.lay(w, "ripples", FY - 6, "and that is the beach and that is the sea", SEA, FOLK)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the party and you have to swap", "and that is a crab and he lives in one", "and those are the laces and one has come undone")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "shoe": eye([-60, 160, -1950], [0, -40, 0], 92),
    "party": eye([0, -380, -1850], [0, -580, -740], 56),
    "side": eye([-1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Buoys", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "TableCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Zanclus", "Charge", 4), ("Cotylorhiza", "Space", 4), ("Physalia", "Mass", 4), ("Thunnus", "Time", 4), ("Chimaera", "Space", 4))]
HIVES = []
