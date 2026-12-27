"""It is not the winning.

It is the winning, though, isn't it.
"""
import math

import numpy as np

import land
import world as W

KEY = "sportsday"
SEED = 1759
NAME = "It's the Taking Part"
DESCRIPTION = "Sports day, all the way round. One running track circles the world with the hurdles, the sacks, the eggs and spoons and the last few yards of the sprint all going at once, and off it there is a tug of war, a high jump, a podium and a tea tent. Wellington boots go overhead in long arcs, bunting flaps from mast to mast, and somebody has let go of the balloons."
ORIGIN = {
    "maker": "a school with a big field and a teacher with a loud voice",
    "today": "races here are for wheels, sledges and engines (The Breakaway, Box, Box, Box)",
    "needs": "a field, a crowd, and a race where nobody is very good at it",
}
H = W.frame([0.50, 0.78, 0.37], [0.80, -0.62, 0.23])
G0 = 456.0
A = H[:, 1]
LANE = 34.0


def at(e, side=0.0, h=0.0):
    """(point, along, up, sideways) at angle e round the track, side across it."""
    o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
    g = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
    u = W.unit(o * G0 + A * side)
    return u * (G0 + h), g, u, np.cross(g, u)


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


def track(w):
    m = 76
    for i in range(m):
        e = math.tau * (i + 0.5) / m
        long = math.tau * G0 / m * 0.95
        for k in range(-2, 3):
            p, g, u, r = at(e, LANE * k, -9)
            w.part = "track"
            w.plate(p, u, g, (LANE - 5, 7, long), W.TEAMS[2] if i % 2 == 0 else W.BLUE)
        for k in range(-3, 3):
            p, g, u, r = at(e, LANE * (k + 0.5), -6)
            w.part = "line"
            w.plate(p, u, g, (4, 6, long), W.TEAMS[1] if k in (-3, 2) else W.BLUE)


def hurdles(w):
    for q in range(5):
        e = 0.18 + 0.25 * q
        for k in range(-2, 3):
            fallen = (q + k) % 4 == 3
            p, g, u, r = at(e, LANE * k, -4)
            w.part = "hurdle"
            up = W.unit(u * 0.25 - g) if fallen else u
            f = np.cross(r, up)
            for z in (-1, 1):
                w.plate(p + r * 12.5 * z + up * 16, r, up, (5, 4, 32), W.BLUE)
            w.plate(p + up * 34, f, r, (9, 4, 29), W.TEAMS[k % 3])
    for q, k in [(q, k) for q in range(2) for k in range(-2, 3)]:
        e = 0.18 + 0.25 * (0.12 + 0.52 * ((k * 2) % 5) + 2.35 * q)
        near = abs(((e - 0.18) / 0.25 + 0.5) % 1.0 - 0.5)
        leap = 40 * max(0, 1 - (near / 0.30) ** 2)
        p, g, u, r = at(e, LANE * k, -2 + leap)
        w.part = "runner"
        v = W.unit(u + g * 0.28)
        person(w, p, v, W.unit(g - v * (g @ v)), 98, W.TEAMS[(k + q) % 3], W.TEAMS[(k + q + 1) % 3], 0.85 if leap > 4 else 0.6, (1.3, -0.9))


def sacks(w):
    for i, k in enumerate((-2, 1, -1, 2, 0, -2, 1, -1, 2, 0, -2)):
        start = len(w.c)
        e = 1.72 + 0.112 * i
        hop = 22 * abs(math.sin(2.1 * i + 0.4))
        fell = i == 4
        p, g, u, r = at(e, LANE * k, -5 + (0 if fell else hop))
        v = W.unit(u * 0.22 + g) if fell else W.unit(u + g * 0.12)
        f = W.unit(g - v * (g @ v)) if not fell else -u
        s = np.cross(v, f)
        hue = W.TEAMS[i % 3]
        w.part = "sack"
        c = p + (u * 14 if fell else 0)
        for h in range(3):
            for q in range(6):
                a = math.tau * (q + 0.5) / 6
                o = f * math.cos(a) + s * math.sin(a)
                R = (13.5, 15.5, 14)[h]
                w.plate(c + v * (8 + 15 * h) + o * R, o, v, (13, 4, 14), W.TEAMS[1] if h < 2 else W.BLUE)
        w.part = "runner"
        w.plate(c + v * 57, f, v, (18, 11, 22), hue)
        w.plate(c + v * 78, f, v, (12, 12, 13), W.TEAMS[(i + 1) % 3])
        for z in (-1, 1):
            w.plate(c + v * 53 + s * 14 * z + f * 6, s, W.unit(v - f * 0.4), (6, 6, 25), hue)
        land.grow(w, start, p, 1.35)


