"""A star gives away nearly all of itself to nobody.

So put a mirror in the way. Then another. No two on the same road, or they would meet, so every ring of them has its own distance and its own tilt, and from the
outside the star goes on getting dimmer for a thousand years, and somebody a long way off looks up and wonders what it was.
"""
import math

import numpy as np

import land
import world as W

KEY = "dyson"
SEED = 1433
NAME = "Every Last Ray"
DESCRIPTION = "A star is being caged in mirrors. Ring inside ring of them goes round it, every ring on its own road so that no two can ever meet, and round the outside the first plates of a shell are going up. Slip between the rings as they cross, go through a wheel where people live, and see how much light is left."
ORIGIN = {
    "maker": "a colony that eats sunlight and has decided to waste none",
    "today": "a star on its own (Solar Flare), or one ring of truss (The Station)",
    "needs": "many rings that never touch, and a wall with a hole in it",
}
H = W.frame([0.52, 0.58, 0.63], [0.9, -0.3, -0.4])
G0 = 456.0
# distance, tilt axis, mirrors in the ring, half width of a mirror
RINGS = []
for i in range(6):
    r = 604 + 80.0 * i
    z = H @ W.fibonacci(12)[(i * 5) % 6]                        # tilts spread evenly, near ones far apart
    RINGS.append((r, W.unit(z), int(math.tau * r / 122), 50, i))


def mirrors(w):
    for r, z, n, half, i in RINGS:
        a, b = W.tangent_pair(z)
        team = W.TEAMS[i % 3]
        gap = 0.72 if i in (2, 5) else 1.0                             # some rings are not finished
        for j in range(n):
            if j / n > gap:
                continue
            e = math.tau * j / n + 0.7 * i
            d = a * math.cos(e) + b * math.sin(e)
            g = np.cross(z, d)
            c = d * r
            w.part = "mirror"
            for s in (-1, 0, 1):                                 # six sides out of three strips, dished toward the star
                N = W.unit(d - z * s * 0.16)
                w.plate(c + z * s * half * 0.60 + d * (4.0 * s * s), N, g, (half * 0.56, 5, half * (1.92 if s == 0 else 1.32)), team)
            w.part = "strut"
            for s in (1, -1):
                w.plate(c - d * 17 + g * s * half * 0.45, z, W.unit(d + g * s * 0.5), (4, 4, 27), W.BLUE)
            w.plate(c - d * 33, d, g, (12, 8, 22), W.TEAMS[(i + 1) % 3])
        m = int(math.tau * r * gap / 44)
        w.part = "road"                                          # the thread they are strung on
        for j in range(m):
            e = math.tau * gap * (j + 0.5) / m + 0.7 * i
            d = a * math.cos(e) + b * math.sin(e)
            w.plate(d * (r + 13), d, np.cross(z, d), (4, 4, 36), W.BLUE if j % 3 else team)


SITE = W.unit(H @ np.array([0.45, 0.80, -0.40]))


def shell(w):
    """The wall: six-sided plates in a skin of ribs, close together at the top and running out at a ragged edge where the work has got to."""
    a, b = W.tangent_pair(SITE)
    R, step = 1112.0, 96.0
    for q in range(-9, 10):
        for s in range(-9, 10):
            u, v = step * (q + s / 2), step * s * math.sqrt(3) / 2
            t = math.hypot(u, v)
            e = math.atan2(v, u)
            if t > 560 + 120 * math.sin(3 * e + 1) + 70 * math.sin(7 * e):
                continue
            o = a * math.cos(e) + b * math.sin(e)
            d = SITE * math.cos(t / R) + o * math.sin(t / R)
            done = t < 330 + 90 * math.sin(3 * e + 1) and (q * 3 + s * 5) % 7 != 0
            x = W.unit(a - d * (a @ d))
            y = np.cross(d, x)
            k = (q - s) % 3
            w.part = "frame"
            for i in range(6):
                f = math.pi / 3 * i
                n = x * math.cos(f) + y * math.sin(f)
                w.plate(d * R + n * 41, n, np.cross(d, n), (13, 6, 43), W.TEAMS[k])
            if done:
                w.part = "panel"
                for i in (-1, 0, 1):
                    w.plate(d * (R + 2) + y * i * 22, d, x, (20, 5, 70 if i == 0 else 46), W.BLUE if i else W.TEAMS[k])


