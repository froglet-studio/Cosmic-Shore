"""All of the land laid flat on top of a table, with people walking up the legs to get to it.
"""
import math

import numpy as np

import land
import room
import terrain
import world as W

KEY = "landontable"
SEED = 5941
NAME = "Mind the Edge, It Is Only a Table"
DESCRIPTION = "It is all on a table. The hills, and the church, and the lake. It is a good table. You come up by the leg. There are ropes. A man has the job of going round underneath and he taps the wood and he says it is fine, and he has got a wedge in his pocket for when it is not."
ORIGIN = {
    "maker": "somebody who was tired of bending down",
    "today": "the man has been round underneath and he says that it is fine",
    "needs": "nobody to lean on it",
}
G0 = 440.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.18, 0.36])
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
F, S = X, Z
R = 464.0
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def at(x, z, h, t0=0.0):
    # x along the river, z across it, h above the water, all bent round the world
    t = t0 + x / (R + 40)
    q = z / (R + 40)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)
    return d * (R + h)


def axes(x, z, t0=0.0):
    d = W.unit(at(x, z, 0, t0))
    f = W.unit(at(x + 1, z, 0, t0) - at(x - 1, z, 0, t0))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


def home(w, d, f, hue, tile, k, floors=1, glass=A):
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    high = 50 * floors
    w.part = "window"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * 37 + s * g * 21 + d * (28 + 48 * h)) * k, f, d, (17 * k, 5 * k, 23 * k), glass)
    w.part = "house"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * g * 29 + d * (25 + 49 * h)) * k, f, s, (46 * k, 9 * k, 84 * k), hue)
            w.plate(c + (s * g * 40 + d * (25 + 49 * h)) * k, s, f, (46 * k, 9 * k, 47 * k), hue)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + (f * g * 23 + d * (high + 15)) * k, W.unit(d + f * g * 0.7), s, (56 * k, 9 * k, 100 * k), tile)


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def on(x, z):
    """the ground there, and up"""
    d = W.unit(at(x, z, 0))
    return d * rise(d), d


BASE = R + 10.0


def G(x, y, z):
    """a flat floor, laid on the top of the world, so that what stands on it stands up straight"""
    return UP * (BASE + y) + F * x + S * z


def table(d, reach, down):
    """how high the ground is: level out to reach, and then down to the ball by an angle"""
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    e = math.atan2(reach, BASE)
    if t < e:
        return BASE / math.cos(t)
    top = BASE / math.cos(e)
    return R + 6 + (top - R - 6) * smooth(down, e, t)


class Bigger:
    """draws what it is given, k times as big, round c"""

    def __init__(self, w, c, k):
        self.w, self.c, self.k = w, c, k

    @property
    def part(self):
        return self.w.part

    @part.setter
    def part(self, name):
        self.w.part = name

    def plate(self, p, n, along, size, team):
        self.w.plate(self.c + (p - self.c) * self.k, n, along, tuple(x * self.k for x in size), team)


def at_(t, z=0.0, y=0.0):
    """t along the street, z across it, y up"""
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(z / R) + S * math.sin(z / R))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    return d * (R + 12 + y), d, f, np.cross(d, f)


def hs(w, c, u, f, hue, tile, fl=1, k=1.0, glass=None):
    """a house that can stand on anything"""
    s = np.cross(u, f)
    glass = glass if glass is not None else (C if hue != C else A)
    w.part = "roof"
    for e in (-1, 1):
        w.plate(c + (u * (48 * fl + 22) + s * 21 * e) * k, W.unit(u + s * 0.75 * e), f, (54 * k, 8 * k, 92 * k), tile)
    w.part = "door"
    w.plate(c + (f * 45 + u * 20) * k, f, u, (19 * k, 6 * k, 38 * k), tile)
    w.part = "window"
    for h in range(fl):
        for e in (-1, 1):
            for x in (-22, 22):
                w.plate(c + (s * 38 * e + f * x + u * (27 + 48 * h)) * k, s, u, (17 * k, 6 * k, 22 * k), glass)
            if h or e:
                w.plate(c + (f * 45 + s * 21 * e + u * (28 + 48 * h)) * k, f, u, (12 * k, 6 * k, 20 * k), glass)
    w.part = "house"
    for h in range(fl):
        for e in (-1, 1):
            w.plate(c + (s * 30 * e + u * (24 + 48 * h)) * k, s, f, (45 * k, 8 * k, 78 * k), hue)
            w.plate(c + (f * 37 * e + u * (24 + 48 * h)) * k, f, s, (45 * k, 8 * k, 50 * k), hue)


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)



