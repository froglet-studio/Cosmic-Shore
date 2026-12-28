"""Ready, Yogi? Do not touch the handle. The HANDLE.
"""
import math

import numpy as np

from figures import beast, fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyputthebearintheseatandtheseatwentouttheroof"
SEED = 4241
NAME = "She Had a Sleep and She Was Very High Up and It Went Bang"
DESCRIPTION = "There was a new aeroplane and it was so fast that if you jumped out of it you would come apart. And so they made you a little egg, with a door, and it shut round you, and it had a rocket on. And they did not know if it worked. And nobody put their hand up. And so they asked a bear. And she was two, and she was from the woods, and she was called Yogi. And they gave her something so that she would nod off, and they did up her belts, and there was a bit of fur sticking out. And they went up to thirty five thousand feet. And it said, clunk, and the lid shut. And it went, BANG. And there was a bear in the sky, and she was going faster than anybody had ever gone, any bear, any person. And then there was a parachute, and it was orange and white, and it was very big. And it took her nearly eight minutes to come down. And she could see three counties. And there were men with a lorry, running, and they opened the egg. And she looked at them. And she sniffed. And she had been sick, a bit, and there was a biscuit. And they wrote down, bear fine. And there is a cow in the field and it did not stop chewing. And she never told the other bears. Because who would you tell."
SUBJECT = "Yogi the bear, B-58 Hustler escape capsule test 1962, supersonic ejection seat, parachute landing"
ORIGIN = {
    "maker": "some men with a rocket and a clip board",
    "today": "it went, BANG",
    "needs": "a biscuit, and somebody to undo the belts",
}
BEAR, CHUTE, EGG = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, rod, disc, rows, hd, spin = on(w, "ball", "rod", "disc", "rows", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the egg and it shut round her, and the core is the seat with the rocket on
    FY = -800; PE = "that is the egg and it shut round her"
    rows(P(0, -30, 60), (590, 545, 600), 58, 14, PE, lambda q, m, i: CHUTE if m in (4, 13) else W.BLUE if i % 8 == 0 else EGG, lambda q: q[2] > -0.30)
    for e in range(46): a = math.tau * e / 46; fill(w, P(math.cos(a) * 585, -30 + math.sin(a) * 540, -150), P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (74, 24, 74), W.BLUE if e % 4 == 0 else BEAR, "and that is the edge where the door goes", 446, 1130)
    for t in range(3):
        for g in range(15): a = math.radians(38 + 104 * g / 14); r = 640 + 34 * t; fill(w, P(math.cos(a) * r, math.sin(a) * r * 0.94 - 30, -250 - 74 * t), P(math.cos(a), math.sin(a), 0.4), P(-math.sin(a), math.cos(a), 0), (68, 15, 74), W.BLUE if g % 5 == 2 else EGG, "that is the door and it folds up", 446, 1130)
    # that is the parachute, it is orange and white and it is very big
    PC = "that is the parachute and it took nearly eight minutes"
    spin(P(0, 0, 40), [(1060, 30), (1030, 250), (950, 480), (830, 660), (740, 760)], PC, lambda m, a, i: W.BLUE if int(a / math.tau * 14) % 2 else CHUTE, 66, 13)
    for g in range(14):
        a = math.tau * (g + 0.5) / 14
        if math.sin(a) < -0.75: continue
        rod(P(math.cos(a) * 760, 730, 40 + math.sin(a) * 760), P(math.cos(a) * 330, 560, 60 + math.sin(a) * 260), 11, W.BLUE, "and those are the strings", 46)
    # that is Yogi, she is two, and she has got a belt on
    PB = "that is Yogi and she is looking at three counties"; c = P(-235, -520, -560); f = W.unit(P(0.12, 0, -1)); s_ = np.cross(UP, f)
    ball(c + UP * 105, P(118, 138, 104), BEAR, PB, 40, 14, lambda q: W.BLUE if q @ f > 0.72 else BEAR); h = c + UP * 300 + f * 18; ball(h, P(92, 82, 84), BEAR, PB, 34, 13, None, None); ball(h + f * 86 - UP * 20, P(44, 34, 38), CHUTE, PB, 24, 12, None, None); fill(w, h + f * 130 - UP * 6, f, s_, (34, 18, 24), W.BLUE, PB, 446, 1130)
    for e in (-1, 1):
        ball(h + s_ * e * 74 + UP * 72, P(32, 34, 26), CHUTE, PB, 22, 12, None, None); [fill(w, h + f * 86 + s_ * e * 38 + UP * 26, f, UP, (22, 16, 26), W.BLUE, PB, 446, 1130)]
        tube(w, [c + s_ * e * 112 + UP * 180, c + s_ * e * 160 + UP * 90 + f * 40, c + s_ * e * 120 + UP * 40 + f * 90], [38, 36, 40], BEAR, PB, 9, 40); tube(w, [c + s_ * e * 70 + UP * 20, c + s_ * e * 100 - UP * 4 + f * 100, c + s_ * e * 104 + UP * 26 + f * 150], [48, 44, 50], BEAR, PB, 9, 40, lambda t, k: CHUTE if t > 0.8 else BEAR)
        [fill(w, c + f * (122 - 5 * m) + s_ * e * (12 + 24 * m) + UP * (70 + 34 * m), f, W.unit(UP + s_ * e * 0.7), (24, 18, 40), EGG, "and those are her belts", 446, 1130) for m in range(4)]
    rod(P(-440, -400, -520), P(-440, -250, -540), 30, CHUTE, "that is the handle and you must not touch it", 40); ball(P(-440, -218, -542), P(38, 38, 38), CHUTE, "that is the handle and you must not touch it", 24, 12, None, None)
    # those are the men and they are running, that is the clip board, and that is the lorry
    PM = "those are the men and they are running"
    for g in range(9):
        a = math.radians((-28, -12, 4, 28, 64, 102, 142, 178, 206)[g]); c = P(math.cos(a) * 800, FY + 10, math.sin(a) * 790); f = W.unit(P(-math.cos(a), 0, -math.sin(a) - 0.4)); man(w, c, W.unit(UP + f * 0.15), f, (EGG, BEAR, CHUTE)[g % 3], 1.45, ((0.9, 0.9), (0.4, 1.0)), 0.9, part=PM); hd(c + UP * 284 + f * 42, 41, f, W.BLUE, (CHUTE, EGG, BEAR)[g % 3], PM)
    PK = "and that is the clip board and it says bear fine"; c = P(170, FY + 10, -770); f = W.unit(P(-0.35, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, EGG, 1.75, ((0.9, 0.5), (0.8, 0.7)), 0.0, part=PK); hd(c + UP * 343, 49, W.unit(f - UP * 0.3), W.BLUE, CHUTE, PK); q = c + f * 140 + UP * 262
    for i in range(3):
        for j_ in range(4): fill(w, q + s_ * (i - 1) * 40 + W.unit(UP + f * 0.5) * (j_ - 1.5) * 38, W.unit(f - UP * 0.5), s_, (36, 14, 37), W.BLUE if j_ in (1, 2) and i < 2 else CHUTE, PK, 446, 1130)
    PL = "that is the lorry"; c = P(640, FY + 40, -430); f = W.unit(P(-0.75, 0, -0.65)); s_ = np.cross(UP, f)
    for i in range(6):
        for j_ in range(3): [fill(w, c + f * (i - 2.5) * 56 + s_ * e * 80 + UP * (50 + 54 * j_), s_, f, (51, 16, 53), W.BLUE if (i > 3 and j_ == 1) else BEAR if i > 3 else EGG, PL, 446, 1130) for e in (-1, 1)]
        [fill(w, c + f * (i - 2.5) * 56 + s_ * e * 40 + UP * 200, UP, f, (76, 16, 53), CHUTE, PL, 446, 1130) for e in (-1, 1)]
    for j_ in range(3): [fill(w, c + f * 172 + s_ * e * 40 + UP * (50 + 54 * j_), f, UP, (74, 16, 50), W.BLUE if j_ == 1 else BEAR, PL, 446, 1130) for e in (-1, 1)]
    for x in (-100, 100): [disc(c + f * x + s_ * e * 100 + UP * 14, s_, 48, W.BLUE, PL, 30, 16) for e in (-1, 1)]
    beast(w, P(-590, FY + 6, -520), UP, W.unit(P(0.9, 0, -0.5)), CHUTE, 1.35, legs=70, neck=(66, 20), horns=EGG, part="and that is the cow and it did not stop chewing")

    floors.lay(w, "plots", FY - 6, "and that is the field", CHUTE, BEAR)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the edge where the door goes", "that is Yogi and she is looking at three counties", "and that is the clip board and it says bear fine", "that is the lorry")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "egg": eye([-60, 160, -1950], [0, 60, 0], 92),
    "yogi": eye([-260, -200, -1850], [-250, -330, -560], 46),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Kites", "cytoplasm": ("Feather", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Hops", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Micromys", "Space", 4), ("Squirrel", "Mass", 3), ("Weevil", "Charge", 4), ("Hedgehog", "Time", 2), ("Helix", "Space", 4))]
HIVES = []
