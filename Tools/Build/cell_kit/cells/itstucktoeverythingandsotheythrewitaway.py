"""Do not put it on the... oh. Well, that is that.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "itstucktoeverythingandsotheythrewitaway"
SEED = 4245
NAME = "He Has Ruined the Best Glasses and Nobody Is Cross"
DESCRIPTION = "They wanted a clear thing to look through, for a gun, and so he made some stuff in a pan. And it was no good. And it was no good because it stuck to the pan. And it stuck to the spoon, and it stuck to the man who was holding the spoon. And so they wrote down, useless, sticks to everything, and they put it on a shelf, and it stuck to the shelf. And it was nine years. And there was another man and he put a drop between two bits of glass, and they were very expensive bits, and they were the best ones in the building. And he pulled. And he got a friend and they both pulled. And they got a rope. And he went to the boss and he had gone white. And he said, I have broken the seven hundred dollar thing. And the boss looked at it for a long time. And he said, hang on. And then he was on the television, and there was a big steel bar, and they put on one drop, only one, and they lifted up the man off the ground, and his feet were going. And then everybody had some, in the drawer, in a tiny tube, and it works once. And there is a mug, and it has got its handle on. And there is a lady and she is only trying to mend a duck. And she has got a duck on her thumb. And she went to a wedding like that."
SUBJECT = "Superglue, cyanoacrylate, Harry Coover, gunsights, refractometer prisms stuck together, man lifted by one drop"
ORIGIN = {
    "maker": "a man who wanted a clear thing to look through",
    "today": "it sticks to everything",
    "needs": "another duck",
}
TUBE, DROP, MEN = W.TEAMS


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the drop, only one, and the core is in the middle of it, and that is the tube and it works once
    FY = -800; PD = "that is the drop and there is only one"
    spin(P(0, 0, 0), [(-540, 60), (-500, 240), (-380, 420), (-180, 540), (60, 545), (240, 460), (400, 330), (520, 190), (590, 70)], PD, lambda m, a, i: None if math.sin(a) < -0.42 and 1 <= m <= 6 else W.BLUE if i % 7 == 0 else DROP, 60, 14)
    PT_ = "that is the tube and it only works once"; ax = W.unit(P(0.34, 1, 0.12)); b = P(16, 600, 6)
    spin(b, [(0, 40), (90, 62), (100, 96), (150, 96)], PT_, lambda m, a, i: W.BLUE if i % 2 else MEN, 40, 14, ax=ax); c0 = b + ax * 150; s_ = W.unit(np.cross(ax, Z)); n_ = np.cross(s_, ax)
    for m in range(7):
        t = m / 6; hw = 130 + 90 * t; hd_ = 130 * (1 - t) + 18; k = 18
        for i in range(k): a = math.tau * (i + 0.5) / k; o = s_ * math.cos(a) * hw + n_ * math.sin(a) * hd_; fill(w, c0 + ax * (30 + 52 * m) + o, W.unit(s_ * math.cos(a) * hd_ + n_ * math.sin(a) * hw), ax, (math.tau * (hw + hd_) / 2 / k * 0.98, 14, 49), W.BLUE if m in (2, 3) and i % 3 else TUBE, PT_, 446, 1130)
    # that is the bar and that is the man and his feet are going
    PB = "that is the man and he is off the ground"; bar = P(-640, 250, -330); rod(P(-640, 1000, -200), bar + UP * 60, 22, W.BLUE, "that is the crane", 46); [fill(w, bar + X * (i - 2) * 58 + UP * 40 * e, Z, X, (30, 60, 54), W.BLUE if i == 2 else TUBE, "that is the steel bar and it is stuck on", 446, 1130) for i in range(5) for e in (0, 1)]; ball(bar + UP * 20 - Z * 46, P(26, 26, 26), DROP, "that is the steel bar and it is stuck on", 18, 11, None, None)
    c = bar - UP * 420 - Z * 10; f = W.unit(P(0.4, 0, -1)); man(w, c, UP, f, MEN, 1.8, ((0.3, 1.7), (0.3, 1.7)), 0.8, part=PB); hd(c + UP * 352, 50, f, W.BLUE, TUBE, PB)
    # those are the two men and they are pulling, and those are the best glasses
    PG = "those are the best glasses and he has ruined them"; q = P(-60, FY + 150, -770)
    for e in (-1, 1): disc(q + X * e * 22, W.unit(X * e - Z * 0.35), 120, TUBE if e < 0 else MEN, PG, 40, 18); fill(w, q - UP * 134 + X * e * 22, X, Z, (30, 24, 60), W.BLUE, PG, 446, 1130)
    PM = "those are the ones who are pulling"
    for e in (-1, 1):
        c = P(-60 + e * 285, FY + 10, -760); f = W.unit(P(-e, 0, -0.55)); man(w, c, W.unit(UP + X * e * 0.42), f, (DROP, MEN)[e > 0], 1.75, ((1.0, 0.1), (1.0, 0.1)), 0.8, part=PM); hd(c + W.unit(UP + X * e * 0.42) * 343, 49, W.unit(f - Z * 0.5), W.BLUE, (MEN, TUBE)[e > 0], PM); tube(w, [q + X * e * 40, q + X * e * 120 + UP * 24, q + X * e * 190 + UP * 34], [13, 13, 13], W.BLUE, "and that is the rope", 6, 32, th=11)
    # that is the lady with the duck on her thumb, that is the boss and that is the mug
    PL = "that is the lady and there is a duck on her thumb"; c = P(490, FY + 10, -620); f = W.unit(P(-0.5, 0, -1)); s_ = np.cross(UP, f); spin(c, [(0, 150), (180, 82), (310, 64), (345, 34)], PL, lambda m, a, i: W.BLUE if i % 5 == 0 else TUBE, 38, 12); hd(c + UP * 405, 56, W.unit(f - s_ * 0.6), W.BLUE, DROP, PL, 1.2); tube(w, [c - s_ * 66 + UP * 290, c - s_ * 130 + f * 60 + UP * 310, c - s_ * 150 + f * 110 + UP * 390], [22, 20, 17], TUBE, PL, 7, 36)
    q = c - s_ * 155 + f * 118 + UP * 450; PK = "and that is the duck"; ball(q, P(66, 44, 46), DROP, PK, 26, 13, None, None); ball(q - X * 44 + UP * 58, P(34, 34, 34), DROP, PK, 22, 12, None, None); fill(w, q - X * 92 + UP * 52, UP, X, (30, 16, 38), MEN, PK, 446, 1130); fill(w, q - X * 56 + UP * 66 - Z * 34, Z, UP, (11, 12, 13), W.BLUE, PK, 446, 1130); [fill(w, q + X * (66 + 16 * m) + UP * (14 + 16 * m), W.unit(UP - X * 0.7), X, (40 - 10 * m, 13, 34), DROP, PK, 446, 1130) for m in range(2)]
    PO = "that is the boss and he said hang on"
    for g in range(9): a = math.radians(18 + 18 * g); c = P(math.cos(a) * 800, FY + 10, math.sin(a) * 800); f = P(-math.cos(a), 0, -math.sin(a)); man(w, c, UP, f, (MEN, TUBE, DROP)[g % 3], 1.5, ((0.4, 0.2), (0.5, 0.9)), 0.0, part=PO); hd(c + UP * 294, 42, f, W.BLUE, (DROP, MEN, TUBE)[g % 3], PO)
    c = P(640, FY + 20, -330); PU = "and that is the mug and it has got its handle on"; spin(c, [(0, 100), (190, 110)], PU, lambda m, a, i: W.BLUE if i % 4 == 0 else MEN, 44, 14); tube(w, [c + P(-110, 150, -20), c + P(-190, 140, -40), c + P(-190, 60, -40), c + P(-104, 46, -20)], [18, 18, 18, 18], DROP, PU, 7, 34)

    floors.lay(w, "star", FY - 6, "and that is the floor and it is a bit sticky", TUBE, MEN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the lady and there is a duck on her thumb", "and that is the duck", "those are the best glasses and he has ruined them", "those are the ones who are pulling", "that is the man and he is off the ground")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "drop": eye([-60, 160, -1950], [0, 60, 0], 92),
    "pull": eye([-40, -350, -1850], [-40, -560, -760], 52),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Molecule", "membrane": "Neurons", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Crayfish", "Charge", 2), ("TreeFrog", "Space", 4), ("Chelodina", "Time", 4), ("Backswimmer", "Time", 3), ("Hydrochoerus", "Mass", 4))]
HIVES = []
