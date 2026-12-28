"""Not in the house! NOT in the house! Get the bucket!
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyopenedthetinandthelandlordmovedout"
SEED = 4209
NAME = "It Went Up on the Roof and Nobody Could Ever Get It Off"
DESCRIPTION = "It is a tin of fish, and it is round like a ball, and it should be flat. And it is from Sweden, and it is herring, and it is sour, and they put it in when it is not ready, and it goes on, inside the tin, for a year, and it makes gas, and the lid goes up like a hat. And you have to open it outside. And you put it under the water in a bucket, or it squirts. And it is the worst smell that there is, some people in Japan measured it, and it won. And the birds go. And there was a man in Germany and he opened one on the stairs where he lived, and he tipped the juice down, and the landlord said, get out. And they went to a judge, and the judge said, that is not a good reason. And so the landlord brought a tin and he opened it in the court. And the judge said, oh. Oh, I see. And he could go. And they are not allowed on an aeroplane, because they might go off. And somebody found one in the roof of his hut and it had been there for twenty-five years, and it was as round as a football, and it was pushing the roof up, and a special man came from Sweden with a long stick. And they stood behind a wall. And you have it with a potato. And some people say, mmm."
SUBJECT = "Surstromming, fermented Baltic herring, bulging tin, Cologne eviction court case 1981, bomb squad cabin"
ORIGIN = {
    "maker": "the fish, it has been in there a year",
    "today": "psssss, NOT in the house, oh, flap flap",
    "needs": "a potato to go with it",
}
PEOPLE, LID, TIN = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    hd = on(w, "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the tin, it should be flat and it is round like a ball, the core is the fish, that is the lid and it has gone up like a hat, and that is the smell
    FY = -800; PT5 = "that is the tin and it should be flat"
    for r in range(11):
        y = -500 + 82 * r; R = 560 + 190 * math.cos((r - 4.5) / 6.0 * math.pi / 2) ** 0.8; n = int(math.tau * R / 88)
        for i in range(n):
            a = math.tau * (i + 0.5 * (r % 2)) / n; q = P(math.cos(a) * R, y, math.sin(a) * R)
            if (math.sin(a) < -0.62 and -300 < y < 300) or not 505 < np.linalg.norm(q) < 1080: continue
            fill(w, q, W.unit(P(math.cos(a), 0.12 * (r - 4.5), math.sin(a))), W.unit(P(-math.sin(a), 0, math.cos(a))), (77, 16, math.tau * R / n * 0.92), W.BLUE if r in (0, 10) else LID if r in (3, 6) else TIN, PT5, 446, 1130)
    PL = "that is the lid and it went up like a hat"; lc = P(330, 740, 130); ln = W.unit(P(0.5, 1, -0.55)); u1 = W.tangent_pair(ln)[0]; u2 = np.cross(ln, u1)
    for (R, n) in ((40, 4), (118, 9), (200, 15), (282, 21), (352, 26)): [fill(w, lc + (u1 * math.cos(b) + u2 * math.sin(b)) * R + ln * (70 * (1 - (R / 352) ** 2)), W.unit(ln + (u1 * math.cos(b) + u2 * math.sin(b)) * R / 500), u2 * math.cos(b) - u1 * math.sin(b), (74, 16, math.tau * R / n * 0.9), W.BLUE if R == 200 else LID, PL, 446, 1130) for g in range(n) for b in [math.tau * (g + 0.5) / n] if 510 < np.linalg.norm(lc + (u1 * math.cos(b) + u2 * math.sin(b)) * R) < 1080]
    PS = "that is the smell and it is the worst one there is"
    for j in range(8):
        a0 = math.tau * j / 8 + 0.3; ps = [P(math.cos(a0 + 0.22 * math.sin(0.9 * g + j)) * (430 + 66 * g), 420 + 62 * g - 9 * g * g, math.sin(a0 + 0.22 * math.sin(0.9 * g + j)) * (430 + 66 * g)) for g in range(9)]; ps = [p for p in ps if 560 < np.linalg.norm(p) < 1060]
        if len(ps) > 3: tube(w, ps, [54 - 4 * g for g in range(len(ps))], PEOPLE if j % 2 else LID, PS, 6, 62, lambda t, k: W.BLUE if k % 5 == 0 else PEOPLE if j % 2 else LID, th=13)
    # that is the man with the opener, that is the landlord and he said get out, that is the judge and he said oh, and those are the birds going
    PM = "that is the man and he did it on the stairs"; c = P(-300, FY + 10, -720); f = W.unit(P(0.9, 0, -0.4)); man(w, c, UP, f, PEOPLE, 1.8, ((0.9, 1.2), (0.9, 1.4)), 0.2, part=PM); hd(c + UP * 352, 50, f, W.BLUE, LID, PM, False); q = c + f * 170 + UP * 130; [fill(w, q + P(math.cos(b), 0, math.sin(b)) * 52 + UP * (26 * g), P(math.cos(b), 0, math.sin(b)), UP, (36, 14, 25), W.BLUE if g else TIN, PM, 446, 1130) for g in (0, 1) for n in range(8) for b in [math.tau * n / 8]]
    PN = "that is the landlord and he said get out"; c = P(90, FY + 10, -800); f = P(-0.9, 0, -0.44); man(w, c, UP, W.unit(f), LID, 1.7, ((0.9, 1.9), (0.9, 2.9)), 0.0, part=PN); hd(c + UP * 333, 48, W.unit(f), W.BLUE, PEOPLE, PN, False)
    PJ = "that is the judge and he said oh"; c = P(400, FY + 10, -640); f = W.unit(P(-0.7, 0, -0.7)); [fill(w, c + f * 70 + np.cross(UP, f) * (g - 1) * 88 + UP * (50 + 88 * r), f, UP, (83, 40, 83), W.BLUE if r == 1 else TIN, PJ, 446, 1130) for g in range(3) for r in range(2)]; man(w, c + UP * 90 - f * 30, UP, f, PEOPLE, 1.6, ((0.8, 2.6), (0.8, 2.6)), 0.0, part=PJ); hd(c + UP * 403 - f * 30, 48, f, W.BLUE, W.BLUE, PJ, True)
    PB = "those are the birds and they are going"
    for i in range(16):
        a = math.radians(-30 + 240 * ((i * 0.7549) % 1)); R = 850 + 130 * ((i * 0.5698) % 1); y = -80 + 560 * ((i * 0.317) % 1); q = P(math.cos(a) * R, y, math.sin(a) * R)
        if np.linalg.norm(q) > 1050: continue
        o = W.unit(P(math.cos(a), 0.3, math.sin(a))); s_ = W.unit(np.cross(UP, o)); fill(w, q, s_, o, (26, 26, 74), PEOPLE, PB, 446, 1130); [fill(w, q + s_ * e * (30 + 44 * g) + UP * (10 + 22 * g), W.unit(UP - s_ * e * 0.5), s_, (40 - 10 * g, 11, 48), W.BLUE if g else PEOPLE, PB, 446, 1130) for e in (-1, 1) for g in (0, 1)]

    for i in range(9):
        a = math.radians(20 + (160 - (20)) * i / max(1, 9 - 1)); c = P(math.cos(a) * 760, FY + 10, math.sin(a) * 760); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (PEOPLE, LID)[i % len((PEOPLE, LID))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.4, ((0.9, 2.4), (0.9, 2.4)), 0.15, part="those are the ones behind the wall"); hd(c + UP * 1.4 * 196, 27 * 1.4, W.unit(f + UP * 0.3), W.BLUE, (PEOPLE, LID)[(i + 1) % len((PEOPLE, LID))], "those are the ones behind the wall", i % 3 == 0)

    floors.lay(w, "rays", FY - 6, "that is the yard and it has to be outside", LID, PEOPLE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the man and he did it on the stairs", "that is the landlord and he said get out", "that is the judge and he said oh", "that is the lid and it went up like a hat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tin": eye([-60, 160, -1950], [0, 60, 0], 92),
    "stairs": eye([0, -350, -1980], [0, -600, -720], 50),
    "side": eye([-1300, 750, -1350], [0, 60, 0], 80),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Festmasks", "cytoplasm": ("Feather", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dachshund", "Space", 4), ("WeaverBird", "Charge", 4), ("Dryocopus", "Mass", 4), ("CombJelly", "Time", 4), ("Isopod", "Charge", 3))]
HIVES = []
