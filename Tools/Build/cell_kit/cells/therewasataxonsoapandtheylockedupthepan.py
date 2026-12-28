"""What is the matter with your neck? It is the tax.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "therewasataxonsoapandtheylockedupthepan"
SEED = 4215
NAME = "They Were All a Bit Smelly and It Was the Law"
DESCRIPTION = "There was a tax, and it was on the soap. And so soap was ever so dear, and one bit was the same as your dinner. And the soap man was not allowed to make it at night, because he might not say. And so every evening a man came with a hat and a very big key, and he put a lid on the soap pan, and he locked it. And in the morning he came back and he undid it. And there was a boy and he had a neck, and you could have grown a cabbage on it. And there was a posh lady, and she smelled of roses, and under the roses she smelled of lady. And people got it from over the sea, in the dark, in a barrel that said herrings. And you washed with it and then the cats came. And there was a man who made speeches, and he said, let us have it off. And everybody said, hear hear, from the other side of the room. And it was a hundred and fifty years. And then they stopped it. And everybody bought a bit on the same day. And the whole town had a bath, and the river went white, and the bubbles came up over the bridge. And the boy looked in the mirror. And he said, who is that."
SUBJECT = "English soap tax 1712 to 1853, excise officers locking the soap pans at night, smuggled soap"
ORIGIN = {
    "maker": "a tax that was on being clean",
    "today": "a neck that you could grow a cabbage on",
    "needs": "a wash, all on the same day",
}
IRON, SOAP, MEN = W.TEAMS


def build(w):
    ball, hd, spin = on(w, "ball", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the pan they made it in, the core is all the soap, and that is the lid and it is locked
    FY = -800
    spin(P(0, 0, 0), [(-700, 330), (-600, 520), (-400, 660), (-190, 730)], "that is the pan and it is all soap in there", lambda m, a, i: IRON if m < 2 or i % 9 else W.BLUE, 62, 11)
    spin(P(0, 0, 0), [(-170, 700), (-170, 800)], "that is the pan and it is all soap in there", lambda m, a, i: IRON, 50, 13)
    tl = W.unit(P(0.10, 1, 0.12)); spin(P(20, 560, 0), [(0, 760), (90, 700), (170, 520), (215, 330), (235, 70)], "that is the lid and a man puts it on every night", lambda m, a, i: W.BLUE if m == 1 and i % 6 == 0 else IRON, 62, 11, ax=tl)
    tube(w, [P(-130, 790, 0), P(-100, 900, 0), P(0, 940, 0), P(100, 900, 0), P(130, 800, 0)], [30] * 5, IRON, "that is the lid and a man puts it on every night", 7, 50, lambda t, k: IRON)
    PC = "those are the chains and they go all the way round"
    for g in range(7):
        a = math.radians(-35 + 250 * g / 6); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-math.sin(a), 0, math.cos(a))
        for n in range(12):
            y = -120 + 56 * n; q = o * (800 - 1.5 * n) + UP * y; d = s_ if n % 2 else o
            for e in (-1, 1): fill(w, q + d * e * 20, np.cross(d, UP), UP, (14, 14, 60), MEN if g % 2 else W.BLUE, PC, 446, 1130)
    # that is the padlock, and all of that is the bubbles
    c = P(0, -330, -800); PL = "that is the padlock and it is as big as a door"; [fill(w, c + X * (i - 2) * 46 + UP * (j_ - 1.5) * 46, Z, UP, (42, 44, 42), W.BLUE if (i == 2 and j_ in (1, 2)) else MEN, PL, 446, 1130) for i in range(5) for j_ in range(4)]; tube(w, [c + P(-70, 100, 0), c + P(-70, 175, 0), c + P(0, 225, 0), c + P(70, 175, 0), c + P(70, 100, 0)], [17] * 5, IRON, PL, 6, 36, lambda t, k: W.BLUE)
    PB = "and those are the bubbles and one has got a man in it"
    for i in range(46):
        a = i * W.GOLDEN; t = (i * 0.7549) % 1; r = 520 + 130 * ((i * 0.5698) % 1); y = -110 + 560 * t ** 1.4
        if math.sin(a) < -0.35 and y > -60: continue
        R = 40 + 46 * ((i * 0.37) % 1); ball(P(math.cos(a) * r, y, math.sin(a) * r), P(R, R, R), SOAP, PB, 25, 9, lambda v, i=i: W.BLUE if v[1] > 0.72 else SOAP, None)
    # that is the man and that is the key, that is the boy and that is his neck, that is the posh lady
    c = P(-600, FY + 10, -560); f = W.unit(P(0.6, 0, -0.8)); man(w, c, UP, f, MEN, 2.0, ((0.9, 0.3), (0.1, 0.3)), 0.2, part="that is the man with the key"); h = c + UP * 392; hd(h, 54, f, W.BLUE, IRON, "that is the man with the key"); spin(h + UP * 42, [(0, 88), (2, 50), (90, 56)], "that is the man with the key", lambda m, a, i: SOAP if m == 1 and i % 2 else MEN, 28, 12)
    k0 = c + f * 120 + UP * 260 + np.cross(UP, f) * -60; PK = "and that is the key"; [fill(w, k0 + UP * (36 * n - 150), f, UP, (26, 26, 34), W.BLUE if n % 3 == 0 else SOAP, PK, 446, 1130) for n in range(9)]; [fill(w, k0 + UP * 200 + (X * math.cos(b) + UP * math.sin(b)) * 58, Z, -X * math.sin(b) + UP * math.cos(b), (26, 24, 38), SOAP, PK, 446, 1130) for g in range(9) for b in [math.tau * g / 9]]; [fill(w, k0 + X * (32 + 26 * g) + UP * (-140 + 46 * j_), Z, UP, (24, 22, 30), SOAP, PK, 446, 1130) for g in range(2) for j_ in range(2)]
    c = P(470, FY + 10, -650); f = W.unit(P(-0.35, 0, -1)); PY = "that is the boy and that is his neck"; man(w, c, UP, f, SOAP, 1.4, ((0.1, 0.3), (0.1, 0.3)), 0.0, part=PY); hd(c + UP * 285, 48, f, W.BLUE, IRON, PY)
    for g in range(7): b = math.tau * g / 7; fill(w, c + UP * 232 + (X * math.cos(b) + Z * math.sin(b)) * 40, X * math.cos(b) + Z * math.sin(b), W.unit(UP + (X * math.cos(b) + Z * math.sin(b)) * 0.8), (30, 10, 34), IRON if g % 2 else MEN, "and that is the cabbage", 446, 1130)
    c = P(730, FY + 10, -380); f = W.unit(P(-0.6, 0, -1)); PQ = "that is the posh lady and she smells of roses"; spin(c, [(0, 130), (150, 60), (230, 48)], PQ, lambda m, a, i: MEN if i % 4 else W.BLUE, 34, 11); hd(c + UP * 280, 44, f, W.BLUE, SOAP, PQ, 0.8); [ball(c + UP * 330 + P(26 * e, 12, 0), P(24, 20, 24), IRON if e else MEN, PQ, 17, 9, None, None) for e in (-1, 0, 1)]
    for g in range(5):
        a = math.radians(20 + 38 * g); c = P(math.cos(a) * 800, FY + 6, math.sin(a) * 700); spin(c, [(0, 62), (60, 78), (120, 62), (120, 10)], "those are the barrels and they say herrings", lambda m, a_, i: IRON if m == 2 else W.BLUE if i % 5 == 0 else MEN, 34, 11)

    floors.lay(w, "bricks", FY - 6, "and that is the floor and somebody has been washing it", SOAP, MEN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the padlock and it is as big as a door", "that is the man with the key", "and that is the key", "that is the boy and that is his neck", "and that is the cabbage")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pan": eye([-60, 160, -1950], [0, 0, 0], 92),
    "boy": eye([420, -380, -1700], [450, -560, -620], 42),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Cauldron", "membrane": "Gaslights", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Papyrus", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hydrochoerus", "Space", 4), ("Cygnus", "Charge", 4), ("Gerris", "Time", 4), ("Egret", "Mass", 4), ("Backswimmer", "Time", 3))]
HIVES = []
