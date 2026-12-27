"""Under a pier in August. Everything falls through sooner or later, and somebody is down there waiting for it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, turned

KEY = "fallsthrough"
SEED = 967
NAME = "Everything Falls Through"
DESCRIPTION = "Underneath a pier, on the hottest day of the year. Overhead is a roof of boards with the sun coming through in stripes, and on top of the boards is everybody. They are up there now, dropping things. The core is a beach ball that somebody cried about in 1974. There has been one chip so far this afternoon, and both of the gulls saw it. The crab has a shop, and gives fair prices, and will not say where he gets his stock."
ORIGIN = {
    "maker": "a pier company, that thought about what people would do on it and not about the gaps",
    "today": "nothing in a cell ever drops; here it is the only way anything arrives",
    "needs": "a roof with gaps the width of a penny, and feet that stand on the far side of it",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
WALL = 1130.0
DECK, TIDE = 650.0, -640.0
GAPS = {(-3, -1), (-3, 0), (4, 2), (4, 1), (1, -3), (1, -2), (-6, 2), (-6, 3), (6, -2)}


def at(la, lo):
    return UP * math.sin(la) + (X * math.cos(lo) + Z * math.sin(lo)) * math.cos(la)


def deck(w):
    """Mind the gaps. Nobody has."""
    for i in range(-8, 9):
        x = i * 112.0
        for j in range(-8, 9):
            z = j * 118.0 + (59 if i % 2 else 0)
            if math.hypot(x, z) > 930 or (i, j) in GAPS:
                continue
            w.part = "board"
            w.plate(X * x + UP * DECK + Z * z, UP, Z, (84, 24, 113), GOLD)
    w.part = "joist"
    for z in (-560, 0, 560):
        long = math.sqrt(930 ** 2 - z * z)
        for e in (-1, 1):
            w.rod([X * -long + UP * (DECK - 52) + Z * (z + 40 * e), X * long + UP * (DECK - 52) + Z * (z + 40 * e)], 26, 56, 84, RUBY, normal=UP, fill=0.95)


POSTS = [(-680, -440), (680, -440), (-740, 420), (740, 420), (0, -700)]


def posts(w):
    """Hold up the whole of the summer."""
    for n, (x, z) in enumerate(POSTS):
        foot = -math.sqrt(1090 ** 2 - x * x - z * z)
        foot = max(foot, TIDE - 60)
        c = X * x + Z * z
        w.part = "post"
        turned(w, c + UP * foot, UP, [(0, 58), (DECK - 88 - foot, 50)], lambda t, q: RUBY, course=62, pane=46, thick=16)
        w.part = "weed"                                         # up to where the sea comes
        for k in range(14):
            g = 2.4 * k
            o = X * math.cos(g) + Z * math.sin(g)
            y = TIDE + 60 + 21 * k
            drop = 60 + 28 * math.sin(k * 1.9 + n)
            w.rod([c + UP * y + o * 72, c + UP * (y - drop * 0.5) + o * 84, c + UP * (y - drop) + o * 78], 22, 10, 34, JADE, normal=o, fill=0.94)
    w.part = "brace"
    for a, b in (((-680, -440), (0, -700)), ((0, -700), (680, -440))):
        p, q = X * a[0] + Z * a[1], X * b[0] + Z * b[1]
        n = W.unit(np.cross(q - p, UP))
        for y0, y1, off in ((-330, 470, 74), (470, -330, -74)):
            w.rod([p + UP * y0 + n * off, q + UP * y1 + n * off], 26, 18, 62, GOLD if off > 0 else W.BLUE, normal=n, fill=0.95)


def swell(x, z):
    return 26 * math.sin(x * 0.0085 + 0.5 * math.sin(z * 0.004)) + 9 * math.sin(z * 0.013)


def shore(w):
    """In, but only just."""
    edge = lambda z: -90 + 70 * math.sin(z * 0.006)
    for i in range(-13, 14):
        for j in range(-13, 14):
            x, z = i * 72.0, j * 72.0
            if math.hypot(x, z) > 890:
                continue
            wet = x > edge(z)
            if wet:
                w.part = "sea"
                s = (swell(x + 5, z) - swell(x - 5, z)) / 10
                w.plate(X * x + Z * z + UP * (TIDE + swell(x, z)), W.unit(UP - X * s), Z, (66, 12, 68), JADE)
            else:
                w.part = "sand"
                w.plate(X * x + Z * z + UP * (TIDE + 34 + 10 * math.sin(x * 0.02 + z * 0.011)), UP, Z, (66, 12, 67), GOLD if (i * 5 + j * 3) % 11 == 0 else W.BLUE)
    w.part = "foam"
    pts = [X * (edge(z) - 6) + Z * z + UP * (TIDE + 62) for z in np.linspace(-840, 840, 40)]
    w.rod(pts, 40, 22, 40, W.BLUE, normal=UP, fill=0.8)


def feet(w):
    """Everybody."""
    crowd = ((-330, -210, 0.4, JADE, RUBY), (130, 170, 2.6, RUBY, JADE), (330, -330, 4.1, JADE, GOLD), (-160, 380, 5.4, RUBY, GOLD), (520, 210, 1.2, JADE, RUBY), (-570, 170, 3.4, RUBY, JADE), (30, -560, 0.9, JADE, RUBY))
    for x, z, f, cloth, shoe in crowd:
        go = X * math.cos(f) + Z * math.sin(f)
        side = np.cross(UP, go)
        for e in (-1, 1):
            c = X * x + Z * z + UP * (DECK + 26) + side * e * 58 + go * 26 * e
            roof = math.sqrt(max(1.0, 1100 ** 2 - c[0] ** 2 - c[2] ** 2)) - 24
            w.part = "shoe"
            for k in range(4):
                w.plate(c + go * (k * 36 - 34), UP, go, (62 if k < 3 else 48, 16, 34), shoe)
            for k in range(3):
                for h in (-0.9, 0.0, 0.9):
                    n = W.unit(UP * math.cos(h) + side * math.sin(h))
                    w.plate(c + go * (k * 34 - 2 + 26) + UP * (10 + (34 - 7 * k) * math.cos(h)) + side * 29 * math.sin(h), n, go, (30, 11, 32), shoe)
            w.part = "leg"
            w_ = roof - c[1]
            limb(w, [c + UP * 34 - go * 22, c + UP * w_ - go * 22 + side * e * -8], 34, cloth, 40, lambda t: 0.85 + 0.5 * t)


def gull(w, c, fwd, big, wings, open_):
    p, f, u, s = loose(c, UP, fwd)
    b = Big(w, c, big)
    w.part = "gull"
    ball(b, p(0, 0), 40, W.unit(f + u * 0.12), JADE, 21, 11, tall=1.45)
    ball(b, p(58, 38), 27, u, JADE, 17, 10)
    for e in (-1, 1):
        b.plate(p(68, 46, e * 29), W.unit(s * e + f * 0.4 + u * 0.2), u, (17, 12, 17), RUBY)
        for k in range(7):                                      # a wing is long and bent in the middle
            y = wings * (k * 15 if k < 4 else 45 + (k - 3) * 3)
            lean = W.unit(u - s * e * wings * (0.65 if k < 4 else 0.12))
            b.plate(p(6 - (0 if k < 3 else 9 * (k - 2)), 18 + y, e * (40 + 25 * k)), lean, f, (24, 10, 66 - 6 * k), RUBY if k > 4 else JADE)
        b.rod([p(-4, -36, e * 14), p(4, -76, e * 16)], 8, 8, 19, GOLD, normal=f, fill=0.94)
        b.plate(p(14, -80, e * 16), u, f, (24, 8, 32), GOLD)
    for j, h in ((0, open_), (1, -open_)):
        b.rod([p(86, 37 + 4 * h), p(122, 37 + 17 * h), p(144, 31 + 25 * h)], 22, 13, 19, GOLD, normal=u, fill=0.95)
    for k in range(-2, 3):
        b.plate(p(-70, 4, 11 * k), u, W.unit(-f + s * 0.16 * k), (10, 9, 40), RUBY if abs(k) == 2 else JADE)


def chip(w):
    """The one chip."""
    c = Z * 640 + UP * 190 + X * 10
    go = W.unit(X * 0.75 + UP * 0.35)
    v = W.unit(UP - go * float(go @ UP))
    s = np.cross(v, go)
    w.part = "chip"
    for k in range(5):
        for n in (v, -v, s, -s):
            w.plate(c + go * (k - 2) * 38 + n * 22, n, go, (42, 13, 36), GOLD)
    for e in (-1, 1):
        w.plate(c + go * e * 98, go, v, (40, 12, 40), GOLD)


def crab(w):
    """Fair prices."""
    c = -X * 420 + Z * 480 + UP * (TIDE + 150)
    p, f, u, s = loose(c, UP, X * 0.55 + Z)
    b = Big(w, c, 1.5)
    w.part = "crab"
    b_team = RUBY
    ball(b, p(0, 0), 66, u, b_team, 25, 12, tall=0.55)
    for e in (-1, 1):
        b.rod([p(48, 26, e * 20), p(56, 66, e * 22)], 9, 9, 20, b_team, normal=f, fill=0.94)
        ball(b, p(58, 78, e * 22), 15, u, JADE, 13, 9)
        b.plate(p(74, 78, e * 21), f, u, (13, 9, 14), RUBY)
        for k in range(3):
            q = 0.9 - 0.75 * k
            o = W.unit(s * e + f * q * 0.7)
            limb(b, [p(0, -8) + o * 62, p(0, 24) + o * 100, p(0, -46) + o * 138], 9, b_team, 18, lambda t: 1.2 - 0.6 * t)
        limb(b, [p(34, 4, e * 56), p(74, 10, e * 96), p(104, 40, e * 84)], 12, b_team, 20)
        ball(b, p(116, 62, e * 80), 27, u, b_team, 18, 11)
        for h in (-1, 1):
            b.rod([p(126, 82, e * 80 + h * 15), p(134, 108, e * 80 + h * 19), p(136, 126, e * 80 + h * 6)], 13, 12, 19, b_team, normal=f, fill=0.95)
    w.part = "coin"                                             # stock
    for n, (x, z, high) in enumerate(((150, -150, 5), (170, -80, 3), (170, 80, 6), (150, 150, 4), (215, 0, 2))):
        for k in range(high):
            w.ring(p(x * 1.35, -92 + 26 * k, z * 1.5), u, 38, 20, 13, 9, GOLD, fill=0.93)
        w.plate(p(x * 1.35, -92 + 26 * high - 10, z * 1.5), u, f, (46, 10, 46), GOLD)


def fallen(w):
    """This afternoon's."""
    c = X * 640 - Z * 330 + UP * 210                            # still going down
    go = W.unit(-UP + X * 0.30)
    w.part = "cone"
    turned(w, c + go * 150, -go, [(0, 5), (150, 62), (166, 66)], lambda t, q: GOLD, course=30, pane=30, thick=12)
    w.part = "ice"
    ball(w, c - go * 48, 66, -go, RUBY, 28, 13)
    ball(w, c - go * 140, 52, -go, JADE, 26, 13)
    for k, (h, r) in enumerate(((70, 15), (130, 12), (185, 9))):
        ball(w, c + UP * -h * 1.7 - X * 60 + Z * 20 * k, r + 5, UP, RUBY, 13, 9)
    c = -X * 690 + Z * 250 + UP * 60                            # one flip, no flop
    p, f, u, s = loose(c, W.unit(UP * 0.5 + X * 0.9), W.unit(UP * -0.6 + X * 0.3 - Z * 0.5))
    w.part = "flop"
    for k in range(9):
        g = (k - 4) / 4.6
        wide = 118 * math.sqrt(1 - g * g) * (0.84 if 2 < k < 5 else 1)
        for e in (-1, 1):
            w.plate(p(35 * (k - 4), 0, e * wide / 4), u, f, (wide / 2 * 0.93, 20, 33), JADE)
    w.part = "strap"
    for e in (-1, 1):
        w.rod([p(86, 16, 0), p(40, 58, e * 30), p(-34, 20, e * 52)], 18, 13, 25, GOLD, normal=u, fill=0.95)
    w.part = "penny"
    for k, (x, y, z) in enumerate(((-300, 480, -480), (-250, 330, -500), (440, 420, 470), (250, 520, -520), (420, 90, 640), (-470, 380, 470))):
        d = W.unit(np.array([math.sin(k * 2.1), 0.5 * math.cos(k), math.cos(k * 1.7)]))
        c = X * x + UP * y + Z * z
        w.ring(c, d, 34, 14, 13, 9, GOLD, fill=0.93)
        w.plate(c, d, W.tangent_pair(d)[0], (44, 9, 44), GOLD)
    w.part = "line"                                             # there is a man up there fishing
    c = X * 448 + Z * 60
    w.rod([X * 448 + UP * 1010 + Z * 236 - Z * 0, X * 560 + UP * 640 + Z * 236, X * 640 + UP * -150 + Z * 236], 9, 9, 52, W.BLUE, normal=Z, fill=0.95)
    q = X * 640 + UP * -170 + Z * 236
    w.part = "hook"
    w.rod([q, q - UP * 90, q - UP * 150 + X * 24, q - UP * 170 + X * 62, q - UP * 146 + X * 100, q - UP * 96 + X * 104], 17, 17, 27, JADE, normal=Z, fill=0.95)


