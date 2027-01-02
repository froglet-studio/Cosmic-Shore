"""It was like that when we came in.
"""
import math

import numpy as np

import land
import world as W

KEY = "paperplanes"
SEED = 1811
NAME = "Somebody's Turned Round"
DESCRIPTION = "The teacher is writing on the board, so every paper plane in the class is in the air at once. They bank and loop and dive over the rows of desks, each with the line of its flight dashed out behind it, and two of them are about to meet. Pick a plane and sit on its wing, or come in low over the inkwells before the teacher turns round."
ORIGIN = {
    "maker": "thirty children, one long afternoon and a whole pad of paper",
    "today": "folded paper here stands still (Paperfold, Paper Cranes)",
    "needs": "a teacher with their back to the room, for about four more seconds",
}
H = W.frame([0.40, 0.78, 0.48], [0.88, -0.47, 0.03])
A = H[:, 1]
G0 = 456.0


def _flights():
    """Closed loops over the desks: each a slow wander with one loop-the-loop put in."""
    out = []
    for k in range(9):
        n = W.fibonacci(9)[k] @ H.T
        a, b = W.tangent_pair(n)
        rng = np.random.default_rng(SEED + k)
        p1, p2 = rng.uniform(0, math.tau, 2)
        mid = 700 + 44 * (k % 5)
        pts = []
        for i in range(700):
            t = i / 700
            e = math.tau * t
            wob = 0.24 * math.sin(3 * e + p1) + 0.12 * math.sin(5 * e + p2)
            d = (a * math.cos(e) + b * math.sin(e)) * math.cos(wob) + n * math.sin(wob)
            pts.append(d * (mid + 62 * math.sin(2 * e + p2)))
        # the loop
        at = 130 + 40 * k % 300
        p, q = pts[at], pts[at + 6]
        f = W.unit(q - p)
        u = W.unit(p - f * (p @ f))
        R = 118
        loop = [p + f * (R * math.sin(s) + 14 * s) + u * R * (1 - math.cos(s)) + np.cross(f, u) * 9 * s for s in np.linspace(0, math.tau, 110)]
        shift = loop[-1] - p
        rest = [c + shift * max(0.0, 1 - (i / 120)) for i, c in enumerate(pts[at + 1:])]
        out.append(W.resample(np.array(pts[:at] + loop + rest), 8.0))
    return out


FLIGHTS = _flights()


def pose(k, i):
    """Where a plane is, which way it is going, and which way its back faces (into the turn)."""
    run = FLIGHTS[k]
    n = len(run)
    i = int(np.clip(i, 12, n - 13))
    p = run[i]
    f = W.unit(run[i + 8] - run[i - 8])
    bend = (run[i + 12] - 2 * p + run[i - 12]) / (96.0 ** 2)
    u = W.unit(W.unit(p) * 0.0035 + bend)
    u = W.unit(u - f * (u @ f))
    return p, f, u


def plane(w, p, f, u, q, hue, trim, kind):
    s = np.cross(f, u)
    P = lambda x, y, z: p + (s * x + f * y + u * z) * q
    if kind == 0:                                                # the dart
        half, long, up = 46, 190, 0.20
    elif kind == 1:                                              # the glider
        half, long, up = 84, 130, 0.12
    else:                                                        # the one that folds its nose back
        half, long, up = 62, 158, 0.28
    rows = 5
    for z in (-1, 1):
        for j in range(rows):
            y0, y1 = long * (0.5 - j / rows), long * (0.5 - (j + 1) / rows)
            f0, f1 = (j + 0.08) / rows, (j + 1) / rows
            m = 1 if j < 2 else 2
            for i in range(m):
                x0, x1 = i / m, (i + 1) / m
                xm = half * (f0 + f1) / 2 * (x0 + x1) / 2 + 3
                wide = half * (f0 + f1) / 2 / m
                sweep = half / long * (x0 + x1) / 2
                v = W.unit(f - (s * z + u * up) * sweep)
                nrm = W.unit(u - s * z * up)
                w.plate(P(z * xm, (y0 + y1) / 2, xm * up), nrm, v, (wide * 0.95 * q, 4 * q, (y0 - y1) * 0.97 * q), hue if (i + j) % 2 == 0 or kind else trim)
        if kind == 1:                                            # its wing tips turned up
            w.plate(P(z * (half - 2), -long * 0.32, half * up + 11), s, f, (22 * q, 4 * q, 44 * q), trim)
    for j in range(4):                                           # the keel you hold it by
        deep = 26 * (j + 1) / 4
        y = long * (0.34 - 0.24 * j)
        w.plate(P(0, y, -deep * 0.5 - 3), s, f, (deep * q, 4 * q, long * 0.23 * q), trim)
    if kind == 2:
        w.plate(P(0, long * 0.44, 5), u, s, (17 * q, 7 * q, 28 * q), trim)


