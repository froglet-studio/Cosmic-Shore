"""One old man, one lamp, forty voices.
"""
import math

import numpy as np

import land
import world as W

KEY = "shadowplay"
SEED = 2099
NAME = "The Rest Is Done with Sticks"
DESCRIPTION = "The core is the lamp. Round it stand six puppets cut out of leather, thin as a leaf and full of holes, each held up on its sticks, and a long way behind every one is its shadow, half as big again and doing exactly the same. There is a king, a demon, a bird, a horse, a crocodile and a moon with a rabbit in it. Fly between a puppet and its shadow, and for a moment you are in the story."
ORIGIN = {
    "maker": "somebody sitting on the floor with a hammer and a very small chisel",
    "today": "the core shines, and nothing here has ever used the shadow",
    "needs": "something flat that is willing to stand in the way of a light",
}
G0 = 456.0
NEAR, FAR = 700.0, 1062.0
S = 16.5                                                         # one square of leather, up close
H = W.frame([0.30, 0.88, 0.36], [0.92, -0.32, 0.05])
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((0, 0, 1), (1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, 0, -1), (0, -1, 0))]
R = math.hypot


def lace(x, y):
    """Holes, in rows."""
    return (int(x + 60) % 3 == 1) and (int(y + 60) % 3 == 1)


def king(x, y):
    if y > 9 and abs(x) < 3.4 and (y < 11 or abs(((x + 3.4) % 2.3) - 1.1) < 0.7 + (13 - y) * 0.25):
        return 2
    if R((x - 0.6) / 1.0, y - 6.8) < 2.7 or (2.5 < x < 5.2 and abs(y - 6.5 + (x - 2.5) * 0.3) < 0.8):
        return 1 if R(x - 1.6, y - 7.4) > 0.6 else 0
    if -1 < y < 4.4 and abs(x) < 3.2 + (y - 1) * 0.35:
        return 0 if lace(x, y) else 3
    if -9.5 < y <= -1 and abs(x) < 2.6 + (-1 - y) * 0.42:
        return 0 if lace(x, y) else 2 if int(-y) % 4 == 0 else 1
    for a, b, c, d in ((4, 3.4, 8.2, -1), (8.2, -1, 11, 5.5), (-4, 3.4, -8.6, 0.4), (-8.6, 0.4, -9.5, -6)):
        t = max(0, min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2)))
        if R(x - a - t * (c - a), y - b - t * (d - b)) < 0.95:
            return 3
    return 2 if R(x - 11, y - 7) < 1.3 else 0


def demon(x, y):
    r = R(x * 0.9, y - 2)
    if r < 6.6:
        if min(R(x - 2.6, y - 4.2), R(x + 2.6, y - 4.2)) < 1.7:
            return 2 if min(R(x - 2.6, y - 4.2), R(x + 2.6, y - 4.2)) < 0.8 else 0
        if -2.6 < y < 0.2 and abs(x) < 4.6:
            return 2 if int(x + 40) % 2 and (y > -0.9 or y < -1.7) else 0
        return 1 if r > 5.2 or R(x, y - 1.4) < 1.3 else 3
    for z in (-1, 1):
        a = z * x
        if 3 < a < 8.6 and abs(y - 8.2 - 0.32 * (a - 3) ** 1.35) < 1.5 - 0.2 * (a - 3):
            return 2
    e = math.atan2(y - 2, x)
    if r < 11 + 1.6 * math.sin(9 * e) and int(r) % 2 == 0 and abs(math.sin(4.5 * e)) > 0.25:
        return 1
    return 1 if -11 < y < -6 and abs(x) < 1.6 + abs(math.sin(y)) else 0


