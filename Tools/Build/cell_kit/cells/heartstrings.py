"""A valve of the heart, from underneath and in front: two sails hung from a ring round the core, held by strings to two pillars of muscle.

The sails are pushed open by the blood coming down and slammed by the blood trying to go back. The strings stop them turning inside out, and that is all
the strings do. They are what the word meant.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball, bend, hide, limb

KEY = "heartstrings"
SEED = 1319
NAME = "Heartstrings"
DESCRIPTION = "They are real, and here they are. A valve in a heart is two sails hung from a ring. Blood comes down between them and they float apart, and when it tries to go back up they bang shut, and that is the noise you can hear. The strings run from the hem of the sails to two pillars of muscle, so that nothing can blow inside out. Each one is about as thick as sewing cotton. They have done it a hundred thousand times since yesterday. Come down through the ring with the blood, between the sails, and out through the strings."
ORIGIN = {
    "maker": "a beating heart, whose own pull keeps the strings tight",
    "today": "cloth and rope in a cell hang still",
    "needs": "a door that a current opens and shuts: sails that swing on the flow and are held by strings that break one at a time",
}
SAIL, MUSCLE, STRING = W.TEAMS
UP = W.unit([0.10, 1.0, 0.10])
Z = np.array([0.32, 0.0, 1.0])
Z = W.unit(Z - UP * float(Z @ UP))                                           # toward the pilot, where the sails part
X = np.cross(UP, Z)


def at(r, f, y):
    """f is measured from X, so the two sails are centred on 0 and pi and part at the front and the back."""
    return (X * math.cos(f) + Z * math.sin(f)) * r + UP * y


LINE = [(830, 470), (760, 330), (668, 170), (604, 0), (566, -170), (520, -330), (430, -470)]


def fall(t):
    """Down a sail from the ring: how far out, and how high."""
    k = min(5.999, max(0.0, t * 6))
    i = int(k)
    a, b = LINE[i], LINE[i + 1]
    return a[0] + (b[0] - a[0]) * (k - i), a[1] + (b[1] - a[1]) * (k - i)


def hem(v):
    """Where a sail ends, at v from -1 to 1 across it: long in the middle, short at the sides, in scallops."""
    return 1.0 - 0.34 * abs(v) ** 2.4 - 0.10 * abs(math.sin(2.5 * math.pi * v))


def sail(w, side):
    """One sail: courses of plates, billowing in panels, with a gold hem that the strings hold, and pale courses."""
    mid = 0.0 if side > 0 else math.pi
    half = 1.20
    rows = 21
    for i in range(rows):
        t = (i + 0.5) / rows
        r, y = fall(t)
        r2, y2 = fall(min(1, t + 0.02))
        g2 = np.array([r2 - r, y2 - y]) / math.hypot(r2 - r, y2 - y)
        n = max(8, int(2 * half * r / 54))
        for j in range(n):
            v = (j + 0.5) / n * 2 - 1
            if t > hem(v):
                continue
            f = mid + v * half
            puff = 26 * abs(math.cos(2.5 * math.pi * v)) * math.sin(math.pi * min(1, t * 1.1))
            o, down = at(1, f, 0), at(g2[0], f, g2[1])
            nrm = W.unit(np.cross(down, np.cross(UP, o)))
            nrm = nrm if nrm @ o > 0 else -nrm
            edge = t + 1.0 / rows > hem(v)
            w.part = "sail"
            w.plate(at(r + puff, f, y), nrm, down, (2 * half * r / n * 0.90, 6, 1110 / rows * 0.92), STRING if edge else W.BLUE if i % 6 == 5 else SAIL)


def disc(w, p, d, R, part="blood"):
    """A red cell: a plump ring with a dip in the middle."""
    w.part = part
    w.ring(p, d, R, R * 0.62, R * 0.52, 9, MUSCLE)
    w.plate(p, d, W.tangent_pair(W.unit(d))[0], (R * 1.0, R * 0.22, R * 1.0), MUSCLE)


def build(w):
    n = 96                                                                   # the ring the sails hang from
    for i in range(n):
        f = math.tau * i / n
        for j in range(7):
            a = math.tau * (j + 0.5 * (i % 2)) / 7
            o = at(1, f, 0) * math.cos(a) + UP * math.sin(a)
            w.part = "ring"
            w.plate(at(862, f, 520) + o * 46, o, np.cross(UP, at(1, f, 0)), (math.tau * 46 / 7 * 0.86, 8, math.tau * (862 + 46 * math.cos(a)) / n * 0.88), W.BLUE if i % 8 == 4 else MUSCLE)
    for s in (-1, 1):
        sail(w, s)
    for s in (-1, 1):                                                        # the pillars, one in front and one behind
        foot = Z * s * 640 - UP * 850
        for m, (dx, dy) in enumerate(((-120, 0), (120, 40))):
            tip = Z * s * 520 - UP * (640 - dy) + X * dx
            limb(w, bend([foot + X * dx * 1.2, Z * s * 610 - UP * 740 + X * dx, tip]), (104, 88, 40), 10, 36, 12, "pillar", MUSCLE, band=4)
            to = 1 if dx > 0 else -1                                         # its strings go to one sail each, up to the hem
            mid = 0.0 if to > 0 else math.pi
            for k in range(11):
                v = (0.04 + 0.90 * k / 10) * s * to
                r, y = fall(hem(v) - 0.01)
                end = at(r + 4, mid + v * 1.20, y - 8)
                start = tip + UP * 10 + X * (k - 5) * 5 * to
                sag = W.unit(start + end) * 26 * math.sin(k)
                split = start + (end - start) * 0.62 + sag * 0.6
                w.part = "string"
                w.rod([start + (split - start) * u + sag * 0.6 * math.sin(math.pi * u) for u in np.linspace(0, 1, 8)], 20, 20, 34, STRING)
                for q in (-1, 1):                                         # it forks before it gets there
                    vq = v + q * 0.075
                    r2, y2 = fall(hem(vq) - 0.01)
                    w.rod([split * 0.88 + at(r2 + 4, mid + vq * 1.20, y2 - 8) * 0.12, split * 0.5 + at(r2 + 4, mid + vq * 1.20, y2 - 8) * 0.5, at(r2 + 4, mid + vq * 1.20, y2 - 8)], 14, 14, 28, STRING)
    rng = np.random.default_rng(SEED)
    for k in range(30):                                                      # the blood coming down through the ring
        a, r = 2.4 * k, 120 + 520 * ((k * 0.618) % 1)
        p = at(r, a, 560 + 460 * ((k * 0.381) % 1))
        if np.linalg.norm(p) < 1120:
            disc(w, p, W.unit(rng.normal(size=3)), 34)
    e = setting.Empty(w, Z, 300)
    for k, p in enumerate(e.places(34, 60, 150)):
        disc(w, p, W.unit(rng.normal(size=3)), 30 + 14 * (k % 3 == 0))
    e = setting.Empty(w, Z, 420)
    for k, p in enumerate(e.places(5, 105, 300)):                            # white cells, rough and in no hurry
        hide(w, p, ((UP, 1), (X, 1), (Z, 1)), 82, 30, "white", SAIL, 13, lambda q, i: i % 3 == 1)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 930), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "string", "sail", "ring", "pillar", "blood", "white")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "front": eye(Z * 1140 - UP * 120, -UP * 40, 108),
    "strings": eye(Z * 860 - UP * 640 + X * 380, UP * 40, 104),
    "above": eye(UP * 1060 + Z * 420, UP * 60, 106, -Z),
    "side": eye(X * 1120 - UP * 160 + Z * 180, -UP * 100, 104),
}
PARTS = {"nucleus": "Shehasawarmheart", "membrane": "Middleoftheroad", "cytoplasm": ("Jelly", "streams"), "sky": "Leaningonit"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "Rose", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.5},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Whale", "Time"), ("Hummingbird", "Charge"), ("Giraffe", "Mass"), ("Octopus", "Space"))]
HIVES = []
