"""It says four. That is NOT how you do a four. It is now.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thekingsaidthefourwaswrongandhewasthewrongone"
SEED = 4204
NAME = "Look at All the Clocks and They Have Still Got It On"
DESCRIPTION = "There was a man and he made clocks, and he made the best one, and it was as big as a door, and he brought it to the king. And he took the cloth off. And it had all the numbers on, and they were the old sort, with sticks. And the king looked at it for a long time. And he said, that is wrong. And the man said, what is. And he said, the four. And it was a stick and a V. And the king said it should be four sticks. And the man said, but it is right, your majesty. And the king said, I am never wrong. And he was not cross, he just said it. And it went very quiet, and you could hear it ticking. And the man got a little brush out of his pocket, and he did it. One, two, three, four. And so then all the other clock men did it as well, in case. And now it is hundreds of years, and you go and look on the wall, and it is there, at your granny's, on the church, on the train station. Four sticks. And it probably is not true. And there is one clock that did not do it, and it is a very big one, and it goes bong. And it never met the king."
SUBJECT = "Why clocks say IIII, legend of King Charles V and the clockmaker Henri de Vic"
ORIGIN = {
    "maker": "the middle bit that goes round",
    "today": "tick, tock, that is WRONG, tick",
    "needs": "another stick",
}
KING, HOUR, DIAL = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    hd = on(w, "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the best clock, the core is the middle of it, those are the numbers and the four has got four sticks, that is the king's finger
    FY = -800; PD = "that is the best clock and it is as big as a door"; ax = W.unit(P(0, 0.1, -1)); e2 = W.unit(UP - ax * ax[1]); e1 = np.cross(e2, ax); e1 = e1 if e1[0] > 0 else -e1
    for r in range(5):
        R = 520 + 88 * r; n = int(math.tau * R / 84); [fill(w, o * R + ax * (54 if r in (0, 4) else 0) + UP * 60, ax, t, (82, 40 if r in (0, 4) else 18, math.tau * R / n * 0.93), W.BLUE if r == 0 and i % 2 or (r == 4 and i % 4 == 0) else KING if r in (0, 4) else DIAL, PD, 446, 1130) for i in range(n) for a in [math.tau * i / n] for o in [e1 * math.cos(a) + e2 * math.sin(a)] for t in [e2 * math.cos(a) - e1 * math.sin(a)] if 500 < np.linalg.norm(o * R + UP * 60) < 1080]
    NUM = ("", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII")
    for h in range(1, 13):
        a = math.pi / 2 - math.tau * h / 12; o = e1 * math.cos(a) + e2 * math.sin(a); t = e1 * math.sin(a) - e2 * math.cos(a); s = NUM[h]; wd = [30 if ch == "I" else 62 for ch in s]; tot = sum(wd); x = -tot / 2; big = h == 4; k_ = 1.25 if big else 1.0
        for (n_, ch) in enumerate(s):
            cx = (x + wd[n_] / 2) * k_; x += wd[n_]; b0 = o * 696 + t * cx + ax * 46 + UP * 60; C = HOUR
            if ch == "I": fill(w, b0, ax, o, (15 * k_, 30, 150 * k_), C, "and the four has got four sticks" if big else "those are the numbers", 446, 1130)
            elif ch == "V": [fill(w, b0 + t * e * 13, ax, W.unit(o + t * e * 0.17), (13, 30, 146), C, "those are the numbers", 446, 1130) for e in (-1, 1)]
            else: [fill(w, b0 + (o * u + t * u * e * 0.3) * 40, ax, W.unit(o + t * e * 0.3), (13, 30, 68), C, "those are the numbers", 446, 1130) for e in (-1, 1) for u in (-1, 1)]; 
    [fill(w, UP * 60 + ax * (520 - 60 * 0) + o * (60 + 74 * g), ax, o, (62 - 7 * g, 18, 69), W.BLUE if g == 5 else HOUR, "and those are the hands and it is nearly four", 446, 1130) for (d_, L) in ((92, 7), (-22, 5)) for a in [math.radians(d_)] for o in [e1 * math.cos(a) + e2 * math.sin(a)] for g in range(L)]
    # that is the king and he is never wrong, that is the man and he has got a little brush, those are the other clocks and they did it as well
    PK = "that is the king and he is never wrong"; c = P(300, FY + 10, -720); f = W.unit(P(-0.75, 0, -0.45)); man(w, c, UP, f, KING, 2.0, ((0.9, 2.3), (0.3, 0.4)), 0.0, part=PK); hd(c + UP * 392, 56, f, W.BLUE, HOUR, PK, True); [fill(w, c + UP * (460 + 12 * (g % 2)) + (f * math.cos(b) + np.cross(UP, f) * math.sin(b)) * 48, f * math.cos(b) + np.cross(UP, f) * math.sin(b), UP, (27, 12, 42 + 26 * (g % 2)), KING if g % 2 else W.BLUE, PK, 446, 1130) for g in range(10) for b in [math.tau * g / 10]]; [fill(w, c - f * (70 + 46 * g) + UP * (170 - 48 * g), W.unit(UP - f * 0.9), f, (150 + 20 * g, 15, 58), W.BLUE if g == 3 else KING, PK, 446, 1130) for g in range(4)]
    PM = "that is the man and that is his little brush"; c = P(-120, FY + 10, -780); f = W.unit(P(0.3, 0, -0.9)); man(w, c, UP, f, HOUR, 1.7, ((0.9, 1.9), (0.3, 0.4)), 0.0, part=PM); hd(c + UP * 333, 48, f, W.BLUE, KING, PM, False)
    PO = "those are the other clocks and they did it as well in case"
    for i in range(11):
        a = math.radians(-36 + 252 * i / 10); b0 = P(math.cos(a), 0, math.sin(a)); s_ = P(-math.sin(a), 0, math.cos(a)); c = b0 * 740 + UP * (FY + 8); hgt = (3, 4, 3, 5)[i % 4]; C = (KING, HOUR, DIAL)[i % 3]
        [fill(w, c + UP * (38 + 74 * g), b0, UP, (92 - 10 * (0 < g), 84, 69), W.BLUE if g == 1 else C, PO, 446, 1130) for g in range(hgt)]; h = c + UP * (74 * hgt + 62) - b0 * 20; ff = -b0 if math.sin(a) > -0.2 else b0; [fill(w, h + (s_ * math.cos(b) + UP * math.sin(b)) * 58, b0, s_ * -math.sin(b) + UP * math.cos(b), (32, 60, 36), W.BLUE if g % 3 == 0 else C, PO, 446, 1130) for g in range(9) for b in [math.tau * g / 9]]; fill(w, h, b0, UP, (76, 44, 76), DIAL if C is not DIAL else W.BLUE, PO, 446, 1130); [fill(w, h - b0 * 30 * 1 + UP * 14 * e, b0, W.unit(UP + s_ * e), (11, 11, 40), HOUR, PO, 446, 1130) for e in (0, 1)]

    floors.lay(w, "star", FY - 6, "that is the floor and you can hear it ticking", KING, HOUR)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are the numbers", "and the four has got four sticks", "that is the king and he is never wrong", "that is the man and that is his little brush", "and those are the hands and it is nearly four")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "clock": eye([-60, 160, -1950], [0, 60, 0], 92),
    "king": eye([60, -330, -1980], [80, -560, -720], 46),
    "side": eye([1250, 600, -1450], [0, 0, 0], 80),
}
PARTS = {"nucleus": "Gears", "membrane": "Compasses", "cytoplasm": ("Cog", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dachshund", "Space", 4), ("Mayfly", "Charge", 5), ("Gerris", "Mass", 4), ("Axolotl", "Time", 3), ("Apalone", "Mass", 4))]
HIVES = []
