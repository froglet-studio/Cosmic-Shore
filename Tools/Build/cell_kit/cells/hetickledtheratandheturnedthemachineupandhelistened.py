"""Do his tummy! He likes it on his tummy. Listen!
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hetickledtheratandheturnedthemachineupandhelistened"
SEED = 4278
NAME = "They Come Running When They See His Hand"
DESCRIPTION = "There was a man and he studied being happy. And there was not much money in it. And he had some rats, and they were all wrestling. And he had a machine, and it was for hearing bats with. And he put it by the rats, and it went chirp. It went chirp chirp chirp. And you can not hear it, it is too high up, it is only for them. And one morning he came in and he had not even had his coffee. And he said, let us go and tickle some rats. And the other one said, all right. And he put his hand in. And he did the back of its neck, and it rolled over, and he did its tummy. And the machine went mad. And he stopped. And the rat got hold of his finger, and it pulled it back. And after that they always came running. And they ran after his hand all round the box. And if there was a hand that tickled and a hand that only stroked you then they went to the tickle one. And you can not tickle a rat if there is a cat smell. And he wrote to a big important paper and they said, we do not print that. And he went back in. And they were all standing up at the front with their arms up."
SUBJECT = "Tickling rats and their ultrasonic laughter heard with a bat detector, Jaak Panksepp 1997, play chirps at fifty kilohertz"
ORIGIN = {
    "maker": "a man with cold hands",
    "today": "again",
    "needs": "do it again",
}
HAND, RAT, BOX = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, rod, disc, hd = on(w, "ball", "rod", "disc", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is his hand and it is coming, and the core is the tummy
    FY = -800; PH = "that is his hand and it is going to do it"; PR = "that is the rat and he is on his back"
    for i in range(6):
        for j_ in range(4): x, z = (i - 2.5) * 66, (j_ - 1.5) * 62; [fill(w, P(x + 40, 880 + s_ * 44 - 0.0009 * x * x, z + 40), UP * s_, X, (57, 18, 61), W.BLUE if (i, j_) in ((2, 1), (3, 1)) and s_ > 0 else HAND, PH, 446, 1130) for s_ in (-1, 1)]
    for n, (x, z, bx, L) in enumerate(((-150, -60, -300, 1.0), (-55, -110, -120, 1.12), (50, -120, 90, 1.12), (150, -80, 290, 1.0))): tube(w, [P(x + 40, 850, z + 20), P(x * 1.4 + bx * 0.5, 830, z - 160), P(x + bx * 0.9, 690, z - 260), P(x * 0.9 + bx * 0.8, 520, z - 200)], [40, 38, 34, 27], HAND, PH, 9, 46, bands=lambda t, i: W.BLUE if t > 0.88 else BOX if 0.42 < t < 0.5 else HAND)
    tube(w, [P(210, 850, 40), P(400, 760, -40), P(460, 600, -90), P(400, 470, -100)], [42, 40, 34, 27], HAND, PH, 9, 46); tube(w, [P(60, 920, 160), P(80, 930, 330), P(90, 900, 520)], [120, 128, 140], BOX, "and that is his sleeve", 14, 56, bands=lambda t, i: W.BLUE if t < 0.14 else BOX)
    # that is his head and he is laughing, and those are his feet and they are up
    h = P(-690, -90, -120); f = W.unit(P(-0.45, 0.35, -1)); u_ = W.unit(P(-0.75, 0.65, 0.35) - f * (P(-0.75, 0.65, 0.35) @ f)); s_ = np.cross(u_, f); ball(h, P(176, 168, 176), RAT, PR, 48, 15, lambda v: W.BLUE if v @ f > 0.72 else RAT, None); ball(h + f * 168, P(82, 74, 90), RAT, PR, 32, 13, None, None); ball(h + f * 262, P(26, 24, 24), HAND, PR, 15, 12, None, None)
    for e in (-1, 1):
        disc(h + s_ * e * 176 + u_ * 118, W.unit(f + u_ * 0.3), 92, HAND, "and those are his ears", 32, 14, col=lambda t: RAT if t > 0.7 else HAND); fill(w, h + f * 150 + s_ * e * 84 + u_ * 66, W.unit(f + s_ * e * 0.4), W.unit(s_ * e - u_ * 0.6), (16, 16, 44), HAND, "and he has shut his eyes", 446, 1130); fill(w, h + f * 150 + s_ * e * 116 + u_ * 66, W.unit(f + s_ * e * 0.4), W.unit(s_ * e + u_ * 0.9), (16, 16, 40), HAND, "and he has shut his eyes", 446, 1130); [rod(h + f * 216 + s_ * e * 60 - u_ * 8 * m, h + f * 216 + s_ * e * 210 + u_ * (30 - 40 * m), 11, W.BLUE, PR, 46) for m in range(3)]
        for y, L in ((230, 1), (-250, 1.15)): q = P(e * 260 + 60, y, -400); tube(w, [q + P(e * 30, 0, 60), q + P(e * 50, 30 * np.sign(y), -60), q + P(e * 40, 60 * np.sign(y), -150)], [48, 38, 28], RAT, "and those are his feet and they are in the air", 9, 44); [tube(w, [q + P(e * 40, 60 * np.sign(y), -160), q + P(e * 40 + z * 40, 60 * np.sign(y) + 34, -200)], [14, 12], HAND, "and those are his feet and they are in the air", 6, 26) for z in (-1, 0, 1)]
    fill(w, h + f * 206 - u_ * 74, W.unit(f - u_ * 0.5), s_, (40, 18, 70), HAND, "and he is laughing", 446, 1130); [fill(w, h + f * 214 - u_ * 48 + s_ * z * 13, f, u_, (20, 15, 30), W.BLUE, "and he is laughing", 446, 1130) for z in (-1, 1)]
    ts = [P(470, -170, 40), P(640, -260, -60), P(800, -200, -180), P(850, -20, -260), P(760, 110, -330), P(650, 60, -380)]; tube(w, ts, [46, 40, 34, 28, 22, 16], HAND, "and that is his tail", 8, 44, bands=lambda t, i: RAT if int(t * 22) % 3 == 0 else HAND)
    for m in range(4): r = 330 + 62 * m; [fill(w, h + f * 200 + W.unit(f * -0.0 - s_ * 0 + P(math.cos(b), math.sin(b), -0.1)) * r * 0.9 + P(0, 40, 0), P(0, 0, -1), P(-math.sin(b), math.cos(b), 0), (15, 13, 52), BOX if m % 2 else W.BLUE, "and that is the laughing and you can not hear it", 446, 1130) for i in range(-3, 4) for b in [math.radians(118 + i * (15 - 1.5 * m))] if i % 2 == 0 or m % 2]
    # those are the men and that is the machine for bats, and those are the ones who are next
    PM = "that is the man with the machine for bats"; c = P(-180, FY + 10, -770); g_ = W.unit(P(0.3, 0, -1)); t_ = np.cross(UP, g_); man(w, c, UP, g_, BOX, 1.8, ((0.9, 0.5), (0.3, 0.9)), 0.0, part=PM); hd(c + UP * 353, 51, g_, W.BLUE, RAT, PM); [disc(c + UP * 353 + t_ * e * 62, t_ * e, 30, HAND, PM, 18, 13) for e in (-1, 1)]; [fill(w, c + g_ * 136 + UP * 250 + t_ * ((i - 0.5) * 50 - 60) + UP * (j_ * 46), g_, UP, (45, 26, 41), HAND if j_ else W.BLUE, "and that is the machine for bats", 446, 1130) for i in range(2) for j_ in range(2)]
    PN = "those are the ones who are next"
    for g in range(11):
        a = math.radians(-60 + 26 * g) if g > 1 else math.radians((-62, -40)[g]); q = P(math.cos(a) * 780, FY + 84, math.sin(a) * 760); d = W.unit(P(-math.cos(a), 0, -math.sin(a)) if g > 1 else P(-0.5, 0, -0.9)); s2 = np.cross(UP, d); ball(q, P(62, 88, 62), (RAT, W.BLUE, HAND)[g % 3] if g % 3 != 1 else RAT, PN, 30, 12, None, None); k = q + UP * 118 + d * 18; ball(k, P(48, 44, 52), RAT, PN, 22, 12, None, None); [disc(k + s2 * e * 46 + UP * 38, d, 27, HAND, PN, 18, 11) for e in (-1, 1)]; [tube(w, [q + s2 * e * 52 + UP * 40, q + s2 * e * 74 + UP * 96 + d * 20, q + s2 * e * 66 + UP * 152 + d * 26], [15, 13, 11], RAT, PN, 6, 28) for e in (-1, 1)]; fill(w, k + d * 60 - UP * 4, d, UP, (18, 16, 18), HAND, PN, 446, 1130)

    floors.lay(w, "plait", FY - 6, "and that is the box and it is all sawdust", BOX, RAT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and he has shut his eyes", "and he is laughing", "that is the man with the machine for bats", "and that is the machine for bats", "and those are his feet and they are in the air")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tummy": eye([-60, 160, -1950], [0, 60, 0], 94),
    "bats": eye([0, -330, -1850], [0, -560, -760], 52),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Molecule", "membrane": "Birdcages", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coneflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SwordBill", "Space", 4), ("MoleCricket", "Time", 4), ("Ichneumon", "Charge", 4), ("Dynastes", "Mass", 4), ("Panorpa", "Space", 4))]
HIVES = []
