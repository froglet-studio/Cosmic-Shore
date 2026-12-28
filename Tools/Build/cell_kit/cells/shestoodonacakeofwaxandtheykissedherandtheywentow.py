"""Pucker up. Ow! Who is next?
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "shestoodonacakeofwaxandtheykissedherandtheywentow"
SEED = 4230
NAME = "It Was a Kiss and It Had a Crack in It and They Queued"
DESCRIPTION = "There is a lady and she is standing on a cake, and it is a cake of wax, and she must not get off. And there is a man with a wig, and he is a professor, and he is turning a handle. And there is a glass ball and it is going round and round, and there is a chain, and the end of it is holding her hand. And her hair is getting bigger. And you cannot see anything on her at all, she only looks nice. And the professor says, will any gentleman care to try. And there is a long line and it goes out of the door. And the first one takes off his hat, and he shuts his eyes, and he goes nearer, and nearer, and nearer. And it goes, CRACK. And it is blue. And it was right on the lips. And he sits down on the floor. And he says that he has never felt like that about anybody. And there was a feather, and it flew over all on its own and it stuck on her. And there was a boy, and they hung him up on strings, and he could pick up bits of paper without touching. And there was a spoon, and she held it out and it set fire to the brandy. And her nose itches. And she must not touch it. And there is an old man at the back of the line and he has been round four times."
SUBJECT = "Electric kiss, Venus Electrificata, Georg Bose 1740s, glass globe generator, insulating wax"
ORIGIN = {
    "maker": "a professor who turned a handle",
    "today": "she only looks nice",
    "needs": "a cup of tea, and somebody to hold the cup",
}
SPARK, LADY, GENTS = W.TEAMS


def build(w):
    rod, hd, spin = on(w, "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the glass ball and it goes round and round, and those are the cracks and they are blue
    FY = -800; PS = "those are the cracks and they come out of everything"
    for g in range(11):
        a = math.radians(-24 + 228 * g / 10); el = (0.0, 0.40, 0.0)[g % 3]; d = W.unit(P(math.cos(a), math.sin(a) * 0.82 + 0.10, el)); n_ = Z; s_ = W.unit(np.cross(d, n_)); q = d * 505
        for m in range(6):
            e = 1 if m % 2 else -1; L = 128 + 10 * (m % 3); d2 = W.unit(d + s_ * 0.85 * e); w_ = 98 - 13 * m; fill(w, q + d2 * L * 0.5, W.unit(np.cross(d2, s_ - d2 * (s_ @ d2))), d2, (w_, 14, L * 1.0), SPARK if m % 3 != 2 else W.BLUE, PS, 446, 1130); q = q + d2 * L * 0.94
    PF = "that is the thing it goes round in"
    for e in (-1, 1): tube(w, [P(e * 560, FY + 10, 120), P(e * 600, -420, 60), P(e * 590, -120, 0), P(e * 530, 0, 0)], [52, 34, 30, 40], GENTS, PF, 9, 48, lambda t, k: W.BLUE if k % 5 == 4 else GENTS)
    for r in (300, 252): n = round(math.tau * r / 62); [fill(w, P(-770, -330, 150) + (Z * math.cos(b) + UP * math.sin(b)) * r, Z * math.cos(b) + UP * math.sin(b), -Z * math.sin(b) + UP * math.cos(b), (60 if r == 300 else 34, 16, math.tau * r / n * 0.92), GENTS if g % 6 else W.BLUE, "and that is the wheel and that is the handle", 446, 1130) for g in range(n) for b in [math.tau * g / n]]
    [fill(w, P(-770, -330, 150) + (Z * math.cos(b) + UP * math.sin(b)) * r, X, Z * math.cos(b) + UP * math.sin(b), (26, 24, 54), W.BLUE if m % 2 else GENTS, "and that is the wheel and that is the handle", 446, 1130) for g in range(8) for b in [math.tau * g / 8] for m, r in enumerate((60, 118, 176, 226))]
    # that is the lady, that is the cake and it is wax, and that is her hair and it is getting bigger
    PL = "that is the lady and she must not get off"; c = P(-190, FY + 84, -700); f = W.unit(P(0.45, 0, -1)); spin(P(-190, FY + 6, -700), [(0, 205), (66, 205), (68, 40)], "and that is the cake and it is wax", lambda m, a, i: W.BLUE if m == 0 and i % 3 == 0 else SPARK, 46, 15)
    spin(c, [(0, 178), (110, 150), (240, 58), (330, 66), (352, 40)], PL, lambda m, a, i: W.BLUE if m == 0 or i % 5 == 0 else LADY, 40, 12); h = c + UP * 420; hd(h, 60, f, W.BLUE, LADY, PL)
    for g in range(40):
        q = W.fibonacci(56)[g]; u = P(q[0], abs(q[1]) * 0.9 + 0.2, q[2]); u = W.unit(u)
        if u @ f > 0.62: continue
        [fill(w, h + u * (82 + 38 * m), W.tangent_pair(u)[0], u, (17, 13, 36), LADY if m < 2 else W.BLUE, "and that is her hair and it is getting bigger", 446, 1130) for m in range(3)]
    s_ = np.cross(UP, f); rod(c + s_ * 62 + UP * 310, c + s_ * 190 + UP * 380 + Z * 60, 26, W.BLUE, PL, 38); [fill(w, c + s_ * (200 + 25 * m) + UP * (392 + 44 * m) + Z * (70 + 20 * m), (Z, X)[m % 2], W.unit(UP + X * 0.4), (28, 13, 42), GENTS, "that is the chain and it is holding her hand", 446, 1130) for m in range(5)]
    # that is the first one and he has got his eyes shut, and that was the crack, and those are all the others
    PG = "that is the first one and he has got his eyes shut"; c2 = P(130, FY + 10, -750); f2 = W.unit(P(-0.9, 0, -0.35)); man(w, c2, W.unit(UP - X * 0.18), f2, GENTS, 1.95, ((-0.4, 0.4), (-0.3, 0.3)), 0.2, part=PG); hd(c2 + P(-70, 378, 0), 54, W.unit(f2 - Z * 0.5), W.BLUE, SPARK, PG); [fill(w, c2 + P(-150 - 28 * m, 400 + 24 * (m % 2), -30), Z, W.unit(P(1, 0.9 * (1 if m % 2 else -1), 0)), (16, 12, 40), SPARK, "and that was the crack", 446, 1130) for m in range(3)]
    PQ = "those are all the gentlemen and it goes out of the door"
    for g in range(12): a = math.radians(-36 + 17 * g); R = 800 - 4 * g; c = P(math.cos(a) * R, FY + 10, math.sin(a) * R); f = W.unit(P(math.sin(a), 0, -math.cos(a))); man(w, c, UP, f, (GENTS, SPARK)[g % 2], 1.35, ((0.3, 0.3), (0.2, 0.4)), 0.2, part=PQ); hd(c + UP * 265, 38, f, W.BLUE, LADY, PQ); spin(c + UP * 294, [(0, 62), (2, 38), (70, 40), (72, 6)], PQ, lambda m, a_, i: W.BLUE if m == 0 else GENTS, 28, 11)
    # that is the boy and he is on strings, that is the feather, and that is the brandy
    PB = "that is the boy and they hung him up"; c = P(-560, 330, -420); d = W.unit(P(1, 0.1, -0.4)); tube(w, [c - d * 130, c - d * 40, c + d * 50], [24, 38, 36], LADY, PB, 8, 40, lambda t, k: LADY); hd(c + d * 104 + UP * 8, 36, W.unit(d - Z * 0.8), W.BLUE, GENTS, PB); [rod(c + d * x + UP * 40, c + d * x * 0.6 + UP * 330 + Z * 60, 10, W.BLUE, PB, 40) for x in (-100, 60)]; [rod(c + d * 40 + np.cross(UP, d) * e * 34, c + d * 90 + np.cross(UP, d) * e * 120 - UP * 40, 20, W.BLUE, PB, 34) for e in (-1, 1)]; [fill(w, c + d * (60 + 30 * g) - UP * (120 + 22 * (g % 3)), W.unit(P(math.cos(g), 1, math.sin(g))), X, (26, 9, 26), W.BLUE if g % 2 else SPARK, "and those are the bits of paper", 446, 1130) for g in range(-2, 5)]

    floors.lay(w, "herringbone", FY - 6, "and that is the floor and it is a very good one", LADY, SPARK)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that was the crack", "that is the lady and she must not get off", "that is the first one and he has got his eyes shut", "that is the boy and they hung him up")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "globe": eye([-60, 160, -1950], [0, 20, 0], 92),
    "kiss": eye([-40, -330, -1800], [-40, -560, -700], 48),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Chandeliers", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Artichoke", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cockroach", "Time", 3), ("Squirrel", "Space", 2), ("Casuarius", "Mass", 2), ("Myrmecobius", "Charge", 4), ("Macrotermes", "Charge", 4))]
HIVES = []
