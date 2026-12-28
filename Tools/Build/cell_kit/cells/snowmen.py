"""They know. Of course they know.

Look at the way they stand, with their arms out, facing the house. They have been given a hat, and a nose, and until about Thursday. Not one of them has ever
said it was not worth getting up for.
"""
import math

import numpy as np

import land
import world as W

KEY = "snowmen"
SEED = 1523
NAME = "Until About Thursday"
DESCRIPTION = "Snowmen have been built all over the world and some of them are having a snowball fight. One is still being rolled, with the track of its snowball winding away behind it, and one stood in the sun too long. Duck through the snowballs, go in at the door of the round snow house and out through the hole in its roof."
ORIGIN = {
    "maker": "a drift that remembers whoever last played in it",
    "today": "snow here falls and lies (Snowfall, Snow Globes)",
    "needs": "snow that keeps the shape it was pushed into",
}
H = W.frame([0.57, 0.61, 0.55], [0.76, -0.1, -0.64])
G0 = 456.0
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1),
                                                  (1, 1, 1), (1, 1, -1), (1, -1, 1), (1, -1, -1), (-1, 1, 1), (-1, 1, -1), (-1, -1, 1), (-1, -1, -1))]


def axes(d, t):
    a, b = W.tangent_pair(d)
    f = a * math.cos(t) + b * math.sin(t)
    return f, np.cross(d, f)


def snowball(w, c, r, up, hue, size=29.0, flat=1.0, low=-1.0):
    n = max(12, round(4 * math.pi * r * r / (size * size * 1.04)))
    a, b = W.tangent_pair(up)
    for i, q in enumerate(W.fibonacci(n)):
        if q[1] < low:
            continue
        o = a * q[0] + b * q[2] + up * q[1] * flat
        m = W.unit(a * q[0] + b * q[2] + up * q[1] / flat)
        w.plate(c + o * r, m, W.tangent_pair(m)[0], (size * 0.90, 7, size * 0.92), hue if i % 6 else W.BLUE)


