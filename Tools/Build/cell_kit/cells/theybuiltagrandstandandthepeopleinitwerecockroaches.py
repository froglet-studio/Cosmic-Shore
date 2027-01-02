"""Turn the light on. Now. Look at them go!
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theybuiltagrandstandandthepeopleinitwerecockroaches"
SEED = 4327
NAME = "They Went Quicker Because Their Friends Were There"
DESCRIPTION = "And there was a professor and he had seen that people on bicycles go quicker when there is somebody looking. And he thought, is that because they are people. And so he got some cockroaches. And he made a race track and it was a tube, and there was a lamp at one end and a dark box at the other end, and they do not like a lamp. And he said go. And he had a stop watch. And then he made a grandstand! He made it out of little clear boxes, all the way up both sides, and he put a cockroach in every box. And they had got a very good view. And he did the race again. And she ran past all of them, and she was quicker. She was seconds quicker. And nobody had cheered, they had only sat there with their feelers up. And then he made a hard one with a corner in it. And they watched her, and she went the wrong way, and she got into a muddle. And that is just what I am like at the piano. And they went home in a tin. And they were all talking about it."
SUBJECT = "Robert Zajonc 1969 social facilitation, cockroaches run a straight tube faster past an audience of cockroaches in clear boxes"
ORIGIN = {
    "maker": "a professor who had watched some bicycles",
    "today": "a lamp and a stop watch",
    "needs": "somebody quick with a lot of legs",
}
ROACH, SEAT, LAMP = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    disc, hd, spin = on(w, "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the grandstand and everybody in it is a cockroach, and the core is what they are looking at
    FY = -800; PG = "that is the grandstand and it goes all the way up"; PR = "those are the people and they are cockroaches"
    def roach(c, n, f, k, C, Q):
        n, f = W.unit(n), W.unit(f); s_ = np.cross(n, f); [fill(w, c + f * (38 - 38 * m) * k, n, f, ((46, 60, 48)[m] * k, 22 * k, 35 * k), W.BLUE if m == 0 else C, Q, 446, 1130) for m in range(3)]; [fill(w, c + f * 78 * k + s_ * e * 22 * k, n, W.unit(f + s_ * e * 0.6), (9, 9, 50 * k), C, Q, 446, 1130) for e in (-1, 1)]; [fill(w, c + f * (24 - 32 * m) * k + s_ * e * 52 * k, n, W.unit(s_ * e + f * (0.5 - 0.5 * m)), (10, 10, 36 * k), C, Q, 446, 1130) for e in (-1, 1) for m in range(3)]
    for r in range(7):
        R = 540 + 0 * r; y = -430 + 172 * r
        for e in (-1, 1):
            for q in range(3):
                x = e * (math.sqrt(max(0, 520 ** 2 - min(520, abs(y)) ** 2)) * 0.98 + 110 + 176 * q); z = 60 - 20 * q
                if math.hypot(x, y) > 1010 or math.hypot(x, y) < 560: continue
                [fill(w, P(x + dx * 80, y + dy * 78, z), P(0, 0, -1), UP if dx else X, (14, 40, 140), SEAT if (r + q) % 2 else W.BLUE, PG, 446, 1130) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]; roach(P(x, y, z + 8), P(0, 0, -1), P(-e * 0.7, -0.3 + 0.2 * (r % 3), 0), 0.86, ROACH, PR)
    [fill(w, P(x, 860 - 0.00018 * x * x, 0), P(0, 0, -1), W.unit(P(1, -0.00036 * x, 0)), (70, 40, 72), (LAMP, W.BLUE)[(i // 1) % 2], "and that is the roof in case it rains", 446, 1130) for i in range(-8, 9) for x in [i * 78]]
    # that is the track and that is her and she is winning, and there is the lamp at the end that they do not like
    PT_ = "that is the race track and it is a tube"; c0, c1 = P(-560, FY + 90, -560), P(560, FY + 90, -640); d = W.unit(c1 - c0); L = np.linalg.norm(c1 - c0); n_ = np.cross(d, UP)
    for m in range(10): q = c0 + d * L * (m + 0.5) / 10; [fill(w, q + (UP * math.sin(b) + n_ * math.cos(b)) * 116, UP * math.sin(b) + n_ * math.cos(b), d, (16, 12, 100), SEAT if m % 2 else W.BLUE, PT_, 446, 1130) for b in [math.radians(v) for v in (20, 90, 160, 200, 340)]]
    roach(c0 + d * L * 0.7 + UP * 0, UP, d, 1.5, ROACH, "that is her and she is seconds quicker"); roach(c0 + d * L * 0.25, UP, d, 1.3, ROACH, "that is her the first time when nobody was there")
    PL = "that is the lamp and they do not like it"; c = c0 - d * 150 + UP * 0; spin(P(c[0], FY + 14, c[2]), [(0, 70), (24, 24), (130, 22)], PL, lambda m, a, i: LAMP, 34, 12); spin(P(c[0], FY + 144, c[2]), [(0, 120), (90, 84), (150, 36)], PL, lambda m, a, i: W.BLUE if i % 3 == 0 else LAMP, 40, 12)
    PD = "and that is the dark box and you want to get in it"; c = c1 + d * 110; [fill(w, c + P(sx * 84, 0, sz * 84 + 0) + UP * (u - 40), P(sx, 0, sz), UP, (150, 16, 72), ROACH, PD, 446, 1130) for sx, sz in ((1, 0), (0, 1), (0, -1)) for u in (0, 76)]
    PM = "that is the professor and he has got the stop watch"; c = P(60, FY + 14, -790); f = W.unit(P(0.4, 0.2, 0.8)); man(w, c, UP, W.unit(P(0.4, 0, 0.8)), LAMP, 1.7, ((0.8, 1.2), (0.2, 0.2)), 0.0, part=PM); hd(c + UP * 332, 49, f, W.BLUE, SEAT, PM); disc(c + P(110, 300, 60), P(0, 0, -1), 48, W.BLUE, "and that is the stop watch", 28, 12)
    PO = "those ones could not get a seat"
    for g in range(9): a = math.radians(-14 + 26 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * 800 + UP * (FY + 40); roach(c, UP, -o, 2.0, (ROACH, SEAT, LAMP)[g % 3], PO)

    floors.lay(w, "star", FY - 6, "and that is the laboratory floor", ROACH, LAMP)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is her and she is seconds quicker", "those are the people and they are cockroaches", "that is her the first time when nobody was there", "and that is the stop watch", "that is the professor and he has got the stop watch")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "stand": eye([-60, 160, -1950], [0, 60, 0], 98),
    "track": eye([0, -330, -1850], [0, -620, -640], 60),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Signals", "cytoplasm": ("Ash", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Agapornis", "Space", 4), ("Centrocercus", "Time", 4), ("Parasaurolophus", "Mass", 2), ("Cacatua", "Time", 4), ("Velociraptor", "Charge", 2))]
HIVES = []
