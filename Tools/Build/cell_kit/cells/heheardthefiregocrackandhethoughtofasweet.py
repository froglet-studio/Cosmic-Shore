"""After three. One. Two. You are not pulling. PULL.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "heheardthefiregocrackandhethoughtofasweet"
SEED = 4213
NAME = "There Is a Hat in It and a Joke and Nobody Laughs at It"
DESCRIPTION = "There was a man and he made sweets, and he wrapped them up in a twist of paper, and he put a little love letter in. And nobody was buying them any more. And it was winter, and he was sitting by the fire, and he was sad, and the log went CRACK. And he jumped. And he said, that is what it wants. And it took him two years to make the bang, and he did it in the kitchen. And it got bigger, because you cannot fit a bang in a sweet. And then the sweet fell out, and there was a present. And his boy put the hat in. And so now it is a big one, it is as long as the street, and there is granny on that end and there is uncle on that end, and they have got their feet against the skirting board. And everybody has crossed their arms. And you have to shut one eye. And it goes BANG and there is a smell. And there is a tiny pair of scissors. And there is a hat, and it is too big, and it goes over granny's glasses, and you are not allowed to take it off till it is dark. And somebody reads it out. And it says, what do you get if you cross a snowman with a vampire. And they all go, ohhh. And that is what it is for."
SUBJECT = "Christmas cracker, Tom Smith's crackle inspired by a log fire, bon-bons, paper hats, snap"
ORIGIN = {
    "maker": "the bang, it is still in there",
    "today": "after three, creak, BANG, oh, groan",
    "needs": "the tiny scissors",
}
PAPER, HATS, GOLD = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    hd = on(w, "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the cracker, it is as long as the street, the core is the bang, that is where it has come open, and those are the frilly ends
    FY = -800; PC = "that is the cracker and it is as long as the street"
    for g in range(13):
        x = (g - 6) * 78; R = 580 if abs(g - 6) < 6 else 540; n = int(math.tau * R / 88)
        for i in range(n):
            a = math.tau * (i + 0.5 * (g % 2)) / n; o = P(0, math.sin(a), math.cos(a)); q = P(x, 20, 0) + o * R; jag = 330 + 70 * math.sin(5 * a) + 46 * math.sin(11 * a)
            if (o[2] < -0.42 and abs(x) < jag) or not 505 < np.linalg.norm(q) < 1080: continue
            fill(w, q, o, X, (math.tau * R / n * 0.92, 15, 73), W.BLUE if (3 * i + g) % 14 == 0 else GOLD if abs(g - 6) in (4, 5) else HATS if (i + g) % 6 == 0 else PAPER, PC, 446, 1130)
    PE = "and that is the frilly end"
    for e in (-1, 1):
        for (g, (x, R)) in enumerate(((548, 330), (610, 190), (676, 170), (742, 260), (808, 350), (872, 430))):
            n = max(8, int(math.tau * R / 84)); [fill(w, P(e * x, 20, 0) + o * RR, W.unit(o - X * e * (0.9 if g > 2 else -0.9 if g < 1 else 0)), W.unit(X * e + o * (1.1 if g > 2 else 0)), (math.tau * R / n * 0.88, 14, 82), W.BLUE if (g == 5 and i % 2) else GOLD if g in (1, 2) else HATS if g == 5 else PAPER, PE, 446, 1130) for i in range(n) for a in [math.tau * (i + 0.5 * (g % 2)) / n] for o in [P(0, math.sin(a), math.cos(a))] for RR in [R * (1 + 0.09 * math.sin(6 * a) * (g > 2))] if np.linalg.norm(P(e * x, 20, 0) + o * RR) < 1080]
    PB = "that is the bang and there is a smell"
    for i in range(26):
        a = math.tau * i / 26; L = 5 if i % 2 else 3; o = W.unit(P(math.cos(a), math.sin(a), -0.75)); 
        for g in range(L): q = o * (520 + 64 * g); fill(w, q, W.unit(np.cross(o, Z)), o, (38 - 6 * g, 16, 59), W.BLUE if g == L - 1 else GOLD if i % 2 else HATS, PB, 446, 1130) if abs(q[0]) > 0 and q[1] > -430 else None
    # that is granny and she is pulling, that is uncle, that is the joke, that is the tiny scissors, and everybody has got a hat on
    PG = "that is granny and she has got her feet on the skirting board"; PU = "that is uncle and he is not pulling"
    for (e, C, nm, lg) in ((-1, HATS, PG, True), (1, PAPER, PU, False)):
        c = P(e * 640, FY + 10, -330); f = P(-e, 0, 0); lean = W.unit(UP - f * 0.45); man(w, c, lean, W.unit(f + UP * 0.45), C, 1.9, ((0.9, 1.9), (0.9, 1.7)), 0.4, part=nm); h = c + lean * 372; hd(h, 54, f, W.BLUE, GOLD, nm, lg); [fill(w, h + UP * (52 + 13 * (g % 2)) + P(math.cos(b), 0, math.sin(b)) * 54, P(math.cos(b), 0, math.sin(b)), UP, (32, 12, 46 + 26 * (g % 2)), GOLD if g % 2 else HATS, nm, 446, 1130) for g in range(10) for b in [math.tau * g / 10]]
    PJ = "that is the joke and nobody laughed"; [fill(w, P(-90 + 62 * u, FY + 120 + 52 * v, -800 - 14 * math.sin(u)), W.unit(P(0.2 * math.cos(u), 0.2, -1)), X, (47, 12, 57), W.BLUE if v in (0, 2) and u in (1, 2, 3) else GOLD, PJ, 446, 1130) for u in range(5) for v in range(3)]
    PS = "and that is the tiny scissors"; q = P(300, FY + 40, -760); [fill(w, q + d * (24 + 40 * g), UP, d, (17, 14, 38), W.BLUE, PS, 446, 1130) for e in (-1, 1) for d in [W.unit(P(0.35 * e, 0, -1))] for g in range(3)]; [fill(w, q + P(e * 38 + 24 * math.cos(b), 0, 58 + 24 * math.sin(b)), UP, P(-math.sin(b), 0, math.cos(b)), (13, 14, 17), HATS, PS, 446, 1130) for e in (-1, 1) for g in range(8) for b in [math.tau * g / 8]]

    for i in range(15):
        a = math.radians(2 + (178 - (2)) * i / max(1, 15 - 1)); c = P(math.cos(a) * 760, FY + 10, math.sin(a) * 760); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (HATS, PAPER)[i % len((HATS, PAPER))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.45, ((0.9, 1.5), (0.9, 1.5)), 0.15, part="those are everybody and they have crossed their arms and got a hat on"); hd(c + UP * 1.45 * 196, 27 * 1.45, W.unit(f + UP * 0.3), W.BLUE, ((GOLD, GOLD))[(i + 1) % len(((GOLD, GOLD)))], "those are everybody and they have crossed their arms and got a hat on", i % 3 == 0)

    floors.lay(w, "harlequin", FY - 6, "that is the carpet", HATS, GOLD)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is granny and she has got her feet on the skirting board", "that is uncle and he is not pulling", "that is the joke and nobody laughed", "and that is the tiny scissors")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cracker": eye([-60, 160, -1950], [0, 20, 0], 92),
    "joke": eye([-40, -360, -1980], [0, -600, -720], 52),
    "granny": eye([-1550, 60, -1150], [-300, -200, -80], 66),
}
PARTS = {"nucleus": "Candles", "membrane": "Gaslights", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GlacierMouse", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Mass", 4), ("Pseudobiceros", "Charge", 4), ("Pteridophora", "Space", 4), ("Bear", "Mass", 2), ("Macaw", "Time", 3))]
HIVES = []
