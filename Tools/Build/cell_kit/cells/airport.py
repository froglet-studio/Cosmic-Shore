"""We apologise for the delay. This is due to the late arrival of the incoming aircraft.

The incoming aircraft is behind you.
"""
import math

import numpy as np

import land
import world as W

KEY = "airport"
SEED = 1723
NAME = "Eleventh for Take-Off"
DESCRIPTION = "A round terminal with six long piers sits on top of the world, with airliners nose in at every gate, and three runways lie below it, one in each colour. On each of them somebody is climbing away, somebody is coming down the glide path behind a row of others, and a long queue waits on the taxiway for its turn, while underneath the world the late arrivals go round and round each other in a stack that nobody will let down."
ORIGIN = {
    "maker": "a timetable that was right when it was printed",
    "today": "things here fly by themselves or in a fight (Contrails, dogfights, airships)",
    "needs": "a sky with a queue in it, and lights on the ground that point the way in",
}
H = W.frame([0.36, 0.82, 0.44], [0.90, -0.24, -0.29])
G0 = 456.0
A = H[:, 1]


def deck(c, f):
    """The unit vectors of a runway: its middle, and which way it points, both from above the terminal."""
    q, e = c
    o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
    d = A * math.cos(q) + o * math.sin(q)
    return d, np.cross(A, o) * f


RUNS = [deck((1.14, math.tau * k / 3 + 0.3), 1) for k in range(3)]
HALF = 0.98                                                     # radians from the middle of a runway to its end
SIDE = 134.0                                                    # from runway to taxiway


def at(k, t, side=0.0, h=0.0):
    """(point, along, up, across toward the terminal) at angle t down runway k."""
    d, f = RUNS[k]
    u0 = d * math.cos(t) + f * math.sin(t)
    g = f * math.cos(t) - d * math.sin(t)
    r = np.cross(g, u0)
    r = r * (1 if r @ A > 0 else -1)
    u = W.unit(u0 * G0 + r * side)
    return u * (G0 + h), g, u, W.unit(r - u * (r @ u))


def plane(w, c, f, u, L, hue, trim, wheels=True):
    """An airliner with its middle at c, nose toward f, about L long."""
    f = W.unit(f)
    u = W.unit(u - f * (u @ f))
    s = np.cross(f, u)
    q = L / 100.0
    P = lambda x, y, z: c + (s * x + f * y + u * z) * q
    w.part = "plane"
    for y, r, n in ((42, 9.5, 14), (26, 13, 17), (8, 13.5, 18), (-10, 13.5, 17), (-27, 12, 16), (-43, 8, 15)):
        w.plate(P(0, y, 0 if y > -30 else 1.5), u, f, (r * q, r * q, n * q), W.BLUE if y < 40 and y > -40 else hue)
    for z in (-1, 1):
        for j in range(3):
            v = W.unit(s * z - f * 0.52)
            m = 15 + 15 * j
            w.plate(P(z * m, 8 - 0.52 * m + 2, -2 + 0.10 * m), W.unit(u - s * z * 0.1), v, ((19 - 4.5 * j) * q, 3 * q, 15.5 * q), hue)
        w.plate(P(z * 49, -16, 6), s, W.unit(u - f * 0.4), (8 * q, 2.4 * q, 10 * q), trim)
        w.plate(P(z * 21, 6, -8), u, f, (8 * q, 8 * q, 17 * q), trim)
        w.plate(P(z * 12, -45, 3), u, W.unit(s * z - f * 0.5), (9 * q, 2.5 * q, 17 * q), hue)
    for j in range(2):
        w.plate(P(0, -43 - 6 * j, 13 + 11 * j), s, W.unit(u - f * 0.5), ((17 - 5 * j) * q, 3 * q, 13 * q), trim)
    if wheels:
        for x, y in ((0, 36), (8, -4), (-8, -4)):
            w.plate(P(x, y, -13), s, u, (6 * q, 6 * q, 9 * q), trim)


