"""Blow. Not suck. We only had to say that to one person, and only the once.
"""
import math

import numpy as np

import land
import world as W

KEY = "glassblowers"
SEED = 2017
NAME = "Turn, and Keep Turning"
DESCRIPTION = "The core is the furnace, a round brick one with a fire in every mouth, and six glassblowers are standing at it with a piece each on the end of the pipe. One is only a glowing lump. One is a bubble as big as a house. One is nearly a swan. The finished jugs and goblets hang all round to cool. Go in at the neck of a bottle and turn round at the bottom."
ORIGIN = {
    "maker": "sand, a fire, and somebody's breath",
    "today": "hollow things here were grown, or eaten out from within",
    "needs": "a stone that will hold a breath if it is asked while it is hot",
}
G0 = 456.0
H = W.frame([0.28, 0.86, 0.42], [0.92, -0.34, 0.0])
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 0.12, 0.10), (-1, 0.10, 0.12), (0.10, 1, 0.08), (0.10, -1, 0.10), (0.08, 0.12, 1), (0.12, -0.10, -1))]
MOUTHS = [W.unit(H @ np.array(v, float)) for v in ((1, 1, 1), (-1, 1, 1), (1, -1, 1), (-1, -1, 1), (1, 1, -1), (-1, 1, -1), (1, -1, -1), (-1, -1, -1))]
#        how far along from the pipe, how wide
SHAPES = {
    "lump": ((0, 0.10), (0.08, 0.26), (0.24, 0.38), (0.42, 0.38), (0.58, 0.25), (0.66, 0.06)),
    "bubble": ((0, 0.09), (0.06, 0.12), (0.14, 0.34), (0.32, 0.60), (0.56, 0.72), (0.82, 0.66), (1.05, 0.44), (1.18, 0.14)),
    "bottle": ((0, 0.12), (0.10, 0.13), (0.38, 0.15), (0.52, 0.22), (0.66, 0.42), (0.90, 0.46), (1.25, 0.45), (1.36, 0.34)),
    "vase": ((0, 0.34), (0.05, 0.27), (0.20, 0.17), (0.36, 0.20), (0.58, 0.40), (0.82, 0.46), (1.06, 0.36), (1.22, 0.20), (1.30, 0.28)),
    "dish": ((0, 0.10), (0.05, 0.20), (0.12, 0.46), (0.17, 0.72), (0.26, 0.95), (0.40, 1.04)),
    "goblet": ((0, 0.40), (0.04, 0.20), (0.10, 0.06), (0.42, 0.06), (0.50, 0.12), (0.60, 0.32), (0.78, 0.42), (1.02, 0.42), (1.16, 0.37)),
    "jug": ((0, 0.24), (0.04, 0.30), (0.26, 0.44), (0.50, 0.44), (0.72, 0.28), (0.86, 0.20), (1.02, 0.25), (1.08, 0.31)),
}


def glass(w, c, v, shape, R, hues, twist=0.0, rows=None, n=24, part="glass"):
    """A thing of revolution, standing along v from c, in open courses with coloured threads wound through it."""
    P = np.array(SHAPES[shape])
    x, _ = W.tangent_pair(v)
    y = np.cross(v, x)
    seg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    rows = rows or max(5, round(seg[-1] * R / 21))
    at = lambda t: np.array([np.interp(t * seg[-1], seg, P[:, 0]), np.interp(t * seg[-1], seg, P[:, 1])])
    w.part = part
    for j in range(rows):
        t = (j + 0.5) / rows
        h, r = at(t)
        d = at(min(1, t + 0.03)) - at(max(0, t - 0.03))
        d = d / np.linalg.norm(d)
        m = max(5, round(n * r / 0.5))
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            o = x * math.cos(e) + y * math.sin(e)
            g = v * d[0] + o * d[1]
            thread = ((e / math.tau * 6 + twist * t) % 1.0) < 0.36
            rim = j in (0, rows - 1)
            w.plate(c + (v * h + o * r) * R, W.unit(o * d[0] - v * d[1]), g, (math.tau * r * R / m * 0.90, max(3.5, R * 0.028), seg[-1] * R / rows * (0.92 if thread or rim else 0.66)),
                    hues[1] if rim else hues[0] if thread else W.BLUE)
    return x, y


def handle(w, c, v, o, R, h0, h1, r0, bulge, hue):
    """A curl of glass from one height to another."""
    pts = [c + v * R * (h0 + (h1 - h0) * t) + o * R * (r0 + bulge * math.sin(math.pi * t) ** 0.8) for t in np.linspace(0, 1, 30)]
    L = W.resample(np.array(pts), 17)
    for p, q in zip(L[:-1], L[1:]):
        w.plate((p + q) / 2, np.cross(v, o), q - p, (R * 0.09, R * 0.09, np.linalg.norm(q - p) * 0.95), hue)


