"""Do not look at her. Oh, now you have looked at her.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "shecouldnotgetthelidoffsoshelookedattheman"
SEED = 4326
NAME = "She Looked at the Box and She Looked at Him and at the Box"
DESCRIPTION = "And there was a box with a lid and there was dry spaghetti in it, and goats like that best of anything. And they learned it. You push the lid with your nose and it comes off, and you have it. And they did it lots of times. And then he stuck the lid down! And he went and stood there, and he put his hands behind his back and he looked at the wall. And the goat came in and she pushed it. And she pushed it again. And she did it with her horn. And then she stopped. And she looked at him. And she looked at the box, and then she looked right in his face, and it was with those sideways eyes. And she waited. And he was not allowed to say anything. And she went up closer. And some of the time he had to turn his back, and then she did not look so long, because what is the use of that. And they had only ever thought that dogs did it. And they wrote it down, that she was asking. And he was not supposed to, but he had got a bit in his pocket."
SUBJECT = "Goats gaze at a human when a box of pasta is sealed, Buttercups sanctuary 2016, an impossible task test"
ORIGIN = {
    "maker": "a goat who liked dry spaghetti",
    "today": "a man who is allowed to help",
    "needs": "somebody to stick the lid down",
}
GOAT, HORN, BOX = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, rod, disc, rows, hd = on(w, "ball", "rod", "disc", "rows", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    def mask(fn, z, part, s=74):
        for i in range(-14, 15):
            for j_ in range(-14, 15):
                x, y = i * s + s / 2 * (j_ % 2), j_ * s * 0.97 + 10; C = fn(x, y)
                if C is not None and 468 < math.hypot(x, y) < 1062 and y > -700: fill(w, P(x, y, z), P(0, 0, -1), UP, (s - 5, 18, s - 7), C, part, 446, 1130)
    # that is her and she is looking right in your face, and the core is her nose and she has been pushing with it
    FY = -800; PF = "that is her and she is looking right at him"; PE = "and those are her sideways eyes"
    def face(x, y):
        a = abs(x)
        if math.hypot(a - 390, y - 330) < 122: return None
        wide = 560 + 0.12 * y if y > 0 else 560 - 0.25 * -y
        if y < 640 and a < wide and y > -640: return W.BLUE if a < 96 or y < -520 else GOAT
        return None
    mask(face, 40, PF)
    for e in (-1, 1):
        [fill(w, P(e * 390 + math.cos(b) * 92, 330 + math.sin(b) * 84, 26), P(0, 0, -1), W.unit(P(-math.sin(b), math.cos(b), 0)), (44, 18, 54), HORN, PE, 446, 1130) for m in range(10) for b in [math.tau * m / 10]]; fill(w, P(e * 390, 330, 10), P(0, 0, -1), X, (34, 24, 112), BOX, PE, 446, 1130)
        tube(w, [P(e * 170, 700, 60), P(e * 250, 860, 110), P(e * 420, 940, 170), P(e * 600, 860, 200)], [62, 54, 42, 24], HORN, "and those are her horns and she did try with one of them", 8, 52); [fill(w, P(e * (640 + 62 * m), 420 - 34 * m, 60), P(0, 0, -1), W.unit(P(e, -0.5, 0)), (130 - 16 * abs(m - 1), 18, 60), HORN if m % 2 else GOAT, "and those are her ears", 446, 1130) for m in range(5)]
    # that is the box with the lid stuck down, and there is spaghetti in it and you can see it
    PB = "that is the box and the lid is stuck down"; c = P(20, FY + 14, -740)
    for m in range(3): [fill(w, c + P(sx * (128 if sx else 0) + (u if sz else 0), 34 + 62 * m, sz * 128 + (u if sx else 0)), P(sx, 0, sz), UP, (60, 16, 56), W.BLUE if m == 1 else BOX, PB, 446, 1130) for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)) for u in (-66, 0, 66)]
    disc(c + UP * 216, UP, 158, HORN, "and that is the lid and he has stuck it", 48, 22); [rod(c + P(-60 + 24 * m, 232, -30 + 40 * (m % 3)), c + P(-80 + 34 * m, 340 + 12 * (m % 2), -50 + 40 * (m % 3)), 12, W.BLUE, "and that is the spaghetti and some of it is sticking out", 50) for m in range(6)]
    # that is him and he has got his hands behind him, and that is him again when he turned his back
    PM = "that is him and he is looking at the wall"; c = P(-390, FY + 14, -670); f = W.unit(P(0.5, 0.2, 0.7)); man(w, c, UP, W.unit(P(0.5, 0, 0.7)), BOX, 1.9, ((-0.6, 0.4), (-0.6, 0.4)), 0.0, part=PM); hd(c + UP * 372, 54, f, W.BLUE, HORN, PM); ball(c + P(50, 150, -80), P(26, 26, 26), HORN, "and he has got a bit in his pocket", 18, 12, None, None)
    def goat(c, f, k, Q, C):
        s_ = np.cross(UP, f); rows(c + UP * 150 * k, P(74, 122, 72) * k, 36, 13, Q, lambda q, r, i: W.BLUE if (r + i) % 5 == 0 else C, lambda q: True, f, s_); [rod(c + f * a * k + s_ * b * k, c + f * a * k + s_ * b * k + UP * 86 * k, 20 * k, C, Q, 40) for a in (-70, 70) for b in (-36, 36)]; h = c + f * 168 * k + UP * 240 * k; ball(h, P(44, 48, 44) * k, W.BLUE, Q, 26, 12, None, None); [rod(h + UP * 50 * k + s_ * e * 20 * k, h + UP * 130 * k + s_ * e * 50 * k - f * 40 * k, 15, HORN, Q, 40) for e in (-1, 1)]
    goat(P(430, FY + 14, -600), W.unit(P(-0.9, 0, -0.5)), 1.35, "that is her and she has gone up closer", GOAT)
    PO = "those are the other goats and they are waiting for a go"
    for g in range(6): a = math.radians(8 + 33 * g); o = P(math.cos(a), 0, math.sin(a)); goat(o * 800 + UP * (FY + 14), -o, 1.1, PO, (GOAT, HORN, BOX)[g % 3])

    floors.lay(w, "planks", FY - 6, "and that is the barn floor", BOX, HORN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are her sideways eyes", "and he has got a bit in his pocket", "and that is the spaghetti and some of it is sticking out", "and that is the lid and he has stuck it", "that is him and he is looking at the wall")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-60, 160, -1950], [0, 100, 0], 98),
    "box": eye([0, -330, -1850], [0, -620, -720], 56),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Druse", "membrane": "Tracery", "cytoplasm": ("Grain", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Fritillary", "element": "Mass", "count": 4, "cap": 5, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Uroplatus", "Time", 4), ("Lepas", "Charge", 4), ("Manis", "Space", 4), ("Anteater", "Mass", 4), ("Echidna", "Mass", 3))]
HIVES = []
