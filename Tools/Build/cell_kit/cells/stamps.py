"""Do not lick that one, it is worth more than the house.
"""
import math

import numpy as np

import land
import world as W

KEY = "stamps"
SEED = 2011
NAME = "Wish You Were Here"
DESCRIPTION = "Nine postage stamps as wide as fields, each with a picture on it and a row of little teeth all round the edge. A ship, a mountain, a balloon, a fish, a rocket, a tulip, a train, a whale and a lighthouse. Round the globe underneath go the letters they came on, one behind another. Read a postmark from close to, then slip through the holes along the edge."
ORIGIN = {
    "maker": "everybody who ever went away and remembered to write",
    "today": "nothing here is sent to anyone",
    "needs": "a small flat thing that pays for a long journey",
}
G0 = 456.0
R0 = 815.0
NX, NY, S = 21, 25, 14.6                                        # squares across, squares up, how big each is
WAVE = lambda x, y, k=1.0: math.sin(1.05 * k * x + 0.6 * math.sin(0.9 * y))


def ship(x, y):
    if y < -5.5:
        return 1 if WAVE(x, y) > 0.2 * (1 if int(-y) % 2 else -1) else 0
    if y < -3 and abs(x) < 7 + (y + 3) * 0.9:
        return 2
    if abs(x) < 0.55 and y < 9:
        return 2
    if y > -2 and ((0.5 < x < 6.2 * (1 - (y + 2) / 11.5)) or (-5 * (1 - (y + 2) / 9) < x < -0.5)):
        return 3
    return 0


def mountain(x, y):
    top = 6.5 - 1.25 * abs(x + 2)
    if y < max(top, 1.5 - 1.1 * abs(x - 5.5)):
        return 0 if y > 3.2 + 0.9 * math.sin(2.2 * x) else 2
    return 3 if math.hypot(x - 5.5, y - 7.5) < 2.7 else 1 if abs(y - 9.5) < 0.6 and x < 1 else 0


def balloon(x, y):
    r = math.hypot(x, (y - 3) * 0.9)
    if r < 6.3 and y > -2.6:
        return (1, 3, 2)[int((x / math.sqrt(max(0.2, 42 - (y - 3) ** 2)) + 1.2) * 3.2) % 3]
    if -9 < y < -6.4 and abs(x) < 1.7:
        return 2
    if -6.5 < y < -2.4 and abs(abs(x) - (1.6 + 0.55 * (y + 6.5))) < 0.5:
        return 3
    return 1 if y < -9.6 and WAVE(x, 0, 0.5) > y + 10.6 else 0


def fish(x, y):
    if (x / 6.2) ** 2 + (y / 3.9) ** 2 < 1:
        return 2 if math.hypot(x - 3.9, y - 0.9) < 0.8 else 3 if int(x + 20) % 3 else 1
    if x < -5 and abs(y) < (-x - 4.2) * 1.05 and x > -9.2:
        return 1
    if 3 < y < 5.4 and -3 < x < 2.5 - (y - 3):
        return 1
    return 2 if min(math.hypot(x - 7.6, y - 4.5), math.hypot(x - 8.1, y - 7.4), math.hypot(x - 6.9, y - 9.7)) < 0.75 else 1 if y < -7.5 and abs(((x + 20) % 4) - 2 + math.sin(y)) < 0.8 else 0


def rocket(x, y):
    a, b = x * 0.86, (y - 1.6) * 0.95
    if -5 < b < 8.2 and abs(a) < 2.7 * min(1, ((8.4 - b) / 5.5)) ** 0.6:
        return 0 if math.hypot(a, b - 2.5) < 1.25 else 3 if b < 5 else 2
    if -6.5 < b < -1.5 and 2.4 < abs(a) < 2.4 + (-0.7 - b) * 0.6:
        return 2
    if -10.5 < b < -5 and abs(a) < (b + 10.8) * 0.42:
        return 1 if abs(a) > 1.0 else 2
    return 1 if (int(x * 7 + 100) * 13 + int(y + 40) * 7) % 17 == 0 else 0


def tulip(x, y):
    if y > -0.5 and y < 8.6:
        q = 4.8 * math.sin(min(1, (y + 1.6) / 4.2) * math.pi / 2)
        if abs(x) < q - max(0, y - 5.4) * 0.5 and not (y > 5.4 and abs(abs(x) - 2.0) < (y - 5.4) * 0.42):
            return 3 if abs(x) > 1.5 else 2
    if abs(x) < 0.6 and -11 < y < 0:
        return 1
    u = (y + 10) / 8.5
    return 1 if 0 < u < 1 and abs(abs(x) - 1.0 - 4.6 * u ** 1.4) < 1.5 * (1 - u) + 0.4 else 0


