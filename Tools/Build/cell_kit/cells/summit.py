"""They ask you why, and there is no good answer, so people make one up.

What it is, is that you put one foot in front and wait, and breathe, and then you put the other one. That is all there is up there. It is the only place anybody
has ever found where that is enough to be getting on with.
"""
import math

import numpy as np

import land
import world as W

KEY = "summit"
SEED = 1549
NAME = "Nobody Remembers Why"
DESCRIPTION = "Six mountains stand back to back and every one of them is being climbed. A fixed rope zigzags up each from camp to camp, lines of little flags swoop from summit to summit, and collars of cloud hang halfway up. Follow the climbers round the ridges, burst through a cloud, and run along the flags to the next top."
ORIGIN = {
    "maker": "a ground that was pushed until it stood up",
    "today": "mountains here are looked at or cut through (What the Ice Left, Slow Enough to Bend)",
    "needs": "a road up the outside with a top to it",
}
H = W.frame([0.54, 0.60, 0.59], [0.80, -0.06, -0.60])
G0 = 456.0
PEAKS = [(W.unit(H @ np.array(v, float)), tall, base) for v, tall, base in (
    ((1, 0.08, 0), 600, 250), ((-1, 0, 0.1), 520, 246), ((0, 1, 0), 560, 252), ((0.1, -1, 0), 480, 240), ((0, 0.05, 1), 540, 246), ((0, 0, -1), 610, 254))]


def axes(k):
    d = PEAKS[k][0]
    a, b = W.tangent_pair(d)
    t = 0.9 * k
    f = a * math.cos(t) + b * math.sin(t)
    return d, f, np.cross(d, f)


def out(k, e, t):
    """How far from the middle the mountain is at a share t of the way up. Four or five sharp ridges with flat faces folded in between them."""
    _, tall, base = PEAKS[k]
    m = 4 + k % 2
    fold = 1 - 2 * abs((m * (e + 0.25 * t) / math.tau + 0.3 * k) % 1 - 0.5)      # 1 in a gully, 0 on a ridge
    t = min(t, 1.0)
    return base * ((1 - t) ** 1.12 * (1.04 - 0.46 * fold) + 0.026)


def at(k, e, t, off=0.0):
    d, f, s = axes(k)
    o = f * math.cos(e) + s * math.sin(e)
    return d * (G0 - 70 + (PEAKS[k][1] + 70) * t + off * 0.35) + o * (out(k, e, t) + off)


def mountain(w, k):
    """In columns that run straight up, so that the faces stay flat. One side of every ridge is lit and the other is not."""
    d, f, s = axes(k)
    lit, shade = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    tall = PEAKS[k][1] + 70
    m = 4 + k % 2
    w.part = "rock"
    rows = round(tall / 31)
    for j in range(2, rows):
        t0, t1 = j / rows, (j + 1) / rows
        n = m * (10 if t0 < 0.36 else 6 if t0 < 0.66 else 4 if t0 < 0.84 else 2)
        for i in range(n):
            t = (t0 + t1) / 2
            turn = math.tau / m * (0.5 - 0.3 * k) - 0.25 * t     # keep a seam on every ridge and in every gully
            e0, e1 = turn + math.tau * i / n, turn + math.tau * (i + 1) / n
            p = [at(k, e, q) for e in (e0, e1) for q in (t0, t1)]
            c = sum(p) / 4
            if np.linalg.norm(c) < G0 - 12:
                continue
            u, v = (p[1] + p[3] - p[0] - p[2]) / 2, (p[2] + p[3] - p[0] - p[1]) / 2
            half = i * m * 2 // n
            snow = t > 0.68 + (0.10 if half % 2 else 0.0) - 0.05 * (i % 2)
            w.plate(c, W.unit(np.cross(v, u)), W.unit(v), (np.linalg.norm(u) * 0.96, 7, np.linalg.norm(v) * 0.95), W.BLUE if snow else lit if half % 2 else shade)


