"""Hold that end. Now walk. No, keep walking.
"""
import math

import numpy as np

from figures import fill, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theysaidsevenwasthemostandsheusedatoiletroll"
SEED = 4335
NAME = "She Did It in the Corridor and They Had to Open the Doors"
DESCRIPTION = "And everybody knows that you cannot fold a bit of paper more than seven times. It is a rule. And it does not matter how big it is or if it is as thin as a leaf, and your teacher will say go on then, and you go red. And there was a girl and she was at school, and it was for extra marks. And she did a sum. And the sum said that you can, only you want a very very long one. And so she got a toilet roll. And it was a special one and it was three quarters of a mile. And she did it in a shopping centre because it had the longest corridor, and her mum and dad came, and they were all on their hands and knees. And they folded it, and they walked all the way back. And they folded it, and they walked all the way back. And it was seven. And nobody breathed. And it was eight! And it was nine, and ten, and eleven, and it was as big as a loaf and it was as big as a dog. And she knelt on it. And it was twelve. And it was only paper and it had been going to be used for something else. And she got the marks."
SUBJECT = "Folding paper twelve times 2002, a schoolgirl with a toilet roll three quarters of a mile long, the seven fold myth"
ORIGIN = {
    "maker": "a girl who wanted the extra marks",
    "today": "a toilet roll three quarters of a mile long",
    "needs": "a corridor with the doors open",
}
PAPER, GIRL, HALL = W.TEAMS


def build(w):
    rod, rows, hd, spin = on(w, "rod", "rows", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the roll and it was a special one, and the core is where the cardboard goes
    FY = -800; PR = "that is the roll and it is three quarters of a mile"; PT_ = "and that is the cardboard"
    for i in range(34): a = math.tau * i / 34; [fill(w, P(math.cos(a) * 482, math.sin(a) * 482, -120 + 74 * j_), P(math.cos(a), math.sin(a), 0), Z, (82, 16, 70), HALL if (i + j_) % 3 else W.BLUE, PT_, 446, 1130) for j_ in range(4)]
    a = 0.3; k = 0
    while True:
        r = 530 + 66 * a / math.tau
        if r > 860: break
        if math.sin(a) * r > -690: fill(w, P(math.cos(a) * r, math.sin(a) * r, -70 + 5 * (k % 2)), P(0, 0, -1), P(-math.sin(a), math.cos(a), 0), (56, 17, 66), W.BLUE if k % 9 == 0 else PAPER, PR, 446, 1130)
        a += 71 / r; k += 1
    for i in range(50): a = math.tau * i / 50; [fill(w, P(math.cos(a) * 900, math.sin(a) * 900, 30 + 80 * j_), P(math.cos(a), math.sin(a), 0), Z, (102, 16, 74), W.BLUE if i % 7 == 0 else PAPER, PR, 446, 1130) for j_ in range(2)] if math.sin(a) * 900 > -690 else None
    PE = "and that is the end and it goes all the way down the corridor"; pts = [P(910, -40, 60), P(930, -320, 20), P(880, -600, -60), P(760, -740, -200), P(560, -764, -420), P(200, -764, -560), P(-160, -764, -520)]; pp = [pts[m] + (pts[m + 1] - pts[m]) * t for m in range(6) for t in np.linspace(0, 1, 5)[:-1]]
    for m, (p, q) in enumerate(zip(pp, pp[1:])): d = W.unit(q - p); n_ = W.unit(np.cross(d, W.unit(np.cross(d, UP + P(0.01, 0, 0.02))))); [fill(w, (p + q) / 2 + np.cross(n_, d) * u * 64, n_, d, (60, 12, np.linalg.norm(q - p) * 0.93), W.BLUE if m % 4 == 0 else PAPER, PE, 446, 1130) for u in (-0.5, 0.5)]
    # that is one and that is two and that is three, and that is twelve and it is as big as a dog, and she is kneeling on it
    PS = "those are all the times and it gets fatter and it gets shorter"
    for g in range(5): L = 4 - (g + 1) // 2; H = 1 + g; x0 = -600 + 130 * g; [fill(w, P(x0, FY + 22 + 25 * m, -500 + 62 * (i - L / 2) - 46 * g), UP, Z, (96, 17, 57), W.BLUE if m % 2 else PAPER, PS, 446, 1130) for m in range(H) for i in range(L)]
    PG = "that is twelve and she is kneeling on it and nobody is breathing"; c = P(140, FY + 14, -750); [fill(w, c + P(-60 + 62 * i, 12 + 24 * m, 0) + Z * (j_ * 74 - 37), UP, Z, (57, 16, 69), W.BLUE if m % 2 else PAPER, "and that is twelve and it is as big as a dog", 446, 1130) for m in range(6) for i in range(3) for j_ in (0, 1)]
    q = c + UP * 172; f = W.unit(P(-0.7, -0.1, -0.7)); spin(q, [(0, 92), (100, 70), (190, 50), (218, 26)], PG, lambda m, a, i: W.BLUE if i % 4 == 0 else GIRL, 36, 12); hd(q + UP * 272, 53, f, W.BLUE, GIRL, PG, 1.5); [tube(w, [q + UP * 150 + X * e * 56, q + UP * 80 + X * e * 100 - Z * 50, q + UP * 4 + X * e * 90 - Z * 84], [18, 18, 15], GIRL, PG, 6, 34) for e in (-1, 1)]
    # that is her mum and that is her dad and they are on their hands and knees
    for Q, x, z, sg, C in (("that is her dad and he is on his hands and knees", -330, -720, 1, HALL), ("and that is her mum and she says careful", 440, -600, -1, GIRL)): c = P(x, FY + 14, z); f = W.unit(P(sg, 0, -0.25)); s_ = np.cross(UP, f); rows(c + UP * 170, P(66, 124, 62), 34, 13, Q, lambda q, r, i, C=C: W.BLUE if (r + i) % 5 == 0 else C, lambda q: True, f, s_); [rod(c + f * u * 84 + s_ * v * 40, c + f * u * 84 + s_ * v * 40 + UP * 108, 23, C, Q, 40) for u in (-1, 1) for v in (-1, 1)]; hd(c + f * 170 + UP * 220, 52, W.unit(f - UP * 0.2), W.BLUE, PAPER, Q)
    PO = "those are the doors and they had to open them"
    for g in range(8): a = math.radians(4 + 24.5 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); c = o * 800 + UP * (FY + 14); [fill(w, c + s_ * (-60 + 62 * i) + UP * (40 + 72 * m), W.unit(-o + s_ * 0.4 * (1 if g % 2 else -1)), UP, (56, 18, 68), W.BLUE if m == 3 and i == 1 else (HALL, GIRL)[g % 2], PO, 446, 1130) for i in range(3) for m in range(5)]

    floors.lay(w, "lattice", FY - 6, "and that is the shopping centre and it was shut", GIRL, HALL)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is twelve and it is as big as a dog", "those are all the times and it gets fatter and it gets shorter", "that is twelve and she is kneeling on it and nobody is breathing", "that is her dad and he is on his hands and knees", "and that is her mum and she says careful")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "roll": eye([-60, 160, -1950], [0, 60, 0], 98),
    "twelve": eye([0, -330, -1850], [0, -600, -690], 58),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Bunting", "cytoplasm": ("Grain", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hollyhock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Earwig", "Charge", 4), ("WeaverBird", "Time", 4), ("Corgi", "Mass", 4), ("Greyhound", "Time", 4), ("Harvestman", "Mass", 4))]
HIVES = []