def flights(w):
    rng = np.random.default_rng(SEED + 40)
    for k, run in enumerate(FLIGHTS):
        n = len(run)
        spots = [70 + (n - 140) * (j + 0.35 + 0.1 * (k % 3)) / 3 for j in range(3)]
        taken = []
        for j, i in enumerate(spots):
            p, f, u = pose(k, i)
            w.part = "plane"
            plane(w, p, f, u, 1.35 + 0.2 * (j == 0), W.TEAMS[(k + j) % 3], W.TEAMS[(k + j + 1) % 3] if j else W.BLUE, (k + j) % 3)
            taken.append(i)
        w.part = "dash"
        for i in range(16, n - 16, 7):
            if any(abs(i - t) < 22 for t in taken):
                continue
            nxt = min((t - i for t in taken if t > i), default=999)
            p, f, u = pose(k, i)
            w.plate(p, u, f, (7, 4, 30), W.TEAMS[(k + (taken.index(i + nxt) if nxt < 999 else 0)) % 3] if nxt < 150 else W.BLUE)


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


def desks(w):
    """In rows, or what passes for rows on a world this size."""
    n = 0
    for j, (lat, m) in enumerate(((-0.95, 7), (-0.50, 11), (-0.05, 13), (0.40, 12), (0.85, 8))):
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = o * math.cos(lat) + A * math.sin(lat)
            f = W.unit(A * math.cos(lat) - o * math.sin(lat))   # toward the board
            s = np.cross(f, d)
            g = d * (G0 - 12)
            n += 1
            hue, trim = W.TEAMS[n % 3], W.TEAMS[(n + 1) % 3]
            P = lambda x, y, z: g + s * x + f * y + d * z
            w.part = "desk"
            w.plate(P(0, 26, 52), W.unit(d - f * 0.18), s, (44, 7, 88), hue)
            w.plate(P(0, 27, 38), f, s, (18, 34, 80), W.BLUE)
            for x in (-1, 1):
                for y in (8, 45):
                    w.plate(P(36 * x, y, 16), s, d, (6, 6, 34), W.BLUE)
            w.plate(P(33, 40, 60), d, f, (10, 10, 10), trim)     # the inkwell
            w.part = "page"
            w.plate(P(-9, 24, 58 - 0.0), W.unit(d - f * 0.18), W.unit(f + s * 0.2), (24, 3, 31), W.BLUE)
            w.part = "desk"
            w.plate(P(0, -28, 28), d, s, (32, 6, 38), trim)
            w.plate(P(0, -44, 50), f, s, (24, 5, 38), trim)
            for x in (-1, 1):
                w.plate(P(15 * x, -28, 12), s, d, (5, 5, 25), W.BLUE)
            w.part = "child"
            if n % 5 == 0:                                       # up on the chair
                person(w, P(0, -28, 31), d, f, 78, hue, trim, 0.15, (2.6, 2.9))
            elif n % 5 == 3:                                     # under the desk, quite innocent
                w.plate(P(0, -4, 14), d, f, (22, 22, 34), hue)
                w.plate(P(0, -4 + 26, 14), f, d, (15, 15, 15), W.BLUE)
            else:
                up = n % 2
                w.plate(P(0, -28, 54), f, d, (26, 16, 40), trim if n % 2 else hue)
                w.plate(P(0, -26, 86), f, d, (18, 18, 19), W.BLUE)
                w.plate(P(0, -28, 98), d, f, (21, 6, 21), trim)
                for x in (-1, 1):
                    v = W.unit(d * (0.9 if up and x > 0 else -0.25) + f + s * 0.25 * x)
                    w.plate(P(15 * x, -18, 66) + v * 15, W.unit(np.cross(v, s)), v, (8, 8, 34), trim if n % 2 else hue)
                    w.plate(P(8 * x, -10, 35), d, f, (10, 10, 32), W.BLUE)


