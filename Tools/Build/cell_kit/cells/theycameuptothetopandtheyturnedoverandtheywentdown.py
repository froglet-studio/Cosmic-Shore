"""Do not drink it, they are busy. Now. Who is coming up?
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theycameuptothetopandtheyturnedoverandtheywentdown"
SEED = 4315
NAME = "There Was One Who Would Not Get Off the Bottom"
DESCRIPTION = "And you get a big glass and you put lemonade in it, the sort that hurts your nose. And you put raisins in. And they go down, plop, and they lie there and they look like something the rabbit did. And you think that is all. And then one of them has got a bubble on. And then it has got two, and then it has got a whole coat on made of bubbles. And it wobbles. And it goes up! It goes all the way up like a man in a lift. And it gets to the top and the bubbles pop, and it looks round, and it turns over, and down it goes again. And then they are all at it. And they pass each other. And I think that they say excuse me. And there was one with a stalk who would not, and I shouted at him. And it went on all the time that we were having our dinner. And in the end the lemonade got tired and they all lay down. And my brother drank it. And he said that it was still going on."
SUBJECT = "Raisins that rise and sink in fizzy lemonade, carbon dioxide bubbles as life jackets, kitchen experiment"
ORIGIN = {
    "maker": "somebody who had only got lemonade and a packet",
    "today": "my brother",
    "needs": "something with a wrinkle in it",
}
GLASS, RAISIN, FIZZ = W.TEAMS


def build(w):
    ball, rod, rows, hd = on(w, "ball", "rod", "rows", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the glass and it is lemonade, the sort that hurts your nose, and the core is the biggest bubble
    FY = -800; PG = "that is the glass and it is the good one"
    for ri in range(17):
        y = -640 + 88 * ri; r = 600 + 9 * ri; k = round(math.tau * r / 92)
        for i in range(k):
            a = math.tau * (i + 0.5 * (ri % 2)) / k; o = P(math.cos(a), 0, math.sin(a)); q = o * r + UP * y
            if o[2] < -0.5 and 0 < ri < 16: continue
            if ri % 4 == 2 and i % 2: continue
            fill(w, q, o, UP, (84, 14, 80), W.BLUE if (i * 2 + ri) % 7 == 0 else GLASS, PG, 446, 1130)
    # those are the raisins and they have all got their bubble coats on
    PR = "those are the raisins going up"; PB = "and those are the bubbles and they are holding on"; PN = "and that is one who has let go and he is going down"
    for g in range(12):
        a = math.tau * (g + 0.5) / 12; r = 520 + 46 * (g % 2); c = P(math.cos(a) * r * 0.86, math.sin(a) * r * 1.06 + 20, -350)
        up = g % 3; rows(c, P(88, 62, 66), 36, 13, PR if up else PN, lambda q, r_, i: RAISIN)
        if up: [ball(c + P(math.cos(b) * 106, math.sin(b) * 84, -34), P(23, 23, 23), FIZZ, PB, 15, 12, None, None) for m in range(6) for b in [math.tau * m / 6]]
    # that is the top of it where they pop, and that is the straw
    PF = "and that is the top and it goes in your nose"
    for g in range(40): a = math.tau * g / 40; r = 520 + 110 * (g * 0.5698 % 1); q = P(math.cos(a) * r, 690 + 50 * (g * 0.7549 % 1), math.sin(a) * r); fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (60, 30, 60), W.BLUE if g % 5 == 0 else FIZZ, PF, 446, 1130)
    PS = "that is the straw and it has got a bend"; tube(w, [P(560, -300, 200), P(640, 300, 120), P(690, 740, 40), P(790, 640, -140)][:3] + [P(560, 860, -130)], [44, 44, 44, 44], RAISIN, PS, 8, 60, lambda t, i: W.BLUE if int(t * 16) % 3 == 0 else RAISIN)
    # that is the one who would not get off the bottom, and that is me and I shouted at him, and that is my brother
    PO = "that is the one with a stalk who would not"; c = P(0, FY + 84, -760); rows(c, P(92, 62, 72), 34, 13, PO, lambda q, r, i: W.BLUE if (r + i) % 9 == 0 else RAISIN); rod(c + UP * 74, c + UP * 134 + P(30, 0, 0), 19, GLASS, PO, 30); [fill(w, c + P(e * 32, 16, -78), P(0, 0, -1), W.unit(P(1, -e * 0.3, 0)), (22, 13, 30), W.BLUE, PO, 446, 1130) for e in (-1, 1)]
    PM = "that is me and I shouted at him"; c = P(-250, FY + 14, -750); f = W.unit(P(0.85, -0.1, -0.4)); man(w, c, UP, f, FIZZ, 1.6, ((1.1, 0.6), (1.1, 0.6)), 0.0, part=PM); hd(c + UP * 316, 55, f, W.BLUE, RAISIN, PM, 0.9)
    PU = "that is my brother and he is going to drink it"; c = P(260, FY + 14, -750); f = W.unit(P(-0.5, 0, -0.8)); man(w, c, UP, f, GLASS, 1.85, ((0.5, 1.2), (0.1, 0.1)), 0.0, part=PU); hd(c + UP * 363, 54, f, W.BLUE, FIZZ, PU)
    PK = "and that is the packet and there is one left in it"; c = P(-560, FY + 110, -560); [fill(w, c + P(i * 62, j_ * 62, 0), W.unit(P(0.4, 0.2, -1)), UP, (58, 44, 58), W.BLUE if j_ == 0 and i == 0 else RAISIN if j_ else FIZZ, PK, 446, 1130) for i in (-1, 0, 1) for j_ in (-1, 0, 1)]

    floors.lay(w, "planks", FY - 6, "and that is the table and it is sticky", FIZZ, RAISIN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are the bubbles and they are holding on", "those are the raisins going up", "and that is one who has let go and he is going down", "that is the one with a stalk who would not", "that is me and I shouted at him", "that is my brother and he is going to drink it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "glass": eye([-60, 160, -1950], [0, 60, 0], 98),
    "stalk": eye([0, -330, -1850], [0, -560, -760], 52),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Molecule", "membrane": "Buoys", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Greyhound", "Time", 4), ("Musca", "Space", 4), ("Paradisaea", "Space", 4), ("Cockroach", "Time", 3), ("Opisthocomus", "Charge", 4))]
HIVES = []
