"""It was in the cupboard. It has a bar missing. It always had a bar missing.

You can do the first line of something on it, and then you get to the place where the bar is missing, and you sing that one.
"""
import math

import numpy as np

import land
import world as W

KEY = "xylophone"
SEED = 1637
NAME = "Sing the Missing One"
DESCRIPTION = "One endless xylophone winds from the top of the world to the bottom, each bar a little shorter than the last and each with its own pipe hanging underneath. Ten beaters are coming down on it, and rings of sound are lifting off the bars they have hit. Fly between the rows with the pipes on either side like organ pipes, or along the bars from the lowest note to the highest."
ORIGIN = {
    "maker": "somebody who hit two logs and noticed",
    "today": "music here is blown, plucked or wound up (Fanfare, Eighty-Eight, Music Box)",
    "needs": "a scale you can see from its shape alone",
}
H = W.frame([0.53, 0.64, 0.56], [0.82, -0.13, -0.55])
G0 = 456.0
A = H[:, 1]
TURNS = 2.55


def lie(u):
    """Which way out the keyboard lies at a share u of the way along it."""
    lat = 1.02 - 2.04 * u
    e = math.tau * TURNS * u
    return A * math.sin(lat) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(lat)


_U = np.linspace(0, 1, 2400)
_P = np.array([lie(u) for u in _U]) * 700
_L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_P, axis=0), axis=1))])


def _bars():
    """A bar an octave up is shorter by the square root of two, which is how bars work, and the gaps shrink a little too."""
    out, s, k = [], 40.0, 0
    while True:
        up = k / 34.0
        wide = 47 - 12 * up / 3
        if s + wide > _L[-1] - 30:
            return out
        u = float(np.interp(s + wide / 2, _L, _U))
        out.append((u, 236 * 2 ** (-0.40 * up * 1.35), wide, 292 * 2 ** (-0.95 * up)))
        s += wide + 9
        k += 1


BARS = _bars()
GONE = 23


def place(k):
    """Where the middle of a bar is, which way the keyboard runs there, which way is up, and which way the bar lies."""
    u, L, wide, pipe = BARS[k]
    d = W.unit(lie(u))
    t = lie(min(1, u + 0.002)) - lie(max(0, u - 0.002))
    t = W.unit(t - d * (t @ d))
    return d * (G0 + 66 + pipe), t, d, np.cross(d, t), L, wide, pipe


HITS = [4, 15, 27, 36, 47, 58, 69, 80, 91, 102]


