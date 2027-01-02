"""A circus tent going up at four in the morning, pulled up by everybody at once.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "bigtop"
SEED = 4042
NAME = "One, Two, and Up She Goes"
DESCRIPTION = "There are four poles and one enormous striped cloth, and it is halfway. Everybody has a rope. The strong man has one, and so have the clowns, and the elephant has one all to herself. One side is winning."
ORIGIN = {
    "maker": "a very long line of lorries, last night",
    "today": "somewhere to be amazed, by seven o'clock",
    "needs": "everybody, please",
}
G0 = 456.0
H = W.frame([0.24, 0.93, 0.28], [0.72, 0.12, 0.68])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


def ball(w, rows, size, hue, lift=0.0):
    """The core in courses; hue(lat, q) says what colour a place is."""
    w.part = "core"
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        r = G0 * math.cos(lat)
        n = max(6, size * max(1, round(math.tau * r / 60 / size)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t, up = hue(lat, q)
            w.plate(d * (G0 - 14 + up), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / rows * 0.94, 9, math.tau * r / n * 0.94), t)
            if (3 * i + 5 * j) % 11 == 0 and abs(lat) > 0.3:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def dirn(q, t):
    """q round and t up, both as angles."""
    return W.unit(at(q, 1.0, t))


def ground(w, rise, rows, paint, turn=None):
    """Lay the whole ground in courses round `turn`, tilted to its own slope. paint(d, i, h) gives (part, team, sow, sink)."""
    up = Y if turn is None else W.unit(turn)
    e = W.tangent_pair(up)[0]
    g = np.cross(up, e)
    for h in range(rows):
        t = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(t) * 560 / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = W.unit((e * math.cos(a) + g * math.sin(a)) * math.cos(t) + up * math.sin(t))
            got = paint(d, i, h)
            if got is None:
                continue
            part, team, sow, sink = got
            r = rise(d) - sink
            s = g * math.cos(a) - e * math.sin(a)
            v = np.cross(d, s)
            m = 0.02
            gs = (rise(W.unit(d + s * m)) - rise(W.unit(d - s * m))) / (2 * m * r)
            gv = (rise(W.unit(d + v * m)) - rise(W.unit(d - v * m))) / (2 * m * r)
            u = W.unit(d - s * gs - v * gv)
            along = W.unit(s - u * (s @ u))
            w.part = part
            w.plate(d * r, u, along, (math.pi * r / rows * 0.96 * min(1.5, math.sqrt(1 + gv * gv)), 14, math.tau * math.cos(t) * r / n * 0.95 * min(1.5, math.sqrt(1 + gs * gs))), team)
            if sow:
                w.sow(d * (r + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def smooth(a, b, x):
    k = min(1.0, max(0.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


def set_up(d, r, toward):
    """Where to stand: the spot, up, forward, and right as you look forward."""
    u = W.unit(d)
    f = W.unit(toward - u * (toward @ u))
    return u * r, u, f, np.cross(u, f)


def block(w, c, u, f, size, team):
    """A box of four walls and a lid: size is across, high, deep, and c is the middle of its foot."""
    s = np.cross(u, f)
    a, h, b = size
    for z in (-1, 1):
        w.plate(c + s * z * (a / 2 - 5) + u * h / 2, s, f, (h * 0.96, 9, b - 22), team)
        w.plate(c + f * z * (b / 2 - 5) + u * h / 2, f, s, (h * 0.96, 9, a), team)
    w.plate(c + u * (h + 5), u, f, (a, 8, b), team)


def bar(w, a, b, n, th, team, other=None):
    """A straight thing from here to there."""
    v = W.unit(b - a)
    L = np.linalg.norm(b - a)
    s = W.tangent_pair(v)[0]
    for i in range(n):
        w.plate(a + v * L * (i + 0.5) / n, s, v, (th, th, L / n * 0.93), team if other is None or i % 2 else other)


def turned(d, hint):
    """A way to look, lying flat on the ground at d."""
    return W.unit(hint - d * (hint @ d))


def drum(w, part, p, q, r0, r1, m, hue, other=None):
    """A round thing from p to q, of plates."""
    v = W.unit(q - p)
    e, g = W.tangent_pair(v)
    size = np.linalg.norm(q - p)
    w.part = part
    for i in range(m):
        b = math.tau * (i + 0.5) / m
        o = e * math.cos(b) + g * math.sin(b)
        t = W.unit(v * size + o * (r1 - r0))
        s = np.cross(v, o)
        w.plate((p + q) / 2 + o * (r0 + r1) / 2, W.unit(np.cross(s, t)) * (1 if np.cross(s, t) @ o > 0 else -1), t, (math.tau * (r0 + r1) / 2 / m * 0.93, 6, math.hypot(size, r1 - r0) * 0.96), hue if other is None or i % 2 else other)


def flat(d, f):
    return W.unit(f - d * (f @ d))


UP = Y
S1, S2 = X, Z
R = 466.0
POLES = [(300 * math.cos(math.pi / 4 + math.pi / 2 * k), 300 * math.sin(math.pi / 4 + math.pi / 2 * k)) for k in range(4)]
RIM = 790.0
N = 48


def lift(r, a):
    """How far up it has got. One side has been trying harder."""
    x, z = r * math.cos(a), r * math.sin(a)
    h = 535 - 0.10 * r
    for px, pz in POLES:
        h += 330 * math.exp(-math.hypot(x - px, z - pz) / 150)
    slack = max(0.0, x * 0.8 + z * 0.6) / RIM
    return h - 120 * slack ** 1.5 + 13 * math.sin(6 * a) * r / RIM


def skin(r, a):
    return (S1 * math.cos(a) + S2 * math.sin(a)) * r + UP * lift(r, a)


def canopy(w):
    edges = [70, 150, 225, 300, 375, 460, 550, 640, 720, RIM]
    for j, (r0, r1) in enumerate(zip(edges, edges[1:])):
        n = N // 2 if j < 2 else N
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            e = math.pi / n
            p, q = skin(r0, a), skin(r1, a)
            s = skin((r0 + r1) / 2, a + e) - skin((r0 + r1) / 2, a - e)
            v = W.unit(q - p)
            up = W.unit(np.cross(s, v))
            up = up if up @ UP > 0 else -up
            stripe = (i // (1 if n < N else 2)) % 2
            w.part = "canvas"
            w.plate((p + q) / 2, up, v, (np.linalg.norm(s) * 0.95, 8, np.linalg.norm(q - p) * 0.97), C if stripe else W.BLUE)
    for i in range(N):                                            # the frilly bit
        a = math.tau * (i + 0.5) / N
        o = S1 * math.cos(a) + S2 * math.sin(a)
        w.part = "frill"
        w.plate(skin(RIM, a) + o * 6 - UP * 24, o, UP, (math.tau * RIM / N * 0.9, 7, 42), B if (i // 2) % 2 else A)


def poles(w):
    for k, (px, pz) in enumerate(POLES):
        base = S1 * px + S2 * pz
        y0, y1 = math.sqrt(R * R - 300 * 300) - 4, lift(300, math.atan2(pz, px)) + 96
        n = 9
        for j in range(n):
            w.part = "pole"
            w.plate(base + UP * (y0 + (y1 - y0) * (j + 0.5) / n), S1, UP, (24, 24, (y1 - y0) / n * 0.96), A if j % 2 else B)
        for j in range(4):
            w.part = "flag"
            w.plate(base + UP * (y1 - 12) + S1 * (22 + 20 * j) + S2 * 7 * math.sin(1.5 * j), W.unit(S2 + S1 * 0.4 * math.cos(1.5 * j)), S1, (36 - 8 * j, 6, 20), C if k % 2 else A)


TEAMS = 24


def puller(k):
    a = math.tau * (k + 0.5) / TEAMS
    o = S1 * math.cos(a) + S2 * math.sin(a)
    e = -0.10 + 0.05 * math.sin(3 * k)
    return a, o, W.unit(o * math.cos(e) + UP * math.sin(e))


HER = 9


def ropes(w):
    for k in range(TEAMS):
        a, o, d = puller(k)
        p, q = skin(RIM, a), d * (R + 62) + turned(d, UP) * 30
        n = 8
        for j in range(n):
            g, e = p + (q - p) * j / n, p + (q - p) * (j + 1) / n
            sag = lambda x: o * 26 * 4 * x * (1 - x)
            g, e = g + sag(j / n), e + sag((j + 1) / n)
            v = W.unit(e - g)
            w.part = "rope"
            w.plate((g + e) / 2, turned(v, o), v, (9, 9, np.linalg.norm(e - g) * 0.96), A)
        if k == HER:
            elephant(w, d, turned(d, -UP))
            continue
        for j in range(3):                                        # heave
            dd = W.unit(d - UP * 0.17 * j)
            f = turned(dd, UP)
            u = W.unit(dd - f * 0.55)
            w.part = "puller"
            clown = (k * 3 + j) % 7 == 0
            person(w, dd * (R + 1), u, turned(u, f), C if clown else (B, W.BLUE, A)[(k + j) % 3], A if clown else (C, B)[(k + j) % 2], (1.75, 1.75), 0.96)
            if clown:
                w.plate(dd * (R + 1) + u * 86 + turned(u, f) * 15, f, u, (12, 12, 12), C)


def elephant(w, d, f):
    """She is not even trying."""
    s = np.cross(d, f)
    c = d * R
    Q = lambda x, y, z: c + f * x + s * y + d * z
    w.part = "elephant"
    for m in (-1, 1):
        for x in (-46, 46):
            w.plate(Q(x, m * 27, 34), f, d, (25, 25, 64), W.BLUE)
        w.plate(Q(0, m * 38, 98), W.unit(s * m + d * 0.12), f, (72, 11, 132), W.BLUE)
        w.plate(Q(84, m * 44, 122), W.unit(f + s * m * 0.5), d, (50, 7, 66), A)
        w.plate(Q(118, m * 17, 78), f, W.unit(f - d * 0.25), (9, 9, 36), C)
    w.plate(Q(0, 0, 138), d, f, (70, 11, 128), C)
    w.plate(Q(96, 0, 122), f, d, (48, 44, 56), W.BLUE)
    for j in range(6):
        w.plate(Q(126 + 5 * j, 0, 98 - 17 * j), s, W.unit(-d + f * 0.3 * j / 5), (19 - 2 * j, 19 - 2 * j, 17), W.BLUE)
    w.plate(Q(-72, 0, 104), s, d, (6, 6, 52), B)


def ringside(w):
    """It will all be ready. It always is."""
    for h in range(2):
        for i in range(30):
            a = math.tau * (i + 0.5 * h) / 30
            t = 0.36
            o = S1 * math.cos(a) + S2 * math.sin(a)
            d = UP * math.cos(t) + o * math.sin(t)
            w.part = "ring"
            w.plate(d * (R + 10 + 17 * h), W.unit(np.cross(np.cross(UP, o), d)), np.cross(UP, o), (15, 17, math.tau * R * math.sin(t) / 30 * 0.93), (C, A)[(i + h) % 2])
    w.part = "boss"
    person(w, UP * (R + 1), UP, S1, C, B, (2.7, 2.1), 1.5)
    for z in (-1, 1):                                             # wagons, round the back
        for k in range(9):
            b = math.tau * k / 9 + (0.35 if z < 0 else 0)
            if z > 0:
                continue
            for t in (0.40, 0.95):
                d = W.unit(-UP * math.cos(t) + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sin(t))
                if t < 0.5 and k % 2:
                    continue
                f = turned(d, np.cross(UP, d))
                s = np.cross(d, f)
                c = d * R
                hue = (A, B, C)[k % 3]
                w.part = "wagon"
                for m in (-1, 1):
                    w.plate(c + s * m * 30 + d * 56, s, f, (54, 8, 98), hue)
                    w.plate(c + f * m * 50 + d * 56, f, s, (54, 8, 56), W.BLUE)
                    w.plate(c + s * m * 17 + d * 94, W.unit(d + s * m * 0.5), f, (38, 7, 112), C if hue != C else A)
                    for x in (-32, 32):
                        w.plate(c + s * m * 36 + f * x + d * 14, s, d, (24, 7, 24), W.BLUE)


def sawdust(w):
    def paint(d, i, h):
        y = d @ UP
        if y > 0.93:
            return ("sand", A if (i + h) % 2 else W.BLUE, False, 0)
        return ("grass", B if (i + 2 * h) % 3 else W.BLUE, (abs(y) > 0.45 or i % 5 == 0) and (i * 2 + h) % 3 == 0, 0)
    ground(w, lambda d: R - 5, 38, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ropes(w)
    ringside(w)
    poles(w)
    canopy(w)
    sawdust(w)
    core(w)
    air.fill(w, "tent", "flags", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="trumpet")
    land.first(w, "boss", "puller", "elephant", "flag", "pole", "frill", "rope", "ring", "wagon", "canvas", "sand", "grass", "core")
    room.open_starts(w)


def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (24 * K, 15 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (30 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -2, 94), u, f, (24 * K, 8 * K, 30 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 19, 0, 64) + v * 18 * K, s, v, (9 * K, 9 * K, 34 * K), hue)


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}




SHOTS = {
    "whole": look(S1 * 640 + UP * 720 + S2 * 740, UP * 260, 104, UP),
    "under": look(W.unit(UP * 0.62 + S1 * 0.42 + S2 * 0.66) * 590, UP * 600 - S1 * 160 - S2 * 160, 106, UP),
    "pull": look(puller(3)[2] * 640 - UP * 130 + S2 * 60, skin(RIM, puller(5)[0]) - UP * 60, 104, UP),
    "her": look(puller(HER)[2] * 690 - UP * 130 - np.cross(UP, puller(HER)[1]) * 170, puller(HER)[2] * 560, 104, UP),
    "top": look(UP * 1080 - S1 * 330, UP * 640 + S1 * 120, 104, UP),
    "far": look(-S1 * 760 + UP * 220 - S2 * 830, UP * 230, 104, UP),
}
PARTS = {"nucleus": "Hats", "membrane": "Circusparade", "cytoplasm": ("Matinee", "clumps"), "sky": "Bigtop"}
FLORA = [
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("PeacockSpider", "Time", 4), ("ViolinBeetle", "Space", 4), ("Spoonbill", "Charge", 5), ("Paradisaea", "Mass", 4), ("Velociraptor", "Charge", 2))]
HIVES = []
