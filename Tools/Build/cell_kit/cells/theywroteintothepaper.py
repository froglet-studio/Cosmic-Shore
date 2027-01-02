"""An iron tower with four legs, half built, standing over a city full of people who have written to the newspaper about it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theywroteintothepaper"
SEED = 4347
NAME = "Three Hundred People Have Signed a Letter"
DESCRIPTION = "It is only up for twenty years, he says, and then he will take it down. Nobody believes him. It has eighteen thousand pieces and two and a half million rivets, and every one of them was drawn on a piece of paper first, and there are four boys to each rivet, one to heat it, one to hold it, one to shape it and one to hit it. The four legs started off leaning in at each other with nothing in between, and today they meet. If they are out by the thickness of a finger it is all going to be very awkward. A writer has his lunch under it every day, because he says that is the only place where he cannot see it. Fly in at the bottom between the four feet, straight up the middle through the iron, and out where the cranes are"
ORIGIN = {
    "maker": "a man who had only ever done bridges",
    "today": "two and a half million rivets, and four boys to each",
    "needs": "twenty years, he says, and not a day more",
}
G0 = 456.0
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


def spread(w, n, clear, put):
    # the rest of the world, evenly, keeping out of the way
    k = 0
    for v in W.fibonacci(n):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R
        if clear(d, x, z):
            continue
        k += 1
        put(k, d, x, z)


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


ONE, TWO = 176.0, 336.0


def rise(d):
    return table(d, 330, 1.05)


def reach(y):
    return 36 + 166 * math.exp(-y / 172)


def column(w, x0, z0, b0, y0, x1, z1, b1, y1, part="iron", braces=True):
    """four rails, and crosses between them. x and z are the middle of it"""
    def c(i, j, t):
        b = (b0 + (b1 - b0) * t) / 2
        return G(x0 + (x1 - x0) * t + i * b, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t + j * b)
    ring = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for k, (i, j) in enumerate(ring):
        w.part = part
        stick(w, c(i, j, 0), c(i, j, 1), 8, 8, C)
        m, n = ring[(k + 1) % 4]
        if braces:
            out = W.unit(F * (i + m) + S * (j + n))
            for g, (p, q) in enumerate(((c(i, j, 0.04), c(m, n, 0.96)), (c(m, n, 0.04), c(i, j, 0.96)))):
                v = W.unit(q - p)
                w.part = "brace"
                w.plate((p + q) / 2 + out * (2.5 if g else -2.5), W.unit(out - v * (out @ v)), v, (5, 3.5, np.linalg.norm(q - p) * 0.93), C)
            w.part = "tie"
            p, q = c(i, j, 1), c(m, n, 1)
            w.plate((p + q) / 2, out, W.unit(q - p), (6, 6, np.linalg.norm(q - p) * 0.86), C)


def legs(w):
    rows = [0, 34, 68, 102, 136, ONE - 6]
    for i in (-1, 1):
        for j in (-1, 1):
            for a, b in zip(rows, rows[1:]):
                p, q = reach(a) - 30, reach(b) - 27
                column(w, i * p, j * p, 60 - a * 0.05, a, i * q, j * q, 60 - b * 0.05, b)
            up = [ONE + 14, ONE + 46, ONE + 78, ONE + 110, TWO - 6]
            for a, b in zip(up, up[1:]):
                p, q = reach(a) - 21, reach(b) - 19
                column(w, i * p, j * p, 40 - (a - ONE) * 0.03, a, i * q, j * q, 40 - (b - ONE) * 0.03, b)
            w.part = "foot"
            for h in range(2):
                w.plate(G(i * (reach(0) - 28), -4 - 12 * h, j * (reach(0) - 28)), UP, F, (86 + 16 * h, 11, 86 + 16 * h), W.BLUE)
    # and today a bit more of it, one corner in front of the others
    for h in range(5):
        a = TWO + 12 + 34 * h
        if h < 3:
            column(w, 0, 0, 2 * reach(a) - 6, a, 0, 0, 2 * reach(a + 34) - 6, a + 34)
        else:
            for i, j in ((-1, -1), (1, -1), (1, 1))[:5 - h + 0]:
                b = reach(a) - 3
                w.part = "iron"
                stick(w, G(i * b, a, j * b), G(i * (b - 3), a + 34, j * (b - 3)), 8, 8, C)


def floors(w):
    for y, out, deep, n in ((ONE, reach(ONE) + 16, 46, 9), (TWO, reach(TWO) + 12, 26, 6)):
        for side in range(4):
            o, t = ((F, S), (S, -F), (-F, -S), (-S, F))[side]
            for k in range(n):
                a = -out + 2 * out * (k + 0.5) / n
                c = UP * (BASE + y) + o * out + t * a
                w.part = "floor"
                if abs(a) < out - deep / 2 or side % 2:
                    w.plate(c - o * deep / 2 + UP * 2, UP, t, (deep, 7, 2 * out / n * 0.95), W.BLUE)
                w.part = "rail"
                w.plate(c + UP * 21, o, t, (5, 4, 2 * out / n * 0.95), C)
                w.plate(c + UP * 12, o, UP, (5, 4, 17), C)
                if y == ONE:                                      # the arch, which is only for show
                    w.part = "arch"
                    q = math.pi * (k + 0.5) / n
                    b = reach(20) - 62
                    v = W.unit(-t * math.sin(q) * b + UP * math.cos(q) * 74)
                    m = W.unit(np.cross(o, v))
                    p = UP * (BASE + 78 + 74 * math.sin(q)) + o * (reach(110) - 3) + t * b * math.cos(q)
                    w.plate(p, m, v, (9, 9, math.pi * (b + 74) / 2 / n * 0.96), C)
        for k in range(10):
            a = math.tau * k / 10 + 0.2
            r = out - 9
            m = max(abs(math.cos(a)), abs(math.sin(a)))
            p = G(math.cos(a) / m * r, y + 6, math.sin(a) / m * r)
            person(w, p, UP, W.unit(F * math.cos(a) + S * math.sin(a)), (A, B, W.BLUE)[k % 3], (W.BLUE, A)[k % 2], (2.6, 0.4) if k % 3 == 0 else (1.4, 1.2), 0.36)


def boys(w):
    # one to heat it, one to hold it, one to shape it and one to hit it
    for n, (x, y, z) in enumerate(((0, TWO + 6, 34), (64, ONE + 6, 58), (-66, ONE + 6, -56), (-30, TWO + 116, 0))):
        c = G(x, y, z)
        if n == 3:
            w.part = "floor"
            w.plate(c - UP * 4, UP, F, (70, 6, 70), W.BLUE)
        w.part = "fire"
        hoop(w, c + UP * 14, UP, F, 9, 6, 15, 5, (B,), -0.3)
        w.plate(c + UP * 24, UP, F, (12, 9, 12), A)
        for k in range(4):
            q = math.tau * k / 4 + 0.5
            o = F * math.cos(q) + S * math.sin(q)
            person(w, c + o * 25, UP, -o, (W.BLUE, B, A, W.BLUE)[k], (A, C, W.BLUE, B)[k], ((1.2, 1.2), (1.5, 1.5), (0.9, 1.6), (2.8, 2.6))[k], 0.40)
    for g in (-1, 1):                                             # the cranes
        c = G(g * 26, TWO + 150, g * 20)
        w.part = "crane"
        v = W.unit(F * g + UP * 0.85)
        stick(w, c, c + v * 60, 7, 7, B)
        stick(w, c + v * 60, c + v * 120, 7, 7, B)
        stick(w, c, c + UP * 58 - F * g * 18, 6, 6, B)
        stick(w, c + UP * 58 - F * g * 18, c + v * 118, 3.5, 3.5, W.BLUE)
        stick(w, c + v * 120, c + v * 120 - UP * 96, 3.5, 3.5, W.BLUE)
        w.plate(c + v * 120 - UP * 104, W.unit(S + UP * 0.2), F, (9, 9, 52), C)


def writer(w):
    # that is the only place where he cannot see it
    c = G(20, 6, -18)
    w.part = "table"
    hoop(w, c + UP * 38, UP, F, 11, 7, 21, 5, (A,), 5.0)
    stick(w, c, c + UP * 34, 6, 6, A)
    person(w, c - F * 38, W.unit(UP + F * 0.1), F, B, W.BLUE, (1.4, 1.4), 0.76)
    for i in range(26):                                           # who have written to the newspaper
        q = math.tau * i / 26 + 0.07 * math.sin(3 * i)
        r = 246 + 26 * math.sin(2.1 * i)
        o = F * math.cos(q) + S * math.sin(q)
        d = W.unit(G(math.cos(q) * r, 0, math.sin(q) * r))
        person(w, d * (rise(d) + 4), W.unit(UP + o * 0.15), -o, (A, B, W.BLUE)[i % 3], (B, W.BLUE, A)[(i // 2) % 3], (2.7, 0.4) if i % 3 == 0 else (0.7, 1.4), 0.62)
        if i % 3 == 1:
            w.part = "paper"
            w.plate(d * (rise(d) + 40) - o * 21, W.unit(o - UP * 0.4), np.cross(UP, o), (18, 3, 23), W.BLUE)


def city(w):
    def clear(d, x, z):
        return d @ UP > math.cos(0.72) or abs(x - 470) < 62 and d @ UP > -0.4

    def put(k, d, x, z):
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 3)
        hue = (B, W.BLUE, B, A)[k % 4]
        n = 2 + k % 2
        for h in range(n):
            for g in (-1, 1):
                w.part = "house"
                w.plate(c + f * 36 * g + d * (24 + 45 * h), f, s, (43, 8, 82), hue)
                w.plate(c + s * 37 * g + d * (24 + 45 * h), s, f, (43, 8, 62), hue)
                w.part = "window"
                if g > 0:
                    for m in (-1, 1):
                        w.plate(c + f * 42 + s * 20 * m + d * (26 + 45 * h), f, d, (13, 4, 26), A if hue is not A else B)
        w.part = "roof"
        y = 45 * n + 3
        for g in (-1, 1):
            w.plate(c + f * 32 * g + d * (y + 15), W.unit(f * g + d * 0.45), s, (32, 8, 80), W.BLUE)
        w.plate(c + d * (y + 32), d, s, (52, 7, 74), W.BLUE)
        w.part = "stack"
        w.plate(c + d * (y + 44) + s * 22, d, f, (14, 20, 30), C)
    spread(w, 132, clear, put)


def ground_(w):
    def paint(d, i, h):
        x, z = flat(d)
        if d @ UP > -0.4 and abs(x - 470) < 50:
            return ("river", A, False, 0)
        if d @ UP > math.cos(0.62):
            return ("park", W.BLUE if (i + h) % 2 else A, False, 0)
        return ("land", (B, C, W.BLUE)[(i // 2 + h // 2) % 3], d @ UP < 0.75 and (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (B, 0))


def build(w):
    writer(w)
    boys(w)
    legs(w)
    floors(w)
    city(w)
    ground_(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    writer(w)
    boys(w)
    legs(w)
    floors(w)
    city(w)
    ground_(w)
    core(w)
    air.fill(w, "gulls", "steps", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="letter")
    land.first(w, "hat", "head", "arm", "man", "fire", "paper", "table", "crane", "iron", "rail", "tie", "floor", "arch", "brace", "foot", "window", "house", "roof", "stack", "river", "park", "land", "core", "core")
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
    "whole": look(F * 760 + S * 660 + UP * 960, UP * 680, 104, UP),
    "up": look(G(-50, 60, 50), G(0, 420, 0), 104, F),
    "feet": look(G(236, 60, 40), G(0, 130, 0), 104, UP),
    "cranes": look(G(170, 560, 90), G(0, 420, 0), 104, UP),
    "floor": look(G(-140, 250, -130), G(40, 230, 40), 104, UP),
    "far": look(-F * 960 - S * 420 + UP * 520, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Kingofthecity", "cytoplasm": ("Mailroom", "streams"), "sky": "Bookpiles"}
FLORA = [
    {"species": "DragonTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Saguaro", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chlamyphorus", "Charge", 4), ("Lycosa", "Space", 4), ("Warthog", "Mass", 4), ("Deathstalker", "Time", 4), ("DesertLocust", "Space", 4))]
HIVES = []