def runway(w, k):
    hue, trim = W.TEAMS[k], W.TEAMS[(k + 1) % 3]
    n = 26
    for i in range(n):
        t = HALF * (2 * (i + 0.5) / n - 1)
        long = 2 * HALF * G0 / n * 0.95
        w.part = "tarmac"
        for y in (-1, 0, 1):
            p, g, u, r = at(k, t, 32 * y, -8)
            w.plate(p, u, g, (30.5, 7, long), W.BLUE)
        w.part = "paint"
        if 2 < i < n - 3 and i % 2:
            p, g, u, r = at(k, t, 0, -2)
            w.plate(p, u, g, (15, 5, 30), hue)
        if i in (0, n - 1):
            for y in range(6):
                p, g, u, r = at(k, t, 15 * y - 37.5, -2)
                w.plate(p, u, g, (10, 5, 30), hue)
        w.part = "lamp"
        for y in (-1, 1):
            p, g, u, r = at(k, t, 56 * y, -4)
            w.plate(p, u, g, (13, 12, long), hue)
            if i % 2:
                w.plate(p + u * 17, u, g, (8, 20, 8), trim)
        w.part = "taxiway"
        p, g, u, r = at(k, t, SIDE, -8)
        w.plate(p, u, g, (50, 7, long), W.BLUE)
        if i % 2 == 0:
            p, g, u, r = at(k, t, SIDE, -2)
            w.plate(p, u, g, (8, 4, 28), trim)
    w.part = "tarmac"
    for z in (-1, 1):                                            # the way across at each end
        for y in (66, 92):
            p, g, u, r = at(k, HALF * 0.95 * z, y, -8)
            w.plate(p, u, g, (24, 7, 44), W.BLUE)
    w.part = "lamp"                                              # and the lights that point the way in
    for i in range(6):
        t = -HALF - 0.055 * (i + 1)
        for y in range(-2, 3) if i in (0, 3) else (-1, 0, 1):
            p, g, u, r = at(k, t, 17 * y, 10 + 7 * i)
            w.plate(p, u, r, (8, 8, 13), hue)
        p, g, u, r = at(k, t, 0, 0)
        w.plate(p + u * (2.5 * i), g, u, (6, 6, 12 + 6 * i), W.BLUE)


def glide(t):
    """How high a plane is at t, before the runway and after it."""
    if t < -0.72:
        return 17 + 330 * (-0.72 - t) ** 1.12
    if t > 0.50:
        return 17 + 460 * (t - 0.50) ** 1.35
    return 17.0


COMING, GOING = (-0.86, -1.42, -1.86), (0.78, 1.26)


def traffic(w, k):
    hue, trim = W.TEAMS[k], W.TEAMS[(k + 2) % 3]
    for i, t in enumerate(COMING):
        p, g, u, r = at(k, t, 0, glide(t))
        q = at(k, t + 0.02, 0, glide(t + 0.02))[0]
        v = W.unit(q - p)
        plane(w, p, W.unit(v + u * 0.16), u, 196 + 8 * i, (hue, trim)[i % 2], (trim, hue)[i % 2])
    for t in GOING:
        p, g, u, r = at(k, t, 0, glide(t))
        q = at(k, t + 0.02, 0, glide(t + 0.02))[0]
        v = W.unit(q - p)
        plane(w, p, W.unit(v + u * 0.10), u, 214, hue, trim, False)
        w.part = "trail"
        for j in range(5):
            for z in (-1, 1):
                s = t - 0.21 - 0.07 * j
                a, b = at(k, s, 36 * z, glide(s) - 8)[0], at(k, s + 0.055, 36 * z, glide(s + 0.055) - 8)[0]
                w.plate((a + b) / 2, at(k, s)[2], b - a, (9, 7, np.linalg.norm(b - a)), W.BLUE if j % 2 else hue)
    n = 11 if k == 0 else 5
    for i in range(n):                                           # the queue
        t = -HALF * 0.86 + 0.170 * i if k == 0 else -HALF * 0.46 + 0.26 * i
        p, g, u, r = at(k, t, SIDE, 15)
        plane(w, p, -g, u, 76 if k == 0 else 104, W.TEAMS[(i + k) % 3], hue)