CAMPS = (0.34, 0.60)


def route(k, x):
    """Where the rope is at a share x of the climb: back and forth across one face, and then along the ridge."""
    t = 0.17 + 0.80 * x
    swing = 0.62 * max(0.0, 1 - x) ** 0.8 + 0.05
    legs = 5
    y = (x * legs) % 2
    zig = (y if y < 1 else 2 - y) * 2 - 1
    return 0.4 + 1.1 * k + zig * swing, t


def climb(w, k):
    d, f, s = axes(k)
    hue, trim = W.TEAMS[(k + 2) % 3], W.TEAMS[(k + 1) % 3]
    P = W.resample(np.array([at(k, *route(k, x), 15) for x in np.linspace(0, 1, 260)]), 26)
    w.part = "rope"
    for i in range(len(P) - 1):
        g = W.unit(P[i + 1] - P[i])
        n = W.unit(P[i] - d * (P[i] @ d))
        w.plate((P[i] + P[i + 1]) / 2, W.unit(n - g * (n @ g)), g, (6, 6, 24), hue)
    w.part = "climber"
    for i in range(4, len(P) - 3, 5):                            # one behind another, leaning into it
        p = P[i]
        n = W.unit(p - d * (p @ d))
        u = W.unit(d - n * 0.10)
        g = np.cross(u, n)
        q = p + n * 11
        w.plate(q + u * 12, n, u, (11, 9, 26), trim)
        w.plate(q + u * 32, n, u, (11, 11, 12), hue)
        w.plate(q + u * 16 + n * 10, n, u, (12, 9, 17), hue)
        for z in (1, -1):
            w.plate(q - u * 9 + g * z * 6, n, W.unit(u + g * z * 0.4), (6, 6, 19), W.BLUE)
    for m, x in enumerate(CAMPS):                                # tents on a ledge that is not really wide enough
        e, t = route(k, x)
        for z in (-1, 0, 1):
            c = at(k, e + z * 0.30, t, 27)
            n = W.unit(c - d * (c @ d))
            g = np.cross(d, n)
            w.part = "ledge"
            w.plate(c - d * 11, d, g, (32, 6, 46), W.BLUE)
            w.part = "tent"
            for y in (1, -1):
                v = W.unit(d - g * y * 0.75)
                for q in (1, -1):
                    w.plate(c + g * y * 11 + d * 17 + n * q * 12, W.unit(g * y + d * 0.75), v, (22, 4, 37), hue if (z + m) % 2 else trim)
    top = at(k, 0, 1.0)
    w.part = "flag"
    w.plate(top + d * 26, f, d, (6, 6, 62), W.BLUE)
    for i in range(3):
        w.plate(top + d * 47 + f * (12 + 19 * i) + d * 3 * math.sin(1.8 * i), s, f, (28 - 4 * i, 5, 18), hue)


def prayers(w):
    """From summit to summit, a flag every arm's length, and the wind reads them."""
    n = 0
    for i in range(6):
        for j in range(i + 1, 6):
            a, b = PEAKS[i][0], PEAKS[j][0]
            if a @ b < -0.5:
                continue
            ang = math.acos(a @ b)
            ra, rb = G0 + PEAKS[i][1] - 4, G0 + PEAKS[j][1] - 4
            P = []
            for t in np.linspace(0.03, 0.97, 80):
                q = (a * math.sin((1 - t) * ang) + b * math.sin(t * ang)) / math.sin(ang)
                P.append(q * (ra * (1 - t) + rb * t - 150 * math.sin(math.pi * t)))
            P = W.resample(np.array(P), 33)
            for m in range(len(P) - 1):
                g = W.unit(P[m + 1] - P[m])
                u = W.unit(P[m])
                u = W.unit(u - g * (u @ g))
                c = (P[m] + P[m + 1]) / 2
                w.part = "line"
                w.plate(c, u, g, (3.5, 3.5, 31), W.BLUE)
                w.part = "prayer"
                h = np.cross(u, g)
                blow = 0.55 * math.sin(0.8 * m + n)
                v = W.unit(-u + h * blow)
                w.plate(c + v * 15, np.cross(g, v), v, (22, 4, 24), W.TEAMS[(m + n) % 3])
            n += 1


