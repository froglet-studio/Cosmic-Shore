"""A black hole at dinner: a star is being drawn out into a thread, and the thread winds down into a disc that shines before it goes dark.

The core is the hole, and nothing marks it but the lines that turn with it. Light from the far side of the disc is bent up and over, so the disc
is seen twice, once lying flat and once as a halo standing up behind. What the hole cannot swallow leaves by the poles in two tight jets.
"""
import math

import numpy as np

import land
import world as W

KEY = "blackhole"
SEED = 829
NAME = "Event Horizon"
DESCRIPTION = "A black hole pulls a star into a thread and winds it down into a disc of fire. Skim the disc with the flow, rise through the halo of bent light, and ride a jet out from the pole."
ORIGIN = {
    "maker": "a feeder so heavy that its meal goes round it many times before it goes in",
    "today": "whatever is eaten here is gone in one bite (ECOSYSTEM 41.3)",
    "needs": "a meal that takes time, and shows",
}
H = W.frame([0.32, 0.50, 0.80], [0.9, -0.3, -0.2])
X, Y, Z = H[:, 0], H[:, 1], H[:, 2]
RUFF = land.noise(11, 3.0)


def spin(e):
    return X * math.cos(e) + Y * math.sin(e), -X * math.sin(e) + Y * math.cos(e)


def hue(r):
    """Hottest within."""
    return W.TEAMS[0] if r < 700 else W.TEAMS[1] if r < 890 else W.TEAMS[2]


