"""The picture is better from the back row, or so they tell their parents.
"""
import math

import numpy as np

import land
import world as W

KEY = "drivein"
SEED = 1871
NAME = "Nobody Is Watching the Film"
DESCRIPTION = "Three screens as big as cliffs stand round this world with their backs to each other, and in front of every one the cars have parked in curved rows with their noses up. The flying saucer is on at one, a monster has got hold of a train at the next, and at the last the cowboy is riding off again. Come in along the beam from the projector, drop down between the rows, and stop at the kiosk for a bucket of popcorn bigger than your ship."
ORIGIN = {
    "maker": "a field, a bed sheet, and a man who owned a projector",
    "today": "film here is all reel and no audience (Twenty-Four a Second)",
    "needs": "a warm night, a car, and somebody to not watch it with",
}
H = W.frame([0.28, 0.90, 0.33], [0.94, -0.21, -0.26])
A = H[:, 1]
G0 = 456.0
FILMS = (
    ("....................",                                     # the saucer
     "........oooo........",
     "......oowwwwoo......",
     "..pppppppppppppppp..",
     ".pwppwppwppwppwppwp.",
     "...pppppppppppppp...",
     "........cccc........",
     ".......cccccc.......",
     "......cccccccc..oo..",
     "oo...cccccccccc.oo..",
     "oo.o.cccccccccc.ooo.",
     "ooooocccccccccccoooo"),
    ("......pppppppp......",                                     # the monster, and the train
     ".....pppppppppp.....",
     ".....pwwppppwwp.....",
     ".....pwoppppowp.....",
     ".....pppppppppp.....",
     "..pp.pwpwpwpwpp.pp..",
     ".ppp.ppwpwpwppp.ppp.",
     ".pppppppppppppppppp.",
     "..ppppppppppppppp...",
     "cccccppcccccccppcccc",
     "cwcwcppcwcwcwcppwcwc",
     "cccccccccccccccccccc"),
    ("oooooooooooooooooooo",                                     # and the sunset
     "oooooooo.pp.oooooooo",
     "ooooooo.pppp.ooooooo",
     "ooooooooo.pp.ooooooo",
     "wwwww..ppppp..wwwwww",
     "wwww.p.pppp.pp.wwwww",
     "wwwwppppppppppp.wwww",
     "wwwwwppppppppppp.www",
     "cc.ccpp.cccpp.pp.ccc",
     "cccccp.ccccp.cc.pccc",
     "cccc.pccccc.pcccp.cc",
     "cccccccccccccccccccc"),
)
PAINT = {"o": W.TEAMS[2], "p": W.TEAMS[1], "c": W.TEAMS[0], "w": W.BLUE, ".": None}


def at(e, y=0.0, h=0.0):
    """e round the world, y across toward A, h above the ground."""
    o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
    q = y / G0
    d = o * math.cos(q) + A * math.sin(q)
    return d * (G0 + h)


class Spot:
    """A flat piece of road to stand a machine on: x along the road, y across it, z up."""

    def __init__(self, e, y=0.0, turn=0.0, big=1.0):
        self.u = W.unit(at(e, y))
        go = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
        ac = np.cross(self.u, go)
        self.x = go * math.cos(turn) + ac * math.sin(turn)
        self.y = np.cross(self.u, self.x)
        self.o = self.u * (G0 - 8)
        self.q = big

    def __call__(self, x, y, z):
        return self.o + (self.x * x + self.y * y + self.u * z) * self.q

    def d(self, x, y, z):
        return self.x * x + self.y * y + self.u * z

    def box(self, w, c, size, hue, tip=0.0):
        """A box with its long side along x, tipped nose up by `tip`: a prism to each of its layers."""
        x, y, z = c
        lx, ly, lz = size
        v = self.d(math.cos(tip), 0, math.sin(tip))
        n = self.d(-math.sin(tip), 0, math.cos(tip))
        w.plate(self(x, y, z), n, v, (ly * self.q, lz * self.q, lx * self.q), hue)

    def bar(self, w, a, b, wide, hue, thick=None):
        p, q = self(*a), self(*b)
        v = q - p
        n = W.unit(np.cross(v, self.y)) if np.linalg.norm(np.cross(v, self.y)) > 1e-6 else self.u
        w.plate((p + q) / 2, n, v, (wide * self.q, (thick or wide) * self.q, np.linalg.norm(v) * 0.96), hue)