def bird(x, y):
    if R(x / 4.6, (y + 1) / 2.7) < 1:
        return 0 if lace(x, y) else 1
    if 3 < x < 6 and abs(y - 1.6 - (x - 3) * 1.3) < 1.3:
        return 1
    if R(x - 6.4, y - 6) < 1.8:
        return 0 if R(x - 6.8, y - 6.4) < 0.6 else 3
    if 7.8 < x < 11 and abs(y - 5.6 + 0.25 * (x - 7.8)) < 0.9 - 0.22 * (x - 7.8):
        return 2
    if 7.6 < y < 11 and abs(x - 5.6 + (y - 7.6) * 0.5) < 0.6 or R(x - 4, y - 11) < 0.9:
        return 2
    for i in range(6):                                           # a tail in six plumes, each with an eye
        a = 2.35 + 0.30 * i
        u, v = x * math.cos(a) + (y + 1) * math.sin(a), -x * math.sin(a) + (y + 1) * math.cos(a)
        if 3.5 < u < 12.4 and abs(v) < 0.55 + 0.095 * (u - 3.5):
            return 0 if abs(u - 10.8) < 0.7 and abs(v) < 0.6 else 2 if u > 9.2 else 3 if i % 2 else 1
    return 2 if -8.5 < y < -3.4 and abs(abs(x - 0.5) - 1.3) < 0.5 else 0


def horse(x, y):
    if R(x / 6.2, (y - 0.4) / 2.9) < 1:
        return 2 if abs(x) < 2.3 and y > -1 else 0 if lace(x, y) else 1
    if 3.6 < x < 9 and abs(y - 2 - (x - 3.6) * 1.05) < 2.0 - 0.1 * (x - 3.6):
        return 1
    if R((x - 10) / 2.6, (y - 7.4 + (x - 10) * 0.35) / 1.4) < 1:
        return 0 if R(x - 9.6, y - 8) < 0.55 else 1
    if 3 < x < 8.4 and 1.7 < y - 2 - (x - 3.6) * 1.05 < 3.6:
        return 2 if int(x * 2) % 2 else 3
    for a, b, c, d in ((4.4, -1.6, 8.2, -4), (8.2, -4, 6.6, -7.4), (3.4, -2, 5, -9.6), (-4.4, -1.6, -8.4, -4.8), (-8.4, -4.8, -11, -4), (-3.8, -2, -5.4, -9.6)):
        t = max(0, min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2)))
        if R(x - a - t * (c - a), y - b - t * (d - b)) < 1.0:
            return 1
    return 3 if -12 < x < -5.4 and abs(y - 1.4 - 2.6 * math.sin((x + 5.4) * 0.45 + 2.6)) < 1.3 else 0


def crocodile(x, y):
    back = 1.9 - 0.012 * x * x * (1 if x < 0 else 0.6)
    if -11.5 < x < 4.4 and -2.6 + 0.02 * max(0, -x) ** 1.7 < y < back + (1.2 if int(x + 40) % 2 else 0):
        return 0 if lace(x, y) else 2 if y > back - 0.7 else 1
    if 4.4 <= x < 12.4:                                          # agape
        u = x - 4.4
        if 0.4 + 0.50 * u < y < 2.8 + 0.48 * u - 0.07 * u * u * 0.3:
            return 0 if R(x - 5.6, y - 2.7) < 0.7 else 1
        if -2.8 - 0.10 * u < y < -0.6 - 0.22 * u + 0.5:
            return 1
        if (0.4 + 0.50 * u - 1.3 < y <= 0.4 + 0.5 * u or -0.1 - 0.22 * u < y < 1.0 - 0.22 * u) and int(x * 1 + 40) % 2 and u > 1.4:
            return 3
    for a in (-6, 1.5):
        if abs(x - a - 0.35 * (y + 2)) < 1.1 and -6 < y < -2:
            return 1
        if -6.9 < y <= -5.7 and -0.5 < x - a + 1.4 < 3:
            return 2
    return 3 if y < -8 and abs(y + 9.2 - 0.8 * math.sin(1.1 * x)) < 0.6 else 0


def moon(x, y):
    if R(x, y) < 8.4 and R(x - 4.2, y - 1.4) > 6.8:
        return 2 if R(x, y) > 7.2 else 0 if lace(x, y) else 3
    if R(x - 4.6, y - 0.4) < 2.6:                                # a rabbit in it, as there is
        return 1
    if min(abs(x - 4.0 - (y - 2) * 0.14), abs(x - 5.8 - (y - 2) * 0.24)) < 0.6 and 2 < y < 6.4:
        return 1
    e, r = math.atan2(y, x), R(x, y)
    return 2 if 9.6 < r < 12 and abs(math.remainder(e, math.tau / 14)) < 0.13 * (12.8 - r) / 2 else 0


PUPPETS = (king, demon, bird, horse, crocodile, moon)


