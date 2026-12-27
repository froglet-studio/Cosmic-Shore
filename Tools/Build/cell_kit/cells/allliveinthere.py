"""The inside of an old wireless, at one minute to six, with everybody who lives in it getting ready."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "allliveinthere"
SEED = 1031
NAME = "They All Live in There"
DESCRIPTION = "The inside of a wireless, at one minute to six. It is just as you thought when you were four. They all live in there. The band has the gallery over the valves, where it is warm. The rain is kept in a tray, for the plays, with a pair of coconut shells for the horses. The core reads the news. He is wearing a dinner jacket, because there are standards, and no trousers, because it is the wireless. In one minute somebody very large is going to turn the knob, and they will all have to be somewhere else at once."
ORIGIN = {
    "maker": "a factory in the thirties, and a child who looked in through the back",
    "today": "a cell is silent until something in it moves; this one is about to begin",
    "needs": "people the size of a valve, and a needle that says which of them is on",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
TEAM = {"J": JADE, "R": RUBY, "G": GOLD, "B": W.BLUE}
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
WALL = 1130.0


def at(la, lo):
    return UP * math.sin(la) + (X * math.cos(lo) + Z * math.sin(lo)) * math.cos(la)


def spot(front, x, y, r):
    """A place on the core's face: x to one side and y up, in radians, and the way out from there."""
    side = np.cross(UP, front)
    o = W.unit((front * math.cos(y) + UP * math.sin(y)) * math.cos(x) + side * math.sin(x))
    return o * r, o


def wall(w, team=lambda d: W.BLUE, hole=lambda d: False, rows=40, wide=118):
    w.part = "wall"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not hole(d):
                w.plate(d * (WALL + 12), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.92, 14, math.tau * math.cos(la) * WALL / n * 0.95), team(d))

FACE = W.unit(Z + UP * 0.06)
HORN = W.unit(-X + UP * 0.02)
SHELF = -590.0


def horn(w):
    """Where it all goes out."""
    u, v = W.tangent_pair(HORN)
    w.part = "horn"
    for k in range(9):
        t = k / 8
        r = 96 + 330 * t ** 0.8
        c = HORN * (1122 - 262 * t)
        c = HORN * min(1122 - 262 * t, math.sqrt(max(1.0, 1140.0 ** 2 - r * r)))
        n = int(round(math.tau * r / 62))
        for b in range(n):
            g = math.tau * (b + 0.5 * (k % 2)) / n
            o = u * math.cos(g) + v * math.sin(g)
            w.plate(c + o * r, W.unit(-HORN * 0.72 + o * -0.69), np.cross(HORN, o), (50, 16, math.tau * r / n * 0.93), GOLD if k in (0, 8) else (RUBY if k % 2 else JADE))
    w.part = "cap"
    for r in (22, 58):
        w.ring(HORN * 1090, HORN, r, 34, 16, max(6, int(r / 5)), GOLD, fill=0.93)


def valves(w):
    """Mind your fingers. They have to be this warm to think."""
    for k, lo in enumerate((0.15, 0.62, 2.45, -0.45, -1.02, -1.60, -2.18)):
        o = X * math.cos(lo) + Z * math.sin(lo)
        c = o * 700 + UP * SHELF
        tall = 330 + 60 * math.sin(k * 2.2)
        w.part = "base"
        turned(w, c + UP * 14, UP, [(0, 84), (88, 78), (96, 60)], lambda t, q: RUBY, course=44, pane=42, thick=15)
        w.part = "glass"
        turned(w, c + UP * 118, UP, [(0, 62), (36, 86), (tall - 110, 86), (tall - 40, 52), (tall, 20)], lambda t, q: JADE, course=62, pane=48, thick=11,
               skip=lambda q, o=o: float(W.unit((q - o * 700) * np.array([1, 0, 1])) @ -o) > 0.55)
        w.part = "glow"
        for r in (18, 40):
            for j in range(int(tall / 62)):
                w.ring(c + UP * (150 + 50 * j), UP, r, 30, 13, max(6, int(r / 4)), GOLD, fill=0.9)


def fins(w):
    """Every station there is, is in between these."""
    c = X * 800 + UP * 250 - Z * 260
    ax = W.unit(np.cross(UP, W.unit(c)))
    out = W.unit(-c * np.array([1, 0, 1]))
    w.part = "fin"
    for k in range(13):
        q = c + ax * (k - 6) * 40
        still = k % 2 == 0
        for r in (52, 104, 156):
            n = max(3, int(round(math.pi * r / 50)))
            for b in range(n):
                g = math.pi * (b + 0.5) / n + (0.0 if still else -0.75)
                o = UP * -math.sin(g) + out * math.cos(g) if still else UP * math.sin(g) + out * math.cos(g)
                w.plate(q + o * r, ax, o, (math.pi * r / n * 0.92, 13, 49), JADE if still else GOLD)
    w.part = "spindle"
    w.rod([c - ax * 320, c + ax * 320], 34, 34, 54, RUBY, normal=UP, fill=0.95)


