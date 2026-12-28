"""It is not warm, but we are here now.

We have come all this way and we have got the chairs out. Somebody has sand in the sandwiches and somebody is crying about a gull. Later on it will be the best
day any of them ever had.
"""
import math

import numpy as np

import land
import world as W

KEY = "pier"
SEED = 1499
NAME = "We Are Here Now"
DESCRIPTION = "A seaside pier runs right round the world on iron legs, over the top of the waves, with onion domes along it and strings of bulbs overhead. There is a beach at each end of the world with striped huts, deckchairs, and an ice cream as tall as a lighthouse. Weave between the legs under the boards with the sea just below you."
ORIGIN = {
    "maker": "a walker that wanted to go out to sea without getting wet",
    "today": "roads here go on the ground or between towers (Great Spans, Rush Hour)",
    "needs": "a floor held up over water on a great many thin legs",
}
H = W.frame([0.44, 0.74, 0.50], [0.88, -0.15, -0.42])
G0 = 456.0
UP = H[:, 1]
DECK = 636.0


def spot(e, q):
    return UP * math.sin(q) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(q)


def along(e):
    return -H[:, 0] * math.sin(e) + H[:, 2] * math.cos(e)


DOMES = [math.tau * (i + 0.5) / 5 for i in range(5)]


def pier(w):
    n = round(math.tau * DECK / 40)
    for i in range(n):
        e = math.tau * i / n
        d, g = spot(e, 0), along(e)
        w.part = "deck"
        for y in (-66, -22, 22, 66):
            w.plate(d * DECK + UP * y, d, UP, (36, 7, 41), W.BLUE if (i + (y > 0)) % 5 else W.TEAMS[2])
        w.part = "rail"
        for z in (1, -1):
            w.plate(d * (DECK + 40) + UP * 91 * z, UP, g, (6, 6, 40), W.TEAMS[1])
            w.plate(d * (DECK + 20) + UP * 91 * z, UP, W.unit(d + g * (0.7 if i % 2 else -0.7)), (5, 5, 40), W.TEAMS[1])
        if i % 4 == 0:                                           # a pair of legs, splayed, with crosses between them
            w.part = "leg"
            for z in (1, -1):
                a, b = d * (DECK - 10) + UP * 52 * z, d * (G0 - 6) + UP * 82 * z
                m = 5
                for j in range(m):
                    p = a + (b - a) * (j + 0.5) / m
                    w.plate(p, g, W.unit(b - a), (11, 11, np.linalg.norm(b - a) / m * 0.95), W.TEAMS[0])
                w.plate(d * (G0 + 6) + UP * 82 * z, d, g, (26, 10, 26), W.TEAMS[0])
            for z in (1, -1):
                a, b = d * (DECK - 26) + UP * 46 * z, d * (G0 + 30) - UP * 70 * z
                for j in (0, 1, 3, 4):
                    p = a + (b - a) * (j + 0.5) / 5
                    w.plate(p, g, W.unit(b - a), (5, 5, np.linalg.norm(b - a) / 5 * 0.9), W.BLUE)
            w.part = "lamp"
            z = 1 if i % 8 else -1
            for j in range(3):
                w.plate(d * (DECK + 62 + 38 * j) + UP * 91 * z, UP, d, (7, 7, 36), W.TEAMS[1])
            w.plate(d * (DECK + 166) + UP * (91 - 14) * z, d, UP, (7, 7, 34), W.TEAMS[1])
            for j in range(6):
                q = math.tau * j / 6
                o = g * math.cos(q) + d * math.sin(q)
                w.plate(d * (DECK + 148) + UP * 62 * z + o * 11, o, UP, (12, 4, 22), W.TEAMS[2])
        if i % 2 == 0:                                           # bulbs on a wire from lamp to lamp, zigzag over the boards
            t = (i % 8) / 8
            y = 77 * math.cos(math.tau * t)
            r = DECK + 150 - 26 * abs(math.sin(math.tau * 2 * t))
            w.part = "bulb"
            w.plate(d * r + UP * y, d, g, (12, 12, 12), W.TEAMS[(i // 2) % 3])


def pavilion(w, e, k):
    """Eight sides, tall windows and an onion on top, right in the middle of the boards, with the way left open through it."""
    d, g = spot(e, 0), along(e)
    c = d * (DECK + 4)
    wall, dome, trim = (W.TEAMS[(k + i) % 3] for i in range(3))
    R = 112.0
    w.part = "hall"
    for i in range(16):
        q = math.tau * (i + 0.5) / 16
        o = g * math.cos(q) + UP * math.sin(q)
        t = np.cross(d, o)
        if abs(math.cos(q)) > 0.90:                              # the doors, one at each end
            w.plate(c + o * R + d * 112, o, t, (34, 8, math.tau * R / 16 * 0.93), trim)
            continue
        w.plate(c + o * R + d * 18, o, t, (32, 8, math.tau * R / 16 * 0.93), wall)
        for z in (1, -1):
            w.plate(c + o * R + t * z * 17 + d * 66, o, d, (8, 7, 60), W.BLUE)
        w.plate(c + o * R + d * 112, o, t, (28, 8, math.tau * R / 16 * 0.93), wall)
    prof = [(134, 130), (150, 102), (176, 124), (206, 130), (236, 116), (262, 86), (284, 50), (308, 22), (338, 8)]
    w.part = "dome"
    for i in range(len(prof) - 1):
        (h0, r0), (h1, r1) = prof[i], prof[i + 1]
        r, L = (r0 + r1) / 2, math.hypot(h1 - h0, r1 - r0)
        n = max(5, round(math.tau * r / 38))
        for j in range(n):
            q = math.tau * j / n
            o = g * math.cos(q) + UP * math.sin(q)
            v = (d * (h1 - h0) + o * (r1 - r0)) / L
            w.plate(c + d * (h0 + h1) / 2 + o * r, np.cross(np.cross(d, o), v), v, (math.tau * r / n * 0.92, 6, L * 0.95), trim if i == 0 else dome if (j + i) % 6 else W.BLUE)
    for i in range(3):
        w.plate(c + d * (356 + 26 * i), g, d, (5, 5, 24), trim)
    w.plate(c + d * 398 + g * 20, UP, g, (18, 4, 36), wall)


def cone(w, d, k):
    """One scoop too many, and it has started to go."""
    a, b = W.tangent_pair(d)
    c = d * (G0 - 14)
    waffle, ice, sauce = (W.TEAMS[(k + i) % 3] for i in range(3))
    w.part = "cone"
    tall = 300.0
    for i in range(9):                                           # the biscuit, crossed over like netting
        r = 14 + 96 * (i + 0.5) / 9
        n = max(5, round(math.tau * r / 40))
        for j in range(n):
            q = math.tau * (j + 0.5 * (i % 2)) / n
            o = a * math.cos(q) + b * math.sin(q)
            t = np.cross(d, o)
            for z in (1, -1):
                w.plate(c + d * tall * (i + 0.5) / 9 + o * (r + 3 * z), W.unit(o - d * 0.32), W.unit(d + o * 0.32 + t * 0.75 * z), (9, 6, 42), waffle)
    w.part = "ice"
    for m, (h, r, hue) in enumerate(((356, 118, ice), (478, 98, W.BLUE), (580, 72, ice))):
        n = round(4 * math.pi * r * r / 860)
        for q in W.fibonacci(n):
            o = W.unit(a * q[0] + b * q[2] + d * q[1])
            e = math.atan2(q[2], q[0])
            drip = -0.35 - 0.35 * math.sin(5 * e + m)
            if q[1] < -0.72 or (m and q[1] < -0.6):
                continue
            hue2 = sauce if m == 2 and q[1] > 0.12 + 0.35 * math.sin(4 * e) else hue
            w.plate(c + d * h + o * r * (1 + 0.04 * math.sin(6 * e) + (0.03 if q[1] > drip else 0)), o, W.tangent_pair(o)[0], (26, 8, 27), hue2)
    w.part = "stick"
    f = W.unit(d + a * 0.5 + b * 0.2)
    x = W.unit(np.cross(f, b))
    for i in range(5):
        for z in (1, -1):
            w.plate(c + d * 580 + a * 66 + f * (24 + 26 * i) + x * 11 * z, x, f, (20, 7, 25), waffle if i % 2 else sauce)


def hut(w, d, g, k):
    """A shed with a door, a pointed roof and more stripes than it needs."""
    f = np.cross(g, d)
    c = d * (G0 - 6)
    hue, roof = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    w.part = "hut"
    for x in (-1, 0, 1):
        tall = 92 if x else 108
        for z in (1, -1):
            if z == 1 and x == 0:
                w.plate(c + g * 6 + f * 40 + d * 96, f, d, (18, 6, 22), roof)
                w.plate(c + g * 20 + f * 54 + d * 42, W.unit(g + f * 0.4), d, (26, 5, 78), roof)       # the door stands open
                continue
            w.plate(c + g * x * 24 + f * 40 * z + d * tall / 2, f, d, (22, 6, tall), hue if x else W.BLUE)
    for z in (1, -1):
        for y in (-1, 0, 1):
            w.plate(c + g * 37 * z + f * y * 25 + d * 45, g, d, (23, 6, 86), hue if y else W.BLUE)
        for y in (-1, 1):
            w.plate(c + g * 23 * z + f * y * 25 + d * 112, W.unit(d + g * z * 0.75), f, (52, 6, 47), roof)
    w.plate(c + d * 4, d, f, (66, 5, 72), W.BLUE)


def chair(w, d, g, k):
    """A deckchair, and nobody has trapped their fingers in it yet."""
    s = np.cross(d, g)
    c = d * (G0 - 4)
    hue = W.TEAMS[k % 3]
    w.part = "chair"
    for i in range(6):
        t = i / 5
        p = c + g * (34 - 72 * t) + d * (30 - 26 * math.sin(math.pi * t) * 0.6 + 62 * t)
        v = W.unit(-g * 72 + d * (62 - 26 * 0.6 * math.pi * math.cos(math.pi * t)))
        w.plate(p, np.cross(s, v), s, (15, 4, 50), hue if i % 2 else W.BLUE)
    for z in (1, -1):
        w.plate(c + s * 30 * z + d * 38 + g * 2, s, W.unit(g + d * 0.55), (6, 6, 92), W.TEAMS[(k + 1) % 3])
        w.plate(c + s * 36 * z + d * 34 - g * 4, s, W.unit(-g + d * 0.85), (6, 6, 96), W.TEAMS[(k + 1) % 3])


def beach(w, z, k):
    pole = UP * z
    cone(w, pole, k)
    for i in range(11):
        e = math.tau * i / 11
        d = spot(e, z * 0.80)
        g = W.unit(np.cross(d, pole))
        hut(w, d, -g, k + i)
    for i in range(8):
        e = math.tau * (i + 0.5) / 8
        d = spot(e, z * 1.17)
        chair(w, d, W.unit(d - pole * (d @ pole)), k + i)


def gulls(w):
    """Watching the chips."""
    w.part = "gull"
    for i in range(22):
        e = 2.39996 * i
        q = 0.62 * math.sin(1.9 * i)
        d = spot(e, q)
        r = 880 + 210 * math.sin(2.3 * i)
        if abs(q) < 0.17 and r < 860:
            r += 210
        g = W.unit(along(e) * (1 if i % 2 else -1) + UP * 0.4 * math.sin(i))
        g = W.unit(g - d * (g @ d))
        s = np.cross(d, g)
        c = d * r
        w.plate(c, d, g, (15, 14, 48), W.BLUE)
        w.plate(c + g * 30, d, g, (7, 6, 14), W.TEAMS[2])
        lift = 0.55 + 0.3 * math.sin(1.7 * i)
        for z in (1, -1):
            a = W.unit(s * z + d * lift)
            b = W.unit(s * z - d * 0.25 - g * 0.35)
            w.plate(c + a * 29, np.cross(a, g), a, (23, 4, 42), W.TEAMS[1])
            w.plate(c + a * 51 + b * 24, np.cross(b, g), b, (15, 4, 42), W.TEAMS[1])


def sea(w):
    for i, d in enumerate(W.fibonacci(2200) @ H.T):
        q = math.asin(max(-1, min(1, d @ UP)))
        e = math.atan2(d @ H[:, 2], d @ H[:, 0])
        t = np.cross(UP, d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else H[:, 0]
        n = np.cross(d, t)
        edge = 0.66 + 0.035 * math.sin(7 * e)
        if abs(q) > edge:
            w.part = "sand"
            w.plate(d * (G0 - 14), d, t, (26, 5, 29), W.TEAMS[2] if abs(q) - edge < 0.055 or i % 9 == 0 else W.BLUE)
            if i % 13 == 0 and 0.95 < abs(q) < 1.08:
                w.sow(d * (G0 - 6), d, (W.BED, W.LEDGE)[(i // 13) % 2])
            continue
        wave = 59 * q + 0.7 * math.sin(4 * e)
        c = math.sin(wave)
        w.part = "sea"
        w.plate(d * (G0 - 16 + 9 * c), W.unit(d - n * 0.34 * math.cos(wave)), t, (26, 5, 30), W.TEAMS[1] if c > 0.76 else W.BLUE)
        if i % 47 == 0 and abs(q) > 0.3:
            w.sow(d * (G0 - 4), d, (W.WATER, W.CLIMB)[(i // 47) % 2])


def build(w):
    for k, e in enumerate(DOMES):
        pavilion(w, e, k)
    pier(w)
    beach(w, 1, 0)
    beach(w, -1, 1)
    gulls(w)
    sea(w)
    land.first(w, "bulb", "gull", "stick", "hall", "dome", "lamp", "chair", "hut", "ice", "cone", "rail", "leg", "deck", "sand", "sea")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "boards": look(spot(0.02, 0.0) * (DECK + 70), spot(0.6, 0.0) * (DECK + 90), 92),
    "side": look(spot(0.55, 0.52) * (DECK + 230), spot(DOMES[0], 0.0) * (DECK + 90), 84),
    "under": look(spot(1.1, 0.0) * (G0 + 70), spot(1.6, 0.0) * (G0 + 100), 96),
    "beach": look(spot(0.7, 0.72) * (G0 + 330), UP * (G0 + 240), 86),
    "huts": look(spot(2.2, 1.12) * (G0 + 100), spot(2.55, 0.80) * (G0 + 50), 88),
}
PARTS = {"nucleus": "Parasols", "membrane": "Matsatthebottom", "cytoplasm": ("Gull", "streams"), "sky": "Lighthouses"}
FLORA = [
    {"species": "AirPlant", "element": "Space", "count": 3, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Allium", "element": "Charge", "count": 3, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 5), ("Ray", "Mass", 4), ("Spoonbill", "Space", 4), ("Firefly", "Charge", 5))]
HIVES = []
