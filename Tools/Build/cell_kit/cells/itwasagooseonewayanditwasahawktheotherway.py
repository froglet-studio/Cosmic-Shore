"""Get down! Oh. It is all right. It is only a goose.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "itwasagooseonewayanditwasahawktheotherway"
SEED = 4322
NAME = "They Only Had the One Bit of Cardboard"
DESCRIPTION = "And there were some chicks in a pen and they had never seen anything. And there were two men and they had a bit of cardboard, and they had cut it out with scissors. And it had wings, and it had a long bit at one end and a short bit at the other end. And they hung it on a wire, right over the top, and one of them got up the ladder and pulled. And it went over with the long bit first, and it was a goose. And the chicks looked up and they went on with their dinner. And then he pulled it back again! And now the short bit was first and it had a long tail. And it was a hawk. And it was the same cardboard! And they all screamed and they lay down flat, and one of them got in the water dish. And then he pulled it back and it was a goose, and they all got up and they looked a bit silly. And it went goose, hawk, goose, hawk, until it was time for tea. And another man did it afterwards and he said that he could not make it work. But I have seen it. And I lay down."
SUBJECT = "Lorenz and Tinbergen 1937 hawk goose silhouette, cardboard shape pulled on a wire over young birds"
ORIGIN = {
    "maker": "two men who had only got one bit of cardboard",
    "today": "scissors",
    "needs": "some chicks who had never seen anything",
}
CARDB, CHICK, PEN = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, rod, rows, hd, spin = on(w, "ball", "rod", "rows", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the bit of cardboard and it is a goose and it is a hawk, and the core is the sun and it is in the way
    FY = -800; PC = "that is the bit of cardboard and it has got wings"; v_ = W.unit(P(0, 0.86, 0.5)); n_ = W.unit(np.cross(X, v_)); o_ = P(0, 640, 60)
    def card(x, y): fill(w, o_ + X * x + v_ * y, n_, X, (66, 26, 68), W.BLUE if (round(x / 72) * 2 + round(y / 70)) % 9 == 0 else CARDB, PC, 446, 1130) if 470 < np.linalg.norm(o_ + X * x + v_ * y) < 1100 else None
    for m in range(-9, 6):
        if m < -2: [card(m * 72, 0)] if m > -9 else [card(m * 72, 0), card(m * 72, 70), card(m * 72 - 60, 20)]
        elif m < 3: [card(m * 72, j_ * 70) for j_ in range(-5, 6) if abs(j_) * 0.42 + abs(m) * 0.6 < 2.9]
        else: [card(m * 72, j_ * 70) for j_ in ((-1, 0, 1) if m > 3 else (0,))]
    for e in (-1, 1): [fill(w, o_ + X * (40 + 34 * m) + v_ * e * (300 + 66 * m), n_, X, (60, 24, 170 - 34 * m), CARDB if m % 2 else W.BLUE, "and those are the wings and they are the same both ways", 446, 1130) for m in range(4) if np.linalg.norm(o_ + v_ * e * (300 + 66 * m)) < 1090]
    PW = "that is the wire and it goes over the top"; [fill(w, P(x, 800 + 0.0001 * x * x, -90), Z, X, (12, 12, 78), PEN, PW, 446, 1130) for x in range(-740, 760, 84)]
    for e in (-1, 1): rod(P(e * 800, -760, 0), P(e * 760, 790, -60), 56, PEN, "and those are the posts", 70, 6)
    # those are the chicks and it is a goose now, and those have seen it when it was a hawk
    def chick(c, f, k, flat, Q):
        rows(c + UP * (34 if flat else 62) * k, P(66, 34 if flat else 58, 62) * k, 30, 12, Q, lambda q, r, i: W.BLUE if (r + i) % 6 == 0 else CHICK); h = c + UP * (40 if flat else 130) * k + f * (84 if flat else 26) * k; ball(h, P(38, 34, 38) * k, CHICK, Q, 23, 12, None, None); fill(w, h + f * 54 * k, UP, f, (20, 16, 28), PEN, Q, 446, 1130); s_ = np.cross(UP, f); [fill(w, c + UP * (34 if flat else 66) * k + s_ * e * (96 if flat else 74) * k, W.unit(UP + s_ * e) if not flat else UP, W.unit(s_ * e - f * 0.5), (44, 11, 60), CHICK, Q, 446, 1130) for e in (-1, 1)]
    PG = "those ones think that it is a goose and they are having their dinner"; PH = "and those ones think that it is a hawk"
    for g, (x, z) in enumerate(((-560, -470), (-390, -640), (-420, -300), (-640, -190), (-250, -470))): chick(P(x, FY + 14, z), W.unit(P(math.cos(g * 2.3), 0, -abs(math.sin(g * 2.3)))), 1.25, False, PG)
    for g, (x, z) in enumerate(((330, -640), (560, -470), (420, -330), (660, -200), (230, -440))): chick(P(x, FY + 14, z), W.unit(P(math.cos(g * 1.9), 0, -abs(math.sin(g * 1.9)))), 1.25, True, PH)
    PD = "and that one has got in the water dish"; c = P(30, FY + 14, -760); spin(c, [(0, 84), (44, 128)], PD, lambda m, a, i: W.BLUE if i % 4 == 0 else PEN, 42, 13); chick(c + UP * 40, W.unit(P(0.4, 0, -0.9)), 1.15, False, PD)
    # that is the one on the ladder and that is the one who says goose, hawk, goose
    PL = "that is the ladder and that is the one who pulls it"; c = P(740, -760, 330); [rod(c + X * e * 60 + UP * 10, c + X * e * 50 + UP * 900 - Z * -40, 22, PEN, PL, 70) for e in (-1, 1)]; [rod(c + X * -50 + UP * (90 * m + 60), c + X * 50 + UP * (90 * m + 60), 17, W.BLUE, PL, 50) for m in range(9)]
    c = P(700, 60, 330); f = W.unit(P(-0.8, 0, -0.6)); man(w, c, UP, f, CARDB, 1.6, ((1.0, 1.3), (0.6, 1.2)), 0.0, part=PL); hd(c + UP * 314, 47, f, W.BLUE, CHICK, PL)
    PO = "those are the grown up hens and they have seen it before"
    for g in range(8): a = math.radians(14 + 22 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * 790 + UP * (FY + 14); rows(c + UP * 80, P(84, 80, 84), 38, 12, PO, lambda q, r, i, g=g: W.BLUE if (r + i) % 5 == 0 else (CARDB, PEN)[g % 2]); h = c + UP * 190 - o * 40; ball(h, P(40, 42, 40), (CARDB, PEN)[g % 2], PO, 25, 12, None, None); fill(w, h - o * 58, UP, -o, (22, 18, 30), CHICK, PO, 446, 1130); fill(w, h + UP * 54, P(-o[2], 0, o[0]), UP, (52, 14, 30), CHICK, PO, 446, 1130)

    floors.lay(w, "plait", FY - 6, "and that is the straw", CHICK, CARDB)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that one has got in the water dish", "those ones think that it is a goose and they are having their dinner", "and those ones think that it is a hawk", "that is the ladder and that is the one who pulls it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "card": eye([-60, 160, -1950], [0, 100, 0], 98),
    "dish": eye([0, -330, -1850], [0, -620, -700], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Campfires", "membrane": "Fishbones", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Fig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owlfly", "Charge", 4), ("Spoonwing", "Mass", 4), ("Merops", "Space", 4), ("Archaeopteryx", "Charge", 4), ("Sagittarius", "Time", 4))]
HIVES = []
