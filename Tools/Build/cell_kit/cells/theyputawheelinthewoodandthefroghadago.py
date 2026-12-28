"""Put the light off. Something is coming. It is a frog!
"""
import math

import numpy as np

from figures import fill, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyputawheelinthewoodandthefroghadago"
SEED = 4285
NAME = "There Was Nobody Making Them and They Queued Up"
DESCRIPTION = "There is a wheel, and it is for mice, and they go round and round in it. And somebody said, that is because they are shut in, and they are bored, and it is sad. And there was a lady and she wanted to see. And so she took a wheel and she put it in a wood. And there was a cage round it but the mice could get in and out. And she put a bit of chocolate down, and she put a camera up. And she went home. And in the night there was a mouse, and it was a wild one, and it had got lots of things to do. And it had its chocolate. And it looked at the wheel. And it got on. And it went round and round and round, like anything! And then another one was waiting. And it went on for three years. And then there was a frog, and it got on, and it did not get it at first. And it went boing, and it went round. And it got off and it got on again. And there was a shrew. And there was a slug, and it was on it for a very long time, and it went round once. And there was a snail, but she did not count him, because he had only gone to sleep. And then she took away the chocolate. And they still came."
SUBJECT = "Running wheel left in the wild, Leiden 2014, wild mice, a frog, shrews and a slug run for fun with a night camera"
ORIGIN = {
    "maker": "somebody who left it in a wood",
    "today": "it is your go",
    "needs": "a bit of chocolate",
}
WHEEL, WOOD, BEAST = W.TEAMS


