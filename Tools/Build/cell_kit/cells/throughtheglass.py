"""The inside of a goldfish bowl, with a cat outside it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, hull, line, polygon, tube, turned

KEY = "throughtheglass"
SEED = 443
NAME = "Through the Glass"
DESCRIPTION = "The inside of a goldfish bowl, and that is a cat. It has been there since lunch. The fish have seen it so often that they have stopped mentioning it, and anyway they forget. There is a castle, a diver who has never found anything, and a paw that comes in over the top now and then to test the water."
ORIGIN = {
    "maker": "filled from a jug and furnished from a shop, by somebody who also has a cat",
    "today": "a cell's wall keeps the inside in; from here it is keeping something out",
    "needs": "a giant that watches a cell from outside and follows whoever moves",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.0, 1.0, 0.0]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


CAT = at(0.10, 0.6)                                             # where it is looking in
_u = W.unit(AXIS - CAT * float(AXIS @ CAT))
_s = np.cross(_u, CAT)
HEAD = polygon([(-0.62, -0.10), (-0.60, 0.22), (-0.66, 0.66), (-0.30, 0.44), (0.30, 0.44), (0.66, 0.66), (0.60, 0.22), (0.62, -0.10), (0.42, -0.42), (0.0, -0.54), (-0.42, -0.42)])


def on_cat(x, y, r=WALL - 10):
    return W.unit(CAT + _s * x + _u * y) * r


def flat(d):
    z = float(d @ CAT)
    return (float(d @ _s) / z, float(d @ _u) / z) if z > 0.4 else (9.0, 9.0)


def pupil(x, y, more=0.0):
    """The eyes are holes, and the sky is behind them."""
    return any(((x - e * 0.27) / (0.165 + more)) ** 2 + ((y - 0.08) / (0.135 + more)) ** 2 < 1 for e in (-1, 1))


def cat(w):
    """A face as wide as the bowl, pressed up to the glass."""
    w.part = "iris"
    for e in (-1, 1):
        c = lambda a, r: on_cat(e * 0.27 + (0.165 + r) * math.cos(a), 0.08 + (0.135 + r) * math.sin(a), WALL - 22)
        w.rod([c(a, 0.02) for a in np.linspace(0, math.tau, 29)[:-1]], 46, 34, 44, GOLD, normal=lambda p: p, closed=True, fill=0.95)
        w.rod([on_cat(e * 0.27 + 0.020 * math.sin(math.pi * t), 0.08 + 0.24 * (t - 0.5), WALL - 6) for t in np.linspace(0, 1, 9)], 44, 26, 36, JADE, normal=lambda p: p, fill=0.95)
    w.part = "nose"
    for x, y in ((-0.045, -0.125), (0.045, -0.125), (0.0, -0.165)):
        w.plate(on_cat(x, y, WALL - 30), CAT, _u, (84, 24, 52), GOLD)
    w.part = "mouth"
    w.rod([on_cat(0, -0.19, WALL - 26), on_cat(0, -0.25, WALL - 26)], 26, 20, 40, GOLD, normal=CAT)
    for e in (-1, 1):
        w.rod([on_cat(e * 0.17 * t, -0.25 - 0.06 * math.sin(math.pi * t), WALL - 26) for t in np.linspace(0.05, 1, 9)], 26, 20, 34, GOLD, normal=lambda p: p, fill=0.95)
    w.part = "whisker"
    for e in (-1, 1):
        for k in (-1, 0, 1):
            w.rod([on_cat(e * (0.24 + 0.62 * t), -0.17 + k * (0.05 + 0.12 * t), WALL - 40 - 60 * t) for t in np.linspace(0, 1, 12)], 17, 14, 52, JADE, normal=lambda p: p, fill=0.95)
    w.part = "ear"
    for e in (-1, 1):
        w.rod([on_cat(e * x, y, WALL - 24) for x, y in ((0.54, 0.34), (0.585, 0.54), (0.42, 0.43))], 40, 22, 50, GOLD, normal=CAT, closed=True, fill=0.94)
    w.part = "cat"
    step = 0.074
    for a in range(-8, 11):
        for b in range(-10, 11):
            x, y = (b + 0.5 * (a % 2)) * step, a * step
            if HEAD(x, y, 0.0) and not pupil(x, y, 0.055):
                w.plate(on_cat(x, y, WALL + 4), W.unit(on_cat(x, y)), _u, (step * WALL * 0.92 / (1 + x * x + y * y), 16, step * WALL * 0.92 / (1 + x * x + y * y)), RUBY)


def paw(w):
    """It comes in over the top now and then."""
    lean = W.unit(CAT * 0.35 + _s * 0.9)
    c = lambda y, x: AXIS * y + lean * x
    w.part = "paw"
    tube(w, [c(1150, 200), c(1040, 190), c(930, 130), c(830, 40), c(765, -20)], lambda t: 82 + 14 * t, lambda t: 76 + 12 * t, np.cross(AXIS, lean), lambda t, f: RUBY, pane=50)
    e = c(728, -52)
    go = W.unit(c(728, -52) - c(800, 20))
    s = np.cross(AXIS, lean)
    n = np.cross(go, s)
    for k in range(4):
        q = e + s * (k - 1.5) * 58 + go * (16 if k in (1, 2) else 0)
        for o in W.fibonacci(20):
            w.plate(q + o * 30, o, W.unit(np.cross(o, go) + 1e-6), (22, 10, 22), RUBY)
        w.part = "claw"
        w.rod([q + go * 34, q + go * 62 - n * 6, q + go * 84 - n * 22], 16, 13, 20, GOLD, normal=s, taper=lambda t: 1 - 0.7 * t, fill=0.95)
        w.part = "paw"


def fish(w, c, go, up, S, i):
    """A goldfish, hollow, with its mouth open. You can go in there."""
    up = W.unit(up - go * float(up @ go))
    s = np.cross(up, go)
    w.part = "fish"
    eyes_ = [c + go * 66 * S + up * 16 * S + s * e * 60 * S for e in (-1, 1)]
    hull(w, c, go, up, [(-150 * S, 26 * S, 13 * S, 0), (-80 * S, 72 * S, 40 * S, 0), (0, 98 * S, 64 * S, 4), (70 * S, 82 * S, 58 * S, 4), (132 * S, 46 * S, 38 * S, 0)], GOLD, pane=44 * S, thick=11,
         skip=lambda q: min(np.linalg.norm(q - e) for e in eyes_) < 30 * S)
    w.part = "gaze"
    for e, q in zip((-1, 1), eyes_):
        w.ring(q, s, 23 * S, 15 * S, 12, 10, JADE, fill=0.95)
        w.add(q, W.frame(s, up), (15 * S, 15 * S, 12), RUBY)
    w.ring(c + go * 138 * S, go, 42 * S, 14, 16, 12, RUBY, fill=0.95)
    w.part = "fin"
    for e in (-1, 1):                                          # the tail, in two long sweeps
        for k in range(3):
            a = 0.34 + 0.33 * k
            w.rod([c - go * 156 * S, c - go * (156 + 70) * S + up * e * 70 * a * S + s * 10 * math.sin(i + k), c - go * (156 + 150 - 14 * k) * S + up * e * 170 * a * S + s * 26 * math.sin(i + k)], 30 * S, 9, 40 * S, GOLD, normal=s, fill=0.95)
        w.rod([c + s * e * 64 * S + go * 14 * S - up * 30 * S, c + s * e * 118 * S - go * 34 * S - up * 64 * S], 44 * S, 9, 32 * S, GOLD, normal=up, fill=0.94)
    for k in range(5):
        x = 50 - 34 * k
        w.rod([c + go * x * S + up * (96 - 3 * k * k) * S, c + go * (x - 30) * S + up * (158 - 11 * k) * S], 29 * S, 9, 34 * S, GOLD, normal=s, fill=0.94)


def castle(w, d, f):
    """Four towers and a keep. No one has ever got the drawbridge down."""
    a = line(d, f)
    b = np.cross(d, a)
    at_ = lambda x, z: W.unit(d * FLOOR + a * x + b * z)
    w.part = "castle"
    for k, (x, z, R, H) in enumerate(((-120, -120, 52, 190), (-120, 120, 52, 230), (120, -120, 52, 210), (120, 120, 52, 170), (0, 0, 84, 330))):
        m = at_(x, z)
        foot = m * (FLOOR + 6)
        turned(w, foot, m, [(0, R), (H, R * 0.92)], lambda t, g: JADE, course=44, pane=44, skip=lambda q, m=m, foot=foot, H=H: float((q - foot) @ m) > H * 0.5 and float((q - foot) @ m) < H * 0.5 + 60 and abs(angle(W.unit(q - foot - m * float((q - foot) @ m)), a)) < 0.7)
        w.ring(foot + m * (H + 6), m, R * 1.12, 20, 14, 14, JADE, fill=0.95)
        for j in range(7):
            w.add(foot + m * (H + 34) + line(m, math.tau * j / 7) * R * 1.12, W.frame(m, line(m, math.tau * j / 7)), (28, 15, 32), JADE)
        if k in (1, 4):
            w.part = "flag"
            w.rod([foot + m * (H + 10), foot + m * (H + 130)], 12, 12, 38, RUBY, normal=a)
            w.rod([foot + m * (H + 108) + b * t + a * 8 * math.sin(t / 16) for t in np.linspace(8, 86, 6)], 38, 9, 22, RUBY, normal=a, fill=0.95)
            w.part = "castle"
    for (x0, z0), (x1, z1) in (((-120, -70), (-120, 70)), ((-70, -120), (70, -120)), ((-70, 120), (70, 120))):
        for y in (30, 74, 118):
            w.rod([at_(x0 + (x1 - x0) * t, z0 + (z1 - z0) * t) * (FLOOR + y) for t in (0, 0.5, 1)], 42, 14, 46, JADE, normal=W.unit(a * (x0 + x1) + b * (z0 + z1)), fill=0.95)


def diver(w, d, face):
    """A diver with one hand up. He has never found anything."""
    s = np.cross(d, face)
    p = lambda x, y, z=0.0: d * (FLOOR + 6 + y) + face * x + s * z
    w.part = "diver"
    turned(w, p(0, 92), d, [(0, 60), (50, 68), (120, 52)], lambda t, g: RUBY, course=40, pane=42)
    for e in (-1, 1):
        w.rod([p(0, 96, 30 * e), p(6, 14, 38 * e)], 46, 42, 38, RUBY, normal=face, fill=0.94)
        w.add(p(18, 10, 40 * e), W.frame(face, d), (50, 26, 86), GOLD)
    w.rod([p(0, 200, 58), p(20, 236, 112), p(40, 318, 122)], 36, 36, 36, RUBY, normal=face, fill=0.94)
    w.rod([p(0, 200, -58), p(30, 140, -98), p(62, 104, -80)], 36, 36, 36, RUBY, normal=face, fill=0.94)
    w.part = "helmet"
    c = p(0, 276)
    for o in W.fibonacci(60):
        if angle(o, face) > 0.62 and float(o @ d) > -0.86:
            w.plate(c + o * 62, o, W.unit(np.cross(o, d) + 1e-6), (27, 11, 27), GOLD)
    w.ring(c + face * 56, face, 36, 17, 15, 13, GOLD, fill=0.95)
    w.rod([c + face * 60 - s * 26, c + face * 60 + s * 26], 10, 10, 26, GOLD, normal=face)
    w.ring(p(0, 214), d, 58, 20, 17, 14, GOLD, fill=0.95)


def weed(w, d, i):
    H = 330 + 110 * (i % 3)
    s = line(d, i * 1.1)
    w.part = "weed"
    for k in range(3):
        o = line(d, i + k * 2.1)
        w.rod([d * (FLOOR + 6 + H * (1 - 0.16 * k) * t) + o * (16 + 60 * t * t) + s * 34 * math.sin(4.2 * t + i + k) * t for t in np.linspace(0, 1, 14)], 34, 9, 40, JADE, normal=lambda p: s, taper=lambda t: 1 - 0.65 * t, fill=0.94)


def bubble(w, c, R, i):
    d = W.unit(c)
    w.part = "bubble"
    for k in range(2):
        w.ring(c, line(d, i + k * math.pi / 2), R - 0.6 * k, 9, 8, max(9, int(R / 4)), W.BLUE, fill=0.93)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)


def cut(d, more=0.0):
    """The top is open. So is the shape of the cat, which the face then fills."""
    if angle(d, AXIS) < 0.44 + more:
        return True
    x, y = flat(d)
    return HEAD(x, y, 0.035)


CASTLE, DIVER = at(-0.10, 3.4), at(0.15, 0.62 + math.pi / 2)
WEEDS = choose(12, 0.42, lambda d: rest(d, 0.62, [CASTLE]) and rest(d, 0.36, [DIVER]) and rest(d, 1.15, [CAT]) and rest(d, 0.75, [AXIS]), 900)
FISH = [(at(0.25, 1.5), 800, 2.2, 1.0), (at(-0.30, 0.0), 760, 0.4, 0.85), (at(0.55, 2.7), 840, 3.4, 1.1), (at(-0.55, 4.6), 800, 5.0, 1.0), (at(0.30, 5.2), 780, 1.2, 0.9), (at(-0.85, 2.0), 820, 2.0, 0.95), (at(-0.62, 1.15), 780, 4.0, 0.8)]


def build(w):
    cat(w)
    paw(w)
    castle(w, CASTLE, 1.0)
    diver(w, DIVER, W.unit(CAT - DIVER * float(CAT @ DIVER)))
    for i, (d, r, f, S) in enumerate(FISH):
        fish(w, d * r, W.unit(line(d, f) + d * 0.12 * math.sin(i)), d, S, i)
    for i, d in enumerate(WEEDS):
        weed(w, d, i)
    for i, d in enumerate(choose(26, 0.34, lambda d: rest(d, 0.30, [x[0] for x in FISH]) and rest(d, 0.85, [CAT]) and rest(d, 0.5, [AXIS]), 2100)):
        bubble(w, d * (640 + 90 * (i % 5)), 26 + 13 * (i % 4), i)
    w.part = "pebble"
    for i, d in enumerate(x for x in W.fibonacci(150) if rest(x, 0.44, [CASTLE]) and rest(x, 0.22, [DIVER]) and rest(x, 0.10, WEEDS)):
        w.add(d * (FLOOR + 14), W.frame(line(d, i * 1.7), d), (30, 22, 38), (RUBY, W.BLUE, GOLD, W.BLUE)[i % 4])
    w.part = "rim"
    for r, team, h in ((0.47, JADE, 46), (0.52, GOLD, 34)):
        w.rod([at(math.pi / 2 - r, x) * (WALL - 14) for x in np.linspace(0, math.tau, 57)[:-1]], 50, h, 58, team, normal=lambda p: p, closed=True, fill=0.95)
    w.part = "water"                                           # the top of the water, rippling round the paw
    for k, r in enumerate((250, 330, 410)):
        n = int(r / 9)
        for j in range(n):
            if j % 5 == 4:
                continue
            a = math.tau * (j + 0.4 * k) / n
            o = _x * math.cos(a) + _y * math.sin(a)
            w.plate(AXIS * (905 + 12 * math.sin(3 * a + k)) + o * r, AXIS, np.cross(AXIS, o), (30, 9, math.tau * r / n * 0.94), JADE)
    w.part = "glass"
    rows = 26
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 136)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not cut(d, 0.05):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.94, 13, math.tau * math.cos(la) * WALL / n * 0.96), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.50, [CASTLE]) and rest(d, 0.26, [DIVER]) and rest(d, 0.13, WEEDS)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.14)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "gaze", "iris", "nose", "mouth", "ear")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


def look(p, q, fov=84):
    return eye(p, q, AXIS, fov)


SHOTS = {
    "whole": look(AXIS * 690 - _s * 330 - CAT * 60, CAT * 1000 + AXIS * 90, 92),
    "cat": look(CAT * 470 + AXIS * 330 - _s * 60, on_cat(0, 0.0), 96),
    "fish": front(FISH[0][0], 0.8, 840, 420, 800, 0),
    "castle": front(CASTLE, 1.0, 740, 470, 600, 0),
    "diver": front(DIVER, 0.0, 720, 380, 640, 0),
    "paw": look(AXIS * 700 + CAT * 420 - _s * 330, AXIS * 860),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Bubbles", "clumps"), "sky": "Abyss"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Koi", "element": "Mass", "count": 2},
    {"species": "Angelfish", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Tadpole", "element": "Space", "count": 4},
    {"species": "Minnow", "element": "Mass", "count": 3},
]
HIVES = []