def snowman(w, d, k, S, face, arms, hat=0, melt=0.0):
    """Three balls. `S` is how big, `arms` how high each arm is up, `melt` how far gone."""
    f, s = axes(d, face)
    snow, cloth, wood = W.TEAMS[1], W.TEAMS[0 if k % 3 else 2], W.TEAMS[2] if k % 2 else W.TEAMS[0]
    c = d * (G0 - 10)
    lean = W.unit(d + f * 0.05 + s * 0.35 * melt)
    r = [86 * S * (1 + 0.36 * melt), 66 * S * (1 - 0.12 * melt), 60 * S]
    flat = 1 - 0.38 * melt
    h0 = r[0] * 0.86 * flat
    h1 = h0 + r[0] * 0.80 * flat + r[1] * 0.70
    h2 = h1 + r[1] * 0.78 + r[2] * 0.66
    w.part = "snow"
    snowball(w, c + lean * h0, r[0], d, snow, flat=flat, low=-0.75)
    snowball(w, c + lean * h1, r[1], lean, snow, low=-0.72)
    head = c + lean * h2
    snowball(w, head, r[2], lean, snow, 25.0, low=-0.70)
    w.part = "face"
    F = W.unit(f - lean * (f @ lean))
    s = np.cross(lean, F)
    for i in range(4):                                           # the carrot
        w.plate(head + F * (r[2] + (12 + 24 * i) * S), lean, F, ((25 - 5.5 * i) * S, (25 - 5.5 * i) * S, 23 * S), W.TEAMS[2])
    for z in (1, -1):
        w.plate(head + W.unit(F + s * 0.42 * z + lean * 0.42) * (r[2] + 5), W.unit(F + s * 0.4 * z), lean, (19 * S, 10, 22 * S), W.TEAMS[0])
    for i in range(5):
        x = (i - 2) * 0.21
        w.plate(head + W.unit(F + s * x - lean * (0.52 - 1.5 * x * x - 0.5 * melt * (1 - 5 * x * x))) * (r[2] + 4), W.unit(F + s * x), s, (11 * S, 9, 12 * S), W.TEAMS[0])
    for i in range(3):
        q = W.unit(F + lean * (0.45 - 0.45 * i))
        w.plate(c + lean * h1 + q * (r[1] + 4), q, s, (19 * S, 10, 19 * S), W.TEAMS[0])
    w.part = "scarf"
    neck = c + lean * (h1 + r[1] * 0.86)
    n = 15
    for i in range(n):
        e = math.tau * i / n
        o = F * math.cos(e) + s * math.sin(e)
        w.plate(neck + o * 46 * S, W.unit(o + lean * 0.3), np.cross(lean, o), (25 * S, 9, math.tau * 46 * S / n * 0.95), cloth if i % 3 else W.BLUE)
    for i in range(5):                                           # and the end of it, in the wind
        g = W.unit(s - lean * (0.45 - 0.17 * i) + F * 0.15 * math.sin(2 * i))
        w.plate(neck + F * 40 * S + s * (34 + 25 * i) * S - lean * (8 + 10 * i - 2.2 * i * i) * S, W.unit(np.cross(g, F)), g, (6, 24 * S, 24 * S), cloth if i % 2 else W.BLUE)
    w.part = "arm"
    for z, up in zip((1, -1), arms):
        g = W.unit(s * z + lean * up + F * 0.15)
        a = c + lean * (h1 + 14 * S) + g * r[1] * 0.9
        for i in range(4):
            w.plate(a + g * (18 + 32 * i) * S, F, g, (9 * S, 9 * S, 31 * S), wood)
        for j in (-0.6, 0.1, 0.7):
            q = W.unit(g + lean * j)
            w.plate(a + g * 131 * S + q * 17 * S, F, q, (6 * S, 6 * S, 30 * S), wood)
    w.part = "hat"
    top = head + lean * r[2] * 0.86
    if hat == 0:                                                 # a topper
        for rad, m, wide in ((56, 14, 21), (34, 9, 21)):
            for i in range(m):
                e = math.tau * i / m
                o = F * math.cos(e) + s * math.sin(e)
                w.plate(top + o * rad * S, lean, o, (math.tau * rad * S / m * 0.9, 7, wide * S), cloth)
        for h in range(3):
            for i in range(11):
                e = math.tau * i / 11
                o = F * math.cos(e) + s * math.sin(e)
                w.plate(top + lean * (15 + 24 * h) * S + o * 37 * S, o, lean, (math.tau * 37 * S / 11 * 0.9, 6, 22.5 * S), W.BLUE if h == 0 else cloth)
        for i in range(8):
            e = math.tau * i / 8
            o = F * math.cos(e) + s * math.sin(e)
            w.plate(top + lean * 78 * S + o * 19 * S, lean, o, (math.tau * 19 * S / 8 * 0.9, 6, 32 * S), cloth)
    else:                                                        # a woolly one with a bobble
        for h in range(4):
            q = 0.25 + 0.36 * h
            rr = 52 * math.cos(q)
            m = max(6, round(math.tau * rr / 21))
            for i in range(m):
                e = math.tau * i / m
                o = F * math.cos(e) + s * math.sin(e)
                w.plate(top - lean * 14 * S + (o * rr + lean * 62 * math.sin(q)) * S, W.unit(o * math.cos(q) + lean * math.sin(q)), np.cross(lean, o), (20 * S, 8, math.tau * rr * S / m * 0.92), W.BLUE if h == 1 else cloth)
        for q in W.fibonacci(12):
            w.plate(top + lean * 62 * S + q * 14 * S, q, W.tangent_pair(q)[0], (13 * S, 6, 13 * S), W.TEAMS[2])
    if melt:                                                     # a pool, with a button in it
        w.part = "pool"
        for ring, m in ((128, 26), (152, 30)):
            for i in range(m):
                e = math.tau * i / m
                rr = ring * S * (1 + 0.16 * math.sin(3 * e) + 0.08 * math.sin(7 * e))
                q = W.unit(d * G0 + f * math.cos(e) * rr + np.cross(d, f) * math.sin(e) * rr)
                w.plate(q * (G0 + 1), q, W.unit(np.cross(d, f) * math.cos(e) - f * math.sin(e)), (22, 6, math.tau * ring * S / m * 0.93), W.TEAMS[1] if (i + ring) % 5 else W.BLUE)
    return c + lean * (h1 + 30 * S), F, s


