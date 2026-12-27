"""It is not being born or getting married, it is this.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "mostimportant"
SEED = 2693
NAME = "It Is Not Being Born and It Is Not Getting Married"
DESCRIPTION = "A little ball of cells, all alike, all on the outside. Then in one place they begin to push in. The dent gets deeper and turns into a pocket, and the pocket into a tube that goes right through, and now there is an inside and an outside and something in between, a front end and a back end, and a mouth to be. You did this when you were a fortnight old and smaller than a full stop. A man who studied it all his life said that this, and not your wedding, is the most important time you will ever have."
SUBJECT = "Gastrulation, a ball of cells folding in on itself to make a gut and three layers in an embryo."
ORIGIN = {
    "maker": "a ball of cells, all alike, all on the outside",
    "today": "a fortnight old, and smaller than a full stop",
    "needs": "for one place to push in first",
}
SKIN, GUT, BETWEEN = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
AXIS = W.unit([0.22, 0.95, -0.20])
A = W.unit(np.cross(AXIS, [0.0, 0.0, 1.0]))
B = np.cross(A, AXIS) * -1.0
FRONT = math.pi / 2                                                          # the side that has been cut away to see in


def outline(t):
    """Once round the cut edge, t from 0 to 1: over the outside from the mouth down to the dent, in through it, and up the inside."""
    if t < 0.58:                                                             # the outside
        a = 1.23 - 2.46 * t / 0.58
        return np.array([1050 * math.cos(a), 1010 * math.sin(a)]), 0
    if t < 0.66:                                                             # the lip of the dent
        u = (t - 0.58) / 0.08
        f = -math.pi * u
        return np.array([350 - 0 + 62 * math.cos(f) - 62, -952 + 60 * math.sin(f)]), 1
    u = (t - 0.66) / 0.34                                                    # the pocket, which has nearly got to the top
    y = -900 + 1780 * u
    return np.array([max(210, 200 + 390 * math.sin(math.pi * min(1, max(0, 0.06 + 0.90 * u))) ** 0.8), y]), 1


def place(rh, lon):
    return (A * math.cos(lon) + B * math.sin(lon)) * rh[0] + AXIS * rh[1]


def cell(w, c, n, along, wide, tall, dom, part, k):
    """One cell: a pad with a rim of light on it, and the dark round thing in the middle of it."""
    w.part = part
    w.plate(c, n, along, (wide * 0.84, 7 if dom == SKIN else 12, tall * 0.84), dom)
    w.part = part + " middle"
    w.plate(c + n * 13, n, along, (wide * 0.34, 9, wide * 0.34), W.BLUE)


def skin(w):
    """The one sheet of cells, that goes over the outside and in through the dent and is the inside too."""
    steps = 58
    for j in range(steps):
        t = (j + 0.5) / steps
        c, kind = outline(t)
        d = outline(min(1, t + 0.004))[0] - outline(max(0, t - 0.004))[0]
        long = np.linalg.norm(d) / 0.008 / steps if 0.004 < t < 0.996 else 70
        n = max(5, int(math.tau * c[0] / 76))
        for i in range(n):
            lon = math.tau * (i + 0.5 * (j % 2)) / n
            off = abs((lon - FRONT + math.pi) % math.tau - math.pi)
            if off < (1.02 if t < 0.58 else 0.62):
                continue
            x = place(c, lon)
            if not fits(x, 470, 1120):
                continue
            along = place(d, lon)
            out = W.unit(np.cross(along, place(np.array([1.0, 0]), lon + math.pi / 2)))
            if out @ x < 0:
                out = -out
            cell(w, x, out, along, math.tau * c[0] / n, min(92, long), GUT if kind else SKIN, "gut" if kind else "skin", i)


def between(w):
    """The ones that got left in the middle. They will be bone and blood and muscle."""
    rng = np.random.default_rng(4)
    done = []
    for _ in range(9000):
        if len(done) == 190:
            break
        d = W.unit(rng.normal(size=3))
        x = d * rng.uniform(690, 960)
        side = x - AXIS * float(x @ AXIS)
        if np.linalg.norm(side) < 680 or abs((math.atan2(float(side @ B), float(side @ A)) - FRONT + math.pi) % math.tau - math.pi) < 0.8:
            continue
        if all(np.linalg.norm(x - o) > 104 for o in done):
            done.append(x)
            s = 26 + 10 * rng.random()
            ball(w, x, s, BETWEEN, "between", 12, 16, 5)
            for a in range(3):                                               # with feet out, feeling its way
                f = W.unit(rng.normal(size=3))
                w.part = "feet"
                w.plate(x + f * (s + 27), W.tangent_pair(f)[0], f, (14, 14, 40), BETWEEN)


def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def build(w):
    skin(w)
    between(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "gut", "skin", "between", "gut middle", "skin middle", "feet")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([40, 130, -1130], [0, 0, 0], 112),
    "dent": eye([-300, -900, -640], [0, -300, 0], 108),
    "lip": eye([720, 420, -760], [0, 0, 60], 106),
    "above": eye([-200, 1060, -360], [0, 0, 0], 110),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Hospital", "cytoplasm": ("Phage", "streams"), "sky": "Shallows"}
FLORA = [
    {"species": "Pumpkin", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "BleedingHeart", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Polliwog", "Mass", 5), ("Starfish", "Time", 3), ("Seahorse", "Space", 3), ("Hydra", "Charge", 3))]
HIVES = []