def fish(w):
    """Knows about the man."""
    for x, z, y, big, turn in ((640, 330, -420, 1.0, 1), (560, 120, -480, 0.7, 1), (740, -90, -430, 0.8, -1)):
        c = X * x + Z * z + UP * y
        p, f, u, s = loose(c, UP, Z * -turn + X * 0.2)
        b = Big(w, c, 1.5 * big)
        w.part = "fish"
        ball(b, p(0, 0), 30, f, RUBY, 17, 10, tall=1.8)
        for e in (-1, 1):
            b.plate(p(32, 8, e * 25), W.unit(s * e + f * 0.4), u, (13, 11, 14), GOLD)
            b.rod([p(-52, 0), p(-88, e * 34)], 12, 18, 21, GOLD, normal=u, fill=0.95)
        b.plate(p(0, 42), s, f, (26, 10, 44), GOLD)


def sky(w):
    """And round the outside, a very nice day."""
    w.part = "wall"
    rows = 40
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        if math.sin(la) * WALL < TIDE - 60:
            continue
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 120)))
        for b in range(n):
            lo = math.tau * (b + 0.5 * (a % 2)) / n
            d = at(la, lo)
            if d[1] > 0.62 or (d[0] > 0.62 and -0.42 < d[1] < 0.44):     # the sun, and out to sea
                continue
            w.plate(d * WALL, d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.92, 14, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)


