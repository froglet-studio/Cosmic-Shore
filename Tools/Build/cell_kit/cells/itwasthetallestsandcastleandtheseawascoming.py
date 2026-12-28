"""Do not touch it. Do not breathe on it. WHO LET THE DOG IN?
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "itwasthetallestsandcastleandtheseawascoming"
SEED = 4227
NAME = "It Was as High as Six Giraffes and He Put a Flag on It"
DESCRIPTION = "It is a sandcastle. And it is not a bucket one. It is as high as six giraffes one on top of the other, and it took them five weeks, and there were thirty people and they were all really good at it. And they did not use a spade, they used a lorry. And it is thin at the top and it is fat at the bottom, like a wizard's hat, because the one before went, flump, and everybody had to go home. And they put clay in it, and a bit of glue so that it could go outside in the winter. And it has got everything on it. And there are little houses, and doors, and stairs, and a lighthouse, and there are people surfing, and there is a crown on the top, and it is for a germ, because the germ thought that it was in charge. And there is a man on a rope and he is doing a window with a teaspoon. And there is a boy and he has got a bucket. And he has done one. And he has done it at the bottom, by the corner, and it is a bit wonky, and it has got a lolly stick in it. And the man with the tape measure looked at the big one, and he wrote it down. And then he bent down. And he measured the little one as well."
SUBJECT = "World's tallest sandcastle, Blokhus Denmark 2021, pyramid shape, sand sculptors"
ORIGIN = {
    "maker": "thirty people and a lorry",
    "today": "a bucket, and a lolly stick",
    "needs": "a tape measure that bends down",
}
SAND, GIRAFFES, SEA = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    rod, hd, spin = on(w, "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the castle, it has got a crown on, and the core is the germ who thought that it was in charge
    FY = -800; PS = "that is the castle and nobody is allowed to breathe on it"
    R_ = [(-795, 780), (-690, 700), (-690, 640), (-585, 585), (-585, 530), (-470, 480)]
    for m in range(0, 6, 2): (y0, r0), (y1, r1) = R_[m], R_[m + 1]; spin(P(0, 0, 0), [(y0, r0), (y1, r1)], PS, lambda q, a, i, m=m: W.BLUE if (i % 6 == 0) else GIRAFFES if m == 2 else SAND, 52, 8); spin(P(0, 0, 0), [(y1, r1 + 6), (y1 + 1, r1 - 62)], PS, lambda q, a, i: SAND, 52, 8); k = round(math.tau * r1 / 74); [fill(w, P(math.cos(b) * r1, y1 + 26, math.sin(b) * r1), P(math.cos(b), 0, math.sin(b)), UP, (40, 24, 36), W.BLUE if g % 2 else SAND, "and those are the crinkly bits", 446, 1130) for g in range(k) for b in [math.tau * g / k]]
    PT_ = "those are the towers and they did them with a teaspoon"
    for g in range(9):
        a = math.radians(-38 + 32 * g); H = (420, 640, 860, 1040, 1200, 1020, 880, 660, 420)[g]; R = 92 - 5 * abs(g - 4); c = P(math.cos(a) * 590, -470, math.sin(a) * 590); spin(c, [(0, R + 12), (H * 0.7, R - 6), (H * 0.74, R + 12), (H * 0.80, R + 12)], PT_, lambda m, a_, i: W.BLUE if (m == 2 and i % 2) or (m == 0 and i % 7 == 3) else SAND, 42, 12); spin(c, [(H * 0.80, R + 2), (H * 1.02, 6)], PT_, lambda m, a_, i: SEA, 38, 11); rod(c + UP * H * 1.03, c + UP * (H * 1.03 + 90), 11, W.BLUE, PT_, 30); [fill(w, c + UP * (H * 1.03 + 72) + X * (24 + 30 * m), Z, X, (36 - 10 * m, 10, 28), GIRAFFES, PT_, 446, 1130) for m in range(2)]
    PC = "that is the crown and it is for a germ"; spin(P(0, 0, 0), [(-452, 470), (-400, 480)], PC, lambda m, a, i: GIRAFFES, 52, 16)
    for g in range(20):
        a = math.tau * g / 20
        if math.sin(a) < -0.1: [fill(w, P(math.cos(a) * 512, -350 + 46 * m, math.sin(a) * 512), P(math.cos(a), 0, math.sin(a)), UP, (84 - 30 * m, 14, 44), GIRAFFES if m < 2 else W.BLUE, PC, 446, 1130) for m in range(3)]
    # those are the giraffes and there are six and they are one on top of the other
    PG = "those are the giraffes and that is how high it is"
    for g in range(6):
        c = P(820 - 46 * abs(g - 2.4) ** 1.2, -770 + 268 * g, -260 + 24 * g); e = 1 if g % 2 else -1; f = P(e, 0, -0.25); f = W.unit(f); s_ = np.cross(UP, f)
        if np.linalg.norm(c + UP * 250) > 1110: c = c * 0.93
        for (x, z_) in ((-42, -18), (-42, 18), (42, -18), (42, 18)): [fill(w, c + f * x + s_ * z_ + UP * (20 + 38 * m), s_, UP, (17, 17, 36), W.BLUE if m == 0 else GIRAFFES, PG, 446, 1130) for m in range(3)]
        for i in range(4):
            for z_ in (-1, 1): fill(w, c + f * (i * 30 - 45) + s_ * 28 * z_ + UP * 142, s_ * z_, UP, (28, 14, 52), W.BLUE if (i + z_) % 2 else GIRAFFES, PG, 446, 1130)
        for m in range(4): fill(w, c + f * (58 + 11 * m) + UP * (150 + 31 * m), f, W.unit(UP + f * 0.35), (27, 28, 29), W.BLUE if m % 2 else GIRAFFES, PG, 446, 1130)
        fill(w, c + f * 124 + UP * 262, UP, f, (32, 27, 62), GIRAFFES, PG, 446, 1130); [fill(w, c + f * 94 + s_ * 10 * z_ + UP * 290, f, UP, (8, 8, 28), SEA, PG, 446, 1130) for z_ in (-1, 1)]; [fill(w, c + f * 118 + s_ * 20 * z_ + UP * 266, s_ * z_, UP, (13, 9, 13), SEA, PG, 446, 1130) for z_ in (-1, 1)]
    # that is the boy and that is his, it is a bit wonky, and that is the man with the tape
    PB = "that is the boy and he has done one as well"; q = P(-250, FY + 6, -790); spin(q, [(0, 78), (62, 62), (64, 40), (112, 30), (114, 6)], "and that is his one and it is a bit wonky", lambda m, a, i: W.BLUE if m == 0 and i % 4 == 0 else SAND, 28, 11, ax=W.unit(P(0.12, 1, 0))); rod(q + P(14, 116, 0), q + P(26, 190, 0), 12, GIRAFFES, "and that is his one and it is a bit wonky", 26); c = P(-420, FY + 10, -720); f = W.unit(P(0.6, 0, -0.8)); man(w, c, UP, f, SEA, 1.3, ((0.7, 0.3), (0.2, 0.3)), 0.0, part=PB); hd(c + UP * 255, 38, f, W.BLUE, GIRAFFES, PB); spin(c + P(100, 60, -20), [(0, 26), (58, 38)], PB, lambda m, a, i: GIRAFFES, 22, 10)
    PM = "that is the man with the tape and he has bent down"; c = P(60, FY + 10, -790); f = W.unit(P(-1, 0, -0.25)); s_ = np.cross(UP, f); [rod(c + s_ * e * 22 + UP * 12, c + s_ * e * 20 + UP * 130 - f * 12, 30, SEA, PM, 38) for e in (-1, 1)]; tube(w, [c + UP * 140 - f * 16, c + UP * 205 + f * 24, c + UP * 232 + f * 96], [42, 46, 36], SEA, PM, 8, 34, lambda t, k: SEA); hd(c + UP * 226 + f * 158, 38, W.unit(f - Z * 0.8 - UP * 0.3), W.BLUE, GIRAFFES, PM); [rod(c + UP * 214 + f * 86 + s_ * e * 34, c + UP * 120 + f * 172 + s_ * e * 10, 20, W.BLUE, PM, 34) for e in (-1, 1)]; [fill(w, c + UP * (110 - 26 * m) + f * 182, s_, UP, (24, 9, 24), GIRAFFES if m % 2 else W.BLUE, PM, 446, 1130) for m in range(4)]
    PR = "and that is the man on the rope with a spoon"; c = P(-505, -210, -470); rod(c + UP * 150, c + UP * 640 + Z * 260, 11, W.BLUE, PR, 44); man(w, c, UP, W.unit(P(0.6, 0, -0.8)), GIRAFFES, 1.0, ((1.0, 0.8), (0.2, 1.8)), 0.4, part=PR); hd(c + UP * 196, 29, W.unit(P(0.5, 0, -1)), W.BLUE, SEA, PR)
    # and that is the sea and it is coming
    for r in range(4):
        for i in range(56):
            a = math.tau * (i + 0.5 * (r % 2)) / 56; R = 880 + 56 * r; q = P(math.cos(a) * R, -720 - 14 * r + 26 * math.sin(i * 1.12 + r), math.sin(a) * R)
            if np.linalg.norm(q) < 1160 and not (math.sin(a) < -0.55 and r < 2): fill(w, q, W.unit(P(math.cos(a) * 0.4, 1, math.sin(a) * 0.4)), P(-math.sin(a), 0, math.cos(a)), (51, 26, math.tau * R / 56 * 0.9), W.BLUE if r == 0 and i % 2 or i % 9 == 0 else SEA, "and that is the sea and it is coming", 446, 1130)

    floors.lay(w, "whirl", FY - 6, "and that is the beach", SEA, GIRAFFES)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the crown and it is for a germ", "that is the boy and he has done one as well", "and that is his one and it is a bit wonky", "that is the man with the tape and he has bent down", "those are the giraffes and that is how high it is")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "castle": eye([-60, 160, -1950], [0, 20, 0], 92),
    "boy": eye([-160, -420, -1850], [-150, -640, -760], 42),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Molecule", "membrane": "Kites", "cytoplasm": ("Grain", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "MushroomCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Seal", "Mass", 2), ("Aurelia", "Charge", 4), ("Enhydra", "Space", 4), ("Squid", "Time", 2), ("Fregata", "Charge", 4))]
HIVES = []
