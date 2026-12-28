"""Do not look. Everybody has turned round. TURN ROUND.
"""
import math

import numpy as np

from figures import fill, man, on, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "everybodyfacedthebackofthelifttoseeifhewould"
SEED = 4281
NAME = "He Took His Hat Off Because They All Took Their Hats Off"
DESCRIPTION = "There was a man and he only wanted the fifth floor. And he got in the lift, and he turned round and he looked at the door, because that is what you do. And then a lady got in. And she did not turn round. And she stood with her back to the door. And a man got in, and he did it as well. And there were four of them. And they were all looking at the back wall, and there was nothing on it. And he looked at the wall. And he looked at them. And he scratched his nose. And he looked at his watch, and he was pretending. And then he turned a little bit. And he turned a little bit more. And then he was facing the back! And he looked ever so pleased. And on the third floor they all turned to the side. And he turned to the side. And they put their hats on. And he put his hat on. And there was a camera behind the wall, and there was a man behind the camera with a hankie in his mouth. And the doors opened, and it was the fifth floor. And he went out backwards."
SUBJECT = "Face the rear lift experiment, Candid Camera 1962, conformity, everybody in the lift turns to face the back"
ORIGIN = {
    "maker": "a man who only wanted the fifth floor",
    "today": "do not look at them",
    "needs": "the third floor",
}
BRASS, WALL, COATS = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    disc, hd, spin = on(w, "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the lift and that is the back of it, there is nothing on it at all, and the core is the lamp
    FY = -800; PW = "that is the back of the lift and there is nothing on it"
    for i in range(13):
        for j_ in range(13):
            x, y = (i - 6) * 104, (j_ - 6) * 104 + 20
            if math.hypot(x, y) > 860 or (i, j_) == (8, 8): continue
            fill(w, P(x, y, 560), P(0, 0, -1), UP, (97, 18, 97), W.BLUE if i in (3, 9) else BRASS if j_ == 3 else WALL, PW, 446, 1130)
    [fill(w, P(208 + 52 * math.cos(b), 228 + 52 * math.sin(b), 540), P(0, 0, -1), P(-math.sin(b), math.cos(b), 0), (18, 18, 40), BRASS, "and that is where the camera is", 446, 1130) for m in range(8) for b in [math.tau * m / 8]]
    # those are the doors and that is the clock that says which floor
    PD = "those are the doors and they have opened"
    for e in (-1, 1):
        for i in range(4):
            for j_ in range(11):
                q = P(e * (620 + 84 * i), -610 + 112 * j_, -330 + 30 * i)
                if np.linalg.norm(q) < 1090: fill(w, q, W.unit(P(-e * 0.35, 0, -1)), UP, (78, 20, 106), W.BLUE if i == 0 else BRASS if j_ in (0, 5, 10) or i == 3 else WALL, PD, 446, 1130)
    PN = "and that is the hand and it says five"
    for m in range(25): b = math.radians(18 + 6 * m); [fill(w, P(math.cos(b) * r, math.sin(b) * r + 60, -400), P(0, 0, -1), P(-math.sin(b), math.cos(b), 0), (30 if r > 700 else 44, 24, r * 0.105 * 0.92), BRASS if r > 700 else W.BLUE if m % 3 == 0 else COATS, "that is the clock for the floors", 446, 1130) for r in (740, 640)]
    b = math.radians(62); [fill(w, P(math.cos(b) * r, math.sin(b) * r + 60, -440), P(0, 0, -1), P(math.cos(b), math.sin(b), 0), (52 - (r - 420) * 0.13, 22, 50), BRASS, PN, 446, 1130) for r in range(500, 780, 54)]; [disc(P(math.cos(math.radians(a)) * 830, math.sin(math.radians(a)) * 830 + 60, -400), P(0, 0, -1), 34, COATS if a != 62 else BRASS, "that is the clock for the floors", 22, 14) for a in (30, 46, 62, 78, 94, 110, 126, 142)]
    # those are all the people and that is their backs, and that is him and he is turning round
    PP = "those are the people and they are all looking at the back"
    for g, (x, z, k) in enumerate(((-420, -560, 2.3), (-560, -200, 2.2), (-440, 160, 2.1), (-150, 420, 2.1), (180, 420, 2.1), (450, 170, 2.1), (580, -190, 2.2), (440, -560, 2.3))):
        c = P(x, FY + 10, z); C = (COATS, W.BLUE, COATS, BRASS)[g % 4] if g % 4 != 1 else WALL; spin(c, [(0, 100), (150, 86), (300, 100), (340, 60)], PP, lambda m, a, i, C=C: BRASS if m == 1 and i % 6 == 0 else C, 46, 13); h = c + UP * 408; hd(h, 58, Z, W.BLUE, (WALL, COATS)[g % 2], PP); spin(h + UP * 34, [(0, 94), (3, 56), (62, 50), (64, 8)], "and those are their hats", lambda m, a, i, C=C: W.BLUE if m == 1 else C, 32, 12)
    PM = "that is him and he is turning round a little bit"; c = P(-20, FY + 10, -770); f = W.unit(P(0.95, 0, 0.1)); s_ = np.cross(UP, f); man(w, c, UP, f, BRASS, 2.0, ((0.2, 0.2), (0.7, 1.2)), 0.0, part=PM); h = c + UP * 392; hd(h, 57, W.unit(P(0.6, 0, -0.8)), W.BLUE, COATS, PM); spin(h + UP * 88, [(0, 92), (3, 56), (62, 50), (64, 8)], "and that is his hat and he is taking it off", lambda m, a, i: W.BLUE if m == 1 else BRASS, 32, 12)

    floors.lay(w, "herringbone", FY - 6, "and that is the floor and it says the name of the shop", COATS, BRASS)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is him and he is turning round a little bit", "and that is his hat and he is taking it off", "and that is the hand and it says five", "and that is where the camera is")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "backs": eye([-60, 160, -1950], [0, 20, 0], 94),
    "him": eye([0, -300, -1850], [0, -540, -760], 54),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Lightship", "membrane": "Tracery", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tapirus", "Charge", 2), ("Greyhound", "Time", 4), ("Harvestman", "Mass", 4), ("Earwig", "Space", 4), ("WeaverBird", "Time", 4))]
HIVES = []