POLE = W.unit(UP * 0.16 + X * 0.14 + Z * 0.95)


def panels(d):
    """Six panels, blown up by somebody's uncle, who had to sit down."""
    q = W.unit(d)
    axis = POLE
    if abs(q @ axis) > 0.975:
        return JADE
    u, v = W.tangent_pair(axis)
    k = int(math.floor((math.atan2(float(q @ v), float(q @ u)) / math.tau + 1) * 6)) % 6
    return (GOLD, None, RUBY, None, JADE, None)[k]


def build(w):
    chip(w)
    gull(w, Z * 610 + X * -335 + UP * 170, X * 1 - UP * 0.1, 1.75, 0.9, 1.0)
    gull(w, Z * 600 + X * 355 + UP * 235, X * -1 - Z * 0.05, 1.75, -0.5, 0.75)
    gull(w, -Z * 760 - X * 60 + UP * 60, X * 0.8 + Z * 0.5, 1.9, 0.7, 0.2)
    crab(w)
    fallen(w)
    fish(w)
    feet(w)
    deck(w)
    posts(w)
    shore(w)
    sky(w)
    w.part = "floor"
    floor(w, POLE, FLOOR, panels)
    for n, d in enumerate(W.fibonacci(60)):
        if panels(d) is None:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k, (x, z) in enumerate(POSTS):
        for e in (-1, 1):
            o = W.unit(X * -x + Z * -z + np.cross(UP, X * x + Z * z) * e)
            w.sow(X * x + Z * z + o * 66 + UP * (-120 + 90 * e), o, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "chip", "gull", "crab", "coin", "cone", "ice", "flop", "strap", "penny", "hook", "line", "fish", "shoe", "leg", "board", "post", "weed", "joist", "brace", "foam", "sea", "sand")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 - X * 30 - UP * 150, UP * 40, UP, 104),
    "chip": eye(Z * 960 + UP * 160, Z * 600 + UP * 200 + X * 10, UP, 90),
    "deck": eye(X * -420 - Z * 420 - UP * 60, X * 120 + Z * 120 + UP * 640, Z, 104),
    "crowd": eye(X * -800 + UP * 830 - Z * 330, UP * 800, UP, 92),
    "crab": eye(X * -230 + Z * 860 + UP * -360, -X * 420 + Z * 480 + UP * -470, UP, 92),
    "ice": eye(X * 560 + Z * 60 + UP * 260, X * 640 - Z * 330 + UP * 160, UP, 100),
    "sea": eye(X * -40 + Z * 760 - UP * 330, X * 900 + Z * 60 - UP * 300, UP, 104),
    "line": eye(X * 330 + Z * 700 - UP * 60, X * 660 + Z * 230 - UP * 280, UP, 96),
}
PARTS = {"nucleus": "Helterskelter", "membrane": "Columns", "cytoplasm": ("Supper", "even"), "sky": "Parasol"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Space"), ("Firefly", "Charge"), ("Isopod", "Mass"), ("Harvestman", "Time"))]
HIVES = []