def bars(w):
    for k in range(len(BARS)):
        c, t, d, s, L, wide, pipe = place(k)
        hue = W.TEAMS[(k // 7) % 3]
        if k == GONE:                                            # two pegs and a gap
            w.part = "peg"
            for z in (1, -1):
                w.plate(c + s * z * L * 0.28, t, d, (9, 9, 26), hue)
            continue
        w.part = "bar"
        n = max(3, round(L / 40))
        for i in range(n):
            x = (i + 0.5) / n - 0.5
            thin = 7 + 9 * abs(2 * x) ** 1.5                     # hollowed out underneath in the middle, to tune it
            w.plate(c + s * L * x, d, s, (wide * 0.95, thin, L / n * 0.96), hue if k % 7 or n < 1 else W.TEAMS[(k // 7 + 1) % 3])
        w.part = "peg"
        for z in (1, -1):
            w.plate(c + s * z * L * 0.28 + d * 12, d, t, (9, 7, 9), W.BLUE)
        w.part = "pipe"
        r = wide * 0.36
        m = max(1, round(pipe / 38))
        for j in range(m):
            for i in range(6):
                e = math.tau * i / 6
                o = t * math.cos(e) + s * math.sin(e)
                w.plate(c - d * (20 + pipe * (j + 0.5) / m) + o * r, o, d, (r * 1.08, 5, pipe / m * 0.95), W.BLUE if j or m == 1 else hue)
    w.part = "rail"
    for z in (1, -1):
        P = []
        for k in range(len(BARS)):
            c, t, d, s, L, wide, pipe = place(k)
            P.append(c + s * z * L * 0.28 - d * 15)
        P = W.resample(np.array(P), 38)
        for j in range(len(P) - 1):
            g = P[j + 1] - P[j]
            q = np.linalg.norm(g)
            m = (P[j] + P[j + 1]) / 2
            u = W.unit(m)
            g = g / q
            w.plate(m, W.unit(u - g * (u @ g)), g, (11, 11, q * 0.96), W.BLUE)
            if j % 8 == 3:
                far = np.linalg.norm(m) - G0
                n = max(1, round(far / 36))
                w.part = "leg"
                for i in range(n):
                    w.plate(u * (G0 + far * (i + 0.45) / n), g - u * (g @ u), u, (10, 10, far / n * 0.92), W.TEAMS[(j // 8) % 3])
                w.part = "rail"


def beater(w, k, n):
    """A ball of wound wool on a cane, and where it was just before."""
    c, t, d, s, L, wide, pipe = place(k)
    hue = W.TEAMS[(n + 1) % 3]
    side = 1 if n % 2 else -1
    size = 30 - 0.11 * k
    hand = c + d * 150 + s * side * 262 + t * 20
    for j, lift in enumerate((0.0, 0.24, 0.50)):
        v = c + d * (size + 13) - hand
        ax = W.unit(np.cross(v, d))
        v = v * math.cos(lift) + np.cross(ax, v) * math.sin(lift)
        if (hand + v) @ d < (c + d * (size + 12)) @ d:
            v = v * math.cos(2 * lift) - np.cross(ax, v) * math.sin(2 * lift)
        head = hand + v
        g = W.unit(v)
        if j:
            w.part = "ghost"
            for i in range(9):
                e = math.tau * i / 9
                o = np.cross(ax, g) * math.cos(e) + g * math.sin(e)
                w.plate(head + o * size, o, np.cross(ax, o), (6, 4, size * 0.62), W.BLUE)
            continue
        w.part = "beater"
        for q in W.fibonacci(26):
            w.plate(head + q * size, q, W.tangent_pair(q)[0], (size * 0.58, 6, size * 0.58), hue)
        m = 7
        far = np.linalg.norm(v) - size - 6
        for i in range(m):
            w.plate(hand + g * far * (i + 0.5) / m, ax, g, (9, 9, far / m * 0.95), W.BLUE if i else hue)


def ringing(w, k, n):
    """It goes on for longer than the hitting does."""
    c, t, d, s, L, wide, pipe = place(k)
    hue = W.TEAMS[(k // 7) % 3]
    w.part = "sound"
    for j in range(4):
        r = 58 + 43 * j
        h = 74 + 47 * j
        m = max(6, round(math.tau * r / 44))
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            o = t * math.cos(e) + s * math.sin(e)
            w.plate(c + d * h + o * r, W.unit(d * 0.7 + o), np.cross(d, o), (13 - 2.4 * j, 4, math.tau * r / m * 0.72), hue)


def ground(w):
    """The tune, written out, going the same way round. It is a very long tune."""
    D = np.array([W.unit(lie(u)) for u in np.linspace(0, 1, 700)])
    f, s = H[:, 0], H[:, 2]
    m = 56
    rng = np.random.default_rng(SEED)
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 44))
        stave = j % 11 in (1, 2, 3, 4, 5)
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = f * math.cos(e) + s * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            w.part = "floor"
            w.plate(d * (G0 - (12 if stave else 18)), d, np.cross(A, o), (9 if stave else 23.5, 6, math.tau * r / n * 0.96), W.TEAMS[(j // 11) % 3] if stave else W.BLUE)
            if not stave and (i + 5 * j) % 13 == 0:
                w.sow(d * (G0 - 10), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
    w.part = "note"
    for b in range(5):
        q0 = math.pi * (11 * b + 3.5) / m
        r = G0 * math.sin(q0)
        n = max(3, round(math.tau * r / 128))
        for i in range(n):
            e = math.tau * i / n + 0.05
            step = int(rng.integers(-3, 4))
            q = q0 + step * 0.5 * math.pi / m
            o = f * math.cos(e) + s * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            x = np.cross(A, o)
            y = np.cross(d, x)
            y = y if y @ A > 0 else -y
            hue = W.TEAMS[(b + 1) % 3]
            for z in (1, -1):
                w.plate(d * (G0 + 1) + x * 7.5 * z, d, W.unit(y + x * 0.25), (14, 8, 20), hue)
            for h in (0, 1):
                w.plate(d * (G0 + 1) + x * 13 + y * (26 + 29 * h), d, y, (5, 7, 27), hue)
            if i % 3 == 0:
                w.plate(d * (G0 + 1) + x * 25 + y * 62, d, W.unit(x - y * 0.6), (7, 7, 24), hue)


def build(w):
    n = [k for k in HITS if k < len(BARS)]
    for i, k in enumerate(n):
        beater(w, k, i)
        ringing(w, k, i)
    bars(w)
    ground(w)
    land.first(w, "bar", "beater", "peg", "pipe", "rail", "sound", "leg", "ghost", "note", "floor")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def by(k, back, side, h, ahead=5, fov=88):
    c, t, d, s, *_ = place(k)
    q = place(min(len(BARS) - 1, k + ahead))[0]
    return look(c - t * back + s * side + d * h, q, fov, d)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "along": by(8, 200, 30, 130),
    "hit": by(15, 60, 330, 190, 0, 84),
    "pipes": by(30, 60, 300, -150, 6, 92),
    "high": by(70, 220, -120, 230, 4),
    "missing": by(GONE, 130, 90, 130, 0, 82),
}
PARTS = {"nucleus": "Basalt", "membrane": "Stitches", "cytoplasm": ("Ring", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hummingbird", "Time", 6), ("Swallow", "Space", 5), ("Beetle", "Mass", 4), ("Firefly", "Charge", 5))]
HIVES = []