def dial(w):
    """Hilversum, Home, Light, and the sea."""
    hold = on_wall(W.unit(Z + UP * 0.10), 1086, UP)
    w.part = "scale"
    for k in range(-20, 21):
        g = 0.052 * k
        big = k % 5 == 0
        for r in ((560, 612) if big else (586,)):
            x, y = r * math.sin(g) * 1.12, r * math.cos(g) - 420
            c, n, _ = hold(x, y)
            up = W.unit(hold(x * 1.02, y + 12)[0] - c)
            w.plate(c, n, up, (22 if big else 14, 18, 48), GOLD if big else JADE)
    w.part = "needle"
    pts = [hold(200 * t * 1.12, -420 + 640 * t)[0] * 0.965 for t in np.linspace(0.06, 0.98, 12)]
    w.rod(pts, 26, 18, 56, RUBY, normal=lambda q: W.unit(q), fill=0.96)
    for r in (36, 78):
        w.ring(hold(0, -420)[0] * 0.965, W.unit(Z + UP * -0.28), r, 38, 22, int(r / 5), GOLD, fill=0.94)
    w.part = "station"
    D = {"S": ("XXX", "X..", "XXX", "..X", "XXX"), "E": ("XXX", "X..", "XX.", "X..", "XXX"), "A": (".X.", "X.X", "XXX", "X.X", "X.X"), "H": ("X.X", "X.X", "XXX", "X.X", "X.X"), "O": ("XXX", "X.X", "X.X", "X.X", "XXX"),
         "M": ("X...X", "XX.XX", "X.X.X", "X...X", "X...X"), "N": ("X..X", "XX.X", "X.XX", "X..X", "X..X"), "W": ("X...X", "X...X", "X.X.X", "XX.XX", "X...X")}
    for word, x, y in (("HOME", -250, -170), ("NEWS", 265, -170), ("SEA", 0, -300)):
        rows = tuple(".".join(D[ch][r] for ch in word) for r in range(5))
        c = hold(x, y + (10 if word != "SEA" else 0))[0]
        if word == "SEA":
            c = hold(330, -330)[0]
        mosaic(w, on_wall(W.unit(c), 1080, UP), rows, 27, {"X": JADE if word != "NEWS" else GOLD}, thick=20, fill=0.95)
    w.part = "bezel"
    path = [(-740 * math.cos(g), -470 + 740 * math.sin(g) * 0.96) for g in np.linspace(0.0, math.pi, 34)]
    path = [(-740, -470)] + path + [(740, -470), (-740, -470)]
    ring = W.resample([hold(x, y)[0] for x, y in path], 40)
    w.rod(ring, 36, 32, 62, RUBY, normal=lambda q: W.unit(q), fill=0.95)


