"""They were only ever here for the one thing, and then there was none left.

Nobody locked up. There is a coat on a peg and a hand of cards face down. The wind goes through every day about noon, tries all the doors, and carries on.
"""
import math

import numpy as np

import land
import world as W

KEY = "ghosttown"
SEED = 1459
NAME = "Nobody Since Thursday"
DESCRIPTION = "One dusty street runs right round the world with wooden shops down both sides, and there is nobody in any of them. Go in at one swinging door and out through the missing roof. Tumbleweeds are bouncing down the middle, wind pumps and water towers stand behind, and the biggest cactus is taller than the hotel."
ORIGIN = {
    "maker": "a builder that moved on when the seam ran out",
    "today": "towns here are lived in and tall (Two Cities)",
    "needs": "thin board walls to go behind, and one road to follow",
}
H = W.frame([0.46, 0.66, 0.60], [0.9, -0.1, -0.45])
G0 = 456.0
UP = H[:, 1]


def spot(e, q):
    """A place on the ground: how far round the street, how far off it."""
    return UP * math.sin(q) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(q)


def frame_at(e, q):
    d = spot(e, q)
    g = W.unit(np.cross(d, UP)) * -1                             # along the street
    return d, g, np.cross(d, g)


def board(w, a, b, n, wide, thick, team):
    L = np.linalg.norm(b - a)
    m = max(1, round(L / 40))
    for i in range(m):
        w.plate(a + (b - a) * (i + 0.5) / m, n, (b - a) / L, (wide, thick, L / m * 0.95), team)


# how wide, how deep, how tall the walls, how much taller the front, what shape the front is
SHOPS = ((150, 120, 120, 70, 0), (118, 110, 92, 58, 1), (176, 130, 158, 62, 2), (110, 104, 86, 64, 0), (134, 120, 112, 80, 1), (160, 124, 132, 58, 2), (112, 108, 96, 74, 0))


def shop(w, e, side, k):
    wide, deep, tall, extra, kind = SHOPS[k % 7]
    d, g, s = frame_at(e, side * 0.205)
    out = s * (1 if s @ UP * side > 0 else -1)                   # away from the street
    c = d * (G0 - 6)
    at = lambda x, y, h: c + g * x + out * y + d * h
    wall, trim, roof = (W.TEAMS[(k + i) % 3] for i in range(3))
    w.part = "front"                                             # tall boards standing up, higher than the shop, with a door and windows left out
    n = round(wide / 17)
    for i in range(n):
        x = -wide / 2 + wide * (i + 0.5) / n
        f = abs(2 * x / wide)
        top = tall + extra * ((1.0 if f < 0.62 else 0.42), 1.0 - 0.75 * f, math.sqrt(max(0, 1 - 0.8 * f * f)))[kind]
        door, window = abs(x) < 20, 0.38 < f < 0.80
        for lo, hi in (((72, top),) if door else ((8, 34), (74, top)) if window else ((8, top),)):
            m = max(1, round((hi - lo) / 46))
            for j in range(m):
                w.plate(at(x, 0, lo + (hi - lo) * (j + 0.5) / m), out, d, (wide / n * 0.90, 6, (hi - lo) / m * 0.96), wall)
    w.part = "trim"
    board(w, at(-wide / 2 * 0.98, -9, tall - 6), at(wide / 2 * 0.98, -9, tall - 6), out, 9, 6, trim)
    for z in (1, -1):
        w.plate(at(z * 13, -14 * (1 + (k + z) % 2), 44), W.unit(out + g * 0.7 * z), d, (20, 4, 36), trim)      # half doors, standing open
    board(w, at(-wide * 0.30, -12, tall + extra * 0.36), at(wide * 0.30, -12, tall + extra * 0.36), out, 30, 6, trim)
    for i in range(5):                                           # some letters, and one of them has slipped
        x = wide * (-0.23 + 0.115 * i)
        drop = 16 if i == (k % 5) else 0
        w.plate(at(x, -19, tall + extra * 0.36 - drop), out, W.unit(d + g * (0.5 if drop else 0)), (5, 4, 19), W.BLUE)
        w.plate(at(x + 6, -19, tall + extra * 0.36 - drop + (5 if i % 2 else -5)), out, g, (5, 4, 7), W.BLUE)
    w.part = "porch"
    for i in range(round(wide / 24)):
        x = -wide / 2 + 12 + 24 * i
        w.plate(at(x, -32, 6), d, out, (21, 6, 46), W.BLUE)
        if i % 4 != 1 or k % 2:
            w.plate(at(x, -34, tall * 0.72 + 5), W.unit(d - out * 0.28), out, (21, 5, 50), roof)
    for z in (-1, 0, 1):
        board(w, at(z * wide * 0.44, -54, 10), at(z * wide * 0.44, -54, tall * 0.62), out, 8, 8, trim)
    w.part = "wall"
    for z in (1, -1):
        for j in range(round(tall / 21)):
            if (j * 5 + k + z) % 7 == 0:
                continue                                         # boards that have gone
            for i in range(2):
                w.plate(at(z * wide / 2, 8 + (deep - 8) * (i + 0.5) / 2, 16 + 21 * j), g, out, (18, 5, (deep - 8) / 2 * 0.95), wall if j % 3 else W.BLUE)
    for j in range(round(tall / 21)):
        for i in range(3):
            if (i + j * 2 + k) % 5 == 0:
                continue
            w.plate(at(wide * (i - 1) / 3, deep, 16 + 21 * j), out, g, (18, 5, wide / 3 * 0.95), W.BLUE)
    w.part = "roof"
    for i in range(round(wide / 26)):
        if (i * 3 + k) % 4 == 0:
            for y in (0.2, 0.8):                                 # only the rafters are left here
                w.plate(at(-wide / 2 + 13 + 26 * i, 8 + (deep - 8) * y, tall + 4), d, out, (6, 6, 38), W.BLUE)
            continue
        for j in range(2):
            w.plate(at(-wide / 2 + 13 + 26 * i, 8 + (deep - 8) * (j + 0.5) / 2, tall + 4), d, out, (23, 5, (deep - 8) / 2 * 0.95), roof)
    w.part = "inside"                                            # a long counter and some bottles
    board(w, at(-wide * 0.3, deep * 0.66, 34), at(wide * 0.3, deep * 0.66, 34), d, 20, 7, trim)
    for i in range(4):
        w.plate(at(wide * (-0.24 + 0.16 * i), deep * 0.66, 50), g, d, (7, 7, 20), roof)


