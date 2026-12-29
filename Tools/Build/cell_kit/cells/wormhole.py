"""There is a longer way round, and it is the only one with a view.
"""
import math

import numpy as np

import land
import world as W

KEY = "wormhole"
SEED = 1867
NAME = "Both Clocks Are Right"
DESCRIPTION = "Two short cuts have been let into the space round this world. Each one is a wide mouth that narrows to a throat and opens again on the other side of the sky, and light that comes anywhere near is bent in with you. A clock stands at every mouth, no two of them agree, and none of them is wrong. Go in at one end with the convoy, come out at the other, and look at the time."
ORIGIN = {
    "maker": "two places that would rather have been one place",
    "today": "holes here only go in (Event Horizon, Down the Plughole)",
    "needs": "space that will bend back and join up with itself, and something to hold it open",
}
H = W.frame([0.42, 0.72, 0.55], [0.88, -0.47, -0.06])
A = H[:, 1]
G0 = 456.0
MID = 806.0                                                      # how far out the middle of the way through runs
HALF = 1.27                                                      # how far each one reaches round, either side of its middle, in radians
THROAT = 84.0


def way(k, e):
    """(point, forward, outward, sideways) on the middle line of short cut k, at angle e from its middle."""
    x, y = ((H[:, 0], H[:, 1]), (-H[:, 0], H[:, 2]))[k]
    o = x * math.cos(e) + y * math.sin(e)
    f = -x * math.sin(e) + y * math.cos(e)
    return o * MID, f, o, np.cross(f, o)


def wide(e):
    """How wide it is: a throat that opens like a horn at both ends."""
    t = abs(e) / HALF
    return THROAT + 34 * t * t + 142 * max(0.0, (t - 0.45) / 0.55) ** 2.4


def wall(w):
    """The way through, drawn as anybody would draw it: hoops and lines."""
    lines = 14
    marks = [0.0]
    while marks[-1] < HALF:                                      # hoops closer together where it is narrow
        marks.append(marks[-1] + (0.050 + 0.030 * marks[-1] / HALF))
    marks = [-m for m in marks[:0:-1]] + marks
    for k in range(2):
        P = lambda e, a: way(k, e)[0] + (way(k, e)[2] * math.cos(a) + way(k, e)[3] * math.sin(a)) * wide(e)
        for n, e in enumerate(marks):
            c, f, o, s = way(k, e)
            t = e / HALF
            hue = W.TEAMS[2] if t < -0.42 else W.TEAMS[0] if t > 0.42 else W.TEAMS[1]
            m = lines * (2 if wide(e) > 150 else 1)
            w.part = "hoop"
            for i in range(m):
                a = math.tau * (i + 0.5) / m
                p, q = P(e, a - math.pi / m), P(e, a + math.pi / m)
                r = W.unit((p + q) / 2 - c)
                big = 8 + 0.045 * wide(e)
                w.plate((p + q) / 2, r, q - p, (big, 7, np.linalg.norm(q - p) * 0.95), hue)
            if n == len(marks) - 1:
                break
            e2 = marks[n + 1]
            w.part = "line"
            for i in range(lines):
                a = math.tau * i / lines
                p, q = P(e, a), P(e2, a)
                v = q - p
                r = W.unit((p + q) / 2 - way(k, (e + e2) / 2)[0])
                w.plate((p + q) / 2, r, v, (6, 5, np.linalg.norm(v) * 0.80), W.BLUE)


def rays(w):
    """Light, on its way past, being talked out of it."""
    w.part = "ray"
    for k in range(2):
        for i in range(8):
            a = math.tau * (i + 0.5) / 8
            pts = []
            for u in np.linspace(-1.36, 1.36, 150):
                e = u * HALF
                over = max(0.0, abs(u) - 1.0)
                e2 = math.copysign(min(abs(e), HALF), e)
                c, f, o, s = way(k, e2)
                turn = a + 1.5 * u
                rr = wide(e2) * 0.60 + 640 * over ** 1.15
                p = c + (o * math.cos(turn) + s * math.sin(turn)) * rr + f * math.copysign(1, u) * over * 330
                L = np.linalg.norm(p)
                p = p * min(1.0, 1105 / L) * max(1.0, 505 / (min(L, 1105)))
                pts.append(p)
            run = W.resample(np.array(pts), 46.0)
            for n in range(len(run) - 1):
                v = run[n + 1] - run[n]
                c = (run[n] + run[n + 1]) / 2
                w.plate(c, W.unit(np.cross(v, np.cross(c, v))), v, (6, 4, np.linalg.norm(v) * 0.90), W.TEAMS[(i + k) % 3] if n % 6 < 4 else W.BLUE)


