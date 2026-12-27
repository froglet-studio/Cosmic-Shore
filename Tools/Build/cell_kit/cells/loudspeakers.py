"""One, two. One, two.

Can you hear me at the back?
"""
import math

import numpy as np

import land
import world as W

KEY = "loudspeakers"
SEED = 1733
NAME = "Can You Hear Me at the Back"
DESCRIPTION = "Six walls of loudspeakers stand round the world, up to four high and three across, and six more strings of them hang down from the sky in long curves. Sound rolls out of every one in rings that widen as they go, wide enough to fly through, over a crowd with its arms in the air, and one person at a desk in the middle of it all who has just been told that it is a little quiet."
ORIGIN = {
    "maker": "the second to last night of a very long tour",
    "today": "notes here are written, struck or frozen (Black Dots, Resonance, Sing the Missing One)",
    "needs": "sound with an edge, going somewhere, and somebody for it to arrive at",
}
H = W.frame([0.24, 0.80, 0.55], [0.95, -0.28, -0.01])
G0 = 456.0
A = H[:, 1]


def deck(q, e):
    """(up, away from the desk, sideways) at q from the desk, e round it."""
    o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
    d = A * math.cos(q) + o * math.sin(q)
    return d, o * math.cos(q) - A * math.sin(q), np.cross(A, o)


STACKS = [deck(1.20 if k % 2 else 1.50, math.tau * k / 6 + 0.2) for k in range(6)]
HANGS = [(1.02 if k % 2 else 1.95, math.tau * (k + 0.5) / 6 + 0.2) for k in range(6)]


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


def cone(w, c, f, u, r, hue, trim):
    """A driver set in the front of its box, r across from the middle to the rim."""
    s = np.cross(u, f)
    w.part = "cone"
    n = 10
    for i in range(n):
        e = math.tau * i / n
        o = s * math.cos(e) + u * math.sin(e)
        t = np.cross(f, o)
        w.plate(c + o * r * 0.98 + f * 4, f, t, (r * 0.20, 9, math.tau * r / n * 0.9), hue)
        w.plate(c + o * r * 0.60 - f * 5, W.unit(f - o * 0.62), t, (r * 0.52, 4, math.tau * r * 0.6 / n * 0.92), trim)
    w.plate(c - f * 6, f, u, (r * 0.44, 12, r * 0.44), hue)


def box(w, c, f, u, size, hue):
    """An open-backed cabinet: four sides."""
    s = np.cross(u, f)
    X, Z, D = size
    w.part = "box"
    for z in (-1, 1):
        w.plate(c + s * (X / 2 - 3) * z, s, u, (D, 6, Z * 0.98), hue)
        w.plate(c + u * (Z / 2 - 3) * z, u, s, (D, 6, X - 14), hue)


def wall(w, k):
    d, away, s = STACKS[k]
    f = -away                                                    # everything faces the desk
    s = np.cross(d, f)
    hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    X, Z = 106.0, 96.0
    for i in (-1, 0, 1):
        for j in range(4 if i == 0 else 3):
            c = d * (G0 + 2 + Z * (j + 0.5)) + s * X * i
            box(w, c, f, d, (X - 2, Z - 2, 62), W.BLUE if (i + j) % 2 else hue)
            big = j < 2
            if big:
                cone(w, c + f * 28, f, d, 38, hue, trim)
            else:
                cone(w, c + f * 28 + d * 17 - s * 25, f, d, 20, trim, W.BLUE)
                cone(w, c + f * 28 + d * 17 + s * 25, f, d, 20, trim, W.BLUE)
                w.part = "horn"
                for z in (-1, 1):
                    w.plate(c + f * 30 - d * (24 + 8 * z), W.unit(d * -z + f * 0.7), s, (13, 4, 74), hue)
    waves(w, d * (G0 + 170) + f * 30, W.unit(f + d * 0.50), hue, 6, 62, 24)


def waves(w, c, f, hue, n, first, grow):
    """What comes out: one hoop after another down a widening cone, each a little finer than the last."""
    a, b = W.tangent_pair(f)
    w.part = "wave"
    for k in range(n):
        R, x = first + grow * k, 78 + 72 * k
        m = max(12, round(math.tau * R / 34))
        for i in range(m):
            e = math.tau * i / m
            o = a * math.cos(e) + b * math.sin(e)
            p = c + f * x + o * R
            if G0 + 92 < np.linalg.norm(p) < 1130:
                w.plate(p, W.unit(o - f * 0.35), np.cross(f, o), (22 - 2.2 * k, 6, math.tau * R / m * 0.93), hue if k % 2 == 0 else W.BLUE)


