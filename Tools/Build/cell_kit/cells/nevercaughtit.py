"""It is a very steep hill, and it does not stop.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "nevercaughtit"
SEED = 2729
NAME = "Nobody Has Ever Caught It"
DESCRIPTION = "Once a year they take a big round cheese to the top of the hill and let it go, and then everybody runs after it. That is all there is to it. The hill is the core, so it does not have a bottom, and the cheese has been getting faster since the morning. It has left a track that goes round and round. The people are coming down behind it on their feet and on their backs and head over heels, and each one leaves a line in the air to show how it is going. What none of them has noticed is that the cheese has come all the way round and is just behind them."
ORIGIN = {
    "maker": "a village that has always done it like this",
    "today": "things here chase and are chased, but they do mean to eat it",
    "needs": "a cheese, a hill, and an ambulance at the bottom",
}
G0 = 456.0
H = W.frame([0.10, 0.62, 0.78], [-0.76, 0.55, -0.34])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def road(a):
    """The way down: round and round, moving over a bit each time."""
    lat = 0.95 * math.sin(0.23 * a - 0.62)
    d = (X * math.cos(a) + Z * math.sin(a)) * math.cos(lat) + Y * math.sin(lat)
    return d


END = math.tau * 2.15


def frame(a):
    d, v = road(a), W.unit(road(a + 0.004) - road(a - 0.004))
    return d, v, np.cross(d, v)


def track(w):
    w.part = "track"
    n = 175
    for i in range(n):
        a = END * (i + 0.5) / n
        d, v, s = frame(a)
        long = np.linalg.norm(road(END * (i + 1) / n) - road(END * i / n)) * G0
        for z in (-1, 0, 1):
            w.plate(W.unit(d + s * z * 0.066) * (G0 + 8), d, v, (27, 9, long * 0.94), B if z else W.BLUE)


def cheese(w):
    """Bigger than a house, with a rind, a label and one slice already gone."""
    w.part = "cheese"
    d, v, s = frame(END + 0.10)
    r, half = 168.0, 74.0
    c = d * (G0 + r + 34)
    m = 34
    for i in range(m):
        b = math.tau * (i + 0.5) / m
        q, t = d * math.cos(b) + v * math.sin(b), v * math.cos(b) - d * math.sin(b)
        cut = 0.55 < b < 1.10
        if not cut:
            for z in (-1, 0, 1):
                w.plate(c + q * r + s * z * half * 0.66, q, t, (half * 0.62, 12, math.tau * r / m * 0.94), C if z else A)
        for z in (-1, 1):
            for j in range(4):
                if cut:
                    continue
                e = r * (j + 0.55) / 4.2
                if i % (4, 2, 1, 1)[j]:
                    continue
                n = m // (4, 2, 1, 1)[j]
                hole = (i * 7 + j * 5) % 11 == 0
                if not hole:
                    w.plate(c + q * e + s * z * half, s, t, (r / 4.2 * 0.92, 10, math.tau * e / n * 0.92), C if j == 3 else B if j == 1 and z > 0 else C)
    w.part = "dust"
    for k in range(30):                                          # and what it is throwing up
        a = END - 0.05 - 0.016 * k
        d2, v2, s2 = frame(a)
        h = 16 + 7.5 * k * (0.5 + 0.5 * math.sin(2.1 * k))
        w.plate(d2 * (G0 + h) + s2 * 62 * math.sin(1.7 * k), W.unit(d2 + v2 * 0.4), W.unit(d2 - v2 * 0.8), (21, 9, 27), W.BLUE if k % 3 else A)


def tumble(w, a, side, high, turn, hue, two, K, k):
    """One runner, turned over by so much; the line is where they have just been."""
    d, v, s = frame(a)
    c = d * (G0 + 8 + high) + s * side
    up, f = d * math.cos(turn) + v * math.sin(turn), v * math.cos(turn) - d * math.sin(turn)
    P = lambda x, y, h: c + (s * x + f * y + up * (h - 58)) * K + d * 58 * K
    w.part = "people"
    w.plate(P(0, 0, 58), f, up, (30 * K, 17 * K, 38 * K), hue)
    w.plate(P(0, 4, 90), f, up, (19 * K, 19 * K, 19 * K), W.BLUE)
    w.plate(P(0, 2, 104), up, f, (24 * K, 7 * K, 26 * K), two)
    for z in (-1, 1):
        w.plate(P(z * 10, z * 14, 24), s, W.unit(up + f * z * -0.8), (12 * K, 12 * K, 42 * K), W.BLUE)
        w.plate(P(z * 25, z * -8, 82), f, W.unit(up * 0.8 + s * z + f * z * 0.5), (9 * K, 9 * K, 38 * K), hue)
    w.part = "line"
    m = 15
    q = lambda t: (road(a - 0.075 - 0.66 * t) * (G0 + 8 + 58 * K + (high + 34) * abs(math.cos(6.5 * t + 0.3 * k)) * (1 - 0.55 * t))
                   + frame(a - 0.075 - 0.66 * t)[2] * side * (1 - 0.2 * t))
    for i in range(m):
        p0, p1 = q(i / m), q((i + 0.90) / m)
        w.plate((p0 + p1) / 2, s, p1 - p0, (15 - 0.7 * i, 11 - 0.4 * i, np.linalg.norm(p1 - p0)), hue)


def runners(w):
    far = END - 0.0
    for k in range(11):
        a = math.tau * 1.15 + 0.62 + 0.31 * k + 0.05 * math.sin(3 * k)
        side = (-128, 118, -42, 150, 40, -160)[k % 6]
        turn = (0.35, 2.2, 3.4, 0.2, 4.7, 1.3, 5.6)[k % 7]
        high = 0 if abs(math.sin(turn)) < 0.4 and turn < 1 else 34 + 70 * abs(math.sin(1.7 * k))
        tumble(w, a, side, high, turn, (A, C, A, B)[k % 4], (B, A, C, C)[k % 4], 1.5, k)


def watchers(w):
    """Behind a fence, which seemed like enough."""
    for k in range(26):
        a = 0.5 + 0.42 * k
        d, v, s = frame(a)
        z = 1 if k % 2 else -1
        e = W.unit(d + s * z * 0.62)
        near = min(np.linalg.norm(e - road(x)) for x in np.linspace(0, END, 120))
        if near < 0.33:
            continue
        f = W.unit(d - e * (d @ e))
        x = np.cross(e, f)
        person(w, e * (G0 - 4), e, f, (A, B, C)[k % 3], (C, A, B)[k % 3], ((2.6, 2.6), (0.3, 1.7), (2.4, 0.3))[k % 3], 1.35)
        w.part = "fence"
        for h in (30, 62):
            w.plate(e * (G0 + h) + f * 58, f, x, (10, 9, 132), W.BLUE)
        for y in (-1, 1):
            w.plate(e * (G0 + 38) + f * 58 + x * y * 52, f, e, (12, 12, 82), W.BLUE)
    w.part = "arch"                                              # where it began
    d, v, s = frame(0.05)
    for i in range(13):
        b = math.pi * i / 12
        q = s * math.cos(b) + d * math.sin(b)
        w.plate(d * (G0 + 30) + q * 190, q, W.unit(d * math.cos(b) - s * math.sin(b)), (44, 18, 46), C if i % 2 else B)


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
    """Grass, in tufts, all of it steep."""
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    watchers(w)
    runners(w)
    cheese(w)
    track(w)
    core(w)
    land.first(w, "people", "arch", "cheese", "fence", "line", "track", "dust", "core")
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


def by(a, side, up, back, th=120, fov=92, ahead=0.1):
    d, v, s = frame(a)
    return look(d * (G0 + up) + s * side - v * back, road(a + ahead) * (G0 + th), fov, d)


SHOTS = {
    "whole": look(road(END + 0.1) * 1100 + frame(END + 0.1)[2] * 260, X * 0, 92, Y),
    "cheese": by(END + 0.1, 420, 330, 60, 200, 90),
    "behind": by(END + 0.55, 150, 260, -330, 180, 94, -0.2),
    "runners": by(math.tau * 1.15 + 2.2, 330, 250, 200, 90, 94, 0.2),
    "chase": by(math.tau * 1.15 + 0.7, 0, 170, 160, 110, 98, 0.5),
    "start": by(0.05, 90, 260, 520, 120, 90, 0.0),
}
PARTS = {"nucleus": "Zoetrope", "membrane": "Watchers", "cytoplasm": ("Crumbs", "streams"), "sky": "Blackboard"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Lupin", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Hare", "Time", 5), ("Firefly", "Charge", 4), ("Ram", "Mass", 3))]
HIVES = []
