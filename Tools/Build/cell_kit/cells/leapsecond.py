"""Everything that falls into it goes the same way, and it is getting slower, and so is the day.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "leapsecond"
SEED = 2731
NAME = "Today Was a Very Little Longer Than Yesterday"
DESCRIPTION = "It is not a very good top. It has a sea on it that slops about, and the moon has hold of the sea, and every time it goes round it rubs. It used to do it in twenty two hours. There are corals that wrote that down, a thin line for each day and a thick one for the year, and there are four hundred in a year. There is a man in Paris whose job it is. When it gets too far behind he puts one more second into the last minute of the year, and nobody ever does anything with it."
SUBJECT = "The Earth's rotation slowing because of the tides and the moon, day length, fossil coral growth lines and leap seconds."
ORIGIN = {
    "maker": "a moon with hold of the sea",
    "today": "the last minute of the year",
    "needs": "one more second",
}
SEA, LAND, HOUR = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
TILT = W.unit([0.39, 0.92, 0.0])


def spin(a, y):
    u = W.unit(np.cross(TILT, [0, 0, 1.0]))
    v = np.cross(TILT, u)
    r = math.sqrt(max(0, 1 - y * y))
    return (u * math.cos(a) + v * math.sin(a)) * r + TILT * y


def dry(a, y):
    """Where there is land, more or less."""
    return math.sin(2 * a + 1.3) * math.cos(3.1 * y + 0.4) + 0.55 * math.sin(3 * a - 4 * y) + 0.3 * math.cos(5 * a + 7 * y) > 0.52


def top(w):
    """The top, with a sea on it that slops about, out towards the moon and out the other way."""
    for j in range(-9, 10):
        y = j / 9.6
        n = max(6, int(math.tau * 520 * math.sqrt(1 - y * y) / 58))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            o = spin(a, y)
            if o[2] < -0.62 and abs(o[1]) < 0.62:                            # the way in
                continue
            land = dry(a, y)
            pull = (o @ W.unit(MOON)) ** 2
            r = 492 if land else 470 + 92 * pull
            w.part = "land" if land else "sea"
            w.plate(o * r, o, np.cross(TILT, o), (52, 26 if land else 12, 52), LAND if land else SEA if (i + j) % 4 else W.BLUE)
    for i in range(11):                                                      # the peg it spins on
        for s in (-1, 1):
            r = 34 - 2.6 * i if s < 0 else 34
            for e in range(6):
                f = math.tau * e / 6
                q = spin(f, 0.0)
                p = TILT * s * (540 + 44 * i) + q * r
                if fits(p, far=1130):
                    w.part = "peg"
                    w.plate(p, q, TILT, (max(8, r * 0.95), 9, 40), W.BLUE if i % 3 else HOUR)


MOON = np.array([870.0, 330.0, -420.0])


def moon(w):
    for i, q in enumerate(W.fibonacci(130)):
        p = MOON + q * 118
        if fits(p, far=1140):
            w.part = "moon"
            w.plate(p, q, W.tangent_pair(q)[0], (33, 14, 33), HOUR if i % 6 else W.BLUE)
    d = W.unit(MOON)                                                         # what it has hold of the sea by
    u, v = W.tangent_pair(d)
    for k in range(9):
        f = math.tau * k / 9
        for i in range(7):
            t = i / 6
            p = d * (590 + 250 * t) + (u * math.cos(f + 0.7 * t) + v * math.sin(f + 0.7 * t)) * (190 - 95 * t)
            if fits(p, 480):
                w.part = "pull"
                w.plate(p, u * math.cos(f) + v * math.sin(f), d, (12, 12, 37), SEA)


def coral(w):
    """Somebody wrote it down: a thin line for every day, and a thick one for the year, and there used to be four hundred."""
    c = np.array([-560.0, -640.0, -330.0])
    y = 0.0
    for k in range(23):
        thick = k % 7 == 3
        r = 150 + 74 * math.sin(0.19 * k + 0.4) + 10 * math.sin(1.7 * k)
        h = 30 if thick else 12
        n = int(math.tau * r / 46)
        for i in range(n):
            f = math.tau * (i + 0.5 * (k % 2)) / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            p = c + o * r + UP * (y + h / 2)
            if fits(p, far=1135):
                w.part = "year" if thick else "day"
                w.plate(p, o, UP, (math.tau * r / n - 5, 26 if thick else 14, h), HOUR if thick else LAND if k % 2 else W.BLUE)
        y += h + 5


def paris(w):
    """The man in Paris, putting one more second in. It is the last one on the dial, and it sticks out."""
    c = np.array([60.0, 830.0, -330.0])
    n = W.unit([-0.05, -0.42, -0.90])
    x = W.unit(np.cross(UP, n))
    y = np.cross(n, x)
    for i in range(61):
        f = math.tau * i / 61
        o = x * math.sin(f) + y * math.cos(f)
        extra = i == 0
        p = c + o * (215 if not extra else 262)
        if fits(p, 440, 1140):
            w.part = "second"
            w.plate(p, n, o, (30 if extra else 15, 22, 74 if extra else 46 if i % 5 else 62), HOUR if extra or i % 5 == 0 else W.BLUE)
    for m in range(3):
        k = (6, 14, 22)[m]
        for i in range(k):
            f = math.tau * i / k
            o = x * math.sin(f) + y * math.cos(f)
            p = c + o * (28 + 54 * m)
            if fits(p + n * -16, 440, 1140):
                w.part = "dial"
                w.plate(p - n * 16, n, o, (math.tau * (28 + 54 * m) / k - 5, 10, 48), LAND if m == 1 else W.BLUE)
    for i in range(4):
        w.part = "hand"
        w.plate(c + n * 16 + y * (26 + 40 * i), n, y, (13, 13, 37), HOUR)
    q = np.array([-300.0, 640.0, -560.0])                                    # him, on a ladder
    T.limb(w, [q + UP * 60, q + UP * 175], 34, LAND, 28)
    T.ball(w, q + UP * 224, 34, UP, lambda o: LAND, 21, 10)
    arm = q + UP * 160
    T.limb(w, [arm + np.array([30.0, 0, 0]), arm + np.array([110.0, 40, 10]), arm + np.array([190.0, 130, 40])], 13, LAND, 25)
    for e in (-1, 1):
        T.limb(w, [q + np.array([17.0 * e, 58, 0]), q + np.array([20.0 * e, -30 - 22 * e, -14.0])], 16, LAND, 26)
        for i in range(9):
            p = q + np.array([44.0 * e, 150 - 46 * i, 40.0])
            if fits(p):
                w.part = "ladder"
                w.plate(p, [0, 0, -1], UP, (12, 12, 42), W.BLUE)
    for i in range(8):
        p = q + np.array([0.0, 130 - 46 * i, 40.0])
        if fits(p):
            w.part = "ladder"
            w.plate(p, [0, 0, -1], [1, 0, 0], (12, 12, 70), W.BLUE)


def days(w):
    """All the days there have been, going round it, each one a little longer than the one before."""
    a, s = 0.0, 14.0
    k = 0
    while a < math.tau * 3.1 and k < 900:
        y = -0.42 + 0.045 * a
        o = spin(a, 0.0)
        p = o * (720 + 13 * a) + TILT * 620 * y
        if fits(p, 610, 1130) and not (o[2] < -0.70):
            w.part = "went"
            w.plate(p, o, np.cross(TILT, o), (62, 9, s * 0.86), LAND if k % 2 else SEA)
        a += s / 740
        s *= 1.0068
        k += 1


def build(w):
    paris(w)
    moon(w)
    coral(w)
    top(w)
    days(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "second", "hand", "dial", "ladder", "moon", "year", "day", "land", "sea", "pull", "went", "peg")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 160, -1130], [0, 40, 0], 112),
    "paris": eye([-60, 520, -1010], [-40, 760, -330], 92),
    "coral": eye([-240, -420, -960], [-560, -480, -330], 96),
    "days": eye([700, 460, -640], [-60, -60, 160], 108),
}
PARTS = {"nucleus": "Storm", "membrane": "Orbits", "cytoplasm": ("Rain", "layers"), "sky": "Aboutthemenu"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 3), ("Moth", "Space", 3), ("Kitten", "Mass", 3), ("Lantern", "Charge", 3))]
HIVES = []
