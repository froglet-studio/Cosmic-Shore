"""Where do they go? They were on the wire on Tuesday.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theythoughtthattheswallowssleptinthemudatthebottom"
SEED = 4264
NAME = "The Fisherman Pulled Up the Net and It Was All Birds"
DESCRIPTION = "In the summer there are swallows. And then one day there are not. And nobody saw them go. And there was a very important man, and he was a bishop, and he had a map with monsters on, and he said, I know where they are. And he said that they go down to the pond, and they all sit on one reed, and it bends. And they hold on to each other, beak to beak and foot to foot, in a big ball. And they sing a bit. And then they go down, plop, into the mud, and they go to sleep till it is spring. And there was a picture of it, and there were two men with a net, and it was full of birds. And everybody believed it. And somebody else said that they turn into mice. And somebody said that they go to the moon, and it takes them two months, and they sleep on the way. And there was a boy and he was looking at the pond with a jam jar. And he waited until it was dark. And he put his ear on the ice. And there was a man on a ship and he was off Africa, and it was hot, and he looked up, and there was a swallow on the rope. And it had a bit of blue on its back, and it was from England, and it was ever so tired. And he gave it some biscuit. And he wrote home about it, but it took a year. And in the spring the boy went down to the pond and he had brought them some towels."
SUBJECT = "Swallows hibernating under water, Olaus Magnus 1555 woodcut, fishermen's net of birds, migration, moon theory"
ORIGIN = {
    "maker": "a very important man with a map with monsters on",
    "today": "they were on the wire on Tuesday",
    "needs": "some towels",
}
MUD, SWALLOW, POND = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, hd, spin = on(w, "ball", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the ball and it is all swallows, they are holding on to each other, and the core is the warm bit in the middle
    FY = -800; PB = "that is the ball and it is all swallows"
    def swallow(q, o, d, k, part, C=SWALLOW):
        s_ = np.cross(o, d); [fill(w, q + d * (x * k), o, d, (b_ * k, 26 * k, 36 * k), c_, part, 446, 1130) for (x, b_, c_) in ((-36, 34, C), (0, 46, C), (36, 38, C))]; fill(w, q + d * 66 * k + o * 3, o, d, (22 * k, 18 * k, 22 * k), MUD, part, 446, 1130)
        for e in (-1, 1):
            fill(w, q + s_ * e * 44 * k - d * 4 * k + o * 5, o, W.unit(s_ * e - d * 0.45), (36 * k, 11, 46 * k), C, part, 446, 1130); fill(w, q + s_ * e * 86 * k - d * 28 * k + o * 5, o, W.unit(s_ * e - d * 0.9), (22 * k, 11, 48 * k), W.BLUE, part, 446, 1130); fill(w, q - d * 82 * k + s_ * e * 16 * k, o, W.unit(-d + s_ * e * 0.35), (12 * k, 11, 58 * k), W.BLUE, part, 446, 1130)
    for g, q in enumerate(W.fibonacci(40)):
        if q[2] < -0.74 or q[1] > 0.86: continue
        o = W.unit(q); a_, b_ = W.tangent_pair(o); t = g * 2.4; swallow(o * (560 + 34 * (g % 3)), o, a_ * math.cos(t) + b_ * math.sin(t), 2.35, PB, SWALLOW if g % 3 else POND)
    # that is the ice, and those are the two men with the net and it is full of birds
    PI = "that is the ice and he has got his ear on it"
    for t in range(2, 7):
        r = 470 + 84 * t; k = round(math.tau * r / 86); [fill(w, P(math.cos(b) * r, 640, math.sin(b) * r), UP, P(-math.sin(b), 0, math.cos(b)), (80, 18, math.tau * r / k * 0.95), W.BLUE if (i * 3 + t) % 5 == 0 else POND, PI, 446, 1130) for i in range(k) for b in [math.tau * (i + 0.5 * (t % 2)) / k] if abs(math.cos(b)) > 0.45 + 0.1 * math.sin(i * 2.4)]
    for e in (-1, 1):
        c = P(e * 560, 658, -260); f = W.unit(P(-e * 0.8, 0, -0.6)); PM = "those are the men with the net"; man(w, c, W.unit(UP + X * e * 0.25), f, (MUD, SWALLOW)[e > 0], 1.4, ((0.9, 0.2), (0.9, 0.2)), 0.4, part=PM); h = c + W.unit(UP + X * e * 0.25) * 274; hd(h, 40, W.unit(f - UP * 0.4), W.BLUE, POND, PM); spin(h + UP * 22, [(0, 66), (3, 40), (40, 36), (42, 8)], PM, lambda m, a, i: POND, 28, 11)
    PN = "and that is the net and it was full"; [fill(w, P(x * 1.25, 770 - 120 * (1 - (x / 330) ** 2) + 0.0 * z, -430 + z), W.unit(P(-0.0007 * x, 1, -0.3)), X, (11, 11, 60), MUD, PN, 446, 1130) for x in range(-300, 301, 66) for z in range(-60, 61, 40)]; [swallow(P(-220 + 110 * g, 730 + 24 * (g % 2), -470), W.unit(P(0, 0.6, -1)), W.unit(P(math.cos(g * 2), 0.3, 0.2)), 1.0, PN) for g in range(5)]
    # that is the boy, he has got some towels, and those are the reeds they all sat on
    PY = "that is the boy and he has brought them some towels"; c = P(-170, FY + 26, -770); f = W.unit(P(0.2, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, POND, 1.7, ((0.8, 0.3), (0.8, 0.3)), 0.0, part=PY); hd(c + UP * 333, 48, W.unit(f + UP * 0.4), W.BLUE, MUD, PY); [fill(w, c + f * 116 + UP * (216 + 24 * m), UP, s_, (76, 20, 110), (MUD, W.BLUE, SWALLOW)[m % 3], "and those are the towels", 446, 1130) for m in range(5)]
    PR = "those are the reeds and it bent"
    for g in range(30):
        a = math.radians(-34 + 248 * g / 29); r = 800 + 50 * (g % 3); q = P(math.cos(a) * r, FY + 20, math.sin(a) * r); L = 8 + (g * 5) % 5; bend = W.unit(P(-math.cos(a), 0, -math.sin(a))); [fill(w, q + UP * (30 + 56 * m) + bend * 1.6 * m * m, bend, W.unit(UP + bend * 0.057 * m), (18, 14, 52), MUD if g % 3 else POND, PR, 446, 1130) for m in range(L)]; ball(q + UP * (56 * L + 30) + bend * 1.6 * L * L, P(26, 62, 26), MUD, PR, 26, 13, None, None)
        if g % 4 == 0: swallow(q + UP * (56 * L * 0.6) + bend * 26, W.unit(-bend + UP * 0.2) * -1, W.unit(UP + X * 0.3), 0.8, PR)
    # that is the bishop and that is his map, and that is the one on the ship and he has got a biscuit
    PO = "that is the bishop and he said I know where they are"; c = P(230, FY + 26, -760); f = W.unit(P(-0.2, 0, -1)); s_ = np.cross(UP, f); spin(c, [(0, 150), (190, 88), (320, 70), (352, 32)], PO, lambda m, a, i: W.BLUE if i % 5 == 0 else SWALLOW, 38, 12); hd(c + UP * 408, 54, f, W.BLUE, MUD, PO); [fill(w, c + UP * (470 + 34 * m) + s_ * (z - 0.5) * (74 - 24 * m), f, UP, (70 - 24 * m, 40, 32), W.BLUE if m == 1 else SWALLOW, PO, 446, 1130) for m in range(3) for z in range(2)]; [fill(w, c + f * 128 + UP * (180 + 50 * j_) + s_ * (z - 1.5) * 54, W.unit(f + UP * 0.2), s_, (47, 12, 51), POND if (z + j_) % 3 else W.BLUE, "and that is his map", 446, 1130) for z in range(4) for j_ in range(3)]

    floors.lay(w, "stones", FY - 6, "and that is the mud and they are asleep in it", MUD, SWALLOW)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the boy and he has brought them some towels", "and those are the towels", "and that is his map", "that is the bishop and he said I know where they are", "those are the men with the net")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ball": eye([-60, 160, -1950], [0, 40, 0], 92),
    "boy": eye([-20, -330, -1850], [0, -560, -760], 52),
    "side": eye([1300, 650, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Nautilus", "membrane": "Buoys", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wolf", "Mass", 2), ("Armadillo", "Charge", 4), ("Axolotl", "Time", 3), ("Triturus", "Space", 4), ("Watusi", "Charge", 2))]
HIVES = []
