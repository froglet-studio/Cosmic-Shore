"""Is it leaning? It is leaning. A bit. That way.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "heweighedawholemountainwithabitofstringandacamp"
SEED = 4231
NAME = "It Rained for Four Months and Somebody Burned the Fiddle"
DESCRIPTION = "There is a mountain in Scotland, and it is a very tidy one, like a tent. And there was a man with a telescope and he wanted to know how heavy it was. And you cannot pick it up. And so he got a string with a weight on the end. And if you hang it up it points straight down. But if there is a mountain next to it, then the mountain says, come here a minute. And it goes over. And it is only a tiny bit, it is as much as a hair. And so he had to do it on one side and then on the other side, and he had to see the stars. And it was four months. And it was cloudy. And he was in a hut, and it was raining in the hut. And all the lords came up to see him and he had to give them their tea. And there were men with poles and they measured it all over, and a man joined up all the bits that were the same high, and that is why there are wiggly lines on a map. And when it was done they had a party. And there was a boy, and he played the fiddle, and there was a barrel, and it was a very good party, and the hut burned down. And the fiddle was in it. And the man sent him a new one, all the way from London. And after that he knew how heavy the whole world was. And he never went back."
SUBJECT = "Schiehallion experiment 1774, Nevil Maskelyne plumb line, contour lines, burnt fiddle of the farewell party"
ORIGIN = {
    "maker": "a string with a weight on",
    "today": "it is leaning, a bit, that way",
    "needs": "a new fiddle, from London",
}
HILL, CAMP, RAIN = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the mountain, those are the wiggly lines and everything on one line is the same high, and the core is the weight on the string
    FY = -800; PM = "that is the mountain and it is a very tidy one"
    def hill(cx, cz, R0, y1, n, part):
        for m in range(n):
            t = m / n; y = FY + (y1 - FY) * t; r = R0 * (1 - t) ** 0.9 + 26; k = max(6, round(math.tau * r / 66)); H = (y1 - FY) / n
            for i in range(k):
                a = math.tau * (i + 0.5 * (m % 2)) / k; r_ = r * (1 + 0.10 * math.sin(3 * a + 1) + 0.05 * math.sin(7 * a)); o = P(math.cos(a), 0, math.sin(a)); q = P(cx, y + H / 2, cz) + o * r_
                fill(w, q, W.unit(o + UP * 0.75 * R0 / (y1 - FY)), P(-math.sin(a), 0, math.cos(a)), (H * 0.94, 13, math.tau * r / k * 0.94), W.BLUE if m % 3 == 2 else HILL, part, 446, 1130)
                if m % 3 == 2: fill(w, q + o * 26 + UP * 12, UP, P(-math.sin(a), 0, math.cos(a)), (20, 16, math.tau * r / k * 0.96), CAMP, "and those are the wiggly lines", 446, 1130)
    hill(660, 260, 560, 640, 19, PM); hill(-720, 380, 360, 120, 12, "and that is the one next to it")
    # that is the string, it should go straight down and it does not
    top = P(-150, 1010, -120); PS = "that is the string and it is leaning"; rod(top, P(36, 470, -30), 17, W.BLUE, PS, 40); [fill(w, P(-150, 500 + 42 * m, -120), X, UP, (9, 9, 20), CAMP, "and that is where it ought to be", 446, 1130) for m in range(11)]
    for e in (-1, 0, 1): a = math.radians(-90 + 70 * e) if e else math.radians(90); rod(top, top + P(math.cos(a) * 300, -330, math.sin(a) * 300), 24, CAMP, "and those are the legs it hangs on", 46, 4)
    spin(P(20, 430, -20), [(0, 210), (40, 150), (70, 36)], PS, lambda m, a, i: W.BLUE if i % 4 == 0 else RAIN, 46, 14)
    # that is the hut and it is on fire, that is the boy and that is the fiddle
    PH = "that is the hut and it was a very good party"; c = P(-460, FY + 8, -600); n_ = W.unit(P(0.2, 0, -1)); s_ = np.cross(UP, n_)
    for i in range(6):
        for j_ in range(5):
            if i in (2, 3) and j_ < 3: continue
            fill(w, c + s_ * (i - 2.5) * 52 + UP * (26 + 50 * j_), n_, UP, (49, 20, 47), W.BLUE if (i + j_) % 4 == 0 else CAMP, PH, 446, 1130)
    for e in (-1, 1): [fill(w, c + s_ * e * (30 + 46 * m) + UP * (400 - 40 * m) - n_ * (j_ * 52 - 20), W.unit(UP + s_ * e * 0.9), W.unit(s_ * e - UP * 0.9), (49, 15, 58), CAMP, PH, 446, 1130) for m in range(4) for j_ in range(4)]
    for g in range(22): a = g * W.GOLDEN; r = 30 + 170 * ((g * 0.7549) % 1); b = c + P(math.cos(a) * r, 330 - 0.4 * r, math.sin(a) * r * 0.6 + 40); [fill(w, b + UP * (30 + 50 * m) + X * 14 * math.sin(g + m), W.unit(P(math.cos(g), 0, math.sin(g))), W.unit(UP + X * 0.35 * math.sin(g + m)), (50 - 13 * m, 16, 48), W.BLUE if m == 2 else RAIN if (g + m) % 2 else HILL, "and that is the fire and nobody saw it start", 446, 1130) for m in range(3)]
    PB = "that is the boy and he did not notice"; c = P(-130, FY + 10, -780); f = W.unit(P(0.1, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, HILL, 1.6, ((0.9, 0.9), (0.9, 0.7)), 0.3, part=PB); hd(c + UP * 312 + s_ * 14, 45, W.unit(f - s_ * 0.3), W.BLUE, CAMP, PB)
    PF = "and that is the fiddle"; q = c + UP * 262 + f * 96 + s_ * 30; d = W.unit(s_ * 0.9 + UP * 0.15 + f * 0.4); t_ = np.cross(f, d); [fill(w, q + d * x + t_ * 0, W.unit(f + UP * 0.5), d, (b_, 24, 36), RAIN, PF, 446, 1130) for (x, b_) in ((-70, 74), (-34, 86), (2, 54), (38, 78))]; rod(q + d * 58, q + d * 170, 17, W.BLUE, PF, 32); fill(w, q + d * 186, f, d, (28, 24, 30), CAMP, PF, 446, 1130); rod(q - t_ * 120 + f * 24, q + t_ * 130 + f * 24, 11, W.BLUE, "and that is the bow", 40)
    # that is the man and that is the telescope and there are no stars, and those are the lords
    PT_ = "that is the man and he is waiting for a star"; c = P(250, FY + 10, -770); f = W.unit(P(0.3, 0, -1)); spin(c, [(0, 100), (150, 62), (240, 58)], PT_, lambda m, a, i: W.BLUE if i % 5 == 0 else CAMP, 34, 11); hd(c + UP * 288, 44, W.unit(f + UP * 0.6), W.BLUE, RAIN, PT_); tl = W.unit(P(0.45, 1.0, -0.5)); tube(w, [c + P(60, 230, -50), c + P(60, 230, -50) + tl * 120, c + P(60, 230, -50) + tl * 260], [22, 32, 42], RAIN, PT_, 8, 42, lambda t, k: W.BLUE if k % 3 == 2 else RAIN)
    PL = "and those are the lords and they all want their tea"
    for g in range(4): a = math.radians((-34, -20, -5, 12)[g]); c = P(math.cos(a) * 860, FY + 40, math.sin(a) * 830); f = W.unit(P(-0.7, 0, -0.7)); man(w, c, UP, f, (RAIN, CAMP)[g % 2], 1.25, ((0.7, 0.5), (0.1, 0.3)), 0.0, part=PL); hd(c + UP * 245, 35, f, W.BLUE, HILL, PL); fill(w, c + UP * 176 + f * 88, UP, f, (26, 24, 26), W.BLUE, PL, 446, 1130); spin(c + UP * 272, [(0, 58), (2, 32), (40, 30)], PL, lambda m, a_, i: CAMP if g % 2 else RAIN, 26, 10)
    PC = "and that is the cloud and it has been there since June"
    for (x, y, z, R) in ((-560, 560, 60, 150), (-420, 640, 160, 170), (-700, 500, 160, 130), (-250, 700, 300, 150)): ball(P(x, y, z), P(R, R * 0.55, R * 0.8), RAIN, PC, 50, 12, lambda v: W.BLUE if v[1] > 0.45 else RAIN, None)
    [fill(w, P(-740 + 26 * (g % 22), 400 - 98 * ((g * 5) % 9), -60 + 40 * (g % 7)), Z, W.unit(P(0.12, 1, 0)), (10, 10, 62), RAIN if g % 3 else W.BLUE, "and that is the rain", 446, 1130) for g in range(66)]

    floors.lay(w, "furrows", FY - 6, "and that is the bog", RAIN, CAMP)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the boy and he did not notice", "and that is the fiddle", "that is the string and it is leaning", "that is the man and he is waiting for a star")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hill": eye([-60, 160, -1950], [0, 0, 0], 92),
    "fiddle": eye([-120, -380, -1800], [-150, -600, -720], 46),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Microscope", "membrane": "Climbers", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PampasGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hobby", "Time", 3), ("Kestrel", "Charge", 2), ("Hornet", "Space", 4), ("Tiger", "Mass", 2), ("Styracosaurus", "Space", 2))]
HIVES = []
