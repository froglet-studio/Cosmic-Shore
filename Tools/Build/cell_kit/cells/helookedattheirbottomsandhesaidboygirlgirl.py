"""Boy. Girl. Girl. Boy. Girl. Boy. Do not talk to me.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "helookedattheirbottomsandhesaidboygirlgirl"
SEED = 4191
NAME = "He Does Not Know How He Knows and He Is Never Wrong"
DESCRIPTION = "It is a day-old chick and it is yellow and it goes cheep. And is it a boy or is it a girl. And you do not know. And its mummy does not know. But he knows. And he picks it up and he turns it over and he has a look and he goes, girl, and she goes in that box, and he has already got the next one. And it is a thousand an hour. And he has got a lamp very close and a clip on his nose. And there was a school for it, and it was in Japan, and it took two years. And nobody can tell you how. The teacher stands behind you, and you say, boy, and he says, no. And you say, girl, and he says, yes. And that is the lesson. And then one day you just know. And you say, but how, and he says, eat your dinner. And clever people came and they wrote books about it, because there is a thing you can know and you cannot say it. And there is a river of them, all yellow. And there is one that is a duck. And he stopped. And he looked at it for a long time."
SUBJECT = "Chick sexing, Zen-Nippon school, a thousand chicks an hour, knowing without knowing how"
ORIGIN = {
    "maker": "the lamp, it is so he can see",
    "today": "cheep cheep cheep, girl, boy, girl, cheep",
    "needs": "two more boxes",
}
BOYS, CHICK, GIRLS = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, hd = on(w, "ball", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the belt and it goes round and round, those are the chicks, they are a day old, the core is his lamp
    FY = -800; PB = "that is the belt and it is a thousand an hour"; PC = "those are the chicks and they are a day old"; ax = W.unit(P(0.12, 0.9, -0.42)); e1 = W.unit(np.cross(ax, Z)); e2 = np.cross(ax, e1)
    def chick(c, u, f, k, C, part):
        ball(c + u * 34 * k, P(34, 34, 34) * k, C, part, 21 * k, 13, None, None); h = c + u * 78 * k + f * 16 * k; ball(h, P(25, 25, 25) * k, C, part, 17 * k, 12, None, None); fill(w, h + f * 32 * k, f, u, (15 * k, 13 * k, 13 * k), W.BLUE, part, 446, 1130); s_ = np.cross(u, f); [fill(w, h + f * 20 * k + s_ * e * 19 * k + u * 9 * k, W.unit(f + s_ * e), u, (11, 11, 13), W.BLUE, part, 446, 1130) for e in (-1, 1)]; [fill(w, c + u * 40 * k + s_ * e * 39 * k - f * 8 * k, W.unit(s_ * e + u * 0.3), f, (24 * k, 11, 36 * k), C, part, 446, 1130) for e in (-1, 1)]
    for i in range(29):
        a = math.tau * i / 29; o = e1 * math.cos(a) + e2 * math.sin(a); t = W.unit(np.cross(ax, o)); c = o * 742 + ax * 22; chick(c + o * 40 * (-1) ** i, ax, W.unit(t + o * 0.5 * math.sin(2.7 * i)), 1.35 + 0.15 * (i % 3), CHICK, PC)
    for i in range(52):
        a = math.tau * i / 52; o = e1 * math.cos(a) + e2 * math.sin(a); t = np.cross(ax, o)
        for r in range(3): fill(w, o * (658 + 84 * r) - ax * 12, ax, t, (79, 22, (658 + 84 * r) * math.tau / 52 * 0.92), W.BLUE if i % 4 == 0 else BOYS if r == 0 else GIRLS if r == 2 else (BOYS, GIRLS)[i % 2], PB, 446, 1130)
        for (r, C) in ((602, BOYS), (882, GIRLS)): fill(w, o * r + ax * 18, o, t, (74, 15, r * math.tau / 52 * 0.92), W.BLUE if i % 4 == 2 else C, PB, 446, 1130)
    # that is him, that one is a duck, that is the boy box and that is the girl box, and that is the lady who says no
    PM = "that is him and he has never been wrong"; c = P(-60, FY + 10, -700); f = P(0, 0, -1); man(w, c, UP, f, GIRLS, 1.9, ((0.9, 1.9), (0.9, 1.9)), 0.0, part=PM); hd(c + UP * 372, 52, f, W.BLUE, BOYS, PM, False)
    chick(P(-60, FY + 262, -850), UP, P(1, 0, 0), 1.5, CHICK, "and that one is a duck"); fill(w, P(50, FY + 372, -850), P(0, 1, 0), X, (40, 14, 40), GIRLS, "and that one is a duck", 446, 1130)
    for (e, C) in ((-1, BOYS), (1, GIRLS)):
        PX = "that is the box for the boys" if e < 0 else "and that is the box for the girls"; b = P(e * 400 - 20, FY + 10, -560)
        [fill(w, b + o * 118 + np.cross(UP, o) * (u - 1) * 80 + UP * (38 + 76 * r), o, UP, (75, 18, 71), W.BLUE if (r == 1 and u == 1) else C, PX, 446, 1130) for o in (X, -X, Z, -Z) for u in range(3) for r in range(2)]
        [chick(b + P(60 * math.cos(2.1 * n), 84 + 12 * (n % 2), 60 * math.sin(2.1 * n)), UP, P(math.cos(1.3 * n), 0, math.sin(1.3 * n)), 1.3, CHICK, PX) for n in range(3)]
    PL = "that is the lady and she stands behind you and she says no"; c = P(180, FY + 10, -640); f = W.unit(P(-1, 0, -0.3)); man(w, c, UP, f, BOYS, 1.75, ((0.2, 0.3), (0.9, 2.0)), 0.0, part=PL); hd(c + UP * 343, 48, f, W.BLUE, GIRLS, PL, True)

    for i in range(30):
        a = math.radians(-15 + (200 - (-15)) * i / max(1, 30 - 1)); c = P(math.cos(a) * 700, FY + 10, math.sin(a) * 700); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (GIRLS, BOYS)[i % len((GIRLS, BOYS))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.4, ((0.6, 1.6), (0.6, 1.6)), 0.15, part="and those are the ones who are at the school"); hd(c + UP * 1.4 * 196, 27 * 1.4, W.unit(f + UP * 0.3), W.BLUE, (GIRLS, BOYS)[(i + 1) % len((GIRLS, BOYS))], "and those are the ones who are at the school", i % 3 == 0)

    floors.lay(w, "plots", FY - 6, "that is the floor and there is a bit of straw", BOYS, CHICK)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is him and he has never been wrong", "and that one is a duck", "those are the chicks and they are a day old")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "belt": eye([-60, 160, -1950], [0, 20, 0], 92),
    "him": eye([-20, -380, -1980], [-20, -600, -700], 42),
    "over": eye([-900, 1150, -1300], [0, 0, 0], 74),
}
PARTS = {"nucleus": "Gears", "membrane": "Birdcages", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Shoebill", "Charge", 4), ("Cygnus", "Space", 4), ("Catfish", "Mass", 4), ("Argyroneta", "Time", 4), ("Anhinga", "Charge", 4))]
HIVES = []