def eggs(w):
    for i, k in enumerate((0, -2, 1, -1, 2, 0, -2, 1, -1)):
        start = len(w.c)
        e = 3.20 + 0.135 * i
        p, g, u, r = at(e, LANE * k, -5)
        hue = W.TEAMS[(i + 1) % 3]
        w.part = "runner"
        person(w, p, u, g, 76, hue, W.TEAMS[i % 3], 0.38, (1.45, 0.5))
        w.part = "egg"
        c = p + u * 53 + g * 33 + r * -12.9
        w.plate(c, u, g, (4, 3, 22), W.BLUE)
        w.plate(c + g * 16, u, g, (11, 3.5, 13), W.BLUE)
        lost = i == 2
        c = p + g * 58 + u * 4 - r * 13 if lost else c + g * 16 + u * 8
        w.plate(c, u, g, (9, 11 if not lost else 5, 9), W.TEAMS[1])
        land.grow(w, start, p, 1.35)


def sprint(w):
    """The end of it, with the tape still up."""
    for q, k in [(q, k) for q in range(2) for k in range(-2, 3)]:
        e = 5.25 + (0.30, 0.02, 0.40, 0.18, -0.14)[k + 2] - 0.34 * q
        p, g, u, r = at(e, LANE * k, -4)
        v = W.unit(u + g * 0.26)
        w.part = "runner"
        person(w, p, v, W.unit(g - v * (g @ v)), 100, W.TEAMS[(k + q) % 3], W.TEAMS[(k + q + 1) % 3], 0.75, (1.2, -1.0))
    p, g, u, r = at(5.72)
    w.part = "tape"
    for k in range(-3, 3):
        w.plate(p + r * LANE * (k + 0.5) + u * 48 + g * 5 * math.cos(1.1 * (k + 0.5)), g, r, (7, 4, LANE * 0.92), W.TEAMS[1])
    for z in (-1, 1):
        for h in range(5):
            w.plate(p + r * 112 * z + u * (16 + 40 * h), g, u, (13, 13, 38), W.TEAMS[0] if h % 2 else W.BLUE)
    for k in range(-3, 4):
        w.plate(p + u * 212 + r * 36 * k, g, r, (42, 8, 34), W.TEAMS[k % 2])
    for k in range(8):
        for j in range(2):
            w.plate(p + r * (LANE * 5 / 8 * (k - 3.5)) + g * (15 * j + 14) - u * 4, u, g, (19, 5, 13), W.TEAMS[1] if (j + k) % 2 else W.BLUE)


def tug(w, e, side, hue1, hue2):
    """Neither side has moved since lunch."""
    mid = at(e, side)[2]
    x = at(e, side)[1]
    w.part = "rope"
    pts = lambda t: W.unit(mid * math.cos(t / G0) + x * math.sin(t / G0))
    for i in range(18):
        t = -345 + 690 * (i + 0.5) / 18
        d = pts(t)
        w.plate(d * (G0 + 50), d, W.unit(pts(t + 5) - pts(t - 5)), (11, 11, 37), W.BLUE)
    w.plate(mid * (G0 + 28), x, mid, (22, 5, 30), W.TEAMS[1])
    for z, hue in ((-1, hue1), (1, hue2)):
        for k in range(6):
            d = pts(z * (70 + 50 * k))
            f = W.unit(-x * z - d * (-x * z @ d))
            v = W.unit(d - f * 0.55)                             # leaning back
            s = np.cross(d, f)
            w.part = "puller"
            person(w, d * (G0 - 7) + s * (19 if k % 2 else -19) + f * 30, v, W.unit(f - v * (f @ v)), 104, hue, W.BLUE, 0.32, (1.25, 1.35))


