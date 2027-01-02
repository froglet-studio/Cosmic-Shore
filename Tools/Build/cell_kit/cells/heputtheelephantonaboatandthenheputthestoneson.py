"""Do not let it sneeze. Now. How wet did the boat get?
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "heputtheelephantonaboatandthenheputthestoneson"
SEED = 4308
NAME = "He Was Six and All the Clever Men Had Gone Quiet"
DESCRIPTION = "Somebody gave the lord an elephant. And it was grey and it was as big as a gate house, and nobody had ever seen one. And the lord walked all round it. And he said, how heavy is that. And there was not a pair of scales in the whole of China that you could sit it on. And the clever men all looked at their shoes. And one of them said, we could cut it up. And the elephant looked at him. And there was a little boy, he was the lord's little boy, and he was six. And he said, put it on a boat. And so they did, and there was a plank and it did not like the plank. And it stood in the middle. And the boat went down and down, and the water came right up the side. And he leaned over and he made a mark, just where it was wet. And they got the elephant off, and the boat came up again. And then he said, now stones. And they put stones in, and they were all sorts, and they put in more and more until the water came up to the mark. And there you are! It is as heavy as that. And you can weigh a stone. And they did them one by one, and it took until it was dark. And all the clever men were carrying. And the elephant had a drink out of the river and the mark was wrong again. And his dad did not say anything. He just picked him up and put him on top of it."
SUBJECT = "Cao Chong weighs an elephant with a boat, a water line and stones, son of Cao Cao, buoyancy, about 200 AD"
ORIGIN = {
    "maker": "a boy who was six",
    "today": "a bit more",
    "needs": "one more, no, take that one off",
}
BOAT, ELEPHANT, STONE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, hd = on(w, "ball", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the elephant and it is standing on the boat, and the core is under its tummy
    FY = -800; PE = "that is the elephant and it is as big as a gate house"; E_ = lambda v: W.BLUE if v[1] < -0.72 else ELEPHANT
    ball(P(-110, 720, 0), P(570, 236, 310), ELEPHANT, PE, 78, 18, E_, None)
    for x, z, dx in ((-540, -230, -30), (-500, 250, 20), (330, -330, 90), (380, 280, 60)): tube(w, [P(x, 560, z), P(x + dx * 0.6, 240, z * 1.35), P(x + dx, -80, z * 1.5), P(x + dx, -330, z * 1.4), P(x + dx, -500, z * 1.35)], [96, 88, 80, 78, 92], ELEPHANT, PE, 10, 64, bands=lambda t, i: W.BLUE if t > 0.94 and i % 2 else ELEPHANT)
    PH = "and that is its face and it is being very good"; h = P(610, 620, -330); ball(h, P(186, 196, 176), ELEPHANT, PH, 56, 16, None, None); tube(w, [h + P(60, -90, -120), P(770, 330, -520), P(800, 60, -560), P(740, -190, -590), P(600, -330, -640), P(450, -330, -690), P(400, -230, -720)], [86, 74, 62, 52, 44, 36, 28], ELEPHANT, "and that is its trunk and it is having a sniff", 9, 56, bands=lambda t, i: W.BLUE if int(t * 26) % 5 == 0 else ELEPHANT)
    for e, o, d in ((-1, h + P(-130, 40, -120), W.unit(P(-0.86, 0.1, -0.5))), (1, h + P(90, 40, 120), W.unit(P(0.55, 0.12, 0.8)))):
        n_ = W.unit(np.cross(d, UP)); n_ = n_ if n_[2] < 0 else -n_
        for i in range(4):
            for j_ in range(5):
                if (i == 3 and j_ in (0, 4)) or (i == 2 and j_ == 0): continue
                q = o + d * (50 + 72 * i) + UP * (150 - 76 * j_); fill(w, q, W.unit(n_ + d * 0.18 * (i - 1.5)), d, (71, 15, 67), W.BLUE if i == 1 and j_ in (1, 2, 3) else ELEPHANT, "and those are its ears", 446, 1130) if np.linalg.norm(q) < 1090 else None
    for x, z in ((-90, -150), (120, -130)): ball(h + P(x, 40, z), P(24, 28, 24), STONE, PH, 18, 12, None, None); tube(w, [h + P(x * 1.1, -110, z), h + P(x * 1.3, -210, z - 60), h + P(x * 1.35, -230, z - 150)], [24, 20, 14], W.BLUE, PH, 6, 44)
    tube(w, [P(-690, 760, 0), P(-790, 640, -20), P(-820, 460, -30)], [26, 20, 16], ELEPHANT, PE, 6, 50)
    # that is the boat, it has gone right down, and that is the mark
    PB = "that is the boat and it has gone right down"
    for i in range(23):
        t = (i - 11) / 11.4; x = 930 * t; wd = 520 * (1 - abs(t) ** 2.8) ** 0.5; lift = 230 * abs(t) ** 4
        for e in (-1, 1):
            for j_ in range(3): q = P(x, -690 + 82 * j_ + lift, e * (wd - 60 + 32 * j_)); fill(w, q, W.unit(P(0.5 * t * abs(t), -0.35, e)), X, (78, 17, 76), W.BLUE if j_ == 1 and i % 2 else STONE if j_ == 1 else BOAT, "and that is the mark and he did it" if j_ == 1 else PB, 446, 1130) if np.linalg.norm(q) < 1120 else None
        n = max(1, round(2 * (wd - 70) / 96)); [fill(w, P(x, -580 + lift, (m - (n - 1) / 2) * 96), UP, Z, (74, 16, 91), W.BLUE if (i + m) % 7 == 0 else BOAT, PB, 446, 1130) for m in range(n)]
    # those are the stones and those are the clever men and they are carrying
    PS = "those are the stones and they are all sorts"
    for g in range(26): a = g * 2.399; r = 70 + 230 * math.sqrt(g / 26); s = 34 + 34 * (g * 0.7549 % 1); c = P(-130 + math.cos(a) * r, FY + 30 + (60 if g < 8 else 0) + (56 if g < 3 else 0), -690 + math.sin(a) * r * 0.42); ball(c, P(s * 1.2, s * 0.8, s), STONE, PS, 30, 12, lambda v, g=g: W.BLUE if g % 3 == 0 and v[1] > 0.3 else STONE, None)
    PM = "those are the clever men and they are carrying"
    for g, a in enumerate((-32, 8, 38, 70, 104, 140, 172, 214)): a = math.radians(a); c = P(math.cos(a) * 850, FY + 14, math.sin(a) * 800); f = P(-math.sin(a), 0, math.cos(a)); C = (STONE, BOAT)[g % 2]; man(w, c, W.unit(UP + f * 0.15), f, C, 1.45, ((1.2, 0.6), (1.2, 0.6)), 0.6, part=PM); hd(c + W.unit(UP + f * 0.15) * 284, 41, f, W.BLUE, (ELEPHANT, STONE)[g % 2], PM); ball(c + f * 120 + UP * 178, P(48, 40, 44), STONE, "and that one is heavy", 26, 12, lambda v: W.BLUE if v[1] > 0.5 else STONE, None)
    PK = "that is him and he is six"; c = P(330, FY + 14, -770); f = W.unit(P(-0.35, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, BOAT, 1.35, ((2.2, 0.3), (0.3, 0.4)), 0.0, part=PK); hd(c + UP * 265, 48, f, W.BLUE, STONE, PK, 0.5); [ball(c + UP * 320 + s_ * e * 34, P(22, 22, 22), STONE, PK, 16, 11, None, None) for e in (-1, 1)]

    floors.lay(w, "ripples", FY - 6, "and that is the river", STONE, BOAT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is its trunk and it is having a sniff", "and those are its ears", "and that is its face and it is being very good", "and that one is heavy", "that is him and he is six")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "elephant": eye([-60, 200, -1950], [0, 100, 0], 98),
    "him": eye([0, -330, -1850], [60, -560, -740], 56),
    "side": eye([-1300, 550, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Lightship", "membrane": "Kites", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tadpole", "Time", 4), ("Gerris", "Charge", 4), ("BlanketOctopus", "Space", 4), ("SeaDragon", "Mass", 4), ("Manis", "Time", 4))]
HIVES = []