def halos(w):
    """What is behind a mouth, seen all the way round it: broken rings of stars dragged out into arcs."""
    w.part = "halo"
    rng = np.random.default_rng(SEED)
    for k in range(2):
        for z in (-1, 1):
            c, f, o, s = way(k, HALF * 1.015 * z)
            for j, r in enumerate((286, 312, 336)):
                a = rng.uniform(0, 1)
                while a < math.tau:
                    long = rng.uniform(0.10, 0.42)
                    m = max(1, round(long * r / 40))
                    for i in range(m):
                        q = a + long * (i + 0.5) / m
                        d = o * math.cos(q) + s * math.sin(q)
                        p = c + d * r
                        if 480 < np.linalg.norm(p) < 1125:
                            w.plate(p, f, np.cross(f, d), (13 - 3 * j, 7, long * r / m * 0.92), W.TEAMS[1] if j != 1 else W.TEAMS[2 if z < 0 else 0])
                    a += long + rng.uniform(0.08, 0.40)


def clocks(w):
    """One at each mouth. They were set together, once."""
    for n, (k, z) in enumerate(((0, -1), (0, 1), (1, -1), (1, 1))):
        c, f, o, s = way(k, HALF * z)
        side = 1 if n % 2 else -1
        up = W.unit(c)
        face = f * z                                             # it looks out, at whoever is coming
        face = W.unit(face - up * (face @ up) * 0.6)
        x = np.cross(face, up)
        x = W.unit(x)
        up = np.cross(x, face)
        m = c + s * side * 395 + f * z * 70
        m = W.unit(m) * 850
        hue = W.TEAMS[2] if z < 0 else W.TEAMS[0]
        P = lambda r, q: m + x * r * math.sin(q) + up * r * math.cos(q)
        w.part = "clock"
        for r, cnt, wd, th, h in ((104, 26, 17, 26, hue), (84, 22, 7, 30, W.BLUE)):
            for i in range(cnt):
                q = math.tau * (i + 0.5) / cnt
                t = x * math.cos(q) - up * math.sin(q)
                w.plate(P(r, q), face, t, (wd, th, math.tau * r / cnt * 0.94), h)
        for i in range(12):
            q = math.tau * i / 12
            w.plate(P(68, q), face, x * math.sin(q) + up * math.cos(q), (10 if i % 3 == 0 else 6, 10, 19), W.TEAMS[1])
        hour, minute = ((3, 0.0), (9, 0.33), (6, 0.75), (11, 0.12))[n]
        w.part = "hand"
        for q, long, wd, lift in ((math.tau * (hour + minute) / 12, 40, 11, 9), (math.tau * minute, 62, 7, 20)):
            v = x * math.sin(q) + up * math.cos(q)
            w.plate(m + v * long * 0.5 + face * lift, face, v, (wd, 7, long), hue)
        w.part = "clock"
        for i in range(9):                                       # a back, so that it is a clock and not a hoop
            for j in range(9):
                p = m + x * (i - 4) * 21 + up * (j - 4) * 21 - face * 9
                if math.hypot(i - 4, j - 4) * 21 < 74:
                    w.plate(p, face, x, (19.5, 5, 19.5), W.BLUE)
        foot = W.unit(m)
        for h in range(5):                                       # on a post, from the ground
            w.plate(foot * (468 + 56 * h), face, foot, (15, 15, 53), hue if h % 2 else W.BLUE)


def convoy(w):
    """Five through each, nose to tail, and the first is already out."""
    w.part = "ship"
    for k in range(2):
        for i in range(6):
            e = -1.05 + 0.42 * i
            c, f, o, s = way(k, e)
            q = 0.9 * i
            u = o * math.cos(q) + s * math.sin(q)
            x = np.cross(f, u)
            hue, trim = W.TEAMS[(i + k) % 3], W.TEAMS[(i + k + 1) % 3]
            w.plate(c, u, f, (19, 14, 58), hue)
            w.plate(c + f * 40, u, f, (12, 9, 24), trim)
            w.plate(c + f * 4 + u * 12, u, f, (10, 9, 24), W.BLUE)
            for z in (-1, 1):
                v = W.unit(x * z - f * 0.7)
                w.plate(c + x * z * 25 - f * 16, u, v, (18, 5, 38), hue)
                w.plate(c + x * z * 40 - f * 27, x, f, (9, 9, 34), trim)
            w.plate(c - f * 24 + u * 16, x, W.unit(u - f * 0.6), (18, 4, 22), trim)
            for j in range(3):
                w.plate(c - f * (50 + 19 * j), u, f, (9 - 2 * j, 6 - j, 16), W.BLUE)


