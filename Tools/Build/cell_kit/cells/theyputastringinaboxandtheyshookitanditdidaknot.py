"""I only put them down for a minute.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyputastringinaboxandtheyshookitanditdidaknot"
SEED = 4236
NAME = "Nobody Tied It and It Was a Really Good One as Well"
DESCRIPTION = "You put them in your pocket and they were fine. And you took them out and they were like that. And there were two men and they thought, right. And so they got a box, and they got some string, and they put it in, and they shut the lid. And there was a machine that turned it over, ten times. And they opened the lid. And there was a knot. And so they did it again, and they did it three thousand four hundred times. And it did all sorts. And there was one that a sailor could not do. And there were a hundred and twenty different ones, and nobody was in there. And they found out how it does it. And the end of it wags. And it goes over the next bit, and it goes under the next bit, and it is only looking for the way out. And it is plaiting itself, like a girl who is waiting for a bus. And if it is a short bit it does not know how. And if it is a long bit it cannot help it. And so there is your Christmas lights. And there is the hose, and it was in the shed all by itself, all winter. And your insides have got it as well, it is very long in there, and somebody has to come round and undo it all day. And they won a prize. And it was on a ribbon. And the ribbon had a knot in it."
SUBJECT = "Spontaneous knotting of an agitated string 2007, tumbling box, Ig Nobel, tangled headphones"
ORIGIN = {
    "maker": "two men and a box that turns over",
    "today": "I only put them down for a minute",
    "needs": "somebody with long nails",
}
WIRE, BOX, MEN = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the knot and nobody tied it, it goes over and it goes under, and the core is what it was looking for
    FY = -800; PK = "that is the knot and nobody tied it"; pts = []
    for g in range(97): t = math.tau * g / 96 * 0.965 + 0.35; r = 712 + 148 * math.cos(3 * t); pts.append(P(math.cos(2 * t) * r, math.sin(2 * t) * r + 60, 168 * math.sin(3 * t) - 40))
    PTS = [p for p in pts]; tube(w, PTS, [62] * 97, WIRE, PK, 11, 52, lambda t, k: W.BLUE if round(t * 97) % 8 == 0 else BOX if round(t * 97) % 8 == 4 else WIRE, th=13)
    # those are the ends, there is one for each ear, and that is the pin
    PE = "and those are the ends and they are for your ears"
    for (p0, d, x) in ((pts[0], W.unit(pts[0] - pts[1]), -1), (pts[-1], W.unit(pts[-1] - pts[-2]), 1)):
        q = p0 + d * 80; q = q * min(1, 1000 / np.linalg.norm(q)); ball(q, P(92, 92, 92), MEN, PE, 33, 13, lambda v: W.BLUE if v[2] < -0.72 else MEN, None)
    # that is the box and it turns over, and those are the two men
    PB = "that is the box and it is going round"; c = P(0, -575, -640); ax = W.unit(P(1, 0, 0)); u_ = W.unit(P(0, 1, -0.55)); v_ = np.cross(ax, u_)
    for (n_, a_, b_) in ((u_, ax, v_), (-u_, ax, v_), (v_, ax, u_), (-v_, ax, u_), (ax, u_, v_), (-ax, u_, v_)):
        for i in range(4):
            for j_ in range(4): fill(w, c + n_ * 112 + a_ * (i - 1.5) * 54 + b_ * (j_ - 1.5) * 54, n_, a_, (50, 13, 50), W.BLUE if i in (1, 2) and j_ in (1, 2) else BOX, PB, 446, 1130)
    for e in (-1, 1): rod(c + ax * e * 122, c + ax * e * 230, 30, W.BLUE, PB, 34); rod(P(e * 222, FY + 10, -640), P(e * 222, -540, -640), 32, BOX, PB, 46, 3)
    [fill(w, c + ax * 246 + (UP * math.cos(b) + Z * math.sin(b)) * 58, ax, -UP * math.sin(b) + Z * math.cos(b), (20, 18, 36), MEN, "and that is the handle", 446, 1130) for g in range(9) for b in [math.tau * g / 9]]
    PM = "those are the two men and they thought right"
    for (x, z, dx, C) in ((390, -640, -0.7, MEN), (-400, -650, 0.7, MEN)): c = P(x, FY + 10, z); f = W.unit(P(dx, 0, -0.7)); man(w, c, UP, f, C, 1.8, ((0.9, 0.3), (0.6, 0.9)), 0.1, part=PM); hd(c + UP * 353, 50, f, W.BLUE, BOX, PM); s_ = np.cross(UP, f); [fill(w, c + f * 60 + UP * (150 + 40 * m), f, UP, (52, 11, 37), W.BLUE, PM, 446, 1130) for m in range(3)]
    # and those are all the other knots and they are on the wall, and there are a hundred and twenty
    PW = "and those are all the others and they all did it themselves"
    for g in range(13):
        a = math.radians(-18 + 216 * g / 12); c = P(math.cos(a) * 850, FY + 220 + 60 * (g % 2), math.sin(a) * 850); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-math.sin(a), 0, math.cos(a)); q_ = 3 + g % 3; loop = [c + (s_ * math.cos(2 * t) + UP * math.sin(2 * t)) * (88 + 34 * math.cos(q_ * t)) + o * 30 * math.sin(q_ * t) for t in np.linspace(0, math.tau * 0.96, 26)]; tube(w, loop, [15] * 26, (WIRE, MEN, BOX)[g % 3], PW, 6, 34, lambda t, k, g=g: W.BLUE if k % 6 == 0 else (WIRE, MEN, BOX)[g % 3], th=10); rod(c - UP * 130, P(c[0], FY + 10, c[2]), 20, BOX, PW, 40)
    PS = "that is the sailor and he can not do that one"; c = P(690, FY + 10, -300); f = W.unit(P(-0.5, 0, -1)); man(w, c, UP, f, WIRE, 1.6, ((0.4, 1.8), (0.1, 0.4)), 0.0, part=PS); hd(c + UP * 314, 45, f, W.BLUE, MEN, PS); spin(c + UP * 346, [(0, 48), (30, 50), (32, 10)], PS, lambda m, a, i: W.BLUE if m == 0 else BOX, 26, 11)

    floors.lay(w, "plait", FY - 6, "and that is the floor and there is a plug somewhere", MEN, BOX)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the box and it is going round", "those are the two men and they thought right", "that is the sailor and he can not do that one")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "knot": eye([-60, 100, -1950], [0, 20, 0], 92),
    "box": eye([0, -380, -1850], [0, -580, -660], 48),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Fiddles", "cytoplasm": ("Cog", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Papyrus", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "TableCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Crayfish", "Mass", 4), ("Anhinga", "Space", 4), ("Pipa", "Time", 4), ("Carassius", "Charge", 4), ("Seal", "Mass", 2))]
HIVES = []