def rolling(w, d):
    """The bottom ball of a new one, and all the snow it has not picked up yet, wound up behind it."""
    f, s = axes(d, 0.4)
    w.part = "track"
    P = []
    for t in np.linspace(0, 1, 360):
        e = math.tau * 2.35 * t
        r = (70 + 205 * (1 - t)) / G0
        P.append(d * math.cos(r) + (f * math.cos(e) + s * math.sin(e)) * math.sin(r))
    Q = W.resample(np.array(P) * (G0 + 2), 25)
    for i in range(len(Q) - 1):
        g = W.unit(Q[i + 1] - Q[i])
        m = (Q[i] + Q[i + 1]) / 2
        u = W.unit(m)
        q = np.cross(u, g)
        wide = 14 + 22 * i / len(Q)
        for z in (1, -1):
            w.plate(m + q * z * wide + u * 5, W.unit(u + q * z * 0.8), g, (15, 9, 24), W.TEAMS[1])
        w.plate(m - u * 4, u, g, (wide * 1.3, 5, 24), W.TEAMS[2])
    w.part = "snow"
    e = W.unit(Q[-1])
    snowball(w, e * (G0 + 74), 82, e, W.TEAMS[1])
    q = W.unit(e * G0 + W.unit(np.cross(d, e)) * 175)
    snowball(w, q * (G0 + 42), 50, q, W.TEAMS[1], 25.0)


def house(w, d):
    """Blocks in a spiral, a tunnel to crawl in by, and the last block left out."""
    f, s = axes(d, 2.2)
    c = d * (G0 - 14)
    R = 168.0
    w.part = "house"
    for i in range(10):
        q = 0.02 + (math.pi / 2 - 0.30) * i / 9.2
        r = R * math.cos(q)
        n = max(6, round(math.tau * r / 42))
        for j in range(n):
            e = math.tau * (j + 0.5 * (i % 2)) / n
            o = f * math.cos(e) + s * math.sin(e)
            p = c + o * r + d * R * math.sin(q)
            if math.cos(e) > 0.93 and i < 4:
                continue
            w.plate(p, W.unit(o * math.cos(q) + d * math.sin(q)), np.cross(d, o), (R * 0.152, 13, math.tau * r / n * 0.94), W.TEAMS[1] if (i + j) % 4 else W.BLUE)
    for m in range(3):
        for i in range(9):
            q = math.pi * (i + 0.5) / 9
            o = s * math.cos(q) + d * math.sin(q)
            w.plate(c + f * (182 + 36 * m) + o * 64, o, f, (math.pi * 64 / 9 * 0.94, 11, 34), W.TEAMS[0] if m == 2 else W.BLUE)
    w.part = "lamp"
    for i in range(6):
        e = math.tau * i / 6
        o = f * math.cos(e) + s * math.sin(e)
        w.plate(c + d * 34 + o * 14, o, d, (14, 4, 28), W.TEAMS[2])


def fight(w, a, b, k):
    """Everything one has thrown at the other, all still in the air."""
    da, db = W.unit(a), W.unit(b)
    ang = math.acos(np.clip(da @ db, -1, 1))
    side = W.unit(np.cross(da, db))
    w.part = "thrown"
    for i in range(9):
        t = (i + 0.7) / 9.6
        off = (0.10 * math.sin(2.4 * i + k)) * math.sin(math.pi * t)
        q = (da * math.sin((1 - t) * ang) + db * math.sin(t * ang)) / math.sin(ang)
        high = np.linalg.norm(a) * (1 - t) + np.linalg.norm(b) * t + (190 + 60 * (i % 3)) * math.sin(math.pi * t)
        c = W.unit(q + side * off) * high
        r = 21 + 4 * (i % 3)
        for n in W.fibonacci(16):
            w.plate(c + n * r, n, W.tangent_pair(n)[0], (17, 6, 17.5), W.TEAMS[1] if k % 2 else W.BLUE)
        g = W.unit(W.unit(q) - W.unit(da * math.sin((1 - t + 0.02) * ang) + db * math.sin((t - 0.02) * ang)))
        for j in range(2):
            w.plate(c - g * (r + 16 + 22 * j), W.tangent_pair(g)[0], g, (5, 5, 19 - 6 * j), W.TEAMS[2])


