"""The inside of a dishwasher, loaded by somebody else."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "notlikethat"
SEED = 463
NAME = "Not Like That"
DESCRIPTION = "The inside of a dishwasher, loaded by somebody else. The plates are all facing the wrong way and there is a saucepan on top of the glasses. Every household has one person who knows how it should be done and one who does it. The arms are about to start turning. Somebody has left a spoon where the arm goes round."
ORIGIN = {
    "maker": "stacked in half a minute by someone who says that it all comes out clean in the end",
    "today": "a cell sorts itself; this one was filled in the wrong order and shut before anyone could look",
    "needs": "a cell that is rinsed: a jet that goes right round it, on time, and has to be flown through",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.06, 0.99, 0.08]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)


def plate(w, c, n, R, tone, pattern):
    """A dinner plate on its edge."""
    w.part = "plate"
    for k, r in enumerate(np.arange(R - 16, 24, -33)):
        w.ring(c - n * (9 if k else 0), n, r, 31, 12, max(7, int(r / 5.4)), pattern if k == 1 else tone, face="axis", fill=0.95)


def mug(w, foot, d, a, S, tone):
    """Upside down, the way a mug goes in. You can fly up inside."""
    w.part = "mug"
    turned(w, foot + d * 34, d, [(0, 72 * S), (150 * S, 72 * S)], lambda t, g: tone if not 0.3 < t < 0.6 else GOLD if tone != GOLD else RUBY, course=36, pane=44)
    w.ring(foot + d * (40 + 150 * S), d, 44 * S, 56 * S, 12, 9, tone, face="axis", fill=0.94)
    w.rod([foot + d * (34 + (76 + 46 * math.sin(x)) * S) + a * (84 + 48 * math.cos(x)) * S for x in np.linspace(-1.35, 1.35, 8)], 26 * S, 19, 26, tone, normal=np.cross(d, a), fill=0.94)


def glass(w, foot, d, S):
    """A wine glass, bowl down, with its foot in the air."""
    w.part = "wine glass"
    turned(w, foot + d * 26, d, [(0, 52 * S), (50 * S, 66 * S), (110 * S, 52 * S), (140 * S, 14)], lambda t, g: RUBY, course=34, pane=42)
    w.rod([foot + d * (30 + 144 * S), foot + d * (30 + 236 * S)], 15, 15, 30, RUBY, normal=line(d, 0), fill=0.94)
    w.ring(foot + d * (38 + 240 * S), d, 38 * S, 36, 11, 11, RUBY, face="axis", fill=0.95)


def pan(w, d, a):
    """The saucepan. It has a rack to itself and it is on the glasses."""
    c = d * (FLOOR + 320)
    n = W.unit(d + a * 0.55)
    w.part = "pan"
    turned(w, c, n, [(0, 150), (150, 150)], lambda t, g: JADE, course=50, pane=56, thick=13)
    for r in (124, 78, 34):
        w.ring(c + n * 156, n, r, 44, 13, max(6, int(r / 7)), JADE, face="axis", fill=0.95)
    w.ring(c - n * 10, n, 156, 18, 20, 26, GOLD, fill=0.95)
    s = W.unit(np.cross(n, line(d, 1.1)))
    w.rod([c + n * 60 + s * 166, c + n * 66 + s * 400], 40, 22, 40, GOLD, normal=n, fill=0.95)


def cutlery(w, d):
    """The basket. Knives up, which is its own argument."""
    a = line(d, 0.3)
    s = np.cross(d, a)
    foot = d * (FLOOR + 6)
    w.part = "basket"
    for y in (24, 74, 124):
        for u, v in ((a, s), (s, a)):
            for e in (-1, 1):
                L, off = (150, 88) if u is a else (88, 150)
                w.rod([foot + d * y + v * e * off - u * (L - 12), foot + d * y + v * e * off + u * (L - 12)], 15, 13, 36, JADE, normal=v, fill=0.9)
    for k, (x, z, kind) in enumerate(((-108, -44, "fork"), (-52, 42, "knife"), (0, -44, "spoon"), (54, 44, "fork"), (108, -40, "knife"), (-112, 46, "spoon"), (110, 48, "spoon"))):
        lean = W.unit(d + a * x * 0.0014 + s * z * 0.0016)
        o = foot + a * x + s * z
        n = W.unit(s - lean * float(s @ lean))
        side = np.cross(lean, n)
        h = 250 + 22 * (k % 3)
        w.part = kind
        w.rod([o + lean * 20, o + lean * h], 23, 14, 42, GOLD, normal=n, fill=0.94)
        if kind == "fork":
            w.rod([o + lean * (h + 18) - side * 37, o + lean * (h + 18) + side * 37], 28, 13, 37, GOLD, normal=n, fill=0.95)
            for j in range(4):
                w.rod([o + lean * (h + 36) + side * (j - 1.5) * 22, o + lean * (h + 114) + side * (j - 1.5) * 22], 13, 11, 38, GOLD, normal=n, fill=0.94)
        elif kind == "knife":
            w.rod([o + lean * (h + 4), o + lean * (h + 134)], 38, 10, 43, JADE, normal=n, fill=0.94, taper=lambda t: 1 - 0.35 * t * t)
        else:
            c = o + lean * (h + 48)
            for r in (40, 18):
                w.rod([c + (lean * math.cos(x) * 1.35 + side * math.sin(x)) * r for x in np.linspace(0, math.tau, 13)[:-1]], 21, 11, 21, GOLD, normal=n, closed=True, fill=0.93)


def arm(w, up, r, turn, many):
    """A spray arm. The water comes out in rows and it is hot."""
    u, v = W.tangent_pair(up)
    a = u * math.cos(turn) + v * math.sin(turn)
    s = np.cross(up, a)
    down = -up if r > 800 else up
    w.part = "arm"
    c = up * r
    w.ring(c, up, 60, 44, 30, 14, RUBY, fill=0.95)
    for e in (-1, 1):
        w.rod([c + a * e * 74, c + a * e * 330 + s * e * 34], 58, 24, 43, RUBY, normal=up, fill=0.95, taper=lambda t: 1 - 0.3 * t)
        w.part = "jet"
        for k in range(many):
            q = c + a * e * (120 + 200 * k / max(1, many - 1)) + s * e * (6 + 26 * k / many)
            w.rod([q + down * 24, q + down * 190 + s * e * 70], 14, 12, 40, GOLD, W.DANGER, normal=a, fill=0.86)
        w.part = "arm"


def spoon(w, d):
    """The spoon. It is exactly where the arm goes round."""
    a = line(d, 1.0)
    c = d * (FLOOR + 40)
    w.part = "spoon"
    w.rod([c - a * 160 + d * 20, c + a * 60], 26, 14, 40, GOLD, normal=d, fill=0.94)
    for r in (52, 25):
        w.rod([c + a * 128 + (a * math.cos(x) * 1.35 + np.cross(d, a) * math.sin(x)) * r for x in np.linspace(0, math.tau, 15)[:-1]], 25, 12, 25, GOLD, normal=d, closed=True, fill=0.93)


DOOR = at(0.10, 0.0)
ROW = [at(-0.12 + 0.02 * k, 1.35 + 0.235 * k) for k in range(7)]
ROW2 = [at(-0.60, 4.05 + 0.30 * k) for k in range(5)]
PAN = at(0.42, 5.05)
BASKET = at(0.02, 0.30)
SPOON = at(-1.15, 1.2)
CUPS = choose(9, 0.38, lambda d: rest(d, 0.40, ROW, ROW2) and rest(d, 0.62, [BASKET]) and rest(d, 0.55, [PAN, SPOON]) and float(d @ AXIS) < 0.80, 1500)
GLASSES = [W.unit(PAN + line(PAN, 0.7 + 2.1 * k) * 0.27) for k in range(3)] + choose(4, 0.36, lambda d: rest(d, 0.33, CUPS, ROW, ROW2) and rest(d, 0.6, [BASKET, PAN]) and rest(d, 0.5, [SPOON]) and float(d @ AXIS) < 0.80, 1700)


def cut(d, more=0.0):
    """The door, not quite shut."""
    up = W.unit(AXIS - DOOR * float(AXIS @ DOOR))
    z = float(d @ DOOR)
    if z < 0.25:
        return False
    x, y = float(d @ np.cross(up, DOOR)) / z, float(d @ up) / z
    return abs(x) < 0.62 + more and 0.30 - more < y < 0.30 + 0.26 + more


def build(w):
    for k, d in enumerate(ROW):
        n = W.unit(np.cross(AXIS, d))
        plate(w, d * (FLOOR + 176), W.unit(n + d * 0.10), 160 - 6 * (k % 3), JADE if k != 4 else RUBY, GOLD)
    for k, d in enumerate(ROW2):
        n = W.unit(np.cross(AXIS, d))
        plate(w, d * (FLOOR + 122), W.unit(n - d * 0.12), 106, RUBY, JADE)
    for i, d in enumerate(CUPS):
        mug(w, d * FLOOR, d, line(d, 1.9 * i), 1.0 + 0.12 * (i % 3), (JADE, GOLD, JADE, RUBY)[i % 4])
    for i, d in enumerate(GLASSES):
        glass(w, d * FLOOR, d, 1.0 if i < 3 else 1.15)
    pan(w, PAN, line(PAN, 2.2))
    cutlery(w, BASKET)
    spoon(w, SPOON)
    arm(w, AXIS, 960, 0.5, 5)
    arm(w, AXIS, 500, 2.0, 4)
    w.part = "rack"                                            # the top rack: two wires round, and prongs
    for la, r in ((0.72, 1040), (-0.55, 1050)):
        w.rod([at(la, x) * r for x in np.linspace(0, math.tau, 121)[:-1]], 17, 17, 52, JADE, normal=lambda q: q, closed=True, fill=0.92)
        for k in range(40):
            d = at(la, math.tau * k / 40)
            w.rod([d * (r - 14), d * (r - 14) - d * 108], 13, 13, 47, JADE, normal=W.unit(np.cross(AXIS, d)), fill=0.92)
    w.part = "seal"                                            # the edge of the door, and its catch
    up = W.unit(AXIS - DOOR * float(AXIS @ DOOR))
    s = np.cross(up, DOOR)
    p = lambda x, y, r=WALL - 18: W.unit(DOOR + s * x + up * y) * r
    ed = [(-0.66, 0.26), (0.66, 0.26), (0.66, 0.60), (-0.66, 0.60), (-0.66, 0.26)]
    for a, b in zip(ed, ed[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        w.rod([p(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0.02, 0.98, max(3, int(L * 14)))], 44, 38, 60, GOLD, normal=lambda q: q, fill=0.95)
    w.part = "bubble"
    for i, d in enumerate(choose(46, 0.24, lambda d: float(d @ AXIS) < 0.72 and not cut(d, 0.1), 1900)):
        r = 700 + 95 * (i % 4)
        R = 20 + 9 * (i % 4)
        if all(np.linalg.norm(d * r - c * (FLOOR + 170)) > 230 for c in ROW + [PAN * 1.2, BASKET]):
            for n in (d, line(d, i)):
                w.ring(d * r, n, R + (6 if n is d else -8), 12, 9, max(6, int(R / 3)), JADE if i % 3 else RUBY, fill=0.93)
    w.part = "wall"
    rows = 25
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 140)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not cut(d, 0.05):
                w.plate(d * (WALL + 6), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.94, 14, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.33, CUPS, GLASSES, ROW, ROW2) and rest(d, 0.50, [PAN, BASKET, SPOON]) and float(d @ AXIS) < 0.80]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.14)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "jet", "fork", "knife", "spoon")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(ROW[3] * 1000 - AXIS * 200 - W.unit(np.cross(AXIS, ROW[3])) * 420, ROW[3] * 520 + AXIS * 160, AXIS, 96),
    "plates": eye(ROW[0] * 660 - W.unit(np.cross(AXIS, ROW[0])) * 420 + AXIS * 130, ROW[2] * 610, ROW[1] * 0.6 + AXIS, 88),
    "basket": front(BASKET, 0.3 + math.pi / 2, 620, 420, 620, 0),
    "arm": eye(AXIS * 700 + ROW[3] * 640, AXIS * 840, ROW[3] * -0.2 + AXIS, 92),
    "pan": front(PAN, 2.2, 720, 330, 680, 0),
    "mugs": front(CUPS[2], 0.8, 640, 420, 540, 0),
}
PARTS = {"nucleus": "Splash", "cytoplasm": ("Laundry", "funnel"), "sky": "River"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Sloth", "element": "Mass", "count": 4},
    {"species": "Midge", "element": "Time", "count": 2},
    {"species": "Chameleon", "element": "Charge", "count": 4},
    {"species": "Gecko", "element": "Space", "count": 4},
    {"species": "Penguin", "element": "Mass", "count": 3},
]
HIVES = []