def person(w, base, u, f, tall, hue, trim, stride=0.3, reach=(0.2, 0.2)):
    """Somebody, standing at base and facing f. `reach` is how far forward each arm is held, in radians from hanging down."""
    s = np.cross(u, f)
    q = tall / 100.0
    P = lambda x, y, z: base + (s * x + f * y + u * z) * q
    w.plate(P(0, 0, 60), f, u, (23 * q, 12 * q, 27 * q), hue)
    w.plate(P(0, 7.5, 49), f, u, (18 * q, 3 * q, 34 * q), trim)      # an apron
    w.plate(P(0, 0, 88), f, u, (13 * q, 13 * q, 15 * q), W.BLUE)
    w.plate(P(0, 0, 97), u, f, (15 * q, 4 * q, 16 * q), trim)
    for x, sign in ((6.5, 1), (-6.5, -1)):
        a = stride * sign
        v = u * math.cos(a) - f * math.sin(a)
        w.plate(P(x, 0, 45) - v * 22 * q, np.cross(v, s), v, (10 * q, 10 * q, 42 * q), W.BLUE)
    for x, a in ((17, reach[0]), (-17, reach[1])):
        v = -u * math.cos(a) + f * math.sin(a)
        w.plate(P(x, 0, 73) + v * 17 * q, np.cross(v, s), v, (8 * q, 8 * q, 33 * q), hue)
    return P


def blowers(w):
    pieces = ("lump", "bubble", "bottle", "vase", "dish", "swan")
    for k, piece in enumerate(pieces):
        u = SPOTS[k]
        a, b = W.tangent_pair(u)
        t = 0.8 + 1.1 * k
        f = a * math.cos(t) + b * math.sin(t)
        s = np.cross(u, f)
        A, B, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
        tall = 235
        base = u * (G0 - 4) - f * 190
        base = W.unit(base) * (G0 - 5)
        up = W.unit(base)
        g = W.unit(f - up * (f @ up))
        w.part = "person"
        P = person(w, base, up, g, tall, C, B, 0.30, (1.35, 1.65))
        mouth = P(0, 8, 86)
        v = W.unit(g + up * (0.34 if piece not in ("dish",) else 0.42))
        w.part = "pipe"
        for i in range(6):
            w.plate(mouth + v * (22 + 38 * i), s, v, (9, 9, 36), B if i % 2 else W.BLUE)
        end = mouth + v * 246
        if piece == "swan":
            glass(w, end, v, "bubble", 128, (A, B), 1.5)
            c = end + v * 128 * 0.62
            top = W.unit(up - v * (up @ v))
            pts = [c + v * 128 * (0.52 + 0.34 * math.sin(2.6 * q) - 0.10 * q) + top * 128 * (0.25 + 1.45 * q) for q in np.linspace(0, 1, 30)]
            L = W.resample(np.array(pts), 19)
            w.part = "neck"
            for i, (p, q) in enumerate(zip(L[:-1], L[1:])):
                w.plate((p + q) / 2, s, q - p, (28 - 1.0 * i, 28 - 1.0 * i, np.linalg.norm(q - p) * 0.95), A if i % 3 else W.BLUE)
            h = L[-1]
            w.plate(h + top * 10 + v * 13, top, v, (29, 28, 40), A)
            w.plate(h + top * 6 + v * 46, top, v, (15, 11, 28), W.TEAMS[2])
            for z in (-1, 1):
                w.plate(h + top * 16 + v * 18 + s * 17 * z, s, v, (8, 5, 8), W.TEAMS[1])
                for q in range(5):                               # wings, pulled out with the tongs
                    m = c + s * z * 128 * 0.72 + top * (20 + 14 * q) - v * (10 + 26 * q)
                    w.plate(m, W.unit(s * z + top * 0.3), W.unit(-v + top * 0.55), (30 - 2 * q, 6, 74 - 6 * q), W.BLUE if q % 2 else A)
        else:
            glass(w, end, v, piece, {"lump": 165, "bubble": 178, "bottle": 205, "vase": 200, "dish": 165}[piece], (W.TEAMS[2] if piece == "lump" else A, W.TEAMS[2] if piece == "lump" else B), {"lump": 0.8, "bubble": 1.6, "bottle": 2.6, "vase": -2.2, "dish": 2.0}[piece])
        q = base + s * 118 - f * 10                               # a bench, a bucket, and the one who fetches
        d = W.unit(q)
        w.part = "bench"
        root = d * (G0 - 6)
        for i in range(3):
            w.plate(root + g * (i - 1) * 38 + d * 48, d, g, (34, 8, 36), W.BLUE)
        for x in (-1, 1):
            w.plate(root + g * 46 * x + d * 22, g, d, (40, 7, 44), W.BLUE)
        w.part = "person"
        r = base - s * 128 + f * 20
        e = W.unit(r)
        look_ = W.unit(s * 0.8 + g)
        person(w, e * (G0 - 5), e, W.unit(look_ - e * (look_ @ e)), 175, B, A, 0.12, (0.9, 0.5) if k % 2 else (2.4, 0.2))


