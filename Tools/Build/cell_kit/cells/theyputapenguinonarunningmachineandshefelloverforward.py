"""Do not lean on it. She thinks that it is going somewhere.
"""
import math

import numpy as np

from figures import fill, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyputapenguinonarunningmachineandshefelloverforward"
SEED = 4342
NAME = "She Was Fat and She Leaned Back"
DESCRIPTION = "And when he has been fishing he is so full that he is like a jug. And he has got to walk home and it is miles, and he does not fall over, or not all that often. And they wanted to know how. And so they went and borrowed some, and they were kings. And they got a running machine like in a gym and they put a clear box round it. And the first one would not. He just leaned on the back of it and he slid along on his heels and he looked at them. And he did that all day. And so they got another one. And she got on and off she went, with her arms out, and she did it as if she had got a train to catch. And they had weighed her in a bucket. And then she did not have any dinner for two weeks, she does that anyway, and she went on it again and she was thin. And when she is fat she wobbles more from side to side. And when she is thin she stands up like a waiter. And they wrote that down. And then it was finished and they took them all home, and there was one who went and stood by the machine."
SUBJECT = "King penguins walk on a treadmill fat and thin, Roehampton 2016, waddle and the slider who would not walk"
ORIGIN = {
    "maker": "a king who had had his dinner",
    "today": "a running machine out of a gym",
    "needs": "somebody in a bucket on some scales",
}
BELT, KING, SCALE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, rod, rows, hd, spin = on(w, "ball", "rod", "rows", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the running machine from the side, and it goes round and round, and the core is what makes it go
    FY = -800; PB = "that is the machine and it is not going anywhere"; L = 420; R = 510; per = 4 * L + math.tau * R; n = 60
    for k in range(n):
        s = per * k / n
        if s < 2 * L: p, d = P(-L + s, R, 0), P(1, 0, 0)
        elif s < 2 * L + math.pi * R: a = math.pi / 2 - (s - 2 * L) / R; p, d = P(L + math.cos(a) * R, math.sin(a) * R, 0), P(math.sin(a), -math.cos(a), 0)
        elif s < 4 * L + math.pi * R: p, d = P(L - (s - 2 * L - math.pi * R), -R, 0), P(-1, 0, 0)
        else: a = -math.pi / 2 - (s - 4 * L - math.pi * R) / R; p, d = P(-L + math.cos(a) * R, math.sin(a) * R, 0), P(math.sin(a), -math.cos(a), 0)
        nn = P(-d[1], d[0], 0); [fill(w, p + Z * (z * 74), nn, Z, (per / n * 0.86, 22, 70), W.BLUE if (k % 5 == 0) else BELT if k % 2 else SCALE, PB, 446, 1130) for z in (-1.5, -0.5, 0.5, 1.5)]
    PR = "and those are the rollers"; [fill(w, P(e * (L + 70) + math.cos(b) * 0, 0, 0) + P(math.cos(b) * 330 * 1, math.sin(b) * 330, -40), P(0, 0, -1), P(math.cos(b), math.sin(b), 0), (44, 18, 130), SCALE if m % 2 else W.BLUE, PR, 446, 1130) for e in (-1, 1) for m in range(12) for b in [math.tau * m / 12] if math.hypot(e * (L + 70) + math.cos(b) * 330, math.sin(b) * 330) > 560]
    # that is her and she is fat, and that is her when she is thin, and that is the one who would not
    def king(c, up, f, k, wd, Q, step=True):
        up, f = W.unit(up), W.unit(f); f = W.unit(f - up * (f @ up)); s_ = np.cross(up, f); rows(c + up * 150 * k, P(86 * wd, 146, 82 * wd) * k, 36, 13, Q, lambda q, r, i: (W.BLUE if q[2] > 0.35 else KING), lambda q: True, up, s_); h = c + up * 318 * k + f * 14 * k; ball(h, P(52, 56, 52) * k, KING, Q, 27, 12, None, None); fill(w, h + f * 84 * k, up, f, (20, 16, 62 * k), SCALE, Q, 446, 1130); [fill(w, h + s_ * e * 58 * k - up * 20 * k, s_ * e, up, (40 * k, 12, 58 * k), SCALE, Q, 446, 1130) for e in (-1, 1)]; [fill(w, c + up * (230 - 72 * m) * k + s_ * e * (100 * wd + 34 * m) * k, W.unit(s_ * e + up * 0.4), W.unit(-up + s_ * e * 0.5), (44 * k, 12, 72 * k), KING, Q, 446, 1130) for e in (-1, 1) for m in range(2)]; [fill(w, c + s_ * e * 40 * k + f * (14 + (34 if step and e > 0 else 0)) * k + up * 6, up, f, (44 * k, 14, 66 * k), SCALE, Q, 446, 1130) for e in (-1, 1)]
    king(P(-190, R + 26, 0), P(-0.22, 1, 0), P(1, 0, -0.5), 1.15, 1.22, "that is her when she is fat and she wobbles"); king(P(260, R + 26, 0), P(0.04, 1, 0), P(1, 0, -0.5), 1.1, 0.8, "and that is her when she is thin and she is like a waiter")
    PG = "and that is the clear box so that she does not fall off"; [rod(P(x, R + 20, z), P(x, 930 - 0.35 * (abs(x) - 400), z), 17, W.BLUE, PG, 60) for x in (-520, 520) for z in (-150, 150) if math.hypot(x, 930) < 1080]; [rod(P(-500, 940, z), P(500, 940, z), 15, SCALE, PG, 66) for z in (-150, 150)]
    # that is the bucket and the scales, and that is the lady writing it down, and that is the one who slid
    PS = "that is him in the bucket and he is being weighed"; c = P(-80, FY + 14, -730); [fill(w, c + P(-50 + 100 * i, 20, -50 + 100 * j_), UP, X, (92, 34, 92), SCALE if (i + j_) % 2 else W.BLUE, PS, 446, 1130) for i in (0, 1) for j_ in (0, 1)]; spin(c + UP * 44, [(0, 90), (150, 122)], PS, lambda m, a, i: W.BLUE if i % 4 == 0 else BELT, 44, 13); king(c + UP * 74, UP, P(0.3, 0, -1), 1.0, 0.9, PS, False)
    PL = "that is the lady and she is writing it down"; c = P(300, FY + 14, -690); f = W.unit(P(-0.7, -0.1, -0.7)); spin(c, [(0, 122), (160, 84), (270, 60), (300, 30)], PL, lambda m, a, i: W.BLUE if i % 5 == 0 else SCALE, 40, 12); hd(c + UP * 356, 53, f, W.BLUE, BELT, PL, 1.4); [fill(w, c + f * 118 + UP * (200 + 52 * m), W.unit(f + UP * 0.5), UP, (88, 13, 48), W.BLUE if m else BELT, PL, 446, 1130) for m in range(2)]
    king(P(-400, FY + 14, -620), P(-0.42, 1, 0.1), P(1, 0, -0.5), 1.1, 1.15, "that is the one who would not and he slid along on his heels", False)
    PO = "and those are the other ones and they want to go home"
    for g in range(9): a = math.radians(0 + 22.5 * g); o = P(math.cos(a), 0, math.sin(a)); king(o * 800 + UP * (FY + 14), UP + P(0.1 * math.sin(g * 2), 0, 0), -o, 1.0, 1.05, PO, False)

    floors.lay(w, "lattice", FY - 6, "and that is the floor of the gym", KING, BELT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is her when she is fat and she wobbles", "and that is her when she is thin and she is like a waiter", "that is him in the bucket and he is being weighed", "that is the one who would not and he slid along on his heels", "that is the lady and she is writing it down")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "machine": eye([-60, 160, -1950], [0, 120, 0], 98),
    "bucket": eye([0, -330, -1850], [0, -580, -690], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Gears", "membrane": "Signals", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("EagleRay", "Mass", 2), ("Eunice", "Charge", 4), ("Brittlestar", "Time", 4), ("Amphiprion", "Charge", 4), ("Euprymna", "Space", 4))]
HIVES = []