def player(w, c, look, kind, team, size=1.7):
    """Union rates."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    w.part = "player"
    turned(b, p(0, -60), u, [(0, 26), (46, 24), (70, 11)], lambda t, q: team, course=18, pane=17, thick=9)
    ball(b, p(2, 30), 19, u, GOLD if team != GOLD else JADE, 13, 9)
    other = GOLD if team != GOLD else RUBY
    w.part = "horn_"
    if kind == 0:                                               # a trumpet
        b.rod([p(22, 24), p(84, 26)], 9, 9, 21, other, normal=u, fill=0.95)
        for k in range(3):
            b.ring(p(90 + 11 * k, 26), f, 8 + 9 * k, 11, 7, 6 + 3 * k, other, fill=0.93)
    elif kind == 1:                                             # something larger
        limb(b, [p(20, 20), p(36, -26), p(6, -52, 30), p(-26, -20, 40), p(-20, 60, 34)], 10, other, 16, lambda t: 0.8 + 0.9 * t)
        for k in range(3):
            b.ring(p(-16, 70 + 11 * k, 34), u, 22 + 10 * k, 11, 8, 8 + 2 * k, other, fill=0.93)
    elif kind == 2:                                             # a double bass
        for r, y in ((26, -40), (20, -4)):
            for k in range(8):
                g = math.tau * k / 8
                b.plate(p(36, y + r * 0.6 * math.cos(g), r * 0.6 * math.sin(g)), f, u * math.cos(g) + s * math.sin(g), (15, 13, 16), other)
        b.rod([p(38, 14), p(34, 96)], 9, 9, 22, other, normal=f, fill=0.95)
        b.rod([p(48, -26, -44), p(48, -20, 44)], 5, 5, 22, team, normal=f, fill=0.95)
    else:                                                       # and drums
        turned(b, p(52, -56), u, [(0, 8), (2, 36), (32, 36), (34, 6)], lambda t, q: other, course=16, pane=17, thick=8)
        for e in (-1, 1):
            b.rod([p(22, 4, e * 26), p(54, 16 + 22 * (e > 0), e * 12)], 6, 6, 20, team, normal=u, fill=0.94)


def band(w):
    """In the gallery, where it is warm."""
    y = 330.0
    for k in range(34):
        lo = -2.75 + 2.45 * (k + 0.5) / 34
        o = X * math.cos(lo) + Z * math.sin(lo)
        w.part = "gallery"
        for j in range(3):
            r = 800 + 62 * j
            w.plate(o * r + UP * y, UP, o, (2.45 * r / 34 * 0.93, 18, 58), GOLD if j == 0 else W.BLUE)
        if k % 2 == 0:
            w.part = "rail"
            w.rod([o * 776 + UP * (y + 14), o * 776 + UP * (y + 66)], 12, 12, 25, JADE, normal=o, fill=0.94)
        w.part = "rail"
        w.plate(o * 776 + UP * (y + 78), UP, np.cross(UP, o), (16, 13, 2.45 * 776 / 34 * 0.94), JADE)
    for k in range(8):
        lo = -2.60 + 2.15 * k / 7
        o = X * math.cos(lo) + Z * math.sin(lo)
        r = 900 if k % 2 else 850
        player(w, o * r + UP * (y + 122), -o + UP * 0.05, (0, 2, 1, 3)[k % 4], (JADE, RUBY, GOLD)[k % 3])


def effects(w):
    """The rain, the sea, and a horse."""
    c = -X * 420 + Z * 640 + UP * (SHELF + 70)
    p, f, u, s = loose(c, UP, W.unit(-c * np.array([1, 0, 1])))
    w.part = "tray"
    for a in range(-2, 3):
        for b in range(-2, 3):
            if abs(a) == 2 or abs(b) == 2:
                w.plate(p(a * 56, 14, b * 56), u, f, (52, 30, 52), RUBY)
            else:
                w.plate(p(a * 56, 0, b * 56), u, f, (52, 12, 52), JADE)
    w.part = "pea"
    for k in range(12):
        ball(w, p(70 * math.sin(k * 2.4), 40 + 26 * (k % 4), 70 * math.cos(k * 1.7)), 13, u, GOLD, 11, 8)
    w.part = "coconut"
    for e in (-1, 1):
        q = p(20, 190 + 40 * (e > 0), e * 74)
        n = W.unit(s * -e)
        ball(w, q, 52, n, GOLD, 27, 14, skip=lambda o, n=n: float(o @ n) > 0.1)


def wires(w):
    """Do not touch the red one, or the other red one."""
    w.part = "wire"
    for k, (a, b, team) in enumerate(((at(-0.2, 0.15), at(0.35, 0.95), RUBY), (at(-0.25, 2.45), at(0.75, 2.9), GOLD), (at(0.55, -0.4), at(0.8, -2.2), JADE), (at(-0.5, -1.0), at(0.1, -2.9), RUBY), (at(0.7, 0.6), at(0.9, 2.5), GOLD), (at(-0.62, 0.9), at(-0.6, 2.0), JADE))):
        pts = []
        for t in np.linspace(0, 1, 16):
            d = W.unit(a * (1 - t) + b * t)
            pts.append(d * (1070 - 120 * math.sin(math.pi * t) + 20 * math.sin(9 * t)))
        limb(w, pts, 13, team, 46)
        for q in (pts[0], pts[-1]):
            ball(w, q, 27, W.unit(q), JADE if team != JADE else GOLD, 19, 11)


def reader(w):
    """Good evening. This is all of it."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        c, n = spot(FACE, e * 0.30, 0.22, 500)
        for r in (44, 74):
            w.ring(c, n, r, 24 if r > 50 else 34, 14, int(r / 4.4), GOLD if r > 50 else JADE, fill=0.95)
        w.plate(c, n, UP, (34, 18, 34), RUBY)
        for k in range(3):
            q, m = spot(FACE, e * (0.18 + 0.11 * k), 0.47 + 0.02 * k, 476)
            w.plate(q, m, W.unit(np.cross(UP, m)), (24, 20, 46), RUBY)
        w.part = "eye"
    c, n = spot(FACE, 0, 0.22, 500)
    w.rod([c - side * 66, c + side * 66], 15, 15, 40, GOLD, normal=n, fill=0.95)
    w.part = "nose"
    a, _ = spot(FACE, 0, 0.16, 470)
    b, n = spot(FACE, 0, 0.0, 520)
    limb(w, [a, b], 30, JADE, 30, lambda t: 0.7 + 0.5 * t)
    ball(w, b, 40, UP, JADE, 24, 13)
    w.part = "mouth"                                            # already open
    c, n = spot(FACE, 0, -0.27, 474)
    v = W.unit(UP - n * float(n @ UP))
    for k in range(12):
        g = math.tau * k / 12
        o = side * math.cos(g) * 1.45 + v * math.sin(g)
        w.plate(c + o * 50, n, W.unit(side * -math.sin(g) * 1.45 + v * math.cos(g)), (20, 22, 31), RUBY)
    w.part = "hair"                                             # parted with a ruler
    for row in range(7):
        for k in range(-9, 10):
            x = 0.24 + 0.115 * k
            y = 0.70 + 0.13 * row
            if y > 1.45 or abs(k) * math.cos(y) > 6.4 or k == 0:
                continue
            q, m = spot(FACE, x * 1.1, y, 470)
            w.plate(q, m, W.unit(np.cross(UP, m) + UP * 0.12), (50, 19, 47 * max(0.45, math.cos(y) * 1.45)), RUBY)
    w.part = "tie"
    c, n = spot(FACE, 0, -0.72, 500)
    v = W.unit(UP - n * float(n @ UP))
    ball(w, c, 34, UP, GOLD, 21, 13)
    for e in (-1, 1):
        for a in range(3):
            for b in range(-1 - (a > 0), 2 + (a > 0)):
                w.plate(c + side * e * (52 + 42 * a) + v * b * (24 + 7 * a), W.unit(n - side * e * 0.2), v, (39, 18, 22 + 7 * a), GOLD)
    w.part = "mike"
    m = FACE * 720 - UP * 330
    turned(w, m + UP * 40, UP, [(0, 12), (10, 74), (150, 74), (176, 44), (184, 8)], lambda t, q: JADE if int(t * 9) % 2 else GOLD, course=30, pane=38, thick=14)
    w.rod([m + UP * 30, m - UP * 210], 24, 24, 52, RUBY, normal=FACE, fill=0.95)
    turned(w, m - UP * 262, UP, [(0, 112), (22, 100), (44, 20)], lambda t, q: RUBY, course=30, pane=44, thick=14)


