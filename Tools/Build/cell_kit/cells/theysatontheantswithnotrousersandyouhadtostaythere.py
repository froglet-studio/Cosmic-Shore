"""I am fine. I am FINE. I am going to stand up now.
"""
import math

import numpy as np

from figures import fill, on, sit, tube, UP, X, Z
import land
import room
import things as T
import world as W

KEY = "theysatontheantswithnotrousersandyouhadtostaythere"
SEED = 4225
NAME = "There Were Three Rules and One Was You Must Not Run"
DESCRIPTION = "It is a wood, and there is a heap, and it is as big as a sofa. And it is moving. And there is a man and he has taken his trousers off, and he has folded them up. And he has looked at the heap. And his friends are there. And he sits down. And nothing happens. And he says, it is quite comfy. And then his face goes. And his eyes go round, and his ears go back, and he goes a bit taller. And you have got to stay on. And you must not brush them off, and you must not hop. And the one who stays the longest gets a sauna, and that makes it worse. And they are ever so cross, because somebody has sat on their house. And there are half a million of them. And the queen says, what is that, it has gone dark. And they all come up the stairs. And there was a man who did it with a cup of coffee, and he was very calm, and he said that it was good for his back. And he did not say it twice. And they are all in a row, five men on five heaps, and they are looking at the view. And one has started to hum. And one says, is it nearly tea time. And there is one trouser hanging in the tree. And it has got ants in it as well."
SUBJECT = "Sitting on an ant hill contest in Finland, bare bottoms, wood ants, sauna for the winner"
ORIGIN = {
    "maker": "a heap as big as a sofa",
    "today": "I am going to stand up now",
    "needs": "a sauna, and that makes it worse",
}
ANTS, FACE, WOOD = W.TEAMS


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is him and he is fine, the core is his head, and those are his eyes and they have gone round
    FY = -800; PF = "that is his face and it has just gone"
    for e in (-1, 1):
        c = P(e * 185, 90, -500); R = 118 if e < 0 else 134
        for r in range(3): m = (5, 11, 17)[r]; rr = R * (r + 0.75) / 3; [fill(w, c + (X * math.cos(b) + UP * math.sin(b)) * rr, -Z, -X * math.sin(b) + UP * math.cos(b), (R / 3 * 0.92, 16, math.tau * rr / m * 0.9), FACE if r == 2 else ANTS if r == 0 else W.BLUE, PF, 446, 1130) for g in range(m) for b in [math.tau * g / m]]
        [fill(w, c + P(e * (34 * g - 90) * 1.0, 176 + 26 * g * (1 if g < 3 else 0.7), -4), -Z, W.unit(P(e, 0.62 - 0.2 * g, 0)), (38, 20, 44), WOOD, PF, 446, 1130) for g in range(5)]
        ec = P(e * 560, 20, -40); [fill(w, ec + P(e * 26 * m, 0, 0) + (UP * math.cos(b) + Z * math.sin(b)) * (110 - 34 * m), W.unit(P(e, 0, 0) + (UP * math.cos(b) + Z * math.sin(b)) * 0.7), -UP * math.sin(b) + Z * math.cos(b), (38, 14, math.tau * (110 - 34 * m) / 14 * 0.9), FACE if m < 2 else ANTS, "and those are his ears and they have gone back", 446, 1130) for m in range(3) for g in range(14) for b in [math.tau * g / 14]]
    for g in range(13): b = math.radians(180 + 180 * g / 12); fill(w, P(0, -200, -500) + X * math.cos(b) * 170 + UP * (26 * math.sin(g * 2.1)), -Z, W.unit(P(1, 0.5 * math.cos(g * 2.1), 0)), (26, 18, 34), ANTS, PF, 446, 1130)
    for e in (-1, 1): [fill(w, P(e * (30 + 40 * g), -110 - 10 * g + 5 * g * g, -515), -Z, W.unit(P(e, -0.25 + 0.2 * g, 0)), (44 - 6 * g, 20, 38), WOOD, "and that is his moustache", 446, 1130) for g in range(5)]
    for g in range(4): fill(w, P(0, 40 - 38 * g, -540 - 10 * g), -Z, UP, (44 + 12 * g, 24, 35), FACE, PF, 446, 1130)
    PS = "and that is the sweat"; [ball(P(math.cos(a) * 545, y, math.sin(a) * 545), P(24, 34, 24), W.BLUE, PS, 18, 10, None, None) for (a, y) in ((-2.6, 260), (-0.5, 200), (-2.85, 30), (-0.25, -60), (-2.2, 400), (-0.95, 420))]
    for g in range(24): a = math.tau * g / 24; [fill(w, P(math.cos(a) * (330 + 44 * m), 440 + 62 * m, math.sin(a) * (330 + 44 * m)), P(math.cos(a), 0.3, math.sin(a)), W.unit(P(math.cos(a) * 0.5, 1, math.sin(a) * 0.5)), (48, 11, 58), WOOD if g % 5 else W.BLUE, "and that is his hair and it has gone up", 446, 1130) for m in range(2 + (g * 7) % 3)]
    # those are his shoulders, and that is the heap and he is on it, and it is as big as a sofa
    spin(P(0, 0, 30), [(-430, 240), (-455, 420), (-530, 560), (-620, 520)], "and that is him with no shirt on either", lambda m, a, i: W.BLUE if m == 0 and i % 3 == 0 else FACE, 56, 13)
    spin(P(0, 0, 0), [(-630, 540), (-690, 700), (-800, 830)], "that is the heap and somebody has sat on it", lambda m, a, i: W.BLUE if (i * 7 + m) % 9 == 0 else WOOD, 50, 7)
    for g in range(90): a = g * W.GOLDEN; t = (g * 0.7549) % 1; r = 560 + 260 * t; y = -640 - 150 * t; fill(w, P(math.cos(a) * r, y + 34, math.sin(a) * r), W.unit(P(math.cos(a), 1.2, math.sin(a))), W.unit(P(math.cos(g * 1.7), 0.5 * math.sin(g), math.sin(g * 1.7))), (13, 13, 78), W.BLUE if g % 4 == 0 else WOOD, "and those are the needles", 446, 1130)
    # those are the ants and they are cross, and they are all coming up the stairs
    PA = "those are the ants and they are ever so cross"
    def ant(q, d, n, k, C=ANTS):
        d = W.unit(d); s_ = np.cross(n, d); [ball(q + d * x * k + n * 17 * k, P(R, R, R) * k, C, PA, max(13, 12 * k), 9, None, None) for (x, R) in ((-36, 25), (0, 15), (30, 19))]; [fill(w, q + d * (x - 2) * k + s_ * e * 27 * k + n * 8 * k, n, W.unit(s_ * e + d * (x / 26.0) - n * 0.35), (8 * k, 9, 34 * k), W.BLUE, PA, 446, 1130) for x in (-14, 2, 18) for e in (-1, 1)]; [fill(w, q + d * 58 * k + s_ * e * 13 * k + n * 32 * k, n, W.unit(d + s_ * e * 0.6 + n * 0.5), (8, 8, 28 * k), W.BLUE, PA, 446, 1130) for e in (-1, 1)]
    for l in range(5):
        for g in range(8):
            a = math.radians(-150 + 72 * l + 11.5 * g); y = -700 + 178 * g; r = min(700, max(560, math.sqrt(max(1, 760 ** 2 - y * y)))); 
            if math.sin(a) < -0.45 and -430 < y < 430: continue
            a2 = a + 0.02; y2 = y + 18; o = W.unit(P(math.cos(a), 0, math.sin(a))); ant(P(math.cos(a) * r, y, math.sin(a) * r), P(-math.sin(a) * 0.55, 0.9, math.cos(a) * 0.55), o, 1.4)
    for (x, z, dx) in ((-270, -770, 0.5), (60, -800, -0.2), (330, -740, 0.9)): ant(P(x, FY + 60, z), P(dx, 0, -0.8), UP, 2.4)
    # those are the other four, and those are the trousers
    PO = "and those are the others and they are looking at the view"
    for g in range(4): a = math.radians((-165, -15, 60, 120)[g]); c = P(math.cos(a) * 860, -760, math.sin(a) * 820 - (60 if g < 2 else 0)); spin(c, [(80, 60), (20, 120), (-40, 160)], PO, lambda m, a_, i: WOOD, 40, 11); f = W.unit(P(-math.cos(a) * 0.3, 0, -1)); sit(w, c + UP * 104, f, (ANTS, FACE)[g % 2], 1.15, ((0.4, 0.2), (0.4, 0.2)), PO); hd(c + UP * 262, 36, f, W.BLUE, WOOD, PO)
    PT_ = "and those are the trousers and they have got ants in them as well"; c = P(-640, -250, -560); tube(w, [P(-700, -790, -520), P(-730, -500, -500), P(-700, -200, -480), P(-690, 60, -450)], [34, 26, 22, 12], WOOD, PT_, 7, 50, lambda t, k: W.BLUE if k % 6 == 0 else WOOD); rod(P(-705, -190, -480), c + UP * 60, 18, WOOD, PT_, 36); [fill(w, c + X * (i - 1) * 40 + UP * 20, -Z, UP, (37, 26, 60), FACE, PT_, 446, 1130) for i in range(3)]; [fill(w, c + X * e * 40 + UP * (-42 - 54 * m) + Z * 5 * m * e, -Z, UP, (52, 26, 50), W.BLUE if m == 3 else FACE, PT_, 446, 1130) for e in (-1, 1) for m in range(4)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is his face and it has just gone", "and that is his moustache", "and those are the trousers and they have got ants in them as well", "those are the ants and they are ever so cross")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([0, 60, -1700], [0, -20, 0], 90),
    "ants": eye([60, -360, -1800], [30, -640, -740], 46),
    "side": eye([1300, 450, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Cauldron", "membrane": "Knotwork", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hops", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Squirrel", "Space", 2), ("Ant", "Mass", 3), ("Gallus", "Time", 4), ("SeaAngel", "Charge", 4), ("Tomopteris", "Charge", 4))]
HIVES = []
