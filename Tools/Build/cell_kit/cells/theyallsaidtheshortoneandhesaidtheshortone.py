"""It is THAT one. It is obviously that one. Is it?
"""
import math

import numpy as np

from figures import fill, man, on, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyallsaidtheshortoneandhesaidtheshortone"
SEED = 4286
NAME = "He Could See It Was the Long One and He Went Quite Pink"
DESCRIPTION = "There were some lines on a card. And there was a line on another card, and you had to say which one was the same. And it was easy. It was so easy that you would think that it was a trick. And there were eight men at a table, and seven of them were in on it. And he was number seven and he did not know. And the first man said, two. And it was two. And everybody said two. And he thought, this is a bit boring. And then there was another card, and it was three, anybody could see that it was three. And the first man said, one. And he laughed. And the next man said, one. And the next man said, one. And he stopped laughing. And he leaned over the table. And he shut one eye. And he took his glasses off and gave them a wipe. And they said, one, one, one. And it was his turn. And they were all looking at him, and nobody was being horrible. And it was ever so quiet. And he said, one. And then they told him. And he said, oh, thank goodness. And there was another man, and he was sitting there all by himself, and he said, no, it is three. And his voice went all high. And if there is just one other person who says three then you can say it as well."
SUBJECT = "Solomon Asch line length experiment 1951, seven actors give the wrong answer, conformity"
ORIGIN = {
    "maker": "seven men who were in on it",
    "today": "one. one. one.",
    "needs": "somebody else to say three",
}
CARD, SUIT, LINE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, hd = on(w, "ball", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # those are the lines, you can see which one it is, and the core is him and he has gone pink
    FY = -800; PL = "that is the line and you have to say which one is the same"; PC = "and that is the card"
    def line(x, y0, y1, z, C, wd=92):
        n = round((y1 - y0) / 78); [fill(w, P(x + wd * 0.5 * a, y0 + (y1 - y0) * (m + 0.5) / n, z), P(0, 0, -1), UP, (wd * 0.46, 54, (y1 - y0) / n * 0.93), W.BLUE if (m * 2 + a) % 9 == 0 else C, PL, 446, 1130) for m in range(n) for a in (-0.5, 0.5)]
    line(-680, -560, 420, -150, LINE)
    for x, y1, nm in ((480, -120, 1), (640, -60 + 170, 2), (800, 420, 3)):
        line(x, -560, y1, -150 + 0.2 * (x - 480), LINE, 84); q = P(x, -640, -160 + 0.2 * (x - 480)); [fill(w, q + P((m - (nm - 1) / 2) * 34, 0, 0), P(0, 0, -1), UP, (22, 24, 66), SUIT, "and those are the numbers", 446, 1130) for m in range(nm)]
    for x0, n in ((-680, 4), (640, 8)):
        for i in range(n):
            for j_ in range(14):
                q = P(x0 + (i - (n - 1) / 2) * 70, -470 + 82 * j_, 60 + abs(x0 + (i - (n - 1) / 2) * 70) * 0.05)
                if np.linalg.norm(q) < 1095 and np.linalg.norm(q) > 470: fill(w, q, P(0, 0, -1), UP, (65, 16, 77), CARD if (i * 3 + j_) % 7 else W.BLUE, PC, 446, 1130)
    # those are the men and they are all in on it, and that is him, and that is the one who says three
    PM = "those are the men and they all say one"
    for g in range(9):
        a = math.radians(-14 + 26 * g); r = 700; c = P(math.cos(a) * r, FY + 14, math.sin(a) * r); f = P(-math.cos(a) * 0.4, 0, -1); f = W.unit(f); C = SUIT if g % 3 else CARD; man(w, c, UP, f, C, 2.0, ((0.3, 1.5), (0.1, 0.1)), 0.0, part=PM); hd(c + UP * 392, 56, f, W.BLUE, (CARD, LINE, SUIT)[g % 3], PM); s_ = np.cross(UP, f); q = c + UP * 440 - s_ * 104; [fill(w, q + UP * 40 * m, f, UP, (24, 20, 37), W.BLUE, "and that is one finger", 446, 1130) for m in range(3)]
    PH = "that is him and he can see that it is the long one"; c = P(-90, FY + 14, -780); f = W.unit(P(-0.25, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, LINE, 1.9, ((0.8, 1.1), (0.5, 0.2)), 0.0, part=PH); h = c + UP * 372; hd(h, 58, W.unit(f - s_ * 0.3), W.BLUE, SUIT, PH); [[fill(w, h + f * 72 + s_ * e * 27 + (s_ * math.cos(b) + UP * math.sin(b)) * 21, f, -s_ * math.sin(b) + UP * math.cos(b), (11, 12, 18), SUIT, "and those are his glasses and he gave them a wipe", 446, 1130) for m in range(6) for b in [math.tau * m / 6]] for e in (-1, 1)]; [ball(h + s_ * e * (66 + 13 * m) + UP * (30 - 34 * m), P(12, 17, 12), CARD, "and he is quite hot", 11, 11, None, None) for e in (-1, 1) for m in range(3)]
    PT_ = "and that is the other one and he said it is three"; c = P(250, FY + 14, -770); f = W.unit(P(0.5, 0, -0.8)); s_ = np.cross(UP, f); man(w, c, UP, f, CARD, 1.75, ((0.6, 1.4), (0.1, 0.1)), 0.0, part=PT_); hd(c + UP * 343, 52, f, W.BLUE, LINE, PT_); q = c + UP * 420 - s_ * 96; [fill(w, q + UP * 26 + s_ * (m - 1) * 30, f, W.unit(UP + s_ * (m - 1) * 0.3), (20, 18, 52), W.BLUE, PT_, 446, 1130) for m in range(3)]

    floors.lay(w, "planks", FY - 6, "and that is the floor and it is ever so quiet", SUIT, LINE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is him and he can see that it is the long one", "and those are his glasses and he gave them a wipe", "and he is quite hot", "and that is the other one and he said it is three", "and those are the numbers")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "lines": eye([-60, 160, -1950], [0, 0, 0], 98),
    "him": eye([0, -330, -1850], [0, -540, -760], 52),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Signals", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "SpiderLily", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Centrocercus", "Time", 4), ("Tiger", "Space", 2), ("Parasaurolophus", "Mass", 2), ("Opisthocomus", "Charge", 4), ("Lyrebird", "Mass", 4))]
HIVES = []
