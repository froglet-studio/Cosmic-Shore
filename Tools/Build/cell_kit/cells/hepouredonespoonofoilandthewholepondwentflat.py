"""Only one spoon. Now watch the ducks.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hepouredonespoonofoilandthewholepondwentflat"
SEED = 4317
NAME = "He Kept It in His Walking Stick Just in Case"
DESCRIPTION = "And it was windy, and the pond had got waves on, and he had a spoon. And he was a very important man from America with no wig on. And he went round to the side where the wind was coming from. And he poured it in, and it was only oil, and it was only a teaspoon. And it ran. It ran out over the water faster than he could walk, and wherever it went it was flat. And it went on and on, until it was as big as a field with a house on, and it was like a looking glass. And the ducks stopped. And all the rest of the wind went over the top and could not get hold of it. And everybody had their hats on in their hands. And he was so pleased. And after that he had a stick made, and the top came off, and there was oil in it. And if he was going for a walk with somebody and there was a stream, he waved his stick over it three times and he said some words. And it went flat! And they thought he was a wizard. And he let them think so till after dinner."
SUBJECT = "Benjamin Franklin stills the waves on Clapham Common pond with a teaspoon of oil, about 1770, bamboo cane with oil in the joint"
ORIGIN = {
    "maker": "a very important man with no wig on",
    "today": "wind",
    "needs": "a teaspoon",
}
WATER, OIL, HAT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, rod, disc, rows, hd = on(w, "ball", "rod", "disc", "rows", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the spoon, and that is the oil coming off it, and the core is the drop
    FY = -800; PS = "that is the spoon and it is only a teaspoon"; c = P(-40, 720, -60); ax = W.unit(P(-0.95, 0.12, -0.2)); up = W.unit(P(0.12, 0.98, 0)); sd = np.cross(ax, up)
    for ri in range(6):
        t = ri / 5; k = max(5, round(math.tau * 230 * t / 72)) if ri else 1
        for i in range(k):
            b = math.tau * (i + 0.5 * (ri % 2)) / k; q = c + ax * math.cos(b) * 300 * t + sd * math.sin(b) * 210 * t + up * (110 * t * t - 40); fill(w, q, W.unit(up - (ax * math.cos(b) + sd * math.sin(b)) * t * 0.7), W.unit(ax * math.cos(b) + sd * math.sin(b)) if ri else ax, (70, 16, 62), W.BLUE if (i + ri) % 6 == 0 else HAT, PS, 446, 1130)
    for m in range(9): q = c - ax * (330 + 72 * m) + up * (84 + 26 * m); fill(w, q, up, ax, (58 + 40 * (m > 5), 24, 66), HAT if m % 4 else W.BLUE, PS, 446, 1130) if np.linalg.norm(q) < 1090 else None
    PO = "and that is the oil and it is running down"; tube(w, [c + ax * 330 + UP * 60, c + ax * 420 - UP * 60, P(-470, 330, -110), P(-480, -100, -120), P(-440, -540, -130)], [52, 44, 34, 30, 40], OIL, PO, 8, 52, lambda t, i: W.BLUE if i == 6 and int(t * 20) % 3 else OIL)
    # that is the pond and it is flat where the oil is, and those are the waves and they can not get in
    PV = "those are the waves and they can not get in"
    for g in range(3):
        R = 800 + 92 * g; n = round(math.tau * R / 74)
        for i in range(n):
            a = math.tau * i / n; h = 60 + 70 * g + 46 * math.sin(i * 0.62 + g * 1.9); o = P(math.cos(a), 0, math.sin(a))
            if o[2] < -0.5: h = min(h, 40 + 20 * g)
            for m in range(1 + g):
                q = o * (R - 26 * m) + UP * (FY + 40 + h * (m + 1) / (1 + g) + 20 * m)
                if np.linalg.norm(q) < 1118: fill(w, q, W.unit(o * -0.7 + UP), P(-o[2], 0, o[0]), (72, 15, 68), W.BLUE if m == g and i % 2 else WATER, PV, 446, 1130)
    # those are the ducks and they have stopped, and those are the people and their hats
    for x, z, h, s in ((-330, -560, 0.5, 1.0), (60, -640, 2.6, 1.15), (380, -520, 3.4, 0.9)):
        PD = "those are the ducks and they have stopped"; c = P(x, FY + 74, z); f = P(math.cos(h), 0, -abs(math.sin(h)) * 0.6); f = W.unit(f); rows(c, P(96, 58, 64) * s, 34, 12, PD, lambda q, r, i: W.BLUE if (r + i) % 5 == 0 else OIL); ball(c + f * 92 * s + UP * 96 * s, P(44, 44, 42) * s, HAT, PD, 25, 12, None, None); fill(w, c + f * 152 * s + UP * 90 * s, UP, f, (36, 14, 48), W.BLUE, PD, 446, 1130); rod(c + f * 78 * s + UP * 30, c + f * 86 * s + UP * 62, 40, HAT, PD, 26)
    PM = "that is him and he has got oil in his walking stick"; c = P(-660, FY + 60, -440); f = W.unit(P(0.9, 0, -0.3)); man(w, c, UP, f, HAT, 2.1, ((0.9, 0.9), (0.2, 0.2)), 0.0, part=PM); hd(c + UP * 412, 58, f, W.BLUE, W.BLUE, PM, 0.5); q = c + f * 160 + UP * 310; rod(q + UP * 80, q - UP * 260, 22, OIL, "and that is the stick and the top comes off", 46, 4)
    PP = "those are the people and the wind can not get their hats"
    for g in range(8):
        a = math.radians(4 + 24 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * 640 + UP * (FY + 14); C = (WATER, HAT, OIL)[g % 3]; man(w, c, UP, -o, C, 1.7, ((0.4, 1.6), (0.2, 0.2)), 0.0, part=PP); hd(c + UP * 334, 48, -o, W.BLUE, (OIL, WATER, HAT)[g % 3], PP); q = c + UP * 410; disc(q, UP, 78, (HAT, OIL, WATER)[g % 3], PP, 40, 12); fill(w, q + UP * 40, UP, X, (66, 54, 66), (HAT, OIL, WATER)[g % 3], PP, 446, 1130)

    floors.lay(w, "rings", FY - 6, "and that is the pond and it is like a looking glass", OIL, HAT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are the ducks and they have stopped", "and that is the stick and the top comes off", "that is him and he has got oil in his walking stick", "that is the spoon and it is only a teaspoon", "and that is the oil and it is running down")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "spoon": eye([-60, 160, -1950], [0, 100, 0], 98),
    "ducks": eye([0, -300, -1850], [0, -620, -600], 56),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Lightship", "membrane": "Bunting", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cabbage", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Yi", "Time", 4), ("Sagittarius", "Charge", 4), ("WhaleShark", "Space", 2), ("Merops", "Mass", 4), ("SlipperLobster", "Mass", 4))]
HIVES = []
