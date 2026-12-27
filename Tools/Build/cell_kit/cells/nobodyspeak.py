"""A stovetop coffee pot with its sides cut away: the water below, the funnel of grounds round the core, the pipe up the middle, and the coffee coming out of the top like a small dark fountain.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "nobodyspeak"
SEED = 2341
NAME = "Nobody Speak to Him Yet"
DESCRIPTION = "Listen for it. There is water in the bottom and it has nowhere to go but up. The core is packed in the basket with the black sand all round it, not too tight, and the water is going to come through every bit of that at once, looking for a way out, and what comes out at the top is not water any more. There it goes. It bubbles over the little chimney, slowly, like something waking up in a pond, and then all in a rush, and then it coughs. That is when you take it off. Fly round in the upstairs, it is eight walls and a spout, and hold your breath or do not. He is standing there with one sock on. He has got the cup in his hand. He is not ready to be a person. In a minute. Nobody speak to him yet."
ORIGIN = {
    "maker": "a man who watched his neighbour's washing being boiled, and thought of breakfast",
    "today": "ten to six, dark, the small ring at the back",
    "needs": "a fire, a little water with a lid on it, and only one way out",
}
METAL, BEAN, BREW = (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2])
UP = np.array([0.0, 1.0, 0.0])
Y = W.unit([0.13, 0.99, -0.05])
X = W.unit(np.array([0.90, 0.0, 0.43]) - Y * float(np.array([0.90, 0.0, 0.43]) @ Y))
Z = np.cross(X, Y)


def rd(f):
    return X * math.cos(f) + Z * math.sin(f)


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


OPEN = lambda f: 0.75 < (f % math.tau) < 2.45                                # the side that is cut away, towards the pilot


def wall(w, y0, y1, r0, r1, rows, part, colour, cut=True, rim=(0,)):
    """An eight sided wall, in flat facets with a pale line at each corner."""
    for i in range(rows):
        t = (i + 0.5) / rows
        y, r = y0 + (y1 - y0) * t, r0 + (r1 - r0) * t
        lean = (r1 - r0) / (y1 - y0)
        for k in range(8):
            f = math.tau * (k + 0.5) / 8
            d, u = rd(f), np.cross(rd(f), Y)
            half = r * math.tan(math.pi / 8)
            m = max(2, int(round(2 * half / 84)))
            for j in range(m):
                x = (j - (m - 1) / 2) * 2 * half / m
                p = d * r + u * x + Y * y
                if ok(p) and not (cut and OPEN(math.atan2(float(p @ Z), float(p @ X)))):
                    w.part = part
                    w.plate(p, d - Y * lean, Y + d * lean, (2 * half / m * 0.92, 11, abs(y1 - y0) / rows * 0.93), W.BLUE if i in rim or i - rows in rim else colour)


def grounds(w):
    """The basket: a pierced floor, coffee packed round the core in grains, and the funnel's pipe going down into the water."""
    rng = np.random.default_rng(SEED)
    for i in range(330):
        f, y = rng.uniform(0, math.tau), rng.uniform(-210, 200)
        r = rng.uniform(478, 640)
        p = rd(f) * r + Y * y
        if ok(p, 480) and not (OPEN(f) and rng.random() < 0.8):
            z = rng.uniform(24, 42)
            w.part = "grounds"
            w.plate(p, rng.normal(size=3), rng.normal(size=3), (z, z * 0.7, z * 1.25), W.BLUE if i % 9 == 0 else BEAN)
    for y, r1 in ((-250, 660), (250, 660)):                                  # the two sieves
        for r in np.arange(120, r1, 78):
            m = max(6, int(math.tau * r / 76))
            for j in range(m):
                f = math.tau * j / m
                p = rd(f) * r + Y * y
                if ok(p) and (j + int(r / 78)) % 2:
                    w.part = "sieve"
                    w.plate(p, Y, rd(f), (math.tau * r / m * 0.86, 13, 66), W.BLUE if r > 560 else BEAN)
    for i in range(7):
        for j in range(8):
            f = math.tau * j / 8
            p = rd(f) * (86 + max(0, 3 - i) * 30) + Y * (-490 - 62 * i)
            if ok(p):
                w.part = "pipe"
                w.plate(p, rd(f), Y, (52, 12, 58), W.BLUE if i == 6 else BEAN)


