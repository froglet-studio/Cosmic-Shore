"""A face under the water, seen from in front: the core looking out through the glass of a diving mask, hair standing straight up off it, a snorkel going up through the silver underside of the sea, a string of bubbles from the wrong place, and a ring of small fish that have come to look.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "upmynose"
SEED = 2549
NAME = "It Has Gone Up My Nose"
DESCRIPTION = "Breathe through your mouth, they said, as if there was anything else to breathe through. The core is behind the glass, looking. Everything is a third nearer than it is, so when you put out a hand to the fish your hand is short, and the fish knows. The ceiling is the sea from underneath and it is made of silver, and there is a round window in it straight up where the sky comes in. That is the only part you can see out of. Your hair has stood up. It does not weigh anything down here and it has only just found out. The bubbles are coming from the nose, and they ought not to be, and that is the salt you can taste, right at the back. Forty small fish have come to see what it is. One of them has looked you in the eye. Do not laugh. You will let it in."
ORIGIN = {
    "maker": "a holiday, in the first ten seconds of the good part",
    "today": "two metres down, off the end of a jetty, holding on to it",
    "needs": "a window for the eyes, a pipe to the top, and nerve",
}
MASK, SKIN, HAIR, FISH = (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2], W.TEAMS[1])
UP = np.array([0.0, 1.0, 0.0])
TUBE = [(-220, -460, -540), (-440, -450, -430), (-600, -330, -230), (-660, -60, -90), (-650, 240, -30), (-610, 520, -10), (-570, 800, 0), (-545, 1000, 10)]


def frame(f):
    """The rim of the mask: wide, flat on top, with a notch at the bottom for the nose."""
    x = 470 * math.copysign(abs(math.cos(f)) ** 0.72, math.cos(f))
    y = 265 * math.copysign(abs(math.sin(f)) ** 0.72, math.sin(f)) + 110
    if y < 110:
        y += 150 * math.exp(-(x / 105) ** 2)
    return np.array([x, y, 0.0])


def on_face(x, y, r):
    """Pressed on to the round face: the same place across and up, at a distance r from the middle."""
    d2 = x * x + y * y
    z = -math.sqrt(max(r * r - d2, 0.10 * r * r))
    p = np.array([x, y, z])
    return p * r / np.linalg.norm(p) if d2 > 0.9 * r * r else p


def mask(w):
    m = 78
    pts = [frame(math.tau * i / m) for i in range(m)]
    for r, wide, thick, col, grow in ((640, 40, 46, MASK, 1.0), (600, 34, 20, W.BLUE, 0.93), (566, 60, 14, MASK, 1.07), (520, 60, 12, MASK, 1.12)):
        line = [on_face(p[0] * grow, (p[1] - 110) * grow + 110, r) for p in pts]
        for i in range(m):
            p, g = (line[i] + line[(i + 1) % m]) / 2, line[(i + 1) % m] - line[i]
            far = np.linalg.norm(g)
            if far < 6:
                continue
            w.part = "mask"
            w.plate(p, W.unit(p), g / far, (wide, thick, far * 0.92), col if i % 13 else W.BLUE)
    for k in (-1, 1):                                                        # the strap, going back round the head
        for q in range(15):
            a = 1.02 + q * 0.145
            d = np.array([k * math.sin(a), 0.12 + 0.04 * q, -math.cos(a)])
            d = W.unit(d)
            g = W.unit(np.cross(d, UP))
            w.part = "strap"
            for s in (-1, 0, 1):
                w.plate(d * 520 + UP * 36 * s, d, g, (31, 17, 71), MASK if s else W.BLUE)


def face(w):
    """The face round the glass, two eyes behind it that are too wide open, a nose, and a mouth full of rubber."""
    for d in W.fibonacci(620):
        p = d * 474
        x, y = p[0], p[1]
        if d[1] < -0.95 or d[1] > 0.93 or d[2] > 0.35:
            continue
        if d[2] < 0.05 and (abs(x) / 415) ** 2.6 + (abs(y - 110) / 225) ** 2.6 < 1:
            continue                                                         # the window
        w.part = "face"
        w.plate(p, d, W.tangent_pair(d)[0], (56, 11, 56), SKIN)
    for k in (-1, 1):
        c = np.array([k * 172.0, 130.0, 0])
        for r, n, z, col, R in ((104, 26, (24, 17, 30), W.BLUE, 500), (66, 18, (22, 17, 34), MASK, 512), (28, 8, (21, 17, 32), W.BLUE, 520)):
            for j in range(n):
                f = math.tau * j / n
                e = np.array([math.cos(f), math.sin(f), 0])
                p = on_face(*(c + e * r)[:2], R)
                w.part = "eye"
                w.plate(p, W.unit(p), e, z, col)
        for q in range(7):                                                   # eyebrows, right up
            t = (q - 3) / 3
            p = on_face(k * (180 + 92 * t), 300 - 34 * t * t, 520)
            w.part = "brow"
            w.plate(p, W.unit(p), [1, -0.5 * t * k, 0], (34, 26, 32), HAIR)
    for i in range(5):                                                       # the nose, in the notch
        for q in (-1, 0, 1):
            y = 10 - 44 * i
            p = on_face(q * (16 + 7 * i), y, 520 + 15 * i - 24 * abs(q))
            w.part = "nose"
            w.plate(p, W.unit(p + np.array([q * 260, 0, 0])), UP, (17 + 7 * i, 18, 41), SKIN)
    for j in range(16):
        f = math.tau * j / 16
        p = on_face(-30 + 122 * math.cos(f), -318 + 56 * math.sin(f), 540)
        q = on_face(-30 + 122 * math.cos(f + 0.1), -318 + 56 * math.sin(f + 0.1), 540)
        w.part = "lips"
        w.plate(p, W.unit(p), q - p, (30, 32, 38), W.BLUE)


def snorkel(w):
    pts = [np.array(p, float) for p in [(-30, -318, -470), (-60, -380, -560)] + TUBE]
    L = [0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + np.linalg.norm(b - a))
    m = int(L[-1] / 40)
    at = np.linspace(0, L[-1], m + 1)
    line = [np.array([np.interp(s, L, [p[k] for p in pts]) for k in range(3)]) for s in at]
    for _ in range(5):
        line = [line[0]] + [(line[i - 1] + 2 * line[i] + line[i + 1]) / 4 for i in range(1, m)] + [line[-1]]
    ref = np.array([0.3, 0.1, -1.0])
    for i in range(m):
        p, g = (line[i] + line[i + 1]) / 2, W.unit(line[i + 1] - line[i])
        a = W.unit(ref - g * (ref @ g))
        b = np.cross(g, a)
        r = 47 + (9 if i % 3 == 0 and i < m * 0.45 else 0)
        for j in range(10):
            f = math.tau * j / 10
            d = a * math.cos(f) + b * math.sin(f)
            if i > m * 0.45 and j == 0 and i % 2:                             # slots to look in at
                continue
            w.part = "snorkel"
            w.plate(p + d * r, d, g, (28, 11, 37), W.BLUE if (i * 40 > L[-1] - 190 and (i // 2) % 2) else MASK)


def hair(w):
    """Every lock has gone straight up and is thinking about it."""
    n = 0
    for i, d in enumerate(W.fibonacci(300)):
        if d[1] < 0.50 or (d[2] < -0.5 and d[1] < 0.80):
            continue
        n += 1
        pts = []
        long = 330 + 150 * math.sin(i * 1.7)
        for t in np.linspace(0, 1, 11):
            lift = d * (468 + 60 * t) + UP * long * t
            sway = np.array([math.sin(t * 3.4 + i * 0.35), 0, math.cos(t * 2.8 + i * 0.5)]) * 58 * t
            pts.append(lift + sway)
        pts = [p for p in pts if np.linalg.norm(p) < 985]
        if len(pts) < 3:
            continue
        w.part = "hair"
        w.rod(pts, 36, 19, 42, HAIR if n % 6 else W.BLUE)


def ceiling(w):
    """The sea from underneath, in slow swells, with the round window in the middle of it."""
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = i * 86.0, j * 86.0
            r = math.hypot(x, z)
            if not 330 < r < 790:
                continue
            h = lambda a, b: 985 - 0.00052 * (a * a + b * b) + 26 * math.sin(a * 0.011 + b * 0.006) + 16 * math.sin(b * 0.017 - a * 0.004)
            y = h(x, z)
            n = W.unit([h(x - 9, z) - h(x + 9, z), 18, h(x, z - 9) - h(x, z + 9)])
            if math.hypot(x + 550, z) < 110:
                continue
            w.part = "ceiling"
            w.plate([x, y, z], n, [1, 0, 0.3], (81, 10, 81), MASK if (i * 3 + j * 5) % 7 < 2 else W.BLUE)
    for r, k in ((316, 40), (276, 36)):
        for j in range(k):
            f = math.tau * j / k
            w.part = "window"
            w.plate([r * math.cos(f), 1000 + 8 * math.sin(5 * f), r * math.sin(f)], UP, [math.cos(f), 0, math.sin(f)], (math.tau * r / k * 0.86, 16, 22), W.BLUE)


def bubbles(w):
    p = np.array([210.0, -110.0, -640.0])
    for i in range(15):
        r = 15 + 3.6 * i ** 0.9
        c = p + np.array([30 * math.sin(i * 1.4) + 66 * i ** 0.75, 74 * i, 60 * math.cos(i * 1.1) - 0.2 * i * i + 12 * i])
        if not 520 + r < np.linalg.norm(c) < 1120:
            c = c * (560 / np.linalg.norm(c)) if np.linalg.norm(c) < 560 else c
        for d in W.fibonacci(12 if i < 5 else 20):
            if d[1] < -0.72:
                continue
            w.part = "bubble"
            w.plate(c + d * r, d, W.tangent_pair(d)[0], (r * (1.0 if i < 5 else 0.78), 8, r * (1.0 if i < 5 else 0.78)), W.BLUE)


def fish(w):
    """Forty small fish in a loose ring round the face, all of them pointing at it and turning away at the last moment."""
    for i in range(40):
        a = math.tau * i / 40
        R = 890 + 90 * math.sin(i * 2.4)
        p = np.array([math.cos(a) * R, -60 + math.sin(a) * R * 0.80, -350 + 170 * math.sin(i * 1.3)])
        p = p * min(1, 1075 / np.linalg.norm(p))
        if p[1] > 560 or math.hypot(p[0] + 610, p[2] + 60) < 190 and p[1] > -350:
            continue
        g = W.unit(np.array([-math.sin(a), math.cos(a), 0.25 * math.sin(i)]) * 1.0 - W.unit(p) * 0.55)
        u = W.unit(UP - g * g[1])
        s = np.cross(g, u)
        for k in range(5):
            h = (24, 44, 50, 38, 20)[k]
            w.part = "fish"
            w.plate(p + g * (50 - 27 * k), s, g, (h, (18, 26, 28, 20, 12)[k], 25), HAIR if k == 1 else FISH)
        for e in (-1, 1):
            w.plate(p - g * 84 + u * e * 17, s, g * 1.0 - u * e * 0.8, (15, 9, 40), FISH)
        w.part = "fish eye"
        for e in (-1, 1):
            w.plate(p + g * 48 + s * e * 13 + u * 4, s, g, (11, 9, 11), W.BLUE)


def build(w):
    mask(w)
    snorkel(w)
    face(w)
    hair(w)
    ceiling(w)
    bubbles(w)
    fish(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1000), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "nose", "mask", "brow", "lips", "snorkel", "strap", "face", "bubble", "fish", "hair", "window", "ceiling", "fish eye")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([70, 40, -1130], [0, 90, 0], 96),
    "side": eye([-1000, -120, -520], [0, 90, -200], 96),
    "up": eye([330, -420, -900], [-60, 420, -40], 100),
    "above": eye([560, 330, -860], [-40, 330, -60], 96),
}
PARTS = {"nucleus": "Treasurechest", "membrane": "Mangrove", "cytoplasm": ("Cordial", "layers"), "sky": "Curlytails"}
FLORA = [
    {"species": "Banksia", "element": "Time", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hippo", "Mass", 2), ("Koi", "Space", 4), ("Crab", "Charge", 3), ("Tern", "Time", 3))]
HIVES = []
