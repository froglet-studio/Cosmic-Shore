"""It is a road, and it has started to wave.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theroadstartedtowave"
SEED = 2894
NAME = "The Line in the Middle Kept Still"
DESCRIPTION = "It was a very thin bridge, and it was very long, and it was the prettiest one that anybody had made. And it bounced. It bounced while they were building it, and the men had to chew lemons. When it was open then people came from miles away, and paid, to drive over it and feel sick. You could see the car in front go up, and then you could not see it. They called it Gertie. And then one morning there was a wind, and it was not even much of a wind. And it stopped going up and down and it began to twist. This side went up while that side went down, and then the other way. Every time that it twisted then the wind got a better hold of it, so it twisted more. A man got out of his car and he had to go home on his hands and knees along the line in the middle. That was the only bit that kept still. And it was at that all the morning, and there was a man there with a film camera. So that is how everybody knows. And it came down in the water at eleven o'clock. They have built another one now, and they put it in a wind before they let anybody have it, a little one of it, in a room. It is still down there, the old one. It has got an octopus in."
SUBJECT = "Tacoma Narrows bridge collapse 1940, Galloping Gertie, aeroelastic flutter, suspension bridge twisting in the wind"
ORIGIN = {
    "maker": "a bridge that was thin and pretty, and not even much of a wind",
    "today": "this side is going up while that side goes down",
    "needs": "to be an octopus's house",
}
ROAD, STEEL, SEA = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def beast(w, c, u, f, dom, k=1.0, legs=84, neck=(62, 74), ears=34, nose=40, tail=((-20, -10), (-26, -58)), horns=None, trim=None, part="beast", head_turn=0.0):
    """Something on four legs. c is the ground under its middle; neck is how far on and how far up its head is from its shoulders."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    trim = W.BLUE if trim is None else trim
    top = legs + 34
    w.part = part
    T.limb(w, [h(-84, top), h(-30, top - 6), h(26, top - 4), h(72, top + 6)], 36 * k, dom, 23 * k)
    a = (72 + neck[0], top + neck[1])
    T.limb(w, [h(76, top + 14), h((76 + a[0]) / 2 + 4, (top + a[1]) / 2 + 6), h(a[0] - 8, a[1] - 14)], 23 * k, dom, 20 * k)
    g = W.unit(f * math.cos(head_turn) + s * math.sin(head_turn))
    t = np.cross(u, g)
    o = h(*a)
    for q in W.fibonacci(30):
        w.plate(o + (g * (q @ X) * 38 + u * (q @ UP) * 31 + t * (q @ Z) * 28) * k, g * (q @ X) + u * (q @ UP) + t * (q @ Z), W.tangent_pair(g * (q @ X) + u * (q @ UP) + t * (q @ Z))[0], (18 * k, 10 * k, 18 * k), dom)
    T.limb(w, [o + (g * 30 - u * 7) * k, o + (g * (30 + nose * 0.6) - u * 15) * k, o + (g * (30 + nose) - u * 20) * k], 17 * k, trim, 17 * k)
    for e in (-1, 1):
        w.plate(o + (g * 26 + t * 25 * e + u * 10) * k, g * 0.5 + t * e, u, (11 * k, 11 * k, 11 * k), trim)
        m = max(1, round(ears / 22))
        for i in range(m):
            w.plate(o + (-g * 10 + t * (17 + 5 * i) * e + u * (34 + 22 * i)) * k, g, u + 0.25 * t * e, ((19 - 6 * i / m) * k, 10 * k, 21 * k), dom if i < m - 1 or m == 1 else trim)
        if horns is not None:
            for i in range(5):
                b = 0.45 * i
                w.plate(o + (-g * (6 + 44 * math.sin(b)) + t * 12 * e + u * (34 + 40 * (1 - math.cos(b)) + 22 * math.sin(b))) * k, t, u * math.cos(b) - g * math.sin(b), ((14 - 2 * i) * k, 12 * k, 19 * k), horns)
        for x, bend in ((-74, -13), (62, 5)):
            T.limb(w, [h(x, legs + 14, 21 * e), h(x + bend, legs * 0.5, 23 * e), h(x, 5, 23 * e)], 11 * k, dom, 18 * k)
            w.plate(h(x + 4, 1, 23 * e), u, f, (17 * k, 10 * k, 24 * k), trim)
    b = (-96, top + 6)
    p = [h(*b)] + [h(b[0] + x, b[1] + y) for x, y in tail]
    T.limb(w, p, 9 * k, dom, 17 * k)

