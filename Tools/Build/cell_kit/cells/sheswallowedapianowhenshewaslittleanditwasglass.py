"""Mind the door. Sideways. SIDEWAYS. It has got legs on.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP
import land
import room
import things as T
import world as W

KEY = "sheswallowedapianowhenshewaslittleanditwasglass"
SEED = 4201
NAME = "You Must Not Bang Into Her or It Will Play"
DESCRIPTION = "She is a princess, and she has got a white dress on, she has always got a white dress on, and she is going through the door sideways. And she is only thin. But it is the piano. Because when she was little she swallowed a piano. A whole one. And it was a glass one. And it is still in there. And if she bumps into the door it will go CRASH, and all the notes will come out, and there will be bits. And the king said, there is not a piano. And the doctor listened with his ear, and he said, there is not a piano. And he listened for quite a long time. And so she goes down the corridor very very slowly with her arms out, and she turns round the corner like a boat. And she was not silly, she wrote stories, and people read them. And at night when the palace is quiet she lies down flat. And she breathes in. And she breathes out. And it goes, plink. And the lady with the candle said, I heard that. And the king heard it as well. And in the morning they made all the doors a bit wider."
SUBJECT = "Princess Alexandra of Bavaria, the glass piano, walking sideways through doors"
ORIGIN = {
    "maker": "the piano, it is a glass one",
    "today": "plink, shhh, sideways, plink",
    "needs": "a wider door",
}
DRESS, DOORS, KEYS = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, hd = on(w, "ball", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the princess, she has got a white dress on, the core is the piano, those are the black and white bits and those are her arms and they are out
    FY = -800; PD = "that is the princess and she is going very very slowly"
    for r in range(18):
        y = -770 + 84 * r; R = 800 - 26 * r if r < 5 else 690 - 40 * (r - 5) if r < 9 else 530 + 10 * math.sin(r) if r < 13 else 530 - 78 * (r - 12); n = max(8, int(math.tau * R / 86))
        for i in range(n):
            a = math.tau * (i + 0.5 * (r % 2)) / n; RR = R * (1 + (0.05 * math.sin(9 * a) if r < 8 else 0)); q = P(math.cos(a) * RR, y, math.sin(a) * RR)
            if (math.sin(a) < -0.3 and abs(y) < 400) or (r < 8 and math.sin(a) < -0.86 and y > -400) or not 508 < np.linalg.norm(q) < 1088: continue
            fill(w, q, W.unit(P(math.cos(a), 0.35 if r < 9 else 0.6 if r > 12 else 0, math.sin(a))), W.unit(P(-math.sin(a), 0, math.cos(a))), (80, 14, math.tau * RR / n * 0.92), W.BLUE if (i + 2 * r) % 9 == 0 or r == 0 else DOORS if r in (1, 13) else DRESS, PD, 446, 1130)
    PK = "those are the black bits and the white bits"
    for (y, R, up) in ((-440, 560, 0.35),):
        for i in range(46): a = math.radians(190 + 160 * i / 45); fill(w, P(math.cos(a) * (R + 50), y + 14, math.sin(a) * (R + 50)), W.unit(P(0, 1, 0)), P(math.cos(a), 0, math.sin(a)), (36, 26, 168), W.BLUE if i % 2 else KEYS, PK, 446, 1130); [fill(w, P(math.cos(a) * R, y + 44, math.sin(a) * R), UP, P(math.cos(a), 0, math.sin(a)), (24, 26, 92), DOORS, PK, 446, 1130) for q_ in (0,) if i % 7 not in (2, 6)]
    for i in range(26): a = math.radians(-24 + 228 * i / 25); [fill(w, P(math.cos(a) * 452, -340 + 88 * g + 20 * math.sin(i), math.sin(a) * 452), P(math.cos(a), 0, math.sin(a)), UP, (12, 12, 82), KEYS, "and those are the strings and you must not bang into her", 446, 1130) for g in range(9) if np.linalg.norm(P(452, -340 + 88 * g, 0)) > 470]
    for e in (-1, 1): tube(w, [P(e * 400, 560, 0), P(e * 560, 520, -60), P(e * 740, 440, -120), P(e * 900, 400, -170)], [96, 74, 54, 42], DRESS, "and those are her arms and they are out like a boat", 8, 70, lambda t, k: KEYS if t > 0.8 else W.BLUE if k % 5 == 0 else DRESS, th=14)
    PH = "that is her head and she is listening"; h = P(0, 862, 0); ball(h, P(118, 140, 118), KEYS, PH, 40, 14, (lambda v: DOORS if v[1] > 0.35 or v[2] > 0.25 else W.BLUE if v[1] > -0.2 else KEYS), None); [fill(w, h + P(math.cos(b) * 92, 150, math.sin(b) * 92), P(math.cos(b), 0.2, math.sin(b)), UP, (40, 13, 52 + 22 * (g % 2)), W.BLUE if g % 2 else KEYS, PH, 446, 1130) for g in range(10) for b in [math.tau * g / 10] if np.linalg.norm(h + P(92, 150, 0)) < 1085]
    # those are the doors and they are too thin, that is the king, that is the doctor, and that is the lady with the candle
    PO = "those are the doors and they made them wider"
    for i in range(9):
        a = math.radians(-46 + 272 * i / 8); b0 = P(math.cos(a), 0, math.sin(a)); s_ = P(-math.sin(a), 0, math.cos(a)); [fill(w, b0 * 960 + s_ * e * 84 + UP * (-420 + 80 * g), b0, UP, (30, 40, 75), W.BLUE if g == 6 else DOORS, PO, 446, 1130) for e in (-1, 1) for g in range(7)]; [fill(w, b0 * 960 + s_ * u * 56 + UP * (150 + 18 * (u == 0)), b0, s_, (40, 40, 53), DOORS, PO, 446, 1130) for u in (-1, 0, 1)]; [fill(w, b0 * 975 + s_ * (84 + 46 + 0) - b0 * 46 * u + UP * (-390 + 126 * g), W.unit(s_ + b0 * 0.7), UP, (92, 13, 118), KEYS if (g + u) % 2 else DOORS, PO, 446, 1130) for u in (0,) for g in range(4)]
    for (i, (x, z, C, nm, ar)) in enumerate(((-420, -760, DOORS, "that is the king and he heard it as well", ((0.3, 0.4), (0.5, 2.2))), (-190, -860, KEYS, "that is the doctor and he said there is not a piano", ((0.9, 1.9), (0.3, 0.4))), (330, -800, DOORS, "that is the lady with the candle", ((0.9, 1.9), (0.3, 0.4))))): c = P(x, FY + 8, z) * 1.0; f = W.unit(P(-x, 0, 300 - z) * P(1, 0, 0.2)); man(w, c, UP, f, C, 1.45, ar, 0.0, part=nm); hd(c + UP * 284, 42, f, W.BLUE, KEYS if C is DOORS else DOORS, nm, i == 2)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the king and he heard it as well", "that is the doctor and he said there is not a piano", "that is the lady with the candle", "those are the black bits and the white bits", "and those are the strings and you must not bang into her")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "princess": eye([-60, 160, -1950], [0, 40, 0], 92),
    "keys": eye([-300, 200, -1500], [0, -260, 0], 60),
    "side": eye([1450, 650, -1250], [0, 0, 0], 82),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Tracery", "cytoplasm": ("Note", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("FlyingFrog", "Space", 3), ("Spoonbill", "Time", 3), ("Carnotaurus", "Mass", 2), ("Macaw", "Time", 3), ("Opisthocomus", "Charge", 4))]
HIVES = []