SHOPS_AT = [(math.tau * (i + 0.5 * (z < 0)) / 11 + 0.02 * (i % 3), z, 2 * i + (z > 0)) for i in range(11) for z in (1, -1)]


def town(w):
    for e, z, k in SHOPS_AT:
        if (k * 5) % 11 != 3:
            shop(w, e, z, k)


def tower(w, d, k):
    """A water tower: legs, braces, a barrel with hoops, a hat, and a spout."""
    a, b = W.tangent_pair(d)
    c = d * (G0 - 6)
    team = [W.TEAMS[(k + i) % 3] for i in range(3)]
    legs, tall = 6, 250
    P = lambda i, h: c + (a * math.cos(math.tau * i / legs) + b * math.sin(math.tau * i / legs)) * (92 - 0.13 * h) + d * h
    w.part = "tower"
    for i in range(legs):
        for h in range(0, tall, 50):
            p, q = P(i, h), P(i, h + 50)
            w.plate((p + q) / 2, W.unit(p - c - d * h), W.unit(q - p), (13, 13, 48), W.BLUE)
            p, q = P(i, h + 5), P(i + 1, h + 47)
            if (h // 50 + i) % 2:
                p, q = P(i + 1, h + 5), P(i, h + 47)
            board(w, p + (q - p) * 0.12, p + (q - p) * 0.88, W.unit((p + q) / 2 - c - d * h), 7, 5, team[1])
    w.part = "barrel"
    n = 22
    for j in range(4):
        for i in range(n):
            e = math.tau * i / n
            o = a * math.cos(e) + b * math.sin(e)
            r = 88 + 5 * math.sin(math.pi * (j + 0.5) / 4)
            w.plate(c + o * r + d * (tall + 22 + 42 * j), o, d, (math.tau * r / n * 0.92, 6, 40), team[0])
            if j in (0, 2):
                w.plate(c + o * (r + 9) + d * (tall + 28 + 42 * j), o, np.cross(d, o), (9, 4, math.tau * (r + 9) / n * 0.95), team[1])
    for i in range(16):
        e = math.tau * i / 16
        o = a * math.cos(e) + b * math.sin(e)
        g = W.unit(o - d * 0.55)
        for r, wd in ((30, 11), (72, 26)):
            w.plate(c + d * (tall + 238 - 0.55 * r) + o * r, W.unit(d + o * 0.55), g, (wd, 6, 45), team[2])
    for i in range(6):
        w.plate(c + a * (108 + 10 * i) + d * (tall - 10 - 15 * i), b, W.unit(a - d * 1.2), (15, 15, 17), team[2])


def pump(w, d, k):
    """The kind with a lot of blades: it still turns, and it is still pumping."""
    a, b = W.tangent_pair(d)
    t = 1.0 + 2.1 * k
    f = a * math.cos(t) + b * math.sin(t)
    s = np.cross(d, f)
    c = d * (G0 - 6)
    team = [W.TEAMS[(k + i) % 3] for i in range(3)]
    tall = 370
    P = lambda i, h: c + (f * (1 if i in (0, 3) else -1) + s * (1 if i < 2 else -1)) * (52 * (1 - h / tall) + 6) + d * h
    w.part = "tower"
    for i in range(4):
        for h in np.arange(0, tall - 1, tall / 8):
            p, q = P(i, h), P(i, h + tall / 8)
            w.plate((p + q) / 2, f, W.unit(q - p), (8, 8, 43), W.BLUE)
            if h < tall * 0.8:
                p, q = P(i, h), P((i + 1) % 4, h)
                board(w, p + (q - p) * 0.1, p + (q - p) * 0.9, d, 6, 6, team[1])
    hub = c + d * (tall + 14) + f * 30
    w.part = "sail"
    for i in range(18):
        e = math.tau * i / 18 + 0.1
        o = d * math.cos(e) + s * math.sin(e)
        q = np.cross(f, o)
        for r, wd in ((50, 13), (90, 24)):
            w.plate(hub + o * r, W.unit(f + q * 0.55), o, (wd, 4, 38), team[0] if i % 3 else team[2])
        w.plate(hub + o * 26, f, o, (5, 5, 14), W.BLUE)
        w.plate(hub + o * 112 - f * 9, o, q, (7, 4, math.tau * 112 / 18 * 0.93), team[1])
    for i in range(4):
        w.plate(hub - f * (34 + 27 * i), s, f, (7 if i < 2 else 44 + 16 * (i - 2), 5, 25), W.BLUE if i < 2 else team[2])


def cactus(w, d, k, tall):
    """Pleated columns with arms that go out and then up."""
    a, b = W.tangent_pair(d)
    c = d * (G0 - 8)
    hue, rib = W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]

    def limb(P, r):
        P = W.resample(np.array(P), 27)
        x = None
        n = 10
        for i in range(len(P) - 1):
            g = W.unit(P[i + 1] - P[i])
            x = W.tangent_pair(g)[0] if x is None else W.unit(x - g * (x @ g))
            y = np.cross(g, x)
            left = len(P) - 2 - i
            rr = r * (0.62 if left == 0 else 0.88 if left == 1 else 1)
            for z in range(n):
                e = math.tau * z / n
                o = x * math.cos(e) + y * math.sin(e)
                w.part = "cactus"
                w.plate((P[i] + P[i + 1]) / 2 + o * rr * (1.0 if z % 2 else 0.80), o, g, (math.tau * rr / n * 0.86, 7, 25.5), hue if z % 2 else W.BLUE)
        g = W.unit(P[-1] - P[-2])
        w.part = "flower"
        for z in range(7):
            e = math.tau * z / 7
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(P[-1] + g * 10 + o * 15, W.unit(o - g * 0.4), W.unit(g + o * 0.7), (12, 4, 25), rib)
    limb([c + d * h for h in np.linspace(0, tall, 20)], 34)
    for j in range(3 + k % 2):
        e = 0.8 + math.tau * j / (3 + k % 2) + k
        o = a * math.cos(e) + b * math.sin(e)
        h0, reach, rise = tall * (0.30 + 0.11 * j), 92 + 9 * j, tall * (0.42 - 0.06 * j)
        P = [c + d * h0 + o * x for x in np.linspace(40, reach - 40, 4)]
        P += [c + d * (h0 + 40 - 40 * math.cos(q)) + o * (reach - 40 + 40 * math.sin(q)) for q in np.linspace(0.15, math.pi / 2, 7)]
        P += [c + d * (h0 + 40 + x) + o * reach for x in np.linspace(12, rise, 8)]
        limb(P, 21)