def hang(w, k):
    """A long curved string of thin boxes, on two chains from the wall of the world."""
    q, e = HANGS[k]
    d, away, s = deck(q, e)
    f = -away if q < 1.5 else W.unit(-away)
    s = np.cross(d, f)
    hue, trim = W.TEAMS[(k + 2) % 3], W.TEAMS[k % 3]
    p = d * 1010 + f * -40
    a = 0.02
    for j in range(10):
        v = -d * math.cos(a) - f * math.sin(a)                   # down the string, curling back under
        n = f * math.cos(a) - d * math.sin(a)
        c = p + v * 17
        u = -v
        w.part = "string"
        for z in (-1, 1):
            w.plate(c + s * 56 * z, s, n, (31, 6, 56), hue)
            w.plate(c + u * 14 * z - n * 2, u, s, (50, 5, 104), hue if j % 2 else W.BLUE)
            w.plate(c + s * 30 * z + n * 22, W.unit(n - s * z * 0.45), u, (40, 5, 23), trim)
        w.plate(c + n * 16, n, s, (22, 7, 18), hue)
        p = p + v * 34.5
        a += 0.016 * (j + 1)
    w.part = "chain"
    for z in (-1, 1):
        for h in range(5):
            w.plate(d * (1026 + 24 * h) - f * 40 + s * 44 * z, s if h % 2 else f, d, (9, 4, 22), W.BLUE)
    waves(w, d * 880 + f * 24, W.unit(f - d * 0.20), trim, 5, 54, 20)


def desk(w):
    """More faders than anybody needs."""
    w.part = "desk"
    f, s = H[:, 2], H[:, 0]
    c = A * (G0 + 30)
    n = W.unit(A - f * 0.42)
    g = np.cross(n, s)
    for i in range(-4, 5):
        w.plate(c + s * 25 * i, n, g, (23, 8, 84), W.BLUE)
        w.plate(c + s * 25 * i + n * 6 + g * (22 * math.sin(1.7 * i)), n, s, (9, 8, 15), W.TEAMS[i % 3])
        for z in (-32, 34):
            w.plate(c + s * 25 * i + n * 7 + g * z, n, s, (8, 7, 8), W.TEAMS[(i + 1) % 3])
    for z in (-1, 1):
        w.plate(c + s * 119 * z - A * 14, s, f, (60, 8, 92), W.TEAMS[1])
        w.plate(c + s * 62 * z + A * 60 + f * 52, W.unit(f * -1 + A * 0.1), s, (44, 6, 70), W.TEAMS[2])
        w.plate(c + s * 62 * z + A * 22 + f * 56, f, A, (8, 8, 34), W.BLUE)
    w.part = "crowd"
    person(w, A * (G0 - 4) - f * 78, A, f, 108, W.TEAMS[0], W.TEAMS[1], 0.06, (1.2, 2.7))
    w.part = "desk"
    for z in (-1, 1):                                            # headphones
        w.plate(A * (G0 - 4 + 95) - f * 78 + s * 10 * z, s, A, (11, 6, 13), W.TEAMS[2])


def crowd(w):
    rng = np.random.default_rng(SEED)
    B = np.array([st[0] for st in STACKS])
    n = 0
    for d in W.fibonacci(470) @ H.T:
        q = math.acos(np.clip(d @ A, -1, 1))
        if not 0.42 < q < 2.35 or np.max(B @ d) > math.cos(0.36):
            continue
        d = W.unit(d + rng.normal(size=3) * 0.012)
        near = B[int(np.argmax(B @ d))]
        f = near if q > 1.55 else (near if n % 3 else A)
        f = W.unit(f - d * (f @ d))
        hue = W.TEAMS[n % 3]
        up = rng.uniform(2.4, 3.0)
        hop = 9 * rng.uniform()
        w.part = "crowd"
        person(w, d * (G0 - 8 + hop), d, f, rng.uniform(62, 80), hue, W.BLUE if n % 2 else W.TEAMS[(n + 1) % 3], 0.18, (up, up if n % 4 else 0.3))
        n += 1


def ground(w):
    """The floor, lit from underneath in rings that go out from the desk."""
    m = 45
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 40))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            d, away, s = deck(q, e)
            w.part = "floor"
            lit = j % 5 == 0
            w.plate(d * (G0 - (17 if lit else 20)), d, s, (29, 9 if lit else 6, math.tau * r / n * 0.94), W.TEAMS[(j // 5) % 3] if lit else W.BLUE)
            if q > 2.42 and not lit and (i + 3 * j) % 3 == 0:
                w.sow(d * (G0 - 13), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    desk(w)
    for k in range(6):
        wall(w, k)
        hang(w, k)
    crowd(w)
    ground(w)
    land.first(w, "cone", "desk", "string", "horn", "box", "crowd", "chain", "wave", "floor")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}

def front(k, out, side, h, th=150, fov=84):
    d, away, _ = STACKS[k]
    f = -away
    s = np.cross(d, f)
    return look(d * (G0 + h) + f * out + s * side, d * (G0 + th), fov, d)


SHOTS = {
    "whole": {"azimuth": 32, "elevation": 34, "radius": 1010, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "wall": front(1, 330, 120, 190),
    "crowd": front(3, 420, -150, 130, 190),
    "desk": look(A * 700 - H[:, 2] * 260 + H[:, 0] * 150, A * 510 + H[:, 2] * 40, 80, A),
    "hang": look(deck(0.50, HANGS[0][1] - 0.5)[0] * 690, deck(*HANGS[0])[0] * 880, 84, deck(*HANGS[0])[0]),
    "through": front(4, 520, 60, 420, 170, 90),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Filings", "cytoplasm": ("Filament", "clumps"), "sky": "Listeners"}
FLORA = [
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Allium", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 7), ("Silkmoth", "Time", 5), ("Beetle", "Mass", 4), ("Dragonfly", "Space", 4))]
HIVES = []
