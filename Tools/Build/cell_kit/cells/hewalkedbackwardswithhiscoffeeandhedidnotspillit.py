"""Mind out! I can not see where I am going! But LOOK, not a drop!
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hewalkedbackwardswithhiscoffeeandhedidnotspillit"
SEED = 4309
NAME = "He Was Still at School and He Hit the Door"
DESCRIPTION = "It is always too full. And you walk, and it goes this way, and it goes that way, and it goes on your shoe. And there was a boy in Korea and he was still at school. And he thought, it is not me, it is the coffee. And he put a cup on a machine and he shook it. And a cup has got a little tune, and it is about four in a second. And that is just how you walk! You are rocking it. And it goes up a bit more with every step, and it is like when you push somebody on a swing. And the coffee can not help it. And so what do you do. And he tried a tall thin glass and that was better. And he held it from the top like a claw, with his fingers hanging down. And that was good! And it looked as if he had stolen it. And then he turned round and he walked backwards. And it did not spill! And that is because you are no good at it, and you go all higgledy piggledy, and the coffee can not get a rhythm. And so he wrote it all down and they gave him a prize. And he went right across the room with a full cup and there was not a drop. And everybody clapped. And there was a step. And there was a lady with a tray, and she was walking backwards as well."
SUBJECT = "Ig Nobel prize 2017, coffee spilling, walking backwards and the claw hand grip, sloshing resonance"
ORIGIN = {
    "maker": "a boy at school in Korea",
    "today": "slosh",
    "needs": "ow, there is a step",
}
CUP, COFFEE, CLAW = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, hd, spin = on(w, "ball", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the cup, and the core is the coffee, it is trying to get out, and it is full right up
    FY = -800; PC = "that is the cup and it is too full"
    spin(P(0, 0, 0), [(-600, 330), (-560, 420), (-380, 500), (-60, 560), (270, 600)], PC, lambda m, a, i: None if m == 3 and math.sin(a) < -0.55 else W.BLUE if m == 1 and i % 2 or (m == 3 and i % 7 == 0) else CUP, 74, 18)
    tube(w, [P(560, 190, 60), P(760, 230, 40), P(900, 60, 10), P(880, -160, 0), P(740, -290, 10), P(530, -270, 40)], [52, 56, 58, 58, 54, 48], CUP, "and that is the handle", 9, 56, bands=lambda t, i: W.BLUE if int(t * 22) % 6 == 0 else CUP)
    # that is the coffee and it goes this way and then it goes that way
    PF = "that is the coffee and it is going over"
    for ri in range(3):
        r = 470 + 56 * ri; k = round(math.tau * r / 78); [fill(w, P(math.cos(a) * r, 300 + 95 * math.cos(a) + 34 * math.sin(3 * a + ri), math.sin(a) * r), W.unit(P(-0.35, 1, 0.2 * math.cos(3 * a))), P(-math.sin(a), 0, math.cos(a)), (52, 15, math.tau * r / k * 0.92), W.BLUE if (i + ri) % 6 == 0 else COFFEE, PF, 446, 1130) for i in range(k) for a in [math.tau * i / k]]
    for g in range(7):
        a = math.radians(-54 + 18 * g); d = P(math.cos(a), 0, math.sin(a)); [fill(w, d * (610 + 66 * m) + UP * (420 + 190 * math.sin(0.75 * m + 0.35) - 26 * abs(g - 3)), W.unit(UP * (1 - 0.35 * m) + d * 0.7), W.unit(d + UP * (0.9 - 0.5 * m)), (62 - 7 * m, 15, 92), W.BLUE if m == 3 else COFFEE, "and that is the big wave", 446, 1130) for m in range(4)]; ball(d * (930 - 20 * (g % 2)) + UP * (470 - 46 * (g % 3)), P(27, 31, 27), COFFEE, "and that is what goes on your shoe", 20, 12, None, None)
    # that is the claw, it is how you have to hold it
    PW = "that is the claw and it looks as if he has stolen it"; tube(w, [P(-430, 1010, 160), P(-300, 940, 130), P(-150, 860, 60)], [84, 74, 70], CLAW, PW, 9, 56, bands=lambda t, i: W.BLUE if t < 0.3 else CLAW); ball(P(-40, 800, 0), P(150, 72, 130), CLAW, PW, 48, 15, None, None)
    for g in range(5): a = math.radians(-150 + 62 * g); d = P(math.cos(a), 0, math.sin(a)); tube(w, [P(-40, 790, 0) + d * 130, P(-20, 790, 0) + d * 330, d * 560 + UP * 640, d * 640 + UP * 480], [42, 38, 33, 24], CLAW, PW, 7, 52)
    # that is him and he is walking backwards, and those are his feet, and that is the lady
    PM = "that is him and he is walking backwards"; c = P(-230, FY + 14, -770); f = W.unit(P(-0.85, 0, -0.5)); s_ = np.cross(UP, f); u_ = W.unit(UP - f * 0.12); man(w, c, u_, f, CLAW, 1.95, ((1.0, 0.8), (0.3, 0.2)), 1.0, part=PM); hd(c + u_ * 382, 56, W.unit(f + s_ * 0.6), W.BLUE, COFFEE, PM); q = c + f * 176 + UP * 236; spin(q, [(0, 30), (62, 40)], "and there is not a drop", lambda m, a, i: W.BLUE if i % 3 == 0 else CUP, 28, 12)
    PS = "that is the step and it was there all the time"; [fill(w, P(40 + 40 * k_, FY + 34 + 44 * k_, -790 + 84 * i), UP, Z, (150 - 80 * k_, 40, 79), W.BLUE if i % 3 == 0 else COFFEE, PS, 446, 1130) for k_ in range(2) for i in range(4)]
    PL = "that is the lady and she is walking backwards as well"; c = P(370, FY + 14, -700); f = W.unit(P(0.9, 0, -0.4)); s_ = np.cross(UP, f); spin(c, [(0, 116), (150, 80), (240, 74), (312, 38)], PL, lambda m, a, i: W.BLUE if i % 5 == 0 else CUP, 42, 13); hd(c + UP * 372, 53, f, W.BLUE, CLAW, PL, 0.9); q = c + f * 140 + UP * 240; [fill(w, q + f * i * 60 + s_ * j_ * 60, UP, f, (56, 14, 56), COFFEE, "and that is her tray", 446, 1130) for i in (-0.5, 0.5) for j_ in (-1, 0, 1)]; [spin(q + s_ * j_ * 62 + UP * 12, [(0, 22), (46, 28)], "and that is her tray", lambda m, a, i: CUP, 24, 11) for j_ in (-1, 0, 1)]
    PP = "and those are the people and they are clapping"
    for g in range(7): a = math.radians(4 + 28.7 * g); c = P(math.cos(a) * 840, FY + 14, math.sin(a) * 840); f = P(-math.cos(a), 0, -math.sin(a)); C = (CLAW, CUP, COFFEE)[g % 3]; man(w, c, UP, f, C, 1.6, ((1.3, 0.9), (1.3, 0.9)), 0.0, part=PP); hd(c + UP * 314, 45, f, W.BLUE, (COFFEE, CLAW, CUP)[g % 3], PP, 0.6 if g % 2 else 0)

    floors.lay(w, "rays", FY - 6, "and that is the floor and there is some on it already", CLAW, COFFEE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the big wave", "and that is what goes on your shoe", "that is him and he is walking backwards", "and there is not a drop", "that is the step and it was there all the time", "that is the lady and she is walking backwards as well", "and that is her tray")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cup": eye([-60, 260, -1950], [0, 80, 0], 98),
    "step": eye([0, -330, -1850], [40, -560, -740], 56),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Molecule", "membrane": "Buoys", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Meleagris", "Space", 4), ("Musca", "Time", 4), ("Gallus", "Mass", 4), ("Squirrel", "Space", 2), ("Goose", "Time", 4))]
HIVES = []