def disc(w):
    """Rings of streaks, torn into two trailing arms further out."""
    w.part = "disc"
    r = 566.0
    k = 0
    while r < 1120:
        far = (r - 566) / 554
        wide = 21 + 9 * far
        n = round(math.tau * r / (50 + 12 * far))
        for i in range(n):
            e = math.tau * (i + 0.37 * k) / n
            arm = math.cos(2 * e + 7.5 * math.log(r / 566) * 1.3)
            if arm < -1.05 + 1.35 * far + 0.25 * math.sin(3.1 * i + 1.7 * k):
                continue
            o, t = spin(e)
            z = 15 * far * math.sin(2 * e + 0.02 * r)
            # an eddy: some streaks ride a little above the rest
            up = 13 if (5 * i + 3 * k) % 11 == 0 else 0
            w.plate(o * r + Z * (z + up), W.unit(Z + o * 0.06 * math.sin(k)), t, (wide * 0.80, 6 + 3 * (1 - far), math.tau * r / n * (0.95 - 0.12 * far)), W.BLUE if (i // 3 + k) % 5 == 0 else hue(r))
        k += 1
        r += wide * 1.13


def halo(w):
    """The far side of the disc, bent up over the top and down under the bottom: a ring that stands across it."""
    w.part = "halo"
    face = W.unit(X * 0.9 + Y * 0.35)                            # the side it is looked at from
    a = W.unit(np.cross(Z, face))
    for j, (r, wide) in enumerate(((506, 9), (532, 17), (560, 20), (590, 22), (622, 22))):
        n = round(math.tau * r / 44)
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = a * math.cos(e) + Z * math.sin(e)
            if abs(math.sin(e)) * r < 44:
                continue                                         # the disc goes through here
            if j > 2 and math.sin(e) < 0 and i % 2:
                continue                                         # the image underneath is thinner
            back = -face * (26 * j * abs(math.sin(e)))
            w.plate(o * r + back, face, np.cross(face, o), (wide, 6, math.tau * r / n * 0.92), W.TEAMS[0] if j in (0, 1) else W.TEAMS[1] if j < 4 else W.BLUE)


def horizon(w):
    """The hole itself: field lines dragged round by its turning, close together at the middle."""
    w.part = "horizon"
    m = 22
    for i in range(m):
        prev = None
        for lat in np.linspace(-1.36, 1.36, 34):
            e = math.tau * i / m + 1.5 * math.cos(lat) ** 2
            o, _t = spin(e)
            p = (o * math.cos(lat) + Z * math.sin(lat)) * 452
            if prev is not None:
                c = (p + prev) / 2
                w.plate(c, c, p - prev, (17 if i % 2 else 9, 6, np.linalg.norm(p - prev) * 0.93), W.BLUE if i % 11 else W.TEAMS[2])
            prev = p
        if i % 2 == 0:
            for lat, kind in ((0.75, W.BED), (-0.75, W.CLIMB), (1.1, W.LEDGE)):
                e = math.tau * (i + 0.5) / m + 1.5 * math.cos(lat) ** 2
                o, _t = spin(e)
                d = o * math.cos(lat) + Z * math.sin(lat)
                w.sow(d * 458, d, kind)


def jets(w):
    for s in (-1, 1):
        for j in range(5):
            pts = []
            for q in np.linspace(0, 1, 60):
                h = 486 + 640 * q
                r = 24 + 20 * math.sin(math.pi * min(1, q * 2.2)) + 74 * q ** 2
                o, _t = spin(math.tau * j / 5 + s * 5.0 * q)
                pts.append(Z * s * h + o * r)
            w.part = "jet"
            w.rod(np.array(pts), 15, 7, 38, W.TEAMS[(j % 2) * 2], normal=lambda c: c - Z * (c @ Z), fill=0.9)
        for k in range(7):                                       # knots that travel up it
            h = 560 + 84 * k
            q = (h - 486) / 640
            r = 24 + 20 * math.sin(math.pi * min(1, q * 2.2)) + 74 * q ** 2 + 27
            n = max(8, round(math.tau * r / 34))
            w.part = "knot"
            for i in range(n):
                o, t = spin(math.tau * i / n)
                w.plate(Z * s * h + o * r, o, t, (13, 6, math.tau * r / n * 0.88), W.TEAMS[1] if k % 2 else W.BLUE)
        w.sow(Z * s * 1040, Z * s, W.BASKET)


def star(w):
    """The star, pulled to an egg, with its skin coming off in bands, and the thread it is becoming."""
    e0 = 2.0
    o0, t0 = spin(e0)
    c = o0 * 905 + Z * 215
    pull = W.unit(-c + t0 * 420)
    a, b = W.tangent_pair(pull)
    w.part = "star"
    rows = 13
    for j in range(rows):
        q = (j + 0.5) / rows
        th = math.pi * q
        r = 118 * math.sin(th) * (1 - 0.30 * (1 - math.cos(th)) / 2)
        h = -118 * math.cos(th) * (1.42 if q > 0.5 else 1.0)
        n = max(5, round(math.tau * r / 31))
        slope = W.unit(np.array([118 * math.cos(th), 118 * math.sin(th) * 1.2]))
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n
            o = a * math.cos(f) + b * math.sin(f)
            if (i * 5 + j * 3) % 13 == 0 or r < 14:
                continue
            nrm = W.unit(o * slope[1] - pull * slope[0])
            w.plate(c + pull * h + o * r, nrm, np.cross(pull, o), (27, 7, math.tau * r / n * 0.88), W.TEAMS[2] if j % 4 else W.TEAMS[1])
    for g in range(6):                                           # the thread: strands that leave the tip together and spread round the disc
        pts = []
        for q in np.linspace(0, 1, 150):
            e = e0 + 0.10 + 5.0 * q
            r = (905 - 40) * (1 - q) ** 0.8 + 640 * (1 - (1 - q) ** 0.8) + 9 * g * math.sin(3 * q)
            z = 190 * (1 - q) ** 1.6 + 30 + (7 + 20 * math.sin(math.pi * q)) * math.sin(math.tau * g / 6 + 8 * q)
            o, _t = spin(e)
            side = (9 + 26 * math.sin(math.pi * min(1, q * 1.3))) * math.cos(math.tau * g / 6 + 8 * q)
            pts.append(o * (r + side) + Z * z)
        pts[0] = c + pull * 150 + a * 13 * math.cos(math.tau * g / 6) + b * 13 * math.sin(math.tau * g / 6)
        w.part = "thread"
        w.rod(np.array(pts), 13, 6, 40, W.TEAMS[2] if g % 3 else W.TEAMS[1], normal=lambda _c: Z, fill=0.88)
    w.sow(c - pull * 135, -pull, W.BASKET)


def build(w):
    star(w)
    jets(w)
    halo(w)
    disc(w)
    horizon(w)
    for i in range(10):
        o, _t = spin(math.tau * i / 10)
        w.sow(o * 1130, Z * (1 if i % 2 else -1), W.WATER)


def at(e, r, z):
    return (spin(e)[0] * r + Z * z).tolist()


SHOTS = {
    "whole": {"pos": at(0.45, 1140, 300), "target": at(0.60, -200, 0), "fov": 100, "up": Z.tolist()},
    "disc": {"pos": at(2.6, 980, 95), "target": at(3.7, 640, 10), "fov": 96, "up": Z.tolist()},
    "star": {"pos": at(2.55, 1080, 400), "target": at(2.05, 840, 150), "fov": 84, "up": Z.tolist()},
    "jet": {"pos": at(4.4, 330, 640), "target": at(0.0, 10, 900), "fov": 92, "up": Z.tolist()},
    "halo": {"pos": at(5.6, 760, 210), "target": at(0.3, 420, 380), "fov": 96, "up": Z.tolist()},
}
PARTS = {"nucleus": "Thisisnottheallotment", "membrane": "Swirl", "cytoplasm": ("Midnight", "streams"), "sky": "Bringingalamp"}
FLORA = [
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.6},
    {"species": "Tendril", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Allium", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ray", "Space", 5), ("Firefly", "Charge", 6), ("Silkmoth", "Space", 4), ("Swallow", "Time", 5), ("Beetle", "Mass", 4), ("Hummingbird", "Charge", 4))]
HIVES = []
