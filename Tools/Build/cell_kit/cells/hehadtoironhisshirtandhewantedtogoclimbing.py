"""Nearly at the top. Did you bring the iron? Did YOU?
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import land
import room
import things as T
import world as W

KEY = "hehadtoironhisshirtandhewantedtogoclimbing"
SEED = 4181
NAME = "There Was a Crease in It and They Had to Go Back Up"
DESCRIPTION = "It is a mountain, and right at the top there is a man, and he has got a rope on, and he has got an ironing board, and he is doing a collar. And there was a man in Leicester and he came home from work and it was a sunny day and he had a big pile of ironing. And he wanted to go climbing. And he looked at the one and he looked at the other one. And he took the iron out in the garden with a very long wire. And his friend said, what are you doing? And he said, extreme ironing. And then people did it up a tree. And they did it on a rock that sticks out, and they did it in a canoe, and they did it on the back of a cow, and they did it under the sea, there were a hundred and twenty-eight divers and they all ironed at once. And they did it on a motorway when it was shut. And there was one who jumped off a cliff with a bungee, and he did a sleeve on the way down. And you get points for if you are brave and you get points for if it is flat. And people say, that is so silly, you need both, and they say yes. And there is another one, it is a cello. And he puts his shirt on, at the top, and it is lovely and warm. And then he puts his big coat over it. And nobody can see."
SUBJECT = "Extreme ironing, Leicester 1997, ironing board on a mountain summit, world championships, underwater ironing record"
ORIGIN = {
    "maker": "the hot bit, do not touch it",
    "today": "hiss, clink, puff, puff, hiss, flat, boing",
    "needs": "a very long wire",
}
IRON, ROCK, SHIRT = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, hd = on(w, "ball", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the iron, it is as big as a ferry, it is on the top of the mountain, the core is the hot bit, and that is the handle
    FY = -800; PI2 = "that is the iron and they carried it all the way up"
    def turned(v):                                                    # the whole iron lies along the view, so that its side is what you see first
        return np.array([v[2], v[1], -v[0]])

    def laid(p, n, al, size, dom, part):
        fill(w, turned(p), turned(n), turned(al), size, dom, part, 446, 1130)

    def hull(t):  # half the width of the iron, t from 0 at the point to 1 at the back
        return 560 * min(1, (t * 1.5 + 0.02)) ** 0.62
    for r in range(9):
        y = -440 + 90 * r; sh = 1 - 0.045 * r
        for g in range(15):
            t = g / 14; z = -900 * sh + 1560 * sh * t; hw = hull(t) * sh; hw2 = hull(min(1, t + 0.07)) * sh; sl = math.atan2(hw2 - hw, 1560 * sh * 0.07)
            for e in (-1, 1):
                q = P(e * hw, y, z)
                if not 512 < np.linalg.norm(q) < 1085 or (r in (2, 3, 4, 5, 6, 7) and 4 < g < 11 and e > 0): continue
                laid(q, W.unit(P(e * math.cos(sl), 0.1, -math.sin(sl))), W.unit(P(e * math.sin(sl), 0, math.cos(sl))), (85, 16, 98), W.BLUE if r == 0 or (r == 7 and g % 2) else IRON, PI2)
        [laid(P((k_ - 5) * 100 * sh, y, 660 * sh), Z, UP, (92 * sh, 16, 85), W.BLUE if r == 0 else IRON, PI2) for k_ in range(11) if 512 < np.linalg.norm(P((k_ - 5) * 100 * sh, y, 660 * sh)) < 1085]
    [laid(P(x, -490, z), UP, Z, (92, 14, 92), W.BLUE if (x // 100 + z // 100) % 4 == 0 else IRON, "that is the flat bit") for z in range(-800, 700, 100) for x in range(-500, 501, 100) if abs(x) < hull((z + 900) / 1560) - 40 and np.linalg.norm(P(x, -490, z)) > 560]
    HP = [P(0, 420, 480), P(0, 640, 440), P(0, 800, 260), P(0, 840, 0), P(0, 780, -240), P(0, 620, -380), P(0, 460, -400)]; tube(w, [turned(p) for p in HP], [78, 82, 84, 84, 84, 78, 70], SHIRT, "and that is the handle", 9, 88, lambda t, k: W.BLUE if k == 0 else SHIRT, th=14)
    [laid(P(60 * math.sin(0.9 * g) + 40 * g, 380 + 24 * g, 740 + 30 * math.cos(g)), X, W.unit(P(0.5, 0.5, 0.2)), (24, 24, 58), W.BLUE if g % 3 == 0 else ROCK, "that is the wire and it goes all the way home") for g in range(10) if np.linalg.norm(P(60 * math.sin(0.9 * g) + 40 * g, 380 + 24 * g, 740)) < 1080]
    # that is the mountain, that is the man, he is doing a collar, those are the other ones, that one is upside down
    PR = "that is the mountain and it is a real one"
    for i in range(300):
        a = i * W.GOLDEN; t = math.sqrt((i + 4) / 304); r = 830 * t; y = -590 - 190 * t ** 1.6 - 30 * abs(math.sin(5 * a)); fill(w, P(math.cos(a) * r, y, math.sin(a) * r), W.unit(P(math.cos(a) * 0.7 + 0.3 * math.sin(3 * i), 1, math.sin(a) * 0.7 + 0.3 * math.cos(5 * i))), W.unit(P(-math.sin(a), 0.1, math.cos(a))), (64, 24, 84), W.BLUE if t < 0.4 or i % 9 == 0 else ROCK, PR, 446, 1130)
    PM = "that is the man and he is doing the collar"; c = P(-180, -740, -720); f = P(1, 0, 0); man(w, c, UP, f, ROCK, 1.6, ((0.9, 1.3), (0.9, 1.6)), 0.3, part=PM); hd(c + UP * 314, 45, f, W.BLUE, SHIRT, PM, False); fill(w, c + UP * 364, UP, f, (96, 34, 96), IRON, PM, 446, 1130); [fill(w, c + P(140 + 86 * g, 150, 0), UP, X, (96 - 26 * (g == 3), 18, 81), W.BLUE if g == 3 else SHIRT, "that is the ironing board", 446, 1130) for g in range(4)]; [fill(w, c + P(260 + s_ * 34 * (g - 1), 24 + 48 * g, 0), Z, W.unit(P(s_ * 0.7, 1, 0)), (14, 14, 56), W.BLUE, "that is the ironing board", 446, 1130) for g in range(3) for s_ in (-1, 1) if g != 1 or s_ > 0]
    PO = "those are the other ones and that one is on a rope"
    for i in range(9):
        a = math.radians((206, 316, 346, 14, 46, 80, 114, 148, 180)[i]); c = P(math.cos(a) * 780, -740, math.sin(a) * 780); f = W.unit(P(-math.sin(a), 0, math.cos(a))); C = SHIRT if i % 2 else IRON; man(w, c, UP, f, C, 1.2, ((0.9, 1.3), (0.9, 1.5)), 0.2, part=PO); ball(c + UP * 258, P(32, 36, 32), W.BLUE, PO, 18, 11); [fill(w, c + f * (116 + 64 * g) + UP * 116, UP, f, (72, 15, 60), SHIRT if g < 2 else W.BLUE, PO, 446, 1130) for g in range(3)]
    c = P(800, 330, -200); man(w, c, -UP, P(0, 0, -1), SHIRT, 1.4, ((0.9, 1.3), (0.5, 2.0)), 0.3, part=PO); ball(c - UP * 300, P(36, 40, 36), W.BLUE, PO, 20, 12); [fill(w, c + UP * (30 + 62 * g), X, UP, (13, 13, 56), W.BLUE, PO, 446, 1130) for g in range(5)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the man and he is doing the collar", "that is the ironing board", "and that is the handle")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "iron": eye([-1500, 420, -1200], [0, 20, 0], 88),
    "collar": eye([-160, -300, -1950], [-60, -600, -700], 48),
    "point": eye([-60, 160, -1950], [0, 20, 0], 92),
}
PARTS = {"nucleus": "Campfires", "membrane": "Kites", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kentrosaurus", "Charge", 2), ("Styracosaurus", "Space", 2), ("Kudu", "Time", 2), ("Ammon", "Time", 3), ("Vulture", "Time", 2))]
HIVES = []