def cooling(w):
    """What is finished, hung up out of the way of elbows."""
    kinds = ("goblet", "jug", "vase", "bottle", "bubble")
    n = 0
    for k, d in enumerate(W.fibonacci(30)):
        c = d * (1000 - 70 * (k % 3))
        if max(q @ d for q in SPOTS) > 0.80 or n >= 14:
            continue
        kind = kinds[n % 5]
        a, b = W.tangent_pair(d)
        v = W.unit(d + 0.4 * (a * math.cos(k) + b * math.sin(k)))
        R = {"goblet": 128, "jug": 122, "vase": 118, "bottle": 118, "bubble": 68}[kind]
        A, B = W.TEAMS[n % 3], W.TEAMS[(n + 1) % 3]
        foot = c - v * R * 0.6
        x, y = glass(w, foot, v, kind, R, (A, B), (2.0, -1.5, 2.8)[n % 3], None, 18, "finished")
        if kind == "jug":
            handle(w, foot, v, x, R, 0.20, 0.98, 0.36, 0.30, B)
        n += 1


def furnace(w):
    """Brick, laid in courses, with an arch wherever there is a mouth, and the fire showing."""
    m = 42
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(3, round(math.tau * r / 52))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            d = H[:, 1] * math.sin(lat) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(lat)
            g = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
            c = max(d @ q for q in MOUTHS)
            if c > math.cos(0.27):
                continue
            w.part = "brick"
            w.plate(d * (G0 - 18), d, g, (30, 9, math.tau * r / n * 0.93), W.TEAMS[1] if (i * 7 + j * 3) % 11 == 0 else W.BLUE)
            if c < math.cos(0.42) and (3 * i + 5 * j) % 19 == 0:
                w.sow(d * (G0 - 11), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
    for k, d in enumerate(MOUTHS):
        a, b = W.tangent_pair(d)
        w.part = "arch"
        for ring, (ang, n) in enumerate(((0.235, 19), (0.29, 19))):
            for i in range(n):
                e = math.tau * (i + 0.5) / n
                o = a * math.cos(e) + b * math.sin(e)
                q = d * math.cos(ang) + o * math.sin(ang)
                w.plate(q * (G0 + (8 if ring == 0 else 0)), W.unit(q - o * (0.4 if ring == 0 else -0.2)), np.cross(d, o), (26, 16, math.tau * G0 * math.sin(ang) / n * 0.86), W.TEAMS[(k + 1) % 3 if W.TEAMS[(k + 1) % 3] != W.TEAMS[2] else 0] if (i + ring) % 2 else W.BLUE)
        w.part = "fire"                                          # tongues of it, leaning out
        for i in range(17):
            e, rr = 2.4 * i, 21 * math.sqrt(i + 0.3)
            o = a * math.cos(e) + b * math.sin(e)
            tall = 86 - 0.55 * rr + 22 * math.sin(3 * i + k)
            for h in range(3):
                t = (h + 0.5) / 3
                p = d * (G0 - 18 + tall * t) + o * rr * (1 - 0.25 * t) + np.cross(d, o) * 8 * math.sin(3 * t + i)
                w.plate(p, o if rr > 1 else a, W.unit(d + np.cross(d, o) * 0.35 * math.cos(3 * t + i) - o * 0.15), (19 * (1.1 - t), 9 * (1.1 - t), tall / 3 * 0.95), W.TEAMS[2])


def build(w):
    blowers(w)
    cooling(w)
    furnace(w)
    land.first(w, "neck", "glass", "person", "pipe", "finished", "bench", "arch", "fire", "brick")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def side(k, along, across, h, th=190, fov=82, to=60):
    u = SPOTS[k]
    a, b = W.tangent_pair(u)
    t = 0.8 + 1.1 * k
    f = a * math.cos(t) + b * math.sin(t)
    return look(u * (G0 + h) + f * along + np.cross(u, f) * across, u * (G0 + th) + f * to, fov, u)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "bubble": side(1, 40, 440, 290, 250),
    "bottle": side(2, 60, 480, 250, 230),
    "swan": side(5, 90, 440, 330, 330),
    "dish": side(4, 330, 330, 300, 230),
    "fire": look(MOUTHS[0] * (G0 + 280) + W.tangent_pair(MOUTHS[0])[0] * 190, MOUTHS[0] * G0, 84),
}
PARTS = {"nucleus": "Druse", "membrane": "Tracery", "cytoplasm": ("Ash", "streams"), "sky": "Nearlycalm"}
FLORA = [
    {"species": "Calla", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.45},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 6), ("Silkmoth", "Time", 5), ("Beetle", "Mass", 4), ("Hummingbird", "Space", 5))]
HIVES = []
