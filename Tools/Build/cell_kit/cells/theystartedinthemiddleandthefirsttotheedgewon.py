"""Ready. Steady. SLOW.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theystartedinthemiddleandthefirsttotheedgewon"
SEED = 4193
NAME = "He Did It in Two Minutes and He Got a Cup Full of Lettuce"
DESCRIPTION = "It is a table and it has got a wet cloth on it, and there is a red circle in the middle and a big red circle on the outside, and it is the World Championship. And there is a man in a flat hat, and he says, ready, steady, SLOW. And then nothing happens. And everybody is shouting. And they have all got a number on, it is a little sticker on the shell. And they go from the middle out to the edge and they can go any way they like. And number eleven has gone back. And number four is going round and round the line and he is not over it. And two have gone to sleep, and one has gone up another one. And they have to water it, or else they stick. And the record is two minutes, and he was called Archie, and nobody has done it since. And the one who wins gets a silver cup, and it is full of lettuce, and he goes in it. And there was a year it was too dry. And there was a year it was too wet, and that is not a thing you hear about snails. And a lady said, is there a photo finish. And there was. And it took nine minutes."
SUBJECT = "World Snail Racing Championships, Congham in Norfolk, ready steady slow, tankard of lettuce"
ORIGIN = {
    "maker": "where he goes when it rains",
    "today": "ready, steady, SLOW, come on, shhhh",
    "needs": "a bit of cucumber",
}
SHELL, SNAIL, CLOTH = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, hd = on(w, "ball", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is archie, that is his shell, the core is the middle of it, those are his eyes and he is nearly there
    FY = -800; PA = "that is his shell and it goes round and round"; N = 84; pts = []; rad = []
    for g in range(N):
        s_ = 1.12 * g / (N - 1); a = math.radians(-58) + math.tau * s_; R = max(470, 612 - 124 * s_); pts.append(P(math.cos(a) * R, math.sin(a) * R, 0)); rad.append(max(34, 116 * 0.42 ** s_))
    for g in range(1, N - 1):
        d = W.unit(pts[g + 1] - pts[g - 1]); o = W.unit(P(pts[g][0], pts[g][1], 0) - d * np.dot(P(pts[g][0], pts[g][1], 0), d)); L = np.linalg.norm(pts[g + 1] - pts[g - 1]) / 2; n = max(6, int(math.tau * rad[g] / 66))
        for i in range(n):
            b = math.tau * (i + 0.5 * (g % 2)) / n; v = o * math.cos(b) + Z * math.sin(b); q = pts[g] + v * rad[g]
            if np.linalg.norm(q) > 500: fill(w, q, v, d, (math.tau * rad[g] / n * 0.92, 15, L * 0.93), W.BLUE if g % 7 == 0 else SHELL if (g // 2) % 4 else CLOTH, PA, 446, 1130)
    PB = "that is archie and he is going as fast as he can"; tube(w, [P(-800, -745, 0), P(-560, -725, 0), P(-250, -705, 0), P(60, -700, 0), P(330, -690, 0), P(590, -650, 0), P(800, -540, 0), P(890, -370, 0)], [30, 52, 74, 84, 90, 96, 100, 86], SNAIL, PB, 10, 78, lambda t, k: W.BLUE if k % 6 == 0 else SNAIL, th=16); ball(P(905, -300, 0), P(104, 96, 100), SNAIL, PB, 33, 14, None, None)
    for e in (-1, 1): tube(w, [P(905, -210, e * 40), P(925, -100, e * 90), P(935, 30, e * 130)], [20, 18, 17], SNAIL, "and those are his eyes and he can see the edge", 5, 46, lambda t, k: SNAIL, th=11); ball(P(938, 76, e * 136), P(46, 46, 46), W.BLUE, "and those are his eyes and he can see the edge", 21, 12, None, None)
    # those are the other ones, that is the ring, that one has gone up another one, and that is the man in the flat hat
    PO = "those are the other ones and number eleven has gone back"
    for i in range(11):
        a = math.radians((200, 222, 243, 262, 282, 302, 322, 344, 30, 90, 150)[i]); R = (640, 760, 660, 800, 690, 780, 650, 740, 700, 700, 700)[i]; f = W.unit(P(math.cos(a + 0.9 * math.sin(3 * i)), 0, math.sin(a + 0.9 * math.sin(3 * i)))); s_ = np.cross(UP, f); C = (SHELL, CLOTH)[i % 2]; c = P(math.cos(a) * R, FY + 14 + (74 if i == 4 else 0), math.sin(a) * R)
        [fill(w, c + f * (g - 2) * 40 + UP * (14 + (14 if g == 4 else 0)), UP, f, (42 - 5 * abs(g - 1.5), 26, 37), SNAIL, PO, 446, 1130) for g in range(5)]
        [fill(w, c + UP * 80 + (f * math.cos(b) + UP * math.sin(b)) * 41 + s_ * e * 14, f * math.cos(b) + UP * math.sin(b), UP * math.cos(b) - f * math.sin(b), (25, 14, 33), W.BLUE if n == 2 else C, PO, 446, 1130) for n in range(8) for e in (-1, 1) for b in [math.tau * n / 8]]; [fill(w, c + UP * 80 + s_ * e * 35, s_, UP, (46, 12, 46), W.BLUE, PO, 446, 1130) for e in (-1, 1)]; [fill(w, c + f * 88 + s_ * e * 14 + UP * 62, s_, W.unit(UP + f * 0.4), (11, 11, 48), SNAIL, PO, 446, 1130) for e in (-1, 1)]
    PM = "that is the man and he said SLOW"; c = P(-480, FY + 10, -640); f = W.unit(P(0.9, 0, -0.45)); man(w, c, UP, f, CLOTH, 1.9, ((0.9, 2.2), (0.3, 0.4)), 0.0, part=PM); hd(c + UP * 372, 52, f, W.BLUE, SHELL, PM, False); [fill(w, c + UP * (430 - 4 * g) + f * 34 * g, W.unit(UP + f * 0.15 * g), f, (104 - 14 * g, 20, 44), SHELL, PM, 446, 1130) for g in range(-1, 3)]

    for i in range(24):
        a = math.radians(-4 + (184 - (-4)) * i / max(1, 24 - 1)); c = P(math.cos(a) * 740, FY + 10, math.sin(a) * 740); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (CLOTH, SHELL)[i % len((CLOTH, SHELL))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.4, ((0.6, 2.2), (0.6, 2.4)), 0.15, part="and those are the people and they are shouting come on"); hd(c + UP * 1.4 * 196, 27 * 1.4, W.unit(f + UP * 0.3), W.BLUE, (CLOTH, SHELL)[(i + 1) % len((CLOTH, SHELL))], "and those are the people and they are shouting come on", i % 3 == 0)
    floors.lay(w, "floes", FY - 6, "that is the wet cloth and that is the ring", CLOTH, SNAIL)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is archie and he is going as fast as he can", "those are the other ones and number eleven has gone back", "that is the man and he said SLOW")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "archie": eye([-60, 160, -1950], [0, -20, 0], 92),
    "ring": eye([0, -300, -1980], [-40, -680, -700], 52),
    "over": eye([950, 700, -1600], [60, -60, 0], 76),
}
PARTS = {"nucleus": "Nautilus", "membrane": "Bunting", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Banana", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Squid", "Space", 2), ("Gull", "Space", 5), ("Cowfish", "Time", 4), ("Eel", "Charge", 2), ("Lybia", "Mass", 4))]
HIVES = []
