"""Two weeks! No washing! And then we give it to the chicken.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hehadtoproveitwassafetohaveabeardatwork"
SEED = 4273
NAME = "Four of Them Grew One and Nobody Would Sit Next to Them"
DESCRIPTION = "There was a man and he worked in a laboratory with germs, and he had got a beard. And the boss said, is that safe, and who goes home and gives his wife a kiss. And so somebody had to find out. And four of them said, all right. And they grew one, and it took them seventy three days, and one was ginger, and one of them only had bits. And then they put a white coat on, and they squirted them with germs, right in the beard, on purpose. And then they had to wait. And then they had to wash it, with soap. And then they looked, and there were some still in there. And they had moved in. And so they had to see if you could catch it. And there was a dummy, and it was just a head, and they gave it a beard, and it was a real one, and it was called nothing. And they squirted that. And then there were some chickens. And they had to hold up the chickens, one at a time, and rub their faces on the beard for five minutes. And the chicken looked at him. And he looked at the chicken. And it was the longest five minutes that anybody ever had. And there was a man at the door and he had come about the radiator. And it is all written down, with a picture. And it says that you should wash it. And one of them kept his. And there were three wives, and they had a meeting. And the dummy got a job in a shop window at Christmas."
SUBJECT = "Microbiological laboratory hazard of bearded men, 1967, Ig Nobel, mannequin with a beard, chickens rubbed on a beard"
ORIGIN = {
    "maker": "a man who is itching",
    "today": "do not touch it",
    "needs": "the day after tomorrow",
}
COAT, BEARD, GERM = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is his face and he has got a beard, and the core is his face and he is being very brave
    FY = -800; PF = "that is his face and he is being brave"; PB = "that is the beard and it is a real one"
    for ri in range(6):
        r = 470 + 62 * ri; k = round(math.tau * r / 60)
        for i in range(k):
            a = math.tau * (i + 0.5 * (ri % 2)) / k; x, y = math.cos(a) * r, math.sin(a) * r
            z = -300 + 0.5 * (r - 450)
            if y > 60 or ri > 4 and y > -200: continue
            if abs(x) > 640: continue
            wav = 26 * math.sin(i * 1.9 + ri); fill(w, P(x, y + 0.15 * wav, z - 30 - 0.4 * wav), W.unit(P(math.cos(a) * 0.5, math.sin(a) * 0.3, -1)), W.unit(P(math.cos(a) * 0.35 + 0.1 * math.sin(i), math.sin(a) * 0.6 - 0.7, 0)), (30, 22, 66), W.BLUE if (i * 5 + ri) % 17 == 0 else BEARD, PB, 446, 1130)
    for t in range(6):
        y = -720 - 0 * t
    for i in range(-7, 8):
        for m in range(4): x = i * 48; q = P(x * (1 - 0.05 * m), -430 - 62 * m - 0.0002 * x * x * -1 - (60 if False else 0), -420 - 34 * m + 0.0009 * x * x + 14 * math.sin(i * 2 + m)); fill(w, q, W.unit(P(0.0015 * x, -0.2, -1)), W.unit(P(0.12 * math.sin(i * 1.7 + m), -1, -0.3)), (32, 22, 60), W.BLUE if (i + m * 4) % 13 == 0 else BEARD, PB, 446, 1130) if m < 4 - abs(i) // 3 else None
    for e in (-1, 1):
        for m in range(6): fill(w, P(e * (70 + 74 * m), -30 - 6 * m + 5 * m * m * (0.6 if m < 5 else 0.9), -470 + 16 * m), W.unit(P(e * 0.2, 0.1, -1)), W.unit(P(e, -0.15 + 0.14 * m, 0)), (66 - 8 * m, 30, 70), BEARD, "and that is the moustache", 446, 1130)
        q = P(e * 330, 330, -330); spin(q, [(0, 150), (26, 150)], "and those are his goggles", lambda m, a, i: GERM, 50, 22, ax=-Z); disc(q + Z * 10, -Z, 118, W.BLUE, "and those are his goggles", 40, 14, col=lambda t: COAT if t < 0.35 else W.BLUE)
        [fill(w, P(e * (520 + 50 * m), 330 - 4 * m, -290 + 66 * m), W.unit(P(e * 0.7, 0, -0.7)), W.unit(P(e, 0, 1)), (44, 20, 76), GERM, "and those are his goggles", 446, 1130) for m in range(4)]; ball(P(e * 640, 120, 0), P(60, 130, 90), COAT, PF, 40, 14, None, None)
    for i in range(9):
        for j_ in range(4): x = (i - 4) * 84; y = 560 + 74 * j_ - 0.00045 * x * x; fill(w, P(x, y, -240 + 110 * j_), W.unit(P(x * 0.001, 0.2 + 0.3 * j_, -1)), X, (72, 22, 79), COAT if j_ < 2 else BEARD, PF if j_ < 2 else "and that is his hair", 446, 1130)
    [fill(w, P(e * (250 + 60 * m), 520 + 14 * m - 5 * m * m, -330), -Z, X, (34, 26, 56), BEARD, "and those are his eyebrows", 446, 1130) for e in (-1, 1) for m in range(4)]
    # those are the germs and they have moved in
    PG = "those are the germs and they have moved in"
    for g in range(11):
        a = math.radians(188 + 16.4 * g); r = 640 + 60 * (g % 2); q = P(math.cos(a) * r, math.sin(a) * r * 0.92 - 0, -420 + 0.2 * abs(math.cos(a)) * 300); ball(q, P(1, 1, 1) * (40 + 7 * (g % 3)), GERM, PG, 26, 13, lambda v: W.BLUE if v[2] < -0.72 else GERM, None); [fill(w, q + W.unit(P(math.cos(b), math.sin(b), -0.3)) * (62 + 7 * (g % 3)), W.unit(P(-math.sin(b), math.cos(b), 0)), W.unit(P(math.cos(b), math.sin(b), -0.3)), (13, 13, 30), GERM, PG, 446, 1130) for m in range(7) for b in [math.tau * m / 7]] if q[1] > -720 else None
    # that is the chicken and she has got to do it for five minutes, and that is the man and he is holding her
    def hen(c, f, k, part, C):
        s_ = W.unit(np.cross(UP, f)); ball(c, P(74, 66, 74) * k, C, part, max(22, 32 * k), 13, lambda v: W.BLUE if v @ f > 0.6 else C, None); h = c + UP * 92 * k + f * 58 * k; ball(h, P(34, 38, 34) * k, C, part, max(18, 21 * k), 12, None, None); fill(w, h + f * 46 * k, UP, f, (18 * k, 16 * k, 30 * k), GERM, part, 446, 1130); [fill(w, h + UP * (44 - 4 * abs(m)) * k + f * 18 * m * k, s_, W.unit(UP + f * m * 0.3), (15 * k, 13, 28 * k), GERM, part, 446, 1130) for m in (-1, 0, 1)]; [fill(w, h + s_ * e * 32 * k + f * 14 * k, s_ * e, UP, (13, 13, 14), GERM, part, 446, 1130) for e in (-1, 1)]; [fill(w, c - f * (72 + 22 * m) * k + UP * (34 + 34 * m) * k + s_ * z * 24 * k, W.unit(UP + f), W.unit(UP - f * 0.6 + s_ * z * 0.2), (24 * k, 12, 46 * k), C, part, 446, 1130) for m in range(2) for z in (-1, 0, 1)]; [fill(w, c + s_ * e * 78 * k - f * 8 * k, s_ * e, f, (56 * k, 13, 74 * k), W.BLUE, part, 446, 1130) for e in (-1, 1)]
    PM = "that is the man and he is holding up the chicken"; c = P(-200, FY + 10, -770); f = W.unit(P(0.6, 0, -0.8)); man(w, c, UP, f, COAT, 1.8, ((1.0, 0.5), (1.0, 0.5)), 0.0, part=PM); hd(c + UP * 353, 51, f, W.BLUE, GERM, PM); hen(c + f * 200 + UP * 262, W.unit(P(-0.3, 0, -1)), 1.0, "that is the chicken and she is next", COAT)
    PC = "those are the chickens and they are in a queue"
    for g in range(9): a = math.radians(-46 + 31 * g); q = P(math.cos(a) * 800, FY + 84, math.sin(a) * 780); hen(q, W.unit(P(math.sin(a), 0, -math.cos(a))), 0.95, PC, (COAT, BEARD, COAT)[g % 3]); [rod(q - UP * 58 + X * z * 22, q - UP * 82 + X * z * 22, 13, GERM, PC, 24) for z in (-1, 1)]

    floors.lay(w, "harlequin", FY - 6, "and that is the laboratory and they have washed it", GERM, COAT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the moustache", "and those are his goggles", "that is the man and he is holding up the chicken", "that is the chicken and she is next", "those are the germs and they have moved in")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "beard": eye([-60, 160, -1950], [0, 0, 0], 92),
    "chicken": eye([0, -330, -1850], [0, -560, -760], 52),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Birdcages", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Charge", 4), ("Pteridophora", "Time", 4), ("Pseudobiceros", "Space", 4), ("Ailurus", "Mass", 4), ("Tapirus", "Mass", 2))]
HIVES = []
