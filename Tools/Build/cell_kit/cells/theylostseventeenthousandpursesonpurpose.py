"""There is a key in it as well. And a shopping list.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theylostseventeenthousandpursesonpurpose"
SEED = 4287
NAME = "The More There Was in It the More They Ran After You"
DESCRIPTION = "There were some people and they lost their purses. And they did it on purpose, and they did it all over the world. And they went in a bank, and they went in a museum, and they went in a police station, and they said, I have found this, somebody must have dropped it, I have got to go. And they put it on the counter. And you could see through it. And there was a key in it, and there was a list that said milk and bread and bananas. And some had not got any money. And some had got a bit of money. And they thought, well, if there is money in it then they will keep it. And they asked all the professors and they said so too. And then they went home and they waited for the letters. And they came. And there were more for the ones with the money! And so they lost some with a great lot of money. And there were more again! And it was in Denmark and it was in Peru and it was everywhere. And it was because of the lady with the bananas. And they did not want to be a thief, not even in their own head. And there was a man in a post office and he ran all the way down the street in his slippers. And he was waving it."
SUBJECT = "Lost wallet experiment 2019, seventeen thousand purses handed in in forty countries, civic honesty, more money more returned"
ORIGIN = {
    "maker": "somebody who dropped it on purpose",
    "today": "excuse me",
    "needs": "the lady with the bananas",
}
PURSE, MONEY, TOWN = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, hd, spin = on(w, "ball", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the purse, it is open, and the core is the clasp, and that is the money and the key and the list
    FY = -800; PP = "that is the purse and somebody must have dropped it"
    for ri in range(6):
        r = 486 + 58 * ri; k = round(math.tau * r / 76)
        for i in range(k):
            a = math.tau * (i + 0.5 * (ri % 2)) / k; x, y = math.cos(a) * r * 1.12, math.sin(a) * r
            if y > 90 or y < -690: continue
            for z in (-1, 1):
                if z < 0 and r < 540: continue
                fill(w, P(x, y, z * (190 - 0.62 * (r - 486)) + 40), W.unit(P(math.cos(a) * 0.6, math.sin(a) * 0.6, z)), P(-math.sin(a), math.cos(a), 0), (54, 18, 70), W.BLUE if ri == 4 and i % 2 else PURSE, PP, 446, 1130)
    PK = "and that is the clasp and it goes snap"
    for e in (-1, 1):
        for m in range(17): b = math.radians(8 + 10.2 * m); q = P(math.cos(b) * 640, 90 + math.sin(b) * (330 if e < 0 else 420), 40 + e * 150); fill(w, q, W.unit(P(math.cos(b) * 0.5, math.sin(b), 0)), W.unit(P(-math.sin(b) * 640, math.cos(b) * 380, 0)), (44, 36, 88), MONEY if m % 4 else W.BLUE, PK, 446, 1130) if np.linalg.norm(q) > 480 else None
    for e in (-1, 1): ball(P(e * 50, 560, 40 + e * 60), P(54, 54, 54), MONEY, PK, 26, 14, None, None)
    PM = "that is the money and there is a great lot of it"
    for g in range(9):
        a = math.radians(28 + 15.5 * g); r = 780 + 50 * (g % 3); q = P(math.cos(a) * r, math.sin(a) * r, -60 + 50 * math.sin(g * 2)); n_ = W.unit(P(0.3 * math.sin(g), 0.2, -1)); s_ = W.unit(np.cross(W.unit(P(math.sin(g * 1.7) * 0.6, 1, 0)), n_)); u_ = np.cross(n_, s_); [fill(w, q + s_ * i * 58 + u_ * j_ * 48, W.unit(n_ + s_ * 0.2 * i), s_, (44, 13, 54), W.BLUE if (i, j_) == (0, 0) else TOWN if abs(i) == 1 and j_ == 0 else MONEY, PM, 446, 1130) for i in (-1, 0, 1) for j_ in (-1, 0, 1)]
    # that is the key, and that is the list and it says milk and bread and bananas
    PY = "and that is the key"; c = P(-720, 330, -330); [fill(w, c + P(math.cos(b), math.sin(b), 0) * 92 + UP * 100, P(0, 0, -1), P(-math.sin(b), math.cos(b), 0), (36, 30, 58), TOWN, PY, 446, 1130) for m in range(10) for b in [math.tau * m / 10]]; [fill(w, c - UP * (16 + 52 * m), P(0, 0, -1), UP, (36, 30, 49), TOWN if m % 3 else W.BLUE, PY, 446, 1130) for m in range(6)]; [fill(w, c + X * 48 - UP * y, P(0, 0, -1), X, (32, 26, 54), TOWN, PY, 446, 1130) for y in (200, 262)]
    PL = "that is the list and it says bananas"; c = P(740, 330, -330); [fill(w, c + X * i * 58 + UP * j_ * 58, W.unit(P(-0.2, 0, -1)), UP, (54, 13, 54), W.BLUE, PL, 446, 1130) for i in (-1, 0, 1) for j_ in range(-3, 4)]; [fill(w, c + X * (-10 - 14 * (m % 2)) + UP * (140 - 62 * m) - Z * 20, W.unit(P(-0.2, 0, -1)), X, (13, 11, 116 - 28 * (m % 2)), PURSE, PL, 446, 1130) for m in range(3)]; [fill(w, c + X * (-50 + 24 * m) + UP * (-96 + 26 * abs(m - 2) ** 1.4 * 0.7) - Z * 26, W.unit(P(-0.2, 0, -1)), W.unit(P(1, (m - 2) * 0.5, 0)), (32, 16, 27), MONEY, PL, 446, 1130) for m in range(5)]
    # that is the man from the post office and he is running in his slippers, and that is the lady
    PR = "that is the man from the post office and he is in his slippers"; c = P(-230, FY + 20, -760); f = W.unit(P(0.9, 0, -0.4)); s_ = np.cross(UP, f); u_ = W.unit(UP + f * 0.22); man(w, c, u_, f, TOWN, 1.85, ((1.2, 1.1), (-0.6, 0.4)), 1.2, part=PR); hd(c + u_ * 363, 52, f, W.BLUE, PURSE, PR); q = c + u_ * 330 + f * 150; [fill(w, q + f * i * 40 + UP * j_ * 34, -s_ if s_[2] > 0 else s_, UP, (37, 26, 31), PURSE, "and he is waving it", 446, 1130) for i in (0, 1) for j_ in (0, 1)]
    PB = "that is the lady with the bananas"; c = P(260, FY + 14, -750); f = W.unit(P(-0.9, 0, -0.45)); s_ = np.cross(UP, f); spin(c, [(0, 138), (170, 84), (290, 66), (326, 34)], PB, lambda m, a, i: W.BLUE if i % 5 == 0 else MONEY, 38, 12); hd(c + UP * 384, 53, f, W.BLUE, PURSE, PB, 0.6); q = c + f * 120 + UP * 80; spin(q, [(0, 58), (90, 72)], "and that is her shopping", lambda m, a, i: TOWN, 32, 12); [tube(w, [q + UP * 84 + s_ * m * 18, q + UP * 134 + s_ * m * 34, q + UP * 164 + s_ * m * 26 - f * 26], [15, 15, 11], MONEY, "and that is her shopping", 6, 28) for m in (-1, 0, 1)]
    PO = "those are all the counters and they are all over the world"
    for g in range(9):
        a = math.radians(-20 + 27.5 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); c = o * 800 + UP * (FY + 14); [fill(w, c - o * 70 + s_ * i * 54 + UP * (30 + 54 * j_), -o, UP, (50, 18, 50), W.BLUE if j_ else (TOWN, PURSE)[g % 2], PO, 446, 1130) for i in (-1, 0, 1) for j_ in range(2)]; man(w, c + o * 20, UP, -o, (MONEY, TOWN, PURSE)[g % 3], 1.5, ((0.3, 0.9), (0.2, 0.2)), 0.0, part=PO); hd(c + o * 20 + UP * 294, 43, -o, W.BLUE, (TOWN, PURSE, MONEY)[g % 3], PO)

    floors.lay(w, "street", FY - 6, "and that is the street and it is every street", MONEY, TOWN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the key", "that is the list and it says bananas", "that is the man from the post office and he is in his slippers", "and he is waving it", "that is the lady with the bananas", "and that is her shopping")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "purse": eye([-60, 160, -1950], [0, 40, 0], 98),
    "slippers": eye([0, -330, -1850], [0, -560, -760], 54),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Druse", "membrane": "Kites", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Charge", 4), ("Tapirus", "Space", 2), ("Panda", "Time", 2), ("Badger", "Mass", 4), ("Koala", "Space", 2))]
HIVES = []