def weeds(w):
    """Tumbleweeds, each one drawn at every bounce it is having."""
    rng = np.random.default_rng(SEED)
    w.part = "weed"
    for i in range(15):
        t = i / 15
        e = math.tau * t + 0.12
        hop = abs(math.sin(math.pi * (t * 7.5)))
        d = spot(e, 0.05 * math.sin(5 * e))
        r = 40 + 7 * (i % 3)
        c = d * (G0 + r + 4 + 330 * hop * (0.55 + 0.45 * math.sin(2 * e) ** 2))
        for j in range(9):
            z = W.unit(rng.normal(size=3))
            x, y = W.tangent_pair(z)
            off = rng.uniform(-0.55, 0.55)
            rr = r * math.sqrt(1 - off * off) * (1 - 0.028 * j)
            n = max(7, int(math.tau * rr / 23))
            for q in range(n - 2):                               # hoops that do not quite close
                f = math.tau * q / n + j
                o = x * math.cos(f) + y * math.sin(f)
                w.plate(c + z * off * r + o * rr, o, np.cross(z, o), (6, 5, math.tau * rr / n * 0.94), W.TEAMS[(i + (j % 3 == 0)) % 3])


BACK = [(e, z) for z in (1, -1) for e in (0.35, 1.6, 2.86, 4.11, 5.37)]