def long_way(w):
    """The other road between the same two doors: over the ground, past every milestone."""
    for k in range(2):
        run = []
        for i in range(260):
            t = i / 259
            e = HALF + (math.tau - 2 * HALF) * t                 # round the back
            c, f, o, s = way(k, e)
            run.append(W.unit(o + s * 0.24 * math.sin(7 * math.pi * t)) * (G0 - 10))
        run = W.resample(np.array(run), 27.0)
        w.part = "road"
        for n in range(len(run) - 1):
            v = run[n + 1] - run[n]
            c = (run[n] + run[n + 1]) / 2
            u = W.unit(c)
            s = W.unit(np.cross(u, v))
            for z in (-1, 1):
                w.plate(c + s * 13 * z, u, v, (24, 9, np.linalg.norm(v) * 0.93), W.TEAMS[2 - 2 * (n * 3 // len(run) % 2)] if n % 3 else W.BLUE)
            if n % 7 == 3:
                w.part = "stone"
                p = c + s * 42
                w.plate(p + u * 14, s, u, (17, 9, 34), W.TEAMS[1])
                w.plate(p + u * 34, u, v, (17, 7, 10), W.TEAMS[1])
                w.part = "road"
        for n in range(5, len(run) - 5, 13):                     # those who went by road
            c = run[n]
            u = W.unit(c)
            f = W.unit(run[n + 1] - run[n])
            f = W.unit(f - u * (f @ u))
            w.part = "walker"
            person(w, c + u * 4, u, f, 74, W.TEAMS[n % 3], W.TEAMS[(n + 1) % 3], 0.45, (0.5, -0.4))
            w.plate(c + u * 52 - f * 15, f, u, (24, 15, 28), W.TEAMS[(n + 2) % 3])      # with luggage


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


def ground(w):
    """The world, squared off, so that you can see where it dips under each mouth."""
    ends = [W.unit(way(k, HALF * z)[0]) for k in range(2) for z in (-1, 1)]
    m = 48
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = 4 * max(1, round(math.tau * r / 36 / 4))
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            near = max(d @ x for x in ends)
            line = j % 6 == 0
            w.part = "grid" if line else "ground"
            w.plate(d * (G0 - (15 if line else 20)), d, np.cross(A, o), (12 if line else 27, 7, math.tau * r / n * 0.94), W.TEAMS[1] if line else W.BLUE)
            if (i + 3 * j) % 6 == 0:
                w.sow(d * (G0 - 13), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    convoy(w)
    clocks(w)
    wall(w)
    rays(w)
    halos(w)
    long_way(w)
    ground(w)
    land.first(w, "ship", "hand", "clock", "hoop", "walker", "stone", "ray", "halo", "line", "road", "grid", "ground")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}

def mouth(k, e, back, out, side, ahead, fov=88):
    c, f, o, s = way(k, e)
    t = way(k, e + ahead)[0]
    z = math.copysign(1, ahead)
    return look(c - f * z * back + o * out + s * side, t, fov, o)


SHOTS = {
    "whole": look(H @ np.array([330.0, 260.0, 1010.0]), H @ np.array([90.0, 0.0, 0.0]), 92),
    "mouth": mouth(0, -HALF, 290, 60, 130, 0.35),
    "throat": mouth(0, -0.34, 30, 22, -26, 0.55, 92),
    "out": mouth(1, 0.72, 0, 40, 30, 0.6, 94),
    "clock": look(way(0, HALF)[0] + way(0, HALF)[1] * 300 + way(0, HALF)[3] * 60, way(0, HALF)[0] + way(0, HALF)[3] * 230, 84),
    "road": look(H @ (W.unit([-0.7, -0.62, 0.3]) * 640), H @ (W.unit([-1, 0.05, 0.05]) * 470), 86),
}
PARTS = {"nucleus": "Armillary", "membrane": "Swirl", "cytoplasm": ("Splinter", "streams"), "sky": "Spiral"}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Blowball", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Allium", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 6), ("Silkmoth", "Space", 4), ("Swallow", "Time", 5), ("Beetle", "Mass", 4))]
HIVES = []
