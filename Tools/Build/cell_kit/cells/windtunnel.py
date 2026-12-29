"""The air stays where it is and the world goes past. No, the other way about.
"""
import math

import numpy as np

import land
import world as W

KEY = "windtunnel"
SEED = 1747
NAME = "Hold On to Your Hat"
DESCRIPTION = "One wind tunnel goes all the way round the world and joins up with itself, so that the same wind comes past again and again. Three great fans push it, a honeycomb after each combs it straight, and threads of smoke show what it does next, parting round a racing car, a cyclist and somebody with an umbrella, and going to pieces behind them. Fly with the smoke."
ORIGIN = {
    "maker": "engineers who wanted to know what the air would do, and asked it",
    "today": "wind here is weather and does as it likes (Dust Devils, Cyclone)",
    "needs": "wind you can see, straight until something is put in its way",
}
H = W.frame([0.18, 0.88, 0.44], [0.93, 0.02, -0.36])
G0 = 456.0
A = H[:, 1]
R0 = 772.0
FANS = (0.0, 1 / 3, 2 / 3)                                      # where each stretch begins, in laps
COMB, TEST = 0.052, 0.170                                       # after the fan, in laps: the honeycomb, and whatever is being tested


def at(s, x=0.0, y=0.0):
    """(point, along, sideways, up) at s laps round the tunnel, x across it and y up from its middle."""
    e = math.tau * s
    u = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
    g = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
    return u * (R0 + y) + A * x, g, A, u


def bore(s):
    """How wide the tunnel is: narrow at the test, where the wind is fastest."""
    f = (s * 3) % 1.0
    z = math.exp(-((f - 3 * TEST) / 0.17) ** 2)
    return 158.0 - 38.0 * z


def person(w, base, u, f, tall, hue, trim, stride=0.3, reach=(0.2, 0.2)):
    """Somebody, standing at base and facing f. `reach` is how far forward each arm is held, in radians from hanging down."""
    s = np.cross(u, f)
    q = tall / 100.0
    P = lambda x, y, z: base + (s * x + f * y + u * z) * q
    w.plate(P(0, 0, 60), f, u, (23 * q, 12 * q, 27 * q), hue)
    w.plate(P(0, 0, 88), f, u, (13 * q, 13 * q, 15 * q), trim)
    for x, sign in ((6.5, 1), (-6.5, -1)):
        a = stride * sign
        v = u * math.cos(a) - f * math.sin(a)
        w.plate(P(x, 0, 45) - v * 22 * q, np.cross(v, s), v, (10 * q, 10 * q, 42 * q), trim)
    for x, a in ((17, reach[0]), (-17, reach[1])):
        v = -u * math.cos(a) + f * math.sin(a)
        w.plate(P(x, 0, 73) + v * 17 * q, np.cross(v, s), v, (8 * q, 8 * q, 33 * q), hue)
    return P


def duct(w):
    m = 78
    for i in range(m):
        s = (i + 0.5) / m
        f = (s * 3) % 1.0 / 3
        R = bore(s)
        window = abs(f - TEST) < 0.045
        n = 20
        w.part = "hoop"
        for k in range(n):
            q = math.tau * (k + 0.5) / n
            if window and (i % 3 or abs(math.sin(q)) > 0.93):    # glass, so that you can see in, and get in
                continue
            if not window and i % 2 and k % 4 in (1, 2):
                continue
            o = A * math.cos(q) + at(s)[3] * math.sin(q)
            p, g, _, _ = at(s, R * math.cos(q), R * math.sin(q))
            w.plate(p, o, np.cross(g, o), (13 if i % 2 else 20, 6, math.tau * R / n * 0.9), W.TEAMS[0] if i % 2 == 0 else W.BLUE)
    w.part = "rib"
    m = 104
    for i in range(m):
        s = (i + 0.5) / m
        for k in range(6):
            q = math.tau * (k + 0.5) / 6
            a = at(i / m, (bore(i / m) + 9) * math.cos(q), (bore(i / m) + 9) * math.sin(q))[0]
            b = at((i + 1) / m, (bore((i + 1) / m) + 9) * math.cos(q), (bore((i + 1) / m) + 9) * math.sin(q))[0]
            o = A * math.cos(q) + at(s)[3] * math.sin(q)
            w.plate((a + b) / 2, o, b - a, (9, 9, np.linalg.norm(b - a) * 0.95), W.BLUE)
    w.part = "leg"                                               # it stands on its own feet
    for i in range(18):
        s = (i + 0.5) / 18
        R = bore(s)
        for z in (-1, 1):
            a, _, _, u = at(s, 92 * z, -math.sqrt(max(1.0, (R + 14) ** 2 - 92 ** 2)))
            b = W.unit(at(s, 128 * z, -200)[0]) * (G0 - 8)
            v = b - a
            L = np.linalg.norm(v)
            for h in range(4):
                w.plate(a + v * (h + 0.5) / 4, at(s)[1], v, (15, 15, L / 4 * 0.94), W.TEAMS[2] if h % 2 else W.BLUE)


