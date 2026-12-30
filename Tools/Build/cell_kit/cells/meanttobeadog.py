"""What is it? No, tell me what you think it is.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "meanttobeadog"
SEED = 2591
NAME = "That One Is Meant to Be a Dog"
DESCRIPTION = "Somebody is good at balloons. The core has a crowd of animals standing all over it, twisted out of long ones, and each is two or three houses high. There is a dog. There is another dog with a longer neck, which is a giraffe, and one with bigger ears, which is a rabbit. The next is a snake, and that one was easy. One went bang, and it is now four feet and a lot of small pieces. One was let go before the knot was tied, and it is still going round the sky. Fly under the dog and out between the giraffe's knees."
ORIGIN = {
    "maker": "a very patient person with a pump",
    "today": "animals here are made of better things than air",
    "needs": "long balloons, a steady hand, and nobody with a pin",
}
G0 = 456.0
H = W.frame([-0.48, 0.30, 0.82], [0.30, 0.94, -0.16])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def sausage(w, p0, p1, q, hue, part="balloon", n=10):
    """One blown-up length between two twists: round at both ends."""
    w.part = part
    v = p1 - p0
    long = np.linalg.norm(v)
    v = v / long
    s, f = W.tangent_pair(v)
    m = max(3, round(long / (q * 0.62)))
    for j in range(m):
        t = (j + 0.5) / m
        x = (t - 0.5) * long
        e = max(0.0, abs(x) - (long / 2 - q)) / q                # how far into the round end
        r = q * math.sqrt(max(0.10, 1 - (e * 0.95) ** 2))
        k = max(6, round(n * r / q))
        tip = 1.0 * e * (1 if x > 0 else -1)
        for i in range(k):
            a = math.tau * (i + 0.5 * (j % 2)) / k
            d = s * math.cos(a) + f * math.sin(a)
            w.plate(p0 + v * long * t + d * r, W.unit(d + v * tip), f * math.cos(a) - s * math.sin(a), (long / m * 0.86, 9, math.tau * r / k * 0.84), hue if i != 1 or m < 5 else W.BLUE)


def loop(w, p, side, up, size, q, hue):
    """An ear: a length bent round until both ends meet."""
    w.part = "balloon"
    m = max(13, round(math.tau * size * 0.78 / 24))
    fn = lambda a: p + up * size * (1 - math.cos(a)) + side * size * 0.52 * math.sin(a)
    out = np.cross(side, up)
    for i in range(m):
        a = math.tau * (i + 0.5) / m
        c, v = fn(a), W.unit(fn(a + 0.02) - fn(a - 0.02))
        o = np.cross(v, out)
        for j in range(7):
            b = math.tau * j / 7
            d = o * math.cos(b) + out * math.sin(b)
            w.plate(c + d * q, d, v, (math.tau * q / 7 * 0.84, 8, math.tau * size * 0.78 / m * 0.88), hue)


def animal(w, c, u, f, hue, K, neck=60.0, legs=100.0, ears=34.0, body=130.0, tail=62.0, nose=52.0):
    s = np.cross(u, f)
    P = lambda a, b, h: c + (s * a + f * b + u * h) * K
    q = 21 * K
    for z in (-1, 1):
        for b in (-1, 1):
            sausage(w, P(z * 25, b * body / 2, 6), P(z * 22, b * body / 2, legs), q, hue)
    sausage(w, P(0, -body / 2 + 6, legs + 18), P(0, body / 2 - 6, legs + 18), q * 1.08, hue)
    sausage(w, P(0, body / 2 + 10, legs + 32), P(0, body / 2 + 26, legs + 32 + neck), q, hue)
    top = legs + 44 + neck
    sausage(w, P(0, body / 2 + 36, top + 8), P(0, body / 2 + 40 + nose, top), q, hue)
    for z in (-1, 1):
        loop(w, P(z * 22, body / 2 + 20, top + 16), s * z, W.unit(u + s * z * 0.45 - f * 0.25), ears * K, q * 0.62, hue)
    sausage(w, P(0, -body / 2 - 14, legs + 34), P(0, -body / 2 - 30, legs + 34 + tail), q * 0.72, hue)
    w.part = "face"
    e = P(0, body / 2 + 46 + nose, top)
    w.plate(e + f * 5 * K, f, u, (16 * K, 9 * K, 16 * K), C if hue != C else B)
    for z in (-1, 1):
        w.plate(P(z * 13, body / 2 + 52, top + 26), W.unit(u + s * z), f, (11 * K, 6 * K, 11 * K), C if hue != C else B)


def places():
    return [X * d[0] + Y * d[1] + Z * d[2] for d in W.fibonacci(9)]


D = places()
HEADING = [W.unit(np.cross(d, W.unit(Y + X * 0.31 * k))) for k, d in enumerate(D)]


def zoo(w):
    for k, (d, f) in enumerate(zip(D, HEADING)):
        s = np.cross(d, f)
        c = d * (G0 - 6)
        hue = (A, B, C)[k % 3]
        if k == 0 or k == 6:                                     # the dogs
            animal(w, c, d, f, hue, 1.62)
        elif k == 4:                                             # the giraffe
            animal(w, c, d, f, B, 1.5, neck=215, legs=125, ears=17, tail=44, nose=44)
        elif k == 2:                                             # the rabbit
            animal(w, c, d, f, hue, 1.55, neck=22, legs=42, ears=78, body=86, tail=12, nose=20)
        elif k == 7:                                             # the one that is long and low
            animal(w, c, d, f, hue, 1.45, neck=30, legs=34, ears=32, body=250, tail=88)
        elif k == 3:                                             # the snake
            m = 13
            for i in range(m):
                e0, e1 = (i / m - 0.5), ((i + 1) / m - 0.5)
                fn = lambda x: W.unit(d + f * x * 1.25 + s * 0.17 * math.sin(12 * x)) * (G0 + 30 + (170 * ((x - 0.28) / 0.22) ** 1.5 if x > 0.28 else 0))
                p0, p1 = fn(e0), fn(e1)
                sausage(w, p0, p1, 32, hue)
            e = fn(0.5)
            w.part = "face"
            for z in (-1, 1):
                w.plate(e + s * z * 17 + d * 33, W.unit(d + s * z), f, (15, 8, 15), B)
        elif k == 5:                                             # bang
            for z in (-1, 1):
                for b in (-1, 1):
                    sausage(w, c + (s * z * 25 + f * b * 65 + d * 6) * 1.6, c + (s * z * 25 + f * b * 65 + d * 46) * 1.6, 31, hue)
            w.part = "bits"
            for i, o in enumerate(W.fibonacci(70)):
                o = W.unit(o + d * 0.5)
                r = 120 + 190 * ((i * 13 % 70) / 70)
                w.plate(c + d * 190 + o * r, W.unit(o + s * math.sin(i)), np.cross(o, f + d * math.cos(i)), (24, 5, 34), hue)
        else:                                                    # a flower, for whoever was crying
            sausage(w, c, c + d * 215, 25, A if hue != A else B)
            top = c + d * 262
            for i in range(6):
                a = math.tau * i / 6
                o = s * math.cos(a) + f * math.sin(a)
                loop(w, top + o * 26, np.cross(d, o), W.unit(o + d * 0.25), 46, 17, C)
            sausage(w, top - d * 10, top + d * 42, 27, B)


def maker(w):
    """And the person who did all of this, on the next one."""
    d = W.unit(D[0] + D[1] + D[2] * 0.4)
    f = W.unit(np.cross(d, X))
    w.part = "people"
    person(w, d * (G0 - 4), d, f, A, B, (1.6, 1.6), 2.3)
    s = np.cross(d, f)
    c = d * (G0 + 158) + f * 108
    sausage(w, c - s * 150, c + s * 40, 24, C)
    sausage(w, c + s * 52, c + s * 100 + d * 84, 24, C)


def away(w):
    """The one that got away, and the way it went."""
    n = 170
    fn = lambda t: W.unit(X * math.cos(9.0 * t) + Z * math.sin(9.0 * t) + Y * 0.95 * math.sin(5.2 * t + 1)) * (985 + 70 * math.sin(17 * t)) + (Y * math.cos(46 * t) + X * math.sin(46 * t)) * 34
    w.part = "trail"
    for i in range(n):
        p0, p1 = fn(i / n), fn((i + 1) / n)
        if i % 3 != 2:
            w.plate((p0 + p1) / 2, W.unit(p0), p1 - p0, (13, 8, np.linalg.norm(p1 - p0) * 0.9), A)
    p0, p1 = fn(1.0), fn(1.0) + W.unit(fn(1.0) - fn(0.995)) * 190
    sausage(w, p0, p1, 34, B)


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
    """Big spots."""
    dots = [X * d[0] + Y * d[1] + Z * d[2] for d in W.fibonacci(26)]
    def hue(lat, q):
        d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
        a = [d @ o for o in dots]
        k = int(np.argmax(a))
        return ((A, B, C)[k % 3], 4) if a[k] > 0.972 else (W.BLUE, 0)
    ball(w, 38, 6, hue)


def build(w):
    maker(w)
    zoo(w)
    core(w)
    away(w)
    land.first(w, "people", "face", "balloon", "bits", "core", "trail")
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


def by(k, a, b, h, t, fov=90):
    """Stand off animal k: a across, b ahead, h up, looking at its middle t up."""
    d, f = D[k], HEADING[k]
    s = np.cross(d, f)
    return look(d * (G0 + h) + s * a + f * b, d * (G0 + t), fov, d)


SHOTS = {
    "whole": look(W.unit(D[0] + D[4] * 0.6 + D[2] * 0.6) * 1080, X * 0 + Y * 0, 88, Z),
    "dog": by(0, 430, 160, 210, 190),
    "giraffe": by(4, -400, 330, 330, 330, 94),
    "rabbit": by(2, 330, 260, 250, 170),
    "bang": by(5, 360, -190, 260, 170, 94),
    "knees": by(4, 0, -420, 90, 130, 92),
}
PARTS = {"nucleus": "Masks", "membrane": "Pawprints", "cytoplasm": ("Ring", "clumps"), "sky": "Letter"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Lupin", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hummingbird", "Charge", 5), ("Swallow", "Space", 5), ("Hare", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
