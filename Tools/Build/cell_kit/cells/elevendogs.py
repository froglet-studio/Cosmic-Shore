"""Rings round the sun, made by ice that is falling flat, and a team of dogs underneath.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "elevendogs"
SEED = 3232
NAME = "Three Suns and Eleven Dogs"
DESCRIPTION = "It is forty below and the air is full of tiny plates of ice, each with six sides, and they are all falling flat, the way a leaf does. The sun goes through them and comes out bent, always by twenty two degrees, never by less. So there is a ring round the sun, and another ring round that one, and a line through it that goes right round the whole sky, and a smile over the top the wrong way up. And there are two more suns, one on each side, and those are called dogs. The other dogs are down here. There are eleven of them, and they have seen it, and what they would like to know is why we have stopped. Fly up to the real one along the line, and count the suns again when you get there."
ORIGIN = {
    "maker": "one low sun and some very small flat ice",
    "today": "five rings and two false suns, all of them where the angles say",
    "needs": "nothing in the air to move the ice",
}
G0 = 456.0
DOME = 1058.0
H = W.frame([0.26, 0.94, 0.22], [0.92, -0.18, -0.34])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

O = Y * (G0 + 60)                 # where the one who has stopped is standing
LOW = math.radians(27)            # how high the sun is


def sky(az, el):
    """The place on the sky that is seen from the sledge at so far round and so far up."""
    v = (X * math.cos(az) + Z * math.sin(az)) * math.cos(el) + Y * math.sin(el)
    b = O @ v
    return O + v * (-b + math.sqrt(b * b - O @ O + DOME * DOME))


SUN = X * math.cos(LOW) + Y * math.sin(LOW)
SX = Z
SY = np.cross(SX, SUN)
SY = SY if SY @ Y > 0 else -SY


def round_sun(angle, q):
    v = SUN * math.cos(angle) + (SX * math.cos(q) + SY * math.sin(q)) * math.sin(angle)
    el = math.asin(max(-1, min(1, v @ Y)))
    return sky(math.atan2(v @ Z, v @ X), el), el


def strip(w, P, wide, hue, keep=None):
    """A line of light through these points, and the ones that are under the ground left out."""
    P = np.array(P)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = max(2, round(d[-1] / 46))
    e = np.linspace(0, d[-1], n + 1)
    Q = np.stack([np.interp(e, d, P[:, i]) for i in range(3)], 1)
    for i in range(n):
        c, v = (Q[i] + Q[i + 1]) / 2, Q[i + 1] - Q[i]
        if keep is not None and not keep(i, n):
            continue
        w.plate(c, c, v, (wide, 20, np.linalg.norm(v) * 0.97), hue(i, n) if callable(hue) else hue)


def halos(w):
    deg = math.radians
    w.part = "halo"
    for angle, wide, hue in ((21.0, 26, C), (23.6, 24, W.BLUE), (26.0, 24, A), (44.5, 30, C), (47.6, 30, A)):
        q = np.linspace(-0.32 if angle < 30 else 0.02, math.pi + (0.32 if angle < 30 else -0.02), 90)
        strip(w, [round_sun(deg(angle), a)[0] for a in q], wide, hue)
    w.part = "circle"                                             # the line that goes right round
    strip(w, [sky(a, LOW) for a in np.linspace(deg(29), math.tau - deg(29), 200)], 40, lambda i, n: B if i % 6 else W.BLUE)
    w.part = "smile"                                              # the two arcs that curl the other way
    for g, hue in enumerate((A, W.BLUE, C)):
        strip(w, [sky(a, deg(77 - 3.4 * g)) for a in np.linspace(-1.15, 1.15, 40)], 26, hue)
    for g, hue in enumerate((C, B)):
        strip(w, [sky(a, LOW + deg(24.6 + 2.8 * g) + 0.62 * a * a) for a in np.linspace(-0.62, 0.62, 40)], 26, hue)


def suns(w):
    w.part = "sun"
    c = sky(0, LOW)
    u = W.unit(c)
    x, y = W.tangent_pair(u)
    for g in range(4):
        n = (1, 8, 14, 20)[g]
        r = 30 * g
        for i in range(n):
            q = math.tau * i / n
            o, t = x * math.cos(q) + y * math.sin(q), y * math.cos(q) - x * math.sin(q)
            w.plate(c + o * r - u * 16, u, t, (28, 12, 30 if g == 0 else math.tau * r / n * 0.95), C if g < 3 else B)
    up = W.unit(Y - u * (Y @ u))
    for z in (-1, 1):                                             # the pillar
        for g in range(6 if z > 0 else 4):
            w.plate(c + up * z * (118 + 36 * g) - u * 6, u, up, (34 - 4 * g, 9, 33), C if g % 2 == 0 else W.BLUE)
    for z in (-1, 1):                                             # and the two that are not there
        m = sky(z * math.radians(24.6), LOW)
        e = W.unit(m)
        s = W.unit(sky(z * math.radians(25.6), LOW) - m)
        t = np.cross(e, s)
        for g in range(3):
            n = (1, 7, 12)[g]
            for i in range(n):
                q = math.tau * i / n
                o, v = s * math.cos(q) + t * math.sin(q), t * math.cos(q) - s * math.sin(q)
                w.plate(m + o * 24 * g - e * 20, e, v, (22, 11, 24 if g == 0 else math.tau * 24 * g / n * 0.95), B if g == 2 else C)
        for g in range(4):
            w.plate(m + s * (76 + 36 * g) - e * 14, e, s, (32 - 6 * g, 9, 33), B if g % 2 else W.BLUE)


def ice(w):
    """Some of it, near enough to see: six sides, and lying flat on the air."""
    w.part = "ice"
    k = 0
    for i, d in enumerate(np.asarray(W.fibonacci(150), float)):
        if d @ Y < -0.25:
            continue
        r = 640 + 330 * ((i * 0.618) % 1)
        c = d * r
        if abs((c - O) @ np.cross(SUN, Y)) < 60 and (c - O) @ SUN > 0:
            continue
        a, b = W.tangent_pair(d)
        for j in range(6):
            q = math.tau * j / 6
            o, t = a * math.cos(q) + b * math.sin(q), b * math.cos(q) - a * math.sin(q)
            w.plate(c + o * 19, d, t, (12, 6, 21), W.BLUE if k % 3 else A)
        k += 1


def dog(w, u, f, k):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    c = u * (G0 + 13)
    P = lambda x, y, z: c + s * x + f * y + u * z
    hue = (B, C, B)[k % 3]
    w.part = "dog"
    w.plate(P(0, 0, 34), u, f, (22, 21, 52), hue)
    w.plate(P(0, 25, 42), f, u, (23, 13, 27), W.BLUE if hue != W.BLUE else B)
    look_ = 0.0 if k % 4 else 0.7
    h = W.unit(f + s * look_)
    x = np.cross(u, h)
    w.plate(P(0, 36, 62), h, u, (19, 19, 19), hue)
    w.plate(P(0, 36, 58) + h * 16, u, h, (9, 9, 15), W.BLUE)
    for z in (-1, 1):
        w.plate(P(0, 34, 76) + x * z * 7, h, u, (7, 5, 14), hue)
        w.plate(P(z * 8, 18, 13), f, u, (7, 7, 27), hue)
        w.plate(P(z * 8, -19, 13), f, u, (7, 7, 27), hue)
    for g in range(4):                                            # tail, curled over the back
        q = 0.75 * g
        w.plate(P(0, -28 - 9 * math.cos(q - 0.6) + 9, 46 + 13 * g * 0.8), s, -f * math.cos(q) + u, (9, 9, 15), W.BLUE if g == 3 else hue)


def team(w):
    """Along the top of the world, toward the sun: one in front, then five pairs, then the sledge."""
    def at(y, x=0.0):
        a, b = y / G0, x / G0
        return W.unit(Y * math.cos(a) * math.cos(b) + X * math.sin(a) * math.cos(b) + Z * math.sin(b))
    k = 0
    for row in range(6):
        y = 470 - 78 * row
        for x in ((0,) if row == 0 else (-27, 27)):
            dog(w, at(y, x), at(y + 30, x) - at(y, x), k)
            k += 1
        w.part = "trace"
        u = at(y - 50)
        w.plate(u * (G0 + 40), u, at(y) - u, (5, 5, 76), C)
    c = at(-30)
    f = W.unit(at(0) - at(-60))
    s = np.cross(c, f)
    P = lambda x, y, z: c * (G0 + 10) + s * x + f * y + c * z
    w.part = "sledge"
    for z in (-1, 1):
        for g in range(5):
            w.plate(P(z * 25, -56 + 30 * g, 3 + (g == 4) * 9), c - f * (g == 4) * 0.6, f, (8, 6, 29), C)
        for g in range(3):
            w.plate(P(z * 25, -42 + 42 * g, 16), s, c, (6, 6, 24), W.BLUE)
        w.plate(P(z * 22, -66, 50), s, c, (6, 6, 76), C)
    for g in range(5):
        w.plate(P(0, -44 + 25 * g, 29), c, s, (22, 6, 58), W.BLUE)
    for g, (x, y, hue) in enumerate(((-12, 40, B), (13, 38, A), (0, 6, C), (-10, 38, C))):
        w.plate(P(x, y, 45 + 24 * (g == 3)), c, f, (25, 24, 34), hue)
    w.plate(P(0, -66, 90), f, s, (6, 6, 52), C)
    w.part = "people"
    person(w, P(0, -88, -4), c, f, B, C, (2.7, 0.9), 1.25)
    e = at(-90, 105)
    person(w, e * (G0 + 5), e, f - s * 0.3, A, B, (2.3, 0.3), 1.25)


def snow(w):
    """Hard snow cut by the wind into long low boats, every one of them facing it."""
    k = 0
    for i, d in enumerate(np.asarray(W.fibonacci(120), float)):
        x, y = math.atan2(d @ X, d @ Y) * G0, math.asin(d @ Z) * G0
        if abs(y) < 165 and -260 < x < 640 or abs(d @ Z) > 0.94 or (abs(y - 105) < 70 and abs(x + 90) < 70):
            continue
        f = W.unit(np.cross(d, Z) * (1 if np.cross(Y, Z) @ X > 0 else -1) + Z * 0.25)
        f = W.unit(f - d * (f @ d))
        s = np.cross(d, f)
        L = 1.5 + 0.9 * ((i * 0.618) % 1)
        w.part = "snow"
        for g in range(5):
            t = -46 + 23 * g
            h = (24, 30, 23, 14, 7)[g] * L
            b = (12, 24, 23, 17, 9)[g] * L
            for z in (-1, 1):
                w.plate(d * (G0 + h * 0.5) - f * t * L + s * z * b * 0.5, s * z * h + d * b, f, (math.hypot(h, b) * 0.98, 7, 22 * L), ((A, B, W.BLUE)[k % 3] if z > 0 else W.BLUE))
        k += 1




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
    ball(w, 34, 12, lambda lat, q: (W.BLUE, 0))




def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def build(w):
    team(w)
    suns(w)
    halos(w)
    snow(w)
    ice(w)
    core(w)
    air.fill(w, "sledge", "trail", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="sheep")
    land.first(w, "people", "sledge", "dog", "trace", "sun", "halo", "smile", "circle", "snow", "ice", "core")
    beds(w, G0 - 4)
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
    "whole": look(Y * 640 - X * 430, sky(0, math.radians(34)), 112, Y),
    "sledge": look(Y * 620 - X * 250 + Z * 60, Y * 560 + X * 300, 96, Y),
    "dogs": look(Y * 480 + X * 520 + Z * 210, Y * 490 + X * 120, 88, Y),
    "sun": look(sky(0.62, 0.35) * 0.86, sky(0.0, 0.42), 104, Y),
    "above": look(Y * 1100 - X * 260, Y * 440 + X * 200, 104, X),
    "far": look(-Y * 380 - X * 880 + Z * 300, Y * 60 + X * 120, 104, Y),
}
PARTS = {"nucleus": "Cattle", "membrane": "Sleddogs", "cytoplasm": ("Supper", "layers"), "sky": "Snowfirs"}
FLORA = [
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Vinegaroon", "Space", 4), ("Monitor", "Charge", 4), ("Litocranius", "Mass", 4), ("Oryx", "Time", 2), ("Orycteropus", "Charge", 4))]
HIVES = []
