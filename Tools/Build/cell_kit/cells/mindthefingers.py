"""Castanets going: two pairs of round shells hinged with cord, one pair wide open on the core and the other snapped shut, the ribbons flying, and the sound in broken rings.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "mindthefingers"
SEED = 2269
NAME = "One Is Always a Bit Higher"
DESCRIPTION = "Ta. Ria. Ria. Pi. The core is in the big ones, which are the ones for the left hand, and they are called the man, and they only do the easy part. The small ones are the woman, and they do all the rest of it. They are a hollow piece of chestnut each, no more than that, two halves and a bit of cord that goes round the thumb, and they want to be open. That is the whole of the trick, they fly open by themselves, all that you do is say no. Go in quickly while they are apart. You can see right into the cup and how it was scooped out. Now. Now. It is so dry it makes you thirsty. Upstairs somebody has started banging with a broom, and she has not noticed that he is in time. One is always a bit higher than the other."
ORIGIN = {
    "maker": "a tree that has the same name as they do, very nearly",
    "today": "the fourth floor, in the summer, all the windows open",
    "needs": "two hollow things that cannot wait to be apart, and four fingers that will not have it",
}
WOOD, RIBBON, SHELL = (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def shell(w, hinge, down, out, R, colour):
    """One half: a round cup, thick at the lip, flat face turned to -out, two ears at the hinge. The cup hangs from the hinge along `down`."""
    down, out = W.unit(down), W.unit(out)
    out = W.unit(out - down * float(out @ down))
    side = np.cross(down, out)
    c = hinge + down * R * 1.12
    rows = 8
    for i in range(rows):
        t0, t1 = i / rows * 1.45, (i + 1) / rows * 1.45
        t = (t0 + t1) / 2
        r = R * math.cos(t)
        m = max(6, int(math.tau * r / 74))
        for j in range(m):
            f = math.tau * (j + 0.5 * (i % 2)) / m
            d = down * math.cos(f) + side * math.sin(f)
            n = W.unit(d * math.cos(t) + out * math.sin(t) * 1.4)
            p = c + d * r + out * R * 0.60 * math.sin(t)
            if ok(p):
                w.part = "cup"
                w.plate(p, n, np.cross(n, np.cross(d, out)), (math.tau * r / m * 0.93, 9 if R > 300 else 22, R * 1.45 / rows * 0.88), W.BLUE if i == 5 else colour)
    m = int(math.tau * R / 62)
    for k, r in ((0, R), (1, R * 0.86)):                                     # the lip, polished, with a hollow in the middle
        for j in range(m):
            f = math.tau * j / m
            d = down * math.cos(f) + side * math.sin(f)
            p = c + d * r - out * 12
            if ok(p):
                w.part = "lip"
                w.plate(p, out, d, (math.tau * r / m * 0.90, 22, R * 0.125), W.BLUE if k == 0 else colour)
    for s in (-1, 1):                                                        # the ears
        for i in range(3):
            p = hinge + side * s * R * 0.30 + down * (R * (0.10 - 0.16 * i)) + out * 26
            if ok(p):
                w.part = "ear"
                w.plate(p, out, down, (R * (0.30 - 0.05 * i), 36, R * 0.15), colour)


def cord(w, hinge, side, up, R):
    """The cord through the ears, twice round a thumb that is not here, with the knot and two flying ends."""
    side, up = W.unit(side), W.unit(up)
    n = np.cross(side, up)
    for k in range(2):
        pts = [hinge + up * R * 0.30 + (side * math.cos(t) * 0.42 + up * math.sin(t) * 0.40 + n * (0.16 * (k - 0.5) + 0.06 * math.sin(2 * t))) * R for t in np.linspace(0, math.tau * 0.96, 30)]
        w.part = "cord"
        w.rod([p for p in pts if ok(p, 470, 1130)], 20, 20, 40, RIBBON)


def ribbon(w, a, g, sway, long, col, k0):
    g, sway = W.unit(g), W.unit(sway)
    pts = [a + g * long * t + sway * (90 + 70 * t) * math.sin(5.5 * t + k0) * t ** 0.5 for t in np.linspace(0, 1, 34)]
    pts = [p for p in pts if ok(p, 480, 1120)]
    if len(pts) > 4:
        w.part = "ribbon"
        w.rod(pts, 66, 11, 50, col, normal=lambda p, s=sway: s)


def build(w):
    # the big pair, open, with the core between them
    H = np.array([40.0, 740.0, -60.0])
    L = W.unit([-0.95, 0.06, 0.30])
    for s in (-1, 1):
        shell(w, H + L * s * 110, -UP + L * s * 0.62, L * s, 560, WOOD)
    cord(w, H, np.cross(L, UP), UP, 380)
    # the small pair, shut, thrown out to one side
    h2 = np.array([640.0, 560.0, 560.0])
    d2 = W.unit([0.30, -0.70, -0.02])
    o2 = W.unit(np.cross(d2, [0.6, 0.1, -0.7]))
    for s in (-1, 1):
        shell(w, h2 + o2 * s * 16, d2, o2 * s, 200, SHELL)
    cord(w, h2, np.cross(o2, d2), -d2, 190)
    rng = np.random.default_rng(SEED)
    for k in range(5):
        a = H + UP * 150 + L * (k - 2) * 60
        ribbon(w, a, W.unit([rng.uniform(-1, 1), 0.25, -0.9 + 0.35 * k]), L, 820, (RIBBON, SHELL, RIBBON, W.BLUE, RIBBON)[k], k * 1.3)
    for k in range(3):
        ribbon(w, h2 - d2 * 90, W.unit([-0.2 + 0.4 * k, 0.9, -0.2 * k]), o2, 420, (RIBBON, W.BLUE, SHELL)[k], k)
    for k in range(6):                                                       # the sound: dry broken rings off the small pair, and off the big one
        n = np.cross(d2, o2)
        r = 300 + 74 * k
        m = int(math.tau * r / 66)
        for j in range(m):
            if (j // 3) % 2 == k % 2:
                continue
            f = math.tau * j / m
            p = h2 + d2 * 220 + (d2 * math.cos(f) + o2 * math.sin(f)) * r
            if ok(p, 520):
                w.part = "sound"
                w.plate(p, n, d2 * -math.sin(f) + o2 * math.cos(f), (17, 18, 52), SHELL)
    for i in range(-9, 10):                                                  # the boards, and the heel marks on them
        for j in range(-6, 7):
            p = np.array([i * 78.0, -905 + 0.00005 * (i * 78) ** 2, j * 124.0 + (62 if i % 2 else 0)])
            if ok(p, 700):
                w.part = "floor"
                w.plate(p, UP, [0, 0, 1], (72, 13, 118), W.BLUE if (i + j) % 3 == 0 else RIBBON)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "lip", "ear", "cup", "cord", "ribbon", "floor", "sound")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([250, 60, 1100], [60, 60, 0], 114),
    "small": eye([1020, 330, 200], [560, 420, 520], 108),
    "cup": eye([330, -420, 960], [-240, 40, 0], 104),
    "above": eye([-380, 1000, -330], [40, 200, 40], 110),
}
PARTS = {"nucleus": "Armour", "membrane": "Brambles", "cytoplasm": ("Ash", "streams"), "sky": "Toedancers"}
FLORA = [
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 5, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PricklyPear", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Beetle", "Charge", 4), ("Starling", "Time", 4), ("Hedgehog", "Mass", 2))]
HIVES = []
