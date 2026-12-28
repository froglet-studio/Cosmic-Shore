"""Do not drink it. No, that one is the experiment.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "heputhistoothinafizzydrinkandwentonholiday"
SEED = 4358
NAME = "It Was Only a Bit Brown and Everybody Had Said"
DESCRIPTION = "And everybody says it. They say that if you put your tooth in it at night then there is not any tooth in the morning. And it was somebody's cousin who saw it. And so he had a tooth, because it had come out on a toffee. And he got a glass and he poured some in, and it fizzed all round it, and it was very frightened. And he wrote on the glass, do not drink. And he put a saucer on. And he went to bed and he did not sleep. And in the morning it was there! And it was sitting on the bottom and it looked just the same, only a bit cross. And he did an orange one in the next glass, and it was worse. And he did a nail, and it came up lovely. And he did a penny and you could see the Queen's nose. And then they went on holiday and he forgot. And when they came home there was a fur hat on the top of it. And he got it out with a fork. And it was brown and it was soft at the edges like a sweet, and it was still a tooth. And so it is not true, not in one night. And he put it under the pillow. And there was a note, and it said, no thank you."
SUBJECT = "The old wives tale that a tooth dissolves overnight in cola, tested in a glass on the window sill"
ORIGIN = {
    "maker": "a tooth that came out on a toffee",
    "today": "a glass with a label on it",
    "needs": "somebody's cousin",
}
TOOTH, FIZZ, GLASSB = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    def mask(fn, z, part, s=74):
        for i in range(-14, 15):
            for j_ in range(-14, 15):
                x, y = i * s + s / 2 * (j_ % 2), j_ * s * 0.97 + 10; C = fn(x, y)
                if C is not None and 468 < math.hypot(x, y) < 1062 and y > -700: fill(w, P(x, y, z), P(0, 0, -1), UP, (s - 5, 18, s - 7), C, part, 446, 1130)
    # that is the tooth and it is a bit cross, and the core is its tummy and it is full of fizz
    FY = -800; PT0 = "that is the tooth and it is still a tooth"; PG = "and that is the glass"; PF = "and that is the fizz"
    def tooth(x, y):
        a = abs(x)
        if y > 0: hw = 640 - 0.0006 * max(0, y - 300) ** 2; top = 640 + 90 * math.cos(x / 640 * math.tau); return (W.BLUE if y > top - 90 else TOOTH) if a < hw and y < top else None
        if a < 640 + 0.35 * y * 0.6 and (a > 150 + 0.42 * (-y - 250) * -1 + 60 or y > -420): return FIZZ if y < -560 else TOOTH
        return None
    mask(tooth, 30, PT0)
    for e in (-1, 1): fill(w, P(e * 300, 420, 14), P(0, 0, -1), W.unit(P(1, -e * 0.25, 0)), (30, 16, 130), GLASSB, "and those are its eyebrows", 446, 1130); fill(w, P(e * 300, 368, 14), P(0, 0, -1), X, (36, 16, 60), GLASSB, "and those are its eyebrows", 446, 1130)
    for e in (-1, 1): [fill(w, P(e * (790 + 5 * m), -640 + 74 * m, z), P(e, 0, 0), UP, (92, 15, 70), W.BLUE if m % 5 == 0 else GLASSB, PG, 446, 1130) for m in range(18) for z in (-50, 50) if math.hypot(790 + 5 * m, -640 + 74 * m) < 1085]
    for g in range(34): x = -700 + 1400 * (g * 0.7549 % 1); y = -560 + 1480 * (g * 0.5698 % 1); r = 24 + 12 * (g % 3); q = P(x, y, -150 - 60 * (g % 2)); ball(q, P(r, r, r), W.BLUE if g % 4 == 0 else FIZZ, PF, 17, 11, None, None) if np.linalg.norm(q) < 1060 and np.linalg.norm(q) > 520 else None
    # those are the other glasses, and that is the label, and that is him in his night shirt
    def glass(c, k, C, Q): spin(c, [(0, 62 * k), (130 * k, 74 * k), (220 * k, 82 * k)], Q, lambda m, a, i: W.BLUE if i % 3 == 0 else (C if m == 0 else GLASSB), 40, 12)
    PN = "that is the nail and it came up lovely"; c = P(-180, FY + 14, -780); glass(c, 1.15, FIZZ, PN); rod(c + UP * 60, c + P(50, 330, 0), 15, W.BLUE, PN, 44); disc(c + P(54, 338, 0), UP + X * 0.2, 34, TOOTH, PN, 22, 12)
    PQ = "and that is the penny and you can see her nose"; c = P(80, FY + 14, -790); glass(c, 1.15, FIZZ, PQ); disc(c + P(0, 330, 0), P(0.1, 0.1, -1), 74, FIZZ, PQ, 32, 14, lambda t: W.BLUE if t > 0.75 else FIZZ)
    PM = "that is him and he did not sleep"; c = P(-440, FY + 14, -600); f = W.unit(P(0.85, 0.1, -0.5)); spin(c, [(0, 124), (170, 86), (280, 62), (312, 30)], PM, lambda m, a, i: W.BLUE if i % 2 else TOOTH, 40, 12); hd(c + UP * 368, 55, f, W.BLUE, GLASSB, PM); spin(c + UP * 408, [(0, 60), (60, 40), (130, 12)], PM, lambda m, a, i: TOOTH, 30, 12)
    PC = "and that is the cousin and he says that he saw it"; c = P(420, FY + 14, -640); f = W.unit(P(-0.8, 0.1, -0.5)); man(w, c, UP, f, FIZZ, 1.9, ((1.2, 1.5), (0.2, 0.2)), 0.0, part=PC); hd(c + UP * 372, 54, f, W.BLUE, TOOTH, PC)
    PO = "those are all the ones that everybody did"
    for g in range(10): a = math.radians(0 + 20 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * 800 + UP * (FY + 14); glass(c, 1.1, (FIZZ, TOOTH)[g % 2], PO); ball(c + UP * 280, P(48, 40, 48), W.BLUE if g % 3 == 0 else TOOTH, PO, 25, 12, None, None); [rod(c + UP * 252 + X * e * 24, c + UP * 196 + X * e * 30, 15, TOOTH, PO, 30) for e in (-1, 1)]

    floors.lay(w, "harlequin", FY - 6, "and that is the window sill and it is sticky", FIZZ, GLASSB)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are its eyebrows", "that is the nail and it came up lovely", "and that is the penny and you can see her nose", "that is him and he did not sleep", "and that is the cousin and he says that he saw it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tooth": eye([-60, 160, -1950], [0, 80, 0], 98),
    "penny": eye([0, -330, -1850], [-20, -580, -720], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Flasks", "membrane": "Chandeliers", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PaperLantern", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "Moonwort", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tarsier", "Charge", 4), ("StarMole", "Time", 4), ("Tomopteris", "Charge", 4), ("Comet", "Time", 4), ("MoonMoth", "Space", 4))]
HIVES = []
