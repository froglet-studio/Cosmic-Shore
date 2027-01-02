"""Turn it down. Slower. That is the one she likes.
"""
import math

import numpy as np

from figures import fill, on, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyplayedslowsongstothecowsandtherewasmoremilk"
SEED = 4357
NAME = "They Did Not Like the Fast Ones and They Went and Stood"
DESCRIPTION = "And there were a thousand cows and nine weeks. And two men from the college came with a box and they put it in the shed. And they played them a slow song, and it was the one about everybody hurting. And the cows all put their heads down. And they gave more! It was only a cup, it was a pint and a bit, but that is every cow and every day. And then they played them a fast one with a lot of drums. And they did not give any more at all, and some of them stood on the bucket. And it has to be slow. It has to be slower than your heart. And they like the one about the bridge, and they like the one by the man who could not hear. And they like a lady singing by herself. And they do not like it when the farmer sings, and he was a bit hurt. And there is an old song that people had, just for milking, and it goes at the speed that your hands go. And so they did know. And now there is a farm where they have got a harp. And I sang to the fridge."
SUBJECT = "Cows give more milk to slow music, Leicester 2001, a thousand Friesians and nine weeks of songs in the milking shed"
ORIGIN = {
    "maker": "two men from the college with a box",
    "today": "a song about everybody hurting",
    "needs": "a thousand ladies who do not like drums",
}
HORN, COWC, SHED = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, rod, disc, rows, spin = on(w, "ball", "rod", "disc", "rows", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the horn and the song comes out of it, and the core is the song
    FY = -800; PH = "that is the horn and it is a slow one"; PN = "and that is the song coming out"
    for k in range(6):
        r = 500 + 72 * k; n = 40 + 4 * k
        for i in range(n):
            a = math.tau * (i + 0.5) / n; lobe = 1 + 0.07 * k / 5 * abs(math.sin(4.5 * a)); q = P(math.cos(a) * r * lobe, math.sin(a) * r * lobe, 200 - 62 * k)
            if q[1] < -690 or np.linalg.norm(q) > 1085: continue
            petal = int((a / math.tau * 9) % 9) % 2; fill(w, q, W.unit(P(-math.cos(a) * 0.6, -math.sin(a) * 0.6, -0.8)), W.unit(P(math.cos(a) * 0.75, math.sin(a) * 0.75, -0.62)), (math.tau * r * lobe / n * 0.93, 18, 86), W.BLUE if k == 5 or i % (n // 9) == 0 else HORN if petal else SHED, PH, 446, 1130)
    for g in range(5): a = math.radians(-50 - 20 * g); x = -430 + 215 * g; y = -330 - 60 * (g % 2); q = P(x, y - 60, -560); ball(q, P(40, 30, 30), W.BLUE, PN, 21, 12, None, None); rod(q + P(34, 10, 0), q + P(34, 170, 0), 13, HORN, PN, 40); fill(w, q + P(66, 150, 0), P(0, 0, -1), W.unit(P(1, -0.6, 0)), (30, 12, 66), HORN, PN, 446, 1130)
    # those are the cows and they have all put their heads down, and that one has stood on the bucket
    def cow(c, f, k, C, D, Q, down=True):
        f = W.unit(f); s_ = np.cross(UP, f); b = c + UP * 176 * k; rows(b, P(78, 142, 82) * k, 37, 13, Q, lambda q, r, i: D if (r * 3 + i * 5) % 8 < 2 else W.BLUE if q[1] > 0.8 else C, lambda q: True, f, s_); [rod(c + (f * u * 92 + s_ * v * 42) * k, c + (f * u * 92 + s_ * v * 42 + UP * 98) * k, 23 * k, C, Q, 40) for u in (-1, 1) for v in (-1, 1)]; h = b + (f * 186 + UP * (-20 if down else 90)) * k; ball(h, P(48, 56, 48) * k, C, Q, 27, 12, None, None); ball(h + (f * 44 - UP * 34) * k, P(34, 30, 34) * k, W.BLUE, Q, 20, 11, None, None); [fill(w, h + (s_ * e * 74 + UP * 26) * k, UP, s_ * e, (30, 12, 50), C, Q, 446, 1130) for e in (-1, 1)]
    PC = "that is the one who likes it best"; cow(P(-240, FY + 14, -700), P(0.95, 0, -0.3), 1.35, COWC, HORN, PC); PB = "and that one has stood on the bucket because of the drums"; cow(P(330, FY + 100, -640), P(-0.9, 0, -0.4), 1.25, COWC, SHED, PB, False); spin(P(210, FY + 14, -730), [(0, 60), (84, 82)], PB, lambda m, a, i: W.BLUE if i % 3 == 0 else SHED, 38, 13)
    PM = "and that is the milk and it is a pint and a bit more"; c = P(30, FY + 14, -780); spin(c, [(0, 76), (110, 98)], PM, lambda m, a, i: W.BLUE if i % 4 == 0 else HORN, 40, 13); disc(c + UP * 92, UP, 80, W.BLUE, PM, 36, 12)
    PO = "those are the other nine hundred and ninety eight"
    for g in range(8): a = math.radians(6 + 24 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); cow(o * 800 + UP * (FY + 14), W.unit(-o + s_ * 0.5 * (1 if g % 2 else -1)), 0.95, (COWC, SHED)[g % 2], (SHED, HORN)[g % 2], PO)

    floors.lay(w, "planks", FY - 6, "and that is the shed", COWC, HORN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the milk and it is a pint and a bit more", "and that is the song coming out", "that is the one who likes it best", "and that one has stood on the bucket because of the drums")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "horn": eye([-60, 160, -1950], [0, 80, 0], 98),
    "bucket": eye([0, -330, -1850], [20, -580, -690], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Gaslights", "cytoplasm": ("Note", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Daffodil", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Grasshopper", "Time", 3), ("Parasaurolophus", "Mass", 2), ("Velociraptor", "Charge", 2), ("Cicada", "Time", 4), ("Lyrebird", "Mass", 4))]
HIVES = []