def boots(w):
    """The wellington boot is thrown for distance. Nobody mentioned direction."""
    rng = np.random.default_rng(SEED)
    for q in range(15):
        a = W.fibonacci(15)[q] @ H.T
        s, t = W.tangent_pair(a)
        b = W.unit(a * math.cos(1.15) + (s * math.cos(1.7 * q) + t * math.sin(1.7 * q)) * math.sin(1.15))
        n = 17
        top = 290 + 30 * (q % 4)
        P = lambda f: W.unit(a * (1 - f) + b * f) * (G0 + 30 + 4 * top * f * (1 - f))
        hue = W.TEAMS[q % 3]
        stop = 11 + q % 5
        w.part = "arc"
        for i in range(stop):
            f = (i + 0.5) / n
            v = P(f + 0.012) - P(f - 0.012)
            w.plate(P(f), W.unit(P(f)), v, (8, 7, 27), W.BLUE if i % 2 else hue)
        start = len(w.c)
        c = P((stop + 0.6) / n)
        spin = 2.3 * q
        u = W.unit(c)
        v = W.unit(P((stop + 1) / n) - P((stop - 1) / n))
        r = np.cross(v, u)
        y = u * math.cos(spin) + v * math.sin(spin)
        z = np.cross(y, r)
        w.part = "boot"
        for h in range(3):
            w.plate(c + y * (6 + 19 * h), z, y, (24 + h, 22 + h, 18), hue if h < 2 else W.TEAMS[(q + 1) % 3])
        w.plate(c + z * 13 - y * 9, y, z, (24, 15, 46), hue)
        w.plate(c + z * 12 - y * 19, y, z, (27, 6, 50), W.TEAMS[(q + 1) % 3])
        land.grow(w, start, c, 1.5)
        d = W.unit(a)
        f = W.unit(b - d * (b @ d))
        w.part = "runner"
        if abs(d @ A) > 0.30:
            person(w, d * (G0 - 8), d, f, 82, hue, W.TEAMS[(q + 2) % 3], 0.35, (2.2, -0.5))


def bunting(w):
    n = 14
    tops = []
    for i in range(n):
        e = math.tau * i / n
        for z in (-1, 1):
            p, g, u, r = at(e, 178 * z, 0)
            w.part = "mast"
            for h in range(5):
                w.plate(p + u * (16 + 40 * h), g, u, (8, 8, 38), W.TEAMS[(i + (z > 0)) % 3] if h % 2 == 0 else W.BLUE)
            w.plate(p + u * 214, u, g, (14, 14, 14), W.TEAMS[1])
            tops.append(p + u * 203)
    for i in range(n):                                           # back and forth across the track
        for a, b in ((tops[2 * i], tops[2 * i + 1]), (tops[2 * i + 1], tops[(2 * i + 2) % (2 * n)])):
            L = np.linalg.norm(b - a)
            m = round(L / 24)
            P = lambda f: a + (b - a) * f - W.unit(a + b) * (4 * 34 * f * (1 - f))
            for j in range(m):
                f = (j + 0.5) / m
                v = P(f + 0.01) - P(f - 0.01)
                d = W.unit(P(f))
                w.part = "flag"
                w.plate(P(f), d, v, (3.5, 3.5, L / m * 0.97), W.BLUE)
                w.plate(P(f) - d * 8.5, np.cross(v, d), W.unit(v), (12.5, 3, 10), W.TEAMS[(i + j) % 3])


def extras(w):
    # the podium
    p, g, u, r = at(5.9, 262)
    f = -r if (-r) @ at(5.9)[0] > 0 else r
    s = np.cross(u, f)
    w.part = "podium"
    for k, high in ((0, 44), (-1, 30), (1, 19)):
        w.plate(p + s * 41 * k + u * (high / 2 - 8), f, u, (39, 37, high), W.TEAMS[k % 3])
        w.part = "runner"
        person(w, p + s * 41 * k + u * (high - 7), u, f, 76, W.TEAMS[(k + 1) % 3], W.BLUE, 0.03, (2.9, 2.9) if k == 0 else (0.1, 0.1))
        w.part = "podium"
    # the high jump
    p, g, u, r = at(0.9, -270)
    w.part = "jump"
    for z in (-1, 1):
        for h in range(3):
            w.plate(p + g * 62 * z + u * (14 + 32 * h), r, u, (7, 7, 31), W.TEAMS[0])
    for j in range(4):
        w.plate(p + g * 29.5 * (j - 1.5) + u * 86, u, g, (6, 6, 28), W.TEAMS[1] if j % 2 else W.TEAMS[2])
    for i in range(3):
        for j in range(2):
            w.plate(p - r * (46 + 40 * j) + g * 41 * (i - 1) + u * 9, u, g, (38, 28, 39), W.TEAMS[2] if (i + j) % 2 else W.BLUE)
    v = W.unit(g * 0.96 - r * 0.2)
    w.part = "runner"
    person(w, p + u * 108 - v * 42, v, u, 82, W.TEAMS[0], W.TEAMS[1], -0.4, (2.5, 1.6))
    # the tea tent
    p, g, u, r = at(2.6, 285)
    w.part = "tent"
    for z in (-1, 1):
        for y in range(-2, 3):
            w.plate(p + r * 47 * z + g * 34 * y + u * 27, r, u, (32, 5, 62), W.TEAMS[y % 2] if z > 0 or y % 2 else W.BLUE)
            for q in range(2):
                w.plate(p + r * z * (39 - 25 * q) + g * 34 * y + u * (69 + 19 * q), W.unit(u + r * z * 0.78), g, (31, 5, 32), W.TEAMS[y % 2])
    for y in (-1, 1):
        w.plate(p + g * 28 * y + u * 12, u, g, (24, 5, 46), W.TEAMS[2])
    # and the balloons
    rng = np.random.default_rng(SEED + 1)
    for b, (e, side) in enumerate(((4.3, -250), (1.6, 230), (5.2, -240))):
        d = at(e, side)[2]
        s, t = W.tangent_pair(d)
        for i in range(13):
            h = 120 + 34 * i + rng.uniform(-10, 10)
            c = d * (G0 + h) + (s * rng.normal() + t * rng.normal()) * (16 + 0.15 * h)
            hue = W.TEAMS[(i + b) % 3]
            w.part = "balloon"
            for q in range(6):
                a = math.tau * q / 6
                o = s * math.cos(a) + t * math.sin(a)
                w.plate(c + o * 12.5 + d * 6, W.unit(o + d * 0.4), np.cross(d, o), (18, 5, 13), hue)
                w.plate(c + o * 9 - d * 9, W.unit(o - d * 0.7), np.cross(d, o), (13, 5, 9), hue)
            w.plate(c - d * 32, s, d, (2.5, 2.5, 26), W.BLUE)


