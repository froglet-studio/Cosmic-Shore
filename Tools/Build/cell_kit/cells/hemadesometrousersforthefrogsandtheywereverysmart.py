"""Hold still. This is for science. One leg. Now the other leg.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import land
import room
import things as T
import world as W

KEY = "hemadesometrousersforthefrogsandtheywereverysmart"
SEED = 4262
NAME = "They Were Made to Measure and There Were No Tadpoles"
DESCRIPTION = "Nobody knew how you get a tadpole. And there was a man called Lazzaro, and he wanted to know, and he wanted to know everything, and once he threw a duck off a roof, only a little roof. And so he thought about it, and he got out his needle. And he made some trousers. And they were for a frog. And they were made out of silk, and later on they were made of bladder because the silk let the wet in. And they had got braces, because a frog has not got any hips. And you try it. And he had one frog under his arm, and he had one leg in, and the other leg was already in the pond. And it went on all day. And there were frogs in trousers all over the house. And they were on the stairs, and there was one in the hat, and there was a lady who came about the rent. And they jumped, and they were ever so smart, and one of them looked like a mayor. And then they went back in the pond with the lady frogs. And in the pond where nobody had got any trousers there were tadpoles, and you could not see the bottom. And in the other pond there was not one, there was not one single one. And so he knew. And he wrote it down. And he undid all the buttons. And they went off, in a row, by the light of the moon, and they looked cold. And there was one who would not take them off. And he is still there, and it is Sunday."
SUBJECT = "Lazzaro Spallanzani, frogs in taffeta trousers, 18th century experiment, tadpoles"
ORIGIN = {
    "maker": "a man who could sew, and a pond",
    "today": "hold still, this is for science",
    "needs": "a frog with hips",
}
SILK, FROG, POND = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, disc, hd, spin = on(w, "ball", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the frog, he is ever so smart, and the core is his tummy
    FY = -800; PF = "that is the frog and he looks like a mayor"
    ball(P(0, 640, 60), P(430, 215, 260), FROG, PF, 58, 16, lambda v: W.BLUE if v[1] < -0.55 else FROG, lambda v: True)
    for e in (-1, 1):
        q = P(e * 260, 830, -40); ball(q, P(125, 125, 125), FROG, PF, 44, 15, None, lambda v: v[2] > -0.55); ball(q - Z * 34, P(98, 98, 98), W.BLUE, "and those are his eyes", 34, 14, None, lambda v: v[2] < -0.35); ball(q - Z * 118, P(40, 24, 24), SILK, "and those are his eyes", 22, 14, None, None)
        tube(w, [P(e * 440, 470, 40), P(e * 640, 260, -60), P(e * 690, -20, -150), P(e * 590, -170, -240)], [84, 76, 64, 58], FROG, "and those are his arms", 11, 48); [tube(w, [P(e * 590, -180, -250), P(e * (590 + 40 * m), -230, -330), P(e * (590 + 74 * m), -270, -380)], [22, 20, 26], FROG, "and those are his arms", 7, 34, th=11) for m in (-1, 0, 1)]
    for i in range(19): x = (i - 9) / 9; fill(w, P(x * 370, 600 - 60 * (1 - x * x) + 40 * x * x, 60 - 268 * math.sqrt(max(0, 1 - (x * 0.86) ** 2))), W.unit(P(x * 0.6, -0.1, -1)), W.unit(P(1, 0.3 * x, x * 0.4)), (17, 26, 40), SILK, "and that is his smile", 446, 1130)
    # those are the trousers, they are silk and they were made to measure
    PT_ = "those are the trousers and they were made to measure"
    for m in range(5):
        y = -250 - 62 * m; r = 590 + 14 * m; k = round(math.tau * r / 62)
        for i in range(k):
            a = math.tau * (i + 0.5 * 0) / k; o = P(math.cos(a), 0, math.sin(a))
            if o[2] < -0.5 and m < 2: continue
            fill(w, o * r + UP * y, o, UP, (58, 15, 58), W.BLUE if m == 0 or i % 6 == 0 else SILK, PT_, 446, 1130)
    for e in (-1, 1):
        tube(w, [P(e * 330, -470, 30), P(e * 660, -430, -130), P(e * 800, -590, -230), P(e * 640, -700, -330)], [215, 170, 128, 104], SILK, PT_, 20, 56, lambda t, k: W.BLUE if k % 5 == 0 else SILK, th=15); [tube(w, [P(e * 600, -730, -380), P(e * 560 + 70 * m, -760, -500), P(e * 540 + 130 * m, -770, -600)], [40, 26, 36], FROG, "and those are his feet", 8, 40, th=12) for m in (-1, 0, 1)]
        # and those are the braces, because a frog has not got any hips
        pts = [P(e * 400, -260, -430), P(e * 455, 0, -400), P(e * 430, 260, -330), P(e * 330, 470, -230)]
        for m in range(13): t = m / 12 * 2.999; i = int(t); u = t - i; q = pts[i] * (1 - u) + pts[i + 1] * u; dd = W.unit(pts[i + 1] - pts[i]); fill(w, q, W.unit(P(e * 0.6, 0, -1) - dd * (P(e * 0.6, 0, -1) @ dd)), dd, (56, 16, 56), W.BLUE if m % 4 == 3 else SILK, "and those are the braces", 446, 1130)
        disc(P(e * 402, -270, -462), W.unit(P(e * 0.5, 0, -1)), 34, POND, "and that is a button", 24, 18)
    # that is Lazzaro, he has got one under his arm and one leg in
    PL = "that is Lazzaro and he has got one leg in"; c = P(0, FY + 20, -770); f = W.unit(P(-0.15, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, POND, 1.75, ((0.8, 0.5), (0.7, 0.7)), 0.0, part=PL); hd(c + UP * 343, 50, W.unit(f - UP * 0.3), W.BLUE, SILK, PL, 0.8)
    q = c + f * 128 + UP * 280; PG = "and that one is being measured"; ball(q, P(56, 46, 48), FROG, PG, 24, 12, None, None); [ball(q + s_ * e * 28 + UP * 46, P(24, 24, 24), W.BLUE, PG, 16, 11, None, None) for e in (-1, 1)]; [tube(w, [q + s_ * e * 34 - UP * 30, q + s_ * e * 72 - UP * 70, q + s_ * e * 44 - UP * 140], [20, 17, 12], SILK if e > 0 else FROG, PG, 7, 30, th=11) for e in (-1, 1)]
    # that is the pond, there are no tadpoles in it, and those are all the smart ones and they are going home in a row
    PP = "that is the pond and there is not one single tadpole"
    for t in range(13):
        r = 40 + 62 * t; k = max(3, round(math.tau * r / 72)); [fill(w, P(math.cos(b) * r, FY + 8 * math.sin(r / 60), math.sin(b) * r), UP, P(-math.sin(b), 0, math.cos(b)), (59, 15, math.tau * r / k * 0.95), W.BLUE if (i + t) % 6 == 0 else POND if t % 3 else FROG, PP, 446, 1130) for i in range(k) for b in [math.tau * (i + 0.5 * (t % 2)) / k]]
    PS = "those are the smart ones and they are going home in a row"
    for g in range(12):
        a = math.radians(-46 + 24.7 * g); 
        if g in (0, 11): R = 830
        else: R = 860
        c = P(math.cos(a) * R, FY + 60, math.sin(a) * R * 0.97); f = W.unit(P(-math.sin(a), 0, math.cos(a)) * (1 if g > 5 else -1) - Z * 0.8); s2 = np.cross(UP, f); ball(c + UP * 70, P(56, 60, 56), FROG, PS, 26, 12, None, None); ball(c + UP * 142 + f * 14, P(62, 40, 48), FROG, PS, 24, 12, None, None); [ball(c + UP * 184 + s2 * e * 36 + f * 14, P(26, 26, 26), W.BLUE, PS, 17, 11, None, None) for e in (-1, 1)]; [fill(w, c + UP * (28 - 34 * m) + s2 * e * (34 + 10 * m), s2 * e, UP, (56, 30, 32), SILK if g % 3 else POND, PS, 446, 1130) for e in (-1, 1) for m in range(3)]; [fill(w, c + UP * 84 + s2 * e * 30 + f * 62, f, UP, (13, 11, 64), SILK if g % 3 else POND, PS, 446, 1130) for e in (-1, 1)]
        if g % 4 == 1: spin(c + UP * 206 + f * 10, [(0, 44), (2, 26), (46, 24), (48, 6)], PS, lambda m, a_, i: SILK, 22, 11)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is Lazzaro and he has got one leg in", "and that one is being measured", "and that is his smile", "and those are his eyes", "and that is a button", "and those are the braces")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "frog": eye([-60, 160, -1950], [0, 60, 0], 92),
    "lazzaro": eye([-20, -330, -1850], [0, -540, -760], 48),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Buoys", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Fuchsia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tadpole", "Charge", 4), ("Spoonbill", "Time", 3), ("Egret", "Mass", 4), ("Jacana", "Space", 4), ("Backswimmer", "Time", 3))]
HIVES = []