def fan(w, s0, hue, trim):
    p, g, x, y = at(s0)
    w.part = "fan"
    for k in range(9):
        q = math.tau * k / 9 + s0 * 5
        o = x * math.cos(q) + y * math.sin(q)
        t = np.cross(g, o)
        for j in range(5):
            r = 42 + 23 * j
            pitch = 0.95 - 0.13 * j
            n = W.unit(g * math.cos(pitch) + t * math.sin(pitch))
            w.plate(p + o * r + t * (4 * j - 6), n, o, (34 + 3.2 * j, 5, 22.5), hue if j < 4 else trim)
    for j, r in enumerate((33, 30, 22, 11)):                     # the spinner
        n = (12, 11, 8, 4)[j]
        for k in range(n):
            q = math.tau * k / n
            o = x * math.cos(q) + y * math.sin(q)
            w.plate(p + o * r - g * (16 * j - 10), W.unit(o - g * 0.45 * j), np.cross(g, o), (16, 5, math.tau * r / n * 0.9), trim if j % 2 else hue)
    for k in range(4):                                           # and what holds the motor up
        q = math.tau * (k + 0.5) / 4
        o = x * math.cos(q) + y * math.sin(q)
        for r in (52, 91, 130):
            w.plate(p + g * 46 + o * r, np.cross(g, o), o, (26, 7, 37), W.BLUE)
    for j in range(3):
        for k in range(8):
            q = math.tau * k / 8
            o = x * math.cos(q) + y * math.sin(q)
            w.plate(p + g * (34 + 22 * j) + o * (30 - 7 * j), W.unit(o + g * 0.3 * j), g, (math.tau * (30 - 7 * j) / 8 * 0.92, 5, 21), W.BLUE)


def comb(w, s0, hue):
    """Whatever comes in, it goes out straight."""
    p, g, x, y = at(s0)
    R = bore(s0) - 9
    c = 21.0
    w.part = "comb"
    for i in range(-7, 8):
        for j in range(-7, 8):
            ox, oy = c * math.sqrt(3) * (i + 0.5 * (j % 2)), c * 1.5 * j
            for k in range(3):                                   # three walls of each cell; its neighbours bring the rest
                q = math.pi / 3 * k
                mx, my = ox + c * math.sqrt(3) / 2 * math.cos(q), oy + c * math.sqrt(3) / 2 * math.sin(q)
                if math.hypot(mx, my) > R:
                    continue
                n = x * math.cos(q) + y * math.sin(q)
                w.plate(p + x * mx + y * my, n, np.cross(g, n), (30, 3.4, c * 0.84), hue)


def smoke(w):
    """Threads of it. Straight, then round, then all over the place."""
    rng = np.random.default_rng(SEED)
    w.part = "smoke"
    rows = [(math.tau * (k + 0.5 * ring) / n, r) for ring, (n, r) in enumerate(((4, 34), (7, 70), (8, 104))) for k in range(n)]
    for t, s0 in enumerate(FANS):
        a, b = s0 + COMB + 0.008, s0 + 0.318
        for q0, r0 in rows:
            seed = rng.uniform(0, math.tau)
            pts = []
            for f in np.linspace(a, b, 170):
                z = (f - s0 - TEST)
                squeeze = bore(f) / bore(s0 + COMB)
                body = 58.0 * math.exp(-(z / 0.026) ** 2) if z < 0 else 58.0 * math.exp(-(z / 0.034) ** 2)
                r = math.hypot(r0 * squeeze, body * 1.35)
                wild = 0.0 if z < 0.016 else min(1.0, (z - 0.016) / 0.07) * math.exp(-(r0 / 88.0) ** 2)
                q = q0 + wild * 1.9 * math.sin(z * 95 + seed)
                r = r + wild * 24 * math.sin(z * 150 + 2 * seed)
                r = min(max(r, 6), bore(f) - 14)
                pts.append(at(f, r * math.cos(q), r * math.sin(q))[0])
            run = W.resample(np.array(pts), 30.0)
            for i in range(len(run) - 1):
                v = run[i + 1] - run[i]
                mid = (run[i] + run[i + 1]) / 2
                w.plate(mid, W.unit(mid - A * (mid @ A)), v, (6.5, 4.5, np.linalg.norm(v) * 0.9), W.TEAMS[1] if r0 != 66 else W.BLUE)


