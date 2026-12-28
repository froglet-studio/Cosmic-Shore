"""You are new. They are always new.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thetortoisemetthecaptainandhemettheladywiththephone"
SEED = 4233
NAME = "He Was Already Old When They Took the First Photograph"
DESCRIPTION = "There is a tortoise and he lives at a big house on an island and he is eating the lawn. And he is nearly two hundred. And when he came there were no light bulbs. And there was a man with a big hat and brass buttons, and he patted him, and he had cold hands. And then there was another man. And there have been a lot of men, and they have all lived in the house, and they have all come out on the grass and said, hello, old boy. And there was one with whiskers, and one with a horse, and one with a car, and there was a king, and there was a lady with a phone. And he has got a photograph and it is brown, and he is in it, and he looks just the same. And everybody else in it has gone. And he cannot see very well now, and he cannot smell. And so there is a man who comes on a Sunday with a glove, and he feeds him with his hand, a banana, and a carrot, and some lettuce. And he has got a friend, and the friend is called David, and for a long time they thought that David was a lady. And he likes the tennis. He likes the noise, tock, tock. And when it is sunny he puts his neck out all the way and he goes to sleep like that. And they come out and they say, is he. And he is not."
SUBJECT = "Jonathan the tortoise of St Helena, oldest land animal, governors of Plantation House, photograph about 1886"
ORIGIN = {
    "maker": "a man with cold hands and brass buttons",
    "today": "you are new",
    "needs": "a banana, and it is Sunday",
}
SHELL, LAWN, MEN = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is him, he is nearly two hundred, and the core is the sun and it is warm on his back
    FY = -800; PS = "that is his shell and he has had it all the time"
    for m in range(9):
        t0, t1 = m / 9, (m + 1) / 9; ph0, ph1 = math.radians(90 * t0), math.radians(90 * t1 * 0.97); r = 700 * math.cos((ph0 + ph1) / 2); y = -770 + 330 * math.sin((ph0 + ph1) / 2); k = max(6, round(math.tau * r / 60)); L = math.hypot(700 * (math.cos(ph0) - math.cos(ph1)), 330 * (math.sin(ph1) - math.sin(ph0)))
        for i in range(k):
            a = math.tau * (i + 0.5) / k; o = P(math.cos(a), 0, math.sin(a)); ph = (ph0 + ph1) / 2; n_ = W.unit(o * math.cos(ph) * 330 + UP * math.sin(ph) * 700); al = W.unit(-o * math.sin(ph) * 700 + UP * math.cos(ph) * 330); seg = (a / math.tau * 12) % 1; edge = seg < 0.10 or seg > 0.90 or m in (2, 5); fill(w, o * r * (1.0) + UP * (y + 14 * math.sin(math.pi * seg)) , n_, al, (math.tau * r / k * 0.92, 14, L * 0.92), W.BLUE if edge else LAWN if (m in (0, 1) and int(a / math.tau * 12) % 2) else SHELL, PS, 446, 1130)
    # that is his neck, it is all the way out, and that is his face and he is not
    PN = "that is his neck and it is all the way out"; pts = [P(-430, -700, -360), P(-610, -560, -450), P(-650, -320, -470), P(-600, -90, -480), P(-520, 80, -520)]; tube(w, pts, [104, 86, 74, 70, 74], SHELL, PN, 12, 46, lambda t, k: W.BLUE if round(t * 15) % 4 == 3 else SHELL, th=14)
    h = P(-470, 170, -540); f = W.unit(P(0.55, 0.05, -1)); s_ = W.unit(np.cross(UP, f)); PH = "and that is his face and he is asleep"; ball(h, P(118, 92, 118), SHELL, PH, 40, 14, None, None); [fill(w, h + f * 112 + s_ * (i - 1) * 46 - UP * (22 + 8 * abs(i - 1)), f, s_, (32, 20, 43), MEN, PH, 446, 1130) for i in range(3)]
    for e in (-1, 1): [fill(w, h + f * (84 - 5 * abs(m)) + s_ * e * (60 + 17 * m) + UP * (26 - 9 * (1 - abs(m))), W.unit(f + s_ * e * 0.7), W.unit(s_ - UP * e * 0.5 * m), (18, 26, 26), MEN, PH, 446, 1130) for m in (-1, 0, 1)]; [fill(w, h + f * 118 + s_ * e * 15 + UP * 16, f, UP, (10, 14, 12), W.BLUE, PH, 446, 1130)]
    for (a, d0) in ((-52, 0.3), (-140, 0.2), (40, 0.2), (140, 0.2)): o = P(math.cos(math.radians(a)), 0, math.sin(math.radians(a))); tube(w, [o * 560 + UP * -700, o * 730 + UP * -720, o * 800 + UP * -790], [92, 86, 78], SHELL, "and those are his feet", 11, 46, lambda t, k: W.BLUE if k % 4 == 3 else SHELL); [fill(w, o * (872) + P(-o[2], 0, o[0]) * 42 * e + UP * -782, UP, o, (34, 18, 50), W.BLUE, "and those are his feet", 446, 1130) for e in (-1, 0, 1)]
    # those are all the men and they have all lived in the house, that is the hat, those are the whiskers, that is the king and that is the lady with the phone
    PM = "those are all the men and they all said hello old boy"
    for g in range(9):
        a = math.radians(-34 + 26 * g); c = P(math.cos(a) * 905, FY + 10, math.sin(a) * 860); f = W.unit(P(-math.cos(a) * 0.8, 0, -math.sin(a) * 0.5 - 0.5)); C = (MEN, LAWN)[g % 2]; man(w, c, UP, f, C, 1.4, ((0.8, 0.2), (0.1, 0.3)), 0.0, part=PM); q = c + UP * 274; hd(q, 40, f, W.BLUE, (LAWN, SHELL)[g % 2], PM); s2 = np.cross(UP, f)
        if g % 3 == 0: [fill(w, q + s2 * x * 34 + UP * (40 + 26 * m), f, UP, (31, 16, 24), MEN if m else W.BLUE, PM, 446, 1130) for x in range(-2, 3) for m in range(3 - abs(x))]
        elif g % 3 == 1: spin(q + UP * 28, [(0, 64), (2, 38), (74, 40), (76, 8)], PM, lambda m, a_, i: MEN, 28, 11)
        else: spin(q + UP * 30, [(0, 40), (30, 44)], PM, lambda m, a_, i: LAWN, 24, 12); [fill(w, q + UP * 78 + (X * math.cos(b) + Z * math.sin(b)) * 44, X * math.cos(b) + Z * math.sin(b), UP, (15, 11, 30), LAWN, PM, 446, 1130) for m in range(7) for b in [math.tau * m / 7]]
    PL = "that is the lady with the phone"; c = P(360, FY + 10, -770); f = W.unit(P(-0.9, 0, -0.5)); spin(c, [(0, 112), (150, 66), (270, 54)], PL, lambda m, a, i: W.BLUE if i % 4 == 0 else MEN, 34, 11); hd(c + UP * 320, 45, f, W.BLUE, SHELL, PL, 1.0); s2 = np.cross(UP, f); rod(c + s2 * 46 + UP * 230, c + s2 * 30 + f * 100 + UP * 290, 20, W.BLUE, PL, 34); [fill(w, c + s2 * 30 + f * 114 + UP * (290 + 40 * (m - 0.5)), f, UP, (50, 13, 38), LAWN if m else W.BLUE, PL, 446, 1130) for m in (0, 1)]
    # and that is the photograph and it is brown, he is in it
    PP = "that is the photograph and he looks just the same"; c = P(640, 190, -330); n_ = W.unit(P(-0.55, 0, -1)); s_ = np.cross(UP, n_)
    for i in range(9):
        for j_ in range(7): e = i in (0, 8) or j_ in (0, 6); y = j_ - 3; x = i - 4; tor = (y == -1 and abs(x) <= 2) or (y == 0 and abs(x) <= 1) or (y == 0 and x == -3) or (y == -2 and abs(x) == 2); fill(w, c + s_ * x * 50 + UP * y * 50 + n_ * (12 if tor else 0), n_, UP, (47, 26 if e else 13, 47), W.BLUE if e else SHELL if tor else MEN, PP, 446, 1130)
    PB = "and that is the man with the glove and that is the banana"; c = P(-160, FY + 10, -780); f = W.unit(P(-0.7, 0, -0.75)); man(w, c, UP, f, LAWN, 1.6, ((0.8, 1.6), (0.1, 0.3)), 0.2, part=PB); hd(c + UP * 314, 46, W.unit(f + UP * 0.5), W.BLUE, MEN, PB); q = c + f * 110 + UP * 400; [fill(w, q + X * (-30 + 28 * m) + UP * (7 * (m - 1) ** 2 + 20), Z, W.unit(P(1, 0.4 * (m - 1), 0)), (26, 22, 28), W.BLUE if m == 0 else MEN, PB, 446, 1130) for m in range(3)]

    floors.lay(w, "plots", FY - 6, "and that is the lawn and he does it himself", LAWN, MEN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is his face and he is asleep", "that is the lady with the phone", "and that is the man with the glove and that is the banana")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-60, 160, -1950], [0, -40, 0], 92),
    "face": eye([-300, 100, -1850], [-420, -60, -520], 52),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Campfires", "membrane": "Climbers", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Stapelia", "element": "Time", "count": 3, "cap": 6, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chameleon", "Charge", 2), ("Poodle", "Mass", 4), ("Argusianus", "Time", 4), ("Seal", "Mass", 2), ("Phrynosoma", "Space", 4))]
HIVES = []