def train(x, y):
    for c in (-5.5, -1.8, 4.8):
        r = math.hypot(x - c, y + 4.8)
        if r < 1.9:
            return 0 if r < 0.8 else 2
    if -3.6 < y < 3.8 and -8 < x < -3:
        return 0 if y > 0.4 and abs(x + 5.5) < 1.4 else 3
    if -3.6 < y < 1.4 and -3 <= x < 7.4:
        return 3 if int(x + 20) % 4 else 1
    if (3.6 < x < 5.6 and 1 < y < 4.4) or (-9 < x < -2 and 3.8 <= y < 5):
        return 2
    if -7.5 < y < -6.6:
        return 2
    return 1 if min(math.hypot(x - 3.4, y - 6.4) - 1.2, math.hypot(x - 0.2, y - 8.4) - 1.8, math.hypot(x + 4.6, y - 9.6) - 1.4) < 0 else 0


def whale(x, y):
    if x > -5 and (x - 1.5) ** 2 / 44 + (y + 1.6) ** 2 / 17 < 1:
        return 2 if math.hypot(x - 5.2, y + 0.8) < 0.75 else 0 if y < -3.4 and int(x + 20) % 2 else 1
    if -9.4 < x <= -4 and abs(y - 0.2 - 0.28 * (x + 4) ** 2 * 0.35) < 1.5:
        return 1
    if -9.8 < x < -6 and 2.6 < y < 5.6 and abs(abs(x + 8) - (y - 2.6) * 0.65) < 0.9:
        return 1
    if 2.5 < y < 9 and abs(abs(x - 2.6) - 2.6 * math.sin(min(1, (y - 2.5) / 5.5) * math.pi / 2)) < 0.7:
        return 3
    return 3 if y < -7.2 and WAVE(x, y) > 0.35 else 0


def light(x, y):
    if y < -7.5 + 1.8 * math.cos(x * 0.45) and abs(x) < 8:
        return 1
    if -7 < y < 4.4 and abs(x) < 2.9 - (y + 7) * 0.10:
        return 3 if int((y + 7) / 2.3) % 2 == 0 else 0
    if 4.4 <= y < 5.3 and abs(x) < 3:
        return 2
    if 5.3 <= y < 7.7:
        return 3 if abs(x) < 1.5 else 2 if abs(y - 6.5) < 0.35 + 0.23 * abs(x) and abs(x) > 2 else 0
    return 2 if 7.7 <= y < 9.8 and abs(x) < (9.9 - y) * 1.05 else 1 if y < -9 and WAVE(x, y) > 0.3 else 0


STAMPS = (ship, mountain, balloon, fish, rocket, tulip, train, whale, light)
DIGITS = {"1": ("010", "110", "010", "010", "111"), "2": ("111", "001", "111", "100", "111"), "3": ("111", "001", "111", "001", "111"), "5": ("111", "100", "111", "001", "111"), "9": ("111", "101", "111", "001", "111")}
PRICE = ("1", "2", "5", "3", "9", "2", "5", "1", "3")
SPOTS = W.fibonacci(9)


def sheet(k):
    """(middle, facing, right, up): right is right for somebody looking at the picture."""
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    n = W.unit(d + 0.40 * (a * math.cos(2.3 * k) + b * math.sin(2.3 * k)))
    y = W.unit(np.array([0.15 * math.sin(2 * k), 1.0, 0.12 * math.cos(3 * k)]) if abs(n[1]) < 0.85 else np.array([1.0, 0.1, 0.2]))
    y = W.unit(y - n * (n @ y))
    return d * R0, n, np.cross(n, y), y


def stamps(w):
    for k, picture in enumerate(STAMPS):
        c, n, x, y = sheet(k)
        hues = (W.BLUE, W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3])
        curl = 0.00055

        def at(i, j, h=0.0):
            """A square of the stamp, which is not lying quite flat."""
            u, v = i * S, j * S
            q = u + 0.35 * v
            return c + x * u + y * v + n * (h - curl * q * q), W.unit(n + (x + 0.35 * y) * 2 * curl * q)
        w.part = "picture"
        hx, hy = NX // 2, NY // 2
        for j in range(-hy, hy + 1):
            for i in range(-hx, hx + 1):
                if j > hy - 6 and i > hx - 4:
                    continue                                     # the corner is kept for the price
                hue = picture(i * 1.0, j * 1.0)
                p, m = at(i, j, 4 if hue else 0)
                w.plate(p, m, y, (S * 0.94, 8 if hue else 5, S * 0.94), hues[hue])
        for j, row in enumerate(DIGITS[PRICE[k]]):
            for i, ch in enumerate(row):
                p, m = at(hx - 2 + i, hy - j, 5 if ch == "1" else 0)
                w.plate(p, m, y, (S * 0.94, 9 if ch == "1" else 5, S * 0.94), hues[1] if ch == "1" else W.BLUE)
        w.part = "edge"                                          # a frame, and then the teeth
        for j in range(-hy - 1, hy + 2):
            for i in ((-hx - 1, hx + 1) if abs(j) <= hy else range(-hx - 1, hx + 2)):
                p, m = at(i, j)
                w.plate(p, m, y, (S * 0.96, 6, S * 0.96), hues[2])
        for j in range(-hy - 2, hy + 3):
            for i in ((-hx - 2, hx + 2) if abs(j) <= hy + 1 else range(-hx - 2, hx + 3)):
                if (i + j) % 2 == 0:
                    p, m = at(i, j)
                    w.plate(p, m, y, (S * 0.72, 6, S * 0.98) if abs(j) > hy + 1 else (S * 0.98, 6, S * 0.72), W.BLUE)
                    if (i * 3 + j) % 11 == 0:
                        w.sow(p + m * 5, m, (W.LEDGE, W.CLIMB, W.BED)[(i + j + k) % 3])
        w.part = "postmark"                                      # and somebody has thumped it, not very straight
        px, py = (-7.0 if k % 2 else 6.0), -8.5 + 3 * (k % 3)
        for r, m0 in ((66, 22), (45, 16)):
            for i in range(m0):
                e = math.tau * (i + 0.5) / m0
                p, m = at(px + r * math.cos(e) / S, py + r * math.sin(e) / S, 19)
                w.plate(p, m, -x * math.sin(e) + y * math.cos(e), (6, 5, math.tau * r / m0 * 0.90), hues[3] if k % 2 else hues[1])
        for line in range(4):
            for i in range(11):
                u = (px * S + (78 + 19 * i) * (1 if k % 2 else -1)) / S
                v = py + (line - 1.5) * 1.75 + 0.55 * math.sin(0.95 * i)
                p, m = at(u, v, 19)
                if abs(u) < hx + 3:
                    w.plate(p, m, W.unit(x * (1 if k % 2 else -1) + y * 0.42 * math.cos(0.95 * i)), (6, 5, 18), hues[3] if k % 2 else hues[1])


