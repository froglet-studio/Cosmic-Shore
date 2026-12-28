"""Shut the shutter. No, shut it. Now look at the wall.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "heletinonebitofsunandittookupthewholewall"
SEED = 4324
NAME = "He Put a Second One After It and It Went White Again"
DESCRIPTION = "And there was a plague, and so he had to go home from college to his mother's. And he had got a bit of glass from the fair, with three sides, and it was a toy. And he shut himself up in the bedroom, and he shut the shutters, and it was as black as a cupboard. And he made a hole. It was only as big as a pea. And the sun came in at the hole like a stick, all white. And he held the glass in it. And it went across the room and it opened out! And on the far wall it was red, and then it was orange, and there was yellow and green and blue, and a purple one that you could hardly see. And it was as long as a person lying down. And everybody said, it is the glass that puts the colours in. And so he got another one, and he put it upside down, and he sent them all through that. And they went in as colours and they came out white. And so they were in there all the time! And they are in everything. And his mother called up that it was dinner. And he said, in a minute, and it was dark when he said it."
SUBJECT = "Isaac Newton 1666 at Woolsthorpe, a prism in a ray from a hole in the shutter splits sunlight into colours, a second prism makes it white"
ORIGIN = {
    "maker": "somebody who had been sent home from college",
    "today": "a hole as big as a pea",
    "needs": "a toy from the fair",
}
WALL, GLASSC, SUN = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    rod, disc, hd, spin = on(w, "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the glass and it has got three sides, and the core is where it happens
    FY = -800; PG = "that is the glass and it was a toy"; T = [P(0, 930, 0), P(-850, -530, 0), P(850, -530, 0)]
    for k in range(3):
        a, b = T[k], T[(k + 1) % 3]; d = W.unit(b - a); L = np.linalg.norm(b - a); out = W.unit((a + b) / 2 - P(0, -60, 0)); n = round(L / 80)
        for i in range(n):
            for z in (-1, 0, 1): fill(w, a + d * L * (i + 0.5) / n + P(0, 0, z * 74), out if z else P(0, 0, -1), d, (66, 24, 72), W.BLUE if (i + z) % 5 == 0 else GLASSC, PG, 446, 1130)
    # that is the sun coming in at the hole, and there it goes, all of it
    PS = "that is the one bit of sun and it is white"; a, b = P(-1010, 380, -60), P(-430, 120, -110); d = b - a; L = np.linalg.norm(d); [fill(w, a + d * (m + 0.5) / 7, P(0, 0, -1), W.unit(d), (44, 34, L / 7 * 0.95), W.BLUE, PS, 446, 1130) for m in range(7)]
    PH = "that is the shutter and that is the hole as big as a pea"; [fill(w, P(-1000 - 14 * abs(i), 380 + j_ * 78, 30 + i * 70), X, UP, (66, 22, 73), WALL if (i + j_) % 4 else W.BLUE, PH, 446, 1130) for i in range(-3, 4) for j_ in range(-4, 5) if (i, j_) != (-1, 0) and math.hypot(math.hypot(1000, 380 + j_ * 78), 30 + i * 70) < 1115]
    PC = "and there they all are and they were in there all the time"
    for k in range(7):
        t = (k - 3) / 3; a = P(440, 60 - 40 * t, -110); b = P(985 - 40 * t * t, -20 - 430 * t, -110); d = b - a; L = np.linalg.norm(d); C = (SUN, SUN, W.BLUE, GLASSC, GLASSC, WALL, WALL)[k]; [fill(w, a + d * (m + 0.5) / 8, P(0, 0, -1), W.unit(d), (20 + 13 * m, 30, L / 8 * 0.96), C, PC, 446, 1130) for m in range(1, 8) if np.linalg.norm(a + d * (m + 0.5) / 8) < 1100]
    # that is him and he has got the second one, and that is his mother and the dinner, and that is the cat
    PM = "that is him and he has got another one and it is upside down"; c = P(-180, FY + 14, -780); f = W.unit(P(0.6, 0, -0.75)); s_ = np.cross(UP, f); man(w, c, UP, f, WALL, 1.9, ((0.9, 1.1), (0.7, 0.9)), 0.0, part=PM); hd(c + UP * 372, 54, f, W.BLUE, SUN, PM, 1.4); q = c + UP * 300 + f * 160; [rod(q + s_ * x0 * 70 + UP * y0 * 60, q + s_ * x1 * 70 + UP * y1 * 60, 24, GLASSC, "and that is the second one", 40) for x0, y0, x1, y1 in ((-1, 1, 1, 1), (1, 1, 0, -1), (0, -1, -1, 1))]
    PO = "that is his mother and it is dinner"; c = P(330, FY + 14, -710); f = W.unit(P(-0.8, 0.1, -0.5)); spin(c, [(0, 146), (170, 86), (290, 64), (324, 34)], PO, lambda m, a, i: W.BLUE if i % 5 == 0 else SUN, 40, 12); hd(c + UP * 384, 53, f, W.BLUE, W.BLUE, PO); q = c + f * 150 + UP * 230; disc(q, UP, 82, WALL, "and that is the pie and it is getting cold", 38, 13); disc(q + UP * 34, UP, 60, GLASSC, "and that is the pie and it is getting cold", 34, 30)
    PB = "those are his books and he has shut them up as well"
    for g in range(9):
        a = math.radians(-20 + 27.5 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); c = o * 800 + UP * (FY + 14); [fill(w, c + s_ * (i - 2) * 50 + UP * (74 + 12 * ((i * 3 + g) % 4)), s_, UP, (110, 42, 130 + 24 * ((i * 3 + g) % 4)), (WALL, SUN, GLASSC, W.BLUE)[(i + g) % 4], PB, 446, 1130) for i in range(5)]

    floors.lay(w, "planks", FY - 6, "and that is the bedroom floor and it is as black as a cupboard", SUN, WALL)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the one bit of sun and it is white", "and there they all are and they were in there all the time", "and that is the second one", "and that is the pie and it is getting cold", "that is him and he has got another one and it is upside down")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "glass": eye([-60, 160, -1950], [0, 60, 0], 98),
    "pie": eye([0, -330, -1850], [40, -540, -760], 56),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Tracery", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "DevilsClaw", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bactrianus", "Charge", 2), ("Wisp", "Mass", 4), ("Phrynosoma", "Space", 4), ("DesertLocust", "Space", 4), ("Oryx", "Mass", 2))]
HIVES = []