START = [math.tau * k / 3 for k in range(3)]


class Screen:
    """x across it as the audience sees it, y up, z out toward them."""

    def __init__(self, k):
        self.e = START[k]
        self.u = W.unit(at(self.e))
        self.z = H[:, 2] * math.cos(self.e) - H[:, 0] * math.sin(self.e)
        self.x = np.cross(self.u, self.z)
        self.o = self.u * (G0 + 62)

    def __call__(self, x, y, z=0.0):
        """Bent a little round the audience."""
        return self.o + self.x * x + self.u * y + self.z * (z + 62 * (x / 270) ** 2)

    def out(self, x):
        return W.unit(self.z - self.x * 124 * x / 270 ** 2)


def screens(w):
    for k in range(3):
        s = Screen(k)
        nx, ny, sx, sy = 20, 12, 26.0, 25.0
        w.part = "film"
        for j in range(ny):
            for i in range(nx):
                x, y = (i - nx / 2 + 0.5) * sx, (ny - 1 - j + 0.5) * sy + 12
                hue = PAINT[FILMS[k][j][i]]
                n = s.out(x)
                w.plate(s(x, y), n, np.cross(s.u, n), (sy * 0.93, 10 if hue not in (None, W.BLUE) else 5, sx * 0.93), W.BLUE if hue is None else hue)
        w.part = "frame"
        for i in range(12):
            x = (i - 5.5) * nx * sx / 12
            for y in (2, ny * sy + 22):
                w.plate(s(x, y, 2), s.out(x), np.cross(s.u, s.out(x)), (13, 17, nx * sx / 12 * 0.95), W.TEAMS[(k + 2) % 3])
        for z in (-1, 1):
            for j in range(7):
                x = z * (nx * sx / 2 + 9)
                w.plate(s(x, 12 + (j + 0.5) * ny * sy / 7, 2), s.out(x), s.u, (14, 17, ny * sy / 7 * 0.95), W.TEAMS[(k + 2) % 3])
        for i in range(5):                                       # what holds it up
            x = (i - 2) * 112
            for h in range(2):
                w.plate(s(x, -20 - 40 * h - 0.0012 * x * x, -8), s.z, s.u, (13, 13, 38), W.BLUE)
            a, b = s(x, 215, -14), s(x, -70, -150)
            for h in range(5 if abs(i - 2) == 2 else 0):
                c = a + (b - a) * (h + 0.5) / 5
                if np.linalg.norm(c) > G0 - 6:
                    w.plate(c, np.cross(s.x, b - a), b - a, (12, 12, np.linalg.norm(b - a) / 5 * 0.94), W.TEAMS[(k + 2) % 3])


