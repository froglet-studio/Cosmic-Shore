"""A cave at the bottom of a deep cold lake, and the lady that everybody comes to see."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, turned

KEY = "nosuchthing"
SEED = 1409
NAME = "There Is No Such Thing as Tourists"
DESCRIPTION = "A cave at the bottom of a lake, a very long way down, where it is always about a quarter past nine in the evening. The core is the lady of the lake, or most of her. The rest goes up, and has a hat on. She has lived here since the ice, and she does not believe in tourists. Her sister says that she saw one. It was on the bank, in a yellow coat, eating a sandwich. But it was a long way off, and there was a mist, and her sister has a glass eye. There are the pictures, of course. They are all blurred. Anybody can do that with a log. Things do come down, boots and flasks and so on. She keeps them, and tells herself that it is the wind."
ORIGIN = {
    "maker": "cold water, a long neck, and some doubt",
    "today": "two kinds of cell can live a street apart for ever, and each think the other is a story",
    "needs": "a cave under water with a boat for a ceiling, a long neck going up, and lost property all round",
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


def rock(w, open_, rows=28, wide=164):
    """The cave itself: big plates, none of them quite straight."""
    w.part = "rock"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if open_(d):
                continue
            j = math.sin(a * 3.1 + b * 1.7)
            t = W.unit(np.cross(UP, d) + UP * 0.10 * j)
            w.plate(d * (WALL + 6 + 16 * j), W.unit(d + t * 0.20 * j + UP * 0.12 * math.cos(b * 2.3 + a)), t, (math.pi * WALL / rows * 0.88, 24, math.tau * math.cos(la) * WALL / n * 0.90), W.BLUE)


def ledge(w, c, o, down, team=None, wide=2, deep=(-1, 2)):
    """Somewhere to stand, `down` below c."""
    t = np.cross(UP, o)
    w.part = "ledge"
    for i in range(-wide, wide + 1):
        for j in range(deep[0], deep[1] + 1):
            w.plate(c - UP * down + t * 88 * i + o * 76 * j, UP, o, (82, 28, 70), team if team and (i + j) % 3 == 0 else W.BLUE)


def boat(w, c, go, team):
    """With the lamp turned down."""
    p, f, u, s = loose(c, UP, go)
    w.part = "boat"
    for a in range(4):
        for e in (-1, 1):
            pts = [p(x, -70 + 40 * a + 60 * (abs(x) / 270) ** 3, e * (46 + 24 * a) * math.sqrt(max(0.0, 1 - (x / (262 + 10 * a)) ** 2))) for x in np.linspace(-258, 258, 15)]
            w.rod(pts, 36, 12, 48, GOLD if a == 3 else team, normal=lambda q, e=e: W.unit(s * e - u * 0.35), fill=0.94)
    for x in (-110, 40):
        w.plate(p(x, 10), u, s, (46, 12, 170), W.BLUE)
    for e in (-1, 1):
        w.rod([p(0, 60, 70 * e), p(-60, -40, 250 * e)], 14, 14, 50, GOLD, normal=u, fill=0.95)
        w.plate(p(-72, -62, 280 * e), f, s * e - u * 0.35, (44, 10, 74), GOLD)


def lady(w):
    """Most of her."""
    side = np.cross(UP, FACE)
    w.part = "head"
    h = UP * 740 - X * 400 + Z * 400
    look = W.unit(FACE * 0.62 + X * 0.62 - UP * 0.48)
    p, f, u, s = loose(h, UP, look)
    ball(w, h, 122, UP, JADE, 42, 22)
    limb(w, [p(50, -56), p(130, -72), p(180, -78)], 84, JADE, 36, lambda t: 1.0 - 0.25 * t)
    for e in (-1, 1):
        q = p(98, 66, 72 * e)
        m = W.unit(f * 0.9 + s * 0.45 * e + u * 0.25)
        a = W.unit(np.cross(u, m))
        b = np.cross(m, a)
        for r, team, wide in ((14, RUBY, 24), (42, W.BLUE, 24), (66, GOLD, 18)):
            many = max(5, int(math.tau * r / 28))
            for k in range(many):
                g = math.tau * k / many
                o = a * math.cos(g) + b * math.sin(g)
                w.plate(q + o * r + m * (24 - 0.2 * r), m, o, (math.tau * r / many * 0.9, 14, wide), team)
        w.plate(p(214, -52, 28 * e), f, u, (18, 12, 24), RUBY)
        w.rod([p(196, -84, 66 * e), p(212, -104, 36 * e), p(216, -112, 0)], 9, 12, 26, RUBY, normal=f, fill=0.95)
    w.part = "hat"                                              # and has a hat on
    turned(w, p(-22, 104), W.unit(UP * 0.95 - f * 0.3), [(0, 98), (22, 100), (34, 150), (62, 150), (92, 70), (98, 12)], lambda t, q: RUBY if t < 0.24 else GOLD if int(q * 14 / math.tau) % 3 == 0 else RUBY, course=26, pane=36, thick=13)
    ball(w, p(-52, 226), 32, UP, GOLD, 20, 12)
    w.part = "neck"
    limb(w, [UP * 420 + X * 40, UP * 580 + X * 90, UP * 740 + X * 30, UP * 810 - X * 130 + Z * 130, UP * 790 - X * 300 + Z * 290], 112, lambda k, n: JADE if k % 5 else GOLD, 42, lambda t: 1.2 - 0.5 * t)
    w.part = "belly"
    for a in range(9):
        y = 0.72 - 0.17 * a
        for x in range(-2, 3):
            q, m = spot(FACE, 0.17 * x * (1 - 0.35 * abs(y)), y, 478)
            w.plate(q, m, UP, (72, 20, 66), GOLD if a % 2 else W.BLUE)
    w.part = "flipper"
    for e in (-1, 1):
        for front in (1, -1):
            a = W.unit(side * e * 0.85 - UP * 0.42 + FACE * 0.32 * front) * 480
            go = W.unit(side * e * 0.72 - UP * 0.30 + FACE * 0.62 * front)
            for k in range(6):
                for j in range(-2, 3):
                    wide = 40 * (1.0 - 0.10 * abs(k - 2))
                    back = W.unit(np.cross(go, UP))
                    w.plate(a + go * (40 + 62 * k) + back * wide * 0.9 * j - UP * (0.9 * k * k + 3 * j * j), W.unit(UP + go * 0.03 * k), go, (wide * 0.86, 28, 60), JADE)
    w.part = "tail"
    limb(w, [-FACE * 430 - UP * 100, -FACE * 600 - UP * 160, -FACE * 740 - UP * 90, -FACE * 800 + UP * 90, -FACE * 720 + UP * 230], 110, lambda k, n: JADE if k % 5 else GOLD, 42, lambda t: 1.15 - 0.95 * t)
    w.part = "hump"
    for k, (z, r) in enumerate(((-0.34, 110), (-0.80, 90))):
        ball(w, W.unit(UP + FACE * z) * 450, r, UP, JADE, 42, 20)


def picture(w, c, look, k):
    """All of them blurred."""
    s = np.cross(UP, look)
    w.part = "picture"
    for i in range(-3, 4):
        for j in range(-2, 3):
            x, y = i * 34, j * 34
            edge = abs(i) == 3 or abs(j) == 2
            man = abs(i - (k % 3 - 1)) <= (0 if j > 0 else 1) and j < 2
            w.plate(c + s * x + UP * y, look, UP, (32, 14, 32), GOLD if edge else RUBY if man else W.BLUE)


def lost(w):
    for k, lo in enumerate((0.72, 2.55, 3.25, 3.95, 4.65)):
        o = at(0, lo)
        picture(w, o * 940 + UP * (170 + 70 * (-1) ** k), W.unit(-o - UP * 0.1), k)
    o = at(0, 0.62)
    c = o * 850 - UP * 330
    w.part = "boot"                                             # boots, and flasks, and so on
    for e, team in ((-1, GOLD), (1, GOLD)):
        q = c + np.cross(UP, o) * 90 * e
        turned(w, q - UP * 60, UP, [(0, 50), (120, 46), (210, 58)], lambda t, g, team=team: team if t < 0.88 else RUBY, course=34, pane=36, thick=13)
        limb(w, [q - UP * 34, q - UP * 44 - o * 60, q - UP * 50 - o * 130], 44, team, 32, lambda t: 1.0 - 0.12 * t)
    ledge(w, c, o, 116, JADE, 1, (-2, 1))
    o = at(0, 2.62)
    c = o * 850 - UP * 330
    w.part = "flask"
    turned(w, c - UP * 90, UP, [(0, 60), (8, 76), (200, 76), (224, 50), (234, 58), (300, 54), (308, 10)], lambda t, g: RUBY if t < 0.62 and int(g * 10 / math.tau) % 3 else GOLD if t < 0.72 else JADE, course=34, pane=40, thick=14)
    ledge(w, c, o, 112, JADE, 1, (-1, 1))
    o = at(0, 3.55)
    c = o * 850 - UP * 300
    w.part = "camera"
    p, f, u, s = loose(c, UP, -o)
    for e in (-1, 0, 1):
        limb(w, [p(0, 30, 10 * e), p(-40 + 90 * abs(e), -130, 90 * e)], 13, GOLD, 34)
    for i in range(-2, 3):
        for j in range(-1, 2):
            for z in (-38, 38):
                w.plate(p(z, 90 + 40 * j, 40 * i), f, u, (37, 16, 37), RUBY)
    turned(w, p(50, 90), f, [(0, 42), (60, 48), (64, 34), (66, 6)], lambda t, g: JADE if t < 0.7 else W.BLUE, course=24, pane=28, thick=11)
    w.plate(p(0, 168, 60), f, u, (30, 24, 24), GOLD)
    ledge(w, c, o, 150, JADE, 1, (-1, 1))
    o = at(0, 4.72)
    c = o * 860 - UP * 300
    w.part = "umbrella"
    limb(w, [c - UP * 130, c + UP * 160], 11, GOLD, 34)
    for j in range(8):
        for i in range(4):
            g = math.tau * j / 8
            v = X * math.cos(g) + Z * math.sin(g)
            r = 40 + 46 * i
            w.plate(c + UP * (170 - 0.0042 * r * r) + v * r, W.unit(UP + v * 0.0084 * r), v, (r * 0.72, 13, 43), RUBY if j % 2 else JADE)
    ledge(w, c, o, 150, JADE, 1, (-1, 1))
    c = UP * 860 + X * 440 - Z * 260
    boat(w, c, W.unit(X * 0.35 + Z * 0.9), RUBY)
    w.part = "bubble"
    for k in range(22):
        t = k / 22
        r = 22 + 26 * ((k * 0.618) % 1)
        ball(w, UP * (480 + 320 * t) + FACE * (900 - 260 * t) + X * (150 + 90 * math.sin(k * 1.7)), r, UP, W.BLUE, 18, 8) if k % 3 == 0 else None
    w.part = "weed"
    for k in range(20):
        d = at(-0.62 - 0.35 * ((k * 0.7549) % 1), math.tau * k * 0.5698)
        a = d * 1110
        limb(w, [a, a * 0.95 + UP * 90 + X * 24, a * 0.90 + UP * 200 - X * 24, a * 0.88 + UP * (290 + 60 * (k % 3))], 24, JADE if k % 3 else GOLD, 36, lambda t: 1.2 - 0.85 * t)


def build(w):
    lady(w)
    lost(w)
    rock(w, lambda d: d[1] > 0.72 + 0.05 * math.sin(6 * math.atan2(d[2], d[0])))
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ FACE > -0.1 else RUBY if d[1] < 0.1 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.50, -0.10)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "head", "hat", "neck", "belly", "flipper", "tail", "hump", "boot", "flask", "camera", "umbrella", "picture", "boat", "ledge", "weed", "bubble", "rock")
    room.open_starts(w)

CUT = ("hump",)
SHOTS = {
    "whole": eye(Z * 1000 + X * 330 + UP * 120, UP * 190, UP, 122),
    "head": eye(FACE * 960 + X * 120 + UP * 330, UP * 700 - X * 330 + Z * 330, UP, 96),
    "boots": eye(-X * 100 + Z * 960 - UP * 60, at(-0.24, 0.62) * 870, UP, 84),
    "lost": eye(-X * 460 + Z * 460 - UP * 40, at(-0.10, 3.1) * 920, UP, 108),
    "boat": eye(X * 560 - Z * 420 - UP * 60, UP * 760 - X * 300, UP, 104),
    "back": eye(-Z * 760 + X * 560 + UP * 120, UP * 60 - X * 60, UP, 118),
}
PARTS = {"nucleus": "Meander", "membrane": "Dinghies", "cytoplasm": ("Downscope", "clumps"), "sky": "Lookout"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Harvestman", "Time"), ("Isopod", "Mass"), ("Olm", "Space"), ("Firefly", "Charge"))]
HIVES = []
