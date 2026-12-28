"""An ice cube in a fizzy drink, with the core frozen into the middle of it, just after it cracked.

Ice from a freezer is clear at the outside and cloudy in the middle, because it froze inwards and the air had nowhere to go but in.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "ontherocks"
SEED = 1787
NAME = "Tick, Said the Ice"
DESCRIPTION = "Nobody touched it. It was sitting there in a glass, minding its own business, and it went tick. The core is in the ice. It has been in there since the tray was filled, and when the drink went in on top the outside of the ice wanted to be one size and the inside wanted to be another, and they have had words. There is a crack right through from corner to corner. You can get in by it. Everything in the middle is pointing at the core, all the air that was in the water, pushed there from six sides at once. Then ride a string of bubbles up to the lemon."
ORIGIN = {
    "maker": "a plastic tray, and an evening that is still too hot",
    "today": "it has just gone tick",
    "needs": "a clear box that keeps the shape of how it froze",
}
ICE, AIR, LEMON = W.TEAMS
E1 = W.unit([0.80, 0.24, 0.55])
E2 = W.unit(np.array([-0.10, 1.0, -0.20]) - E1 * float(np.array([-0.10, 1.0, -0.20]) @ E1))
E3 = np.cross(E1, E2)
if E3[2] < 0:
    E3 = -E3
UP = np.array([0.0, 1.0, 0.0])
H = 565.0
CRACK = W.unit(E1 * 0.62 + E2 * 0.20 + E3 * -0.55)


def ok(p, lo=452, hi=1128):
    return lo < np.linalg.norm(p) < hi


def side(p):
    """Which half of the crack a point is on, how far from it, and how far that half has moved."""
    c = float(p @ CRACK) - 34 * math.sin(float(p @ E2) / 120) - 22 * math.sin(float(p @ E3) / 75)
    return c, CRACK * (62 if c > 0 else -62)


def cube(w):
    """Six faces with round edges, thin and full of windows, slightly hollow, as ice cubes are on top; and the crack let into them."""
    AX = (E1, E2, E3)
    n = 13
    for f in range(3):
        for s in (-1, 1):
            a, b, c = AX[f] * s, AX[(f + 1) % 3], AX[(f + 2) % 3]
            for i in range(n):
                for j in range(n):
                    x, y = (i - 6) * 90.0, (j - 6) * 90.0
                    edge = max(abs(x), abs(y)) / 540
                    if edge < 0.8 and (i * 3 + j * 5 + f) % 7 in (0, 2, 3, 6):     # clear ice: a window
                        continue
                    lift = H + 74 * (1 - (x / 720) ** 2) * (1 - (y / 720) ** 2) - 30
                    v = b * x + c * y + a * lift
                    q = W.unit(v)
                    v = v * (1 - 0.13 * max(0.0, np.linalg.norm(v) - 800) / 200)     # the corners have melted
                    k, d = side(v)
                    if abs(k) < 40 or not ok(v + d):
                        continue
                    nn = W.unit(a * 0.75 + q * 0.25 * (1 + 2 * (edge > 0.8)))
                    w.part = "ice"
                    w.plate(v + d, nn, b, (85, 7, 85), W.BLUE if edge > 0.93 else ICE)


def crack(w):
    """The break itself: a rough curved sheet in splinters, left out near the core so that there is a way through."""
    u, v = W.tangent_pair(CRACK)
    for i in range(-12, 13):
        for j in range(-12, 13):
            x, y = i * 68.0 + 34 * (j % 2), j * 62.0
            p = u * x + v * y
            p = p + CRACK * (34 * math.sin(float(p @ E2) / 120) + 22 * math.sin(float(p @ E3) / 75))
            if max(abs(float(p @ e)) for e in (E1, E2, E3)) > H - 24 or not ok(p, 480):
                continue
            if (i * 7 + j * 3) % 5 < 2:
                continue
            w.part = "crack"
            w.plate(p, W.unit(CRACK + u * 0.3 * math.sin(i * 2.0 + j) + v * 0.3 * math.cos(j * 1.7)), W.unit(p), (40, 8, 66), W.BLUE if (i + j) % 3 else ICE)


def air(w):
    """The cloud: long thin bubbles, all pointing in, thick at the end where the ice caught up with them."""
    for k, d in enumerate(W.fibonacci(330)):
        m = max(abs(float(d @ e)) for e in (E1, E2, E3))
        r0 = 470 + 30 * ((k * 7) % 5) / 4
        r1 = min(H / m - 60, r0 + 90 + 40 * ((k * 3) % 4))
        c, o = side(d * r0)
        if r1 - r0 < 50 or abs(c) < 60:
            continue
        n = int((r1 - r0) / 46)
        for i in range(n):
            t = (i + 0.5) / n
            s = 26 - 15 * t
            w.part = "air"
            w.plate(d * (r0 + (r1 - r0) * t) + o, W.tangent_pair(d)[0], d, (s, s, (r1 - r0) / n * 0.86), W.BLUE if (k + i) % 4 == 0 else AIR)


def drink(w):
    """Strings of bubbles going up the outside, a slice of lemon leaning on the ice, and the top of the drink."""
    rng = np.random.default_rng(SEED)
    for k in range(26):
        a = k * 2.39996
        x, z = 830 * math.cos(a) + rng.normal() * 50, 830 * math.sin(a) + rng.normal() * 50
        if z > 640 and abs(x) < 420:
            continue
        y = rng.uniform(-620, -160)
        for i in range(15):
            R = 10 + 2.2 * i
            y += 26 + 1.9 * R
            p = np.array([x + 14 * math.sin(i + k), y, z + 14 * math.cos(i * 1.3 + k)])
            if ok(p, 500) and max(abs(float(p @ e)) for e in (E1, E2, E3)) > H + 60:
                w.part = "bubble"
                w.ring(p, W.unit([math.sin(k), 0.3, math.cos(k)]), R, 8, 11, max(6, int(R / 3.4)), W.BLUE if i % 3 else AIR)
    c = np.array([-470.0, 640.0, 330.0])
    n = W.unit([-0.35, 0.45, 0.82])
    u, v = W.tangent_pair(n)
    for r, m, wide, dom in ((268, 38, 26, LEMON), (238, 34, 20, W.BLUE)):    # rind and pith
        w.part = "rind"
        for j in range(m):
            o = u * math.cos(math.tau * j / m) + v * math.sin(math.tau * j / m)
            if ok(c + o * r):
                w.plate(c + o * r, o, np.cross(n, o), (58, wide, math.tau * r / m * 0.93), dom)
    for s in range(9):                                                       # nine segments of flesh
        for r in (62, 112, 162, 206):
            m = max(1, round(math.tau * r / 9 / 46))
            for j in range(m):
                a = math.tau * (s + 0.12 + 0.76 * (j + 0.5) / m) / 9
                o = u * math.cos(a) + v * math.sin(a)
                if ok(c + o * r):
                    w.part = "flesh"
                    w.plate(c + o * r, n, o, (math.tau * r / 9 * 0.74 / m, 46, 42), LEMON)


def build(w):
    crack(w)
    cube(w)
    air(w)
    drink(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "flesh", "rind", "ice", "air", "crack", "bubble")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 200, 1150], [0, 60, 0], 114),
    "corner": eye(E1 * 760 + E2 * 380 + E3 * 700, [0, 0, 0], 106),
    "lemon": eye([-820, 420, 700], [-200, 260, 60], 104),
    "under": eye([420, -780, 680], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Onthecountofthree", "membrane": "Biggestsnowman", "cytoplasm": ("Salt", "streams"), "sky": "Snowmen"}
FLORA = [
    {"species": "Snowdrop", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Pineapple", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Walrus", "Mass", 1), ("Penguin", "Time", 3), ("Krill", "Charge", 5), ("Tern", "Space", 3))]
HIVES = []
