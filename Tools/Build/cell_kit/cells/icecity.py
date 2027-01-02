"""A city built out of ice for one month, with towers and slides and lights frozen inside the blocks.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "icecity"
SEED = 4058
NAME = "It All Goes Back in the River"
DESCRIPTION = "They saw it out of the river in blocks, and in March the river has it back."
ORIGIN = {
    "maker": "a river, frozen a metre deep",
    "today": "saws, and ten thousand people who are not cold yet",
    "needs": "March",
}
G0 = 456.0
H = W.frame([0.14, 0.94, 0.30], [0.80, 0.02, 0.60])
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


UP = Y
S1, S2 = X, Z
R = 470.0


def at(t, b, r=1.0):
    """t down from the great tower, b round it."""
    return (UP * math.cos(t) + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sin(t)) * r


def out(d, b):
    f = turned(d, UP if abs(d @ UP) < 0.99 else S1)
    return f * math.cos(b) + np.cross(d, f) * math.sin(b)


def drum(w, d, r, h0, h1, hue, n, lamps=True):
    """Blocks, and a light frozen into every other one."""
    rows = max(1, round((h1 - h0) / 38))
    H = (h1 - h0) / rows
    for j in range(rows):
        for i in range(n):
            b = math.tau * (i + 0.5 * (j % 2)) / n
            o = out(d, b)
            c = d * (R + h0 + H * (j + 0.5)) + o * r
            w.part = "ice"
            w.plate(c, o, d, (math.tau * r / n * 0.93, 14, H * 0.94), hue if (i + j) % 3 else W.BLUE)
            if lamps and (i + 2 * j) % 4 == 0:
                w.part = "lamp"
                w.plate(c + o * 12, o, d, (13, 6, 17), C)


def spire(w, d, r, h, tall, hue):
    k = 4
    for j in range(k):                                            # one ring standing in the next
        rr = r * (1 - (j + 0.45) / (k + 0.3))
        n = (8, 7, 6, 4)[j]
        for i in range(n):
            o = out(d, math.tau * (i + 0.5 * (j % 2)) / n)
            w.part = "spire"
            w.plate(d * (R + h + tall * (j + 0.5) / k) + o * rr, W.unit(o * tall + d * r * 0.8), W.unit(d * tall - o * r * 0.8), (math.tau * rr / n * 0.80, 6, tall / k * 0.90), hue if j % 2 == 0 else W.BLUE)
    w.plate(d * (R + h + tall + 22), out(d, 0), d, (10, 10, 50), C)


def tower(w):
    drum(w, UP, 118, 0, 150, A, 16)
    drum(w, UP, 86, 164, 316, A, 12)
    drum(w, UP, 54, 330, 444, A, 8)
    spire(w, UP, 62, 448, 130, C)
    for r, h, n in ((134, 157, 18), (102, 323, 14)):              # with teeth round the top
        for i in range(n):
            o = out(UP, math.tau * i / n)
            w.part = "tooth"
            w.plate(UP * (R + h) + o * (r - 18), UP, o, (math.tau * r / n * 0.88, 12, 40), W.BLUE)
            if i % 2:
                w.plate(UP * (R + h + 17) + o * r, o, UP, (22, 9, 24), A)


SB, SE = 0.0, 3.3 * math.pi


def slide(q):
    """From the second floor to the river, and nobody can steer."""
    b = SE * q
    t = 0.24 + 0.86 * q ** 1.15
    return at(t, b), R + 306 * (1 - q) ** 1.35 + 20 + 13 * math.sin(16 * q) * q


def run(w):
    n = 116
    for i in range(n):
        d0, h0 = slide(i / n)
        d1, h1 = slide((i + 1) / n)
        p, q = d0 * h0, d1 * h1
        v = W.unit(q - p)
        L = np.linalg.norm(q - p)
        s = W.unit(np.cross(W.unit(p + q), v))
        u = np.cross(v, s)
        u = u if u @ p > 0 else -u
        c = (p + q) / 2
        w.part = "slide"
        w.plate(c, u, v, (46, 8, L * 0.95), A if i % 5 else C)
        for m in (-1, 1):
            w.plate(c + s * m * 32 + u * 12, W.unit(u - s * m * 1.1), v, (28, 7, L * 0.95), W.BLUE)
        high = (h0 + h1) / 2 - R - 18
        if i % 4 == 0 and high > 46:
            w.part = "pier"
            d = W.unit(c)
            w.plate(d * (R + high / 2), s, d, (22, 22, high * 0.9), A if i % 8 else W.BLUE)
        if i % 9 == 5:                                            # wheeee
            w.part = "person"
            person(w, c + u * 6, W.unit(u - v * 0.55), v, (B, C)[i % 2], C if i % 2 == 0 else B, (2.8, 2.8), 0.78)
            w.plate(c + u * 9 + v * 8, u, v, (21, 5, 46), B)


GATES = [(1.30, math.tau * k / 5 + 0.35) for k in range(5)]


def city(w):
    for k, (t, b) in enumerate(GATES):                            # five gates, each with two towers and somewhere to drive under
        d = at(t, b)
        f = turned(d, UP)
        s = np.cross(d, f)
        for m in (-1, 1):
            e = W.unit(d + s * m * 0.185)
            drum(w, e, 40, 0, 190, B if k % 2 else A, 7)
            spire(w, e, 50, 194, 76, C)
        for j in range(5):
            a = math.pi * (j + 0.5) / 5
            o = s * math.cos(a) + d * math.sin(a)
            w.part = "arch"
            w.plate(d * (R + 108) + o * 44, o, f, (30, 14, 46), C if j % 2 else W.BLUE)
        w.plate(d * (R + 176), f, s, (30, 40, 96), A)
    n = 60
    for i in range(n):                                            # the wall between them
        b = math.tau * i / n
        near = min(abs(math.atan2(math.sin(b - g), math.cos(b - g))) for _, g in GATES)
        if near < 0.27:
            continue
        d = at(1.30, b)
        s = turned(d, at(1.30, b + 0.01) - d)
        for h in range(3):
            w.part = "ice"
            w.plate(d * (R + 20 + 39 * h), turned(d, UP), s, (37, 20, math.tau * R * math.sin(1.30) / n * 0.93), (A, W.BLUE, B)[(i + h) % 3])
        if i % 2:
            w.part = "tooth"
            w.plate(d * (R + 130), turned(d, UP), s, (22, 16, 26), W.BLUE)
    for k in range(9):                                            # and all the little houses that were left over
        d = at(1.62 + 0.22 * (k % 2), math.tau * k / 9)
        drum(w, d, 44, 0, 74, (B, A)[k % 2], 7)
        spire(w, d, 56, 78, 56, (C, B)[k % 2])


def river(w):
    """This is where it came from. Mind the hole."""
    c = -UP
    for i in range(9):
        for j in range(5):
            p = c * (R + 3) + S1 * (i - 4) * 58 + S2 * (j - 2) * 58
            d = W.unit(p)
            w.part = "hole"
            if (i + j) % 2 and abs(j - 2) < 2:                    # out already, and on its way up
                w.plate(d * (R + 32), d, turned(d, S1 + S2 * 0.3 * math.sin(i)), (43, 38, 45), A)
    for k in range(18):
        t, b = 2.18 + 0.20 * (k % 3), 2.399963 * k
        d = at(t, b)
        f = turned(d, UP)
        s = np.cross(d, f)
        w.part = "person"
        person(w, d * (R + 3), d, f, (B, C)[k % 2], (C, B)[k % 2], (2.0, 2.0) if k % 3 else (2.7, 0.8), 0.95)
        w.part = "sledge"
        if k % 3:                                                 # push
            w.plate(d * (R + 8) + f * 62, d, f, (44, 6, 66), B)
            w.plate(d * (R + 33) + f * 62, d, f, (38, 36, 48), A)
        else:
            w.plate(d * (R + 30) + f * 33, s, d, (12, 4, 82), C)


def crowd(w):
    for k in range(26):
        t, b = 0.62 + 0.52 * ((k * 0.754877) % 1.0), 2.399963 * k + 0.9
        d = at(t, b)
        if min(np.linalg.norm(d * R - slide(i / 90)[0] * R) for i in range(91)) < 62:
            continue
        w.part = "person"
        person(w, d * (R + 3), d, turned(d, UP if k % 3 else S2), (B, C, W.BLUE)[k % 3], (C, B, C)[k % 3], (2.6, 0.7) if k % 2 else (0.6, 0.6), 0.9)


def snow(w):
    def paint(d, i, h):
        t = math.acos(max(-1.0, min(1.0, d @ UP)))
        if t > 2.68:
            return ("water", A if (i + h) % 2 else W.BLUE, False, 0)
        return ("snow", B if (i + h) % 2 else W.BLUE, 1.95 < t and (i * 3 + h) % 5 == 0, 0)
    ground(w, lambda d: R - 4, 40, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    crowd(w)
    run(w)
    tower(w)
    city(w)
    river(w)
    snow(w)
    core(w)
    air.fill(w, "snowman", "steps", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="lantern")
    land.first(w, "person", "lamp", "slide", "tooth", "spire", "arch", "ice", "pier", "sledge", "hole", "snow", "water", "core")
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
    "whole": look(UP * 1010 + S1 * 640 + S2 * 300, UP * 420, 104, UP),
    "slide": look(slide(0.13)[0] * (slide(0.13)[1] + 74), slide(0.30)[0] * (slide(0.30)[1] + 10), 104, slide(0.2)[0]),
    "gate": look(at(1.66, 0.35, 590), at(1.24, 0.35, 570), 104, at(1.5, 0.35)),
    "tower": look(at(0.72, 2.2, 640), UP * 690, 104, at(0.5, 2.2)),
    "river": look(at(2.30, 0.4, 640), -UP * 480, 104, at(2.5, 0.4)),
    "far": look(-S1 * 960 + UP * 420 - S2 * 420, UP * 200, 104, UP),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Penguinslide", "cytoplasm": ("Thaw", "even"), "sky": "Notthefishone"}
FLORA = [
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tadpole", "Time", 4), ("Beaver", "Mass", 2), ("TreeFrog", "Space", 4), ("Clawfish", "Charge", 4), ("Waterscorpion", "Space", 4))]
HIVES = []
