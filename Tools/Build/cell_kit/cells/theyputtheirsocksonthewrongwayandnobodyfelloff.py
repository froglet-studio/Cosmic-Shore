"""Not under your shoes. Over. OVER your shoes.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyputtheirsocksonthewrongwayandnobodyfelloff"
SEED = 4289
NAME = "She Had a Clip Board and She Counted Who Went Over"
DESCRIPTION = "There is a town at the bottom of the world and it is all hills, and the hills are ever so steep. And in the winter there is ice. And everybody goes to work like a penguin, and they hold on to the hedge. And there was an old lady and she knew what to do. And she put her socks on over her shoes. And everybody laughed. And so there were some doctors, and they stood at the bottom of the hill with a clip board. And they had got a big bag of socks, and they were all odd ones. And they said to people, would you like some socks. And some people got some, and some people did not, and it was a coin that said. And then they went down. And you had to say how slippy it was. And there was a man with a brief case and he had got a pink one and a stripy one. And he walked down as if it was summer. And there was a lady with no socks on her shoes and she went the whole way down sitting up. And it worked! It really did. And one of them did not want to take them off, and he wore them to a meeting. And they gave them a prize. And now if you go there and it is frosty then nobody laughs. And there is one sock left on the hedge."
SUBJECT = "Socks over shoes on icy footpaths, Dunedin New Zealand 2009 trial, Ig Nobel physics 2010"
ORIGIN = {
    "maker": "an old lady at the bottom of the world",
    "today": "over, not under",
    "needs": "one more odd one",
}
SOCK, ICE, SHOE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, hd, spin = on(w, "ball", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the sock and it is going over the shoe, and the core is the hole in it
    FY = -800; PS = "that is the sock and it goes over your shoe"
    path = [P(-330, 1000, 160), P(-520, 760, 80), P(-640, 420, 0), P(-660, 60, -40), P(-620, -260, -120), P(-420, -520, -240), P(-60, -640, -330), P(300, -660, -400), P(560, -600, -420)]
    def cr(t):
        t = min(max(t, 0), 0.9999) * (len(path) - 1); i = int(t); u = t - i; a, b, c, d = path[max(0, i - 1)], path[i], path[min(len(path) - 1, i + 1)], path[min(len(path) - 1, i + 2)]; return 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
    N = 36
    for i in range(N):
        a, b = cr(i / N), cr((i + 1) / N); q = (a + b) / 2; d = b - a; L = np.linalg.norm(d); d = d / L; s_ = W.unit(np.cross(d, Z)); b_ = np.cross(d, s_); R = 168 + (24 if i < 3 else 0) - (0 if i < 30 else (i - 29) * 15); st = (i // 3) % 3
        for k in range(16):
            g = math.tau * (k + 0.5 * (i % 2)) / 16; o = s_ * math.cos(g) + b_ * math.sin(g); C = SOCK if 19 <= i <= 23 or i > 31 or i < 3 else (SOCK, W.BLUE, ICE)[st]
            fill(w, q + o * R, o, d, (math.tau * R / 16 * 0.9, 16, L * 0.92), C, PS, 446, 1130)
    ball(cr(0.995), P(90, 100, 90), SOCK, PS, 38, 14, None, None)
    PO = "and that is the other one and it is odd"; pb = [P(770, 560, 60), P(700, 300, 0), P(690, 60, -60), P(740, -130, -160), P(860, -230, -300)]; tube(w, pb, [96, 90, 92, 88, 70], SHOE, PO, 13, 58, bands=lambda t, i: W.BLUE if (int(t * 14) + i) % 4 == 0 else SHOE)
    # that is the hill, it is ever so steep and it is all ice, and that is a lady and she is sitting up
    PH = "that is the hill and it is ever so steep"
    for i in range(9):
        for j_ in range(13):
            q = P(120 + (i - 4) * 92, 0, 0); t = j_ / 12; a = math.radians(200 - 0 * t); y = 560 - 1180 * t; z = 640 - 0 * t; q = P((i - 4) * 100, y, 760 - 330 * abs(t - 0.5) * 1.0)
            if 520 < np.linalg.norm(q) < 1090: fill(w, q, W.unit(P(0, 0.5, -1)), W.unit(P(0, 1, 0.5)), (92, 18, 92), W.BLUE if (i * 2 + j_ * 3) % 7 == 0 else ICE, PH, 446, 1130)
    PW = "those are the ones with socks and they are walking as if it is summer"; PN = "and those are the ones with no socks"
    for g in range(9):
        a = math.radians(-16 + 26.5 * g); c = P(math.cos(a) * 790, FY + 14, math.sin(a) * 770); f = P(-math.sin(a), 0, math.cos(a)); sock = g % 2 == 0; u_ = UP if sock else W.unit(UP - f * 0.75); C = (SHOE, ICE, SOCK)[g % 3]; man(w, c + (0 if sock else 1) * UP * 30, u_, f, C, 1.6, ((0.2, 0.2), (0.2, 0.2)) if sock else ((0.6, 1.5), (0.6, 1.5)), 0.5, part=PW if sock else PN); hd(c + (0 if sock else 1) * UP * 30 + u_ * 314, 45, f, W.BLUE, (SOCK, SHOE, ICE)[g % 3], PW if sock else PN)
    PM = "that is the man with the brief case and he has got a pink one and a stripy one"; c = P(-250, FY + 14, -770); f = W.unit(P(0.8, 0, -0.6)); s_ = np.cross(UP, f); man(w, c + UP * 8, UP, f, SHOE, 1.85, ((0.1, 0.1), (0.1, 0.1)), 0.5, part=PM); hd(c + UP * 372, 52, f, W.BLUE, SHOE, PM); spin(c + UP * 402, [(0, 84), (3, 50), (58, 46), (60, 8)], PM, lambda m, a, i: W.BLUE if m == 1 else SHOE, 30, 12); [fill(w, c + s_ * (-116) + UP * (90 + 44 * j_) + f * i * 44, s_, f, (40, 34, 41), ICE if j_ else W.BLUE, "and that is his brief case", 446, 1130) for i in (-1, 0, 1) for j_ in (0, 1)]
    PD = "that is the doctor and she has got a clip board and a bag of socks"; c = P(210, FY + 14, -790); f = W.unit(P(-0.6, 0, -0.8)); s_ = np.cross(UP, f); man(w, c, UP, f, W.BLUE, 1.75, ((0.9, 0.4), (0.9, 0.4)), 0.0, part=PD); hd(c + UP * 343, 50, f, W.BLUE, SOCK, PD, 0.8); q = c + f * 120 + UP * 216; [fill(w, q + s_ * i * 42 + UP * j_ * 44, W.unit(-f + UP * 0.9), s_, (41, 12, 39), ICE if j_ == 1 else SHOE, PD, 446, 1130) for i in (-0.5, 0.5) for j_ in (-1, 0, 1)]
    spin(P(400, FY + 14, -700), [(0, 80), (70, 96), (130, 70)], "and that is the bag of socks", lambda m, a, i: SHOE, 36, 12); [tube(w, [P(400, FY + 130, -700) + P(math.cos(b) * 30, 0, math.sin(b) * 30), P(400, FY + 190, -700) + P(math.cos(b) * 74, 0, math.sin(b) * 74), P(400, FY + 150, -700) + P(math.cos(b) * 124, 0, math.sin(b) * 124)], [19, 18, 16], C, "and that is the bag of socks", 7, 34) for C, b in ((SOCK, 0.4), (ICE, 1.9), (W.BLUE, 3.3), (SOCK, 4.8))]

    floors.lay(w, "floes", FY - 6, "and that is the bottom of the hill", SHOE, SOCK)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the man with the brief case and he has got a pink one and a stripy one", "and that is his brief case", "that is the doctor and she has got a clip board and a bag of socks", "and that is the bag of socks")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sock": eye([-60, 160, -1950], [0, 40, 0], 98),
    "case": eye([0, -330, -1850], [0, -560, -760], 54),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Dice", "membrane": "Knotwork", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pseudobiceros", "Mass", 4), ("Aphrodita", "Time", 4), ("Casuarius", "Charge", 2), ("Caprella", "Space", 4), ("Badger", "Time", 4))]
HIVES = []