def terminal(w):
    """Round, so that every gate is the furthest one."""
    w.part = "terminal"
    for R, h, tall, m, hue in ((84, 34, 66, 14, W.BLUE), (84, 74, 11, 14, W.TEAMS[0]), (60, 96, 32, 11, W.BLUE), (60, 116, 9, 11, W.TEAMS[1])):
        for i in range(m):
            e = math.tau * i / m
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            w.plate(A * (G0 + h - 10) + o * R, o, np.cross(A, o), (tall, 7 if tall > 12 else 13, math.tau * R / m * 0.93), hue)
    for i in range(12):
        e = math.tau * i / 12
        o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
        w.plate(A * (G0 + 112) + o * 36, W.unit(A + o * 0.15), o, (17, 6, 38), W.TEAMS[0] if i % 2 else W.BLUE)
    w.part = "tower"
    for h in range(8):
        for i in range(5):
            e = math.tau * i / 5
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            w.plate(A * (G0 + 130 + 25 * h) + o * 15, o, A, (17, 5, 23.5), W.TEAMS[2] if h % 2 else W.BLUE)
    for r, h, tilt, hue in ((29, 338, -0.45, W.TEAMS[2]), (41, 362, 0.30, W.TEAMS[1]), (31, 382, 0.9, W.TEAMS[2])):
        for i in range(10):
            e = math.tau * i / 10
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            w.plate(A * (G0 + h) + o * r, W.unit(o + A * tilt), np.cross(A, o), (22, 5, math.tau * r / 10 * 0.9), hue)
    w.plate(A * (G0 + 418), H[:, 0], A, (5, 5, 54), W.BLUE)
    w.plate(A * (G0 + 408), A, H[:, 0], (9, 24, 60), W.TEAMS[0])
    for k in range(6):
        e0 = math.tau * k / 6 + 0.3 + math.tau / 12
        w.part = "pier"
        hue = W.TEAMS[k % 3]
        o = H[:, 0] * math.cos(e0) + H[:, 2] * math.sin(e0)
        s = np.cross(A, o)
        reach = 0.62
        for j in range(8):
            q = 0.215 + (reach - 0.215) * (j + 0.5) / 8
            d = A * math.cos(q) + o * math.sin(q)
            g = o * math.cos(q) - A * math.sin(q)
            long = (reach - 0.215) * G0 / 8 * 0.94
            for z in (-1, 1):
                w.plate(d * (G0 + 14) + s * 13 * z, s, g, (30, 5, long), W.BLUE if j % 2 else hue)
            w.plate(d * (G0 + 33), d, g, (34, 6, long), hue)
        for j in range(2):                                       # nose in, either side
            q = 0.40 + 0.20 * j
            d = A * math.cos(q) + o * math.sin(q)
            for z in (-1, 1):
                b = W.unit(d * G0 + s * z * 74)
                f = W.unit(-s * z + b * ((s * z) @ b))
                plane(w, b * (G0 + 14), f, b, 82, W.TEAMS[(k + j + (z > 0)) % 3], hue)
                w.part = "pier"
                e = W.unit(d * G0 + s * z * 27)
                w.plate(e * (G0 + 24), e, s, (12, 13, 25), hue)


def stack(w):
    """Hold. Descend to flight level nothing and hold."""
    c0 = -A
    for i in range(12):
        e = 0.86 * math.tau * i / 4.0
        x = 545 + 43 * i
        r = 250 + 13 * i if i < 9 else 367 - 20 * (i - 8)
        o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
        g = np.cross(A, o)
        c = c0 * x + o * r
        hue = W.TEAMS[i % 3]
        plane(w, c, g, W.unit(c0 * 1.0 - o * 0.38), 186, hue, W.TEAMS[(i + 1) % 3], False)
        w.part = "trail"
        for j in range(9):
            b = e - (0.42 + 0.135 * j)
            v = H[:, 0] * math.cos(b) + H[:, 2] * math.sin(b)
            y = x + 43 * (0.42 + 0.135 * j) / (0.86 * math.tau / 4)
            w.plate(c0 * y + v * r, c0, np.cross(A, v), (11 - 0.8 * j, 6, 0.135 * r * 0.85), hue if j % 2 == 0 else W.BLUE)


