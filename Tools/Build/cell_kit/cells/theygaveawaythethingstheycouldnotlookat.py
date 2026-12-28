"""This one is an axe. It says what he did to the furniture.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theygaveawaythethingstheycouldnotlookat"
SEED = 4211
NAME = "And They All Went Home and They Rang Somebody Up"
DESCRIPTION = "It is a museum and all the things in it are only ordinary, and each one is in a glass box with a light on it, and there is a card. And there were two people and they loved each other and then they did not, and they had to share the things out, and there was a wind-up rabbit. And they said, who is having the rabbit? And neither of them wanted it, and neither of them wanted it thrown away. And so they made a museum. And other people sent things. And there was an axe, and a lady had used it on her girlfriend's furniture, one bit every day, and by the end of it she felt better. And there was a garden gnome, and it had been thrown at a car. And there was a toaster and the card said, how are you going to toast anything now? And there was one shoe. And there was a parachute. And there was a jar of pickled onions with a face on. And it is very quiet in there. And people hold hands in the first room, and in the third room they hold on tighter. And there is a book at the end and you can write in it, and somebody put, I nearly sent you mine. And the rabbit is still by the door. And you can still wind it up. And it goes along a little way, and it stops, and it waits."
SUBJECT = "Museum of Broken Relationships, Zagreb, ex-axe, wind-up bunny, divorce day garden gnome"
ORIGIN = {
    "maker": "the bit in the middle that nobody could share",
    "today": "whirr, hop, hop, stop",
    "needs": "yours, if you want to send it",
}
HIS, HERS, CASE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, hd = on(w, "ball", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the heart, it has come in two, that half is his and that half is hers, the core is the bit nobody could share
    FY = -800; PH = "that is the heart and it has come in two"
    def heart(t): return (16 * math.sin(t) ** 3 / 17.0, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17.0)
    for (e, C) in ((-1, HIS), (1, HERS)):
        tl = -e * 0.13; off = P(e * 95, 30 - 20 * e, 0); ca, sa = math.cos(tl), math.sin(tl); pts = []
        for g in range(29): t = 0.10 + (math.pi - 0.2) * g / 28; x, y = heart(t); x, y = e * x * 900, y * 800 + 90; pts.append(P(x * ca - y * sa, x * sa + y * ca, 0) + off)
        for g in range(28):
            a_, b_ = pts[g], pts[g + 1]; n = max(1, int(round(np.linalg.norm(b_ - a_) / 74)))
            for m in range(n):
                q = a_ + (b_ - a_) * (m + 0.5) / n; d = W.unit(b_ - a_); o = W.unit(np.cross(d, Z)); L = np.linalg.norm(b_ - a_) / n * 0.93
                if not 505 < np.linalg.norm(q) < 1075: continue
                for (dz, dr) in ((-1, 0), (1, 0), (0, 1), (0, -1)): fill(w, q + Z * dz * 76 + o * dr * 58, Z if dz else o, d, (104 if dz else 138, 18, L), W.BLUE if (g + m + dz) % 9 == 0 else C, PH, 446, 1130)
        for g in range(9): y = 560 - 118 * g; zz = 60 * (1 if g % 2 else -1); q = P(e * 58 + zz * 0.8, y, 0) + off * 0.4; fill(w, q, W.unit(P(1, 0.5 * (1 if g % 2 else -1), 0)), Z, (118, 22, 150), W.BLUE if g % 3 == 0 else C, "and that is the crack and it goes all the way down", 446, 1130) if 505 < np.linalg.norm(q) < 1060 else None
    # those are the cases, there is a light on each, that is the axe, that is the gnome, that is the one shoe and that is the toaster
    PC = "those are the cases and there is a card on each one"
    for i in range(12):
        a = math.radians(-50 + 280 * i / 11); b0 = P(math.cos(a), 0, math.sin(a)); s_ = P(-math.sin(a), 0, math.cos(a)); c = b0 * 750 + UP * FY; fill(w, c + UP * 52, b0, UP, (96, 80, 96), CASE, PC, 446, 1130); [fill(w, c + s_ * e * 60 + b0 * e2 * 50 + UP * 184, b0, UP, (12, 12, 160), CASE, PC, 446, 1130) for e in (-1, 1) for e2 in (-1, 1)]; fill(w, c + UP * 270, UP, s_, (112, 14, 132), W.BLUE, PC, 446, 1130); fill(w, c + UP * 60 + b0 * 48, b0, s_, (34, 12, 56), W.BLUE, PC, 446, 1130); h = c + UP * 112; C = HIS if i % 2 else HERS; j = i % 6
        if j == 0: [fill(w, h + UP * (10 + 46 * g) + s_ * 6 * g, b0, W.unit(UP + s_ * 0.12), (14, 14, 42), W.BLUE, PC, 446, 1130) for g in range(3)]; fill(w, h + UP * 116 + s_ * 38, b0, UP, (56, 16, 54), C, PC, 446, 1130)
        elif j == 1: ball(h + UP * 34, P(30, 34, 28), C, PC, 19, 12, None, None); ball(h + UP * 82, P(25, 25, 25), W.BLUE, PC, 16, 11, None, None); [fill(w, h + UP * (112 + 20 * g), b0, UP, (38 - 13 * g, 30 - 9 * g, 19), HERS if C is HIS else HIS, PC, 446, 1130) for g in range(3)]
        elif j == 2: [fill(w, h + s_ * (24 * g - 36) + UP * (14 + 9 * g), W.unit(UP - s_ * 0.35), s_, (40, 13, 25), C, PC, 446, 1130) for g in range(4)]; fill(w, h + s_ * 44 + UP * 22, s_, UP, (13, 13, 52), C, PC, 446, 1130)
        elif j == 3: fill(w, h + UP * 40, b0, UP, (92, 50, 68), C, PC, 446, 1130); [fill(w, h + UP * 86 + b0 * e * 12, b0, UP, (56, 13, 28), W.BLUE, PC, 446, 1130) for e in (-1, 1)]
        elif j == 4: [fill(w, h + UP * (14 + 25 * g), b0, UP, (62 - 5 * abs(g - 1), 54, 22), W.BLUE if g == 1 else C, PC, 446, 1130) for g in range(4)]
        else: [fill(w, h + UP * 78 + (s_ * math.cos(b) + UP * math.sin(b)) * 44, s_ * math.cos(b) + UP * math.sin(b), s_ * -math.sin(b) + UP * math.cos(b), (40, 12, 25), C if g % 2 else W.BLUE, PC, 446, 1130) for g in range(6) for b in [math.pi * (g + 0.5) / 6]]; [fill(w, h + UP * 40 + s_ * e * 18, b0, W.unit(UP + s_ * e * 0.5), (11, 11, 66), W.BLUE, PC, 446, 1130) for e in (-1, 1)]
    # that is the rabbit, you can still wind it up, and those are two people and they are holding on tighter
    PR = "that is the rabbit and you can still wind it up"; c = P(-40, FY + 8, -800); f = W.unit(P(0.7, 0, -0.7)); s_ = np.cross(UP, f); ball(c + UP * 74, P(74, 78, 74), W.BLUE, PR, 31, 14, (lambda v: HERS if v[1] < 0.4 else W.BLUE), None); h = c + UP * 186 + f * 22; ball(h, P(52, 50, 52), HERS, PR, 25, 13, None, None); [fill(w, h + UP * (74 + 50 * g) + s_ * e * (22 + 5 * g) - f * 8 * g, f, W.unit(UP + s_ * e * 0.12), (30 - 7 * g, 13, 47), W.BLUE if g == 1 else HERS, PR, 446, 1130) for e in (-1, 1) for g in range(3)]; [fill(w, h + f * 54 + s_ * e * 19 + UP * 10, f, UP, (13, 12, 15), W.BLUE, PR, 446, 1130) for e in (-1, 1)]; [fill(w, c + f * 40 + s_ * e * 46 + UP * 12, UP, f, (36, 20, 84), HERS, PR, 446, 1130) for e in (-1, 1)]; fill(w, c + UP * 88 - f * 98, s_, f, (16, 15, 46), CASE, PR, 446, 1130); [fill(w, c + UP * (88 + 34 * e) - f * 140, s_, UP, (46, 14, 50), CASE, PR, 446, 1130) for e in (-1, 1)]
    PP = "and those are the two people and they are holding on tighter"
    for (e, C) in ((-1, HIS), (1, HERS)): c = P(380 + e * 52, FY + 10, -690); f = P(-0.3, 0, -0.95); man(w, c, UP, W.unit(f), C, 1.6, ((0.1, 0.3), (0.1, 0.3)), 0.0, part=PP); hd(c + UP * 313 + X * -e * 8, 45, W.unit(f), W.BLUE, HERS if C is HIS else HIS, PP, e > 0)

    floors.lay(w, "planks", FY - 6, "that is the floor and it is very quiet", CASE, HIS)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the rabbit and you can still wind it up", "and those are the two people and they are holding on tighter")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "heart": eye([-60, 160, -1950], [0, 20, 0], 92),
    "rabbit": eye([60, -380, -1980], [80, -640, -760], 42),
    "side": eye([1250, 500, -1450], [0, -40, 0], 80),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Chandeliers", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cabbage", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmecobius", "Time", 4), ("Lacewing", "Space", 3), ("Midge", "Charge", 5), ("Colinus", "Mass", 4), ("Ailurus", "Time", 4))]
HIVES = []
