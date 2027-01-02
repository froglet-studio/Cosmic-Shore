"""One, two, up you go, hiss, pop. Next.
"""
import math

import numpy as np

from figures import fill, man, on, sit, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thereareonlyfivementhatlightthelampsatnight"
SEED = 4219
NAME = "If He Has Got a Cold Then Your Street Is a Bit Late"
DESCRIPTION = "It is a big city and it is all electric, and it is so bright that you cannot see any stars. And there are fifteen hundred lamps, and they are not electric. And they are gas, and there is a tiny clock in each one, and somebody has to wind it up. And there are five of them, five men, and that is all of the men there are. And one has got a ladder, and one has got a motorbike with a ladder on, and he goes round, and he leans it on the bar, that is what the bar is for, and up he goes. And he gives the little white sock a poke and it goes, pop. And it is not like the other light. It is like butter. And there is one that is in front of a palace, and there is one that runs on smells, and it is out of the drains, and it has never gone out. And there is one that a car keeps hitting. And in the war they put them all out, and then one night they lit them all again, and everybody stood in the street and did not say anything. And the moths like them the best. And they wanted to change them. And people said, no you do not. And there is a lady, and she waits at the window, and when hers comes on she says, there he is, and she draws the curtains."
SUBJECT = "London's last gas lamps and the five lamplighters, mantles, winding the clocks, sewer gas lamp"
ORIGIN = {
    "maker": "five men and that is all of the men",
    "today": "a ladder on a motorbike",
    "needs": "somebody at the window",
}
WINGS, LAMP, MEN = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the biggest moth there is, he has come about the lamps, and the core is where he is warm
    FY = -800; PW = "those are his wings and they are the same both sides"
    for e in (-1, 1):
        for r in range(10):
            u = 512 + 60 * r; k = round(math.radians(150) * u / 60)
            for i in range(k):
                a = -68 + 150 * (i + 0.5) / k; top = a > -8; L = 1075 - 0.16 * (a - 38) ** 2 if top else 900 - 0.30 * (a + 36) ** 2; L += 26 * math.cos(math.radians(a * 24))
                if u > L or abs(a + 8) < 2.2: continue
                b = math.radians(a); d = P(e * math.cos(b), math.sin(b), 0); q = d * u + Z * (40 + 0.12 * (u - 500)); c = 38 if top else -36; k_ = math.hypot(u - (800 if top else 700), math.radians(a - c) * u)
                C = W.BLUE if k_ < 48 else LAMP if k_ < 108 else MEN if k_ < 165 else W.BLUE if u > L - 62 else LAMP if abs(k_ - 290) < 30 else WINGS
                fill(w, q, W.unit(P(e * -0.12, 0, -1)), d, (math.radians(150) * u / k * 0.92, 11, 56), C, PW, 446, 1130)
    PB = "and that is his fur and he is ever so soft"
    tube(w, [P(0, -430, 0), P(0, -540, -40), P(0, -640, -110), P(0, -710, -190)], [150, 130, 90, 40], WINGS, PB, 12, 52, lambda t, k: W.BLUE if round(t * 8) % 2 else WINGS, th=14)
    for e in (-1, 1):
        pts = [P(e * (90 + 60 * g + 6 * g * g), 505 + 78 * g - 4 * g * g, -90 - 22 * g) for g in range(7)]; tube(w, pts, [15] * 7, MEN, "and those are his feathers and he smells with them", 6, 40, lambda t, k: MEN)
        for g in range(1, 7):
            for s_ in (-1, 1): d = W.unit(P(s_ * 0.9, 0.35, 0)); [fill(w, pts[g] + d * (30 + 32 * m), Z, d, (13, 13, 30), W.BLUE if m == 1 else MEN, "and those are his feathers and he smells with them", 446, 1130) for m in range(3 if g < 5 else 2)]
    # those are the lamps, there is a man on each of the five, and there is a clock in every one
    PL = "those are the lamps and there is a clock in each one"; PM = "and those are the men and there are only five"
    for g in range(9):
        a = math.radians(-144 + 36 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-math.sin(a), 0, math.cos(a)); c = o * 790 + UP * FY; H = 330 if o[2] < -0.3 else 470
        for m in range(round(H / 46)): fill(w, c + UP * (28 + 46 * m), o, UP, (46 if m < 2 else 25, 46 if m < 2 else 25, 43), MEN, PL, 446, 1130)
        h = c + UP * (H + 20); [fill(w, h + UP * (32 + 0) + (o * math.cos(b) + s_ * math.sin(b)) * 50, W.unit(o * math.cos(b) + s_ * math.sin(b) - UP * 0.3), UP, (62, 10, 78), W.BLUE if m % 2 else LAMP, PL, 446, 1130) for m in range(4) for b in [math.tau * m / 4]]; [fill(w, h + UP * (86 + 24 * m), UP, s_, (124 - 40 * m, 20, 124 - 40 * m), LAMP, PL, 446, 1130) for m in range(3)]; ball(h + UP * 30, P(21, 32, 21), W.BLUE, PL, 17, 10, None, None); fill(w, c + UP * (H - 44), o, s_, (20, 18, 150), MEN, PL, 446, 1130)
        if g % 2 == 0:
            f = -s_; r0 = c + s_ * 200; r1 = c + s_ * 46 + UP * (H - 20)
            for e in (-1, 1): rod(r0 + o * e * 30 + UP * 10, r1 + o * e * 30, 14, W.BLUE, PM, 50)
            for m in range(7): fill(w, r0 + (r1 - r0) * (m + 0.5) / 7, W.unit(np.cross(o, r1 - r0)), o, (13, 13, 52), W.BLUE, PM, 446, 1130)
            q = r0 + (r1 - r0) * 0.42 + s_ * 40; man(w, q, UP, f, WINGS if g % 4 else LAMP, 1.15, ((1.0, 0.9), (0.8, 0.5)), 0.2, part=PM); hd(q + UP * 226, 33, W.unit(f + UP * 0.4), W.BLUE, MEN, PM); [fill(w, q + UP * (254 + 16 * m) + f * (18 - 18 * m), UP, f, (60 - 18 * m, 13, 76 - 34 * m), MEN, PM, 446, 1130) for m in range(2)]
    # that is the motorbike and the ladder goes on the side, and that is the lady at the window
    PK = "and that is the motorbike and it has got a ladder on"; c = P(-90, FY + 78, -775); f = W.unit(P(1, 0, -0.12)); s_ = np.cross(UP, f)
    for e in (-1, 1):
        for g in range(14): b = math.tau * g / 14; o = f * math.cos(b) + UP * math.sin(b); fill(w, c + f * e * 125 + o * 62, o, np.cross(s_, o), (26, 20, 26), MEN, PK, 446, 1130); fill(w, c + f * e * 125 + o * 34, s_, o, (8, 10, 38), W.BLUE, PK, 446, 1130) if g % 2 else None
    tube(w, [c + f * -120 + UP * 60, c + f * -30 + UP * 90, c + f * 60 + UP * 104, c + f * 118 + UP * 40], [22, 32, 36, 18], LAMP, PK, 7, 36, lambda t, k: LAMP); rod(c + f * 118 + UP * 40, c + f * 86 + UP * 168, 17, W.BLUE, PK, 32); [fill(w, c + UP * (30 + 0 * e) - s_ * 54 + UP * e * 24, s_, f, (13, 13, 400), W.BLUE, PK, 446, 1130) for e in (-1, 1)]; [fill(w, c + UP * 30 - s_ * 54 + f * (50 * m - 175), s_, UP, (12, 12, 40), W.BLUE, PK, 446, 1130) for m in range(8)]
    sit(w, c + f * -40 + UP * 126, f, WINGS, 1.0, ((1.0, 0.5), (1.0, 0.5)), PK); hd(c + f * -30 + UP * 262, 34, W.unit(f - Z * 0.8), W.BLUE, MEN, PK)
    PQ = "that is the lady at the window and she said there he is"; c = P(660, FY + 40, -470); n_ = W.unit(P(-0.5, 0, -1)); s_ = np.cross(UP, n_)
    for i in range(7):
        for j_ in range(9): fill(w, c + s_ * (i - 3) * 50 + UP * (j_ * 48), n_, UP, (47, 26, 45), MEN if (i + j_ // 2) % 3 else WINGS, PQ, 446, 1130) if not (1 <= i <= 5 and 3 <= j_ <= 7) else None
    hd(c + UP * 250 + n_ * 14, 48, n_, W.BLUE, WINGS, PQ, 0.7); spin(c + UP * 130 + n_ * 10, [(0, 72), (70, 46)], PQ, lambda m, a, i: LAMP, 30, 11); [fill(w, c + s_ * e * (112 - 5 * m) + UP * (165 + 47 * m) + n_ * 18, n_, UP, (46 + 5 * m, 13, 44), LAMP, PQ, 446, 1130) for e in (-1, 1) for m in range(5)]

    floors.lay(w, "scales", FY - 6, "and that is the street and it is all cobbles", LAMP, MEN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the motorbike and it has got a ladder on", "that is the lady at the window and she said there he is", "and those are the men and there are only five")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "moth": eye([-60, 160, -1950], [0, 40, 0], 92),
    "bike": eye([-60, -420, -1800], [-60, -600, -740], 44),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Campfires", "membrane": "Buoys", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "PaperLantern", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Hedgehog", "Mass", 3), ("Orthocone", "Space", 4), ("Flittermouse", "Space", 3), ("Ailurus", "Charge", 4))]
HIVES = []
