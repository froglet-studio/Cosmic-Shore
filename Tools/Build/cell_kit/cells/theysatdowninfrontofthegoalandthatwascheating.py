"""Chukka two! Your trunk is on the line! Get OFF the ball!
"""
import math

import numpy as np

from figures import fill, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theysatdowninfrontofthegoalandthatwascheating"
SEED = 4212
NAME = "One of Them Picked It Up and He Put It in the Net Himself"
DESCRIPTION = "It is polo and it is on elephants. And there are two people on each one, and one of them drives, and the other one has got a stick, and it is as long as a bus stop is high, it is ever so long. And it was in Nepal, and two men were in a bar and they were talking about it, and one of them owned some elephants. And at first they had a football. And the elephants thought that it was lovely, and they put their foot on it, and it went bang, and they did it again, they liked the bang. And so it had to be a little ball. And there are some rules. And one says, the elephant is not allowed to pick it up in his trunk. And one says, the elephant is not allowed to lie down in front of the goal. And they only make a rule if somebody has done it. And a lady is allowed to use two hands. And at half time they have sugar cane, and it is the elephants who do. And one team had blue toenails. And it was not very fast. And there was a big one and he did not like running and there was a small one and she was brilliant. And people said, do they want to? And they stopped it. And now they are walking about in the trees, and there is not a whistle. And one of them has found a ball. And bang."
SUBJECT = "Elephant polo, Tiger Tops Nepal 1982, World Elephant Polo Association, ten-foot mallets, rules on lying in the goal"
ORIGIN = {
    "maker": "the ball, it is not allowed to go bang",
    "today": "thump, thump, wheee, crunch, bang",
    "needs": "the sugar cane, it is half time",
}
CLOTHS, ELEPHANT, STICKS = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball = on(w, "ball")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the big one and he is standing on the line, the core is the ball, that is his trunk and it is not allowed, those are his ears
    FY = -800; PE = "that is the big one and he does not like running"
    for (i, (x, z)) in enumerate(((-500, -330), (500, -330), (-500, 470), (500, 470))):
        for r in range(13):
            y = FY + 44 + 84 * r; R = 138 - 3 * r + (14 if r == 0 else 0) + max(0, r - 8) * 13; n = int(math.tau * R / 84)
            for g in range(n):
                b = math.tau * (g + 0.5 * (r % 2)) / n; q = P(x * (1 - 0.012 * r), y, z) + P(math.cos(b), 0, math.sin(b)) * R
                if 480 < np.linalg.norm(q) < 1085: fill(w, q, P(math.cos(b), 0, math.sin(b)), UP, (math.tau * R / n * 0.92, 11, 79), W.BLUE if r == 0 and g % 2 or (g * 3 + r) % 17 == 0 else STICKS if r == 5 else CLOTHS if r == 4 else ELEPHANT, PE, 446, 1130)
    for (i, v) in enumerate(W.fibonacci(760)):
        q = P(0, 600, 90) + v * P(610, 300, 700)
        if not 505 < np.linalg.norm(q) < 1080: continue
        cl = v[1] > 0.35 and abs(q[2] - 60) < 290; fill(w, q, W.unit(v / P(610, 300, 700)), W.unit(np.cross(v, P(1, 0.1, 0.2))), (74, 11, 74), W.BLUE if i % 14 == 0 or (cl and i % 5 == 0) else STICKS if cl and abs(q[2] - 60) > 170 else CLOTHS if cl else ELEPHANT, PE, 446, 1130)
    PF = "that is his face and that is his trunk and it is not allowed"; h = P(0, 600, -560); [fill(w, h + v * P(230, 250, 190), W.unit(v / P(230, 250, 190)), W.tangent_pair(W.unit(v / P(230, 250, 190)))[0], (66, 11, 66), W.BLUE if i % 12 == 0 else CLOTHS if v[1] > 0.55 and abs(v[0]) < 0.4 else ELEPHANT, PF, 446, 1130) for (i, v) in enumerate(W.fibonacci(190)) if v[2] < 0.6 and np.linalg.norm(h + v * P(230, 250, 190)) < 1085]
    tube(w, [P(-20, 560, -760), P(-60, 470, -800), P(-250, 420, -760), P(-470, 330, -680), P(-690, 200, -590), P(-850, 20, -480), P(-880, -170, -420), P(-800, -260, -440)], [84, 78, 68, 58, 50, 43, 38, 34], ELEPHANT, PF, 8, 58, lambda t, k: W.BLUE if k % 5 == 0 else ELEPHANT, th=11)
    for e in (-1, 1):
        for u in range(6):
            for v in range(7): x = 250 + 72 * u; y = 760 - 78 * v; ok = ((u - 1.5) / 4.2) ** 2 + ((v - 2.7) / 3.6) ** 2 < 1; q = P(e * x, y - 14 * u, -470 + 26 * u); fill(w, q, W.unit(P(0.3 * e, 0, -1)), UP, (67, 11, 73), W.BLUE if (u + 2 * v) % 9 == 0 else CLOTHS if u == 5 or v == 6 else ELEPHANT, "those are his ears", 446, 1130) if ok and np.linalg.norm(q) < 1080 else None
        [fill(w, P(e * (120 + 10 * g), 420 - 46 * g, -700 - 26 * min(g, 3)), Z, W.unit(P(0.2 * e, -1, -0.4)), (40 - 6 * g, 40 - 6 * g, 50), W.BLUE, PF, 446, 1130) for g in range(5)]; fill(w, h + P(e * 130, 60, -160), W.unit(P(0.4 * e, 0.1, -1)), X, (44, 16, 30), STICKS, PF, 446, 1130)
    # those are the little ones, she is brilliant, those are the people with the long sticks, and that is the goal
    PO = "those are the other ones and the small one is brilliant"
    for i in range(6):
        a = math.radians((226, 262, 300, 334, 40, 140)[i]); c = P(math.cos(a) * 760, FY + 8, math.sin(a) * 760); f = W.unit(P(-math.sin(a), 0, math.cos(a)) * (1 if i % 2 else -1)); s_ = np.cross(UP, f); k = (1.5, 1.15, 1.45, 1.35, 1.5, 1.5)[i]
        tube(w, [c + UP * 118 * k - f * 62 * k, c + UP * 126 * k, c + UP * 120 * k + f * 58 * k], [48 * k, 56 * k, 46 * k], ELEPHANT, PO, 9, 44 * k, lambda t, m: CLOTHS if m == 1 else ELEPHANT, th=14); [fill(w, c + f * a_ * 50 * k + s_ * e * 30 * k + UP * (20 + 42 * g) * k, f, UP, (30 * k, 30 * k, 40 * k), W.BLUE if g == 0 else ELEPHANT, PO, 446, 1130) for a_ in (-1, 1) for e in (-1, 1) for g in (0, 1)]; hh = c + UP * 146 * k + f * 108 * k; ball(hh, P(38, 40, 38) * k, ELEPHANT, PO, 23 * k, 13, None, None); [fill(w, hh + f * (40 + 22 * g) * k - UP * (12 + 30 * g - 7 * g * g) * k, s_, W.unit(f * 0.6 - UP * (1 - 0.45 * g)), (20 * k, 20 * k, 32 * k), ELEPHANT, PO, 446, 1130) for g in range(4)]; [fill(w, hh + s_ * e * 58 * k, W.unit(f + s_ * e * 0.3), UP, (46 * k, 12, 62 * k), CLOTHS if i % 2 else ELEPHANT, PO, 446, 1130) for e in (-1, 1)]
        C = STICKS if i % 2 else CLOTHS; p = c + UP * 188 * k; [fill(w, p + UP * (20 + 42 * g), f, UP, (46 - 6 * g, 34, 39), C, PO, 446, 1130) for g in range(2)]; ball(p + UP * 112, P(26, 28, 26), W.BLUE, PO, 17, 12, None, None); sd = W.unit(s_ * 0.45 - UP + f * 0.2); [fill(w, p + UP * 40 + s_ * 40 + sd * (30 + 66 * g), f, sd, (12, 12, 62), STICKS, "and those are the sticks and they are ever so long", 446, 1130) for g in range(5)]; fill(w, p + UP * 40 + s_ * 40 + sd * 366, sd, f, (34, 34, 96), W.BLUE, "and those are the sticks and they are ever so long", 446, 1130)

    floors.lay(w, "herringbone", FY - 6, "sunflower", STICKS, CLOTHS)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is his face and that is his trunk and it is not allowed", "those are his ears", "those are the other ones and the small one is brilliant")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "elephant": eye([-60, 160, -1950], [0, 40, 0], 92),
    "little": eye([60, -330, -1980], [0, -640, -740], 54),
    "side": eye([1500, 450, -1150], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Druse", "membrane": "Bunting", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Magnolia", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spirobranchus", "Time", 4), ("Panorpa", "Space", 4), ("Ladybird", "Mass", 4), ("SwordBill", "Charge", 4), ("Equus", "Charge", 2))]
HIVES = []
