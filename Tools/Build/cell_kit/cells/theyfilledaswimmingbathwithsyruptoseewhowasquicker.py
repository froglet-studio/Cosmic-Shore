"""Mouth shut. Goggles on. Ready. Do not lick the side.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyfilledaswimmingbathwithsyruptoseewhowasquicker"
SEED = 4340
NAME = "It Was Just the Same and It Took a Week to Get It Off"
DESCRIPTION = "And there are two very clever men in the olden days who had an argument, and one said you would go slower in syrup, and the other one said no you would not. And nobody ever tried it! For three hundred years they only did sums. And so a man said, right. And he had to get twenty two letters to say that he could, and one of them was about the drains. And they put three hundred kilos in, and it was not sugar, it is the stuff that is in salad cream and ice cream. And they stirred it with a pump and it went all night. And it looked like something you had blown out of your nose. And sixteen people got in. And they swam up and they swam down, and there was a man with a watch. And then they did it in the proper water next door. And it was the same! It was just the same. Because it is harder to push through, but there is more for your hands to push on. And so they were both wrong, or they were both right. And there was one lady who came out and her hair was standing up by itself. And she went home like that on the bus."
SUBJECT = "Swimming in syrup is as fast as swimming in water, Minnesota 2004, guar gum in a pool, Newton against Huygens, Ig Nobel chemistry prize 2005"
ORIGIN = {
    "maker": "an argument three hundred years old",
    "today": "twenty two letters and one about the drains",
    "needs": "something that is in ice cream",
}
SYRUP, POOL, LANE = W.TEAMS


def build(w):
    ball, disc, hd, spin = on(w, "ball", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the bath from on top and that side is syrup and that side is water, and the core is in the middle and it is not in either
    FY = -800; PS = "that is the syrup and it looks like something you have blown out of your nose"; PW = "and that is the proper water"; PE = "that is the edge and no running"
    for i in range(-11, 12):
        for j_ in range(-9, 13):
            x, y = i * 72, j_ * 70 + 20
            if math.hypot(x, y) < 470 or math.hypot(x, y) > 1070 or abs(x) > 760 or y > 800 or y < -640: continue
            edge = abs(x) > 700 or y > 720 or y < -570; lane = abs(i) in (4, 7) or i == 0
            C = (LANE if (i + j_) % 2 else W.BLUE) if edge else (W.BLUE if j_ % 2 else LANE) if lane else W.BLUE if (i * 2 + j_ * 5) % 9 == 0 else SYRUP if x < 0 else POOL
            fill(w, P(x, y, 60 if not edge else 20), P(0, 0, -1), UP, (68, 60 if edge else 17, 66), C, PE if edge else PS if x < 0 else PW, 446, 1130)
    # those are the people and they are all level, that is what he found out
    for k, (x, y) in enumerate(((-612, 260), (-398, 480), (612, 260), (398, 480))):
        Q = "those are the people and look, they are level"; c = P(x, y, -10); C = LANE; ball(c + UP * 120, P(48, 52, 48), W.BLUE if k % 2 else C, Q, 26, 12, None, None); [fill(w, c + UP * (30 - 62 * m), P(0, 0, -1), UP, (84 - 16 * m, 40, 56), C if m % 2 == 0 else W.BLUE, Q, 446, 1130) for m in range(3)]; [fill(w, c + P(e * (74 + 22 * m), 60 + (76 * m if e == (1 if k % 2 else -1) else -60 * m), 0), P(0, 0, -1), W.unit(P(e * 0.6, 1 if e == (1 if k % 2 else -1) else -1, 0)), (28, 22, 66), C, Q, 446, 1130) for e in (-1, 1) for m in range(2)]; [fill(w, c + P(e * 30, -160 - 60 * m, 0), P(0, 0, -1), UP, (34, 24, 56), C, Q, 446, 1130) for e in (-1, 1) for m in range(2)]
    # that is some of it coming over the side
    PD = "and that is some of it coming over the side"
    for g in range(6): x = -720 + 98 * g; n = 2 + (g * 3) % 4; [fill(w, P(x, -640 - 0 - 34 * m, -30 - 62 * m), W.unit(P(0, 0.8, -0.6)), W.unit(P(0, -0.5, -0.86)), (62 - 6 * m, 17, 66), SYRUP if m else W.BLUE, PD, 446, 1130) for m in range(n) if np.linalg.norm(P(x, -640 - 34 * m, -30 - 62 * m)) < 1090]
    # that is the man with the watch and that is the lady going home, and that is the bag
    PM = "that is the man with the watch"; c = P(60, FY + 14, -780); f = W.unit(P(-0.3, 0.2, 0.9)); man(w, c, UP, W.unit(P(-0.3, 0, 0.9)), POOL, 1.8, ((0.8, 1.3), (0.2, 0.2)), 0.0, part=PM); hd(c + UP * 352, 52, f, W.BLUE, LANE, PM); disc(c + P(-100, 330, -40), P(0, 0, -1), 46, LANE, "and that is the watch and it says the same", 27, 12)
    PL = "that is the lady and her hair is standing up by itself"; c = P(-330, FY + 14, -700); f = W.unit(P(0.4, 0, -0.9)); spin(c, [(0, 92), (130, 88), (240, 66), (272, 32)], PL, lambda m, a, i: W.BLUE if i % 4 == 0 else SYRUP, 38, 12); hd(c + UP * 332, 54, f, W.BLUE, LANE, PL); [fill(w, c + UP * 340 + W.unit(P(0.55 * (m - 2.5), 1.4, 0.2 * (m % 2))) * 104, P(0, 0, -1), W.unit(P(0.55 * (m - 2.5), 1.4, 0)), (24, 14, 96), SYRUP, PL, 446, 1130) for m in range(6)]
    PB = "and that is the bag and it was not sugar"; c = P(380, FY + 14, -660); [fill(w, c + P(-70 + 70 * i, 40 + 70 * m, 0) - Z * (20 * math.cos(1.2 * (i - 1))), P(0, 0, -1), UP, (66, 60, 66), W.BLUE if (i, m) in ((1, 1), (1, 2)) else SYRUP, PB, 446, 1130) for i in range(3) for m in range(4)]; [fill(w, c + P(-60 + 60 * i, 306, 0), P(0, 0, -1), X, (34, 30, 56), LANE, PB, 446, 1130) for i in range(3)]
    PO = "those are the others and they have got their towels on"
    for g in range(9): a = math.radians(0 + 22.5 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * 800 + UP * (FY + 14); C = (POOL, LANE, SYRUP)[g % 3]; spin(c, [(0, 78), (130, 84), (230, 62), (262, 28)], PO, lambda m, a, i, C=C: W.BLUE if m == 0 and i % 2 else C, 38, 12); hd(c + UP * 320, 53, -o, W.BLUE, (LANE, SYRUP, POOL)[g % 3], PO)

    floors.lay(w, "steps", FY - 6, "and that is the wet bit where you slip", POOL, SYRUP)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are the people and look, they are level", "and that is some of it coming over the side", "and that is the watch and it says the same", "that is the lady and her hair is standing up by itself", "that is the man with the watch")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bath": eye([-60, 160, -1950], [0, 80, 0], 98),
    "lady": eye([0, -330, -1850], [0, -580, -700], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Cauldron", "membrane": "Buoys", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Wolf", "Mass", 2), ("Corgi", "Charge", 4), ("Greyhound", "Time", 4), ("Anglerfish", "Charge", 2))]
HIVES = []
