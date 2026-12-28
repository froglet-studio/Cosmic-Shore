"""Do not get up. It is only Mrs Wasp and she lives here.
"""
import math

import numpy as np

from figures import fill, on, sit, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hehadawaspandshehadabottletosleepinandhestrokedher"
SEED = 4305
NAME = "She Only Stung Him Once and That Was Because of a Train"
DESCRIPTION = "He found her in Spain and she was in a nest that was as big as a button. And he put her in a bottle and he brought her home on the train. And she was cross to begin with. And he put some sugar on his hand, and she came out and she had a bit. And she looked at him. And after that she came every day. And she would sit on his finger and wash her face. And he could stroke her! He did it with one finger, on the back, and she stopped what she was doing and she stood still for it. And he had lots of grand people to tea. And they said, there is a wasp. And he said, yes, that is right. And she walked round the edge of the plate. And she had her own bottle, and it had a cork in with a hole, and she went to bed at seven. And there was a train once, and a man wanted to see the ticket, and he shut the bottle up with her half out, and so she stung him, and nobody could blame her. And it got to be winter. And she was very old then, for a wasp, she was nine months. And she could not eat. And he gave her a bit of sugar and she just wagged her tail to say thank you. And she is in the museum now and she has got a label."
SUBJECT = "Sir John Lubbock pet wasp from the Pyrenees, kept nine months, British Association 1872, preserved in the Natural History Museum"
ORIGIN = {
    "maker": "a man who liked everybody",
    "today": "bzz",
    "needs": "she is only washing her face",
}
BOTTLE, SOFA, WASP = W.TEAMS


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is her bottle, it is on its side and that is where she sleeps, and the core is the sugar
    FY = -800; PB = "that is her bottle and she goes to bed at seven"; ax = W.unit(P(1, 0.18, -0.16)); sx = W.unit(UP - ax * ax[1])
    spin(P(0, 0, 0), [(-640, 60), (-636, 330), (-600, 520), (-420, 560), (300, 560), (470, 480), (590, 330), (650, 210), (860, 200)], PB, lambda m, a, i: None if 2 < m < 6 and math.cos(a) > -0.35 and i % 3 else W.BLUE if m == 7 and i % 2 or (m == 3 and i % 9 == 0) else BOTTLE, 82, 15, ax=ax, sx=sx)
    PE = "and that is the label and it says Mrs Wasp"
    [fill(w, ax * (u * 78 - 60) - sx * math.cos(b) * 588 + np.cross(ax, sx) * math.sin(b) * 588, -sx * math.cos(b) + np.cross(ax, sx) * math.sin(b), ax, (588 * 0.135 * 0.9, 13, 73), W.BLUE if abs(u) == 2 or abs(v) == 2 else SOFA, PE, 446, 1130) for u in range(-2, 3) for v in range(-2, 3) for b in [math.radians(34) + v * 0.135]]
    # that is her, she is half out, and he is stroking her
    PW = "that is her and she is having her back stroked"
    c = P(800, 330, -420); f = W.unit(P(-0.75, 0.05, -0.66)); u_ = UP; s_ = W.unit(np.cross(u_, f)); k = 2.35
    ball(c, P(46, 46, 46) * k, WASP, PW, 48, 14, lambda v: SOFA if v[1] > 0.55 else WASP, None); h = c + f * 84 * k + u_ * 8 * k; ball(h, P(34, 38, 34) * k, WASP, PW, 38, 13, None, None)
    ab = c - f * 60 * k; spin(ab, [(0, 14 * k), (18 * k, 34 * k), (42 * k, 45 * k)], PW, lambda m, a, i: SOFA if m == 0 else WASP, 42, 14, ax=W.unit(-f + UP * 0.25), sx=s_)
    for e in (-1, 1):
        ball(h + s_ * e * 25 * k + f * 14 * k + u_ * 8 * k, P(14, 21, 14) * k, SOFA, PW, 24, 12, None, None); tube(w, [h + u_ * 34 * k + s_ * e * 10 * k, h + u_ * 66 * k + s_ * e * 30 * k + f * 14 * k, h + u_ * 50 * k + s_ * e * 48 * k + f * 40 * k], [13, 12, 11], SOFA, PW, 5, 44)
        for m in range(3): x = (24, -4, -30)[m]; tube(w, [c + f * x * k - u_ * 24 * k + s_ * e * 30 * k, c + f * x * 1.5 * k - u_ * 20 * k + s_ * e * 74 * k, c + f * x * 1.8 * k - u_ * 78 * k + s_ * e * 90 * k], [14, 13, 11], W.BLUE if m == 1 else WASP, PW, 5, 52) 
    tube(w, [P(560, 940, -330), P(640, 780, -400), P(740, 610, -430), P(800, 490, -420)], [64, 60, 56, 40], W.BLUE, "and that is his finger", 8, 48, bands=lambda t, i: SOFA if t < 0.3 else W.BLUE)
    # that is the hand with the sugar on
    PH = "that is his hand and there is some sugar on it"; c = P(-560, 260, -560); n_ = W.unit(P(0.2, 0.75, -0.6)); a_ = W.unit(P(0.95, 0.1, 0.35)); a_ = W.unit(a_ - n_ * (a_ @ n_)); b_ = np.cross(n_, a_); [fill(w, c + a_ * i * 58 + b_ * j_ * 56, W.unit(n_ + a_ * 0.12 * i), a_, (52, 30, 54), W.BLUE, PH, 446, 1130) for i in (-1.5, -0.5, 0.5, 1.5) for j_ in (-1.5, -0.5, 0.5, 1.5)]
    [tube(w, [c + a_ * 120 + b_ * j_ * 54, c + a_ * 200 + b_ * j_ * 58 + n_ * 6, c + a_ * 270 + b_ * j_ * 62 + n_ * 40], [27, 24, 20], W.BLUE, PH, 6, 42) for j_ in (-1.5, -0.5, 0.5, 1.5)]; tube(w, [c - a_ * 60 + b_ * 100, c - a_ * 10 + b_ * 170 + n_ * 20, c + a_ * 60 + b_ * 200 + n_ * 40], [28, 25, 20], W.BLUE, PH, 6, 42); [fill(w, c - a_ * (150 + 62 * m), n_, a_, (120, 90, 57), SOFA, PH, 446, 1130) for m in range(3)]
    [fill(w, c + n_ * 56 + a_ * x + b_ * y, n_, a_, (40, 38, 40), BOTTLE if x > 0 else WASP, "and that is the sugar", 446, 1130) for x, y in ((-30, 0), (26, 40), (26, -36))]
    # those are the grand people and they have come to tea
    PG = "those are the grand people and they said, there is a wasp"
    for g, (a, C) in enumerate(((-114, SOFA), (-66, BOTTLE), (-14, SOFA), (30, WASP), (74, BOTTLE), (112, SOFA), (152, WASP), (194, BOTTLE))):
        a = math.radians(a); c = P(math.cos(a) * 820, FY + 14, math.sin(a) * 820); f = P(-math.cos(a), 0, -math.sin(a)) if g > 1 else W.unit(P(-math.cos(a) * 1.6, 0, -0.8)); k = 1.8 if g < 2 else 1.5; s_ = np.cross(UP, f); sit(w, c + UP * 100, f, C, k, ((0.9, 1.6), (0.3, 0.4)), PG); hd(c + UP * (100 + 122 * k), 28 * k, f, W.BLUE, (WASP, SOFA, BOTTLE)[g % 3], PG, 0.6 if g % 2 else 0)
        [fill(w, c - f * 64 + s_ * i * 62 + UP * (44 + 70 * m), f, UP, (57, 20, 65), W.BLUE if m == 3 and i == 0 else SOFA, "and that is the sofa", 446, 1130) for i in (-1, 0, 1) for m in range(4)]; q = c + f * 84 + UP * (100 + 66 * k); spin(q, [(0, 16), (28, 26)], "and that is the tea", lambda m, a_, i: W.BLUE if i % 2 else BOTTLE, 22, 11)
    PT_ = "that is the table and she walked round the edge of the plate"; c = P(0, FY + 14, -640); [fill(w, c + UP * 110 + P(math.cos(b) * r, 0, math.sin(b) * r), UP, P(math.cos(b), 0, math.sin(b)), (math.tau * r / n * 0.9, 14, 52), W.BLUE if r < 100 else BOTTLE, PT_, 446, 1130) for r, n in ((34, 4), (90, 9), (146, 14)) for i in range(n) for b in [math.tau * i / n]]; rod(c, c + UP * 100, 26, SOFA, PT_, 48); ball(c + P(-30, 150, 0), P(56, 36, 56), WASP, "and that is the cake", 26, 12, lambda v: W.BLUE if v[1] > 0.6 else WASP, None)

    floors.lay(w, "herringbone", FY - 6, "and that is the rug", WASP, SOFA)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is his finger", "that is her and she is having her back stroked", "that is his hand and there is some sugar on it", "and that is the sugar", "and that is the tea", "and that is the cake", "that is the table and she walked round the edge of the plate", "and that is the label and it says Mrs Wasp")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bottle": eye([-60, 160, -1950], [60, 0, 0], 98),
    "her": eye([300, 420, -1750], [560, 330, -400], 50),
    "tea": eye([0, -330, -1850], [0, -560, -740], 56),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Birdcages", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Time", 5), ("Macrotermes", "Mass", 4), ("Quetzal", "Space", 4), ("Poodle", "Charge", 4), ("Lampris", "Space", 4))]
HIVES = []