def ground(w):
    """The street, rutted by wheels, and beyond it the desert floor with its cracks."""
    seeds = W.fibonacci(210) @ H.T
    for i, d in enumerate(W.fibonacci(2250) @ H.T):
        q = math.asin(max(-1, min(1, d @ UP))) * G0
        t = np.cross(UP, d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else H[:, 0]
        if abs(q) < 60:
            rut = 19 < abs(q) < 33
            w.part = "street"
            w.plate(d * (G0 - (20 if rut else 14)), d, t, (25, 5, 30), W.TEAMS[2] if rut else W.TEAMS[1] if i % 7 == 0 else W.BLUE)
            continue
        c = np.sort(np.arccos(np.clip(seeds @ d, -1, 1)))[:2] * G0
        w.part = "desert"
        w.plate(d * (G0 - (22 if c[1] - c[0] < 15 else 12)), d, t, (26, 6, 29), W.TEAMS[0] if c[1] - c[0] < 15 else W.BLUE)
        if i % 37 == 0:
            w.sow(d * (G0 - 6), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 37) % 3])


def build(w):
    town(w)
    for k, (e, z) in enumerate(BACK):
        d = spot(e, z * 0.80)
        if k % 3 == 0:
            tower(w, d, k)
        elif k % 3 == 1:
            pump(w, d, k)
        else:
            cactus(w, d, k, 330)
    cactus(w, UP, 0, 520)
    cactus(w, -UP, 1, 430)
    weeds(w)
    ground(w)
    land.first(w, "flower", "weed", "trim", "front", "inside", "sail", "barrel", "cactus", "tower", "porch", "wall", "roof", "street", "desert")


def look(p, t, fov=82):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "street": look(spot(0.3, 0) * (G0 + 95), spot(0.9, 0.02) * (G0 + 60), 90),
    "shops": look(spot(2.2, -0.28) * (G0 + 330), spot(2.5, 0.2) * (G0 + 60), 86),
    "tower": look(spot(0.75, 0.55) * (G0 + 260), spot(0.35, 0.80) * (G0 + 220), 86),
    "pump": look(spot(2.05, 0.55) * (G0 + 330), spot(1.6, 0.80) * (G0 + 300), 82),
    "cactus": look(spot(0.97, 0.80) * (G0 + 430), UP * (G0 + 300), 84),
}
PARTS = {"nucleus": "Haunted", "membrane": "Thelastcleanone", "cytoplasm": ("Drought", "streams"), "sky": "Notafish"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jerboa", "Time", 5), ("Hare", "Space", 4), ("Beetle", "Mass", 5), ("Firefly", "Charge", 5))]
HIVES = []
