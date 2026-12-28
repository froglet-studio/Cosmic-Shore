"""No, that says TEA. Go and look again. Good boy!
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thedogwentandgotthecardthatsaidfood"
SEED = 4304
NAME = "He Took the One That Said Out and He Looked at the Door"
DESCRIPTION = "There was a black poodle and his name was Van. And his master was a very busy man, and he knew all about ants. And he thought, that dog would like to talk to me, and he has not got the mouth for it. And so he got some cards, and he wrote on them, and it was quite big. And one said food and one said bone and one said water and one said out. And there were some and they did not have anything on. And if Van wanted his dinner he had to bring the card. And at first he brought them all. And at first he brought a slipper. And he got it after ten days! He went along the row and he sniffed, and he put his foot on it, and he picked up the one that said food, and he came and he laid it on his master's knee. And he got some food. And they moved them round. And he still got it. He did it a hundred and seventeen times. And there was one that said tea, and he brought that at four o'clock, and nobody had told him about four o'clock. And when he had been for a long walk he went straight to water. And he never brought the wrong one if he was hungry. And one night there was a card on his master's pillow. And it said out. And there was a puddle."
SUBJECT = "Sir John Lubbock teaches his black poodle Van to fetch printed cards food, water, bone, out, tea, 1884"
ORIGIN = {
    "maker": "a poodle who wanted his tea",
    "today": "woof",
    "needs": "TEA",
}
CARD, DOG, ROOM = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, hd = on(w, "ball", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is Van and he has got the card, and the core is his nose
    FY = -800; PF = "that is Van and he is a poodle"
    for r in (456, 508, 560, 612, 664):
        k = round(math.tau * r / 60)
        for i in range(k):
            a = math.tau * (i + 0.5 * ((r // 52) % 2)) / k; x, y = math.cos(a) * r, math.sin(a) * r * 1.0; z = -300 + 0.55 * (r - 450)
            if y < -470: continue
            e = 1 if x > 0 else -1; d = math.hypot(x - e * 400, y - 300)
            fill(w, P(x, y, z), W.unit(P(x * 0.5, y * 0.5, -500)), P(-math.sin(a), math.cos(a), 0), (47, 15, math.tau * r / k * 0.9), W.BLUE if r < 470 else DOG, PF, 446, 1130) if d > 128 else None
    for e in (-1, 1):
        [fill(w, P(e * 400 + math.cos(b) * r, 300 + math.sin(b) * r, -330), -Z, P(-math.sin(b), math.cos(b), 0), (34, 15, math.tau * r / k * 0.9), W.BLUE if r > 80 else ROOM if r > 40 else DOG, "and those are his eyes and he is looking at the door", 446, 1130) for r, k in ((24, 4), (62, 9), (102, 14)) for i in range(k) for b in [math.tau * i / k]]
        for g in range(9): t = g / 8; q = P(e * (690 + 150 * math.sin(math.pi * min(1, t * 1.1)) - 20 * t), 520 - 800 * t, -120 - 60 * t); R = 112 + 34 * math.sin(math.pi * t) + 10 * (g % 2); ball(q, P(R, R * 0.8, R * 0.8), DOG, "and those are his ears and they are all curly", 46, 14, lambda v, g=g: W.BLUE if math.sin(v[0] * 6 + g) * math.sin(v[1] * 6) > 0.62 else DOG, None) if np.linalg.norm(q) < 1030 else None
    for g in range(9): a = math.radians(38 + 13 * g); q = P(math.cos(a) * 640, 230 + math.sin(a) * 560, -90 - 50 * (g % 2)); ball(q, P(120, 104, 100), DOG, "and that is his hair and it has been brushed", 48, 14, lambda v, g=g: W.BLUE if math.sin(v[0] * 6 + g) * math.sin(v[1] * 6) > 0.62 else DOG, None)
    # that is the card in his mouth, and it says food
    PC = "that is the card and it says food"; c = P(0, -560, -470); n_ = W.unit(P(0, 0.25, -1)); u_ = W.unit(UP - n_ * n_[1])
    for i in range(13):
        for j_ in range(5): fill(w, c + X * (i - 6) * 66 + u_ * (j_ - 2) * 58, n_, X, (54, 13, 62), W.BLUE if 0 < i < 12 and 0 < j_ < 4 else CARD, PC, 446, 1130)
    LET = {"F": ["111", "100", "110", "100", "100"], "O": ["111", "101", "101", "101", "111"], "D": ["110", "101", "101", "101", "110"], "T": ["111", "010", "010", "010", "010"], "E": ["111", "100", "110", "100", "111"], "A": ["111", "101", "111", "101", "101"], "U": ["101", "101", "101", "101", "111"]}
    def word(c, n_, u_, s_, txt, k, C, part):
        for m, ch in enumerate(txt): [fill(w, c + s_ * ((m - (len(txt) - 1) / 2) * 4 + i - 1) * k + u_ * (2 - j_) * k + n_ * 30, n_, u_, (k * 0.9, 14, k * 0.9), C, part, 446, 1130) for j_, row in enumerate(LET[ch]) for i, b in enumerate(row) if b == "1"]
    word(c, n_, u_, X, "FOOD", 40, DOG, "and that is how you write it")
    # those are the other cards, and that one says out and that one says tea
    PO = "those are the other cards"
    for (x, z, txt, C, f) in ((-330, -690, "OUT", DOG, P(-0.3, 0.75, -1)), (330, -690, "TEA", ROOM, P(0.3, 0.75, -1))):
        n_ = W.unit(f); s_ = W.unit(np.cross(UP, n_)); s_ = s_ if s_[0] > 0 else -s_; u_ = np.cross(s_, n_); u_ = u_ if u_[1] > 0 else -u_; q = P(x, FY + 110, z); [fill(w, q + s_ * (i - 2) * 76 + u_ * (j_ - 1) * 74, n_, s_, (70, 13, 72), W.BLUE, PO, 446, 1130) for i in range(5) for j_ in range(3)]; word(q, n_, u_, s_, txt, 30, C, "and that is how you write it")
    for g in range(7): a = math.radians(-14 + 34.6 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); q = o * 830 + UP * (FY + 120); [fill(w, q + s_ * (i - 1) * 74 + UP * (j_ - 0.5) * 78, W.unit(-o + UP * 0.3), UP, (70, 13, 73), W.BLUE if g % 3 == 0 else CARD, "and those have not got anything on", 446, 1130) for i in range(3) for j_ in range(2)]
    # that is his master, and that is the slipper
    PM = "that is his master and he is a very busy man"; c = P(640, FY + 14, -480); f = W.unit(P(-0.8, 0, -0.6)); man(w, c, UP, f, ROOM, 1.9, ((0.9, 0.6), (0.6, 0.3)), 0.0, part=PM); hd(c + UP * 372, 54, f, W.BLUE, CARD, PM); [ball(c + UP * (330 - 30 * m) + f * 58, P(38 - 9 * m, 24, 34), CARD, PM, 22, 11, None, None) for m in range(2)]
    PL = "and that is a slipper and it is not a card"; c = P(-640, FY + 24, -500); [fill(w, c + X * (m - 2) * 44, UP, X, (70 - 8 * (m == 0), 14, 41), ROOM, PL, 446, 1130) for m in range(5)]; [fill(w, c + X * (20 + 40 * m) + UP * (54 - 12 * m) + Z * z * 30, W.unit(UP + Z * z), X, (52, 13, 38), ROOM if z > 0 else W.BLUE, PL, 446, 1130) for m in range(2) for z in (-1, 1)]

    floors.lay(w, "rug", FY - 6, "rug", CARD, ROOM)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are his eyes and he is looking at the door", "and that is how you write it", "that is the card and it says food", "those are the other cards", "that is his master and he is a very busy man", "and that is a slipper and it is not a card")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "van": eye([0, 100, -1950], [0, 0, 0], 98),
    "cards": eye([0, -230, -1850], [0, -560, -600], 60),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Lightship", "membrane": "Telegraph", "cytoplasm": ("Key", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Grapevine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Babirusa", "Mass", 4), ("MoonMoth", "Space", 4), ("Dachshund", "Time", 4), ("Vipera", "Charge", 4), ("Raphus", "Mass", 4))]
HIVES = []