def people(w):
    """Four wheels that turn so that there is a floor. The houses are all on the inside."""
    for k, u in enumerate(((1, -0.2, 0.3), (-0.8, -0.5, 0.4), (-0.1, -0.7, -0.8), (0.1, 0.1, 1.0))):
        d = W.unit(H @ np.array(u, float))
        c = d * 1078
        z = W.unit(np.cross(d, H[:, 1]) + 0.35 * d)
        a, b = W.tangent_pair(z)
        team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        for i in range(24):
            e = math.tau * i / 24
            o = a * math.cos(e) + b * math.sin(e)
            t = np.cross(z, o)
            p = c + o * 86
            if not 470 < np.linalg.norm(p) < 1168:
                continue
            w.part = "wheel"
            w.plate(p, o, t, (46, 7, 20.5), W.BLUE if i % 2 else team)
            for s in (1, -1):
                w.plate(p - o * 11 + z * s * 27, z, t, (17, 5, 18.5), team)
            if i % 2:
                w.part = "house"
                h = 9 + (i * 5) % 11
                w.plate(p - o * (6 + h / 2) + z * (9 if i % 4 == 1 else -9), z, o, (9, 11, h), other)
        w.part = "wheel"
        for i in range(3):
            o = a * math.cos(math.tau * i / 3) + b * math.sin(math.tau * i / 3)
            for h in (32, 58):
                w.plate(c + o * h, z, o, (8, 8, 24), W.BLUE)
        for i in range(6):
            o = a * math.cos(math.tau * i / 6) + b * math.sin(math.tau * i / 6)
            w.plate(c + o * 14, o, z, (14, 5, 58), other)


def tugs(w):
    """Bringing the next one: a small square ship on each side of a plate, and what it burns."""
    a, b = W.tangent_pair(SITE)
    for i in range(9):
        e = math.tau * i / 9 + 0.2
        o = a * math.cos(e) + b * math.sin(e)
        t = 0.72 + 0.12 * math.sin(2.7 * i)
        d = SITE * math.cos(t) + o * math.sin(t)
        c = d * (1060 - 34 * (i % 3))
        g = W.unit(SITE - d * (SITE @ d))
        s = np.cross(d, g)
        team = W.TEAMS[i % 3]
        w.part = "tug"
        for j in (-1, 0, 1):
            w.plate(c + s * j * 22, d, g, (20, 5, 66 if j == 0 else 44), W.BLUE if j else team)
        for z in (1, -1):
            p = c + s * z * 52
            w.plate(p, d, g, (17, 17, 30), W.TEAMS[(i + 1) % 3])
            w.plate(p + g * 20, d, g, (9, 9, 9), W.BLUE)
            for j in range(3):
                w.plate(p - g * (27 + 21 * j), d, g, (13 - 4 * j, 13 - 4 * j, 18), team)


def star(w):
    """Boiling: bright cells with dark edges, and loops of fire standing up out of it."""
    S = [W.unit(H @ d) for d in W.fibonacci(130)]
    for i, d in enumerate(W.fibonacci(2250) @ H.T):
        c = sorted((-(s @ d), j) for j, s in enumerate(S))[:2]
        near = (math.acos(min(1, -c[1][0])) - math.acos(min(1, -c[0][0]))) * G0
        k = c[0][1]
        edge = near < 15
        t = np.cross(S[k], d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else W.tangent_pair(d)[0]
        w.part = "star"
        w.plate(d * (G0 - (18 if edge else 9)), d, t, (25, 6, 28), W.BLUE if edge else W.TEAMS[2] if k % 5 else W.TEAMS[0])
        if i % 47 == 0:
            w.sow(d * (G0 - 2), d, (W.CLIMB, W.BED, W.LEDGE)[(i // 47) % 3])
    w.part = "fire"
    for i in range(12):
        d = S[(i * 11) % 130]
        a, b = W.tangent_pair(d)
        t = 1.1 * i
        x = a * math.cos(t) + b * math.sin(t)
        for j, (wide, high) in enumerate(((62, 66), (40, 44))):
            pts = [d * (G0 - 4 + high * math.sin(f)) + x * wide * math.cos(f) + np.cross(d, x) * (9 * j - 4) for f in np.linspace(0, math.pi, 30)]
            w.rod(W.resample(np.array(pts), 21), 13 - 3 * j, 6, 21, W.TEAMS[2] if j else W.TEAMS[(i + 1) % 3], normal=np.cross(d, x), fill=0.92)


def build(w):
    mirrors(w)
    people(w)
    tugs(w)
    shell(w)
    star(w)
    land.first(w, "mirror", "tug", "house", "wheel", "fire", "strut", "frame", "panel", "road", "star")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


_a, _b = W.tangent_pair(SITE)
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "rings": look(H @ np.array([700, 300, 520]), H @ np.array([-100, 500, 200]), 88),
    "shell": look(SITE * 640 + _a * 420, SITE * 1080 + _a * 60, 92, _b),
    "wheel": look(W.unit(H @ np.array([1, -0.2, 0.3])) * 860 + H[:, 1] * 160, W.unit(H @ np.array([1, -0.2, 0.3])) * 1070, 80),
    "along": look(W.unit(W.tangent_pair(RINGS[5][1])[0]) * (RINGS[5][0] + 34), W.tangent_pair(RINGS[5][1])[1] * RINGS[5][0], 92),
    "star": look(H @ np.array([-420, 520, -260]), H @ np.array([80, 380, 180]), 90),
}
PARTS = {"nucleus": "Rockets", "membrane": "Observatory", "cytoplasm": ("Splinter", "streams"), "sky": "Giantrise"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ray", "Space", 5), ("Firefly", "Charge", 7), ("Silkmoth", "Time", 4), ("Beetle", "Mass", 4))]
HIVES = []
