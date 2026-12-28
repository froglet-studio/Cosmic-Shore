"""Do not breathe. It is on the end of the hair. Look.
"""
import math

import numpy as np

from figures import fill, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hegrewitontheendofoneofarabbitshairs"
SEED = 4266
NAME = "He Tried Wool and He Tried a Cobweb and Then a Rabbit"
DESCRIPTION = "There was a man in Japan and he wanted to know about snow. And it was all right in the winter. And in the summer there is none. And so he thought, I shall make one. And nobody had ever made one, not on purpose. And there was a room and it was as cold as the very top of the sky, and he had got a coat with a hood, and he had got two pairs of trousers. And there was a glass pipe, and there was warm water at the bottom, and it went up like breath. And it has to have something to sit on. And so he hung up a bit of cotton, and it went all furry like a caterpillar. And he hung up some silk. And he hung up a bit of a spider's web. And they all went to frost. And his hands were blue. And there was his coat. And it was rabbit. And he pulled out one hair. And he looked at it, and there are tiny little bumps on it, a long way apart. And he hung it up. And he went out and he had some soup. And he came back. And there was one. And it had got six arms and it was turning round, very slowly, and there was nobody else in the whole world. And he did not breathe. And then he drew it. And he did it for years, and he found out how you get the stars and how you get the needles and how you get the plates. And he said, a snowflake is a letter, and it is from the sky. And the rabbit never got one."
SUBJECT = "Ukichiro Nakaya 1936, first artificial snowflake grown on a rabbit hair, cold laboratory in Hokkaido"
ORIGIN = {
    "maker": "a man in Japan with two pairs of trousers on",
    "today": "do not breathe",
    "needs": "another hair",
}
MAN, FUR, FLAKE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, disc, hd, spin = on(w, "ball", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is it, it is the first one that anybody ever made on purpose, and the core is the middle of it
    FY = -800; PS = "that is it and it has got six arms"
    def beam(a, b, wd, C, part, st=50):
        d = b - a; L = np.linalg.norm(d); d = d / L; k = max(1, round(L / st)); n_ = P(0, 0, -1); [fill(w, a + d * L * (i + 0.5) / k, n_, d, (wd, 26, L / k * 0.93), W.BLUE if (i + k) % 5 == 2 else C, part, 446, 1130) for i in range(k)]
    for g in range(6):
        a = math.tau * g / 6 + math.pi / 6 * 0 + math.pi / 2; o = P(math.cos(a), math.sin(a), 0); t_ = P(-math.sin(a), math.cos(a), 0); zc = P(0, 0, -120); end = 1020 if g != 3 else 700
        beam(o * 452 + zc, o * end + zc, 58, FLAKE, PS)
        for m, (r, L) in enumerate(((520, 200), (640, 250), (770, 190), (890, 110))):
            if r > end - 40: continue
            for e in (-1, 1): d = W.unit(o + t_ * e * 1.73); beam(o * r + t_ * e * 40 + zc, o * r + t_ * e * 40 + d * L + zc, 40, FLAKE if m % 2 == 0 else MAN, PS); [beam(o * r + t_ * e * 40 + d * L * 0.6 + z * W.unit(o * 1.0 + t_ * e * -0.0) * 24 + zc, o * r + t_ * e * 40 + d * L * 0.6 + zc + z * W.unit(o) * 74, 22, FLAKE, PS) for z in ((1,) if m < 3 else ())]
        [fill(w, o * (end + 26) + zc, P(0, 0, -1), W.unit(o + t_ * z), (40, 26, 40), W.BLUE, PS, 446, 1130) for z in (0,)]
    for g in range(6): a0 = math.tau * g / 6 + math.pi / 2; a1 = a0 + math.tau / 6; beam(P(math.cos(a0) * 480, math.sin(a0) * 480, -160) * 1.12, P(math.cos(a1) * 480, math.sin(a1) * 480, -160) * 1.12, 46, MAN, "and that is the plate in the middle")
    # that is the hair and it is one of a rabbit's, and that is the rabbit and he never got one
    PH = "that is the hair and it has got little bumps on"; [fill(w, P(24 * math.sin(m * 0.5), 1090 - 0.0 * m - 0, 60) if False else P(-330 + 60 * m, 1030 - 0.00045 * (-330 + 60 * m) ** 2, 60), UP, W.unit(P(1, -0.0009 * (-330 + 60 * m), 0)), (15, 15, 56), FUR, PH, 446, 1130) for m in range(12)]; [ball(P(-300 + 200 * m, 1030 - 0.00045 * (-300 + 200 * m) ** 2 + 4, 60), P(26, 24, 26), FUR, PH, 17, 11, None, None) for m in range(4)]
    PR = "that is the rabbit and he wants it back"; c = P(300, FY + 10, -700); f = W.unit(P(-0.3, 0, -1)); s_ = np.cross(UP, f); ball(c + UP * 120, P(128, 136, 118), FUR, PR, 40, 14, lambda v: W.BLUE if v @ f > 0.75 else FUR, None); h = c + UP * 306 + f * 24; ball(h, P(96, 88, 90), FUR, PR, 34, 13, None, None)
    for e in (-1, 1):
        [fill(w, h + s_ * e * (40 + 9 * m) + UP * (100 + 44 * m), f, W.unit(UP + s_ * e * 0.2), (46 - 4 * abs(m - 1), 22, 42), FUR if m != 1 else MAN, "and those are his ears", 446, 1130) for m in range(5)]; fill(w, h + f * 90 + s_ * e * 36 + UP * 22, f, UP, (20, 18, 24), MAN, PR, 446, 1130); fill(w, h + f * 84 + s_ * e * 40 + UP * 48, f, W.unit(s_ * e + UP * 0.5), (12, 18, 36), MAN, PR, 446, 1130); ball(c + f * 100 + s_ * e * 74 + UP * 26, P(50, 28, 66), FUR, PR, 24, 12, None, None)
    fill(w, h + f * 96 - UP * 8, f, UP, (24, 20, 18), MAN, PR, 446, 1130); [fill(w, h + f * 92 + s_ * z * 14 - UP * 36, f, UP, (18, 16, 32), W.BLUE, PR, 446, 1130) for z in (-0.6, 0.6)]
    # that is the man, he is not breathing, that is his hood, and that is the soup
    PM = "that is the man and he is not breathing"; c = P(-210, FY + 10, -760); f = W.unit(P(0.4, 0, -1)); s_ = np.cross(UP, f); spin(c, [(0, 100), (40, 112), (220, 96), (300, 78)], PM, lambda m, a, i: W.BLUE if m == 1 and i % 7 == 0 else MAN, 38, 13); h = c + UP * 366; hd(h, 54, W.unit(f + UP * 0.4), W.BLUE, FLAKE, PM)
    [fill(w, h + (s_ * math.cos(b) + UP * math.sin(b)) * 84 + f * 14, W.unit(f + s_ * math.cos(b) * 0.6 + UP * math.sin(b) * 0.6), -s_ * math.sin(b) + UP * math.cos(b), (38, 26, 42), FUR, "and that is his hood", 446, 1130) for m in range(12) for b in [math.tau * m / 12]]; [tube(w, [c + s_ * e * 84 + UP * 270, c + s_ * e * 130 + f * 60 + UP * 230, c + s_ * e * 70 + f * 126 + UP * 270], [27, 25, 22], MAN, PM, 8, 36) for e in (-1, 1)]
    q = c + f * 134 + UP * 300; [fill(w, q + (s_ * math.cos(b) + UP * math.sin(b)) * 34, f, s_ * math.cos(b) + UP * math.sin(b), (13, 12, 52), FLAKE, "and that is a little one and he is looking at it", 446, 1130) for m in range(6) for b in [math.tau * m / 6]]
    c = P(40, FY + 16, -830); spin(c, [(0, 46), (30, 74), (34, 80)], "and that is the soup", lambda m, a, i: W.BLUE if i % 3 == 0 else FUR, 28, 11); disc(c + UP * 26, UP, 56, MAN, "and that is the soup", 26, 11)
    # that is the room and those are the pipes and the breath goes up them, and those are the ones that did not work
    PP = "those are the pipes and the breath goes up"
    for g in range(9):
        a = math.radians(14 + 19 * g); c = P(math.cos(a) * 860, FY + 10, math.sin(a) * 850); spin(c, [(0, 84), (90, 84), (120, 40), (420, 40), (430, 64)], PP, lambda m, a_, i: W.BLUE if i % 4 == 0 or m == 3 else FLAKE if g % 2 else MAN, 44, 13); [ball(c + UP * (470 + 56 * m) + X * 14 * math.sin(m * 2 + g), P(1, 0.9, 1) * (30 + 6 * m), FUR if m % 2 else W.BLUE, "and that is the breath", 24, 11, None, None) for m in range(3)]

    floors.lay(w, "floes", FY - 6, "and that is the floor and it is ever so cold", FUR, FLAKE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the rabbit and he wants it back", "and those are his ears", "that is the man and he is not breathing", "and that is his hood", "and that is a little one and he is looking at it", "and that is the soup")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "flake": eye([-60, 160, -1950], [0, 40, 0], 92),
    "rabbit": eye([20, -330, -1850], [40, -540, -720], 50),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Druse", "membrane": "Icicles", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chameleon", "Time", 3), ("Saiga", "Mass", 4), ("Aphrodita", "Charge", 4), ("Bear", "Mass", 2), ("Siskin", "Space", 4))]
HIVES = []