def play(w):
    for k, draw in enumerate(PUPPETS):
        d = SPOTS[k]
        up = H[:, 1] if abs(d @ H[:, 1]) < 0.7 else H[:, 0]
        y = W.unit(up - d * (up @ d))
        x = np.cross(-d, y) * (1 if k in (0, 2, 4) else -1)   # facing the lamp, or facing the other way
        A, C = (W.TEAMS[2], W.TEAMS[0]) if k % 2 else (W.TEAMS[0], W.TEAMS[2])
        hues = (None, A, C, A)
        for j in range(-13, 14):
            for i in range(-13, 14):
                hue = draw(i * 0.96, j * 0.96)
                if not hue:
                    continue
                p = d * NEAR + (x * i + y * j) * S
                w.part = "puppet"
                w.plate(p, d, y, (S * 0.95, 6, S * 0.95), hues[hue])
                q = W.unit(p)                                    # and the light goes straight on
                t = (FAR - 46 * (1 - float(q @ d)) * 0) / float(q @ d)
                if np.linalg.norm(q * t) > 1158:
                    continue
                w.part = "shadow"
                w.plate(q * t, d, y, (S * FAR / NEAR * 0.95, 6, S * FAR / NEAR * 0.95), W.TEAMS[1])
        w.part = "stick"
        for a, lean in ((0, 0.0), (-1, 0.42), (1, -0.42)):       # one up the middle and one to each hand
            top = d * NEAR + (x * a * 7.5 - y * (9.5 if a == 0 else 3)) * S - d * 10
            foot = W.unit(d - y * (0.44 + 0.05 * abs(a)) + x * a * 0.10) * (G0 - 6)
            n = 8
            for i in range(n):
                w.plate(foot + (top - foot) * (i + 0.5) / n, W.tangent_pair(W.unit(top - foot))[0], top - foot, (9, 9, np.linalg.norm(top - foot) / n * 0.95), W.TEAMS[2] if i % 2 == 0 else W.BLUE)
        hand = W.unit(d - y * 0.44) * (G0 + 8)
        w.part = "hand"
        u = W.unit(hand)
        for i in range(4):
            w.plate(hand + d * 0 + x * (i - 1.5) * 15 + u * 14, u, y, (12, 13, 40), W.TEAMS[0])
        w.plate(hand + y * -34 + u * 8, u, y, (62, 22, 34), W.TEAMS[0])
        w.plate(hand + y * -74 + u * 4, u, y, (52, 26, 40), W.TEAMS[1])


def lamp(w):
    """Brass, pierced all over, so that it is bright in every direction."""
    w.part = "lamp"
    m = 34
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(6, 6 * round(math.tau * r / 50 / 6))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            d = H[:, 1] * math.sin(lat) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(lat)
            g = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
            if (i + 2 * j) % 3 == 0:
                continue
            hue = W.TEAMS[2] if j in (1, 32) else W.BLUE
            w.plate(d * (G0 - 20), d, g, (math.pi * G0 / m * 0.90, 9, math.tau * r / n * 0.90), hue)
            if (3 * i + 5 * j) % 11 == 0:
                w.sow(d * (G0 - 14), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    play(w)
    lamp(w)
    land.first(w, "puppet", "hand", "stick", "shadow", "lamp")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (H[:, 1] if up is None else np.asarray(up)).tolist()}


def facing(k, right=350.0, high=60.0, fov=96):
    """From beside the lamp, with the puppet on one side and its shadow on the other."""
    d = SPOTS[k]
    up = H[:, 1] if abs(d @ H[:, 1]) < 0.7 else H[:, 0]
    y = W.unit(up - d * (up @ d))
    x = np.cross(-d, y)
    return look(d * 540 + x * right + y * high, d * 850 + x * right * 0.12, fov, y)


SHOTS = {
    "whole": {"azimuth": 20, "elevation": 14, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 64},
    "king": facing(0),
    "demon": facing(1, -360),
    "bird": facing(2),
    "horse": facing(3, -360),
    "crocodile": facing(4),
}
PARTS = {"nucleus": "Chessmen", "membrane": "Stitches", "cytoplasm": ("Lamplight", "streams"), "sky": "Curtainup"}
FLORA = [
    {"species": "Lotus", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 7), ("Firefly", "Charge", 6), ("Beetle", "Mass", 4), ("Crane", "Space", 2))]
HIVES = []
