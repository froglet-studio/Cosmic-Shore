"""Four is green. It says so on the lid.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "seethenumbers"
SEED = 2711
NAME = "You Can Still See the Numbers"
DESCRIPTION = "A very big picture goes round the core like a brim. It is a lake, with a sun and some mountains and a boat, and it comes with the lines already drawn and a number in every shape to tell you which pot to use. Two people have been at it for a week and have done nearly half. The other half is still white, with all the numbers showing. One of them has gone over the line. Now fly round to the back, where nobody was meant to look, and see what they painted when they were left alone with no numbers at all."
ORIGIN = {
    "maker": "a present from somebody who thought it would be relaxing",
    "today": "every colour here grew where it is, and none was put there with a brush",
    "needs": "a picture in lines, nine little pots, and one brush between two",
}
G0 = 456.0
H = W.frame([0.62, 0.30, 0.72], [-0.12, 0.94, -0.30])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
IN, OUT = 520.0, 1080.0
DIGIT = {1: ("..x", "..x", "..x", "..x", "..x"), 2: ("xxx", "..x", "xxx", "x..", "xxx"), 3: ("xxx", "..x", "xxx", "..x", "xxx"),
         4: ("x.x", "x.x", "xxx", "..x", "..x"), 5: ("xxx", "x..", "xxx", "..x", "xxx"), 6: ("xxx", "x..", "xxx", "x.x", "xxx"), 7: ("xxx", "..x", "..x", "..x", "..x")}


def shape(x, y):
    """Which piece of the picture this is: x across, y up, both about -1080 to 1080."""
    sun = math.hypot(x - 430, y - 620)
    if sun < 175:
        return 1
    if sun < 270:
        return 2
    ridge = 300 + 330 * max(0, 1 - abs(x + 480) / 420) + 230 * max(0, 1 - abs(x + 60) / 330) + 60 * math.sin(x / 130)
    if y > ridge:
        return 3 if y > 800 - 0.25 * x else 7
    if y > 130:
        return 4 if y > ridge - 130 and ridge > 420 else 5
    bx, by = x - 60, y + 760                                     # the boat, low down in front
    if 0 < by < 90 + 0.0 * bx and abs(bx) < 190 + by * 0.9 and by < 95:
        return 6
    if 110 < by < 420 and 14 < bx < 14 + (420 - by) * 0.75:
        return 1
    if 110 < by < 380 and -14 > bx > -14 - (380 - by) * 0.5:
        return 2
    band = (y + 70 * math.sin(x / 210)) / 190
    return 3 if int(math.floor(band)) % 2 else 5


PAINT = {1: C, 2: C, 3: A, 4: W.BLUE, 5: B, 6: C, 7: B}
DONE = lambda x, y: x < 60 + 150 * math.sin(y / 190) + 60 * math.sin(y / 61)


def rows(w, side, fn):
    """The board in rings of tiles, one face; fn(x, y) gives (colour, lift)."""
    n = 13
    for i in range(n):
        r = IN + (OUT - IN) * (i + 0.5) / n
        m = round(math.tau * r / 47)
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            q, t = X * math.cos(a) + Z * math.sin(a), Z * math.cos(a) - X * math.sin(a)
            got = fn(r * math.cos(a), r * math.sin(a))
            w.plate(q * r + Y * side * (11 + got[1]), Y, t, ((OUT - IN) / n * 0.94, 9, math.tau * r / m * 0.94), got[0])


def front(w):
    w.part = "paint"
    rows(w, 1, lambda x, y: (PAINT[shape(x, y)], 0) if DONE(x, y) else (W.BLUE, 0))
    w.part = "line"                                              # where one shape stops, on the half not done
    step = 27.0
    k = int(OUT / step)
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            x, y = i * step, j * step
            for (dx, dy) in ((step, 0), (0, step)):
                mx, my = x + dx / 2, y + dy / 2
                r = math.hypot(mx, my)
                if not IN + 12 < r < OUT - 12 or DONE(mx, my):
                    continue
                if shape(x, y) != shape(x + dx, y + dy):
                    along = (Z if dx else X)
                    w.plate(X * mx + Z * my + Y * 22, Y, along, (8, 7, step * 0.96), A)
    w.part = "number"
    for (x, y) in ((430, 620), (640, 760), (820, 420), (620, 230), (960, 220), (560, -60), (860, -170), (640, -330), (840, -480), (540, -560), (330, -470), (520, -790), (170, -890), (300, -960), (250, -720), (700, -690)):
        r = math.hypot(x, y)
        if not IN + 45 < r < OUT - 45 or DONE(x - 40, y):
            continue
        for a, row in enumerate(DIGIT[shape(x, y)]):
            j = 0
            while j < 3:
                if row[j] == "x":
                    e = j
                    while e < 3 and row[e] == "x":
                        e += 1
                    w.plate(X * (x - ((j + e - 1) / 2 - 1) * 21) + Z * (y + (2 - a) * 21) + Y * 30, Y, X, (19, 7, 20 * (e - j)), C)
                    j = e
                j += 1


def back(w):
    """A duck in a hat. A rocket. The sun, very pleased. All of it is very good."""
    w.part = "back"
    def fun(x, y):
        a, b = x, y + 790                                        # the duck
        if math.hypot(a - 165, b - 118) < 92:
            return (B, 0) if math.hypot(a - 190, b - 140) < 30 else (C, 0)
        if 240 < a < 345 and abs(b - 105) < 34:
            return A, 0
        if 200 <= b < 240 and abs(a - 160) < 130 or 200 <= b < 330 and abs(a - 160) < 72:
            return B, 0
        if math.hypot(a / 1.5, b + 20) < 165 or (-330 < a < -180 and 0 < b < -a - 130):
            return (A, 0) if math.hypot((a + 60) / 1.6, b + 10) < 70 else (C, 0)
        if -245 < b <= -160 and (abs(a + 60) < 24 or abs(a - 60) < 24):
            return A, 0
        a, b = x - 690, y - 400                                  # the rocket
        if abs(b) < 150 and abs(a) < 72 or 150 <= b < 290 and abs(a) < (290 - b) * 0.52:
            return (C, 0) if math.hypot(a, b - 70) < 44 else (B, 0) if b >= 150 else (A, 0)
        if -160 < b < -30 and 72 <= abs(a) < 72 + (-30 - b) * 0.75:
            return B, 0
        if -270 < b <= -150 and abs(a) < 66 * (1 + (b + 150) / 130):
            return C, 0
        a, b = x + 690, y - 400                                  # the sun
        r = math.hypot(a, b)
        if r < 165:
            if math.hypot(abs(a) - 58, b - 48) < 28 or 80 < r < 118 and b < -30:
                return B, 0
            return C, 0
        if 195 < r < 275 and math.cos(8 * math.atan2(b, a)) > 0.35:
            return C, 0
        return W.BLUE, 0
    rows(w, -1, fun)


def edge(w):
    w.part = "edge"
    for r, wide in ((OUT + 9, 34), (IN - 9, 34)):
        m = round(math.tau * r / 46)
        for j in range(m):
            a = math.tau * (j + 0.5) / m
            q, t = X * math.cos(a) + Z * math.sin(a), Z * math.cos(a) - X * math.sin(a)
            w.plate(q * r, q, t, (wide, 10, math.tau * r / m * 0.94), B)


def painters(w):
    K = 2.0
    for k, (x, y, fx, fy) in enumerate(((150, 700, -1, 0.3), (190, -640, -0.8, 0.5))):
        p = X * x + Z * y + Y * 20
        f = W.unit(X * fx + Z * fy)
        person(w, p, Y, f, (A, B)[k], (C, C)[k], (1.6, 0.4), K)
        s = np.cross(Y, f)
        w.part = "brush"
        c = p + (Y * 84 + f * 52 + s * 20) * K
        v = W.unit(f - Y * 0.6)
        w.plate(c + v * 24, s, v, (9, 9, 108), W.BLUE)
        w.plate(c + v * 92, s, v, (22, 14, 40), (B, C)[k])
    w.part = "pot"
    for k in range(7):                                           # the pots, open, beside the first one
        a = X * (250 + 62 * (k % 4)) + Z * (560 - 66 * (k // 4) + 330) + Y * 40
        if not IN + 30 < np.linalg.norm(a) < OUT - 25:
            continue
        for j in range(8):
            b = math.tau * j / 8
            q = X * math.cos(b) + Z * math.sin(b)
            w.plate(a + q * 21, q, Y, (15, 7, 34), W.BLUE)
        w.plate(a + Y * 6, Y, X, (24, 8, 24), (C, A, B)[k % 3])
    w.part = "spill"                                             # over the line
    for i in range(9):
        b, q = 2.4 * i, 14 * math.sqrt(i + 0.5)
        w.plate(X * (300 + q * math.cos(b)) + Z * (-560 + q * math.sin(b)) + Y * 34, Y, X, (17, 7, 17), C)


def ball(w, rows, size, hue, lift=0.0):
    """The core in courses; hue(lat, q) says what colour a place is."""
    w.part = "core"
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        r = G0 * math.cos(lat)
        n = max(6, size * max(1, round(math.tau * r / 60 / size)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t, up = hue(lat, q)
            w.plate(d * (G0 - 14 + up), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / rows * 0.94, 9, math.tau * r / n * 0.94), t)
            if (3 * i + 5 * j) % 11 == 0 and abs(lat) > 0.3:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    painters(w)
    front(w)
    back(w)
    edge(w)
    core(w)
    land.first(w, "people", "brush", "pot", "spill", "number", "line", "paint", "back", "edge", "core")
    room.open_starts(w)


def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (24 * K, 15 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (30 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -2, 94), u, f, (24 * K, 8 * K, 30 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 19, 0, 64) + v * 18 * K, s, v, (9 * K, 9 * K, 34 * K), hue)


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}


SHOTS = {
    "whole": look(Y * 1090 - Z * 260, Y * 0 - Z * 40, 100, Z),
    "back": look(-Y * 1090 - Z * 60, Z * -20, 100, Z),
    "numbers": look(X * 760 + Y * 420 - Z * 640, X * 700 - Z * 330, 92, Z),
    "painter": look(X * 420 + Z * 720 + Y * 260 - Z * 260, X * 110 + Z * 720 + Y * 90, 92, Y),
    "boat": look(X * 160 - Z * 1010 + Y * 420, X * 120 - Z * 660, 92, Z),
    "edge": look(X * 1030 + Y * 300 + Z * 260, -X * 200, 96, Y),
}
PARTS = {"nucleus": "Signposts", "membrane": "Lidwasloose", "cytoplasm": ("Petal", "even"), "sky": "Aurora"}
FLORA = [
    {"species": "Lupin", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hummingbird", "Charge", 5), ("Swallow", "Space", 4), ("Silkmoth", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
