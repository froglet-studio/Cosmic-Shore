"""Hats on. Stand back. Turn the handle. It is GOING.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theysetfiretoadiamondwiththesunandagreatbiglens"
SEED = 4301
NAME = "It Was the Duke's and He Had Only Come to Watch"
DESCRIPTION = "What is a diamond? It is the hardest one, and it goes on for ever. And there was a man in Paris and he said, but does it. And he borrowed one. And there was a garden with a palace in it, and they put a cart there, and it was as big as a ship. And it had got two glass lenses on it, and the big one was taller than a man, and it was full of vinegar. And there was a seat and there were wheels, and you turned a handle and it followed the sun. And they all put on a wig and dark glasses. And they put the diamond in a little dish. And all of the sun went in at the big end, and it came out at the little end, and it was only as big as a pea. And it got on the diamond. And it began to glow! And it got smaller. And there was not any smoke and there was not any ash. And then the dish was empty! And everybody leaned over and they looked in it. And nobody said a word. And he said, it was only coal, ladies and gentlemen, it was a very tidy bit of coal. And the duke said, that was mine. And it had gone up in the air, and they had all been breathing it. And so there is a bit of diamond in the pigeons."
SUBJECT = "Lavoisier 1772 burns a diamond with the great burning lens of Trudaine on a cart in the garden of the Louvre"
ORIGIN = {
    "maker": "a man who wanted to see",
    "today": "it is going",
    "needs": "it has gone",
}
WIG, BRASS, GLASS = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the big lens and all of the sun goes in it, and the core is the diamond
    FY = -800; ax = W.unit(P(0.42, 0.66, -0.4)); sx, sz = W.tangent_pair(ax); at = lambda a, r, o: ax * o + (sx * math.cos(a) + sz * math.sin(a)) * r
    PL = "that is the big lens and it is full of vinegar"
    for r in (60, 134, 208, 282, 356):
        k = max(5, round(math.tau * r / 80))
        for i in range(k):
            a = math.tau * (i + 0.5 * (r % 4 > 1)) / k
            for z in (-1, 1): fill(w, at(a, r, 890 + z * (74 - 62 * (r / 380) ** 2)), W.unit(ax * z + (sx * math.cos(a) + sz * math.sin(a)) * 0.5 * r / 380), sx * math.cos(a) + sz * math.sin(a), (math.tau * r / k * 0.92, 13, 69), W.BLUE if (i * 3 + r) % 7 == 0 else GLASS, PL, 446, 1130)
    PF = "and that is what it sits in"; [fill(w, at(a, 420, 890), sx * math.cos(a) + sz * math.sin(a), -sx * math.sin(a) + sz * math.cos(a), (92, 26, math.tau * 420 / 34 * 0.92), W.BLUE if i % 6 == 0 else BRASS, PF, 446, 1130) for i in range(34) for a in [math.tau * i / 34]]
    PN = "that is the little one and it squashes it up"; [fill(w, at(a, r, 590), ax, sx * math.cos(a) + sz * math.sin(a), (math.tau * r / k * 0.9, 15, 50), BRASS if r > 150 else GLASS if i % 2 else W.BLUE, PN, 446, 1130) for r, k in ((110, 9), (166, 13)) for i in range(k) for a in [math.tau * i / k]]
    # that is the sun, it is going in, and it gets smaller and smaller
    PS = "that is all of the sun and it is going in"
    for i in range(12):
        a = math.tau * i / 12; [fill(w, at(a, 340 - 62 * m * 0.8, 800 - 62 * m), sx * math.cos(a) + sz * math.sin(a), W.unit(ax + (sx * math.cos(a) + sz * math.sin(a)) * 0.8), (52 - 8 * m, 13, 66), BRASS, PS, 446, 1130) for m in range(3)]; [fill(w, at(a, 330, 1000 + 60 * m), sx * math.cos(a) + sz * math.sin(a), ax, (40, 13, 54), W.BLUE if i % 2 else BRASS, PS, 446, 1130) for m in range(2)]
    # that is the little dish, and there is not anything in it
    PD = "that is the dish and there will not be anything in it"; spin(P(0, 0, 0), [(-640, 90), (-600, 60), (-540, 60), (-500, 190), (-400, 330), (-270, 440), (-200, 490)], PD, lambda m, a, i: None if m > 3 and i % 9 == 0 else W.BLUE if m == 5 and i % 2 else BRASS, 62, 15)
    # that is the cart, and it has got wheels and a handle
    PC = "that is the cart and it is as big as a ship"
    for e in (-1, 1): tube(w, [P(e * 560, -700, 340), P(e * 700, -200, 260), P(e * 560 + 160, 260, 60), at(math.pi if e < 0 else 0.0, 450, 890)], [40, 34, 28, 26], WIG, PC, 8, 60, bands=lambda t, i: W.BLUE if int(t * 18) % 5 == 0 else WIG)
    for x, z in ((-760, -130), (760, -130), (-600, 520), (600, 520)):
        c = P(x, -640, z); s = 1 if x > 0 else -1; [fill(w, c + (UP * math.cos(b) + Z * math.sin(b)) * 134, UP * math.cos(b) + Z * math.sin(b), -UP * math.sin(b) + Z * math.cos(b), (54, 24, 134 * math.tau / 16 * 0.92), W.BLUE if i % 4 == 0 else BRASS, "and those are its wheels", 446, 1130) for i in range(16) for b in [math.tau * i / 16]]; [rod(c + (UP * math.cos(b) + Z * math.sin(b)) * 30, c + (UP * math.cos(b) + Z * math.sin(b)) * 116, 13, WIG, "and those are its wheels", 80) for i in range(6) for b in [math.tau * i / 6]]
    # those are the grand people, they have got a wig on and dark glasses, and that is the duke
    PG = "those are the grand people and they have got dark glasses on"
    def grand(c, f, C, k, part):
        f = W.unit(f); s_ = np.cross(UP, f); spin(c, [(0, 100 * k / 1.8), (120 * k / 1.8, 66 * k / 1.8), (240 * k / 1.8, 74 * k / 1.8), (316 * k / 1.8, 34 * k / 1.8)], part, lambda m, a, i: W.BLUE if i % 6 == 0 else C, 40, 13); h = c + UP * 366 * k / 1.8; hd(h, 30 * k, f, W.BLUE, WIG, part, 0.9)
        for e in (-1, 1): [ball(h + s_ * e * 34 * k - UP * (8 + 20 * m) * k, P(11, 11, 11) * k, WIG, part, 9 * k, 11, None, None) for m in range(2)]; fill(w, h + f * 37 * k + s_ * e * 14 * k + UP * 5 * k, f, s_, (17 * k, 13, 22 * k), GLASS, "and those are their glasses", 446, 1130)
    grand(P(-300, FY + 14, -770), P(0.5, 0, -0.8), GLASS, 1.9, "that is the duke and it was his"); grand(P(300, FY + 14, -770), P(-0.5, 0, -0.8), BRASS, 1.8, PG)
    for g, a in enumerate((-16, 24, 66, 114, 156, 196)): a = math.radians(a); grand(P(math.cos(a) * 850, FY + 14, math.sin(a) * 800), P(-math.cos(a), 0, -math.sin(a) - 0.3), (GLASS, BRASS)[g % 2], 1.55, PG)
    PM = "that is the man and he is turning the handle"; c = P(20, FY + 14, -800); f = W.unit(P(0.9, 0, 0.3)); man(w, c, UP, f, GLASS, 1.4, ((1.3, 0.8), (1.1, 0.9)), 0.4, part=PM); hd(c + UP * 275, 42, f, W.BLUE, WIG, PM)

    floors.lay(w, "star", FY - 6, "and that is the garden and it belongs to a palace", WIG, GLASS)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are their glasses", "that is the duke and it was his", "that is the man and he is turning the handle", "that is the little one and it squashes it up")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "lens": eye([-60, 160, -1950], [60, 60, 0], 98),
    "duke": eye([0, -330, -1850], [0, -560, -760], 54),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Druse", "membrane": "Chandeliers", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Solifuge", "Charge", 4), ("Murex", "Time", 4), ("Litocranius", "Space", 4), ("Octopus", "Mass", 4), ("Ceratotherium", "Space", 2))]
HIVES = []
