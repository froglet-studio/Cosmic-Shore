"""Whose horse? I have never seen it before. It just likes me.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hehadanicecreaminhisbackpocketandahorsebehindhim"
SEED = 4198
NAME = "I Did Not Take It It Was Following Me and It Is Different"
DESCRIPTION = "There is a man and he is walking down the road, and he is whistling. And he has got an ice cream, and it is in his back pocket, and it is upside down, no, it is the right way up. And there is a horse behind him. And it is going lick, lick, lick. And there is another horse, and another one, and there are nine horses. And he has not touched them. He has not got a rope. And he gets to the end of the town, and he keeps on going, and so do they. And the sheriff says, stop, thief. And he says, who, me? And he turns round, and he goes, oh! Horses! And you cannot put a person in prison for being followed. And so they made it a law, and it does not say horses. It says you are not allowed to have an ice cream in your back pocket. On a Sunday. And everybody says it is true, and nobody has ever found the bit of paper. And there is a little boy, and he did not know, and he sat down on his. And he has got a horse now."
SUBJECT = "Ice cream cone in the back pocket law, Kentucky legend of the horse thieves"
ORIGIN = {
    "maker": "the scoop, it is vanilla",
    "today": "lick, lick, lick, whistle, clop, who, me",
    "needs": "a carrot, to be fair",
}
HORSES, SHERIFF, CONE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, hd, horse = on(w, "ball", "hd", "horse")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the ice cream, it is a very big one, the core is the scoop, that is the cone, that is the drippy bit and that is the twirly bit on the top
    FY = -800; PC = "that is the cone and it goes in the pocket"
    for r in range(8):
        y = -760 + 76 * r; R = 120 + 62 * r; n = max(8, int(math.tau * R / 82))
        for i in range(n):
            a = math.tau * (i + 0.5 * (r % 2)) / n; q = P(math.cos(a) * R, y, math.sin(a) * R)
            if np.linalg.norm(q) > 500: fill(w, q, W.unit(P(math.cos(a), -0.8, math.sin(a))), W.unit(P(-math.sin(a), 0, math.cos(a))), (88, 18 + 10 * ((i + r) % 2), math.tau * R / n * 0.92), W.BLUE if (i + r) % 5 == 0 else CONE, PC, 446, 1130)
    for r in range(3):
        for i in range(40):
            a = math.tau * (i + 0.5 * (r % 2)) / 40; dr = 1 if math.sin(5 * a + 0.6) > 0.2 else 0; R = 590 + 18 * r; y = -230 + 66 * r
            fill(w, P(math.cos(a) * R, y, math.sin(a) * R), W.unit(P(math.cos(a), 0.3 * r - 0.2, math.sin(a))), UP, (87, 22, 62), W.BLUE if i % 6 == 0 else SHERIFF, "that is the drippy bit", 446, 1130)
            if r == 0 and dr: [fill(w, P(math.cos(a) * (590 - 26 * g), y - 66 * (g + 1), math.sin(a) * (590 - 26 * g)), W.unit(P(math.cos(a), -0.2, math.sin(a))), UP, (72 - 14 * g, 20, 62), W.BLUE if g == 2 else SHERIFF, "that is the drippy bit", 446, 1130) for g in range(1 + int(2 * math.sin(5 * a + 0.6)))]
    tw = [P(math.cos(0.36 * g) * (500 - 7.2 * g), 440 + 8.2 * g, math.sin(0.36 * g) * (500 - 7.2 * g)) for g in range(64)]; tw = [p for p in tw if np.linalg.norm(p) < 1040]; tube(w, tw, [92 - 0.9 * g for g in range(len(tw))], SHERIFF, "and that is the twirly bit", 7, 76, lambda t, k: W.BLUE if k % 6 == 0 else CONE if k % 6 == 3 else SHERIFF, th=15)
    # those are the nine horses, he has not touched them, that is him and that is his pocket, and that is the sheriff
    PH = "those are the horses and he has not touched them"
    for i in range(9):
        a = math.radians(-62 + 31 * i); R = 770; c = P(math.cos(a) * R, FY + 8, math.sin(a) * R); f = P(math.sin(a), 0, -math.cos(a)); horse(c, f, HORSES, 1.35 + 0.1 * (i % 3), CONE if i % 2 else SHERIFF, PH, 1.3 * i, 0.75 + 0.2 * math.sin(2 * i))
    PM = "that is him and it is in his back pocket"; c = P(-40, FY + 10, -790); f = P(-1, 0, -0.1) / np.linalg.norm(P(-1, 0, -0.1)); man(w, c, UP, f, CONE, 1.7, ((0.3, 0.4), (0.3, 0.5)), 0.4, part=PM); hd(c + UP * 333, 48, f, W.BLUE, HORSES, PM, False); q = c - f * 62 + UP * 150; [fill(w, q + UP * (24 * g - 20) - f * 5 * g, f, UP, (20 + 13 * g, 20 + 13 * g, 22), CONE if g else W.BLUE, PM, 446, 1130) for g in range(3)]; ball(q + UP * 62 - f * 14, P(33, 33, 33), W.BLUE, PM, 19, 12, None, None)
    PS = "that is the sheriff and he says stop thief"; c = P(-460, FY + 10, -620); f = W.unit(P(0.85, 0, -0.5)); man(w, c, UP, f, SHERIFF, 1.8, ((0.9, 2.3), (0.3, 0.4)), 0.2, part=PS); hd(c + UP * 352, 50, f, W.BLUE, HORSES, PS, False); [fill(w, c + UP * (406 + 26 * g), UP, f, (150 - 78 * (g > 0), 20, 130 - 60 * (g > 0)), HORSES if g else SHERIFF, PS, 446, 1130) for g in range(3)]; fill(w, c + f * 66 + UP * 250, f, UP, (34, 12, 34), W.BLUE, PS, 446, 1130)

    floors.lay(w, "bricks", FY - 6, "that is the road out of the town", HORSES, CONE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is him and it is in his back pocket", "that is the sheriff and he says stop thief", "those are the horses and he has not touched them")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cone": eye([-60, 160, -1950], [0, 60, 0], 92),
    "him": eye([0, -390, -1980], [-30, -620, -740], 46),
    "horses": eye([1600, 100, -900], [120, -480, 0], 62),
}
PARTS = {"nucleus": "Druse", "membrane": "Cartwheels", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Moose", "Mass", 2), ("Siskin", "Space", 4), ("Elasmotherium", "Charge", 2), ("MuskOx", "Time", 2), ("Wolf", "Charge", 2))]
HIVES = []