HALF = 185.0


def deck(x):
    """Where the middle of the road is, and which way is across it. The middle keeps still."""
    s = np.array([x, -560.0 - 0.00006 * x * x + 10 * math.sin(x / 210.0), -90.0])
    a = 0.86 * math.sin(math.pi * x / 640.0) * (1 if abs(x) < 640 else 0.35)
    return s, np.array([0.0, math.sin(a), -math.cos(a)])


def build(w):
    n = 54
    for i in range(n):
        x = -1010 + 2020 * (i + 0.5) / n
        c, a = deck(x)
        d = W.unit(deck(x + 4)[0] - deck(x - 4)[0])
        up = np.cross(a, d)
        if up[1] < 0:
            up = -up
        for j in range(-4, 5):                                               # the road
            p = c + a * HALF * j / 4
            p2 = deck(x + 18)[0] + deck(x + 18)[1] * HALF * j / 4
            p1 = deck(x - 18)[0] + deck(x - 18)[1] * HALF * j / 4
            if fits(p, 440, 1165):
                w.part = "line" if j == 0 else "road"
                w.plate(p, up, p2 - p1, (40, 15, 34), ROAD if j == 0 or abs(j) == 4 else W.BLUE)
        for e in (-1, 1):                                                    # and the thin side of it, that the wind got hold of
            p = c + a * (HALF + 24) * e - up * 14
            if fits(p, 440, 1165):
                w.part = "girder"
                w.plate(p, a, d, (62, 13, 34), STEEL if i % 2 else W.BLUE)
            if i % 9 == 4:
                for m in range(4):
                    q = c + a * (HALF - 24) * e + up * (28 + 34 * m) - a * e * (0 if m < 3 else 18)
                    if fits(q, 440, 1165):
                        w.part = "lamp"
                        w.plate(q, d, up if m < 3 else a, (10, 10, 32), ROAD)
    for tx in (-640.0, 640.0):                                               # two towers
        for e in (-1, 1):
            for m in range(37):
                y = -985 + 45.0 * m
                p = np.array([tx, y, -90.0 + e * (238 - 0.045 * (y + 985))])
                if fits(p, 440, 1168):
                    w.part = "tower"
                    w.plate(p, X, UP, (54, 58, 41), STEEL if m % 6 == 0 else W.BLUE)
        for y in (-300.0, 30.0, 360.0, 640.0):
            for k in range(-3, 4):
                p = np.array([tx, y + (26 if abs(k) == 3 else 0), -90.0 + 54 * k])
                if fits(p, 440, 1168):
                    w.part = "tower"
                    w.plate(p, X, Z, (52, 38, 50), STEEL)
    for e in (-1, 1):                                                        # and it was all hung from two bits of wire
        last = None
        for i in range(61):
            x = -1010 + 2020 * i / 60
            t = abs(x) / 640
            y = -330 + 1000 * t * t if t < 1 else 670 - 1500 * (t - 1)
            z = -90 + e * (205 + 30 * min(1, t))
            c, a = deck(x)
            sway = (a[1] * -e) * 90 * (1 - min(1, t))
            p = np.array([x, y + sway, z])
            if last is not None and fits(p, 440, 1168) and fits(last, 440, 1168):
                w.part = "cable"
                w.plate((p + last) / 2, Z, p - last, (21, 21, np.linalg.norm(p - last) * 0.9), STEEL if i % 4 else W.BLUE)
            last = p
            if i % 2 == 0 and abs(x) < 600:
                b = c + a * (HALF + 20) * (-e)
                L = p - b
                k = max(1, int(np.linalg.norm(L) / 58))
                if L[1] > 60:
                    for m in range(k):
                        q = b + L * (m + 0.5) / k
                        if fits(q, 440, 1168):
                            w.part = "hanger"
                            w.plate(q, Z, L, (7, 7, np.linalg.norm(L) / k * 0.8), W.BLUE if m % 3 else STEEL)
    x = 215.0                                                                # there is a car that he has left
    c, a = deck(x)
    d = W.unit(deck(x + 4)[0] - deck(x - 4)[0])
    up = np.cross(a, d)
    up = up if up[1] > 0 else -up
    q = c + a * 92 * (1 if a[1] < 0 else 1) + up * 20
    for i in range(-3, 4):
        for j in (-1, 0, 1):
            for m in range(4):
                if m >= 2 and abs(i) > 1:
                    continue
                if abs(i) == 3 or abs(j) == 1 or m == 3 or (m == 1 and abs(i) > 1):
                    p = q + d * 27 * i + a * 33 * j + up * (14 + 23 * m)
                    if fits(p, 440, 1165):
                        w.part = "car"
                        w.plate(p, a * j if j else up, d, (22 if j else 30, 21, 25), SEA if m != 2 else W.BLUE)
    c, a = deck(-150.0)                                                      # and there he goes, along the line in the middle
    d = -W.unit(deck(-146.0)[0] - deck(-154.0)[0])
    up = np.cross(a, d)
    up = up if up[1] > 0 else -up
    man(w, c + up * 34, W.unit(up * 0.45 + d), W.unit(d * 0.5 - up), SEA, 1.25, ((0.9, 0.2), (0.7, -0.2)), stride=0.5, part="man")
    man(w, np.array([-880.0, -430.0, -420.0]), UP, np.array([0.9, 0.0, 0.2]), ROAD, 1.35, ((0.8, 0.7), (0.8, 0.5)), part="man")       # with a film camera
    for i in range(12):
        g = math.tau * i / 12
        for k in range(2):
            w.part = "camera"
            w.plate(np.array([-790.0, -290.0 + 0 * k, -400.0 + (k * 2 - 1) * 14]) + np.array([math.cos(g), math.sin(g), 0]) * 36, [math.cos(g), math.sin(g), 0], [-math.sin(g), math.cos(g), 0], (12, 9, 17), SEA)
    for x in range(-5, 6):
        for z in range(-3, 4):
            p = np.array([-880.0 + 48 * x, -455.0 - 6 * abs(x + z) - 0.3 * abs(x) ** 3, -420.0 + 48.0 * z])
            if fits(p, 440, 1165) and x * x * 0.4 + z * z < 9.5:
                w.part = "bank"
                w.plate(p, UP + 0.15 * np.array([x, 0, z]) / 3, X, (45, 26, 45), SEA if (x + 2 * z) % 4 == 0 else W.BLUE)
    for i in range(460):                                                     # it is a long way down
        g = i * W.GOLDEN
        r = 800 * math.sqrt((i + 0.5) / 460)
        x, z = r * math.sin(g), -r * math.cos(g)
        h = 20 * math.sin(x / 60.0 + 1.3 * math.sin(z / 120.0))
        p = np.array([x, -890.0 + h, z])
        if fits(p, 480, 1168):
            w.part = "sea"
            w.plate(p, [-0.33 * math.cos(x / 60.0 + 1.3 * math.sin(z / 120.0)), 1, 0], Z, (39, 12, 57), SEA if h > 11 else W.BLUE)
    for k in range(9):                                                       # and it was not even much of a wind
        y0 = -120 + 110.0 * k
        for m in range(24):
            t = m / 23
            p = np.array([-420.0 + 105 * k + 60 * math.sin(4 * t + k), y0 * 0.8 + 50 * math.sin(6 * t + 2 * k), -1000 + 2000 * t])
            if fits(p, 470, 1160) and m % 4:
                w.part = "wind"
                w.plate(p, UP, [0.3 * math.cos(4 * t + k), 0.3 * math.cos(6 * t + 2 * k), 1], (12, 8, 50), W.BLUE if m % 3 else SEA)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "car", "camera", "lamp", "line", "road", "girder", "tower", "cable", "hanger", "bank", "sea", "wind")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, -120, -1170], [0, -160, 0], 122),
    "along": eye([-1000, -300, -420], [200, -540, -90], 96),
    "car": eye([330, -300, -760], [130, -560, -90], 88),
    "above": eye([200, 900, -700], [0, -300, 0], 108),
}
PARTS = {"nucleus": "Lefthandsideup", "membrane": "Geese", "cytoplasm": ("Surfsup", "streams"), "sky": "Currents"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