def build(w):
    ball, rod, disc, spin = on(w, "ball", "rod", "disc", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the wheel, there is nobody making them, and the core is what it goes round on
    FY = -800; PW = "that is the wheel and it goes round and round"; ax = W.unit(P(0.42, 0.05, 1)); a_ = W.unit(np.cross(UP, ax)); b_ = np.cross(ax, a_); R = 690; o_ = lambda g: a_ * math.cos(g) + b_ * math.sin(g)
    for i in range(60):
        g = math.tau * i / 60; o = o_(g); t_ = np.cross(ax, o)
        for z in (-1, 1): fill(w, o * (R + 40) + ax * z * 130, ax * z, t_, (58, 22, math.tau * (R + 40) / 60 * 0.93), W.BLUE if i % 10 == 0 else WHEEL, PW, 446, 1130)
        fill(w, o * R, -o, ax, (26, 14, 224), W.BLUE if i % 5 == 0 else WHEEL, PW, 446, 1130)
    for i in range(6): o = o_(math.tau * i / 6 + 0.3); [fill(w, o * r + ax * 170, ax, o, (44, 20, 52), WHEEL, "and those are the spokes", 446, 1130) for r in range(480, 690, 58)]
    # that is the mouse and it is going like anything, and that is the frog and it went boing, that is the slug
    def mouse(c, u, f, k, part, C):
        s_ = np.cross(u, f); ball(c + u * 62 * k, P(64, 60, 64) * k, C, part, max(20, 28 * k), 13, lambda v: W.BLUE if v @ u < -0.5 else C, None); ball(c + u * 70 * k + f * 74 * k, P(42, 40, 42) * k, C, part, max(18, 23 * k), 12, None, None); fill(w, c + u * 60 * k + f * 122 * k, f, u, (16 * k, 18 * k, 16 * k), W.BLUE, part, 446, 1130); [disc(c + u * 116 * k + f * 58 * k + s_ * e * 36 * k, W.unit(f + u * 0.3), 27 * k, W.BLUE, part, 18, 11) for e in (-1, 1)]; [fill(w, c + u * 80 * k + f * 106 * k + s_ * e * 24 * k, f, u, (13, 13, 14), WOOD, part, 446, 1130) for e in (-1, 1)]
        tube(w, [c + u * 50 * k - f * 70 * k, c + u * 70 * k - f * 140 * k, c + u * 40 * k - f * 210 * k], [12 * k, 11 * k, 9 * k], C, part, 6, 32); [rod(c + u * 26 * k + s_ * e * 34 * k + f * z * 36 * k, c + s_ * e * 34 * k + f * (z * 36 + e * z * 26) * k, 13 * k, C, part, 28) for e in (-1, 1) for z in (-1, 1)]
    def frog(c, u, f, k, part, C, jump=0.0):
        s_ = np.cross(u, f); b = c + u * (56 + 90 * jump) * k; ball(b, P(60, 48, 60) * k, C, part, max(20, 27 * k), 13, lambda v: W.BLUE if v @ u < -0.3 else C, None); h = b + f * 58 * k + u * 20 * k; ball(h, P(50, 32, 44) * k, C, part, max(18, 22 * k), 12, None, None); [ball(h + s_ * e * 32 * k + u * 32 * k, P(17, 17, 17) * k, W.BLUE, part, 13, 11, None, None) for e in (-1, 1)]; [tube(w, [b + s_ * e * 48 * k - f * 30 * k, b + s_ * e * 86 * k - f * (40 + 40 * jump) * k - u * 20 * k, b + s_ * e * 70 * k - f * (0 + 150 * jump) * k - u * 50 * k], [18 * k, 15 * k, 11 * k], C, part, 6, 30) for e in (-1, 1)]; [rod(b + s_ * e * 40 * k + f * 30 * k, b + s_ * e * 56 * k + f * 60 * k - u * 48 * k, 13 * k, C, part, 28) for e in (-1, 1)]
    for g, kind in ((-1.95, 'm'), (-1.25, 'f'), (-0.45, 'm'), (0.55, 'f'), (3.3, 's'), (2.2, 'm')):
        o = o_(g); u = -o; f = np.cross(ax, o); q = o * (R - 16)
        if kind == 'm': mouse(q, u, f, 1.35, "that is the mouse and it is going like anything", BEAST)
        elif kind == 'f': frog(q, u, f, 1.3, "that is the frog and it went boing", WOOD, 0.4)
        else: [ball(q + u * 28 + f * (m - 2) * 40, P(30, 26 + 5 * (m == 2), 34), WOOD, "that is the slug and it has been round once", 18, 12, None, None) for m in range(5)]; [rod(q + u * 40 + f * 96 + ax * e * 14, q + u * 86 + f * 116 + ax * e * 24, 11, WOOD, "that is the slug and it has been round once", 26) for e in (-1, 1)]
    # those are the ones in the queue, that is the snail and she did not count him, and that is the camera
    mouse(P(-280, FY + 14, -730), UP, W.unit(P(0.8, 0, -0.6)), 1.5, "those are the ones in the queue", BEAST); frog(P(-20, FY + 14, -790), UP, W.unit(P(0.5, 0, -0.9)), 1.5, "those are the ones in the queue", WOOD); mouse(P(480, FY + 14, -580), UP, W.unit(P(-0.8, 0, -0.5)), 1.2, "those are the ones in the queue", BEAST)
    PS = "that is the snail and he has only gone to sleep"; c = P(230, FY + 16, -770); [ball(c + X * (m - 2) * 40 + UP * 20, P(28, 20, 28), W.BLUE, PS, 17, 11, None, None) for m in range(5)]; [fill(w, c + P(10, 92, 0) + (X * math.cos(m * 0.5) + UP * math.sin(m * 0.5)) * (12 + 3.3 * m), Z * -1, X * math.sin(m * 0.5) - UP * math.cos(m * 0.5), (30, 56, 8 + 1.7 * m), WHEEL, PS, 446, 1130) for m in range(4, 22)]
    PC = "and that is the camera and it is on a stick"; c = P(-560, FY + 14, -480); rod(c, c + UP * 210, 20, WHEEL, PC, 48); [fill(w, c + UP * (240 + 46 * j_) + X * i * 48, W.unit(P(0.6, 0, -0.6)), UP, (44, 54, 42), WHEEL if i != 0 else W.BLUE, PC, 446, 1130) for i in (-0.5, 0.5) for j_ in (0, 1)]; disc(c + UP * 262 + W.unit(P(0.6, 0, -0.6)) * 44, W.unit(P(0.6, 0, -0.6)), 30, W.BLUE, PC, 18, 13)
    PK = "and that is the chocolate"; [fill(w, P(60 + 44 * i, FY + 30, -650 + 44 * j_), UP, X, (39, 26, 39), BEAST, PK, 446, 1130) for i in range(3) for j_ in range(2)]
    PF = "that is the wood and it is the middle of the night"
    for g in range(9): a = math.radians(-20 + 27 * g); r = 830; c = P(math.cos(a) * r, FY + 10, math.sin(a) * r); H = 420 + 90 * (g % 3); [spin(c + UP * 74 * m, [(0, 62 - 2 * m), (68, 60 - 2 * m)], PF, lambda m_, a_, i, m=m: W.BLUE if (m * 3 + i) % 11 == 0 else WOOD, 40, 13) for m in range(int(H / 74)) if np.linalg.norm(c + UP * 74 * m) < 1090]
    for g in range(16): a = math.radians(-50 + 280 * g / 15); r = 640 + 60 * (g % 2); c = P(math.cos(a) * r, FY + 12, math.sin(a) * r); [[fill(w, c + W.unit(P(math.cos(b), 1.2 - 0.32 * m, math.sin(b))) * (34 + 44 * m), W.unit(P(-math.cos(b) * 0.6, 1, -math.sin(b) * 0.6)), W.unit(P(math.cos(b), 1.2 - 0.5 * m, math.sin(b))), (32 - 7 * m, 11, 42), WOOD if m else BEAST, "and those are the ferns", 446, 1130) for m in range(3)] for b in [math.tau * z / 5 + g for z in range(5)]]

    floors.lay(w, "stones", FY - 6, "and that is the floor of the wood", BEAST, WOOD)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the snail and he has only gone to sleep", "those are the ones in the queue", "and that is the camera and it is on a stick", "and that is the chocolate", "that is the mouse and it is going like anything", "that is the frog and it went boing")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "wheel": eye([-60, 160, -1950], [0, 40, 0], 94),
    "queue": eye([0, -330, -1850], [0, -600, -760], 52),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Gears", "membrane": "Climbers", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "GhostOrchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owl", "Space", 2), ("SeaAngel", "Time", 4), ("Orthocone", "Mass", 4), ("Tarsier", "Charge", 4), ("Lemur", "Mass", 3))]
HIVES = []