def car(w, s, hue, trim, kind):
    w.part = "car"
    tip = 0.17
    for x in (-27, 27):
        for z in (-1, 1):
            w.plate(s(x, 21 * z, 10 + (8 if x > 0 else 0)), s.d(0, 1, 0), s.d(1, 0, 0), (14 * s.q, 9 * s.q, 14 * s.q), W.BLUE)
    s.box(w, (0, 0, 26), (96, 46, 15), hue, tip)
    if kind == 0:                                                # an open one
        s.box(w, (-24, 0, 37), (10, 40, 15), trim, tip)
        w.plate(s(16, 0, 45), s.d(0.75, 0, 0.66), s.d(0, 1, 0), (18 * s.q, 3 * s.q, 40 * s.q), W.BLUE)
        for z in (-1, 1):
            s.box(w, (-10, 10 * z, 44), (11, 13, 22), W.TEAMS[2] if z > 0 else W.TEAMS[1])
            s.box(w, (-10, 9 * z, 61), (10, 10, 11), W.BLUE)
    else:
        s.box(w, (-8, 0, 41), (48, 40, 13), W.BLUE, tip)
        s.box(w, (-8, 0, 52), (42, 38, 6), hue, tip)
    for z in (-1, 1):                                            # fins, for no reason
        w.plate(s(-42, 20 * z, 32), s.d(0, 1, 0), s.d(1, 0, -0.35), (17 * s.q, 5 * s.q, 30 * s.q), trim)
        s.box(w, (50, 15 * z, 36), (5, 10, 9), trim, tip)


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


