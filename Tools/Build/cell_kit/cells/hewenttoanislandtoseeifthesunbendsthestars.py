"""It is going! It is nearly gone! And now there is a CLOUD.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hewenttoanislandtoseeifthesunbendsthestars"
SEED = 4299
NAME = "He Missed the Eclipse Because He Was Changing the Plate"
DESCRIPTION = "There was a man and he said that heavy things bend the light. And the heaviest thing is the sun. And so if there is a star right next to the sun then it will look as if it has moved over. But you can not see a star next to the sun, because it is the sun. And there was only one time that you could. And so another man got on a ship, with a telescope and a lot of glass plates, and he went to an island with cocoa on it. And there were monkeys, and they had to shoo them. And it was five minutes! That was all that you got. And they had waited two years. And in the morning it rained. It came down like a bath. And everybody stood there. And then it stopped, and there were clouds, and the moon was going over the sun and you could only see bits. And he just had to do it. And he took sixteen photographs, one, two, three, and he was changing the plate. And he never looked up. And then a cock crowed because it was morning again. And there was one plate and it had got five stars on it. And he measured it with a tiny screw. And they had moved over! They had budged up. And he said that it was the best day of his life. And a monkey had got his hat."
SUBJECT = "Arthur Eddington 1919 eclipse on the island of Principe, stars near the sun shifted, clouds, general relativity"
ORIGIN = {
    "maker": "a man who had waited two years",
    "today": "a cloud",
    "needs": "NOW. No. NOW",
}
SUN, MOON, TREE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the sun, and the core is the moon and it has got right in front
    FY = -800; PS = "that is the sun and it is sticking out round the edge"
    for i in range(24):
        a = math.tau * i / 24; L = (500, 200, 340, 180)[i % 4] * (1.1 if abs(math.cos(a)) > 0.8 else 0.95); d = P(math.cos(a), math.sin(a), 0); t_ = P(-math.sin(a), math.cos(a), 0); n = round(L / 62)
        [fill(w, d * (506 + 62 * m) + t_ * 26 * math.sin(m * 0.8 + i) + P(0, 0, 40), W.unit(-Z + d * 0.3), W.unit(d + t_ * 0.3 * math.cos(m * 0.8 + i)), (118 * (1 - m / (n + 0.6)) + 10, 14, 58), W.BLUE if m == 0 and i % 2 else SUN, PS, 446, 1130) for m in range(n)]
    for i in range(44): a = math.tau * i / 44; fill(w, P(math.cos(a) * 452, math.sin(a) * 452, -60), W.unit(P(math.cos(a), math.sin(a), -0.5)), P(-math.sin(a), math.cos(a), 0), (34, 16, 60), MOON, "and that is the moon and it is just the right size", 446, 1130)
    # those are the stars and they have budged up
    PT_ = "those are the stars and they have budged up"
    for g, a in enumerate((28, 66, 112, 150, 8, 172)):
        a = math.radians(a); d = P(math.cos(a), math.sin(a), 0); c = d * 920 - Z * 60; [fill(w, c + (X * math.cos(b) + UP * math.sin(b)) * 38, -Z, X * math.cos(b) + UP * math.sin(b), (20, 14, 56), W.BLUE, PT_, 446, 1130) for n in range(5) for b in [math.pi / 2 + math.tau * n / 5]]; ball(c, P(16, 16, 16), SUN, PT_, 15, 11, None, None)
        [fill(w, d * (820 - 36 * m) - Z * 60, -Z, d, (12, 11, 25), MOON, "and that is where they were", 446, 1130) for m in range(2)]
    # that is the cloud and it has come at the wrong time
    PC = "that is the cloud and it has come at the wrong time"
    for g in range(9): t = g / 8; q = P(-960 + 700 * t, 330 + 80 * math.sin(g * 1.9) + 110 * t, -440 - 110 * math.sin(math.pi * t)); R = 84 + 44 * math.sin(math.pi * t) + 10 * (g % 2); ball(q, P(R * 1.15, R * 0.8, R * 0.7), MOON, PC, 44, 14, lambda v: W.BLUE if v[1] < -0.45 else MOON, None) if np.linalg.norm(q) < 1060 else None
    # that is the telescope, and that is him and he is changing the plate
    PE = "that is the telescope and it is very long"; tube(w, [P(-690, -640, -200), P(-560, -420, -300), P(-430, -200, -400), P(-330, -20, -470)], [52, 66, 80, 104], TREE, PE, 10, 58, bands=lambda t, i: W.BLUE if int(t * 12) % 4 == 0 else SUN if int(t * 12) % 4 == 2 else TREE); [rod(P(-540, -440, -300), P(x, FY + 14, z), 19, SUN, "and those are its legs", 74) for x, z in ((-700, -420), (-430, -560), (-560, -60))]
    PM = "that is him and he never looked up"; c = P(-170, FY + 14, -790); f = W.unit(P(-0.7, 0, -0.7)); s_ = np.cross(UP, f); man(w, c, UP, f, SUN, 1.95, ((0.9, 0.9), (0.9, 0.9)), 0.0, part=PM); hd(c + UP * 382, 56, W.unit(f - UP * 0.6), W.BLUE, MOON, PM); [fill(w, c + UP * 250 + f * 140 + s_ * i * 58 + W.unit(UP + f * -0.6) * j_ * 58, W.unit(UP * 0.5 + f), s_, (54, 13, 54), W.BLUE if (i + j_) % 2 else MOON, "and that is the plate and it is glass", 446, 1130) for i in (-0.5, 0.5) for j_ in (-0.5, 0.5)]
    PB = "those are all the ones that he has done"; [fill(w, P(40 + 24 * m, FY + 72, -800), X, UP, (110, 12, 112), W.BLUE if m % 3 else MOON, PB, 446, 1130) for m in range(6)]
    # those are the trees and it is cocoa, and those are the monkeys and one has got his hat
    PR = "those are the trees and there is cocoa on them"
    for g in range(9):
        a = math.radians(-24 + 28.5 * g); r = 840; c = P(math.cos(a) * r, FY + 10, math.sin(a) * r); h = 330 + 130 * (g * 0.7549 % 1); ln = P(-math.cos(a), 0, -math.sin(a)) * 60
        tube(w, [c, c + UP * h * 0.5 + ln * 0.3, c + UP * h + ln], [34, 26, 22], SUN, PR, 7, 54, bands=lambda t, i: W.BLUE if int(t * 8) % 3 == 0 else SUN)
        for n in range(7): b = math.tau * n / 7 + g; d = P(math.cos(b), 0, math.sin(b)); [fill(w, c + UP * (h + 26 + 40 * m - 21 * m * m) + ln + d * (44 + 68 * m), W.unit(UP + d * (0.5 * m - 0.3)), W.unit(d + UP * (0.45 - 0.45 * m)), (66 - 15 * m, 13, 70), TREE, PR, 446, 1130) for m in range(3)]
        [ball(c + UP * (h * 0.55 + 60 * n) + ln * 0.5 + P(math.cos(n * 2 + a + 2), 0, math.sin(n * 2 + a + 2)) * 52, P(19, 34, 19), MOON, "and that is the cocoa", 17, 11, None, None) for n in range(2)]
    def monkey(c, f, k, C, part):
        f = W.unit(f); s_ = np.cross(UP, f); ball(c + UP * 58 * k, P(38, 48, 38) * k, C, part, 24 * k, 12, None, None); h = c + UP * 132 * k + f * 10 * k; ball(h, P(35, 33, 35) * k, C, part, 22 * k, 12, lambda v: W.BLUE if v @ f > 0.6 else C, None); [ball(h + s_ * e * 44 * k, P(15, 17, 15) * k, SUN, part, 13 * k, 11, None, None) for e in (-1, 1)]; [tube(w, [c + UP * 92 * k + s_ * e * 36 * k, c + UP * 74 * k + s_ * e * 78 * k + f * 30 * k, c + UP * (128 if e > 0 else 30) * k + s_ * e * 84 * k + f * 56 * k], [11 * k, 10 * k, 9 * k], C, part, 5, 32 * k) for e in (-1, 1)]; tube(w, [c + UP * 26 * k - f * 36 * k, c + UP * 24 * k - f * 90 * k, c + UP * 84 * k - f * 122 * k, c + UP * 118 * k - f * 90 * k], [9 * k, 9 * k, 8 * k, 7 * k], C, part, 5, 30 * k)
    PK = "that is the monkey and it has got his hat"; c = P(330, FY + 14, -740); monkey(c, P(-0.4, 0, -1), 2.1, MOON, PK); spin(c + UP * 352, [(0, 108), (4, 62), (60, 54), (64, 8)], "and that is his hat", lambda m, a, i: W.BLUE if m == 1 else TREE, 32, 12)
    for g, a in enumerate((-8, 48, 100, 140, 196)): a = math.radians(a); monkey(P(math.cos(a) * 620, FY + 12, math.sin(a) * 620), P(-math.cos(a), 0, -math.sin(a) - 0.6), 1.3, MOON, "and those are the other monkeys and somebody has to shoo them")

    floors.lay(w, "whirl", FY - 6, "and that is the island", MOON, TREE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are the stars and they have budged up", "and that is where they were", "that is the telescope and it is very long", "that is him and he never looked up", "and that is the plate and it is glass", "that is the monkey and it has got his hat", "and that is his hat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sun": eye([-60, 160, -1950], [0, 40, 0], 98),
    "hat": eye([0, -330, -1850], [40, -570, -760], 54),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Planets", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Vinegaroon", "Time", 4), ("Armadillo", "Space", 4), ("Warthog", "Charge", 4), ("Basilisk", "Mass", 4), ("Bactrianus", "Charge", 2))]
HIVES = []
