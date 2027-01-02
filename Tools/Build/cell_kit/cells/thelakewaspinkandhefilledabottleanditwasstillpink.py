"""Is it strawberry? It looks like strawberry. PTOO.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import land
import room
import things as T
import world as W

KEY = "thelakewaspinkandhefilledabottleanditwasstillpink"
SEED = 4244
NAME = "It Was Not the Sky or the Bottom It Was the Actual Water"
DESCRIPTION = "There is an island, and it has got the blue sea all round it, and it has got a green wood. And in the wood there is a lake and it is pink. And it is not pink like when the sun goes down. It is pink like a milk shake. And there was a sailor and he climbed up the hill to see where he was, and he looked down, and he sat down. And he wrote it in the book, and he rubbed it out, and he wrote it again. And the captain said, have you been at the rum. And so he went and he got a bottle and he filled it. And if you put blue sea in a bottle, it is not blue any more. And he held it up. And it was still pink. And it is ever so salty, and you can float in it with your knees out and read the paper. And there is something that lives in it, and it is too small to see, and it likes the salt, and it has got a pink coat on so that it does not get sunburned. And there are a lot of them, and that is all it is, it is everybody's coats. And there were some men and they took the salt out and sold it. And there was a flamingo who came for the weekend. And it stood there. And nobody could find it. And from up in an aeroplane it looks like somebody has dropped a sweet. And one year it rained, and it rained, and it went blue. And they all went, oh."
SUBJECT = "Lake Hillier on Middle Island, Matthew Flinders 1802, salt loving algae, pink water that stays pink in a bottle"
ORIGIN = {
    "maker": "something too small to see, in a pink coat",
    "today": "it is still pink",
    "needs": "a flamingo, for the weekend",
}
SAND, PINK, WOOD = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the bottle, he filled it and it was still pink, and the core is the middle of the water
    FY = -800; PB = "that is the bottle and it is still pink"
    prof = [(-520, 330), (-500, 520), (-380, 585), (150, 590), (400, 500), (540, 300), (640, 190), (820, 180), (860, 230)]
    def glass(m, a, i):
        if math.sin(a) < -0.50 and 1 <= m <= 4: return None
        return PINK if m < 3 else W.BLUE if i % 5 == 0 or m == 7 else WOOD
    spin(P(0, 0, 0), prof, PB, glass, 60, 13); disc(P(0, 910, 0), UP, 180, SAND, "and that is the cork", 50, 30); spin(P(0, 0, 0), [(870, 170), (990, 200)], "and that is the cork", lambda m, a, i: W.BLUE if i % 6 == 0 else SAND, 50, 15)
    for g in range(44): a = math.tau * g / 44; fill(w, P(math.cos(a) * 545, 150 + 15 * math.sin(5 * a), math.sin(a) * 545), UP, P(-math.sin(a), 0, math.cos(a)), (76, 18, 70), W.BLUE if g % 5 == 0 else PINK, "and that is how full it is", 446, 1130)
    # that is the lake, that is the wood all round it, and that is the sea and it is blue
    PL = "that is the lake and it is like a milk shake"
    for t in range(13):
        r = 30 + 64 * t; k = max(1, round(math.tau * r / 66))
        for i in range(k):
            a = math.tau * (i + 0.5 * (t % 2)) / k; x, z = math.cos(a) * r, math.sin(a) * r; e = math.hypot(x * 0.9, (z + 180) * 1.05) + 50 * math.sin(3 * a); C = PINK if e < 540 else SAND if e < 625 else WOOD if e < 760 else W.BLUE
            fill(w, P(x, FY + (0 if C is PINK else 16), z), UP, P(-math.sin(a), 0, math.cos(a)), (60, 15, math.tau * r / k * 0.94), W.BLUE if C is PINK and (i * 3 + t) % 9 == 0 else C, PL, 446, 1130)
    PT_ = "and those are the trees and they are green"
    for g in range(26):
        a = math.radians(-8 + 196 * g / 25); r = 800 + 55 * (g % 3); c = P(math.cos(a) * r, FY + 20, math.sin(a) * r); H = 150 + 60 * ((g * 0.7549) % 1); rod(c, c + UP * H, 24, SAND, PT_, 44); ball(c + UP * (H + 60), P(88, 80, 88), WOOD, PT_, 44, 13, lambda v: W.BLUE if v[1] > 0.8 else WOOD, None)
    # that is the sailor and he sat down
    PS = "that is the sailor and he has not been at the rum"; c = P(-360, FY + 10, -700); f = W.unit(P(0.3, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, WOOD, 1.95, ((0.8, 1.5), (0.4, 0.4)), 0.0, part=PS); h = c + UP * 382; hd(h, 55, W.unit(f - s_ * 0.5 + UP * 0.4), W.BLUE, SAND, PS); [fill(w, h + UP * (58 + 24 * (m == 1)) + s_ * (m - 1) * 52 + f * 16, f, s_, (50, 22, 54), SAND, PS, 446, 1130) for m in range(3)]
    q = c - s_ * 88 + f * 128 + UP * 446; spin(q, [(-60, 40), (30, 42), (56, 16), (96, 16)], "and that is the one he filled", lambda m, a, i: W.BLUE if m > 1 else PINK, 26, 12)
    PC = "that is the captain and he wrote it in the book"; c = P(420, FY + 10, -680); f = W.unit(P(-0.35, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, SAND, 1.75, ((0.8, 0.5), (0.8, 0.4)), 0.0, part=PC); h = c + UP * 343; hd(h, 49, W.unit(f - UP * 0.2), W.BLUE, WOOD, PC); [fill(w, h + UP * (52 + 24 * (2 - abs(m))) + s_ * m * 32 + f * 10, f, s_, (44, 18, 34), WOOD, PC, 446, 1130) for m in range(-2, 3)]
    for e in (-1, 1): [fill(w, c + f * 145 + UP * (252 + 8 * i) + s_ * e * (24 + 40 * i), W.unit(UP + f * 0.4 - s_ * e * 0.25), f, (38, 12, 74), W.BLUE if i else PINK, "and that is the book", 446, 1130) for i in range(2)]
    # that is the man with the paper, you can float, and that is the flamingo and nobody can find it
    PM = "that is the man with the paper and he is floating"; c = P(20, FY + 48, -770); d = W.unit(P(-1, 0, 0.1)); tube(w, [c - d * 90, c, c + d * 80], [30, 44, 38], SAND, PM, 9, 36, lambda t, k: WOOD if round(t * 8) % 2 else SAND); hd(c + d * 138 + UP * 30, 42, W.unit(-d * 0.5 + UP * 0.3 - Z), W.BLUE, WOOD, PM); [tube(w, [c - d * 80 + Z * e * 22, c - d * 140 + Z * e * 24 + UP * 70, c - d * 205 + Z * e * 26 - UP * 4], [18, 20, 15], W.BLUE, PM, 6, 36) for e in (-1, 1)]
    [fill(w, c + d * 30 + UP * (112 + 44 * j_) + X * (i - 0.5) * 60 - Z * 10, W.unit(Z + X * 0.3 * (2 * i - 1)), UP, (56, 12, 41), W.BLUE if (i + j_) % 2 else WOOD, "and that is the paper", 446, 1130) for i in range(2) for j_ in range(2)]
    for (x, z, k, up) in ((215, -760, 1.15, 1), (-560, -520, 1.0, 0), (600, -470, 1.25, 1)):
        PF = "that is a flamingo and it has come for the weekend"; c = P(x, FY + 10, z); b = c + UP * 190 * k; rod(c, b, 12, PINK, PF, 40); rod(c + UP * 100 * k + X * 40 * k, b + X * 12, 11, PINK, PF, 38); ball(b + UP * 34 * k, P(78, 46, 48) * k, PINK, PF, 28, 13, None, None); [fill(w, b + UP * (46 - 8 * m) * k + X * (50 + 30 * m) * k, UP, X, (46 * k, 14, 40 * k), W.BLUE if m == 2 else PINK, PF, 446, 1130) for m in range(3)]
        n = [b + P(-62, 46, 0) * k, b + P(-120, 90, -10) * k, b + P(-80, 150, -16) * k, b + P(-110, 210, -20) * k, b + P(-160, 196, -24) * k]; tube(w, n, [16 * k, 14 * k, 13 * k, 16 * k, 20 * k], PINK, PF, 7, 30, th=12); fill(w, b + P(-190, 172, -26) * k, Z, W.unit(P(-0.6, -1, 0)), (20 * k, 18, 38 * k), W.BLUE, PF, 446, 1130)
    # those are the ones in the coats, and you can not see them, that is only for a minute
    PK = "those are the ones in the pink coats and they are too small to see"
    for g in range(26):
        a = g * W.GOLDEN; y = -400 + 480 * ((g * 0.7549) % 1); c = P(math.cos(a) * 700, y, math.sin(a) * 700)
        if math.sin(a) < -0.62 and y > -330: continue
        o = W.unit(P(math.cos(a), 0, math.sin(a))); s_ = np.cross(UP, o); ball(c, P(40, 46, 40), PINK, PK, 26, 13, lambda v: W.BLUE if v @ o > 0.6 else PINK, None); [fill(w, c + s_ * e * 14 + UP * 66 + UP * 6 * (e > 0), o, W.unit(UP + s_ * e * 0.5), (9, 11, 42), WOOD, PK, 446, 1130) for e in (-1, 1)]; [fill(w, c - UP * 28 + s_ * e * 44, s_, UP, (22, 12, 34), WOOD, PK, 446, 1130) for e in (-1, 1)]
    PH = "those are the men and they sell the salt"
    for g in range(4): a = math.radians((-22, -38, 202, 218)[g]); c = P(math.cos(a) * 850, FY + 26, math.sin(a) * 830); f = W.unit(P(-math.cos(a), 0, -0.7)); man(w, c, UP, f, (SAND, WOOD)[g % 2], 1.3, ((0.8, 0.3), (0.8, 0.3)), 0.3, part=PH); hd(c + UP * 255, 37, f, W.BLUE, (WOOD, SAND)[g % 2], PH); spin(c + f * 110, [(0, 74), (46, 40), (80, 6)], "and that is the salt", lambda m, a_, i: W.BLUE if i % 2 else SAND, 32, 12)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the sailor and he has not been at the rum", "and that is the one he filled", "that is the captain and he wrote it in the book", "and that is the book", "that is a flamingo and it has come for the weekend", "that is the man with the paper and he is floating")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bottle": eye([-60, 160, -1950], [0, 0, 0], 92),
    "sailor": eye([-100, -350, -1850], [-120, -560, -700], 52),
    "above": eye([-500, 1300, -1450], [0, -200, 0], 82),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Knotwork", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Albatross", "Space", 2), ("FanWorm", "Time", 4), ("Cuttlefish", "Mass", 3), ("Kestrel", "Charge", 2), ("Shark", "Time", 2))]
HIVES = []
