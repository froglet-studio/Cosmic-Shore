"""The hall of a house that is not as empty as it is supposed to be."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "nobodyhome"
SEED = 401
NAME = "Nobody Home"
DESCRIPTION = "The hall of a big old house with the door shut and the family gone. The candles are lit anyway. Fly up under a sheet and you will find there is nobody in it. The ghosts are not trying to frighten anyone. They have the place to themselves at last, and you have come in without knocking."
ORIGIN = {
    "maker": "lived in for so long, by so many, that it kept the habit after they left",
    "today": "a creature here leaves its crystal when it goes; some left the sheet as well",
    "needs": "a creature that can be flown through, and does not mind",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.10, 0.97, -0.22]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def ghost(w, d, face, i):
    """A sheet with nobody under it. It is open at the bottom."""
    side = np.cross(d, face)
    H = 300 + 40 * (i % 3)
    foot = d * (590 + 50 * (i % 2))
    lean = W.unit(d + 0.22 * face)
    face = W.unit(face - lean * float(face @ lean))
    side = np.cross(lean, face)
    w.part = "ghost"
    rows, R = 8, 96
    r = lambda t: R * (1.32 - 0.36 * t) if t < 0.62 else R * 1.10 * math.sqrt(max(0.02, 1 - ((t - 0.62) / 0.40) ** 2))
    eyes = [foot + lean * H * 0.70 + side * e * 38 + face * 106 for e in (-1, 1)]
    mouth = foot + lean * H * 0.50 + face * 120
    for a in range(rows):
        t0, t1 = a / rows, (a + 1) / rows
        t = (t0 + t1) / 2
        many = max(6, int(round(math.tau * r(t) / 48)))
        for b in range(many):
            f = math.tau * (b + 0.5 * (a % 2)) / many
            fold = (1 - t) ** 2 * 26 * math.sin(5 * f + i)
            o = side * math.cos(f) + face * math.sin(f)
            c = foot + lean * (H * t - (1 - t) ** 3 * 34 * math.cos(5 * f + i)) + o * (r(t) + fold)
            if min(np.linalg.norm(c - e) for e in eyes) < 38 or np.linalg.norm(c - mouth) < 34:
                continue
            go = W.unit(lean * H / rows + o * (r(t1) - r(t0)))
            w.plate(c, W.unit(o * H / rows - lean * (r(t1) - r(t0))), go, (math.tau * r(t) / many * 0.92, 10, math.hypot(H / rows, r(t1) - r(t0)) * 0.93), JADE)
    w.part = "eye"
    for e in eyes:
        w.ring(e, face, 23, 15, 12, 9, GOLD, fill=0.95)
    w.ring(mouth, face, 17 + 7 * (i % 2), 13, 12, 8, GOLD, fill=0.95)
    w.part = "arm"
    for e in (-1, 1):
        q = foot + lean * H * 0.44 + side * e * 104
        w.rod([q, q + side * e * 54 + face * 40 + lean * 22, q + side * e * 78 + face * 100 + lean * 8], 46, 30, 34, JADE, normal=lean, taper=lambda t: 1 - 0.45 * t, fill=0.94)


def coffin(w, d, f, i):
    """A long box with its lid slid to one side. There is nothing in it. There was."""
    a = line(d, f)
    b = np.cross(d, a)
    out = [(-150, 46), (70, 84), (160, 48), (160, -48), (70, -84), (-150, -46)]
    c = d * (FLOOR + 8)
    w.part = "coffin"
    for y in (24, 64):
        for (x0, z0), (x1, z1) in zip(out, out[1:] + out[:1]):
            p, q = c + a * x0 + b * z0 + d * y, c + a * x1 + b * z1 + d * y
            n = W.unit(np.cross(q - p, d))
            w.rod([p, q], 36, 13, 52, RUBY, normal=n, fill=0.93)
    turn = lambda x, z: c + a * (x * 0.98 + z * 0.2) + b * (z * 0.98 - x * 0.2 + 74) + d * 100
    w.part = "lid"
    for x in range(-3, 4):
        half = 46 + 38 * (x * 46 + 150) / 220 if x * 46 < 70 else 84 - 36 * (x * 46 - 70) / 90
        for z in (-1, 1):
            w.plate(turn(x * 47, z * half / 2), d, W.unit(a * 0.98 - b * 0.2), (half * 0.9, 13, 43), RUBY)
    w.part = "cross"
    w.rod([turn(-90, 0) + d * 13, turn(110, 0) + d * 13], 18, 11, 40, GOLD, normal=d, fill=0.95)
    w.rod([turn(50, -44) + d * 24, turn(50, 44) + d * 24], 18, 11, 40, GOLD, normal=d, fill=0.95)


def chandelier(w, d, i):
    """Two hoops of candles on a chain. Some of the flames are real, and those are danger prisms."""
    c = d * 850
    s = line(d, i)
    w.part = "hoop"
    for y, r, n in ((0, 130, 30), (74, 74, 18)):
        w.ring(c + d * y, d, r, 24, 16, n, GOLD, fill=0.95)
        for k in range(6):
            o = line(d, i + k * math.tau / 6)
            if y == 0:
                w.rod([c + o * 118, c + d * 80 + o * 74], 13, 13, 40, GOLD, normal=np.cross(o, d))
    for k in range(9):
        o = line(d, i + (k + 0.5) * math.tau / 9)
        w.part = "candle"
        w.add(c + o * 130 + d * 36, W.frame(d, o), (18, 18, 44), RUBY)
        w.part = "flame"
        w.add(c + o * 130 + d * 74, W.frame(d, o), (12, 12, 26), GOLD, W.DANGER if k % 3 == 0 else W.PLAIN)
    w.part = "chain"
    for k in range(6):
        w.ring(c + d * (104 + 28 * k), s if k % 2 else np.cross(d, s), 18, 10, 9, 7, GOLD, fill=0.95)


def portrait(w, d, i):
    """A heavy frame with a face in it. The eyes are not painted on."""
    up = W.unit(AXIS - d * float(AXIS @ d))
    side = np.cross(up, d)
    c = d * (WALL - 26)
    A, B = 92, 118
    w.part = "frame"
    for r, team in ((0, GOLD), (30, RUBY)):
        q = [c + side * x * (A + r) + up * y * (B + r) - d * (18 - r * 0.6) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for p, z in zip(q, q[1:] + q[:1]):
            k = W.unit(z - p) * 15
            w.rod([p + k, z - k], 24, 20, 44, team, normal=d, fill=0.95)
    w.part = "sitter"
    for o in np.linspace(0, math.tau, 13)[:-1]:                # a long face, and shoulders
        w.plate(c + side * 37 * math.cos(o) + up * (30 + 50 * math.sin(o)), d, W.unit(-side * 37 * math.sin(o) + up * 50 * math.cos(o)), (15, 11, 22), JADE)
    w.rod([c - side * 74 - up * 92, c - side * 56 - up * 50, c - up * 38, c + side * 56 - up * 50, c + side * 74 - up * 92], 19, 11, 26, JADE, normal=d, fill=0.94)
    for e in (-1, 1):
        w.add(c + side * e * 15 + up * 40 - d * 12, W.frame(up, d), (13, 13, 13), GOLD)


def clock(w, d, face, i):
    """A tall clock with its door open. It has stopped, and you can see what is in there."""
    side = np.cross(d, face)
    c = d * (FLOOR + 6)
    w.part = "clock"
    box(w, c + d * 24, side, face, d, (128, 92, 48), RUBY)
    box(w, c + d * 158, side, face, d, (92, 70, 216), RUBY, cut=((1, 1), (1, -1)))
    box(w, c + d * 328, side, face, d, (134, 88, 122), RUBY)
    w.rod([c + d * 394 - side * 72, c + d * 436, c + d * 394 + side * 72], 60, 15, 40, RUBY, normal=face, fill=0.94)
    w.part = "dial"
    q = c + d * 328 + face * 56
    w.ring(q, face, 48, 13, 13, 16, GOLD, fill=0.94)
    for a, L in ((0.5 + i, 34), (2.4 + 1.7 * i, 24)):
        w.rod([q, q + (side * math.cos(a) + d * math.sin(a)) * L], 9, 9, 34, JADE, normal=face)
    w.part = "pendulum"
    w.rod([c + d * 250, c + d * 128 + side * 18], 10, 10, 40, GOLD, normal=face)
    w.ring(c + d * 106 + side * 21, face, 22, 14, 13, 9, GOLD, fill=0.94)


def bat(w, c, up, f, i):
    """Something small that lives in the rafters."""
    go = line(W.unit(up), f)
    side = np.cross(up, go)
    w.part = "bat"
    w.add(c, W.frame(go, up), (24, 20, 56), RUBY)
    for e in (-1, 1):
        w.add(c + go * 30 + up * 24 + side * e * 9, W.frame(up, go), (9, 9, 22), RUBY)
        for k, (x, y, z, L) in enumerate(((38, 16, 0, 78), (82, 24, -8, 66), (122, 10, -22, 46))):
            w.plate(c + side * e * x + up * y + go * z, W.unit(up + side * e * (0.5 - 0.5 * k)), go, (42, 8, L), RUBY)


WINDOWS = [at(0.18, 0.4), at(-0.30, 2.55), at(0.34, 4.5)]
rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)


def pane(d, more=0.0):
    """Tall windows with pointed heads, all standing the same way up."""
    for m in WINDOWS:
        up = W.unit(AXIS - m * float(AXIS @ m))
        z = float(d @ m)
        if z > 0.5:
            x, y = float(d @ np.cross(up, m)) / z, float(d @ up) / z
            half = 0.23 if y < 0.12 else 0.23 * (1 - ((y - 0.12) / 0.36) ** 1.6) if y < 0.48 else -1
            if y > -0.40 - more and abs(x) < half + more:
                return True
    return False


GHOSTS = choose(7, 0.80, lambda d: True, 300)
LOOK = [3.27, 3.93, 0.4, 0.52, 1.6, 4.0, 5.6]                              # which way each one faces
CLOCKS = choose(3, 1.2, lambda d: rest(d, 0.56, GHOSTS), 900) or choose(3, 1.2, lambda d: rest(d, 0.48, GHOSTS), 900)
COFFINS = choose(6, 0.76, lambda d: rest(d, 0.50, CLOCKS), 1500)
LIGHTS = choose(4, 1.0, lambda d: rest(d, 0.46, GHOSTS) and rest(d, 0.56, WINDOWS, CLOCKS), 2100) or choose(4, 0.9, lambda d: rest(d, 0.40, GHOSTS), 2100)
PORTRAITS = choose(13, 0.40, lambda d: rest(d, 0.66, WINDOWS) and rest(d, 0.30, LIGHTS) and abs(d @ AXIS) < 0.86, 2700)
BATS = choose(9, 0.5, lambda d: rest(d, 0.30, LIGHTS, GHOSTS), 3300)


def build(w):
    for i, d in enumerate(GHOSTS):
        ghost(w, d, line(d, LOOK[i]), i)
    for i, d in enumerate(CLOCKS):
        clock(w, d, line(d, 4.7 + (i - 1) * 2.0), i)
    for i, d in enumerate(COFFINS):
        coffin(w, d, i * 1.2, i)
    for i, d in enumerate(LIGHTS):
        chandelier(w, d, i)
    for i, d in enumerate(PORTRAITS):
        portrait(w, d, i)
    for i, d in enumerate(BATS):
        bat(w, d * (900 + 50 * (i % 3)), d, i * 1.9, i)
    w.part = "tracery"                                         # stone round each window, and bars across it
    for m in WINDOWS:
        up = W.unit(AXIS - m * float(AXIS @ m))
        side = np.cross(up, m)
        half = lambda y: 0.255 if y < 0.12 else 0.255 * (1 - ((y - 0.12) / 0.39) ** 1.6)
        edge = [(-0.255, -0.42)] + [(-half(y), y) for y in np.linspace(-0.38, 0.51, 18)] + [(half(y), y) for y in np.linspace(0.51, -0.38, 18)] + [(0.255, -0.42)]
        p = lambda x, y, r=WALL - 20: W.unit(m + side * x + up * y) * r
        w.rod([p(x, y) for x, y in edge], 44, 40, 58, GOLD, normal=lambda q: q, closed=True, fill=0.95)
        w.rod([p(0, y, WALL + 6) for y in np.linspace(-0.40, 0.46, 12)], 18, 18, 50, JADE, normal=lambda q: q, fill=0.95)
        for y in (-0.16, 0.10):
            w.rod([p(x, y, WALL - 12) for x in np.linspace(-0.23, 0.23, 7)], 18, 18, 46, JADE, normal=lambda q: q, fill=0.95)
    w.part = "wall"
    rows = 30
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 118)))
        for b in range(n):
            d = at(la, math.tau * b / n)
            if not pane(d, 0.05):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.93, 13, math.tau * math.cos(la) * WALL / n * (0.95 if a % 5 else 0.62)), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.34, CLOCKS) and rest(d, 0.38, COFFINS)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not pane(x, 0.12) and rest(x, 0.20, PORTRAITS) and rest(x, 0.2, LIGHTS)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "eye")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": front(GHOSTS[2], 0.4, 760, 520, 770, 60),
    "ghost": front(GHOSTS[1], 3.93, 780, 440, 750, 0),
    "clock": front(CLOCKS[1], 4.7, 700, 440, 660, 0),
    "coffin": front(COFFINS[5], 5.76, 740, 420, 520, 0),
    "portrait": front(PORTRAITS[0], 5.5, 760, 300, 1060, 0),
    "window": front(WINDOWS[0], 4.97, 600, 500, 940, 0),
}
PARTS = {"nucleus": "Stairwell", "cytoplasm": ("Haunting", "even"), "sky": "Chapel"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mantid", "element": "Time", "count": 2},
    {"species": "Flittermouse", "element": "Charge", "count": 4},
    {"species": "Weaver", "element": "Space", "count": 4},
    {"species": "Silverfish", "element": "Mass", "count": 3},
]
HIVES = []