def stand(w, s0):
    p, g, x, y = at(s0)
    w.part = "stand"
    foot = -bore(s0) + 28
    for h in range(3):
        k = foot + (-34 - foot) * (h + 0.5) / 3
        w.plate(p + y * k, g, y, (13, 13, (-34 - foot) / 3 * 0.94), W.TEAMS[0])
    w.plate(p - y * 33, y, g, (52, 6, 92), W.TEAMS[0])
    return p - y * 29


def car(w, s0):
    b = stand(w, s0)
    _, g, x, y = at(s0)
    f = -g                                                       # nose to the wind
    hue = W.TEAMS[2]
    w.part = "subject"
    P = lambda i, j, k: b + x * i + f * j + y * k
    w.plate(P(0, 0, 12), y, f, (24, 12, 92), hue)
    w.plate(P(0, 56, 9), W.unit(y + f * 0.3), f, (15, 9, 28), hue)
    w.plate(P(0, 72, 5), y, x, (12, 4, 66), W.TEAMS[1])
    w.plate(P(0, -52, 34), W.unit(y - f * 0.2), x, (16, 4, 56), W.TEAMS[1])
    for z in (-1, 1):
        w.plate(P(25 * z, -50, 26), x, y, (20, 3, 24), W.TEAMS[1])
        w.plate(P(21 * z, -12, 13), x, f, (15, 14, 48), hue)
        for j in (42, -38):
            w.plate(P(31 * z, j, 10), x, y, (24, 13, 24), W.BLUE)
            w.plate(P(39 * z, j, 10), x, y, (10, 4, 10), hue)
    w.plate(P(0, -14, 26), y, f, (14, 14, 26), hue)
    w.plate(P(0, 6, 25), f, y, (11, 11, 12), W.TEAMS[1])


def cyclist(w, s0):
    b = stand(w, s0)
    _, g, x, y = at(s0)
    f = -g
    hue = W.TEAMS[2]
    w.part = "subject"
    P = lambda i, j, k: b + x * i + f * j + y * k
    for j in (31, -31):
        for i in range(12):
            q = math.tau * i / 12
            o = f * math.cos(q) + y * math.sin(q)
            w.plate(P(0, j, 23) + o * 20, o, np.cross(x, o), (5, 4, 10), W.TEAMS[1])
        for i in range(3):
            q = math.pi * i / 3
            w.plate(P(0, j, 23), x, f * math.cos(q) + y * math.sin(q), (2.5, 2.5, 35), W.BLUE)
    for a, c in (((-31, 23), (-2, 21)), ((-2, 21), (-13, 51)), ((-31, 23), (-13, 49)), ((-13, 48), (22, 48)), ((-2, 21), (22, 46)), ((31, 23), (22, 54))):
        u, v = P(0, *a), P(0, *c)
        w.plate((u + v) / 2, x, v - u, (4.5, 4.5, np.linalg.norm(v - u) * 0.9), hue)
    w.plate(P(0, 2, 72), W.unit(y - f * 0.25), W.unit(f + y * 0.22), (17, 11, 40), hue)
    w.plate(P(0, 31, 78), y, f, (13, 13, 14), W.TEAMS[1])
    w.plate(P(0, 21, 84), W.unit(y + f * 0.3), W.unit(f - y * 0.2), (11, 6, 20), W.TEAMS[1])
    for z in (-1, 1):
        for u, v in ((P(7 * z, -14, 60), P(7 * z, 9, 46 + 6 * z)), (P(7 * z, 9, 44 + 6 * z), P(7 * z, -2, 17 + 9 * z)), (P(9 * z, 17, 71), P(7 * z, 27, 52)), (P(7 * z, 27, 52), P(5 * z, 44, 56))):
            w.plate((u + v) / 2, x, v - u, (7, 7, np.linalg.norm(v - u) * 0.88), hue if z > 0 else W.BLUE)


def umbrella(w, s0):
    b = stand(w, s0)
    _, g, x, y = at(s0)
    f = -g
    w.part = "subject"
    v = W.unit(y * 0.93 + f * 0.36)
    person(w, b, v, W.unit(f - v * (f @ v)), 72, W.TEAMS[2], W.TEAMS[1], 0.42, (1.7, 1.5))
    c = b + y * 60 + f * 32                                      # held straight out in front
    n = W.unit(f * 0.96 + y * 0.28)
    a, d = W.tangent_pair(n)
    w.plate(c + n * 8, a, n, (3.5, 3.5, 52), W.BLUE)
    for j, (r, z, t) in enumerate(((11, 33, 0.25), (28, 27, 0.65), (43, 15, 1.1))):
        m = 8
        for i in range(m):
            q = math.tau * (i + 0.5) / m
            o = a * math.cos(q) + d * math.sin(q)
            w.plate(c + n * z + o * r, W.unit(n + o * t), np.cross(n, o), (18, 3.5, math.tau * r / m * 0.9), W.TEAMS[2] if i % 2 else W.TEAMS[1])
    h = b + y * 128 - f * 74                                     # and there it goes
    w.plate(h, W.unit(y + f * 0.6), g, (30, 4, 30), W.TEAMS[2])
    w.plate(h + W.unit(y + f * 0.6) * 10, W.unit(y + f * 0.6), g, (17, 15, 17), W.TEAMS[2])


