"""Welcome to my country. It is that way. Keep going.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hesoldthemacountryanditwasonlytrees"
SEED = 4205
NAME = "He Had a Flag and Some Money and a Song and Not a Town"
DESCRIPTION = "There was a man and he had a very good uniform on, and he said he was the prince of a country. And nobody had heard of it. And he said that is because it is so nice. And there is a town, and it has got a bank with a round roof, and an opera, and the rivers have got gold in, and the corn grows three times. And there was a book about it, and it was three hundred and fifty pages, and he had written it. And there was a flag. And there was money, and it was really pretty, and you gave him your real money and he gave you his. And there was a man who was going to be the royal shoe maker. And a man was going to be in charge of the bank. And they all got on two ships, with their hats, and they sang. And they got there. And there was a beach. And it was trees. And they said, he must have meant round the corner. And they looked round the corner. And a boat came, and it took the ones who were left, and they still said, it was not his fault, it was somebody else. And he had gone to another city. And he had a little table out, and there was a flag on it. And he was the prince of a country."
SUBJECT = "Gregor MacGregor, the Cazique of Poyais, invented country with banknotes and a guide book 1822"
ORIGIN = {
    "maker": "the gold in the river, he said",
    "today": "ta raaa, sign here, splosh, oh",
    "needs": "a real map",
}
TREES, FLAG, MONEY = W.TEAMS


def build(w):
    hd = on(w, "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the country, it is only trees, the core is where the town is, that is the flag, and that is the arch and it is a painting
    FY = -800; PG = "that is the country and it is only trees"
    tr = []
    for i in range(30):
        a = math.radians(-34 + 248 * ((i * 0.7549) % 1)); R = 640 + 300 * ((i * 0.5698) % 1); hgt = int(5 + 5 * ((i * 0.317) % 1)); c = P(math.cos(a) * R, FY, math.sin(a) * R)
        if any(np.linalg.norm(c - t) < 170 for t in tr): continue
        tr.append(c); lean = P(0.12 * math.sin(3 * i), 0, 0.12 * math.cos(3 * i)); [fill(w, c + UP * (44 + 78 * g) + lean * 78 * g, W.unit(P(math.cos(a), 0, math.sin(a))), W.unit(UP + lean), (38 - 2 * g, 38 - 2 * g, 74), W.BLUE if g % 3 == 2 else FLAG, PG, 446, 1130) for g in range(hgt) if np.linalg.norm(c + UP * (44 + 78 * g)) < 1080]; top = c + UP * (44 + 78 * hgt) + lean * 78 * hgt
        for n in range(8): b = math.tau * n / 8 + i; o = P(math.cos(b), 0, math.sin(b)); [fill(w, top + o * (38 + 66 * g) + UP * (24 - 20 * g * g), W.unit(UP + o * (0.2 + 0.4 * g)), W.unit(o - UP * (0.35 * g)), (46 - 9 * g, 12, 66), W.BLUE if g == 2 and n % 3 == 0 else TREES, PG, 446, 1130) for g in range(3) if 470 < np.linalg.norm(top + o * (38 + 66 * g)) < 1085]
    PA = "that is the town and it is a painting and it is held up with a stick"
    for i in range(15):
        for r in range(11):
            x, y = (i - 7) * 88, 300 + 84 * (r - 3) ; q = P(x, y, 470 - 0.0002 * x * x); g_ = abs(i - 7); roof = (r <= 4 or (r <= 6 and g_ <= 4) or (r <= 9 and g_ <= 9 - r)); win = r in (1, 3) and i % 2 == 0
            if roof and np.linalg.norm(q) < 1080 and np.linalg.norm(q) > 500: fill(w, q, Z, UP, (83, 15, 79), W.BLUE if win else MONEY if (r in (2, 5) or i % 7 == 0) else FLAG, PA, 446, 1130)
    [fill(w, P(e * 330, 40 + 78 * g, 620 + 26 * (5 - g)), W.unit(P(0, 0.3, 1)), W.unit(P(0, 1, -0.33)), (26, 26, 74), TREES, PA, 446, 1130) for e in (-1, 1) for g in range(6)]
    PF = "that is the flag and it is really pretty"; [fill(w, P(-560, -400 + 80 * g, -420), Z, UP, (28, 28, 75), W.BLUE if g % 4 == 0 else MONEY, PF, 446, 1130) for g in range(15) if np.linalg.norm(P(-560, -400 + 80 * g, -420)) < 1080]; [fill(w, P(-520 + 66 * u, 640 - 62 * r + 16 * math.sin(0.8 * u), -420 + 26 * math.sin(0.9 * u)), W.unit(P(-0.35 * math.cos(0.9 * u), 0, 1)), X, (58, 12, 62), W.BLUE if u in (3, 4) and r != 2 and False else MONEY if r == 2 or u == 3 else FLAG, PF, 446, 1130) for u in range(1, 8) for r in range(5) if np.linalg.norm(P(-520 + 66 * u, 640 - 62 * r, -420)) < 1085]
    # that is the prince, that is his little table, that is the money, those are the people with their hats on and that is the boat
    PM = "that is the prince and he has got a very good uniform on"; c = P(-60, FY + 10, -780); f = W.unit(P(0.2, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, FLAG, 1.85, ((0.9, 2.3), (0.8, 1.4)), 0.0, part=PM); h = c + UP * 362; hd(h, 52, f, W.BLUE, TREES, PM, False); [fill(w, h + UP * (58 + 26 * (1 - abs(g) * 0.45)) + s_ * g * 44, f, s_, (62 - 13 * abs(g), 34, 42), W.BLUE if g == 0 else TREES, PM, 446, 1130) for g in (-2, -1, 0, 1, 2)]; [fill(w, c + UP * (250 - 40 * g) + f * 70 + s_ * e * 24, f, UP, (24, 12, 24), MONEY, PM, 446, 1130) for g in range(3) for e in (-1, 1)]; [fill(w, c + UP * 296 + s_ * e * 74, UP, s_, (52, 22, 56), MONEY, PM, 446, 1130) for e in (-1, 1)]
    PN = "that is the money and it is not real"; [fill(w, P(130 + 66 * (n % 4) + 14 * math.sin(3 * n), FY + 20 + 21 * (n // 4), -790 + 12 * math.cos(5 * n)), W.unit(P(0.1 * math.sin(n), 1, 0.1 * math.cos(2 * n))), Z, (59, 17, 104), W.BLUE if n % 5 == 0 else MONEY, PN, 446, 1130) for n in range(28)]

    for i in range(9):
        a = math.radians(196 + (344 - (196)) * i / max(1, 9 - 1)); c = P(math.cos(a) * 660, FY + 10, math.sin(a) * 660); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (TREES, FLAG, MONEY)[i % len((TREES, FLAG, MONEY))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.45, ((0.3, 0.4), (0.9, 2.1)), 0.15, part="those are the people and they said he must have meant round the corner"); hd(c + UP * 1.45 * 196, 27 * 1.45, W.unit(f + UP * 0.3), W.BLUE, (TREES, FLAG, MONEY)[(i + 1) % len((TREES, FLAG, MONEY))], "those are the people and they said he must have meant round the corner", i % 3 == 0)

    floors.lay(w, "ripples", FY - 6, "that is the beach and that is the sea", MONEY, TREES)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the prince and he has got a very good uniform on", "that is the money and it is not real", "that is the flag and it is really pretty")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "country": eye([-60, 160, -1950], [0, 20, 0], 92),
    "prince": eye([20, -350, -1980], [20, -600, -720], 48),
    "behind": eye([1200, 500, 1450], [0, 60, 100], 82),
}
PARTS = {"nucleus": "Lightship", "membrane": "Signals", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "PassionFlower", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Balistoides", "Mass", 4), ("MantisShrimp", "Time", 4), ("BlanketOctopus", "Space", 4), ("CoconutCrab", "Charge", 4), ("Haliclystus", "Space", 4))]
HIVES = []