def audience(w):
    rng = np.random.default_rng(SEED)
    n = 0
    for k in range(3):
        for r in range(4):
            half = 2 + (r + 1) // 2
            for i in range(-half, half + 1):
                y = i * 122 + (61 if r % 2 else 0)
                e = START[k] + 0.56 + 0.28 * r - 0.055 * (y / 200) ** 2
                if abs(y) > 330:
                    continue
                n += 1
                if n % 9 == 4:
                    continue                                     # went for popcorn
                aim = math.atan2(-y * 0.8, -(e - START[k]) * G0)
                s = Spot(e, y, aim, 1.08)
                w.part = "ramp"
                w.plate(s(30, 0, 5), s.d(-0.2, 0, 1), s.d(0, 1, 0), (32, 9, 66), W.BLUE)
                hue, trim = W.TEAMS[n % 3], W.TEAMS[(n + 1 + n // 3 % 2) % 3]
                car(w, s, hue, trim, 0 if n % 3 == 0 else 1)
                w.part = "post"
                p = s(8, 44, 0)
                w.plate(p + s.u * 22, s.x, s.u, (5, 5, 40), W.BLUE)
                w.plate(p + s.u * 46, s.x, s.u, (13, 11, 13), W.TEAMS[2])
                if n % 7 == 2:                                   # on the roof, for the view
                    w.part = "viewer"
                    c = s(-8, 0, 58)
                    f = s.x
                    w.plate(c + s.u * 16, f, s.u, (22, 12, 26), trim)
                    w.plate(c + s.u * 36, f, s.u, (12, 12, 12), W.BLUE)
                    for z in (-1, 1):
                        w.plate(c + f * 17 + s.y * 6 * z + s.u * 5, s.u, f, (8, 8, 28), hue)


def projectors(w):
    """A hut at the back of each field, and the beam."""
    for k in range(3):
        e = START[k] + 1.62
        s = Spot(e, 0, math.pi, 1.0)
        w.part = "hut"
        for h in range(3):
            for z in (-1, 1):
                s.box(w, (0, 34 * z, 12 + 25 * h), (84, 7, 23), W.TEAMS[k])
                w.plate(s(42 * z, 0, 12 + 25 * h), s.d(1, 0, 0), s.d(0, 1, 0), (23, 7, 60), W.TEAMS[k] if h != 2 or z < 0 else W.BLUE)
        for z in (-1, 1):
            w.plate(s(0, 22 * z, 92), s.d(0, 0.35 * z, 1), s.d(1, 0, 0), (50, 7, 98), W.TEAMS[(k + 1) % 3])
        for z in (-1, 1):                                        # two reels on the roof
            for i in range(10):
                q = math.tau * i / 10
                w.plate(s(26 * z + 22 * math.cos(q), 0, 126 + 22 * math.sin(q)), s.d(0, 1, 0), s.d(-math.sin(q), 0, math.cos(q)), (9, 12, 13), W.TEAMS[(k + 2) % 3])
        S = Screen(k)
        lens = s(52, 0, 66)
        w.part = "beam"
        goal = [S(x, y, 14) for x, y in ((-250, 20), (-85, 14), (85, 14), (250, 20), (250, 165), (250, 306), (85, 312), (-85, 312), (-250, 306), (-250, 165))]
        for g in goal:
            v = g - lens
            L = np.linalg.norm(v)
            m = round(L / 52)
            for i in range(1, m):
                c = lens + v * (i + 0.5) / m
                f = i / m
                w.plate(c, W.unit(np.cross(v, np.cross(c, v))), v, (2.5 + 6 * f, 2.5 + 2 * f, L / m * (0.90 if i % 2 else 0.55)), W.BLUE if i % 3 else W.TEAMS[(k + 2) % 3])


def kiosk(w):
    """At the top of the world. The queue is for the lavatories."""
    a, b = H[:, 0], H[:, 2]
    c = A * (G0 - 12)
    P = lambda x, y, z: c + a * x + b * y + A * z
    w.part = "kiosk"
    for h in range(3):                                           # an eight sided hut with a counter all round
        for i in range(8):
            q = math.tau * (i + 0.5) / 8
            o = a * math.cos(q) + b * math.sin(q)
            w.plate(c + o * 84 + A * (16 + 28 * h), o, np.cross(A, o), (26, 7, 62), W.BLUE if h == 1 else W.TEAMS[0])
            if h == 1:
                w.plate(c + o * 98 + A * 32, A, np.cross(A, o), (24, 5, 68), W.TEAMS[2])
    for i in range(16):
        q = math.tau * (i + 0.5) / 16
        o = a * math.cos(q) + b * math.sin(q)
        w.plate(c + o * 84 + A * 104, W.unit(A + o * 0.45), W.unit(o - A * 0.45), (31, 6, 72), W.TEAMS[2] if i % 2 else W.BLUE)
    # the bucket
    w.part = "bucket"
    for h in range(4):
        r = 52 + 7.5 * h
        for i in range(14):
            q = math.tau * (i + 0.5) / 14
            o = a * math.cos(q) + b * math.sin(q)
            w.plate(c + o * r + A * (146 + 38 * h), W.unit(o - A * 0.2), A + o * 0.2, (math.tau * r / 14 * 0.92, 6, 36), W.TEAMS[2] if i % 2 else W.BLUE)
    w.part = "corn"
    rng = np.random.default_rng(SEED + 1)
    for i, d in enumerate(W.fibonacci(70)):
        if d[1] < 0.05:
            continue
        v = a * d[0] + b * d[2] + A * d[1]
        p = c + A * 282 + v * np.array([66, 66, 66]) * (1 + 0.12 * math.sin(3.3 * i))
        for j in range(3):
            t = W.unit(v + W.unit(rng.normal(size=3)) * 0.7)
            s, _ = W.tangent_pair(t)
            w.plate(p + W.unit(rng.normal(size=3)) * 8, t, s, (13, 8, 14), W.TEAMS[1] if (i + j) % 3 == 0 else W.BLUE)
    for i in range(9):                                           # some of it got away
        q = 0.7 * i
        p = c + (a * math.cos(q) + b * math.sin(q)) * (110 + 22 * (i % 4)) + A * (330 - 26 * (i % 5))
        t = W.unit(rng.normal(size=3))
        s, u = W.tangent_pair(t)
        w.plate(p, t, s, (17, 12, 17), W.TEAMS[1])
        w.plate(p + t * 13, u, s, (12, 10, 12), W.BLUE)
    w.part = "viewer"
    for i in range(11):
        q = 0.35 + 0.115 * i
        r = 168 + 9 * i
        p = A * math.cos(r / G0) + (a * math.cos(q * 2) + b * math.sin(q * 2)) * math.sin(r / G0)
        f = c - p * G0
        f = W.unit(f - p * (f @ p))
        person(w, p * (G0 - 12), p, f, 74, W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3], 0.12, (0.3, 0.8 if i % 2 else 0.2))


def sign(w):
    """At the bottom of the world, an arrow with lamps all round it, so that you cannot miss the turning."""
    c = -A * (G0 + 230)
    x, n = H[:, 0], H[:, 2]
    u = -A
    w.part = "sign"
    out = [(-190, -52), (60, -52), (60, -118), (196, 0), (60, 118), (60, 52), (-190, 52)]
    for (x0, y0), (x1, y1) in zip(out, out[1:] + out[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        m = max(1, round(L / 32))
        for i in range(m):
            f = (i + 0.5) / m
            p = c + x * (x0 + (x1 - x0) * f) + u * (y0 + (y1 - y0) * f)
            w.plate(p, n, x * (x1 - x0) + u * (y1 - y0), (13, 24, L / m * 0.94), W.TEAMS[2])
            for z in (-1, 1):
                w.plate(p + n * 19 * z, n, x * (x1 - x0) + u * (y1 - y0), (11, 11, 11), W.TEAMS[0] if i % 2 else W.TEAMS[1])
    for i in range(7):
        for j in range(3):
            w.plate(c + x * (-162 + 35 * i) + u * (j - 1) * 31, n, x, (28, 8, 32), W.TEAMS[1])
    for i in range(3):
        for j in range(5 - 2 * i):
            w.plate(c + x * (82 + 31 * i) + u * (j - 2 + i) * 31, n, u, (28, 8, 28), W.TEAMS[1])
    w.part = "post"
    for z in (-1, 1):
        for h in range(4):
            w.plate(-A * (G0 - 4 + 44 * h) + x * (-60 + 92 * z), n, u, (14, 14, 42), W.BLUE)


def ground(w):
    """Gravel, with the rows marked out."""
    m = 48
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = 3 * max(2, round(math.tau * r / 40 / 3))
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            y = (math.pi / 2 - q) * G0
            f = ((e % (math.tau / 3)) - 0.445 + 0.055 * (y / 200) ** 2) / 0.28
            row = abs(y) < 350 and 0 < f < 4.2 and abs(f - round(f)) * 0.28 * G0 < 19
            w.part = "row" if row else "gravel"
            w.plate(d * (G0 - 18), d, np.cross(A, o), (28, 6, math.tau * r / n * 0.94), W.TEAMS[1] if row else W.BLUE)
            if not row and abs(y) > 330 and (i + 3 * j) % 4 == 0:
                w.sow(d * (G0 - 12), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    screens(w)
    audience(w)
    projectors(w)
    kiosk(w)
    sign(w)
    ground(w)
    land.first(w, "film", "frame", "car", "viewer", "post", "hut", "bucket", "kiosk", "corn", "sign", "beam", "ramp", "row", "gravel")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}

def seat(k, e, y, h, e2, y2, h2, fov=84):
    c = START[k]
    return look(at(c + e, y, h), at(c + e2, y2, h2), fov, W.unit(at(c + e, 0)))


SHOTS = {
    "whole": {"azimuth": 24, "elevation": 34, "radius": 1010, "distance": 0.95, "centreOrigin": True, "fov": 64},
    "saucer": seat(0, 0.92, 60, 210, 0.05, 0, 170),
    "monster": seat(1, 0.95, -70, 220, 0.05, 0, 170),
    "sunset": seat(2, 0.92, 40, 230, 0.05, 0, 170),
    "rows": seat(1, 1.70, 250, 210, 0.75, -40, 10),
    "kiosk": look(A * 730 + H[:, 0] * 340 + H[:, 2] * 180, A * 650, 84, A),
}
PARTS = {"nucleus": "Iris", "membrane": "Orbits", "cytoplasm": ("Fairground", "streams"), "sky": "Neighbour"}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.45},
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Allium", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 7), ("Silkmoth", "Space", 5), ("Beetle", "Mass", 5), ("Swallow", "Time", 4))]
HIVES = []
