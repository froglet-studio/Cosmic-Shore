"""Two harriers passing something from one to the other in the air, and the core is the something.

He lets go. She is already upside down.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "harrier"
SEED = 1328
NAME = "He Lets Go and She Turns Over"
DESCRIPTION = "She has been on the nest since April, in the middle of the reeds, and she doesn't get out much. He comes over with the shopping. He doesn't land, because then everybody would know where it is. He calls, and she comes up under him, and he lets go of it, and just then she rolls right over on to her back in the air and puts up one foot. She doesn't look as if she's hurrying. Then she drops back into the reeds a good way off from the nest and walks the rest. He goes and gets another one. It's about eight times a day."
SUBJECT = "Marsh harriers, a male making an aerial food pass to the female, who turns upside down to catch it."
PARTS = {"nucleus": "Holdmyscarf", "membrane": "Colosseum", "cytoplasm": ("Threshing", "even"), "sky": "Longgrass"}
ORIGIN = {
    "maker": "living harriers and a marsh with a nest in it",
    "today": "two creatures that hand a thing over in the air",
    "needs": "something that can be dropped to a friend, and caught",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HER, REED, HIM = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


def bird(w, o, f, u, C, tip, reach):
    """One of them, with its wings right out. `u` is the way its back is, and `reach` is where its feet are going."""
    f = W.unit(np.array(f, float)); u = np.array(u, float); u = W.unit(u - f * (u @ f)); s = np.cross(u, f)
    P = curve([o - f * 190 - u * 6, o - f * 60, o + f * 70, o + f * 190 + u * 16], 480, 1130, 26); n = len(P); W_ = [(0, 42), (0.35, 84), (0.7, 88), (1, 52)]
    skin(w, B.Body(B.path(P), W_, W_, back=u), n, 31, 13, lambda s_, g, i, q: ("body", W.BLUE if (i + 2 * q) % 9 == 0 else C))
    c = P[-1] + f * 48 + u * 12; w.part = "head"
    ball(w, c, (s, u, f), (74, 70, 72), 84, (29, 20, 29), lambda i, d: W.BLUE if d[2] > 0.2 and abs(d[0]) > 0.35 and i % 2 else C)      # a round flat face, nearly an owl's
    for i in range(3):
        w.part = "bill"
        w.plate(hold(c + f * (78 + 17 * i) - u * (4 + 12 * i), 474, 1150), W.unit(u + f * 0.4), f, (28 - 7 * i, 25, 22), tip)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(hold(c + f * 52 + s * m * 46 + u * 26, 474, 1150), W.unit(f + s * m * 0.7 + u * 0.4), u, (25, 22, 25), tip)
        A = curve([o + f * 70 + s * m * 60 + u * 26, o + f * 120 + s * m * 230 + u * 92, o + f * 90 + s * m * 420 + u * 128, o + f * 10 + s * m * 610 + u * 120], 470, 1140, 27); k = len(A); w.part = "arm"
        w.rod(A, 40, 28, 27, lambda i, *_: W.BLUE if i % 6 == 5 else C, normal=u)
        for i in range(1, k):                                              # the back edge of the wing, long, with dark ends
            t = i / (k - 1); L = int(6.4 - 1.6 * t) if t < 0.72 else int(5 + 10 * (t - 0.72)); e = W.unit(-f * (1 - 0.75 * max(0, t - 0.6) / 0.4) + s * m * (0.10 + 1.5 * max(0, t - 0.6))); w.part = "wing"
            w.rod([hold(A[i] + e * (32 + 29 * j) - u * 2 * j, 470, 1145) for j in range(L)], 25, 14, 29, lambda j, *_, L=L, t=t: (tip if t > 0.62 else W.BLUE) if j >= L - 2 else C, normal=u)
        H = curve([o - f * 40 + s * m * 34 - u * 60, o - f * 30 + s * m * 44 - u * 140 if reach is None else (o + reach) / 2 + s * m * 60, (o - f * 20 + s * m * 50 - u * 210) if reach is None else reach + s * m * 62], 446, 1130, 26); w.part = "leg"
        w.rod(H, 24, 24, 26, lambda i, *_: W.BLUE if i % 4 == 3 else tip)
        g = W.unit(H[-1] - H[-2])
        for a in (-0.9, 0.0, 0.9):
            w.part = "claw"
            w.rod([hold(H[-1] + W.unit(g + s * a) * (16 + 20 * i), 440, 1130) for i in range(3)], 17, 17, 20, lambda i, *_: W.BLUE if i == 2 else tip)
    for j in range(-4, 5):
        e = W.unit(-f + s * 0.11 * j); w.part = "tail"
        w.rod([hold(o - f * 190 + e * (12 + 30 * i) + s * 12 * j, 470, 1145) for i in range(9)], 24, 14, 30, lambda i, *_: W.BLUE if i % 3 == 2 else C, normal=u)


def reeds(w):
    for q in range(150):                                                   # she has a nest in there somewhere
        a = q * W.GOLDEN; r = 330 + 560 * ((q * 0.7549) % 1); x, z = r * math.cos(a), r * math.sin(a) - 120; L = 6 + q % 6
        if z > 250 and abs(x) < 420:
            continue
        y0 = -math.sqrt(max(0, 1090 ** 2 - x * x - z * z)); Q = [at(x + 2.2 * i * i, y0 + 31 * i, z + 8 * math.sin(i + q)) for i in range(L)]; Q = [v for v in Q if 520 < np.linalg.norm(v) < 1120]
        if len(Q) > 2:
            w.part = "reed"
            w.rod(Q, 19, 17, 31, lambda i, *_, k=len(Q): W.BLUE if i >= k - 2 else REED)
    for h in range(4):
        for q in range(15):
            t = (q + 0.5 * (h % 2)) / 15 * math.tau; o = at(math.cos(t), 0, math.sin(t)); c = at(-560, -800, -330); w.part = "nest"
            w.plate(hold(c + o * (92 + 13 * h) + Y * 25 * h, 474, 1130), W.unit(o - Y * 0.4), Y, (41, 22, 27), W.BLUE if (q + h) % 4 == 0 else REED)
    for q in range(4):
        w.part = "egg"
        ball(w, at(-560 + 44 * math.cos(q * 1.57), -775, -330 + 44 * math.sin(q * 1.57)), (X, Y, Z), (26, 34, 26), 12, (22, 16, 22), lambda i, d: HER)


def build(w):
    bird(w, at(0, 780, 130), (0, -0.72, 0.70), (0, 0.70, 0.72), HIM, REED, None)
    bird(w, at(0, -770, 190), (0, 0.30, 0.95), (0, -0.95, 0.30), HER, HIM, at(0, -486, 130))
    reeds(w)
    B.first(w, "eye", "bill", "head", "claw", "leg", "body", "arm", "tail", "wing", "egg", "nest", "reed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "him": {"pos": at(330, 420, 1080).tolist(), "target": at(0, 780, 150).tolist(), "fov": 92},
    "her": {"pos": at(-360, -420, 1080).tolist(), "target": at(0, -740, 200).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 320, -1040).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rootvole", "Mass"), ("Dragonfly", "Time"), ("Hobby", "Charge"), ("Swallow", "Space"))]
HIVES = []
