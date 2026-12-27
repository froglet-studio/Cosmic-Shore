"""An optician's, from the eye's side: the core is the eye, and there are five lenses between it and the letters."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, angle, ball, eye, floor, limb, loose, turned

KEY = "betterwithout"
SEED = 929
NAME = "Better With, or Better Without"
DESCRIPTION = "An optician's, in the dark, with the good chart lit. The core is the eye that has come about its headaches. Five lenses stand in front of it, one behind another, and light comes down through all of them from the letters at the far end. You can fly it either way. The optician is leaning in with a small lamp, much closer than anybody has been in years, and is trying not to breathe. Round the walls there are a hundred and thirteen pairs of spectacles, and every one of them is looking at you."
ORIGIN = {
    "maker": "ground by hand from sand, and tried on one at a time",
    "today": "everybody in a cell looks at the core; here it looks back, and cannot make them out",
    "needs": "a core with an iris, rings that narrow the light, and a wall that wears glasses",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
LOOK = np.array([1.0, 0.0, 0.0])                                # where the eye looks: at the chart
SIDE = np.cross(UP, LOOK)
LENSES = ((548, 214, GOLD), (640, 236, JADE), (732, 222, RUBY), (824, 196, JADE), (916, 170, GOLD))
WALL = 1104.0


def at(la, lo):
    return UP * math.sin(la) + (LOOK * math.cos(lo) + SIDE * math.sin(lo)) * math.cos(la)


def iris(d):
    """A pupil, a ring of fibres, and a few red threads, because it was a late night."""
    g = angle(d, LOOK)
    if g < 0.21:
        return RUBY
    if g < 0.55:
        return JADE
    if g < 0.62:
        return RUBY
    f = math.atan2(d @ UP, d @ SIDE)
    if g < 1.7 and abs(math.sin(2.5 * f + 0.55 * math.sin(g * 9))) < 0.10:
        return GOLD
    return None


FONT = {
    "E": ("####", "#...", "###.", "#...", "####"), "F": ("####", "#...", "###.", "#...", "#..."), "P": ("###.", "#..#", "###.", "#...", "#..."),
    "T": ("###", ".#.", ".#.", ".#.", ".#."), "O": (".##.", "#..#", "#..#", "#..#", ".##."), "Z": ("####", "..#.", ".#..", "#...", "####"),
    "L": ("#..", "#..", "#..", "#..", "###"), "D": ("###.", "#..#", "#..#", "#..#", "###."), "C": (".###", "#...", "#...", "#...", ".###"),
}


def chart(w):
    """The bottom line is not a word. People have guessed."""
    w.part = "board"
    y = 330.0
    for text, px, team in (("E", 47, GOLD), ("FP", 30, GOLD), ("TOZ", 21, GOLD), ("LPED", 15, RUBY)):
        width = sum(len(FONT[c][0]) + 1.4 for c in text) - 1.4
        x = -width / 2
        w.part = "letter"
        for c in text:
            for a, row in enumerate(FONT[c]):
                for b, v in enumerate(row):
                    if v == "#":
                        q = LOOK * 1030 + UP * (y - px * (a + 0.5)) + SIDE * px * (x + b + 0.5)
                        w.plate(q, LOOK, UP, (px * 0.92, 17, px * 0.92), team)
            x += len(FONT[c][0]) + 1.4
        y -= px * 5 + 46
    w.part = "back"
    for a in range(9):
        for b in range(5):
            w.plate(LOOK * 1062 + UP * (21 + (a - 4) * 82) + SIDE * (b - 2) * 84, LOOK, UP, (79, 9, 77), W.BLUE)
    w.part = "board"
    for e in (-1, 1):
        w.rod([LOOK * 1040 + UP * 372 + SIDE * 214 * e, LOOK * 1040 - UP * 330 + SIDE * 214 * e], 26, 18, 50, JADE, normal=LOOK, fill=0.95)
        w.rod([LOOK * 1040 + UP * 21 + UP * 366 * e + SIDE * -190, LOOK * 1040 + UP * 21 + UP * 366 * e + SIDE * 190], 26, 18, 50, JADE, normal=LOOK, fill=0.95)


def lenses(w):
    """Click. Or now. Click. And now."""
    for n, (x, r, team) in enumerate(LENSES):
        c = LOOK * x
        w.part = "lens"
        w.ring(c, LOOK, r, 30, 21, 28, team, fill=0.95)
        w.ring(c, LOOK, r + 26, 15, 18, 30, W.BLUE, fill=0.95)
        w.part = "handle"                                       # each on its own little arm, from the rail above
        g = 0.32 * (n - 2)
        o = UP * math.cos(g) + SIDE * math.sin(g)
        w.rod([c + o * (r + 46), c + o * (r + 128)], 24, 17, 40, team, normal=LOOK, fill=0.95)
        w.part = "glint"
        for a in range(4):
            f = 2.2 + 0.17 * a
            q = UP * math.sin(f) + SIDE * math.cos(f)
            w.plate(c + q * r * 0.72, LOOK, np.cross(LOOK, q), (15, 8, r * 0.11), W.BLUE)
    w.part = "rail"
    pts = [LOOK * x + UP * 402 for x in np.linspace(500, 990, 12)]
    w.rod(pts, 26, 22, 44, JADE, normal=UP, fill=0.95)


def light(w):
    """Every line bends a little at each glass, and they meet where they ought to."""
    w.part = "ray"
    stops = [(1006, 120), (916, 146), (824, 160), (732, 150), (640, 118), (548, 84), (466, 46)]
    for k in range(9):
        f = math.tau * k / 9 + 0.1
        o = UP * math.sin(f) + SIDE * math.cos(f)
        for (a, r0), (b, r1) in zip(stops, stops[1:]):
            p, q = LOOK * (a - 13) + o * r0, LOOK * (b + 21) + o * r1
            w.rod([p, q], 10, 10, np.linalg.norm(p - q) / 2, GOLD if k % 3 else W.BLUE, normal=o, fill=0.93)


def pair(w, d, k, team, shape, far=WALL - 34):
    """A pair of spectacles with nobody in them."""
    c = d * far
    f = -d
    u = W.unit(UP - f * float(UP @ f))
    s = np.cross(u, f)
    w.part = "specs"
    for e in (-1, 1):
        m = c + s * e * 47 * k
        if shape == 2:                                          # square ones
            for a in range(4):
                g = math.pi / 2 * a
                o = s * math.cos(g) + u * math.sin(g)
                w.plate(m + o * 32 * k, f, np.cross(f, o), (13 * k, 13, 58 * k), team)
        else:
            w.ring(m, f, 34 * k, 13, 13 * k, 12 if shape else 9, team, fill=0.95)
        w.rod([c + s * e * 86 * k, c + s * e * 98 * k + f * 14, c + s * e * 98 * k - f * 50], 11, 11, 28, team, normal=u, fill=0.94)
    w.plate(c + u * 9 * k + f * 3, f, s, (11, 12, 20 * k), team)


def shelves(w):
    """Row upon row of them."""
    n = 0
    for a, la in enumerate((-0.74, -0.44, -0.14, 0.16, 0.46, 0.76)):
        many = int(round(math.tau * math.cos(la) * WALL / 330))
        for b in range(many):
            lo = math.tau * (b + 0.5 * (a % 2)) / many
            d = at(la, lo)
            if angle(d, LOOK) < 0.42 or angle(d, DOC) < 0.40 or angle(d, TEST) < 0.34:
                continue
            pair(w, d, 1.25, (RUBY, GOLD, JADE)[a % 3], (a + b) % 3)
            n += 1
        w.part = "shelf"
        rows = int(round(math.tau * math.cos(la - 0.09) * WALL / 104))
        for b in range(rows):
            d = at(la - 0.09, math.tau * (b + 0.5) / rows)
            if angle(d, LOOK) < 0.36 or angle(d, DOC) < 0.36 or angle(d, TEST) < 0.31:
                continue
            w.plate(d * (WALL - 16), UP, W.unit(np.cross(UP, d)), (58, 13, 97), W.BLUE)


def rack(w):
    """The ones that turn round, if you push. You can fly through these."""
    for tier, (y, many) in enumerate(((-150, 9), (150, 9))):
        for b in range(many):
            lo = 1.35 + (math.tau - 2.7) * (b + 0.5 * tier + 0.25) / many
            r = 735
            d = W.unit((LOOK * math.cos(lo) + SIDE * math.sin(lo)) * r + UP * y)
            if angle(d, DOC) < 0.52 or angle(d, TEST) < 0.45:
                continue
            pair(w, d, 2.35, (GOLD, JADE, RUBY)[(b // 3 + tier) % 3], (b + tier) % 3, 755)
    w.part = "wire"
    for y in (-290, 0, 290):
        pts = [(LOOK * math.cos(a) + SIDE * math.sin(a)) * math.sqrt(800.0 ** 2 - y * y) + UP * y for a in np.linspace(1.75, 4.55, 42)]
        w.rod(pts, 17, 15, 52, JADE if y else GOLD, normal=lambda q: W.unit(q), fill=0.94)


DOC = W.unit(LOOK * 0.62 + SIDE * -0.78 + UP * 0.06)
TEST = W.unit(LOOK * 0.30 + SIDE * 0.95 + UP * 0.02)


def optician(world):
    """Has had an onion, and knows it."""
    c = DOC * 735
    w = Big(world, c, 1.0)
    p, f, u, s = loose(c, UP, W.unit(LOOK * 452 - c))
    w.part = "optic"
    for e in (-1, 1):                                           # half-moon glasses, and the eyes above them
        n = W.unit(f + s * e * 0.36 + u * 0.10)
        w.ring(c + n * 178, n, 37, 14, 14, 12, JADE, fill=0.95)
        w.ring(c + n * 180, n, 12, 14, 14, 6, RUBY, fill=0.95)
        w.rod([c + n * 176 - s * 34 + u * 66 * 1.0, c + n * 182 + u * 76, c + n * 176 + s * 34 + u * 66], 17, 14, 34, RUBY, normal=f, fill=0.95)
    w.part = "nose"
    w.rod([c + f * 164 + u * 6, c + f * 200 - u * 36], 40, 34, 26, GOLD, normal=f, taper=lambda t: 0.75 + 0.45 * t, fill=0.95)
    w.part = "mouth"                                            # held shut
    w.rod([c + f * 150 - u * 74 - s * 32, c + f * 160 - u * 70, c + f * 150 - u * 74 + s * 32], 13, 14, 32, RUBY, normal=f, fill=0.95)
    w.part = "face"
    ball(w, c, 150, u, GOLD, 44, 14, tall=1.10)
    w.part = "hair"
    for e in (-1, 1):
        for k in range(5):
            w.plate(c + s * e * (160 + 4 * k) + u * (16 + 30 * k - 20) - f * (26 + 14 * k), W.unit(s * e + u * 0.2 * k), f, (28, 18, 96 - 8 * k), RUBY)
    w.part = "coat"
    base = c - u * 176 - f * 40
    turned(w, base, -u, [(0, 84), (60, 150), (190, 176)], lambda t, q: JADE, course=52, pane=62, thick=14)
    w.part = "arm"
    limb(w, [p(-10, -238, 150), p(120, -190, 178), p(176, -60, 120)], 33, JADE, 40)
    ball(w, p(182, -26, 112), 36, u, GOLD, 24, 12)
    w.part = "torch"
    q, aim = p(196, 22, 100), None
    aim = W.unit(LOOK * 440 - q)
    w.rod([q - aim * 46, q + aim * 30], 27, 27, 36, RUBY, normal=u, fill=0.95)
    w.ring(q + aim * 46, aim, 19, 16, 11, 8, JADE, fill=0.95)


def dots(w):
    """What number do you see? There is always somebody who says a horse."""
    c = TEST * 1010
    f = -TEST
    u = W.unit(UP - f * float(UP @ f))
    s = np.cross(u, f)
    seven = ("##..####", ".#.....#", ".#....#.", ".#...#..", ".#..#...", ".#..#...", "###.#...")
    w.part = "dot"
    for k in range(230):
        r, g = 252 * math.sqrt((k + 0.5) / 230), 2.39996 * k
        x, y = r * math.cos(g), r * math.sin(g)
        a, b = int((168 - y) / 48), int((x + 168) / 42)
        on = 0 <= a < 7 and 0 <= b < 8 and y < 168 and x > -168 and seven[a][b] == "#"
        big = 23 + 5 * math.sin(k * 1.7)
        w.plate(c - s * x + u * y, f, u * math.cos(k) + s * math.sin(k), (big, 14, big), GOLD if on else JADE if k % 4 else W.BLUE)
    w.part = "frame"
    w.ring(c, f, 286, 26, 22, 34, RUBY, fill=0.95)


def tray(w):
    """Spares."""
    for k in range(9):
        d = W.unit(at(-1.02 + 0.10 * (k % 2), 2.0 + 0.44 * k))
        c = d * 760
        a = W.unit(-d * 0.4 + W.fibonacci(9)[k] + UP * 0.6)
        w.part = "spare"
        ball(w, c, 66, a, lambda o, a=a: RUBY if o @ a > 0.93 else (JADE, GOLD, RUBY)[0 if o @ a > 0.70 else 1] if o @ a > 0.70 else W.BLUE, 27, 12)


def wall(w):
    w.part = "wall"
    rows = 40
    for a in range(rows):
        la = -1.45 + 2.9 * (a + 0.5) / rows
        n = max(4, int(round(math.tau * math.cos(la) * 1130 / 108)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if angle(d, LOOK) < 0.30 or angle(d, TEST) < 0.27 or abs(la) < 1.1 and a % 5 == 2 or d[1] > 0.90:
                continue
            w.plate(d * 1136, d, W.unit(np.cross(UP, d)), (2.9 / rows * 1130 * 0.92, 13, math.tau * math.cos(la) * 1130 / n * 0.93), W.BLUE)


def build(w):
    chart(w)
    lenses(w)
    light(w)
    optician(w)
    dots(w)
    tray(w)
    rack(w)
    shelves(w)
    wall(w)
    w.part = "floor"
    floor(w, LOOK, FLOOR, iris, pane=58)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ LOOK < 0.2:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for n, d in enumerate(W.fibonacci(70)):
        if angle(d, LOOK) > 0.6 and angle(d, DOC) > 0.55 and angle(d, TEST) > 0.45:
            w.sow(d * 1120, -d, (W.WATER, W.LEDGE)[n % 2])
    Q.first(w, "optic", "nose", "mouth", "torch", "arm", "face", "hair", "ray", "lens", "handle", "rail", "letter", "dot", "specs", "wire")
    room.open_starts(w)


SHOTS = {
    "whole": eye(LOOK * 640 - SIDE * -560 + UP * 420, LOOK * 520 - SIDE * 200 - UP * 30, UP, 104),
    "chart": eye(LOOK * 690 + UP * 40, LOOK * 1030 + UP * 15, UP, 100),
    "eye": eye(LOOK * 985 + UP * 30, LOOK * 440, UP, 96),
    "optician": eye(LOOK * 470 + SIDE * -215 + UP * 60, DOC * 735 - UP * 15, UP, 92),
    "seventeen": eye(TEST * 560 + UP * 120, TEST * 1010, UP, 84),
    "specs": eye(at(0.12, 1.75) * 700, at(0.02, 2.75) * 860, UP, 96),
}
PARTS = {"nucleus": "Stargazers", "membrane": "Watchers", "cytoplasm": ("Kitchen", "clumps"), "sky": "Eyepieces"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Earthstar", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Morel", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Space"), ("Firefly", "Mass"), ("Copepod", "Charge"), ("PeacockSpider", "Time"), ("Isopod", "Space"))]
HIVES = []
