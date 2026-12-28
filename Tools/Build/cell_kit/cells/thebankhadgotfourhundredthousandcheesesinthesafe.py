"""Not that one, it has only been in for a year. Shut the door.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thebankhadgotfourhundredthousandcheesesinthesafe"
SEED = 4359
NAME = "They Broke In and They Did Not Take Any Money"
DESCRIPTION = "And there is a man who makes a cheese and it is as big as a car wheel. And you can not sell it yet. It has got to sit there for two years and think. And he has got to pay the milk lady now. And so he goes to the bank. And they say, what have you got. And he says, I have got a cheese. And they say, all right! And they take it, and they give him the money, and they put it in the safe. And it is a safe as big as a cathedral. And there are four hundred thousand of them, and they go up to the ceiling. And there is somebody who turns them over, and there is somebody who gives them a brush. And there is an old man with a little silver hammer, and he hits them and he listens. And if it says tock then it is good, and if it says tuck there is a hole in it. And he has done it for all his life and he can hear a hole as big as a pea. And there was a robber! And he had a lorry. And he dug a tunnel. And he had five hundred and seventy away before they stopped him. And they smelled him coming. And if the man does not pay it back then the bank has got a cheese. And I want to put my money in there."
SUBJECT = "Credito Emiliano takes Parmesan cheese as security for loans, vaults of 440000 wheels, a tester with a hammer, Italy"
ORIGIN = {
    "maker": "a man who has to pay the milk lady now",
    "today": "a safe as big as a cathedral",
    "needs": "an old man with a little silver hammer",
}
CHEESE, SHELF, SAFE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    rod, disc, hd, spin = on(w, "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is one of them and it is as big as a car wheel, and somebody has had a bit, and the core is what he is listening to
    FY = -800; PC = "that is the cheese and it has got to sit and think"; PR = "and that is the outside of it and it has got dots on"; PS = "those are the shelves and they go up to the ceiling"
    for k in range(5):
        r = 500 + 66 * k; n = round(math.tau * r / 76)
        for i in range(n):
            a = math.tau * (i + 0.5 * (k % 2)) / n; dg = math.degrees(a) % 360
            if 28 < dg < 62: continue
            q = P(math.cos(a) * r, math.sin(a) * r, 30); fill(w, q, P(0, 0, -1), P(math.cos(a), math.sin(a), 0), (math.tau * r / n * 0.93, 20, 62), W.BLUE if (i * 5 + k * 7) % 13 == 0 else CHEESE, PC, 446, 1130) if q[1] > -690 else None
    for i in range(52):
        a = math.tau * (i + 0.5) / 52
        if 26 < math.degrees(a) < 64: continue
        [fill(w, P(math.cos(a) * 818, math.sin(a) * 818, 60 + 76 * m), P(math.cos(a), math.sin(a), 0), Z, (90, 18, 72), W.BLUE if (i + m) % 3 == 0 else SHELF, PR, 446, 1130) for m in range(3)] if math.sin(a) * 818 > -690 else None
    for u, dg in ((0, 28), (1, 62)): a = math.radians(dg); d = P(math.cos(a), math.sin(a), 0); [fill(w, d * (505 + 66 * k) + Z * (60 + 74 * m), P(-d[1], d[0], 0), d, (70, 16, 62), W.BLUE if k == 4 else CHEESE, "and that is where somebody has had a bit", 446, 1130) for k in range(5) for m in range(3)]
    # those are all the rest and that is the door
    for g in range(11):
        a = math.radians(-14 + 20.8 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); c = o * 830 + UP * (FY + 14)
        for m in range(4): [fill(w, c + UP * (20 + 150 * m) + s_ * u * 66, UP, s_, (90, 14, 124), SHELF, PS, 446, 1130) for u in (-1, 1)]; [spin(c + UP * (32 + 150 * m) + s_ * u * 66, [(0, 58), (62, 58)], "and those are the other four hundred thousand", lambda q, a_, i, m=m, g=g: W.BLUE if i % 4 == 0 else CHEESE if (g + m) % 3 else SAFE, 44, 12) for u in (-1, 1) if m < 3]
    # that is the old man with the hammer, and that is the robber and he has come up out of a hole
    PM = "that is the old man and he can hear a hole"; c = P(-260, FY + 14, -720); f = W.unit(P(0.9, 0, -0.3)); man(w, c, UP, f, SAFE, 1.9, ((0.9, 1.4), (1.1, 1.5)), 0.0, part=PM); hd(c + UP * 372, 54, f, W.BLUE, SHELF, PM); PK = "and that is his little silver hammer and it says tock"; rod(c + P(150, 260, -60), c + P(200, 370, -70), 13, W.BLUE, PK, 40); rod(c + P(160, 384, -76), c + P(250, 350, -70), 25, W.BLUE, PK, 40)
    PT0 = "that is the one that he is doing"; c = P(20, FY + 14, -730); spin(c, [(0, 100), (120, 100)], PT0, lambda m, a, i: SHELF if i % 2 else W.BLUE, 48, 14); spin(c + UP * 134, [(0, 118), (96, 118)], PT0, lambda m, a, i: W.BLUE if i % 5 == 0 else CHEESE, 50, 14); disc(c + UP * 238, UP, 112, CHEESE, PT0, 44, 14)
    PQ = "and that is the robber and you can smell him coming"; c = P(370, FY + 14, -640); [fill(w, c + P(math.cos(b) * 118, 14, math.sin(b) * 118), W.unit(UP + P(math.cos(b), 0, math.sin(b)) * 0.6), P(-math.sin(b), 0, math.cos(b)), (52, 16, 66), SAFE if m % 2 else SHELF, PQ, 446, 1130) for m in range(10) for b in [math.tau * m / 10]]; f = W.unit(P(-0.7, 0.1, -0.7)); spin(c + UP * 16, [(0, 80), (90, 66), (120, 34)], PQ, lambda m, a, i: W.BLUE if m == 0 and i % 2 else SAFE, 34, 12); hd(c + UP * 178, 54, f, W.BLUE, SAFE, PQ); fill(w, c + UP * 186 + f * 62, f, X, (24, 12, 84), SAFE, PQ, 446, 1130); spin(c + P(-128, 60, -50), [(0, 58), (54, 58)], PQ, lambda m, a, i: W.BLUE if i % 4 == 0 else CHEESE, 38, 12)

    floors.lay(w, "lattice", FY - 6, "and that is the floor of the bank", SAFE, SHELF)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is where somebody has had a bit", "and that is his little silver hammer and it says tock", "that is the one that he is doing", "that is the old man and he can hear a hole", "and that is the robber and you can smell him coming")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cheese": eye([-60, 160, -1950], [0, 80, 0], 98),
    "hammer": eye([0, -330, -1850], [-20, -580, -700], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Nautilus", "membrane": "Planets", "cytoplasm": ("Grain", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cockroach", "Time", 3), ("Musca", "Mass", 4), ("Mouse", "Mass", 4), ("Raphus", "Space", 4), ("Gallus", "Charge", 4))]
HIVES = []