def suit(d):
    """Down to where it shows."""
    if d[1] < -0.30:
        x = float(d @ np.cross(UP, FACE))
        if d @ FACE > 0 and abs(x) < 0.26 * (1 + d[1]):
            return JADE
        if d[1] < -0.80:
            return GOLD if int((x + 2) * 14) % 2 else JADE       # shorts, with something on them
        return RUBY
    return None


def shelf(w):
    w.part = "shelf"
    for i in range(-13, 14):
        for j in range(-13, 14):
            x, z = i * 70.0, j * 70.0
            if math.hypot(x, z) > 900 or (i % 4 == 0 and j % 4 == 0):
                continue
            w.plate(X * x + Z * z + UP * SHELF, UP, Z, (65, 14, 65), W.BLUE)


def build(w):
    reader(w)
    horn(w)
    fins(w)
    valves(w)
    dial(w)
    band(w)
    effects(w)
    wires(w)
    shelf(w)
    wall(w, hole=lambda d: d @ HORN > 0.955 or d[1] < -0.56)
    w.part = "floor"
    floor(w, UP, FLOOR, suit)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.1 and d[1] < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.62, -0.30)[k % 2], math.tau * (k + 0.5) / 18)
        if d @ HORN < 0.8:
            w.sow(d * 1110, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "tie", "hair", "mike", "player", "horn_", "horn", "cap", "fin", "spindle", "glow", "base", "glass", "needle", "scale", "station", "bezel", "rail", "gallery", "coconut", "pea", "tray", "wire", "shelf")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 900 - X * 330 + UP * 300, UP * 20, UP, 104),
    "reader": eye(FACE * 1000 + UP * 60 - X * 60, UP * -10, UP, 88),
    "horn": eye(-X * 470 + UP * 160 + Z * 200, HORN * 1100, UP, 104),
    "dial": eye(Z * 470 + UP * 230, Z * 1080 + UP * 60, UP, 112),
    "band": eye(-Z * 470 + UP * 330 - X * 100, -Z * 900 + UP * 430 - X * 60, UP, 116),
    "valves": eye(X * 380 - Z * 480 - UP * 130, X * 700 - Z * 100 - UP * 300, UP, 112),
    "fins": eye(X * 470 + UP * 330 + Z * 60, X * 850 + UP * 230 - Z * 300, UP, 100),
    "effects": eye(-X * 330 + Z * 460 - UP * 230, -X * 440 + Z * 700 - UP * 480, UP, 112),
}
PARTS = {"nucleus": "Cuckooclock", "membrane": "Honeycomb", "cytoplasm": ("Emmet", "streams"), "sky": "Robots"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Cicada", "element": "Mass", "count": 4},
    {"species": "WeaverBird", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Swift", "element": "Space", "count": 4},
    {"species": "Hobby", "element": "Mass", "count": 3},
]
HIVES = []
