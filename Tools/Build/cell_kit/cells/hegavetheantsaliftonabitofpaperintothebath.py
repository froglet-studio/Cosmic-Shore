"""Do not sit there. That is an ant. He is on a little lift.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hegavetheantsaliftonabitofpaperintothebath"
SEED = 4296
NAME = "They Never Told Anybody About Him and He Was Quite Hurt"
DESCRIPTION = "There was a very clever man and he got a prize for sums that nobody else could do. And there were some ants in his bathroom. And he wanted to know how they know. And so he hung some sugar on a string, up high, where they could not get it. And he had some bits of paper, and he folded them like a little boat. And when an ant came, he let it walk on the paper, and he carried it over to the sugar. And it had some. And then it walked on the paper, and he carried it home. And it was a lift service. And then he watched. And they all told each other, come and stand here, it is this bit of floor. And the paper came and they got on! And there was no path at all, there was only him. And he got some coloured pencils, and when an ant went along he drew a line behind it all round the bath. And the first line was all wiggly. And the next ant went on it, but he was in a hurry and he cut the corners. And by the tenth one it was straight. And nobody had told them how to do a straight line. And his wife wanted a bath. And he said, just one more. And she could hear him in there saying, going up. And there were ants on the taps, and they were waiting."
SUBJECT = "Richard Feynman and the ants in his bath, paper ferry to a sugar lump on a string and coloured pencil trails"
ORIGIN = {
    "maker": "an ant who was not told",
    "today": "going up",
    "needs": "mind the paper",
}
ANT, SUGAR, BATH = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, hd, spin = on(w, "ball", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the bath, and the core is in it, and he has drawn on it all the way round
    FY = -800; PB = "that is the bath and nobody can have one"
    for vi in range(9):
        v = math.radians(-84 + 10.5 * vi); k = max(5, round(math.tau * math.cos(v) * 700 / 88))
        for i in range(k):
            a = math.tau * (i + 0.5 * (vi % 2)) / k; q = P(math.cos(a) * math.cos(v) * 830, math.sin(v) * 560 + 20, math.sin(a) * math.cos(v) * 610)
            if math.sin(a) < -0.45 and vi > 4 and abs(math.cos(a)) < 0.8: continue
            fill(w, q, W.unit(P(q[0] / 830 ** 2, q[1] / 560 ** 2, q[2] / 610 ** 2)), W.unit(P(-math.sin(a) * 830, 0, math.cos(a) * 610)), (86, 16, math.tau * math.cos(v) / k * math.hypot(math.sin(a) * 830, math.cos(a) * 610) * 0.92), W.BLUE if (i * 2 + vi * 3) % 13 == 0 else BATH, PB, 446, 1130)
    [fill(w, P(math.cos(a) * 880, 40, math.sin(a) * 660), UP, W.unit(P(-math.sin(a) * 880, 0, math.cos(a) * 660)), (78, 34, 96), W.BLUE if i % 5 == 0 else BATH, "and that is the edge and they are walking on it", 446, 1130) for i in range(44) for a in [math.tau * i / 44] if not (math.sin(a) < -0.45 and abs(math.cos(a)) < 0.7)]
    for ex in (-1, 1): tube(w, [P(ex * 560, -440, -260), P(ex * 640, -580, -330), P(ex * 610, -700, -360), P(ex * 690, -760, -400)], [58, 46, 34, 48], SUGAR, "and those are its feet", 8, 50)
    # those are the taps and there is an ant on each one
    PT_ = "those are the taps and they are waiting"
    for z in (-150, 150): tube(w, [P(900, 60, z), P(900, 190, z), P(840, 270, z), P(740, 270, z), P(710, 190, z)], [40, 38, 36, 34, 34], SUGAR, PT_, 8, 50, bands=lambda t, i: W.BLUE if int(t * 12) % 4 == 0 else SUGAR); spin(P(900, 330, z), [(0, 30), (24, 74), (48, 30)], PT_, lambda m, a, i: W.BLUE if i % 3 == 0 else BATH, 34, 13)
    # those are the ants, and that one is on the lift
    def ant(c, f, k, part, up=UP, C=ANT):
        f = W.unit(f - up * (f @ up)); s_ = np.cross(up, f)
        def blob(q, r): ball(q, P(r, r, r) * k, C, part, max(15, r * 0.62 * k), 11 if k < 1 else 12, lambda v: C, None)
        blob(c + up * 52 * k - f * 74 * k, 46); blob(c + up * 50 * k, 26); blob(c + up * 62 * k + f * 62 * k, 33)
        for e in (-1, 1):
            [tube(w, [c + up * 48 * k + f * x * 22 * k + s_ * e * 24 * k, c + up * 76 * k + f * x * 46 * k + s_ * e * 74 * k, c + up * 6 * k + f * x * 66 * k + s_ * e * 112 * k], [9 * k + 3, 8 * k + 3, 7 * k + 3], W.BLUE if x == 0 else C, part, 5, 40 * k) for x in (-1, 0, 1)]
            tube(w, [c + up * 88 * k + f * 80 * k + s_ * e * 14 * k, c + up * 128 * k + f * 104 * k + s_ * e * 34 * k, c + up * 120 * k + f * 146 * k + s_ * e * 48 * k], [7 * k + 3, 6 * k + 3, 5 * k + 3], C, part, 5, 34 * k)
    PL = "that is the one on the lift and he is going up"; c = P(-560, 500, -330); u_ = W.unit(P(0.1, 1, -0.25)); f = W.unit(P(0.95, 0, -0.3)); f = W.unit(f - u_ * (f @ u_)); s_ = np.cross(u_, f); [fill(w, c + f * i * 88 + s_ * j_ * 88 + u_ * (26 * (abs(j_) == 1.5)), W.unit(u_ - s_ * (0.7 * np.sign(j_) if abs(j_) == 1.5 else 0)), f, (84, 12, 84), W.BLUE, "and that is the bit of paper", 446, 1130) for i in range(-2, 3) for j_ in (-1.5, -0.5, 0.5, 1.5)]; ant(c + u_ * 12, f, 1.7, PL, u_)
    # that is the sugar and it is on a string, and nobody can get it
    PS = "that is the sugar and it is on a string"; c = P(430, 800, -330)
    for n_, a_, b_ in ((X, UP, Z), (-X, UP, Z), (UP, X, Z), (-UP, X, Z), (Z, X, UP), (-Z, X, UP)): [fill(w, c + n_ * 112 + a_ * i * 72 + b_ * j_ * 72, n_, a_, (68, 14, 68), W.BLUE if (i + j_) % 2 else SUGAR, PS, 446, 1130) for i in (-1, 0, 1) for j_ in (-1, 0, 1)]
    [fill(w, c + UP * (150 + 44 * m), Z, UP, (12, 12, 40), BATH, PS, 446, 1130) for m in range(3)]
    # and they are all along the lines, and that is the floor
    PR = "those are the ones that he has not taken yet"
    for g in range(7): a = math.radians(-14 + 32 * g); ant(P(math.cos(a) * 880, 62, math.sin(a) * 660), P(-math.sin(a) * 880, 0, math.cos(a) * 660), 0.85, PR)
    for z in (-150, 150): ant(P(790, 312, z), P(-1, 0, 0), 0.7, "that one is on the tap")
    for q in range(3): [fill(w, P(math.cos(a) * r, FY + 14, math.sin(a) * r), UP, P(-math.sin(a), 0, math.cos(a)), (15, 12, 48), (ANT, SUGAR, W.BLUE)[q], "and that is the line that he drew and it is getting straighter", 446, 1130) for i in range(64) for a in [math.tau * i / 64] for r in [500 + 100 * q + (34 - 15 * q) * math.sin(9 * a + q)]]
    # that is him, and that is her and she has got a towel
    PM = "that is him and he got a prize for sums"; c = P(-270, FY + 14, -790); f = W.unit(P(-0.95, 0, 0.3)); s_ = np.cross(UP, f); man(w, c, UP, f, SUGAR, 1.9, ((2.7, 0.3), (0.2, 0.1)), 0.0, part=PM); hd(c + UP * 372, 56, W.unit(f + UP * 0.5), W.BLUE, ANT, PM, 0.6)
    PW = "that is her and she would like a bath"; c = P(270, FY + 14, -770); f = W.unit(P(-0.7, 0, -0.7)); s_ = np.cross(UP, f); spin(c, [(0, 112), (150, 84), (250, 74), (316, 40)], PW, lambda m, a, i: W.BLUE if i % 6 == 0 else ANT, 42, 13); hd(c + UP * 376, 53, f, W.BLUE, SUGAR, PW, 0.9); tube(w, [c + UP * 414 - s_ * 50, c + UP * 440, c + UP * 414 + s_ * 50], [26, 34, 26], SUGAR, PW, 7, 34); [fill(w, c + f * 124 + s_ * i * 42 + UP * (120 + 46 * j_), f, UP, (39, 14, 43), W.BLUE if j_ == 0 else SUGAR, "and that is her towel", 446, 1130) for i in (-1, 0, 1) for j_ in range(4)]

    floors.lay(w, "lattice", FY - 6, "and that is the bath room floor", ANT, SUGAR)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the one on the lift and he is going up", "and that is the bit of paper", "those are the ones that he has not taken yet", "that one is on the tap", "and that is the line that he drew and it is getting straighter", "that is him and he got a prize for sums", "that is her and she would like a bath", "and that is her towel")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bath": eye([-60, 260, -1950], [0, 40, 0], 98),
    "towel": eye([0, -330, -1850], [0, -560, -760], 54),
    "lift": eye([-900, 700, -1500], [-300, 330, -200], 60),
}
PARTS = {"nucleus": "Cauldron", "membrane": "Signals", "cytoplasm": ("Grain", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manatee", "Time", 2), ("Argyroneta", "Space", 4), ("Sunbittern", "Mass", 4), ("Dytiscus", "Charge", 4), ("Aix", "Time", 4))]
HIVES = []
