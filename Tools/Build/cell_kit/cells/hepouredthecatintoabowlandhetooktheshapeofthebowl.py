"""Is it a cat? Is it a jug of cat?
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP
import land
import room
import things as T
import world as W

KEY = "hepouredthecatintoabowlandhetooktheshapeofthebowl"
SEED = 4256
NAME = "He Is Solid in the Morning and He Is Runny After Lunch"
DESCRIPTION = "There was a man and he was very clever, and he looked at things that run. And there is honey, and there is tar, and there is paint. And he had got a cat. And there was a glass bowl on the side, and it was for the salad, and he came in and it was full. And it was full right up to the edges, and there were no gaps, and it was purring. And he got out his book. And it says that a solid keeps its own shape, and it says that a liquid takes the shape of what it is in. And he looked at the cat. And he put him in a box and he was a square. And he put him in a sink and he was a sink. And there was a vase, and nobody had said that he could, and he was all in it, and there was one ear. And he put him on a wall and he dripped. And if you wait then he goes down between two cushions and he comes out on the floor. But if you try to give him a bath, then he is a solid. And he is a very pointy one. And he wrote it all down with sums in it. And they gave him a prize, and it was a silly one, and he was so pleased, and he went to get it. And there was somebody at home. And the clever man's mum rang up. And she said, where is he. And they said, he is in the teapot. And she said, all of him."
SUBJECT = "Cat rheology, are cats liquid, Ig Nobel physics prize 2017, Deborah number, cat filling a bowl"
ORIGIN = {
    "maker": "a clever man who looked at things that run",
    "today": "he is in the teapot",
    "needs": "another bowl",
}
CAT, BOWL, ROOM = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, disc, hd, spin = on(w, "ball", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the cat, he is all the way round, and the core is his tummy and it is purring
    FY = -800; PC = "that is the cat and he is full right up to the edges"
    n = 44
    for i in range(n):
        a = math.tau * (i + 0.5) / n; o = P(math.cos(a), 0, math.sin(a)); t_ = P(-math.sin(a), 0, math.cos(a)); front = max(0, -math.sin(a)); cy = -200 - 190 * front; R = 610 + 20 * math.sin(3 * a); k = 15; r = 168 - 34 * front
        for m in range(k):
            b = math.tau * (m + 0.5 * (i % 2)) / k; q = o * (R + math.cos(b) * r) + UP * (cy + math.sin(b) * r * 1.05); stripe = i % 5 in (0, 1) and math.sin(b) > -0.2
            fill(w, q, o * math.cos(b) + UP * math.sin(b), t_, (math.tau * r / k * 0.94, 16, math.tau * (R + math.cos(b) * r) / n * 0.95), ROOM if stripe else CAT, PC, 446, 1130)
    h = P(-560, 60, -430); f = W.unit(P(0.32, 0.0, -1)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_); PH = "that is his face and he is very pleased"; ball(h, P(205, 175, 185), CAT, PH, 48, 15, lambda v: ROOM if v[1] > 0.55 and abs(v @ s_) < 0.16 or (v[1] > 0.4 and 0.34 < abs(v @ s_) < 0.5) else CAT, None)
    for e in (-1, 1):
        [fill(w, h + s_ * e * (112 + 8 * m) + u_ * (150 + 38 * m), f, W.unit(u_ + s_ * e * 0.3), (104 - 30 * m, 26, 36), CAT if m % 2 == 0 else ROOM, PH, 446, 1130) for m in range(3)]
        [fill(w, h + f * 186 + s_ * e * (52 + 24 * m) + u_ * (38 - 13 * abs(m - 1)), f, W.unit(s_ + u_ * e * 0.45 * (1 - m)), (15, 20, 28), BOWL, "and those are his eyes and they are shut", 446, 1130) for m in range(3)]
        [fill(w, h + f * 184 + s_ * e * (24 + 25 * m) - u_ * (56 + 13 * (1 - (m - 1) ** 2)), f, s_, (14, 20, 26), BOWL, PH, 446, 1130) for m in range(3)]; [fill(w, h + f * 172 + s_ * e * (120 + 44 * m) - u_ * (18 + 24 * g - 3 * m), f, W.unit(s_ - u_ * e * 0.2 * (g - 0.5)), (8, 10, 42), W.BLUE, "and those are his whiskers", 446, 1130) for g in range(3) for m in range(4)]
    fill(w, h + f * 196 - u_ * 14, f, s_, (32, 24, 46), BOWL, PH, 446, 1130)
    tube(w, [P(560, -60, -330), P(730, 60, -440), P(790, -190, -480), P(745, -470, -500), P(660, -640, -520)], [66, 60, 54, 48, 30], CAT, "and that is his tail and it has gone over the side", 10, 46, lambda t, k: ROOM if round(t * 16) % 4 < 1 else CAT)
    for e in (-1, 1): tube(w, [P(-250 + 130 * e, -250, -660), P(-260 + 130 * e, -400, -790), P(-260 + 130 * e, -520, -770)], [58, 56, 60], CAT, "and those are his paws", 9, 42, lambda t, k: W.BLUE if t > 0.85 else CAT)
    # that is the bowl and it is for the salad
    PB = "that is the bowl and it is for the salad"
    spin(P(0, 0, 0), [(-760, 260), (-720, 300), (-690, 470), (-560, 700), (-430, 800), (-400, 840)], PB, lambda m, a, i: W.BLUE if m == 4 or i % 7 == 0 else BOWL, 60, 14)
    # that is the clever man and that is his book, and those are the other cats and look
    PM = "that is the clever man and he looked at the cat"; c = P(330, FY + 10, -800); f = W.unit(P(-0.5, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, ROOM, 1.7, ((0.8, 0.5), (0.7, 0.4)), 0.0, part=PM); hd(c + UP * 333, 48, W.unit(f + UP * 0.3), W.BLUE, BOWL, PM); [disc(c + UP * 338 + f * 54 + s_ * e * 21, f, 15, BOWL, PM, 16, 11) for e in (-1, 1)]; [fill(w, c + f * 134 + s_ * e * 34 + UP * 244, W.unit(UP + f * 0.5 - s_ * e * 0.3), f, (60, 12, 76), W.BLUE, "and that is his book", 446, 1130) for e in (-1, 1)]
    PO = "and those are the other ones and they have all gone in something"
    for g in range(9):
        a = math.radians(-26 + 29 * g); c = P(math.cos(a) * 880, FY + 40, math.sin(a) * 860); f = W.unit(P(-math.cos(a) * 0.4, 0, -1)); s2 = np.cross(UP, f); V = (BOWL, ROOM)[g % 2]
        if g % 3 == 0: [fill(w, c + (s2 * x + f * z) * 62 + UP * (24 + 48 * j_), s2 * x + f * z, UP, (118 if False else 60, 14, 45), V, PO, 446, 1130) for j_ in range(2) for (x, z) in ((1, 0.5), (1, -0.5), (-1, 0.5), (-1, -0.5))]; top = 96
        else: spin(c, [(0, 50), (90 if g % 3 == 1 else 40, 74 if g % 3 == 1 else 96), (140 if g % 3 == 1 else 70, 46 if g % 3 == 1 else 104)], PO, lambda m, a_, i: W.BLUE if i % 4 == 0 else V, 36, 12); top = 140 if g % 3 == 1 else 70
        ball(c + UP * (top + 26), P(56, 36, 56), CAT, PO, 26, 12, None, None); h2 = c + UP * (top + 70) + f * 24; ball(h2, P(38, 34, 36), CAT, PO, 22, 12, None, None); [fill(w, h2 + s2 * e * 22 + UP * 38, f, UP, (20, 12, 26), ROOM, PO, 446, 1130) for e in (-1, 1)]; [fill(w, h2 + f * 38 + s2 * e * 14 + UP * 6, f, s2, (9, 12, 15), BOWL, PO, 446, 1130) for e in (-1, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is his face and he is very pleased", "and those are his eyes and they are shut", "and those are his paws", "and that is his tail and it has gone over the side", "that is the clever man and he looked at the cat", "and that is his book")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cat": eye([-60, 160, -1950], [0, -60, 0], 92),
    "face": eye([-300, 160, -1850], [-440, 0, -420], 46),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Birdcages", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Banana", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Grapevine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Panda", "Charge", 2), ("VelvetWorm", "Space", 4), ("Apteryx", "Mass", 4), ("Myrmecobius", "Time", 4), ("Axolotl", "Time", 3))]
HIVES = []