def coffee(w):
    """Below, the water with bubbles going up in it; above, the chimney, the fountain rolling over its lip, and the pool with rings."""
    rng = np.random.default_rng(SEED + 1)
    for i in range(150):
        r, f = 47 * math.sqrt(i), i * 2.39996
        p = rd(f) * r + Y * (-700 + 9 * math.sin(r / 30))
        if ok(p) and r < 560:
            w.part = "water"
            w.plate(p, Y, rd(f), (64, 11, 64), W.BLUE if int(r / 90) % 2 else METAL)
    for i in range(60):
        r, f = rng.uniform(170, 540), rng.uniform(0, math.tau)
        c = rd(f) * r + Y * rng.uniform(-960, -720)
        s = rng.uniform(13, 27)
        for d in W.fibonacci(6):
            if ok(c + d * s):
                w.part = "bubble"
                w.plate(c + d * s, d, W.tangent_pair(d)[0], (s * 1.1, 9, s * 1.1), W.BLUE)
    for i in range(5):                                                       # the chimney
        for j in range(8):
            f = math.tau * j / 8
            p = rd(f) * (74 - 5 * i) + Y * (484 + 58 * i)
            if ok(p):
                w.part = "chimney"
                w.plate(p, rd(f), Y, (54 - 3 * i, 13, 54), W.BLUE if i == 4 else METAL)
    for k in range(18):                                                      # the fountain: it rises, rolls, and runs down in ropes
        f = math.tau * k / 18
        pts = []
        for t in np.linspace(0, 1, 13):
            r = 30 + 250 * t ** 1.25
            y = 740 + 170 * math.sin(math.pi * min(1, t * 1.25)) - 330 * t ** 2.3
            pts.append(rd(f + 0.35 * t) * r + Y * y)
        w.part = "fountain"
        w.rod([p for p in pts if ok(p, 470, 1150)], 40, 16, 42, W.BLUE if k % 6 == 0 else BREW, normal=lambda p, f=f: W.unit(rd(f) + Y))
    for i in range(230):
        r, f = 110 + 33 * math.sqrt(i), i * 2.39996
        p = rd(f) * r + Y * (440 + 14 * math.sin(r / 26))
        if ok(p) and r < 610:
            w.part = "pool"
            w.plate(p, Y + rd(f) * 0.4 * math.cos(r / 26), rd(f), (55, 11, 55), W.BLUE if int(r / 82) % 3 == 0 else BREW)
    for i in range(46):
        f, t = rng.uniform(0, math.tau), rng.uniform(0.2, 1)
        p = rd(f) * (150 + 260 * t) + Y * (900 + 90 * t - 260 * t * t)
        if ok(p):
            w.part = "drop"
            w.plate(p, rng.normal(size=3), rd(f) - Y * t, (21, 17, 30), BREW)


def pot(w):
    wall(w, -960, -560, 640, 560, 5, "boiler", METAL, True, (0,))
    wall(w, -330, 330, 700, 700, 8, "ring", METAL, True, (0, -1))
    wall(w, 370, 830, 600, 720, 6, "jug", METAL, True, (-1,))
    for i in range(3):                                                       # the screw between them
        r = 640 + 16 * (i % 2)
        m = 46
        for j in range(m):
            f = math.tau * j / m
            p = rd(f) * r + Y * (-520 + 58 * i + 58 * j / m)
            if ok(p) and not OPEN(f):
                w.part = "thread"
                w.plate(p, rd(f), np.cross(Y, rd(f)), (30, 22, math.tau * r / m * 0.94), W.BLUE)
    for i in range(4):                                                       # the spout, and the handle on the other side
        for s in (-1, 1):
            p = rd(3.05) * (740 + 34 * i) + np.cross(rd(3.05), Y) * s * (96 - 26 * i) + Y * (700 + 46 * i)
            if ok(p):
                w.part = "spout"
                w.plate(p, np.cross(rd(3.05), Y) * s + rd(3.05) * 0.6, Y, (76, 13, 70), METAL)
    pts = [rd(-0.1) * (740 + 270 * math.sin(math.pi * t) ** 0.6) + Y * (760 - 640 * t) for t in np.linspace(0, 1, 16)]
    w.part = "handle"
    w.rod([p for p in pts if ok(p, 470, 1130)], 56, 46, 58, BEAN)
    for k in range(26):                                                      # the ring of blue flame underneath
        f = math.tau * k / 26
        for i in range(2):
            p = rd(f) * (430 - 30 * i) - Y * (1050 - 56 * i)
            if ok(p):
                w.part = "flame"
                w.plate(p, rd(f), Y + rd(f) * 0.4, (34 - 14 * i, 14, 54), W.BLUE)


def build(w):
    pot(w)
    coffee(w)
    grounds(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "chimney", "fountain", "pipe", "spout", "handle", "thread", "jug", "ring", "boiler", "sieve", "pool", "water", "grounds", "bubble", "drop", "flame")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


_f = rd(1.6)
SHOTS = {
    "whole": eye(_f * 1090 + Y * 120, Y * 20, 118),
    "fountain": eye(_f * 640 + Y * 930 + rd(0.2) * 120, Y * 660, 100),
    "below": eye(_f * 760 - Y * 640, Y * -520, 104),
    "outside": eye(rd(4.4) * 1080 + Y * 260, [0, 0, 0], 114),
}
PARTS = {"nucleus": "Teacups", "membrane": "Bunting", "cytoplasm": ("Teatime", "layers"), "sky": "Winterroom"}
FLORA = [
    {"species": "Banksia", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Starling", "Time", 4), ("Raccoon", "Mass", 3), ("Firefly", "Charge", 4), ("Moth", "Space", 4))]
HIVES = []