def pines(w):
    rng = np.random.default_rng(SEED)
    n = 0
    for d in W.fibonacci(60) @ H.T:
        if max(d @ s for s in SPOTS) > math.cos(0.40) or n >= 14:
            continue
        a, b = W.tangent_pair(d)
        tall = 120 + 70 * rng.uniform()
        w.part = "pine"
        w.plate(d * (G0 + 10), a, d, (13, 13, 34), W.TEAMS[2])
        for j in range(4):
            r = (52 - 11 * j) * tall / 150
            m = 6
            for i in range(m):
                e = math.tau * (i + 0.5 * (j % 2)) / m
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(d * (G0 + 34 + tall * 0.24 * j) + o * r * 0.62, W.unit(d + o * 0.8), W.unit(o - d * 0.8), (r * 0.60, 6, r * 0.90), W.TEAMS[0] if (i + j) % 3 else W.BLUE)
        n += 1


def ground(w):
    """Snow, with footprints going everywhere and coming back."""
    feet = []
    for i in range(14):
        a, b = SPOTS[i], SPOTS[(i * 5 + 3) % 14]
        ang = math.acos(np.clip(a @ b, -1, 1))
        if ang > 2.8 or ang < 0.2:
            continue
        m = int(ang * G0 / 38)
        for j in range(3, m - 3):
            t = j / m
            d = W.unit((a * math.sin((1 - t) * ang) + b * math.sin(t * ang)) / math.sin(ang) + np.cross(a, b) * 0.05 * math.sin(6 * t))
            g = W.unit(np.cross(np.cross(a, b), d))
            feet.append((W.unit(d + np.cross(d, g) * (0.024 if j % 2 else -0.024)), g))
    w.part = "foot"
    for d, g in feet:
        w.plate(d * (G0 + 2), d, g, (11, 5, 23), W.TEAMS[0])
    w.part = "field"
    for i, d in enumerate(W.fibonacci(1950) @ H.T):
        t = W.unit(np.cross(H[:, 1] + 0.01 * H[:, 0], d))
        h = 5 * math.sin(5 * (d @ H[:, 0]) + 2) * math.sin(6 * (d @ H[:, 2]))
        w.plate(d * (G0 - 15 + h), d, t, (28, 6, 30), W.TEAMS[1] if h > 2.6 else W.BLUE)
        if i % 41 == 0:
            w.sow(d * (G0 - 5), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 41) % 3])


def build(w):
    house(w, SPOTS[2])
    rolling(w, SPOTS[3])
    men = {}
    for k, (n, S, arms, hat, melt) in enumerate(((0, 1.45, (0.9, 0.5), 0, 0.0), (1, 1.35, (0.2, 1.0), 1, 0.0), (4, 1.25, (1.1, -0.1), 1, 0.0), (5, 1.45, (-0.5, -0.4), 0, 1.0),
                                                 (6, 0.85, (0.8, 0.8), 1, 0.0), (7, 0.95, (1.2, 0.1), 0, 0.0), (8, 0.75, (0.4, 0.9), 0, 0.0), (9, 1.0, (0.9, 0.2), 1, 0.0),
                                                 (10, 0.95, (0.1, 1.1), 0, 0.0), (11, 0.8, (0.9, 0.9), 1, 0.0), (12, 1.0, (0.6, 0.6), 0, 0.0), (13, 0.85, (1.1, 0.4), 1, 0.0))):
        men[n] = snowman(w, SPOTS[n], k, S, 0.9 * k, arms, hat, melt)[0]
    for k, (a, b) in enumerate(((0, 4), (4, 1), (7, 0), (10, 1), (9, 13))):
        fight(w, men[a] * 1.05, men[b] * 1.05, k)
    pines(w)
    ground(w)
    land.first(w, "face", "hat", "scarf", "arm", "thrown", "lamp", "snow", "house", "track", "pool", "pine", "foot", "field")


def by(n, face, u, v, h, th=190, fov=82):
    d = SPOTS[n]
    f, s = axes(d, face)
    c = d * G0
    return {"pos": (c + f * u + s * v + d * h).tolist(), "target": (c + d * th).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "man": by(0, 0.0, 480, 190, 210, 220),
    "fight": by(4, 1.8, 330, 420, 520, 300, 90),
    "melted": by(5, 2.7, 470, -150, 170, 170),
    "house": by(2, 2.2, 460, 260, 170, 70),
    "track": by(3, 0.4, 300, 260, 420, 30, 86),
}
PARTS = {"nucleus": "Druse", "membrane": "Airyinhere", "cytoplasm": ("Snowmen", "streams"), "sky": "Notwhereitwasput"}
FLORA = [
    {"species": "Blowball", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 5), ("Ram", "Mass", 3), ("Swallow", "Space", 5), ("Firefly", "Charge", 5))]
HIVES = []
