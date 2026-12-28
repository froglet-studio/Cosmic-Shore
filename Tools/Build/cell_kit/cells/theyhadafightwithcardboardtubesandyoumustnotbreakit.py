"""En garde! Mind the end, it is going soggy.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyhadafightwithcardboardtubesandyoumustnotbreakit"
SEED = 4223
NAME = "The One Who Wins Is the One Who Has Still Got a Stick"
DESCRIPTION = "There is a field, and there are two hundred knights, and they have all got armour on, and it is cardboard. And there is one who is a castle. And there is one who is a fridge, because it was a fridge box. And they have got a sword and it is the middle out of the wrapping paper. And there are three rules. And one is you must not hit anybody in the face. And one is you must not break your tube. And one is you must not poke. And so you have to hit him very hard and very gently. And it goes, bop. And it bends. And if it bends, you are dead, and you have to go and lie down. And the last one with a straight one is the king, and he gets a cardboard crown. And it was a man who thought that grown ups have forgotten how to do it. And everybody makes their own on the kitchen floor with the big scissors, and it takes all week. And there was one with a dragon and it took eight people, and it had smoke. And then a cloud came. And it was only a little one. And everybody looked up. And there was a drop, and it went, pat. And two hundred knights ran for the trees. And the dragon went first at the ears."
SUBJECT = "Cardboard Tube Fighting League, cardboard armour, tubes that must not break, dragons"
ORIGIN = {
    "maker": "grown ups who have forgotten how to do it",
    "today": "a fridge with a sword",
    "needs": "a dry day",
}
DRAGON, KNIGHTS, FIELD = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the dragon, he is all boxes and it took eight people, and he goes all the way round the core
    FY = -800; PD = "that is the dragon and he is made of boxes"; pts = []
    for g in range(61): u = -0.20 + 1.09 * g / 60; a = math.radians(-90 + 360 * u); y = 490 - 960 * min(1.0, max(0.0, u)) + (0 if u < 1 else 380 * (u - 1)) + 26 * math.sin(g * 0.9); r = min(690, math.sqrt(max(1, 860 ** 2 - y * y))); pts.append(P(math.cos(a) * r, y, math.sin(a) * r))
    pts = np.array(pts); Ls = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]); N = 44
    for g in range(N):
        t = Ls[-1] * (g + 0.5) / N; q = np.array([np.interp(t, Ls, pts[:, i]) for i in range(3)]); q2 = np.array([np.interp(min(Ls[-1], t + 30), Ls, pts[:, i]) for i in range(3)]); q1 = np.array([np.interp(t - 30, Ls, pts[:, i]) for i in range(3)]); d = W.unit(q2 - q1); s_ = W.unit(np.cross(UP, d)); u_ = np.cross(d, s_); w_ = 34 + 62 * min(1, g / 16.0); L = Ls[-1] / N * 0.80
        for (n, o) in ((u_, s_), (-u_, s_), (s_, u_), (-s_, u_)):
            for e in (-1, 1): fill(w, q + n * w_ + o * e * w_ * 0.5, n, d, (w_ * 0.93, 11, L), (KNIGHTS if g % 4 == 1 else W.BLUE) if n is u_ or g % 4 == 3 and e > 0 else DRAGON, PD, 446, 1130)
        [fill(w, q + u_ * (w_ + 14 + 25 * m), s_, d, (28, 12, L * (0.72 - 0.26 * m)), KNIGHTS, "and those are his spikes", 446, 1130) for m in range(3)]
    # that is his face, his teeth are a bit bent
    c = pts[-1] + P(30, 50, -30); f = W.unit(P(0.05, 0.10, -1)); s_ = W.unit(np.cross(UP, f)); PH = "and that is his face and it is a fridge box"
    for i in range(5):
        for j_ in range(4):
            fill(w, c + s_ * (i - 2) * 50 + UP * (j_ * 48 - 20) + f * 60, f, UP, (47, 14, 45), DRAGON, PH, 446, 1130); fill(w, c + s_ * (i - 2) * 50 + UP * 170 - f * (j_ * 48 - 34), UP, f, (47, 12, 45), DRAGON, PH, 446, 1130)
    for e in (-1, 1): [fill(w, c + s_ * e * 70 + UP * 142 + f * 82 + (s_ * math.cos(b) + UP * math.sin(b)) * 34, f, -s_ * math.sin(b) + UP * math.cos(b), (22, 16, 24), KNIGHTS, PH, 446, 1130) for m in range(8) for b in [math.tau * m / 8]]; fill(w, c + s_ * e * 70 + UP * 142 + f * 78, f, UP, (30, 18, 30), W.BLUE, PH, 446, 1130); tube(w, [c + s_ * e * 90 + UP * 190, c + s_ * e * 130 + UP * 250, c + s_ * e * 120 + UP * 320], [24, 18, 8], KNIGHTS, PH, 6, 36, lambda t, k: KNIGHTS); fill(w, c + s_ * e * 52 + UP * 34 + f * 78, f, UP, (24, 14, 20), W.BLUE, PH, 446, 1130)
    [fill(w, c + s_ * (m - 3) * 34 + UP * -62 + f * 60, f, W.unit(-UP + s_ * 0.2 * (m % 3 - 1)), (25, 11, 40), W.BLUE, PH, 446, 1130) for m in range(7)]; [fill(w, c + s_ * (i - 2) * 46 + UP * -112 + f * (30 + 0 * i), W.unit(UP + f * 0.2), f, (43, 12, 130), DRAGON, PH, 446, 1130) for i in range(5)]
    # those are the eight people and they are holding him up
    PP = "those are the eight people and they are holding him up"
    for g in range(8):
        a = math.radians(-38 + 36.5 * g); i = int(np.argmin([abs(((math.degrees(math.atan2(p[2], p[0])) + 90) % 360) - ((math.degrees(a) + 90) % 360)) + (0 if 14 < k < 55 else 999) for k, p in enumerate(pts)])); top = pts[i]; c = P(top[0], FY + 10, top[2]) * 1.0; c[0] *= 1.02; c[2] *= 1.02
        if top[1] < FY + 330: continue
        f = P(-math.sin(a), 0, math.cos(a)); man(w, c, UP, f, FIELD if g % 2 else KNIGHTS, 1.2, ((0.9, 1.7), (0.9, 1.6)), 0.4, part=PP); hd(c + UP * 235, 34, W.unit(f + UP * 0.6), W.BLUE, DRAGON, PP); rod(c + f * 60 + UP * 120, P(c[0], top[1] - 116, c[2]) + f * 60, 17, W.BLUE, PP, 46, 0)
    # those are the knights, and that is the one who is a castle, and that is a bop
    PK = "those are the knights and they are bopping"
    def tubeman(c, f, C, k, part, up):
        man(w, c, UP, f, C, k, ((1.0, up), (0.2, 0.4)), 0.35, part=part); h = c + UP * 196 * k; ball(h, 30 * k, W.BLUE, part, 17, 10); [fill(w, h + (P(math.cos(b), 0, math.sin(b)) * 36 + UP * (12 + 26 * m)) * k, P(math.cos(b), 0, math.sin(b)), UP, (25 * k, 11, 23 * k), C if m == 0 else W.BLUE if i % 2 else KNIGHTS, part, 446, 1130) for m in range(2) for i in range(8) for b in [math.tau * i / 8]]
        a_ = c + f * 74 * k + UP * (120 + 60 * up) * k; d = W.unit(f * 0.35 + UP * (1 if up > 0.8 else 0.5)); [spin(a_ + d * 54 * k * m, [(0, 17 * k), (49 * k, 17 * k)], "and those are the tubes", lambda q_, b, i, m=m: W.BLUE if (i + m) % 3 == 0 else DRAGON, 16 * k, 9, ax=d) for m in range(4)]
    for (x, z, C, dx, up) in ((440, -650, KNIGHTS, -1, 1.4), (180, -770, FIELD, 1, 0.7), (-740, -260, FIELD, 1, 1.0), (760, -120, KNIGHTS, -1, 1.2)): tubeman(P(x, FY + 10, z), W.unit(P(dx, 0, -0.35)), C, 1.55, PK, up)
    PC = "that is the one who is a castle"; c = P(-60, FY + 10, -780); [fill(w, c + X * (i - 1.5) * 44 + UP * (30 + 46 * j_), -Z, UP, (41, 15, 43), W.BLUE if (i + j_) % 3 == 0 else FIELD, PC, 446, 1130) for i in range(4) for j_ in range(5) if not (j_ == 4 and i in (1, 2))]; [fill(w, c + X * (i - 1.5) * 44 + UP * 284, -Z, UP, (27, 22, 32), FIELD, PC, 446, 1130) for i in range(4)]; ball(c + UP * 214 - Z * 12, 30, W.BLUE, PC, 17, 10); [fill(w, c + UP * 220 + X * 11 * e - Z * 44, -Z, UP, (9, 11, 11), KNIGHTS, PC, 446, 1130) for e in (-1, 1)]; [rod(c + X * 20 * e + UP * 4, c + X * 20 * e - UP * 30, 18, W.BLUE, PC, 20) for e in (-1, 1)]; rod(c + X * 100 + UP * 140, c + X * 190 + UP * 330, 25, DRAGON, PC, 36, 3)
    # and that is the cloud and there is a drop
    PQ = "and that is the cloud and it is only a little one"
    for (x, y, R) in ((-150, 770, 100), (0, 810, 135), (150, 775, 105)): ball(P(x, y, 60), P(R, R * 0.62, R * 0.8), FIELD, PQ, 42, 12, lambda v: W.BLUE if v[1] > 0.3 else FIELD, None)
    for g in range(9): x = -170 + 42 * g; fill(w, P(x, 640 - 30 * ((g * 5) % 4), -60 + 30 * (g % 3)), Z, UP, (13, 13, 36), W.BLUE if g % 2 else FIELD, "and that is a drop", 446, 1130)

    floors.lay(w, "plait", FY - 6, "and that is the field and they have mown it", FIELD, KNIGHTS)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is his face and it is a fridge box", "that is the one who is a castle", "those are the knights and they are bopping", "those are the eight people and they are holding him up")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "dragon": eye([-60, 160, -1950], [0, 20, 0], 92),
    "face": eye([-420, -240, -1750], [-400, -400, -600], 46),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Dice", "membrane": "Kites", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Hops", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Daffodil", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Chestnut", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Meleagris", "Time", 4), ("Spirobranchus", "Space", 4), ("Lacewing", "Charge", 5), ("Panorpa", "Mass", 4), ("StagBeetle", "Mass", 4))]
HIVES = []
