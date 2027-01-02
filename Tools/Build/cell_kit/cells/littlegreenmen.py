"""A dead star that turns, with one beam out of each side, and the spiral that the beams leave.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "littlegreenmen"
SEED = 3252
NAME = "For a Week They Thought It Was Somebody"
DESCRIPTION = "It went bleep, and one and a third seconds later it went bleep, and it went on doing that all night, and it had been doing it for longer than there have been people. The one who found it had four miles of chart paper to look through, by hand, and saw a bit of scruff that was half an inch wide and should not have been there. They wrote little green men in the margin, in pencil, and only partly for a joke. It is a star that has died and fallen in until it is no bigger than a town, and it is going round, with a light at each side like a lighthouse, and nobody is in. Go out along a beam. Then come back in by the spiral, which is where the beam was."
ORIGIN = {
    "maker": "a star that fell in on itself and kept its spin",
    "today": "two beams going round, and the light still on its way out",
    "needs": "something that is only a line because it is turning",
}
G0 = 456.0
H = W.frame([0.26, 0.90, 0.35], [0.93, -0.14, -0.33])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r

TILT = 0.62                       # how far the beams stand up from the middle
TURNS = 2.6


def spiral(w):
    """Everything that left by a beam goes straight out, and the beam goes round: so what you see is a spiral on a cone."""
    for side, hue, trim in ((1, C, B), (-1, A, B)):
        n = 210
        P = []
        for i in range(n + 1):
            f = i / n
            P.append(at(-math.tau * TURNS * f + (0 if side > 0 else math.pi), 500 + 590 * f, side * TILT))
        for i in range(n):
            a, b = P[i], P[i + 1]
            c, v = (a + b) / 2, b - a
            m = max(1, round(np.linalg.norm(v) / 46))
            o = W.unit(c)
            across = W.unit(np.cross(o, v))                       # a wall of light, standing up and down
            f = i / n
            for h in range(m):
                p = a + v * (h + 0.5) / m
                for z in (-1, 0, 1):
                    w.part = "wall" if z == 0 else "hem"
                    tall = 40 + 34 * f
                    w.plate(p + across * z * (tall * 0.5 + 12), o, v, (tall if z == 0 else 17, 13, np.linalg.norm(v) / m * 0.98), hue if z == 0 else (trim if z > 0 else W.BLUE))


def beams(w):
    for side, hue in ((1, C), (-1, A)):
        d = at(0 if side > 0 else math.pi, 1, side * TILT)
        x, y = W.tangent_pair(d)
        w.part = "beam"
        for g in range(12):
            r = 498 + 50 * g
            rad = 12 + 5.4 * g
            n = max(5, round(math.tau * rad / 30))
            for i in range(n):
                q = math.tau * (i + 0.5 * (g % 2)) / n
                o = x * math.cos(q) + y * math.sin(q)
                w.plate(d * r + o * rad, o, d, (math.tau * rad / n * 0.88, 7, 46), W.BLUE if (i + g) % 3 == 0 else hue)


def magnet(w):
    """The lines of the magnet that is inside it, going round with it, tipped over."""
    m = at(0, 1, TILT)
    m2 = at(math.pi, 1, -TILT)
    axis = W.unit(m - m2)
    x, y = W.tangent_pair(axis)
    for k in range(12):
        q = math.tau * k / 12
        o = x * math.cos(q) + y * math.sin(q)
        for L, hue in ((720, B), (930, W.BLUE)):
            if L == 930 and k % 2:
                continue
            a0 = math.asin(math.sqrt(470 / L))
            pts = [(axis * math.cos(a) + o * math.sin(a)) * L * math.sin(a) ** 2 for a in np.linspace(a0, math.pi - a0, 60)]
            P = W.resample(np.array(pts), 46)
            w.part = "line"
            for a, b in zip(P[:-1], P[1:]):
                w.plate((a + b) / 2, o, b - a, (13, 13, np.linalg.norm(b - a) * 0.96), hue)


def chart(w):
    """Four miles of paper, with a bump on it at every one and a third of a second."""
    r = 560
    n = 74
    for i in range(n):
        q = math.tau * (i + 0.5) / n
        o, t = frame(q)
        w.part = "paper"
        for z in range(-1, 2):
            w.plate(o * r + Y * z * 36, o, t, (34, 7, math.tau * r / n * 0.97), W.BLUE)
        w.part = "ink"
        beat = i % 6
        lift = {2: 14, 3: 46, 4: 14}.get(beat, -26 + 3 * math.sin(5 * i))
        nxt = {1: 14, 2: 46, 3: 14}.get(beat, -26 + 3 * math.sin(5 * i + 5))
        v = t * math.tau * r / n + Y * (nxt - lift)
        w.plate(o * (r + 9) + Y * (lift + nxt) / 2, o, v, (8, 6, np.linalg.norm(v) * 0.98), A)
    w.part = "people"
    for k in range(8):                                            # reading it
        q = 0.4 + 0.24 * k
        o, t = frame(q)
        z = 1 if k % 2 else -1
        d = W.unit(o * math.cos(0.33) + Y * z * math.sin(0.33))
        person(w, d * (G0 + 3), d, -Y * z, (C, B, A)[k % 3], (A, C, B)[k % 3], ((1.5, 0.3), (2.4, 2.4))[k % 2], 0.95)
    w.part = "ring"                                               # the bit that somebody has put a pencil ring round
    o, t = frame(math.tau * 9.5 / n)
    for i in range(18):
        q = math.tau * i / 18
        p, v = t * math.cos(q) * 118 + Y * math.sin(q) * 74, -t * math.sin(q) * 118 + Y * math.cos(q) * 74
        w.plate(o * (r + 17) + p, o, v, (9, 7, 35), C)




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
    """Smooth. Nothing on it is taller than your thumb."""
    ball(w, 34, 12, lambda lat, q: (W.BLUE, 0))




def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def build(w):
    chart(w)
    beams(w)
    spiral(w)
    magnet(w)
    core(w)
    land.first(w, "people", "ring", "ink", "beam", "wall", "hem", "paper", "line", "core")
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
    "whole": look(eye(0.9, 760, 830), eye(0.9, 60, 120), 108, Y),
    "beam": look(at(0.32, 1080, TILT - 0.1), at(0.0, 560, TILT), 100, Y),
    "spiral": look(at(2.0, 900, 0.32), at(2.9, 860, TILT), 104, Y),
    "chart": look(at(0.55, 860, 0.02), at(0.80, 540, 0.0), 88, Y),
    "between": look(at(4.4, 780, 0.05), at(5.1, 740, 0.35), 108, Y),
    "top": look(Y * 1050 + X * 60, Y * 300, 108, X),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Observatory", "cytoplasm": ("Stargazing", "even"), "sky": "Listeners"}
FLORA = [
    {"species": "BleedingHeart", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 5, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tomopteris", "Mass", 4), ("Duskbat", "Charge", 4), ("Chauliodus", "Time", 4), ("SeaAngel", "Space", 4), ("Vipera", "Space", 4))]
HIVES = []