def clouds(w):
    """Collars of it. From below it is the weather and from above it is the floor."""
    w.part = "cloud"
    for k in range(6):
        d, f, s = axes(k)
        for ring in range(2):
            t = (0.50, 0.30)[ring] + 0.05 * (k % 3)
            for band in range(2):
                n = 30
                for i in range(n):
                    e = math.tau * (i + 0.5 * (band % 2)) / n
                    if math.sin(2 * e + 1.3 * k + 2 * ring) < 0.25:
                        continue
                    o = f * math.cos(e) + s * math.sin(e)
                    r = PEAKS[k][2] * (1 - t) + 74 + 27 * band
                    p = d * (G0 - 70 + (PEAKS[k][1] + 70) * t - 7 * band) + o * r
                    if np.linalg.norm(p) < G0 + 40:
                        continue
                    w.plate(p, W.unit(d + o * 0.4 * band), np.cross(d, o), (24, 8, min(46, math.tau * r / n * 0.86)), W.BLUE)


def ground(w):
    """Between them, ice, cracked across the way it is going."""
    D = np.array([p[0] for p in PEAKS])
    for i, d in enumerate(W.fibonacci(2000) @ H.T):
        c = np.sort(np.arccos(np.clip(D @ d, -1, 1)))[:2] * G0
        k = int(np.argmax(D @ d))
        t = np.cross(D[k], d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else W.tangent_pair(d)[0]
        crack = abs((c[0] / 46 + 0.35 * math.sin(6 * math.atan2(d @ H[:, 0], d @ H[:, 1]))) % 1 - 0.5) < 0.14
        w.part = "ice"
        w.plate(d * (G0 - (24 if crack else 13)), d, t, (26, 5, 30), W.TEAMS[(k + 1) % 3] if crack else W.BLUE)
        if i % 23 == 0 and c[0] > 262:
            w.sow(d * (G0 - 6), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 23) % 3])


def build(w):
    for k in range(6):
        climb(w, k)
        mountain(w, k)
    prayers(w)
    clouds(w)
    ground(w)
    land.first(w, "climber", "tent", "flag", "rope", "prayer", "ledge", "rock", "line", "cloud", "ice")


def by(k, u, v, h, th=300, fov=82):
    d, f, s = axes(k)
    c = d * G0
    return {"pos": (c + f * u + s * v + d * h).tolist(), "target": (c + d * th).tolist(), "fov": fov, "up": d.tolist()}


def face(k, far, h, th, fov=82):
    e = 0.4 + 1.1 * k
    return by(k, far * math.cos(e + 0.35), far * math.sin(e + 0.35), h, th, fov)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "face": face(0, 520, 330, 270),
    "camp": face(5, 330, 330, 250, 86),
    "top": face(2, 260, 660, 480, 84),
    "flags": by(4, 60, 90, 610, 380, 96),
    "valley": {"pos": (W.unit(PEAKS[0][0] + PEAKS[2][0] + PEAKS[4][0]) * 640).tolist(), "target": (PEAKS[2][0] * 900).tolist(), "fov": 98, "up": W.unit(PEAKS[0][0] + PEAKS[2][0] + PEAKS[4][0]).tolist()},
}
PARTS = {"nucleus": "Druse", "membrane": "Contours", "cytoplasm": ("Backwardsonpurpose", "streams"), "sky": "Sayinggrace"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Lupin", "element": "Time", "count": 4, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ram", "Mass", 5), ("Crane", "Space", 5), ("Hare", "Time", 4), ("Firefly", "Charge", 4))]
HIVES = []