def tube(w, pts, r, hue, part, tile=36):
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        v = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        n = max(1, round(L / 42))
        for m in range(n):
            w.part = part
            hoop(w, a + v * L * (m + 0.5) / n, v, S if abs(v @ S) < 0.9 else F, r, max(6, round(math.tau * r / tile)), L / n * 0.96, 13, hue if m % 2 else hue[:1], tilt=0, off=m % 2)


def puff(w, c, u, f, r, hue, part, seed=0, tile=0.62, n=13, alt=W.BLUE):
    """a lump of cloud"""
    g = np.cross(u, f)
    for j in range(n):
        y = 1 - 2 * (j + 0.5) / n
        b = 2.39996 * j + seed
        q = math.sqrt(1 - y * y)
        o = u * y + f * q * math.cos(b) + g * q * math.sin(b)
        w.part = part
        w.plate(c + o * r, o, turned(o, u + f * 0.4), (r * tile, 12, r * tile), hue if j % 5 else alt)


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def low(x, y):
    return math.sqrt(max(1.0, R * R - x * x - y * y)) - R



def giant(w, c, u, f, k, hue, hue2, arms, eyes=(0.0, 0.0), part="giant", rows=8):
    """somebody very big: arms are two lists of (across, up, out) from the middle of the feet"""
    s = np.cross(u, f)
    for h in range(rows):
        t = h / (rows - 1)
        r = (104 - 46 * t ** 1.4) * k
        w.part = part
        hoop(w, c + u * (24 + 34 * h) * k, u, f, r, max(8, round(math.tau * r / 38)), 38 * k, 14, (hue, hue, W.BLUE) if h % 2 else (hue, hue, hue), tilt=0.1, off=h % 2)
    top = c + u * (24 + 34 * rows + 26) * k
    for h in range(4):
        r = (42, 58, 56, 36)[h] * k
        w.part = part
        hoop(w, top + u * 29 * h * k, u, f, r, 9, 30 * k, 13, (hue, hue, hue) if h % 2 else (hue, W.BLUE, hue), tilt=(-0.3, 0, 0.1, 0.6)[h], off=h % 2)
    for q in (-1, 1):
        g = W.unit(f + s * 0.42 * q)
        w.part = "face"
        w.plate(top + u * 48 * k + g * 64 * k, g, u, (23 * k, 11, 27 * k), W.BLUE)
        w.plate(top + u * (48 + 6 * eyes[1]) * k + g * 74 * k + s * 6 * eyes[0] * k, g, u, (11 * k, 9, 13 * k), hue2)
        w.plate(top + u * 71 * k + g * 62 * k, g, W.unit(s * q + u * 0.35), (8 * k, 12, 30 * k), hue2)
    w.part = "face"
    w.plate(top + u * 26 * k + f * 66 * k, f, u, (13 * k, 20 * k, 20 * k), hue2)
    w.plate(top + u * 6 * k + f * 55 * k, f, s, (9 * k, 12, 34 * k), hue2)
    for a in arms:
        tube(w, [c + (s * x + u * z + f * o) * k for x, z, o in a], 21 * k, (hue, W.BLUE, hue), part, 27)
        x, z, o = a[-1]
        orb(w, c + (s * x + u * z + f * o) * k, u, f, 25 * k, ((hue2,), (hue2,)), "hand", 4, 17)
    return top


def look_out(w, c, u, f, r, k, hue, brow=0.35, glance=(0.0, 0.0)):
    """two eyes and a pair of eyebrows, on something round"""
    s = np.cross(u, f)
    for q in (-1, 1):
        g = W.unit(f + s * 0.40 * q)
        w.part = "face"
        w.plate(c + g * r, g, u, (29 * k, 13, 32 * k), W.BLUE)
        w.plate(c + g * (r + 12) + s * 6 * glance[0] * k + u * 6 * glance[1] * k, g, u, (12 * k, 10, 14 * k), hue)
        w.plate(c + g * (r - 2) + u * 29 * k, g, W.unit(s * q + u * brow), (10 * k, 14, 37 * k), hue)