def board(w):
    """At the top of the world, and the person writing on it."""
    y = A
    a, b = H[:, 0], H[:, 2]
    B = lambda x, h, z=0.0: y * (G0 + 44 + h) + a * x + b * z
    w.part = "board"
    for i in range(9):
        for j in range(4):
            w.plate(B((i - 4) * 37, 30 + 36 * j), b, a, (34, 6, 35), W.BLUE)
    for z in (-1, 1):
        for i in range(8):
            w.plate(B((i - 3.5) * 43, 84 + 82 * z), b, a, (13, 14, 41), W.TEAMS[2])
        for j in range(4):
            w.plate(B(176 * z, 23 + 41 * j), b, y, (13, 14, 39), W.TEAMS[2])
        w.plate(B(140 * z, -24), b, y, (13, 13, 62), W.TEAMS[2])
    w.part = "chalk"                                             # what goes up
    for z in (-1, 1):
        run = [(x, 30 + 104 * (1 - ((x + 62) / 76) ** 2)) for x in np.linspace(-138, 14, 12)]
        for (x0, h0), (x1, h1) in zip(run, run[1:]):
            w.plate(B((x0 + x1) / 2 * -z, (h0 + h1) / 2, 7 * z), b, a * (x1 - x0) * -z + y * (h1 - h0), (5, 4, math.hypot(x1 - x0, h1 - h0) * 0.92), W.TEAMS[0])
        for i in range(3):
            w.plate(B(-z * (70 + 5 * i), 132 - 25 * i, 7 * z), b, a, (5, 4, 74 - 20 * i), W.TEAMS[1])
        w.plate(B(-z * 88, 40, 7 * z), b, a, (5, 4, 120), W.TEAMS[1])
        w.part = "teacher"
        c = y * (G0 - 6) + a * 60 * z + b * 52 * z
        person(w, c, y, -b * z, 150, W.TEAMS[1], W.TEAMS[0], 0.1, (2.2, 0.2))
        w.part = "chalk"


def litter(w):
    """The ones that did not fly."""
    n = 0
    for c in W.fibonacci(90) @ H.T:
        n += 1
        if abs(c @ A) > 0.93 or n % 3:
            continue
        R = 15 + 5 * (n % 4)
        t = np.linalg.qr(np.random.default_rng(n).normal(size=(3, 3)))[0]
        w.part = "ball"
        for v in W.fibonacci(9):
            v = t @ v
            s, _ = W.tangent_pair(v)
            w.plate(c * (G0 - 8 + R * 0.8) + v * R * 0.8, W.unit(v + t[0] * 0.3), s, (R * 0.95, 4, R * 0.95), W.TEAMS[n // 3 % 3])


def floor(w):
    """Ruled, like the paper: lines round the world and one margin down it."""
    m = 48
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(4, round(math.tau * r / 46))
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = o * math.cos(lat) + A * math.sin(lat)
            rule = j % 3 == 1
            margin = abs((e - 0.35 + math.pi) % math.tau - math.pi) < math.pi / n * 1.01
            w.part = "rule" if rule or margin else "paper"
            w.plate(d * (G0 - 19), d, np.cross(A, o), (29 if not rule else 12, 6, math.tau * r / n * 0.95), W.TEAMS[2] if margin else W.TEAMS[0] if rule else W.BLUE)
            if (i + 3 * j) % 8 == 0:
                w.sow(d * (G0 - 14), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    flights(w)
    board(w)
    desks(w)
    litter(w)
    floor(w)
    land.first(w, "plane", "teacher", "chalk", "child", "page", "desk", "board", "dash", "ball", "rule", "paper")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}

def wing(k, j, back, side, high, fov=84):
    run = FLIGHTS[k]
    i = 70 + (len(run) - 140) * (j + 0.35 + 0.1 * (k % 3)) / 3
    p, f, u = pose(k, i)
    return look(p - f * back + np.cross(f, u) * side + u * high, p + f * 40, fov, u)


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 1040, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "wing": wing(2, 1, 250, 150, 150),
    "board": look(A * 690 + H[:, 2] * 330 + H[:, 0] * 120, A * 570, 82, A),
    "desks": look(H @ (W.unit([1, -0.12, 0.25]) * 640), H @ (W.unit([0.8, 0.42, 0.0]) * 490), 80),
    "loop": wing(4, 1, 260, -170, 150, 88),
    "meeting": wing(6, 1, 230, 130, 60, 88),
}
PARTS = {"nucleus": "Turbine", "membrane": "Lethimoutabit", "cytoplasm": ("Mailroom", "streams"), "sky": "Balloons"}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Calla", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 5), ("Firefly", "Charge", 5), ("Hare", "Space", 4), ("Beetle", "Mass", 5))]
HIVES = []