def staff(w):
    """They have clipboards. One of them has a very long scarf."""
    for t, s0 in enumerate(FANS):
        for k in range(5):
            s = s0 + TEST + 0.03 * (k - 2)
            z = 1 if k % 2 else -1
            d = W.unit(at(s, 255 * z, 0)[0])
            f = W.unit(at(s)[0] - d * (at(s)[0] @ d))
            w.part = "staff"
            person(w, d * (G0 - 8), d, f, 84, W.TEAMS[(t + k) % 3], W.BLUE, 0.08, (1.2, 1.3))
            w.plate(d * (G0 + 48) + f * 32, W.unit(d + f * -0.5), f, (22, 3, 27), W.TEAMS[(t + k + 1) % 3])
        for z in (-1, 1):                                        # and a long desk of dials
            for k in range(-3, 4):
                d = W.unit(at(s0 + TEST + 0.024 * k, 330 * z, 0)[0])
                f = W.unit(at(s0 + TEST)[0] - d * (at(s0 + TEST)[0] @ d))
                w.part = "desk"
                w.plate(d * (G0 + 14), W.unit(d * 0.8 - f * 0.5), np.cross(d, f), (44, 34, 46), W.BLUE)
                w.plate(d * (G0 + 58) + f * 14, W.unit(-f + d * 0.2), np.cross(d, f), (44, 7, 45), W.TEAMS[(k + t) % 3])
                w.plate(d * (G0 + 58) + f * 7, W.unit(-f + d * 0.2), W.unit(np.cross(d, f) + d * (0.5 * k)), (5, 5, 28), W.TEAMS[(k + t + 1) % 3])


def ground(w):
    A = H[:, 1]
    m = 45
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 39))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            lat = abs(math.pi / 2 - q)
            w.part = "stripe" if j % 5 == 2 else "floor"
            w.plate(d * (G0 - (17 if j % 5 == 2 else 20)), d, np.cross(A, o), (29, 9 if j % 5 == 2 else 6, math.tau * r / n * 0.95), W.TEAMS[(j // 5) % 3] if j % 5 == 2 else W.BLUE)
            if lat > 0.92 and j % 5 != 2 and (i + 5 * j) % 4 == 0:
                w.sow(d * (G0 - 13), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    for k, (s0, put) in enumerate(zip(FANS, (car, cyclist, umbrella))):
        start = len(w.c)
        put(w, s0 + TEST)
        land.grow(w, start, at(s0 + TEST, 0, -62)[0], 1.55)
        fan(w, s0 + 0.004, W.TEAMS[2], W.TEAMS[0])
        comb(w, s0 + COMB, W.TEAMS[0])
    duct(w)
    smoke(w)
    staff(w)
    ground(w)
    land.first(w, "subject", "stand", "fan", "comb", "hoop", "rib", "smoke", "leg", "staff", "desk", "stripe", "floor")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}

def inside(s, x, y, ahead, tx=0, ty=-15, fov=84):
    return look(at(s, x, y)[0], at(s + ahead, tx, ty)[0], fov, at(s)[3])


SHOTS = {
    "whole": look(A * 900 + H[:, 0] * 620, A * -120 + H[:, 0] * 160, 92, H[:, 0] * -1),
    "car": inside(TEST - 0.036, 62, 52, 0.036),
    "cyclist": inside(1 / 3 + TEST - 0.028, 250, 60, 0.028, 0, -10, 76),
    "umbrella": inside(2 / 3 + TEST - 0.040, 250, 85, 0.036, 0, 10, 74),
    "fan": inside(COMB - 0.012, -30, 20, -0.04, 0, 0, 92),
    "wake": inside(1 / 3 + TEST + 0.085, 40, 70, -0.08),
}
PARTS = {"nucleus": "Windings", "membrane": "Itisthatway", "cytoplasm": ("Repairs", "streams"), "sky": "Moonrise"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Willow", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Blowball", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 6), ("Dragonfly", "Space", 5), ("Beetle", "Mass", 4), ("Firefly", "Charge", 5))]
HIVES = []