def letter(w, c, n, f, size, k):
    """An envelope with a striped edge, the back of it facing n."""
    s = np.cross(n, f)
    w.part = "letter"
    for z in (-1, 0, 1):
        w.plate(c + s * z * size * 0.21, n, f, (size * 0.20, 6, size * 0.92), W.BLUE)
    for z in (-1, 1):
        for i in range(5):
            w.plate(c + s * z * size * 0.35 + f * (i - 2) * size * 0.19, n, W.unit(f + s * 0.3), (size * 0.07, 7, size * 0.15), W.TEAMS[2] if i % 2 else W.TEAMS[0])
        w.plate(c + n * 6 + f * z * size * 0.20 + s * size * 0.08, n, W.unit(f * z - s * 0.62), (size * 0.045, 5, size * 0.46), W.TEAMS[(k + 1) % 3])
    w.plate(c + n * 9 - s * size * 0.06, n, f, (size * 0.12, 6, size * 0.12), W.TEAMS[2])


def rounds(w):
    """Three rounds, and every letter in them on its way."""
    for r, (pole, h, count) in enumerate((((0.3, 1, 0.2), 80, 17), ((1, -0.2, 0.5), 104, 16), ((-0.4, 0.3, 1), 128, 18))):
        p = W.unit(H @ np.array(pole, float))
        a, b = W.tangent_pair(p)
        for i in range(count):
            t = math.tau * i / count
            d = a * math.cos(t) + b * math.sin(t)
            f = b * math.cos(t) - a * math.sin(t)
            n = W.unit(d + p * 0.5 * math.sin(3 * t) + f * 0.25 * math.cos(5 * t))
            letter(w, d * (G0 + h + 18 * math.sin(4 * t)), n, W.unit(f - n * (f @ n)), 78, i + r)


H = W.frame([0.20, 0.90, 0.35], [0.94, -0.20, 0.0])


def globe(w):
    """Everywhere they were sent from, with the lines on."""
    m = 40
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(4, round(math.tau * r / 36))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            d = H[:, 1] * math.sin(lat) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(lat)
            g = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
            lands = math.sin(1.9 * e + 1.3 * lat) + math.sin(2.7 * lat - 1.1 * e + 0.6) + 0.45 * math.sin(5 * e + 4 * lat)
            dry = lands > 0.72 or abs(lat) > 1.32
            w.part = "land" if dry else "sea"
            hue = W.TEAMS[int(e / math.tau * 5) % 3] if dry and abs(lat) < 1.32 else W.BLUE
            w.plate(d * (G0 - (11 if dry else 20)), d, g, (32, 9 if dry else 6, math.tau * r / n * 0.94), hue)
            if dry and (3 * i + 5 * j) % 13 == 0:
                w.sow(d * (G0 - 5), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    stamps(w)
    rounds(w)
    globe(w)
    land.first(w, "postmark", "picture", "edge", "letter", "land", "sea")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def front(k, away, right=0.0, high=0.0, fov=84):
    c, n, x, y = sheet(k)
    return look(c + n * away + x * right + y * high, c, fov, y)


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "ship": front(0, 270, -60, 20),
    "fish": front(3, 270, 50, 10),
    "rocket": front(4, 270, -30, 10),
    "train": front(6, 270, 60, 20),
    "letters": look(W.unit(H @ np.array([0.5, 0.3, 1.0])) * 690, W.unit(H @ np.array([-0.4, 0.2, 1.0])) * 540, 84),
}
PARTS = {"nucleus": "Meander", "membrane": "Stitches", "cytoplasm": ("Leaf", "streams"), "sky": "Neighbour"}
FLORA = [
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 7), ("Crane", "Space", 3), ("Firefly", "Charge", 5), ("Beetle", "Mass", 3))]
HIVES = []
