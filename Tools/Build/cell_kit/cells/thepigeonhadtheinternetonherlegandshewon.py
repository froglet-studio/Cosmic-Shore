"""Hold on to your sandwich. Now. Who is going to win?
"""
import math

import numpy as np

from figures import fill, man, on, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thepigeonhadtheinternetonherlegandshewon"
SEED = 4311
NAME = "He Had Only Got to Four and She Was Already Home"
DESCRIPTION = "And they were sending something from one office to the other office and it took all day. And it was the computer that took all day. And a man said, a pigeon would be quicker. And everybody laughed and then they stopped. And they got one. And her name was Winston and she was eleven months. And they tied a little card on her leg and it had got everything on it, all the same things. And they said go, and they pushed the button, and they threw her up. And she went round once so that she knew. And there is a lot of hills and there was a hawk but he was looking the other way. And in the office they were watching the number go up and it said one. And then it said two. And they had a cup of tea. And there was a tap at the window! And there she was, and she wanted her corn. And they took the card off and it was all there. And the computer said four. And that was four out of a hundred. And the telephone people said that it was not their fault. And she did not get anything on her leg going home."
SUBJECT = "Winston the racing pigeon beats the broadband line in South Africa 2009, a memory card on a leg, sixty miles"
ORIGIN = {
    "maker": "somebody who was tired of waiting",
    "today": "a cup of tea",
    "needs": "a pigeon",
}
BIRD, OFFICE, LINE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, rod, rows, hd = on(w, "ball", "rod", "rows", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the thing that goes round while you wait, and the core is what you are waiting for
    FY = -800; PL = "that is the thing that goes round while you wait"
    for g in range(24):
        a = math.pi / 2 - math.tau * (g + 0.5) / 24
        for ri in range(4):
            for e in (-0.22, 0.22):
                r = 512 + 62 * ri; b = a + e * math.tau / 24; q = P(math.cos(b) * r, math.sin(b) * r - 20, -70)
                fill(w, q, P(0, 0, -1), P(-math.sin(b), math.cos(b), 0), (58, 44, math.tau * r / 24 * 0.41), LINE if g == 0 else W.BLUE if g % 6 == 5 and ri in (1, 2) else OFFICE, "and that is how far it has got" if g == 0 else PL, 446, 1130)
    # that is her, she has come in at the top, and that is the card on her leg
    PB = "that is her and she is home"; c = P(60, 880, -120); f = W.unit(P(-1, 0.05, -0.25)); s_ = W.unit(np.cross(UP, f))
    rows(c, P(196, 118, 118), 46, 13, PB, lambda q, r, i: W.BLUE if (r + i) % 7 == 0 else BIRD)
    ball(c + f * 206 + UP * 78, P(72, 74, 66), BIRD, PB, 30, 13, None, None); rod(c + f * 150 + UP * 16, c + f * 186 + UP * 40, 90, LINE, "and that is the shiny bit of her neck", 30)
    fill(w, c + f * 304 + UP * 66, W.unit(P(0, 0, -1)), f, (22, 24, 56), W.BLUE, PB, 446, 1130); fill(w, c + f * 220 + UP * 96 + P(0, 0, -84), P(0, 0, -1), UP, (22, 12, 22), LINE, PB, 446, 1130)
    for e in (-1, 1):
        for m in range(4):
            for n in range(3): fill(w, c + f * (70 - 66 * m - 20 * n) - UP * (-22 + 40 * n) + s_ * e * 134, s_ * e, W.unit(-f - UP * 0.35), (36, 13, 62), W.BLUE if n == 1 else LINE, "and those are her wings and they are folded up", 446, 1130)
    for m in range(4): fill(w, c - f * (212 + 60 * m) - UP * (20 + 24 * m), W.unit(UP - f * 0.3), -f, (150 - 16 * m, 26, 56), W.BLUE if m == 3 else BIRD, "and that is her tail", 446, 1130)
    q = c - UP * 104 + f * 40 - Z * 130; rod(c - UP * 100 + f * 40 - Z * 60, q - UP * 60, 18, LINE, PB, 40); fill(w, q - UP * 20 + P(0, 0, -34), P(0, 0, -1), UP, (96, 16, 72), LINE, "and that is the card and it has got everything on it", 446, 1130)
    # those are the desks and everybody is watching the number
    PD = "those are the desks and they have all stopped work"
    for g in range(9):
        a = math.radians(-22 + 28 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); c = o * 790 + UP * (FY + 14)
        [fill(w, c - o * 78 + s_ * i * 58 + UP * 84, UP, s_, (76, 16, 54), W.BLUE if i == 0 else OFFICE, PD, 446, 1130) for i in (-1, 0, 1)]; fill(w, c - o * 84 + UP * 142, W.unit(o + UP * 0.1), UP, (84, 18, 66), LINE, PD, 446, 1130)
        man(w, c + o * 30, UP, -o, (BIRD, LINE, OFFICE)[g % 3], 1.55, ((0.5, 0.6), (0.5, 0.6)), 0.0, part=PD); hd(c + o * 30 + UP * 304, 44, -o, W.BLUE, (LINE, OFFICE, BIRD)[g % 3], PD)
    # that is the man who said a pigeon would be quicker and he has got her corn, and that is the telephone man
    PM = "that is the man who said that a pigeon would be quicker"; c = P(-190, FY + 14, -770); f = W.unit(P(0.4, 0, -0.9)); s_ = np.cross(UP, f); man(w, c, UP, f, BIRD, 1.9, ((0.2, 1.5), (0.8, 0.5)), 0.0, part=PM); hd(c + UP * 372, 54, W.unit(f + UP * 0.3), W.BLUE, LINE, PM); [fill(w, c + UP * (222 + 20 * (m % 2)) + f * (132 + 16 * (m % 3)) - s_ * (40 - 26 * m), UP, f, (17, 14, 20), LINE, "and that is her corn", 446, 1130) for m in range(5)]
    PT_ = "that is the telephone man and it is not his fault"; c = P(170, FY + 14, -770); f = W.unit(P(-0.3, 0, -0.9)); man(w, c, UP, f, OFFICE, 1.75, ((0.6, 0.4), (0.6, 0.4)), 0.0, part=PT_); hd(c + UP * 344, 52, W.unit(f - UP * 0.3), W.BLUE, BIRD, PT_); rod(c + UP * 160 + f * 110, c + UP * 160 + f * 110 + P(150, 30, 0), 26, LINE, "and that is the plug and he has looked at it", 40)

    floors.lay(w, "lattice", FY - 6, "and that is the office and it has got carpet", BIRD, LINE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the card and it has got everything on it", "and that is her corn", "and that is the plug and he has looked at it", "that is the man who said that a pigeon would be quicker", "that is the telephone man and it is not his fault")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "wait": eye([-60, 160, -1950], [0, 60, 0], 98),
    "corn": eye([0, -330, -1850], [0, -540, -760], 52),
    "side": eye([1300, 650, -1450], [60, 120, 0], 86),
}
PARTS = {"nucleus": "Clocks", "membrane": "Telegraph", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Cockroach", "Time", 4), ("Gallus", "Mass", 4), ("ViolinBeetle", "Charge", 4), ("Ankylosaur", "Space", 2))]
HIVES = []
