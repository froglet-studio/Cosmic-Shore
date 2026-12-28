"""That is Margaret. That is not Margaret. That is Margaret's sister.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thesheepremembereveryfaceandoneisstillcross"
SEED = 4279
NAME = "She Had Not Seen Her for Two Years and She Said Baa"
DESCRIPTION = "You think they are all the same. And they do not think that. There were some sheep, and there was a corridor, and it went two ways, and there was a photograph at the end of each. And one was a sheep that you know. And there was some food behind that one. And they learned it. And it was fifty sheep, and they did it from the front, and then they turned the photograph round to the side, and they still knew. And then everybody went away. And it was two years. And there had been lambs, and there had been a haircut, and there had been a lot of rain. And they got out the photographs again. And she came down the corridor and she stopped. And she looked. And she went baa, very quietly, and it was at a picture. And it was her friend from the top field, and she had not seen her since. And they can do people as well. They know the farmer in his hat. They know the farmer with no hat. And they know if you are smiling, and they would sooner that you were. And there was one of the scientists and he had once trodden on a foot. And he came round the corner in a new coat. And fifty sheep turned round and looked at him."
SUBJECT = "Sheep remember the faces of fifty other sheep for two years, 2001, face photographs in a Y maze"
ORIGIN = {
    "maker": "a ewe called Margaret",
    "today": "she remembers you",
    "needs": "another photograph",
}
WOOL, HAY, FACE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, rod, disc, hd = on(w, "ball", "rod", "disc", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is Margaret, the core is the end of her nose, and she has just seen somebody
    FY = -800; PM = "that is Margaret and she is thinking about it"; PW = "and that is her wool"
    zf = lambda r: -300 + 0.55 * (r - 450)
    for ri in range(4):
        r = 474 + 56 * ri; k = round(math.tau * r / 60)
        for i in range(k):
            a = math.tau * (i + 0.5 * (ri % 2)) / k; x, y = math.cos(a) * r, math.sin(a) * r
            if abs(x) > 470 + 0.1 * y or y > 430 or math.hypot(abs(x) - 400, y - 250) < 96: continue
            fill(w, P(x, y, zf(r)), W.unit(P(math.cos(a) * 0.4, math.sin(a) * 0.4, -1)), P(-math.sin(a), math.cos(a), 0), (51, 22, math.tau * r / k * 0.92), W.BLUE if y < -430 else FACE, PM, 446, 1130)
    for e in (-1, 1):
        q = P(e * 400, 250, -300); disc(q, P(0, 0, -1), 84, W.BLUE, "and those are her eyes, they go sideways", 28, 17, col=lambda t: HAY); [fill(w, q + P((i - 1) * 44, 0, -26), P(0, 0, -1), X, (34, 16, 41), FACE, "and those are her eyes, they go sideways", 446, 1130) for i in range(3)]
        for m in range(6): fill(w, P(e * (560 + 62 * m), 250 - 14 * m - 8 * m * m * 0.6, -130 + 14 * m), W.unit(P(0, 0.4, -1)), W.unit(P(e, -0.3 - 0.1 * m, 0)), (118 - 14 * abs(m - 2), 24, 58), FACE if m % 5 else WOOL, "and those are her ears", 446, 1130)
    for g in range(30): a = math.radians(24 + 132 * ((g * 0.7549) % 1)); r = 560 + 190 * ((g * 0.5698) % 1); q = P(math.cos(a) * r * 1.0, math.sin(a) * r + 30, -170 + 0.4 * (r - 560)); ball(q, P(78, 72, 66), WOOL, PW, 33, 14, lambda v, g=g: W.BLUE if g % 5 == 0 and v[2] < -0.3 else WOOL, None)
    # those are the photographs, there are fifty, and she knows every one
    PP = "those are the photographs and she knows every one"
    for g in range(26):
        a = math.radians(-24 + 228 * (g % 13) / 12); y = -330 + 330 * (g // 13); r = 900 if g < 13 else 930; o = P(math.cos(a), 0, math.sin(a)); q = o * r + UP * y; n_ = -o; s_ = P(-o[2], 0, o[0])
        if np.linalg.norm(q) > 1030: continue
        [fill(w, q + s_ * i * 56 + UP * j_ * 56, n_, UP, (51, 14, 51), HAY if max(abs(i), abs(j_)) == 2 else W.BLUE, PP, 446, 1130) for i in range(-2, 3) for j_ in range(-2, 3) if (abs(i), abs(j_)) != (2, 2)]; C = FACE if g % 3 else WOOL; ball(q + n_ * 34 - UP * 8, P(44, 56, 30), C, PP, 24, 12, None, None); [fill(w, q + n_ * 40 + s_ * e * 62 + UP * 20, n_, W.unit(s_ * e - UP * 0.3), (24, 12, 40), C, PP, 446, 1130) for e in (-1, 1)]; [fill(w, q + n_ * 70 + s_ * e * 20 + UP * 6, n_, UP, (12, 12, 14), HAY, PP, 446, 1130) for e in (-1, 1)]
    # those are the sheep, they have all turned round, and that is him in his new coat
    def sheep(c, f, k, C=WOOL):
        s_ = np.cross(UP, f); PS = "those are the sheep and they have all turned round"; ball(c + UP * 96 * k, P(82, 70, 82) * k, C, PS, max(22, 32 * k), 13, lambda v: W.BLUE if v[1] > 0.7 else C, None); h = c + UP * 150 * k + f * 92 * k; ball(h, P(36, 46, 40) * k, FACE, PS, max(18, 22 * k), 12, None, None); [fill(w, h + s_ * e * 56 * k + UP * 14 * k, f, W.unit(s_ * e - UP * 0.3), (20 * k, 12, 40 * k), FACE, PS, 446, 1130) for e in (-1, 1)]; [fill(w, h + f * 44 * k + s_ * e * 18 * k + UP * 10 * k, f, UP, (13, 13, 14), HAY, PS, 446, 1130) for e in (-1, 1)]; [rod(c + s_ * e * 42 * k + f * z * 44 * k + UP * 36 * k, c + s_ * e * 42 * k + f * z * 44 * k, 16 * k, FACE, PS, 34) for e in (-1, 1) for z in (-1, 1)]
    him = P(200, FY + 10, -780)
    for g in range(9): a = math.radians((-34, -8, 22, 56, 92, 128, 160, 190, 222)[g]); r = 700 if g not in (0, 8) else 760; c = P(math.cos(a) * r, FY + 12, math.sin(a) * r); d = him - c; d[1] = 0; sheep(c, W.unit(d), 1.15, WOOL if g % 4 else HAY)
    PH = "that is him and he has got a new coat on and they know"; f = W.unit(P(-0.7, 0, -0.6)); man(w, him, UP, f, HAY, 1.8, ((0.2, 0.3), (0.2, 0.3)), 0.4, part=PH); hd(him + UP * 353, 51, f, W.BLUE, FACE, PH); q = him + UP * 60 + f * 70; [fill(w, him + f * (40 + 40 * m) + np.cross(UP, f) * 24 + UP * 8, UP, f, (40, 18, 37), FACE, "and that is the foot", 446, 1130) for m in range(3)]
    c = P(-190, FY + 12, -780); sheep(c, W.unit(P(0.9, 0, -0.35)), 1.7, WOOL)

    floors.lay(w, "plots", FY - 6, "and that is the top field", WOOL, FACE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are her eyes, they go sideways", "and those are her ears", "that is him and he has got a new coat on and they know", "and that is the foot", "those are the sheep and they have all turned round")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "margaret": eye([-60, 160, -1950], [0, 40, 0], 94),
    "coat": eye([0, -330, -1850], [0, -560, -760], 52),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Knotwork", "cytoplasm": ("Grain", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hogweed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Charge", 4), ("Equus", "Time", 2), ("Shieldbug", "Mass", 4), ("Ailurus", "Space", 4), ("Dynastes", "Space", 4))]
HIVES = []
