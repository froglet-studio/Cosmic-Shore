"""She could not have made that. She is a... well, she DID.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hesaidsheneverunderstoodthemachineandshehadthedrawings"
SEED = 4255
NAME = "He Said It Was His and She Had Brought Her Diary"
DESCRIPTION = "All the bags were like envelopes and they fell over. And you put in an apple and it lay down. And she worked where they made them, and she was called Mattie, and she did not like dolls when she was little, she liked a jack knife and some wood. And she watched. And thirty people were folding them with their hands. And she went home and she drew it, and she drew it at night, and she made one out of wood, and it was wobbly, and you turned the handle. And it went, clack, clack, and it pushed, and it folded, and it stuck, and out came a bag, and it had got a bottom. And it stood up all by itself. And she did a thousand. And then she wanted a proper one, in iron, and a man came to look. And he was ever so interested. And when she went to the office, they said, somebody has had that already. And it was him. And there was a judge. And he said, it is my machine, and everybody knows that a woman could never understand a machine. And she opened her bag. And there was a drawing. And there was another drawing, and there was the wooden one, and there was her diary, and there was Tuesday, and there was Wednesday. And it took sixteen days. And he went smaller and smaller. And she won. And now there is a bag, and it is on the table, and it has got the shopping in, and it is standing up, and there is an apple looking out of the top."
SUBJECT = "Flat-bottomed paper bag machine, Margaret Knight 1871, Charles Annan patent fight, wooden model, diary as evidence"
ORIGIN = {
    "maker": "somebody who liked a jack knife and some wood",
    "today": "I have got the drawings",
    "needs": "an apple that wants to stand up",
}
COURT, MATTIE, BAG = W.TEAMS


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the bag, it is standing up all by itself, and the core is the shopping
    FY = -800; PB = "that is the bag and it stands up all by itself"
    for j_ in range(20):
        y = -640 + 62 * (j_ + 0.5); hw = 545 - 0.02 * (y + 640); hz = 470
        if j_ > 17 and False: continue
        for i in range(17):
            x = (i - 8) * 64
            for z in (-1, 1):
                if z < 0 and math.hypot(x, y) < 455: continue
                if z < 0 and y > 440: continue
                fill(w, P(x, y, z * hz + 30), Z, UP, (60, 14, 58), W.BLUE if abs(i - 8) == 8 or (i * 7 + j_ * 3) % 19 == 0 else BAG, PB, 446, 1130)
        for i in range(15):
            z = (i - 7) * 64 + 30
            if y > 440 + max(0, z + 200) * 0.6: continue
            for e in (-1, 1): fold = 46 * (1 - abs(i - 7) / 7); fill(w, P(e * (hw + 6 - fold), y, z), W.unit(P(e, 0, 0.35 * (1 if i > 7 else -1))), UP, (58, 14, 58), W.BLUE if i == 7 else BAG, "and that is the fold in the side", 446, 1130)
    for i in range(17): [fill(w, P((i - 8) * 64, 628 if z > 0 else 480, z * 470 + 30), Z, W.unit(UP), (34, 14, 40), COURT if i % 2 else BAG, "and that is the zig zag edge", 446, 1130) for z in (-1, 1)]
    for i in range(8): [fill(w, P((i - 3.5) * 128, -664, (j_ - 3) * 128 + 30), UP, X, (120, 18, 120), MATTIE, "and that is the bottom and she thought of it", 446, 1130) for j_ in range(7)]
    # that is the apple and it is looking out of the top, and that is the bread
    PA = "that is the apple and it is looking out"; q = P(-190, 700, -170); ball(q, P(200, 180, 200), MATTIE, PA, 46, 14, lambda v: W.BLUE if v @ W.unit(P(-0.4, 0.4, -0.8)) > 0.9 else MATTIE, None); rod(q + UP * 176, q + P(30, 270, 0), 22, COURT, PA, 40); fill(w, q + P(100, 236, 0), W.unit(P(0, 1, -0.6)), X, (54, 13, 90), COURT, PA, 446, 1130)
    tube(w, [P(250, 540, -190), P(300, 740, -200), P(340, 930, -210)], [92, 92, 66], COURT, "and that is the bread", 11, 50, lambda t, k: W.BLUE if round(t * 7) % 2 else COURT)
    # that is Mattie, she has opened her bag, and there is a drawing and there is another drawing
    PM = "that is Mattie and she has got the drawings"; c = P(-300, FY + 10, -700); f = W.unit(P(0.35, 0, -1)); s_ = np.cross(UP, f); spin(c, [(0, 170), (120, 130), (230, 74), (340, 78), (375, 36)], PM, lambda m, a, i: W.BLUE if m == 0 or i % 6 == 0 else MATTIE, 38, 12); hd(c + UP * 436, 57, f, W.BLUE, COURT, PM); ball(c + UP * 500 - f * 30, P(36, 32, 36), COURT, PM, 24, 12, None, None)
    for e in (-1, 1): tube(w, [c + s_ * e * 74 + UP * 330, c + s_ * e * 120 + f * 60 + UP * 300, c + s_ * e * 110 + f * 126 + UP * 330], [23, 20, 16], MATTIE, PM, 7, 34)
    PD = "and that is the drawing and it goes on and on"
    for m in range(14): x = -170 + 44 * m; fill(w, P(-330 + 46 * m, FY + 330 - 24 * m + (14 if m % 2 else 0) - 0.0 * m, -850 + 10 * abs(m - 5)), W.unit(P(0, 0.35, -1)), X, (92, 12, 44), W.BLUE if m % 3 else BAG, PD, 446, 1130)
    # that is him and he went smaller and smaller, and that is the judge
    PH = "that is him and he went smaller and smaller"
    for g in range(5): k = 1.9 - 0.33 * g; a = math.radians(-60 + 13 * g); c = P(math.cos(a) * 850, FY + 12, math.sin(a) * 820); f = W.unit(P(-0.5, 0, -1)); man(w, c, UP, f, COURT, k, ((0.3, 0.1 + 0.2 * g), (0.3, 0.1 + 0.2 * g)), 0.0, part=PH); h = c + UP * 196 * k; hd(h, max(20, 28 * k), f, W.BLUE, MATTIE, PH); (spin(h + UP * 20 * k, [(0, 48 * k), (2, 29 * k), (48 * k, 27 * k), (50 * k, 6)], PH, lambda m, a_, i: MATTIE, 24, 11) if k > 0.9 else None)
    PJ = "that is the judge and it took him sixteen days"; c = P(700, -430, -330); f = W.unit(P(-0.75, 0, -0.65)); s_ = np.cross(UP, f)
    [fill(w, c + s_ * (i - 1.5) * 60 + UP * (-330 + 56 * j_) + f * 60, f, UP, (57, 18, 53), W.BLUE if (i in (1, 2) and j_ in (2, 3)) else COURT, "and that is where he sits", 446, 1130) for i in range(4) for j_ in range(7)]; [fill(w, c + s_ * (i - 1.5) * 64 + UP * 70 + f * 70, UP, s_, (90, 20, 60), MATTIE, "and that is where he sits", 446, 1130) for i in range(4)]
    spin(c + UP * 80, [(0, 100), (90, 84), (120, 30)], PJ, lambda m, a, i: COURT, 38, 12); h = c + UP * 256; hd(h, 54, f, W.BLUE, W.BLUE, PJ); [ball(h + s_ * e * 58 - UP * (6 + 34 * m), P(26, 24, 26), MATTIE, PJ, 18, 11, None, None) for e in (-1, 1) for m in range(3)]; q = c + UP * 126 + f * 86 - s_ * 90; rod(q, q + UP * 90 + f * 20, 15, MATTIE, PJ, 34); fill(w, q + UP * 112 + f * 24, UP, s_, (40, 38, 76), MATTIE, PJ, 446, 1130)
    # that is the machine, it goes clack clack, and those are all the old bags and they fell over
    PC = "that is the machine and it goes clack clack"; c = P(-640, FY + 20, -340); f = W.unit(P(0.8, 0, -0.6)); s_ = np.cross(UP, f)
    [fill(w, c + s_ * (i - 2) * 58 + UP * (40 + 56 * j_), f, UP, (54, 100, 52), W.BLUE if (i + j_) % 4 == 0 else MATTIE, PC, 446, 1130) for i in range(5) for j_ in range(4) if j_ < 3 or i in (0, 4)]; [spin(c + UP * 250 + s_ * -110, [(0, 60), (220, 60)], PC, lambda m, a, i: BAG, 42, 13, ax=s_)]
    wh = c + f * 80 + UP * 150 + s_ * 40; [fill(w, wh + (s_ * math.cos(b) + UP * math.sin(b)) * 96, s_ * math.cos(b) + UP * math.sin(b), -s_ * math.sin(b) + UP * math.cos(b), (22, 20, 46), COURT, PC, 446, 1130) for m in range(12) for b in [math.tau * m / 12]]; [fill(w, wh + (s_ * math.cos(b) + UP * math.sin(b)) * 46, f, s_ * math.cos(b) + UP * math.sin(b), (14, 14, 70), W.BLUE, PC, 446, 1130) for m in range(5) for b in [math.tau * m / 5]]
    PO = "those are the old ones and they fell over"
    for g in range(9): a = math.radians(-8 + 24 * g); r = 830; c = P(math.cos(a) * r, FY + 60, math.sin(a) * r); d = W.unit(P(-math.sin(a), 0.18, math.cos(a))); n_ = W.unit(np.cross(d, P(math.cos(a), 0, math.sin(a)))); t_ = np.cross(n_, d); [fill(w, c + d * (i - 1.5) * 54 + t_ * z * 38 + n_ * y * 24, n_, d, (72, 12, 51), W.BLUE if i == 3 else (BAG, COURT)[g % 2], PO, 446, 1130) for i in range(4) for z in (-1, 1) for y in (-1, 1)]; ball(c + d * 150 - UP * 10, P(36, 34, 36), MATTIE, PO, 22, 12, None, None)

    floors.lay(w, "steps", FY - 6, "and that is the floor of the court", COURT, MATTIE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is Mattie and she has got the drawings", "and that is the drawing and it goes on and on", "that is him and he went smaller and smaller", "that is the judge and it took him sixteen days", "that is the machine and it goes clack clack")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bag": eye([-60, 160, -1950], [0, 60, 0], 92),
    "mattie": eye([-60, -330, -1850], [-40, -560, -760], 54),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Festmasks", "cytoplasm": ("Leaf", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pike", "Charge", 2), ("Heron", "Time", 4), ("Kingfisher", "Time", 3), ("Mayfly", "Charge", 5), ("Manatee", "Mass", 2))]
HIVES = []