def clouds(w):
    """What everybody has to come down through. Heaps of round billows with only the outside drawn."""
    rng = np.random.default_rng(SEED)
    busy = [at(k, t, 0, glide(t))[0] for k in range(3) for t in np.arange(-1.95, 1.40, 0.08)] + [A * x for x in (600, 750, 880)]
    put = []
    w.part = "cloud"
    for d in W.fibonacci(90):
        r = rng.uniform(800, 960)
        c = d * r
        if d @ A < -0.62 or min(np.linalg.norm(c - b) for b in busy) < 235 or any(np.linalg.norm(c - q) < 420 for q in put):
            continue
        put.append(c)
        a, b = W.tangent_pair(d)
        balls = [(c + a * x + b * y + d * z, R) for x, y, z, R in ((0, 0, 16, 62), (70, 12, 0, 48), (-66, -14, 0, 50), (18, 58, -4, 44), (-14, -60, -4, 42), (112, -8, -12, 30), (-112, 10, -12, 32))]
        for q, (o, R) in enumerate(balls):
            n = round(4 * math.pi * R * R / 760)
            for v in W.fibonacci(n):
                p = o + v * R
                if v @ d < -0.35 or any(np.linalg.norm(p - o2) < R2 * 1.02 for j, (o2, R2) in enumerate(balls) if j != q):
                    continue
                s, _ = W.tangent_pair(v)
                w.plate(p, v, s, (25, 6, 25), W.BLUE)


FIELDS = W.fibonacci(130)


def ground(w):
    m = 45
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 39))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            w.part = "grass"
            f2 = np.sort(FIELDS @ d)[-2:]
            crop = int(np.argmax(FIELDS @ d)) * 7 % 5
            hedge = f2[1] - f2[0] < 0.012
            free = q > 0.75 and all(abs(np.arcsin(np.clip(d @ np.cross(*RUNS[k]), -1, 1))) * G0 > 175 or d @ RUNS[k][0] < math.cos(HALF + 0.3) for k in range(3))
            w.plate(d * (G0 - 20), d, np.cross(A, o), (29, 7, math.tau * r / n * 0.95), W.TEAMS[crop] if free and crop < 3 and not hedge else W.BLUE)
            if free and (i + 5 * j) % 4 == 0:
                w.sow(d * (G0 - 13), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    terminal(w)
    for k in range(3):
        traffic(w, k)
        runway(w, k)
    stack(w)
    clouds(w)
    ground(w)
    land.first(w, "plane", "tower", "terminal", "pier", "lamp", "paint", "trail", "cloud", "taxiway", "tarmac", "grass")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}

def down(k, t, side, h, to, th=20, tside=0, fov=84):
    return look(at(k, t, side, h)[0], at(k, to, tside, th)[0], fov, at(k, t)[2])


SHOTS = {
    "whole": {"azimuth": 150, "elevation": 40, "radius": 900, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "landing": down(0, -1.70, 150, 440, -0.8, 60),
    "queue": down(0, 1.12, 215, 95, 0.4, 20, 110),
    "gates": look(A * 610 + H[:, 0] * 290 + H[:, 2] * 90, A * 490 + H[:, 0] * 60 - H[:, 2] * 30, 84, A),
    "stack": look(-A * 640 + H[:, 0] * 600, -A * 790, 90, -A),
    "away": down(1, 0.10, -110, 70, 0.80, 130),
}
PARTS = {"nucleus": "Orrery", "membrane": "Compasses", "cytoplasm": ("Tracks", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Lupin", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Space", 5), ("Swallow", "Time", 6), ("Beetle", "Mass", 4), ("Firefly", "Charge", 5))]
HIVES = []
