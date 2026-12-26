"""The front seat is for people who did not read the sign.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "getwet"
SEED = 2707
NAME = "You Will Get Wet"
DESCRIPTION = "It said so on the board, in letters as tall as a person, and there was a picture. The water comes down a long trough right round the core, in and out and gently, with people sitting in hollow logs and waving to each other. Then a chain takes them up and up to the very top of the sky, where it goes quiet. Then there is the drop. At the bottom of it the log in front has just gone in, and the water has gone up on both sides higher than the hill. Somebody on the bridge has brought an umbrella. Fly down the drop and through the gap in the splash."
ORIGIN = {
    "maker": "a theme park that had hired a poet for the sign",
    "today": "water here floats about in drops and does as it is told",
    "needs": "a hill, a chain, some hollow logs, and dry socks in a bag",
}
G0 = 456.0
H = W.frame([-0.40, 0.12, 0.91], [0.55, 0.82, 0.13])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
LIFT, TOP, FOOT = 0.50, 0.70, 0.80


def way(t):
    """Round the core once and a bit: t 0 to LIFT gently, LIFT to TOP up the chain, TOP to FOOT down, and home."""
    t = t % 1.0
    a = math.tau * t
    if t < LIFT:
        r, z = 560 + 24 * math.sin(3 * a), 150 * math.sin(4 * a)
    elif t < TOP:
        q = (t - LIFT) / (TOP - LIFT)
        q = q * q * (3 - 2 * q)
        r, z = 560 + 470 * q, 0.0
    elif t < FOOT:
        q = (t - TOP) / (FOOT - TOP)
        q = q * q * (3 - 2 * q)
        r, z = 1030 - 490 * q, 0.0
    else:
        q = (t - FOOT) / (1 - FOOT)
        r, z = 540 + 20 * q, 90 * math.sin(math.tau * q) * q
    return (X * math.cos(a) + Z * math.sin(a)) * r + Y * z


def even(step):
    m = 5000
    q = np.array([way(i / m) for i in range(m)] + [way(0)])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(q[1:] - q[:-1], axis=1))])
    n = int(d[-1] / step)
    return [float(np.interp(d[-1] * (i + 0.5) / n, d, np.arange(m + 1) / m)) for i in range(n)], d[-1] / n


T, STEP = even(44)


def frame(t):
    p, v = way(t), W.unit(way(t + 0.0008) - way(t - 0.0008))
    s = W.unit(np.cross(p, v))
    return p, v, np.cross(v, s), s


def trough(w):
    for i, t in enumerate(T):
        p, v, u, s = frame(t)
        w.part = "water"
        for z in (-1, 0, 1):
            w.plate(p + s * z * 29 + u * 3 * math.sin(i + 2 * z), u, v, (27, 8, STEP * 0.94), A if (i + z) % 4 else W.BLUE)
        w.part = "trough"
        for z in (-1, 1):
            w.plate(p + s * z * 53 + u * 14, W.unit(s * z + u * -0.25), v, (46, 9, STEP * 0.95), B)
        if LIFT < t < TOP and i % 2 == 0:                        # the chain
            w.part = "chain"
            w.plate(p + u * 13, u, v, (13, 9, 30), C)


def legs(w):
    """The hill, which is all sticks."""
    w.part = "leg"
    for t in np.linspace(LIFT + 0.025, FOOT - 0.012, 15):
        p, v, u, s = frame(t)
        d = W.unit(p)
        r = np.linalg.norm(p)
        m = int((r - G0 - 30) / 52)
        if m < 1:
            continue
        gap = (r - 26 - G0) / m
        for z in (-1, 1):
            for i in range(m):
                h = G0 + gap * (i + 0.5)
                spread = 42 + 58 * (1 - (h - G0) / (r - G0))
                w.plate(d * h + s * z * spread, s, W.unit(d - s * z * 58 / (r - G0)), (13, 13, gap * 0.94), C)
                if z == 1 and i % 2 == 0:
                    w.plate(d * (h + gap * 0.4), W.unit(np.cross(s, d)), W.unit(s + d * 0.0), (10, 10, spread * 2 - 18), C)


def log(w, t, k, arms, lift=0.0):
    p, v, u, s = frame(t)
    p = p + u * (30 + lift)
    w.part = "log"
    for i in range(5):                                           # hollow, open on top
        for b in (-1.35, -0.45, 0.45, 1.35):
            q = -u * math.cos(b) + s * math.sin(b)
            w.plate(p + v * (i - 2) * 41 + q * 34, q, v, (27, 10, 39), C if i % 4 else W.BLUE)
    for z in (-1, 1):
        w.plate(p + v * z * 106 - u * 6, v, s, (42, 10, 52), C)
    w.part = "people"
    K = 1.15
    for j in range(3):
        c = p + v * (52 - 50 * j) + u * 2
        P = lambda a, b, h: c + (s * a + v * b + u * h) * K
        hue, two = (A, B, C)[(j + k) % 3], (B, A, A)[(j + k) % 3]
        w.plate(P(0, 0, 20), v, u, (28 * K, 16 * K, 36 * K), hue)
        w.plate(P(0, 0, 49), v, u, (18 * K, 18 * K, 18 * K), W.BLUE)
        w.plate(P(0, 0, 62), u, v, (22 * K, 7 * K, 23 * K), two)
        for z in (-1, 1):
            w.plate(P(z * 23, 0, 36 + 14 * arms), v, W.unit(u * (2 * arms - 1) + s * z * 0.4), (8 * K, 8 * K, 34 * K), hue)


def splash(w):
    """Up on both sides, and a gap in the middle."""
    w.part = "splash"
    p, v, u, s = frame(FOOT + 0.022)
    d = W.unit(p)
    for z in (-1, 1):
        for k in range(17):
            a = -0.5 + 1.9 * (k / 16)                            # fanned from back to front
            o = W.unit(s * z * 0.75 + v * math.sin(a) * 0.9 + d * 0.2)
            high = 330 * (0.72 + 0.28 * math.sin(2.6 * k)) * math.cos(0.7 * (a - 0.4))
            m = 9
            for i in range(m):
                fn = lambda x: p + s * z * 62 + v * (16 * (k - 8)) + o * 215 * x + d * high * (2.1 * x - 1.25 * x * x)
                a0, a1 = fn(i / m), fn((i + 0.86) / m)
                e = a1 - a0
                w.plate((a0 + a1) / 2, W.unit(np.cross(e, v)), e, (24 - 1.4 * i, 8, np.linalg.norm(e)), A if (i + k) % 5 else W.BLUE)
            c = fn(1.06)
            w.plate(c, d, v, (13, 13, 13), A)


def bridge(w):
    w.part = "bridge"
    p, v, u, s = frame(FOOT + 0.085)
    d = W.unit(p)
    n = 13
    for i in range(n):
        x = (i - 6) / 6
        q = p + s * x * 190 + d * (150 - 118 * x * x)
        g = W.unit(s - d * 1.24 * x)
        w.plate(q, np.cross(v, g), g, (62, 10, 32), B if i % 2 else W.BLUE)
        for z in (-1, 1):
            w.plate(q + v * z * 32 + d * 25, v, g, (9, 9, 30), B)
    w.part = "people"
    for i, x in enumerate((-0.55, -0.2, 0.2, 0.55)):
        q = p + s * x * 190 + d * (156 - 118 * x * x)
        person(w, q, d, -v, (A, C, A, C)[i], (C, A, B, A)[i], ((2.6, 2.6), (0.3, 2.3), (0.3, 0.3), (2.5, 1.2))[i], 1.25)
        if i == 2:                                               # came prepared
            for j in range(10):
                b = math.tau * j / 10
                o = s * math.cos(b) + v * math.sin(b)
                w.plate(q + d * 200 + o * 36 - d * 9, W.unit(d + o * 0.5), W.unit(o - d * 0.5), (24, 6, 52), C if j % 2 else B)
            w.plate(q + d * 150 + s * 6, s, d, (6, 6, 84), W.BLUE)


def sign(w):
    """The board: a person, and what is about to happen."""
    w.part = "sign"
    p, v, u, s = frame(LIFT - 0.06)
    d = W.unit(p)
    c = d * (G0 + 170) - s * 300
    d = W.unit(c)
    f = W.unit(-v - d * (-v @ d))
    x = np.cross(d, -f)
    for i in range(5):
        for j in range(4):
            w.plate(c + x * (i - 2) * 52 + d * (j - 1.5) * 52, f, d, (49, 10, 49), W.BLUE)
    for z in (-1, 1):
        w.plate(c + x * z * 95 - d * 150, x, d, (15, 15, 92), B)
    w.part = "picture"
    for a, h, wide, tall, tint in ((-40, -38, 40, 60, B), (-40, 12, 28, 28, B)):
        w.plate(c + f * 11 + x * a + d * h, f, d, (wide, 8, tall), tint)
    for k in range(5):
        b = -0.2 + 0.36 * k
        for i in range(3):
            q = x * math.cos(b) + d * math.sin(b)
            w.plate(c + f * 11 + x * 14 - d * 60 + q * (32 + 28 * i), f, q, (12, 8, 22), A)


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


def build(w):
    for k, (t, arms) in enumerate(((0.06, 0.9), (0.19, 0.1), (0.31, 0.9), (0.43, 0.1), (0.56, 0.1), (0.635, 0.1), (0.735, 1.0), (0.93, 0.0))):
        log(w, t, k, arms)
    log(w, FOOT + 0.022, 9, 1.0)
    bridge(w)
    sign(w)
    trough(w)
    splash(w)
    legs(w)
    core(w)
    land.first(w, "people", "log", "picture", "sign", "bridge", "chain", "trough", "water", "splash", "leg", "core")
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


def by(t, side, up, back, ahead, fov=92):
    p, v, u, s = frame(t)
    return look(p + s * side + u * up - v * back, p + v * ahead, fov, u)


SHOTS = {
    "whole": look(Y * 1010 + way(TOP) * 0.36, way(TOP) * 0.12, 98, W.unit(way(TOP))),
    "drop": by(TOP + 0.012, 0, 150, 60, 330, 98),
    "splash": by(FOOT + 0.085, 60, 330, -330, -250, 96),
    "gentle": by(0.12, 200, 190, 260, 140),
    "lift": by(0.60, 380, 90, 60, 120, 92),
    "sign": look(W.unit(frame(LIFT - 0.06)[0]) * (G0 + 190) - frame(LIFT - 0.06)[3] * 300 - frame(LIFT - 0.06)[1] * 330, W.unit(frame(LIFT - 0.06)[0]) * (G0 + 170) - frame(LIFT - 0.06)[3] * 300, 84, W.unit(frame(LIFT - 0.06)[0])),
}
PARTS = {"nucleus": "Splash", "membrane": "Rigging", "cytoplasm": ("Rain", "streams"), "sky": "Trench"}
FLORA = [
    {"species": "Cattail", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dragonfly", "Space", 5), ("Firefly", "Charge", 4), ("Swallow", "Time", 4), ("Hippo", "Mass", 2))]
HIVES = []
