"""Quick, get the flour! It has started! It is a BIG one.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "heputoutapanofflourandtherainfellinit"
SEED = 4297
NAME = "He Baked It and Then He Had All the Drops in a Box"
DESCRIPTION = "There was a farmer and he lived where it snows, and he liked things that did not last. And one day it was raining, and he thought, how big is one. And you can not pick one up. And you can not measure it while it is coming down, because it is busy. And so he went in the kitchen and he got a flat pan, and he got his mum's flour, and he put it in and he shook it level. And he went out in the rain, and he held it out and he counted four and he put the lid on. And he went back in. And every drop had made a little ball. And he let it dry, and it was a little hard ball of dough, and it was just as big as the drop was! And he got them out and he put them on a board, in order, like peas. And there were tiny ones and they were from a mist. And there were big fat ones and they were from the front of a thunder storm. And he did it in seventy storms. And he had to run. And the hens stood under the cart and they watched him. And his mum said, where is all my flour. And he said, it is raining in it. And he wrote it all down, and nobody read it for forty years. And there is a drawer and it has got a storm in it, and it is all in a row."
SUBJECT = "Wilson Bentley 1904 measures raindrops in a pan of sifted flour, dough pellets from seventy storms, Jericho Vermont"
ORIGIN = {
    "maker": "a farmer who liked things that did not last",
    "today": "plip",
    "needs": "PLOP",
}
FLOUR, RAIN, HEN = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, hd, spin = on(w, "ball", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the pan, he is holding it out, and the core is a big one and it has just landed
    FY = -800; ax = W.unit(P(0.1, 0.62, -0.78)); sx, sz = W.tangent_pair(ax); PP = "that is the pan and it has got his mum's flour in it"; at = lambda a, r, o=0.0: sx * math.cos(a) * r + sz * math.sin(a) * r + ax * o
    for ri in range(5):
        r = 500 + 78 * ri; k = round(math.tau * r / 82); [fill(w, at(a, r, 26 * math.cos(ri * 1.6)), W.unit(ax + (sx * math.cos(a) + sz * math.sin(a)) * 0.4 * math.sin(ri * 1.6)), -sx * math.sin(a) + sz * math.cos(a), (73, 14, math.tau * r / k * 0.92), W.BLUE if (i * 5 + ri * 3) % 8 == 0 else FLOUR, PP, 446, 1130) for i in range(k) for a in [math.tau * (i + 0.5 * (ri % 2)) / k]]
    for z in (0, 1): k = 58; [fill(w, at(a, 862 + 14 * z, 30 + 66 * z), sx * math.cos(a) + sz * math.sin(a), -sx * math.sin(a) + sz * math.cos(a), (60, 16, math.tau * 862 / k * 0.92), HEN if (i // 2 + z) % 4 else W.BLUE, "and that is the edge of the pan", 446, 1130) for i in range(k) for a in [math.tau * i / k]]
    # that is the splash, and those are the little balls
    for i in range(18): a = math.tau * i / 18; d = sx * math.cos(a) + sz * math.sin(a); [fill(w, d * (470 + 38 * m) + ax * (90 + 78 * m), W.unit(d - ax * 0.4), W.unit(d * 0.45 + ax), (74 - 17 * m, 13, 78), RAIN if m < 2 else W.BLUE, "that is the splash", 446, 1130) for m in range(3)]
    for g in range(26): a = g * 2.399; r = 560 + 240 * (g * 0.7549 % 1); s = 18 + 26 * (g * 0.5698 % 1); ball(at(a, r, 66), P(s, s, s), (HEN, RAIN)[g % 2], "and those are the little balls and they are as big as the drops were", max(14, s * 0.7), 12, None, None)
    # it is raining, and those are the drops and they are all different
    for g in range(40):
        a = g * 2.399 + 0.3; r = 260 + 640 * (g * 0.7549 % 1); y = 330 + 640 * (g * 0.5698 % 1); q = P(math.cos(a) * r, y, math.sin(a) * r * 0.8 - 60); s = 20 + 24 * (g * 0.3819 % 1)
        if not 560 < np.linalg.norm(q) < 1040 or (q @ ax) < 120: continue
        ball(q, P(s, s, s), RAIN, "that is the rain and it is busy", max(15, s * 0.75), 12, lambda v: W.BLUE if v[1] < -0.6 else RAIN, None); [fill(w, q + UP * (s * 1.2 + 18 + 30 * m), Z, UP, (s * (0.8 - 0.35 * m), 12, 27), RAIN, "that is the rain and it is busy", 446, 1130) for m in range(2)]
    # that is him and he counted four, and that is the lid, and that is his mum
    PM = "that is him and he counted four"; c = P(-280, FY + 14, -770); f = W.unit(P(0.7, 0, -0.6)); s_ = np.cross(UP, f); man(w, c, UP, f, RAIN, 1.95, ((2.3, 0.5), (0.9, 0.9)), 0.4, part=PM); hd(c + UP * 382, 56, W.unit(f + UP * 0.5), W.BLUE, HEN, PM); spin(c + UP * 414, [(0, 104), (3, 60), (54, 48), (58, 8)], PM, lambda m, a, i: W.BLUE if m == 1 else HEN, 32, 12)
    PL = "and that is the lid"; q = c + f * 150 + UP * 180; n_ = W.unit(f * 0.3 + UP * 0.2 - Z); [fill(w, q + (X * math.cos(a) + UP * math.sin(a)) * r, -Z, X * math.cos(a) + UP * math.sin(a), (math.tau * r / k * 0.9, 13, 44), W.BLUE if r > 80 and i % 3 == 0 else HEN, PL, 446, 1130) for r, k in ((34, 5), (82, 11)) for i in range(k) for a in [math.tau * i / k]]
    PU = "that is his mum and she would like her flour"; c = P(560, FY + 14, -560); f = W.unit(P(-0.8, 0, -0.6)); s_ = np.cross(UP, f); spin(c, [(0, 126), (150, 84), (240, 72), (310, 38)], PU, lambda m, a, i: W.BLUE if 3 <= i % 9 <= 5 else RAIN, 42, 13); hd(c + UP * 370, 53, f, W.BLUE, FLOUR, PU, 0.9); ball(c + UP * 436, P(30, 26, 30), FLOUR, PU, 20, 11, None, None)
    # that is the box and it has got a storm in it, and those are the hens under the cart
    PB = "that is the drawer and it has got a storm in it, all in a row"; c = P(150, FY + 30, -780); [fill(w, c + X * (i - 2) * 74 + Z * (j_ - 1) * 74 + UP * 44, W.unit(UP - Z * 0.4), X, (70, 13, 70), W.BLUE, PB, 446, 1130) for i in range(5) for j_ in range(3)]; [ball(c + X * (i - 2) * 74 + Z * (j_ - 1) * 74 + UP * (90 - 6 * j_), P(11, 11, 11) * (1 + 0.36 * i), HEN if j_ % 2 else RAIN, PB, 14, 11, None, None) for i in range(5) for j_ in range(3)]
    PC = "that is the cart and that is where the hens are"
    c = P(-660, FY + 14, 330); [fill(w, c + X * (i - 2) * 92 + Z * (j_ - 1) * 92 + UP * 230, UP, X, (87, 18, 87), HEN, PC, 446, 1130) for i in range(5) for j_ in range(3)]; [spin(c + X * x + Z * z + UP * 110, [(0, 104), (26, 104)], PC, lambda m, a, i: W.BLUE if i % 4 == 0 else FLOUR, 44, 14, ax=Z, sx=X) for x in (-150, 150) for z in (-170, 150)]
    def hen(c, f, k, C):
        PN = "and those are the hens and they are watching him"; f = W.unit(f); s_ = np.cross(UP, f); ball(c + UP * 62 * k, P(50, 44, 50) * k, C, PN, 26 * k, 12, lambda v: W.BLUE if v[1] < -0.5 else C, None); h = c + UP * 122 * k + f * 44 * k; ball(h, P(24, 26, 24) * k, C, PN, 18 * k, 11, None, None); fill(w, h + f * 34 * k, UP, f, (14 * k, 12, 24 * k), FLOUR, PN, 446, 1130); [fill(w, h + UP * (34 + 0 * m) * k + f * (m - 1) * 16 * k, s_, UP, (13 * k, 12, 24 * k), RAIN, PN, 446, 1130) for m in range(3)]; [fill(w, c + UP * (84 + 22 * m) * k - f * (56 + 12 * m) * k, s_, W.unit(UP - f * 0.6), (24 * k, 12, 38 * k), FLOUR, PN, 446, 1130) for m in range(3)]; [fill(w, c + UP * 12 * k + s_ * e * 16 * k, f, UP, (10 * k, 11, 26 * k), FLOUR, PN, 446, 1130) for e in (-1, 1)]
    for g, (x, z) in enumerate(((-760, 280), (-560, 380), (-660, 230), (-60, -830), (400, -720), (740, -160), (720, 200), (300, 760))): hen(P(x, FY + 12, z), P(math.sin(g * 2.1), 0, -abs(math.cos(g)) - 0.2), 1.35, HEN)

    floors.lay(w, "stones", FY - 6, "and that is the yard and it is all puddles", RAIN, HEN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the splash", "and those are the little balls and they are as big as the drops were", "that is him and he counted four", "and that is the lid", "that is his mum and she would like her flour", "that is the drawer and it has got a storm in it, all in a row", "and those are the hens and they are watching him")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pan": eye([-60, 330, -1950], [0, 40, 0], 98),
    "drawer": eye([0, -330, -1850], [0, -580, -760], 54),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Flasks", "membrane": "Icicles", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Draco", "Space", 4), ("Tapejara", "Mass", 2), ("Microraptor", "Charge", 4), ("Macroglossum", "Time", 4), ("Quetzalcoatlus", "Time", 2))]
HIVES = []