def crowd(w):
    """Everybody's family."""
    rng = np.random.default_rng(SEED + 2)
    n = 0
    for z in (-1, 1):
        for i in range(74):
            e = math.tau * (i + rng.uniform(-0.25, 0.25)) / 74
            p, g, u, r = at(e, z * (134 + 11 * (i % 2)), -7)
            if abs(((e / (math.tau / 14)) + 0.5) % 1.0 - 0.5) * math.tau / 14 * G0 < 14 and i % 2:
                continue
            f = W.unit(-A * z - u * (-A * z @ u))
            w.part = "crowd"
            tall = 38 if n % 5 == 0 else rng.uniform(60, 72)
            person(w, p, u, f, tall, W.TEAMS[n % 3], W.BLUE if n % 2 else W.TEAMS[(n + 1) % 3], 0.05, (2.7, 2.6) if n % 3 == 0 else (0.15, 2.5) if n % 3 == 1 else (0.9, 0.9))
            n += 1


def ground(w):
    rings = [at(5.9, 262)[2], at(0.9, -270)[2], at(2.6, 285)[2], at(4.0, 300)[2], at(2.6, -300)[2]]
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
            side = abs(math.pi / 2 - q) * G0
            w.part = "mown" if (j // 3) % 2 and side > 200 else "grass"
            mown = w.part == "mown"
            w.plate(d * (G0 - 20), d, np.cross(A, o), (29, 7, math.tau * r / n * 0.95), W.TEAMS[0] if mown and j % 3 == 1 else W.BLUE)
            if side > 230 and max(d @ v for v in rings) < math.cos(0.25) and (i + 5 * j) % 4 == 0:
                w.sow(d * (G0 - 13), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    hurdles(w)
    sacks(w)
    eggs(w)
    sprint(w)
    tug(w, 4.0, 300, W.TEAMS[0], W.TEAMS[2])
    tug(w, 2.6, -300, W.TEAMS[1], W.TEAMS[2])
    extras(w)
    boots(w)
    bunting(w)
    crowd(w)
    track(w)
    ground(w)
    land.first(w, "egg", "rope", "runner", "hurdle", "sack", "puller", "boot", "podium", "jump", "tape", "tent", "balloon", "crowd", "mast", "flag", "arc", "line", "track", "mown", "grass")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}

def by(e, side, h, e2, side2=0, h2=40, fov=82):
    return look(at(e, side, h)[0], at(e2, side2, h2)[0], fov, at(e)[2])


SHOTS = {
    "whole": {"azimuth": 32, "elevation": 34, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "hurdles": by(0.02, 60, 95, 0.55),
    "sacks": by(1.50, -95, 105, 2.05),
    "tape": by(6.00, 40, 78, 5.50, 0, 60),
    "tug": by(4.05, 590, 190, 4.0, 300, 20, 84),
    "boots": by(1.2, 420, 300, 2.0, 160, 210, 90),
}
PARTS = {"nucleus": "SeedHead", "membrane": "PaperChains", "cytoplasm": ("Star", "clumps"), "sky": "Foothills"}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 6, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Blowball", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Allium", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Space", 6), ("Swallow", "Time", 5), ("Firefly", "Charge", 5), ("Beetle", "Mass", 4))]
HIVES = []