GROUND = terrain.Ground("chess", "lamp", "tent", SEED, UP, (A, B, C))


def rise(d):
    return GROUND.rise(d)


TOP, REACH = 570.0, 750.0                                             # how high the table stands, and how far it goes to its edge


def hills(x, z):
    """How high the land stands on the table: three hills, a lake, and nothing at the edge."""
    r = math.hypot(x, z)
    h = sum(k * math.exp(-((x - a) ** 2 + (z - b) ** 2) / s ** 2) for a, b, k, s in
            ((-290, 260, 210, 160), (270, 350, 130, 140), (320, -270, 250, 170)))
    lake = math.hypot((x + 270) / 1.25, z + 270)
    if lake < 160:
        return 0.0, W.BLUE
    h *= max(0.0, min(1.0, (700 - r) / 150)) * min(1.0, (lake - 160) / 110)
    return 10 + h, W.BLUE if h > 165 else A if h > 45 else B


def rest(w):
    clear_of = lambda p, r: all(np.linalg.norm(p - np.asarray(q["pos"])) > r for q in SHOTS.values())
    at = lambda x, y, z: F * x + UP * y + S * z
    tile, k = 52, 15
    for i in range(-k, k + 1):                                        # the land, on top
        for j in range(-k, k + 1):
            x, z = i * tile, j * tile
            if math.hypot(x, z) > REACH - 40:
                continue
            h, hue = hills(x, z)
            e = 12
            gx = (hills(x + e, z)[0] - hills(x - e, z)[0]) / (2 * e)
            gz = (hills(x, z + e)[0] - hills(x, z - e)[0]) / (2 * e)
            u = W.unit(UP - F * gx - S * gz)
            v = W.unit(F + UP * gx)
            w.part = "field"
            w.plate(at(x, TOP + h, z), u, v, (tile * 0.95, 12, tile * 0.95 * math.sqrt(1 + gx * gx)), hue)
    for r in range(3):                                                # the table's own edge: three rounds of moulding
        rr, n = REACH - 14 + (16, 0, -26)[r], 74
        for i in range(n):
            a = math.tau * (i + 0.5 * (r % 2)) / n
            o = F * math.cos(a) + S * math.sin(a)
            w.part = "rim"
            w.plate(o * rr + UP * (TOP - 22 - 32 * r), o, UP, (math.tau * rr / n * 0.95, 14, 30), C)
    for r in range(7):                                                # and its underside, in boards
        rr = 480 + 40 * r
        n = round(math.tau * rr / 74)
        for i in range(n):
            a = math.tau * (i + 0.5 * (r % 2)) / n
            o = F * math.cos(a) + S * math.sin(a)
            w.part = "under"
            w.plate(o * rr + UP * (TOP - 62), -UP, o, (math.tau * rr / n * 0.95, 12, 37), C if r % 4 else W.BLUE)
    for q in range(4):                                                # four legs, turned on a lathe, and a stair going up each
        a = math.pi / 4 + q * math.pi / 2
        o = F * math.cos(a) + S * math.sin(a)
        foot = o * 620
        v = np.cross(UP, o)
        for h in range(27):
            y = TOP - 92 - 45 * h
            r = 58 + 20 * math.sin(h * 0.93) * (1 if 2 < h < 24 else 0) + (22 if h < 3 or h > 24 else 0)
            w.part = "leg"
            hoop(w, foot + UP * y, UP, o, r, 9, 43, 13, (C,), off=0.5 * (h % 2))
        for m in range(58):
            g = 0.43 * m
            y = TOP - 110 - 19.5 * m
            t = o * math.cos(g) + v * math.sin(g)
            w.part = "stair"
            w.plate(foot + t * 128 + UP * y, UP, t, (44, 9, 58), A)
            if m % 7 == 3:
                person(w, foot + t * 128 + UP * (y + 8), UP, W.unit(np.cross(t, UP)), B, W.BLUE, (0.5, 1.4), 1.0)
    church = at(60, TOP + 14 + hills(60, 40)[0], 40)                  # the church, dead centre
    block(w, church, UP, F, (120, 110, 210), A)
    for e in (-1, 1):
        for h in range(3):
            w.part = "roof"
            w.plate(church + UP * (132 + 26 * h) + S * e * (52 - 18 * h), W.unit(S * e + UP * 0.72), F, (32, 10, 218), C)
    block(w, church - F * 140, UP, F, (90, 230, 90), A)
    for h in range(5):
        w.part = "roof"
        hoop(w, church - F * 140 + UP * (252 + 27 * h), UP, F, 50 - 10 * h, 8 - h, 29, 11, (C,), tilt=0.36)
    gold = math.pi * (3 - math.sqrt(5))
    for m in range(52):                                               # and everybody who lives on it
        r, a = 120 + 570 * math.sqrt((m + 0.5) / 52), gold * m
        x, z = r * math.cos(a), r * math.sin(a)
        h, hue = hills(x, z)
        p = at(x, TOP + h + 8, z)
        if h == 0.0 or not clear_of(p + UP * 40, 105) or np.linalg.norm(p - church) < 190:
            continue
        f = W.unit(-F * math.cos(a) - S * math.sin(a)) if m % 2 else W.unit(F * math.sin(a) - S * math.cos(a))
        if r > 640:                                                   # somebody at the edge, having a look over
            person(w, p, UP, W.unit(F * math.cos(a) + S * math.sin(a)), C, W.BLUE, (0.3, 0.3), 1.35)
        elif m % 3 == 0:
            GROUND.home(w, p, UP, f, m)
        elif m % 3 == 1:
            GROUND.grow(w, p, UP, f, np.cross(UP, f), (A, C)[m % 2], B)
        else:
            person(w, p, UP, f, C, W.BLUE, (0.5, 1.2), 1.25)
    for i in range(40):                                               # a rope along the edge, on posts
        a = math.tau * (i + 0.5) / 40
        o = F * math.cos(a) + S * math.sin(a)
        w.part = "rope"
        w.plate(o * 712 + UP * (TOP + 40), o, UP, (10, 10, 62), W.BLUE)
        w.plate((F * math.cos(a + 0.0785) + S * math.sin(a + 0.0785)) * 712 + UP * (TOP + 60), UP, np.cross(UP, F * math.cos(a + 0.0785) + S * math.sin(a + 0.0785)), (8, 8, 104), A)
    d = W.unit(F * 0.98 + UP * 0.2)                                   # him underneath, with his hammer up, and the wedge
    p = d * (rise(d) + 8)
    person(w, p, d, turned(d, UP), A, W.BLUE, (2.7, 0.5), 2.4)
    w.part = "prop"
    w.plate(p + d * 218 + UP * 40, UP, F, (26, 26, 58), B)
    for k in range(18):
        d = W.unit(F * math.cos(math.tau * k / 18) + S * math.sin(math.tau * k / 18) - UP * (0.1 + 0.25 * (k % 3)))
        if clear_of(d * 540, 110):
            GROUND.home(w, d * (rise(d) + 6), d, turned(d, UP), k)
    GROUND.scatter(w, lambda p, r: p @ UP < 330 and clear_of(p, r))
    ground(w, rise, 48, GROUND.paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    rest(w)
    core(w)
    land.first(w, "folk", "stair", "leg", "rope", "field", "rim", "under", "hall", "tree1", "prop", "window", "out", "house", "roof", "door", "tree", "land", "core")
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
    "whole": look(F * 1010 + UP * 520 - S * 260, UP * 420, 104, UP),
    "ontop": look(F * 520 + UP * 900 - S * 330, UP * 560 - F * 120, 100, UP),
    "church": look(-F * 330 + UP * 760 - S * 250, UP * 720 + F * 60 + S * 40, 100, UP),
    "underneath": look(F * 900 + UP * 60 + S * 60, UP * 440 + F * 200, 108, UP),
    "leg": look(F * 900 + S * 60 - UP * 160, F * 438 + S * 438 + UP * 160, 100, UP),
    "edge": look(-S * 900 + UP * 720 + F * 500, UP * 560, 100, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Crazing", "cytoplasm": ("Kitchen", "even"), "sky": "Gauze"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manis", "Space", 4), ("Sturgeon", "Charge", 4), ("TreeFrog", "Mass", 4), ("Shoebill", "Time", 4), ("WaterBug", "Mass", 4))]
HIVES = []
