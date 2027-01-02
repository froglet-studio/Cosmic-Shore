"""Shut the lid, she is working. Now. How hot is she?
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "sheateacarrotandtheymeasuredthepuddle"
SEED = 4314
NAME = "She Was in There for Ten Hours and She Had a Nap"
DESCRIPTION = "And they wanted to know if you are a fire. And so they got a guinea pig, because she was the right size. And they made a bucket, and inside it there was another bucket, and inside that there was a basket. And they put ice in, all the way round, and they put ice round that so that the room could not help. And they put her in the basket with a carrot. And they put the lid on, and that had ice on it as well. And there was a tap at the bottom. And they sat down and they waited. And there was a drip. And then there was another one. And that was her! She was melting it, and she was not even trying. And it was ten hours. And they weighed the puddle and it was thirteen ounces. And then they did it with a bit of coal, and it was the same sort of puddle. And so he stood up and he said, breathing is burning, only slowly and with no smoke. And they got her out and she was as warm as a bun. And she had eaten the carrot and she had started on the basket."
SUBJECT = "Lavoisier and Laplace 1783 ice calorimeter, a guinea pig melts thirteen ounces of ice in ten hours, respiration is combustion"
ORIGIN = {
    "maker": "a man with a wig and a man with a sum",
    "today": "a hot potato in a cold sink",
    "needs": "a guinea pig who does not mind",
}
ICE, PIG, TIN = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, rod, rows, hd, spin = on(w, "ball", "rod", "rows", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # you are looking down into the bucket, and that is the ice, and the core is her and she is warm
    FY = -800; PI = "that is the ice and it goes all the way round her"
    for ri, r in enumerate((620, 716, 806)):
        k = round(math.tau * r / 104)
        for i in range(k):
            a = math.tau * (i + 0.5 * (ri % 2)) / k; j1, j2 = math.sin(i * 7.3 + ri) * 0.4, math.cos(i * 4.1 + ri * 2) * 0.4
            q = P(math.cos(a) * r, math.sin(a) * r, 60 + 34 * math.sin(i * 2.9 + ri))
            if q[1] < -640: continue
            fill(w, q, W.unit(P(j1, j2, -1)), W.unit(P(-math.sin(a) + j2, math.cos(a), 0)), (82, 62, 86), W.BLUE if (i + ri) % 6 == 0 else ICE, PI, 446, 1130)
    PT_ = "that is the bucket and it is a bucket in a bucket"
    for r, z, C in ((890, 20, TIN), (536, 10, TIN)):
        k = round(math.tau * r / 76); [fill(w, P(math.cos(a) * r, math.sin(a) * r, z), P(0, 0, -1), P(-math.sin(a), math.cos(a), 0), (44, 40, 69), W.BLUE if i % 8 == 0 else C, PT_, 446, 1130) for i in range(k) for a in [math.tau * i / k] if math.sin(a) * r > -650]
    # that is her, that is her head and she has got the carrot, and those are her feet
    PG = "that is her and she is not even trying"; c = P(0, 610, -260); rows(c, P(250, 196, 170), 50, 13, PG, lambda q, r, i: W.BLUE if abs(q[0]) < 0.22 else PIG)
    for e in (-1, 1):
        ball(c + P(e * 104, 44, -150), P(40, 40, 34), TIN, "and those are her eyes", 19, 12, None, None); fill(w, c + P(e * 104, 54, -196), P(0, 0, -1), UP, (22, 12, 22), W.BLUE, "and those are her eyes", 446, 1130)
        [fill(w, c + P(e * (206 + 34 * m), 150 + 10 * m, -40), W.unit(P(e * 0.3, 0.2, -1)), W.unit(P(e, 0.6 - m, 0)), (104, 18, 84), ICE, "and those are her ears", 446, 1130) for m in range(3)]
        for y, z in ((250, -330), (-330, -330)): [fill(w, P(e * (430 + 40 * m), y, z + 60), P(0, 0, -1), W.unit(P(e, -0.2, 0)), (60, 34, 37), PIG if m < 2 else W.BLUE, "and those are her feet and they are pink", 446, 1130) for m in range(3)]
        [fill(w, c + P(e * (150 + 66 * m), -50 - 26 * n + 8 * m, -176), P(0, 0, -1), W.unit(P(e, 0.2 - 0.3 * n, 0)), (13, 12, 62), W.BLUE, "and those are her whiskers", 446, 1130) for m in range(3) for n in range(2)]
    fill(w, c + P(0, -16, -186), P(0, 0, -1), UP, (62, 18, 40), TIN, PG, 446, 1130); PC = "and that is her carrot"; q = c + P(30, -126, -230); [fill(w, q + P(56 * m, -20 * m, 0), P(0, 0, -1), W.unit(P(1, -0.36, 0)), (62 - 11 * m, 40, 55), TIN, PC, 446, 1130) for m in range(4)]; [fill(w, q + P(-60, 30 * n, 0), P(0, 0, -1), W.unit(P(-1, 0.5 * n, 0)), (16, 14, 62), ICE, PC, 446, 1130) for n in (-1, 0, 1)]
    # that is the tap and that is the drip, and that is the puddle and that is her as well
    PD = "that is the tap and it is going drip"; c = P(0, -560, -330); rod(c + UP * 40, c - UP * 70, 49, TIN, PD, 50); rod(c + P(-70, 60, -20), c + P(70, 60, -20), 27, TIN, PD, 44); [ball(c - UP * (120 + 62 * m), P(17, 24, 17), ICE, "and that is her", 14, 12, None, None) for m in range(2)]
    # that is him with the wig and that is him with the sum
    PW = "that is the one with the wig"; c = P(-230, FY + 14, -770); f = W.unit(P(0.7, 0, -0.6)); s_ = np.cross(UP, f); man(w, c, UP, f, TIN, 1.9, ((1.0, 0.6), (0.2, 0.2)), 0.0, part=PW); hd(c + UP * 372, 54, f, W.BLUE, W.BLUE, PW); [ball(c + UP * (356 - 34 * m) + s_ * e * 72 - f * 10, P(22, 19, 22), W.BLUE, "and that is the wig", 15, 12, None, None) for e in (-1, 1) for m in range(3)]
    PS = "that is the one with the sum"; c = P(230, FY + 14, -770); f = W.unit(P(-0.6, 0, -0.7)); s_ = np.cross(UP, f); man(w, c, UP, f, PIG, 1.85, ((0.9, 0.9), (0.7, 0.7)), 0.0, part=PS); hd(c + UP * 363, 53, f, W.BLUE, ICE, PS); q = c + UP * 230 + f * 140; [fill(w, q + s_ * i * 46 + UP * j_ * 40, -f, UP, (43, 14, 37), W.BLUE if (i + j_) % 2 else ICE, "and it says thirteen ounces", 446, 1130) for i in (-0.5, 0.5) for j_ in (-1, 0, 1)]
    PO = "those are the buckets for the coal and for the next one"
    for g in range(7): a = math.radians(-14 + 34 * g); c = P(math.cos(a) * 800, FY + 14, math.sin(a) * 800); spin(c, [(0, 62), (130, 90)], PO, lambda m, a, i, g=g: W.BLUE if i % 6 == 0 else (PIG, TIN, ICE)[g % 3], 40, 12); [fill(w, c + P(math.sin(g + m * 2) * 34, 140, math.cos(g + m * 2) * 34), UP, X, (52, 42, 50), ICE if g % 2 else PIG, PO, 446, 1130) for m in range(3)]

    floors.lay(w, "floes", FY - 6, "and that is the puddle and they weighed it", PIG, TIN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are her eyes", "and that is her carrot", "and that is her", "and it says thirteen ounces", "and that is the wig", "that is the one with the wig", "that is the one with the sum", "that is her and she is not even trying")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bucket": eye([-60, 160, -1950], [0, 60, 0], 98),
    "sum": eye([0, -330, -1850], [0, -540, -760], 54),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Icicles", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "WindPine", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "DragonTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mammuthus", "Mass", 2), ("Matamata", "Space", 4), ("Shoebill", "Charge", 4), ("Bison", "Charge", 2), ("Waxwing", "Space", 3))]
HIVES = []
