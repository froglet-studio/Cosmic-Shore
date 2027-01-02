"""Take your ring off and put it there. Now. Hide.
"""
import math

import numpy as np

from figures import fill, on, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "shedidnotwantanythingshinyandsheatethenuts"
SEED = 4329
NAME = "She Has Been Told Off About It for Three Hundred Years"
DESCRIPTION = "And everybody says that she is a thief. And there is an opera about it, and there is a spoon in it and somebody nearly gets hanged. And so some people wanted to be fair to her. And they went out in the field and they put down two heaps. And one heap was all shiny things, there were screws and there were rings and a bit of silver paper. And the other heap was the same things, and they had been painted blue so that they were dull. And there was a pile of nuts in the middle. And they hid behind a hedge. And she came down, and she walked round it with her hands behind her back. And she looked at the shiny ones. And she jumped! She did not like them one bit. And she stretched out her neck as long as it would go, so that her feet were still over there, and she got a nut. And she ate it, and she kept one eye on the ring. And she did it sixty four times and she only picked up a ring two times, and she threw it down. And so it was not her. And nobody has said sorry. And I do not know who has got the spoon."
SUBJECT = "Magpies do not steal shiny things, Exeter 2014, piles of screws and rings beside nuts, the thieving magpie legend"
ORIGIN = {
    "maker": "everybody saying it for three hundred years",
    "today": "a pile of nuts",
    "needs": "some people who wanted to be fair",
}
PIE, RINGC, NUT = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, rod, hd = on(w, "ball", "rod", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is her and she has jumped, and the core is her white tummy
    FY = -800; PW = "those are her wings and she has jumped"; PB = "that is her and she never took it"
    for e in (-1, 1):
        for g in range(9):
            a = math.radians(-34 + 13 * g); d = P(e * math.cos(a), math.sin(a), 0); s_ = P(-d[1], d[0], 0)
            for m in range(8 - (abs(g - 5) > 3)):
                q = d * (486 + 74 * m); wd = 2 * (486 + 74 * m) * math.tan(math.radians(6.0))
                if q[1] > -690: fill(w, q + P(0, 0, 60 - 14 * g + 12 * m), P(0, 0, -1), d, (min(wd, 128), 20, 69), W.BLUE if 2 < m < 6 and g > 2 else PIE, PW, 446, 1130)
    ball(P(0, 640, -20), P(150, 136, 140), PIE, PB, 44, 14, None, None); [fill(w, P(e * 62, 670, -156), P(0, 0, -1), UP, (36, 18, 36), W.BLUE, "and that is her eye and it is on the ring", 446, 1130) for e in (-1, 1)]; [fill(w, P(0, 600 - 40 * m, -190 - 34 * m), W.unit(P(0, 0.7, -0.7)), W.unit(P(0, -0.6, -0.8)), (52 - 16 * m, 24, 44), RINGC, "and that is her beak and there is not a spoon in it", 446, 1130) for m in range(3)]
    [fill(w, P((i - 1) * 62, -520 - 72 * m, 60 + 34 * m), P(0, 0, -1), UP, (56, 18, 68), PIE if (i + m) % 4 else W.BLUE, "and that is her tail and it is longer than she is", 446, 1130) for i in range(3) for m in range(3)]
    # that is the ring and that is the heap of shiny things, and that is the blue heap and that is the nuts
    PR = "that is the ring and she did not want it"; c = P(-260, FY + 190, -740); [fill(w, c + P(math.cos(b) * 116, math.sin(b) * 116, 0), P(math.cos(b), math.sin(b), 0), P(-math.sin(b), math.cos(b), 0), (44, 24, 46), W.BLUE if m % 5 == 0 else RINGC, PR, 446, 1130) for m in range(15) for b in [math.tau * m / 15]]; ball(c + UP * 178, P(46, 46, 46), W.BLUE, "and that is the diamond and it is glass", 24, 13, None, None)
    PS = "those are the shiny ones, there are screws and there is silver paper"; PD = "those are the same ones and they are dull"
    for g in range(16): a = g * 2.4; r = 34 * math.sqrt(g); [rod(P(x + math.cos(a) * r, FY + 20 + 0.4 * (130 - r), z + math.sin(a) * r), P(x + math.cos(a) * r + 16 * math.cos(g), FY + 78 + 0.5 * (130 - r), z + math.sin(a) * r + 16 * math.sin(g)), 22, C, Q, 40) for x, z, C, Q in ((-520, -520, RINGC if g % 3 else W.BLUE, PS), (480, -560, PIE if g % 3 else NUT, PD))]
    PN = "and those are the nuts and she likes those"; [ball(P(170 + 62 * i + 31 * (r % 2) + 0, FY + 44 + 54 * r, -750 + 30 * (i % 2)), P(29, 32, 29), NUT, PN, 18, 12, None, None) for r in range(4) for i in range(4 - r)]
    # those are the people behind the hedge, and that is the hedge
    PH = "that is the hedge and they are behind it"; PO = "those are the people who wanted to be fair to her"
    for g in range(13): a = math.radians(-26 + 19.4 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); [fill(w, o * 760 + UP * (FY + 50 + 66 * m) + s_ * (u + 30 * (m % 2)), -o, UP, (60, 50, 60), NUT if (m + g) % 3 else W.BLUE, PH, 446, 1130) for m in range(3) for u in (-70, 0, 70)]
    for g in range(6): a = math.radians(0 + 36 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * 850 + UP * (FY + 14); hd(c + UP * 300, 58, -o, W.BLUE, (RINGC, PIE, NUT)[g % 3], PO); rod(c + UP * 20, c + UP * 230, 60, (RINGC, NUT, PIE)[g % 3], PO, 60, 7)

    floors.lay(w, "furrows", FY - 6, "and that is the field", RINGC, NUT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is her eye and it is on the ring", "and that is her beak and there is not a spoon in it", "and that is the diamond and it is glass", "that is the ring and she did not want it", "and those are the nuts and she likes those")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bird": eye([-60, 160, -1950], [0, 60, 0], 98),
    "ring": eye([0, -330, -1850], [-40, -600, -720], 56),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Druse", "membrane": "Gaslights", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colinus", "Mass", 4), ("Helix", "Charge", 4), ("OrchidMantis", "Time", 4), ("Meleagris", "Space", 4), ("StagBeetle", "Mass", 4))]
HIVES = []
