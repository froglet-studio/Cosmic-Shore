"""The inside of a very large wooden horse, just after dark."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, line, turned

KEY = "nobodysneeze"
SEED = 499
NAME = "Nobody Sneeze"
DESCRIPTION = "The inside of a very large wooden horse, just after dark. There are twelve men in here and they have been told to keep quiet. It has gone extremely well so far. The gate is shut behind them, the singing outside has nearly stopped, and somebody near the back has started to breathe in, slowly, and is holding his nose."
ORIGIN = {
    "maker": "built in three days by people who had run out of better ideas after ten years",
    "today": "what is inside a creature here is its heart; what was inside this one had shields",
    "needs": "a body that is taken in as a gift and opens by itself, later, from within",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.0, 1.0, 0.03]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)

def ball_of(w, c, r, up, colour, pane=30, thick=11, skip=None, tall=1.0):
    """A ball in level courses. `tall` stretches it along `up`."""
    u, v = W.tangent_pair(up)
    rows = max(4, int(round(math.pi * r * (0.5 + tall / 2) / pane)))
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * r / pane)))
        for b in range(n):
            f = math.tau * (b + 0.5 * (a % 2)) / n
            across = v * math.cos(f) - u * math.sin(f)
            side = u * math.cos(f) + v * math.sin(f)
            o = up * math.sin(la) + side * math.cos(la)
            if skip and skip(o):
                continue
            go = side * -math.sin(la) + up * math.cos(la) * tall
            w.plate(c + side * r * math.cos(la) + up * r * tall * math.sin(la), W.unit(np.cross(across, go)), across,
                    (math.pi * r / rows * np.linalg.norm(go) * 0.93, thick, math.tau * math.cos(la) * r / n * 0.93), colour(o) if callable(colour) else colour)


def limb(w, pts, r, colour, step=34):
    """A round arm or leg along a bent line."""
    p = np.array(pts, float)
    for a, b in zip(p, p[1:]):
        g, L = W.unit(b - a), np.linalg.norm(b - a)
        n = max(1, int(round(L / step)))
        for k in range(n):
            w.ring(a + g * L * (k + 0.5) / n, g, r, L / n * 0.92, 11, max(6, int(r / 4.4)), colour, fill=0.93)


GO = at(0.0, 0.9)                                               # toward its head
SIDE = np.cross(AXIS, GO)


def spot(a, f, r):
    """`a` radians back from the head, turned by f from the top."""
    return (GO * math.cos(a) + (AXIS * math.cos(f) + SIDE * math.sin(f)) * math.sin(a)) * r


def soldier(w, d, f, S, i):
    """Down on one knee, with his shield in front of him, trying not to touch anything."""
    s = np.cross(d, f)
    foot = d * (FLOOR + 6)
    p = lambda x, y, z=0.0: foot + (f * x + d * y + s * z) * S
    w.part = "tunic"
    turned(w, p(-8, 40), d, [(0, 40 * S), (40 * S, 33 * S), (86 * S, 44 * S), (100 * S, 24 * S)], lambda t, g: JADE if t > 0.35 else RUBY, course=27 * S, pane=29 * S)
    limb(w, [p(4, 44, 24), p(62, 56, 28), p(62, 8, 28)], 16 * S, JADE, 30 * S)
    limb(w, [p(0, 40, -24), p(26, 12, -28), p(-46, 10, -28)], 16 * S, JADE, 30 * S)
    h = p(0, 176)
    w.part = "helmet"
    ball_of(w, h, 34 * S, d, GOLD, 19 * S, 10, tall=1.14, skip=lambda o: float(o @ f) > 0.55 and (-0.15 < float(o @ d) < 0.28 or abs(float(o @ s)) < 0.17 and float(o @ d) < 0.28))
    w.part = "crest"
    w.rod([h + (f * math.cos(x) + d * math.sin(x) * 1.12) * 62 * S for x in np.linspace(0.75, 3.5, 12)], 17 * S, 34 * S, 22 * S, RUBY, normal=lambda q: q - h, fill=0.94)
    if i == 5:                                                 # this is the one
        limb(w, [p(0, 126, 42), p(38, 118, 62), p(46, 158, 16)], 13 * S, JADE, 28 * S)
        w.part = "sneeze"
        w.ring(p(47, 172, 6), f, 9 * S, 16, 9, 6, JADE, fill=0.94)
    else:
        limb(w, [p(0, 126, 42), p(26, 92, 60), p(54, 104, 46)], 13 * S, JADE, 28 * S)
        w.part = "spear"
        w.rod([p(58, 6, 50), p(58, 330, 50)], 13, 13, 42, JADE, normal=f, fill=0.94)
        w.rod([p(58, 334, 50), p(58, 394, 50)], 27, 10, 28, GOLD, normal=f, taper=lambda t: 1 - 0.6 * t, fill=0.94)
    w.part = "shield"
    c, n = p(66, 84, -34), W.unit(f + d * 0.12 - s * 0.15)
    for k, r in enumerate((64, 38, 14)):
        w.ring(c + n * 7 * k, n, r * S, 25 * S, 12, max(6, int(r / 4)), (RUBY, GOLD, RUBY)[k] if i % 2 else (GOLD, RUBY, GOLD)[k], face="axis", fill=0.95)


def jar(w, d, i):
    w.part = "jar"
    turned(w, d * (FLOOR + 6), d, [(0, 26), (40, 58), (96, 70), (150, 40), (178, 26), (204, 40)], lambda t, g: RUBY if 0.40 < t < 0.52 else GOLD, course=30, pane=36)
    for e in (-1, 1):
        a = line(d, i + 0.3) * e
        w.rod([d * (FLOOR + 200) + a * 34, d * (FLOOR + 206) + a * 76, d * (FLOOR + 130) + a * 82], 17, 13, 28, RUBY, normal=np.cross(d, a), fill=0.93)


def lantern(w, d):
    w.part = "lantern"
    w.rod([d * r for r in np.linspace(1080, 960, 5)], 13, 13, 28, GOLD, normal=GO, fill=0.9)
    for y in (0, 90):
        w.ring(d * (945 - y), d, 42, 30, 16, 11, GOLD, face="axis", fill=0.95)
    for k in range(6):
        o = line(d, math.tau * k / 6)
        w.rod([d * 938 + o * 44, d * 862 + o * 44], 11, 11, 37, GOLD, normal=o, fill=0.93)
    for k in range(3):
        w.ring(d * (880 + 20 * k), d, 20 - 6 * k, 18, 10, 8 - k, RUBY, fill=0.93)


NECK = spot(0.52, 0.0, 1.0)
TRAP = -AXIS
EYES = [spot(0.62, e * 0.98, 1.0) for e in (-1, 1)]
MEN = choose(12, 0.68, lambda d: angle(d, TRAP) > 0.62, 1500)
JARS = choose(5, 0.36, lambda d: rest(d, 0.42, MEN) and angle(d, TRAP) > 0.55, 1900)


def trap(d, more=0.0):
    z = float(d @ TRAP)
    return z > 0.5 and abs(float(d @ GO)) / z < 0.24 + more and abs(float(d @ SIDE)) / z < 0.24 + more


def cut(d, more=0.0):
    return angle(d, NECK) < 0.33 + more or trap(d, more) or any(angle(d, e) < 0.09 + more for e in EYES)


def build(w):
    for i, d in enumerate(MEN):
        look = TRAP - d * float(TRAP @ d) if angle(d, TRAP) < 1.7 else GO - d * float(GO @ d) + 0.02 * SIDE
        soldier(w, d, W.unit(look), 1.26 + 0.07 * (i % 3), i)
    for i, d in enumerate(JARS):
        jar(w, d, i)
    for f in (0.5, -0.5):
        lantern(w, spot(1.75, f, 1.0))
    w.part = "rib"                                             # the frame, one hoop after another, nose to tail
    for k in range(7):
        a = 0.95 + 0.29 * k
        n = max(12, int(math.tau * math.sin(a) * 1066 / 70))
        for b in range(n):
            f = math.tau * (b + 0.5) / n
            q = spot(a, f, 1.0)
            if not cut(q, 0.05) and rest(q, 0.17, EYES):
                w.plate(q * 1062, q, W.unit(np.cross(GO, q)), (30, 26, math.tau * math.sin(a) * 1062 / n * 0.95), GOLD)
    w.part = "keel"
    for f in (0.0, math.pi / 2, -math.pi / 2):
        for a in np.linspace(0.98, 2.86, 30):
            q = spot(a, f, 1.0)
            if not cut(q, 0.06):
                w.plate(q * 1012, q, W.unit(np.cross(np.cross(GO, q), q)), (40, 30, 62), JADE)
    w.part = "trap"                                            # the way out, with its door swung up on one side
    for e in (-1, 1):
        for u, v in ((GO, SIDE), (SIDE, GO)):
            w.rod([W.unit(TRAP + v * e * 0.29 + u * x) * 1096 for x in np.linspace(-0.27, 0.27, 9)], 50, 44, 64, JADE, normal=TRAP, fill=0.95)
    hinge = W.unit(TRAP + SIDE * 0.27) * 1060
    up = W.unit(-TRAP + SIDE * 0.42)
    for x in range(-3, 4):
        for y in range(6):
            w.plate(hinge + GO * x * 72 + up * (50 + 72 * y), W.unit(np.cross(GO, up)), up, (64, 18, 67), RUBY if x % 2 else GOLD)
    w.part = "ladder"
    for e in (-1, 1):
        w.rod([TRAP * r + GO * e * 58 for r in np.linspace(470, 1150, 15)], 17, 17, 48, JADE, normal=SIDE, fill=0.93)
    for r in np.arange(500, 1150, 58):
        w.rod([TRAP * r - GO * 46, TRAP * r + GO * 46], 17, 17, 46, GOLD, normal=SIDE, fill=0.94)
    w.part = "neck"                                            # up the neck, and out between its teeth
    u, v = W.tangent_pair(NECK)
    for k, (a, r) in enumerate(((0.36, 1096), (0.42, 1040), (0.47, 984))):
        w.rod([(NECK * math.cos(a) + (u * math.cos(x) + v * math.sin(x)) * math.sin(a)) * r for x in np.linspace(0, math.tau, 40)[:-1]], 52, 44, 62, (RUBY, JADE, GOLD)[k], normal=lambda q: q, closed=True, fill=0.94)
    w.part = "tooth"
    across = np.cross(NECK, W.unit(AXIS - NECK * float(AXIS @ NECK)))
    top = np.cross(across, NECK)
    for e in (-1, 1):
        for k in range(-3, 4):
            q = W.unit(NECK + across * k * 0.083 + top * e * (0.27 - 0.012 * k * k)) * 1120
            w.add(q, W.frame(top, NECK), (80, 34, 116), RUBY)
    w.part = "eye"
    for e in EYES:
        w.ring(e * (WALL - 24), e, 122, 44, 32, 16, RUBY, fill=0.95)
        w.ring(e * (WALL - 40), e, 170, 40, 20, 20, JADE, face="axis", fill=0.95)
    w.part = "tally"                                           # how many days it has been
    for k in range(16):
        q = spot(2.05 + 0.055 * k, 0.72, 1.0)
        s_ = W.unit(np.cross(GO, q))
        if k % 5 != 4:
            w.rod([W.unit(q - s_ * 0.05) * 1086, W.unit(q + s_ * 0.05) * 1086], 17, 12, 54, RUBY, normal=q, fill=0.94)
    w.part = "plank"
    rows = 21
    for j in range(rows):                                      # boards run from nose to tail
        a = math.pi * (j + 0.5) / rows
        n = max(3, int(round(math.tau * math.sin(a) * WALL / 118)))
        for b in range(n):
            q = spot(a, math.tau * (b + 0.5 * (j % 2)) / n, 1.0)
            if not cut(q, 0.06):
                w.plate(q * (WALL + 6), q, W.unit(np.cross(np.cross(GO, q), q)), (math.tau * math.sin(a) * WALL / n * 0.93, 15, math.pi * WALL / rows * 0.96), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.33, MEN) and rest(d, 0.22, JARS) and rest(d, 0.30, [TRAP])]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.16)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "sneeze", "spear", "tooth", "tally")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(-GO * 780 + AXIS * 480 + SIDE * 260, GO * 500 + AXIS * 380, AXIS, 98),
    "men": front(MEN[2], 0.9, 700, 420, 640, 0),
    "sneeze": front(MEN[5], 0.4, 640, 330, 600, 0),
    "neck": eye(NECK * 760 + SIDE * 150 - GO * 60, NECK * 1100, AXIS, 100),
    "trap": eye(TRAP * 700 - SIDE * 560 + GO * 420, TRAP * 940, -TRAP, 90),
    "ribs": eye(GO * 420 + SIDE * 850, -GO * 700 + SIDE * 500 + AXIS * 420, AXIS, 96),
}
PARTS = {"nucleus": "PuzzleBall", "cytoplasm": ("Dust", "clumps"), "sky": "Starfield"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Horsefly", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Koala", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
    {"species": "Butterfly", "element": "Mass", "count": 3},
]
HIVES = []
